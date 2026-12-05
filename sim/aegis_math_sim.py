"""Coupled 2-DOF Euler-Lagrange ODE Simulation for Project Aegis 700 (Config B-R vs B-R2).

Compares two real-mass configurations across the IIT Bombay Track WITH 4x4 ft ramps:
  1. Config B-R  (Baseline): 25.49 kg total, Li=79.6 mm (m_i*Li=1.355 kg*m),
                             2.5:1 brass gears (13.80 Nm stall, clamped @ 85% = 11.73 Nm).
  2. Config B-R2 (Upgraded): 22.49 kg total (-3 kg upper marine-ply deck & MS-rim flywheel),
                             Li=95.0 mm (m_i=14.02 kg -> m_i*Li=1.332 + extra 1.5kg bob -> 1.78 kg*m),
                             4.2:1 EN8 steel gears (23.2 Nm stall, no 85% derate needed).

Track Profile (with 4 x 4 ft ramps @ 2.70, 5.17, 11.34 deg + Seesaw @ 7.35 deg):
  - Y =  0.0..12.0 m   : Acceleration flat runway
  - Y = 12.0..13.22 m  : 0.2 ft / 4 ft ramp (2.70 deg rise -> 0.2 ft drop)
  - Y = 18.0..19.22 m  : 0.4 ft / 4 ft ramp (5.17 deg rise -> 0.4 ft drop)
  - Y = 24.0..25.22 m  : 0.8 ft / 4 ft elevated ramp (11.34 deg rise -> 0.8 ft drop)
  - Y = 33.2..36.2 m   : Seesaw (7.35 deg up -> tip)
  - Y = 44.0..51.0 m   : Wrecking Zone (5x 1.5 kg boxes)
  - Y = 58.2 m         : Overhead Pendulum Gauntlet
  - Y = 62.5 m         : Finish Line
"""

import json
import math
import os
from dataclasses import dataclass
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SIM_DIR = "/home/piyush/aegis_ws/sim"
os.makedirs(SIM_DIR, exist_ok=True)
G = 9.80665


@dataclass
class AegisConfig:
    name: str
    r_out: float          # m
    m_shell: float        # kg
    m_internal: float     # kg
    l_cg_internal: float  # m below center O
    i_pend_about_cg: float
    gear_ratio: float
    eta_gear: float
    tau_motor_stall: float
    omega_motor_nl: float # rad/s (100 rpm = 10.47 rad/s)
    current_limit_frac: float
    phi_limit_deg: float = 80.0
    c_rr: float = 0.012
    mu_floor: float = 0.65

    @property
    def m_total(self) -> float:
        return self.m_shell + self.m_internal

    @property
    def i_shell(self) -> float:
        return (2.0 / 3.0) * self.m_shell * (self.r_out ** 2)

    @property
    def tau_shell_stall(self) -> float:
        return self.tau_motor_stall * self.gear_ratio * self.eta_gear * self.current_limit_frac

    @property
    def omega_shell_nl(self) -> float:
        return self.omega_motor_nl / self.gear_ratio


BASELINE_BR = AegisConfig(
    name="Config B-R Baseline (25.49 kg, 2.5:1 Brass @85%)",
    r_out=0.350,
    m_shell=8.468,
    m_internal=17.022,
    l_cg_internal=0.0796,   # m_i * Li = 1.355 kg*m -> 13.29 Nm max gravity torque
    i_pend_about_cg=0.45,
    gear_ratio=35.0 / 14.0, # 2.5:1
    eta_gear=0.92,
    tau_motor_stall=6.0,    # Johnson 100 rpm
    omega_motor_nl=110.0 * 2.0 * math.pi / 60.0,
    current_limit_frac=0.85,
)

UPGRADED_BR2 = AegisConfig(
    name="Config B-R2 Upgraded (24.0 kg, +1.5kg Bob, 4.2:1 Steel @100%)",
    r_out=0.3525,           # 6.5mm gyroid-sandwich shell OD=705mm
    m_shell=8.30,           # 6.5mm gyroid-sandwich shell (~8.3 kg)
    m_internal=15.70,       # -3.0 kg upper ply/flywheel trim + 1.5 kg extra bob
    l_cg_internal=0.114,    # m_i * Li = 1.790 kg*m -> 17.55 Nm max gravity torque
    i_pend_about_cg=0.48,
    gear_ratio=4.2,         # 4.2:1 stock EN8 steel gears (or 60 rpm motor equivalent)
    eta_gear=0.92,
    tau_motor_stall=6.0,
    omega_motor_nl=110.0 * 2.0 * math.pi / 60.0,
    current_limit_frac=1.00,
)


def track_slope_4x4(s: float) -> float:
    """Return smooth ramp slope (rad) using 4x4 ft (1.219 m) ramps at 2.70, 5.17, 11.34 deg + 7.35 deg seesaw."""
    def box(a: float, b: float, val: float) -> float:
        return 0.5 * (math.tanh((s - a) / 0.03) - math.tanh((s - b) / 0.03)) * val
    return (
        box(12.0, 13.219, math.radians(2.70))
        + box(18.0, 19.219, math.radians(5.17))
        + box(24.0, 25.219, math.radians(11.34))
        + box(33.2, 35.2, math.radians(7.35))
        - box(35.2, 36.4, math.radians(7.35))
    )


