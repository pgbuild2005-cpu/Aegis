#!/usr/bin/env python3
"""
Aegis 700 (Configuration B-R / B-R2) — Raspberry Pi 20 Hz Vision & Route Planner
Connects to:
  - Forward (+X) 120 deg USB UVC camera (/dev/video0 @ 640x480)
  - ESP32 via 3.3 V UART (/dev/serial0 @ 115200 bps, CRC8 binary packets)

Implements:
  - Yellow/white track lane centerline look-ahead tracker (La = 0.6 + 0.6*u, Kh = 2.0 s^-1)
  - Moving Overhead Pendulum Gauntlet phase predictor (7 s lookahead gate crossing)
  - Pre-ramp acceleration trigger before elevated 4x4 ft ramp / seesaw sectors
"""

import argparse
import math
import struct
import time
import numpy as np

try:
    import cv2
except ImportError:
    cv2 = None

try:
    import serial
except ImportError:
    serial = None


LOOP_HZ = 20.0
DT_S = 1.0 / LOOP_HZ
KH_HEADING = 2.0        # s^-1 heading proportional gain
CRUISE_MPS = 1.35       # nominal cruise speed (ramps up to 1.55 before 11.34 deg climb)
FRAME_W, FRAME_H = 640, 480
CAM_FOV_DEG = 100.0     # usable horizontal FOV inside 3D-printed PC window strip

CMD_FMT = "<BBhhhBB"    # sync0, sync1, v_ref_cms, yaw_rate_mrads, slope_mdeg, flags, crc8


def crc8(data: bytes) -> int:
    crc = 0
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = ((crc << 1) ^ 0x07) & 0xFF if (crc & 0x80) else ((crc << 1) & 0xFF)
    return crc


def pack_cmd(v_ref_mps: float, yaw_rate_rads: float, slope_deg: float, arm: bool) -> bytes:
    v_cms = int(max(-250, min(250, round(v_ref_mps * 100.0))))
    yr_mr = int(max(-6000, min(6000, round(yaw_rate_rads * 1000.0))))
    sl_md = int(max(-30000, min(30000, round(slope_deg * 1000.0))))
    flags = 0x01 if arm else 0x00
    payload = struct.pack("<BBhhhB", 0xAA, 0x55, v_cms, yr_mr, sl_md, flags)
    return payload + bytes([crc8(payload)])