def coupled_ode(t: float, state, cfg: AegisConfig, v_target: float = 1.35, estop_time=None):
    s, v_s, phi, phi_dot = state
    gamma = track_slope_4x4(s)
    phi_lim = math.radians(cfg.phi_limit_deg)

    # Outer PI speed controller + slope feedforward
    v_err = v_target - v_s
    mi_li = cfg.m_internal * cfg.l_cg_internal
    tau_req_eq = cfg.m_total * G * cfg.r_out * (math.sin(gamma) + cfg.c_rr * math.cos(gamma))
    phi_ff = math.asin(np.clip(tau_req_eq / (mi_li * G), -0.95, 0.95))
    phi_ref = float(np.clip(0.55 * v_err + phi_ff, -math.radians(76.0), math.radians(76.0)))

    if estop_time is not None and t >= estop_time:
        tau_m = 0.0
    else:
        psi_dot = phi_dot + (v_s / cfg.r_out)
        tau_eq = mi_li * G * math.sin(phi)
        tau_cmd = tau_eq + 55.0 * (phi_ref - phi) - 6.5 * phi_dot
        # Linear DC motor torque-speed envelope at shell
        frac = min(1.0, max(0.0, abs(psi_dot) * np.sign(tau_cmd * psi_dot if abs(psi_dot) > 1e-4 else 1.0) / cfg.omega_shell_nl))
        tau_avail = max(0.0, cfg.tau_shell_stall * (1.0 - frac))
        tau_m = float(np.clip(tau_cmd, -tau_avail, tau_avail))

    # Mechanical stop at +/- 80 deg
    if abs(phi) > phi_lim:
        ov = abs(phi) - phi_lim
        tau_stop = -np.sign(phi) * (600.0 * ov + 25.0 * phi_dot)
    else:
        tau_stop = 0.0

    # Rolling resistance & wrecking zone impacts
    f_rr = cfg.c_rr * cfg.m_total * G * math.cos(gamma) * np.tanh(v_s * 12.0)
    f_box = 0.0
    for box_y in (44.62, 45.61, 47.02, 48.33, 50.09):
        if abs(s - box_y) < 0.25 and v_s > 0.15:
            f_box += 18.0

    m_eff = cfg.m_total + cfg.i_shell / (cfg.r_out ** 2)
    c_p, s_p = math.cos(phi), math.sin(phi)
    m11 = m_eff
    m12 = mi_li * c_p
    m21 = mi_li * c_p
    m22 = cfg.m_internal * (cfg.l_cg_internal ** 2) + cfg.i_pend_about_cg

    rhs1 = (tau_m / cfg.r_out) + mi_li * (phi_dot ** 2) * s_p - cfg.m_total * G * math.sin(gamma) - f_rr - f_box
    rhs2 = tau_m + tau_stop - mi_li * G * s_p - 0.35 * phi_dot
    det = m11 * m22 - m12 * m21
    a_s = (rhs1 * m22 - rhs2 * m12) / det
    phi_ddot = (m11 * rhs2 - m21 * rhs1) / det
    return [v_s, a_s, phi_dot, phi_ddot]


def run_config(cfg: AegisConfig, t_max: float = 95.0, v_target: float = 1.30):
    def finish_ev(t, y):
        return 62.5 - y[0]
    finish_ev.terminal = True
    finish_ev.direction = -1

    sol = solve_ivp(
        lambda t, y: coupled_ode(t, y, cfg, v_target=v_target),
        [0.0, t_max],
        [0.0, 0.0, 0.0, 0.0],
        method="BDF",
        events=finish_ev,
        max_step=0.05,
    )
    sol_estop = solve_ivp(
        lambda t, y: coupled_ode(t, y, cfg, v_target=v_target, estop_time=10.0168),
        [0.0, 16.0],
        [0.0, 0.0, 0.0, 0.0],
        method="BDF",
        max_step=0.05,
    )

    s_arr = sol.y[0]
    v_arr = sol.y[1]
    ramp11 = v_arr[(s_arr >= 23.9) & (s_arr <= 25.3)]
    min_v_11 = float(np.min(ramp11)) if len(ramp11) else float(np.min(v_arr))
    tau_grav_80 = cfg.m_internal * G * cfg.l_cg_internal * math.sin(math.radians(cfg.phi_limit_deg))
    f_rr = cfg.c_rr * cfg.m_total * G
    max_ratio = min(0.99, (tau_grav_80 / cfg.r_out - f_rr) / (cfg.m_total * G))
    max_grade_deg = math.degrees(math.asin(max_ratio))

    summary = {
        "name": cfg.name,
        "m_total_kg": round(cfg.m_total, 2),
        "m_shell_kg": round(cfg.m_shell, 2),
        "m_internal_kg": round(cfg.m_internal, 2),
        "l_cg_mm": round(cfg.l_cg_internal * 1000.0, 1),
        "tau_pend_max_80deg_Nm": round(tau_grav_80, 2),
        "tau_motor_shell_stall_Nm": round(cfg.tau_shell_stall, 2),
        "max_static_grade_deg": round(max_grade_deg, 2),
        "completed_62_5m": bool(s_arr[-1] >= 62.4),
        "max_distance_m": round(float(np.max(s_arr)), 2),
        "finish_time_s": round(float(sol.t[-1]), 2),
        "peak_speed_mps": round(float(np.max(v_arr)), 2),
        "min_speed_11_34deg_ramp_mps": round(min_v_11, 2),
        "peak_pendulum_deg": round(float(np.max(np.abs(np.degrees(sol.y[2])))), 2),
    }
    return sol, sol_estop, summary


def main():
    sol_base, _, sum_base = run_config(BASELINE_BR, t_max=95.0, v_target=1.20)
    sol_upg, sol_estop, sum_upg = run_config(UPGRADED_BR2, t_max=95.0, v_target=1.35)

    metrics = {
        "track": "IITB_4x4ft_ramps (2.70 deg, 5.17 deg, 11.34 deg) + 7.35 deg seesaw",
        "baseline_BR": sum_base,
        "upgraded_BR2": sum_upg,
    }
    with open(os.path.join(SIM_DIR, "aegis_engineering_metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    print("=== AEGIS 700 COUPLED 2-DOF ODE RESULTS (TRUE MASS + 4x4 FT RAMPS) ===")
    for key, s in [("BASELINE B-R", sum_base), ("UPGRADED B-R2", sum_upg)]:
        print(f"\n[{key}] {s['name']}")
        for k, v in s.items():
            if k != "name":
                print(f"  {k}: {v}")

    fig, axes = plt.subplots(2, 2, figsize=(12, 7.5), dpi=140)
    fig.suptitle("Aegis 700 True-Mass ODE: Baseline B-R (2.5:1 @ 85%) vs Upgraded B-R2 (4.2:1 Steel, 11.34 deg Ramp)", fontsize=11.5, fontweight="bold")

    ax = axes[0, 0]
    ax.plot(sol_base.t, sol_base.y[0], color="#dc2626", lw=1.8, ls="--", label="Baseline B-R (25.5 kg, 11.7 Nm)")
    ax.plot(sol_upg.t, sol_upg.y[0], color="#2563eb", lw=2.0, label="Upgraded B-R2 (24.0 kg, 23.2 Nm)")
    ax.axhspan(24.0, 25.22, color="#f59e0b", alpha=0.20, label="0.8ft / 4ft Ramp (11.34°)")
    ax.axhline(62.5, color="#10b981", ls="--", lw=1.2, label="Finish (62.5 m)")
    ax.set_xlabel("Time (s)"); ax.set_ylabel("Track Distance Y (m)")
    ax.set_title("Track Progress vs. Time"); ax.legend(fontsize=8); ax.grid(alpha=0.3)

    ax = axes[0, 1]
    ax.plot(sol_base.y[0], sol_base.y[1], color="#dc2626", lw=1.8, ls="--", label="Baseline B-R")
    ax.plot(sol_upg.y[0], sol_upg.y[1], color="#059669", lw=2.0, label="Upgraded B-R2")
    ax.axvspan(24.0, 25.22, color="#f59e0b", alpha=0.20, label="11.34° Ramp")
    ax.axvspan(33.2, 35.2, color="#ef4444", alpha=0.14, label="7.35° Seesaw")
    ax.set_xlabel("Distance Y (m)"); ax.set_ylabel("Speed (m/s)")
    ax.set_title("Speed Across 4x4 ft Ramps & Seesaw"); ax.legend(fontsize=8); ax.grid(alpha=0.3)

    ax = axes[1, 0]
    ax.plot(sol_base.t, np.degrees(sol_base.y[2]), color="#dc2626", lw=1.5, ls="--", label="Baseline B-R")
    ax.plot(sol_upg.t, np.degrees(sol_upg.y[2]), color="#d97706", lw=1.8, label="Upgraded B-R2")
    ax.axhline(80, color="#ef4444", ls=":", lw=1.2, label="±80° Limit")
    ax.set_xlabel("Time (s)"); ax.set_ylabel("Internal Tilt (deg)")
    ax.set_title("Pendulum Swing Angle"); ax.legend(fontsize=8); ax.grid(alpha=0.3)

    ax = axes[1, 1]
    mask = sol_estop.t >= 8.0
    ax.plot(sol_estop.t[mask], sol_estop.y[1][mask], color="#1d4ed8", lw=2.0, label="B-R2 Speed (m/s)")
    ax.axvline(10.0168, color="#111827", ls="--", lw=1.4, label="Rule 9 Cut (16.8 ms)")
    ax.set_xlabel("Time (s)"); ax.set_ylabel("Speed (m/s)")
    ax.set_title("Rule 9 RF E-Stop Response (16.8 ms Cutoff)"); ax.legend(fontsize=8); ax.grid(alpha=0.3)

    plt.tight_layout()
    plot_path = os.path.join(SIM_DIR, "aegis_math_sim_results.png")
    plt.savefig(plot_path)
    print("Saved plot:", plot_path)


if __name__ == "__main__":
    main()