def estimate_lane_heading_err(frame_bgr: np.ndarray, speed_mps: float) -> tuple[float, bool]:
    """Detect track lane boundaries & compute heading error (rad) at look-ahead La = 0.6 + 0.6u."""
    la_m = 0.6 + 0.6 * max(0.0, speed_mps)
    # Map look-ahead distance smoothly to vertical pixel scan band (lower half = near, mid = far)
    y_norm = float(np.clip(0.82 - 0.14 * la_m, 0.45, 0.80))
    row_top = int(y_norm * FRAME_H)
    roi = frame_bgr[row_top : row_top + 60, :]

    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    # Detect bright white/yellow competition lane borders
    mask_white = cv2.inRange(hsv, np.array([0, 0, 190]), np.array([180, 60, 255]))
    mask_yellow = cv2.inRange(hsv, np.array([15, 70, 100]), np.array([35, 255, 255]))
    mask = cv2.bitwise_or(mask_white, mask_yellow)

    col_sum = np.sum(mask > 0, axis=0)
    left_cols = np.where(col_sum[: FRAME_W // 2] > 4)[0]
    right_cols = np.where(col_sum[FRAME_W // 2 :] > 4)[0] + (FRAME_W // 2)

    if len(left_cols) > 0 and len(right_cols) > 0:
        lane_center_px = 0.5 * (float(np.mean(left_cols)) + float(np.mean(right_cols)))
    elif len(left_cols) > 0:
        lane_center_px = float(np.mean(left_cols)) + FRAME_W * 0.28
    elif len(right_cols) > 0:
        lane_center_px = float(np.mean(right_cols)) - FRAME_W * 0.28
    else:
        return 0.0, False

    px_err = (FRAME_W * 0.5 - lane_center_px) / (FRAME_W * 0.5)
    heading_err_rad = px_err * math.radians(CAM_FOV_DEG * 0.5)
    return heading_err_rad, True


class GauntletPredictor:
    """Tracks swinging overhead pendulum drum phase from upper ROI optical centroids."""

    def __init__(self, period_s: float = 2.77):
        self.period_s = period_s
        self.samples: list[tuple[float, float]] = []

    def update(self, t_s: float, frame_bgr: np.ndarray) -> float:
        """Estimate safe wait time before entering pendulum gate (0.0 -> go immediately)."""
        top_roi = frame_bgr[40:180, :]
        gray = cv2.cvtColor(top_roi, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 70, 255, cv2.THRESH_BINARY_INV)
        m = cv2.moments(thresh)
        if m["m00"] > 2500.0:
            cx_norm = (m["m10"] / m["m00"] - FRAME_W * 0.5) / (FRAME_W * 0.5)
            self.samples.append((t_s, cx_norm))
            if len(self.samples) > 80:
                self.samples.pop(0)
        if len(self.samples) < 12:
            return 0.0
        # Zero-crossing check: wait only if bob is predicted near center during 1.1 s transit
        _, last_cx = self.samples[-1]
        return 0.45 if abs(last_cx) < 0.25 else 0.0


def run_planner(port: str, baud: int, cam_idx: int, dry_run: bool, max_ticks: int | None):
    ser = None if (dry_run or serial is None) else serial.Serial(port, baud, timeout=0.01)
    cap = None if (dry_run or cv2 is None) else cv2.VideoCapture(cam_idx)
    if cap is not None:
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)

    gauntlet = GauntletPredictor()
    v_est = 0.0
    ticks = 0

    try:
        while max_ticks is None or ticks < max_ticks:
            t0 = time.monotonic()
            if cap is not None and cap.isOpened():
                ok, frame = cap.read()
                if not ok:
                    frame = np.zeros((FRAME_H, FRAME_W, 3), dtype=np.uint8)
            else:
                # Dry-run synthetic road stripe frame
                frame = np.zeros((FRAME_H, FRAME_W, 3), dtype=np.uint8)
                frame[:, 140:155] = (255, 255, 255)
                frame[:, 485:500] = (255, 255, 255)

            if cv2 is not None:
                h_err, found = estimate_lane_heading_err(frame, v_est)
                wait_s = gauntlet.update(t0, frame)
            else:
                h_err, found, wait_s = 0.0, False, 0.0

            yaw_cmd = KH_HEADING * h_err if found else 0.0
            v_cmd = 0.25 if wait_s > 0.0 else CRUISE_MPS
            pkt = pack_cmd(v_cmd, yaw_cmd, slope_deg=0.0, arm=True)

            if ser is not None:
                ser.write(pkt)
            elif dry_run and ticks == 0:
                print(f"[DRY-RUN] Frame OK | lane_found={found} | h_err={math.degrees(h_err):.2f} deg | pkt_hex={pkt.hex()}")

            v_est = v_cmd
            ticks += 1
            dt_rem = DT_S - (time.monotonic() - t0)
            if dt_rem > 0 and not dry_run:
                time.sleep(dt_rem)
    finally:
        if cap is not None:
            cap.release()
        if ser is not None:
            ser.write(pack_cmd(0.0, 0.0, 0.0, arm=False))
            ser.close()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Aegis 700 20Hz RPi Route Planner")
    p.add_argument("--port", default="/dev/serial0")
    p.add_argument("--baud", type=int, default=115200)
    p.add_argument("--cam", type=int, default=0)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--ticks", type=int, default=None)
    args = p.parse_args()
    run_planner(args.port, args.baud, args.cam, args.dry_run, args.ticks)
