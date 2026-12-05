#!/usr/bin/env python3
"""
Generate a dimensioned 3-View (Front X-Z, Side Y-Z, Top Plan X-Y) 2D Engineering
Blueprint for Project Aegis-Sphere (Ø700 mm Pendulum + 3:1 Flywheel + Polar Trunnions)
matching /home/piyush/aegis_ws/cad/build_aegis_pendulum_cad.py exact coordinates.
"""

import math
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Wedge, FancyBboxPatch
import weasyprint

OUT_PNG = "/home/piyush/aegis_ws/cad/Aegis_Sphere_2D_Blueprint.png"
OUT_PDF = "/home/piyush/aegis_ws/Aegis_Sphere_2D_Design_Spec.pdf"

# Exact CAD constants (mm)
D_OUT = 700.0
R_OUT = 350.0
R_IN = 344.0
PLATE_Z = 40.0
PLATE_T = 8.0
PLATE_R = 285.0
ROD_R = 240.0
ROD_DIA = 14.0
BALL_DIA = 28.0
PIVOT_Z = -55.0
PEND_LEN = 160.0
FLY_DIA = 240.0
FLY_H = 42.0
FLY_MX = -48.0
Z_TOP = PLATE_Z + PLATE_T       # 48.0
Z_FLY_GEAR = Z_TOP + 2.0 + 102.0 + 14.0  # 166.0
Z_FLY_DRUM = Z_FLY_GEAR + 12.0  # 178.0 (top 220.0)

ball_r = BALL_DIA / 2.0
Z_FW_CENTER = -math.sqrt(R_IN ** 2 - (ROD_R + ball_r * 0.5) ** 2) + ball_r + 1.5
ROD_BOT_Z = Z_FW_CENTER + ball_r + 14.0
ROD_LEN = PLATE_Z - ROD_BOT_Z
HANGER_H = PLATE_Z - (PIVOT_Z - 16.0)

# 2.5:1 Pendulum gears
G2_X, G2_Z = -33.0, -11.0
G1_X = G2_X - 34.0 * math.cos(math.radians(35.0))  # -60.85
G1_Z = G2_Z + 34.0 * math.sin(math.radians(35.0))  # +8.50
G3_X, G3_Z = 0.0, PIVOT_Z                          # -55.0


def dim_arrow(ax, p1, p2, text, offset=(0, 0), color="#0369a1", fs=7.5):
    """Draw a clean bidirectional CAD dimension line with centered label."""
    x1, y1 = p1
    x2, y2 = p2
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="<->", color=color, lw=1.0, shrinkA=0, shrinkB=0)
    )
    mx, my = (x1 + x2) / 2.0 + offset[0], (y1 + y2) / 2.0 + offset[1]
    ax.text(
        mx, my, text, color=color, fontsize=fs, fontweight="bold",
        ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=color, lw=0.6, alpha=0.92),
        zorder=20
    )


def callout(ax, target, label_pos, text, color="#1e293b", fs=7.2):
    ax.annotate(
        text, xy=target, xytext=label_pos,
        arrowprops=dict(arrowstyle="->", color=color, lw=0.9),
        fontsize=fs, color=color, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.18", fc="#f8fafc", ec="#94a3b8", lw=0.6, alpha=0.95),
        zorder=22
    )


def draw_shell(ax):
    ax.add_patch(Circle((0, 0), R_OUT, fc="#e0f2fe", alpha=0.22, ec="#0284c7", lw=2.0, zorder=1))
    ax.add_patch(Circle((0, 0), R_IN, fill=False, ec="#0284c7", lw=0.9, ls="--", zorder=2))
    ax.axhline(0, color="#94a3b8", lw=0.7, ls="-.", zorder=0)
    ax.axvline(0, color="#94a3b8", lw=0.7, ls="-.", zorder=0)


def main():
    fig = plt.figure(figsize=(16.5, 11.2), dpi=180, facecolor="white")
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1], height_ratios=[1.12, 1.0],
                          hspace=0.24, wspace=0.18, left=0.05, right=0.98, top=0.91, bottom=0.08)

    fig.suptitle(
        "PROJECT AEGIS-SPHERE (Ø700 mm) — 2D ORTHOGRAPHIC DESIGN SPECIFICATION (ALL DIMENSIONS IN mm)",
        fontsize=14, fontweight="bold", color="#0f172a", y=0.965
    )

    # ==================================================================
    # 1. FRONT VIEW (X-Z PLANE, Looking Along -Y -> +Y)
    # ==================================================================
    axF = fig.add_subplot(gs[0, 0])
    axF.set_title("FRONT VIEW (X–Z CROSS SECTION · Looking +Y)", fontsize=10.5, fontweight="bold", pad=8)
    draw_shell(axF)

    # Joiner ring flange edges at Z=0
    axF.add_patch(Rectangle((-350, -6), 12, 12, fc="#334155", ec="#0f172a", lw=0.8, zorder=5))
    axF.add_patch(Rectangle((338, -6), 12, 12, fc="#334155", ec="#0f172a", lw=0.8, zorder=5))

    # Main Plate (Z = +40..+48, R=285)
    axF.add_patch(Rectangle((-PLATE_R, PLATE_Z), 2 * PLATE_R, PLATE_T, fc="#475569", ec="#0f172a", lw=1.0, zorder=6))

    # 4x Support Rods (shown at X=±240 & center overlapping X=0) + 360 Freewheels
    for rx in (-ROD_R, ROD_R):
        axF.add_patch(Rectangle((rx - 7, ROD_BOT_Z), 14, ROD_LEN, fc="#94a3b8", ec="#334155", lw=0.9, zorder=5))
        axF.add_patch(Rectangle((rx - 19, Z_FW_CENTER - 4), 38, 22, fc="#475569", ec="#0f172a", lw=0.8, zorder=6))
        axF.add_patch(Circle((rx, Z_FW_CENTER), ball_r, fc="#cbd5e1", ec="#0f172a", lw=1.0, zorder=7))
    # Tie frame bar at Z=-55
    axF.add_patch(Rectangle((-ROD_R - 10, PIVOT_Z - 6), 2 * (ROD_R + 10), 12, fc="#cbd5e1", alpha=0.55, ec="#64748b", lw=0.8, zorder=3))

    # Offset Flywheel Step-Up + Ø240 Drum
    axF.add_patch(Rectangle((-68, Z_TOP), 84, 6, fc="#64748b", ec="#0f172a", lw=0.7, zorder=6))
    axF.add_patch(Rectangle((FLY_MX - 18.5, Z_TOP + 2), 37, 102, fc="#64748b", ec="#0f172a", lw=0.9, zorder=7))
    axF.add_patch(Rectangle((FLY_MX - 4, Z_TOP + 104), 8, 26, fc="#e2e8f0", ec="#334155", lw=0.7, zorder=7))
    axF.add_patch(Rectangle((FLY_MX - 36, Z_FLY_GEAR - 5), 72, 10, fc="#d97706", ec="#78350f", lw=0.9, zorder=8))
    axF.add_patch(Rectangle((-12, Z_FLY_GEAR - 5), 24, 10, fc="#94a3b8", ec="#1e293b", lw=0.9, zorder=8))
    axF.add_patch(Rectangle((-6, 80), 12, 132, fc="#e2e8f0", ec="#334155", lw=0.8, zorder=7))
    axF.add_patch(Rectangle((-120, Z_FLY_DRUM), 240, FLY_H, fc="#f59e0b", alpha=0.85, ec="#78350f", lw=1.1, zorder=9))

    # Electronics atop plate
    axF.add_patch(Rectangle((-195, Z_TOP + 6), 80, 25, fc="#dc2626", alpha=0.85, ec="#7f1d1d", lw=0.8, zorder=7))
    axF.add_patch(Rectangle((115, Z_TOP + 6), 85, 16, fc="#16a34a", alpha=0.85, ec="#14532d", lw=0.8, zorder=7))

    # Hangers, 2.5:1 Gear Train & Pendulum + Dual SLA
    axF.add_patch(Rectangle((-100, PLATE_Z - HANGER_H), 142, HANGER_H, fc="#64748b", alpha=0.28, ec="#334155", lw=0.8, zorder=4))
    axF.add_patch(Circle((G1_X, G1_Z), 14, fc="#eab308", alpha=0.85, ec="#713f12", lw=0.9, zorder=8))
    axF.add_patch(Circle((G2_X, G2_Z), 20, fc="#94a3b8", alpha=0.85, ec="#334155", lw=0.9, zorder=8))
    axF.add_patch(Circle((G3_X, G3_Z), 35, fc="#64748b", alpha=0.75, ec="#0f172a", lw=1.0, zorder=8))
    axF.add_patch(Circle((0, PIVOT_Z), 28, fc="#94a3b8", alpha=0.5, ec="#334155", lw=0.8, zorder=7))
    axF.add_patch(Rectangle((-7, PIVOT_Z - PEND_LEN), 14, PEND_LEN, fc="#475569", ec="#0f172a", lw=0.9, zorder=9))
    axF.add_patch(Circle((0, PIVOT_Z - PEND_LEN), 36, fc="#64748b", ec="#0f172a", lw=1.0, zorder=10))
    axF.add_patch(Rectangle((-70, -233), 140, 8, fc="#334155", ec="#0f172a", lw=0.8, zorder=10))
    axF.add_patch(Rectangle((-68, -225), 65, 94, fc="#dc2626", alpha=0.85, ec="#7f1d1d", lw=1.0, zorder=11))
    axF.add_patch(Rectangle((3, -225), 65, 94, fc="#dc2626", alpha=0.85, ec="#7f1d1d", lw=1.0, zorder=11))

    # Front View Dimensions
    dim_arrow(axF, (-350, -395), (350, -395), "Ø700.0 (R_out=350, R_in=344)")
    dim_arrow(axF, (-285, 375), (285, 375), "Plate Ø570.0 (R=285)")
    dim_arrow(axF, (-240, -345), (240, -345), "Rod Pitch Ø480.0 (R=240)")
    dim_arrow(axF, (-120, 245), (120, 245), "Flywheel Ø240.0 (H=42)")
    dim_arrow(axF, (378, 0), (378, PLATE_Z), "z=+40", offset=(36, 0))
    dim_arrow(axF, (378, PIVOT_Z), (378, 0), "z=-55", offset=(36, 0))
    dim_arrow(axF, (-378, PIVOT_Z - PEND_LEN), (-378, PIVOT_Z), "L=160\n(z=-215)", offset=(-42, 0))
    dim_arrow(axF, (-150, -265), (150, -265), "2× SLA Pack (65×151×94 each)")

    callout(axF, (-48, 170), (-260, 295), "3:1 Step-Up (C=48 mm)\n36T→12T · 900 RPM")
    callout(axF, (-240, Z_FW_CENTER), (-270, -145), "Ø28 mm 360° Ball\n(z=-223.9 mm)")
    callout(axF, (157, 65), (265, 195), "ESP32+IMU\n& Rule9 E-Stop")

    axF.set_xlim(-465, 455); axF.set_ylim(-430, 425)
    axF.set_aspect("equal"); axF.set_xlabel("X (mm)"); axF.set_ylabel("Z (mm)")
    axF.grid(alpha=0.22)

    # ==================================================================
    # 2. SIDE VIEW (Y-Z PLANE, Looking Along -X -> +X)
    # ==================================================================
    axS = fig.add_subplot(gs[0, 1])
    axS.set_title("SIDE VIEW (Y–Z CROSS SECTION · Looking +X)", fontsize=10.5, fontweight="bold", pad=8)
    draw_shell(axS)

    axS.add_patch(Rectangle((-PLATE_R, PLATE_Z), 2 * PLATE_R, PLATE_T, fc="#475569", ec="#0f172a", lw=1.0, zorder=6))

    # Support rods at Y=±240 + 360 Freewheels + Polar Pitch Trunnions (Y=±240 -> ±338.5 at Z=0!)
    for sy in (-ROD_R, ROD_R):
        axS.add_patch(Rectangle((sy - 7, ROD_BOT_Z), 14, ROD_LEN, fc="#94a3b8", ec="#334155", lw=0.9, zorder=5))
        axS.add_patch(Rectangle((sy - 19, Z_FW_CENTER - 4), 38, 22, fc="#475569", ec="#0f172a", lw=0.8, zorder=6))
        axS.add_patch(Circle((sy, Z_FW_CENTER), ball_r, fc="#cbd5e1", ec="#0f172a", lw=1.0, zorder=7))

    # Polar Pitch Trunnions along +/-Y at Z=0!
    axS.add_patch(Rectangle((240, -7), 98.5, 14, fc="#d97706", ec="#78350f", lw=1.0, zorder=9))
    axS.add_patch(Rectangle((-338.5, -7), 98.5, 14, fc="#d97706", ec="#78350f", lw=1.0, zorder=9))
    axS.add_patch(Rectangle((-350, -6), 12, 12, fc="#334155", ec="#0f172a", lw=0.8, zorder=8))
    axS.add_patch(Rectangle((338, -6), 12, 12, fc="#334155", ec="#0f172a", lw=0.8, zorder=8))

    # Tie-Frame + Y Tie Rods at Z=-55
    axS.add_patch(Rectangle((-240, PIVOT_Z - 7), 480, 14, fc="#cbd5e1", ec="#475569", lw=0.8, zorder=4))

    # Flywheel Drum & Gears
    axS.add_patch(Rectangle((-120, Z_FLY_DRUM), 240, FLY_H, fc="#f59e0b", alpha=0.85, ec="#78350f", lw=1.1, zorder=9))
    axS.add_patch(Rectangle((-36, Z_FLY_GEAR - 5), 72, 10, fc="#d97706", alpha=0.85, ec="#78350f", lw=0.9, zorder=8))
    axS.add_patch(Rectangle((-18.5, Z_TOP + 2), 37, 102, fc="#64748b", ec="#0f172a", lw=0.9, zorder=7))

    # On-plate RPi 3B+ & Forward UVC Camera (+143, +194 mm Y at Z=+48)
    axS.add_patch(Rectangle((143 - 28, Z_TOP + 6), 56, 15, fc="#16a34a", ec="#14532d", lw=0.8, zorder=8))
    axS.add_patch(Rectangle((194 - 9, Z_TOP + 4), 18, 32, fc="#0284c7", ec="#0f172a", lw=0.9, zorder=8))
    axS.add_patch(Rectangle((194 + 9, Z_TOP + 12), 16, 16, fc="#38bdf8", ec="#0f172a", lw=0.8, zorder=8))
    axS.add_patch(Rectangle((-145, Z_TOP + 4), 50, 32, fc="#334155", ec="#0f172a", lw=0.8, zorder=8))

    # Hangers at Y=-46 & Y=+58, Johnson Motor along +Y (-68..+34), Coplanar Gears at Y=+48, Pivot Shaft (-50..+66)
    axS.add_patch(Rectangle((-46, PLATE_Z - HANGER_H), 6, HANGER_H, fc="#475569", ec="#0f172a", lw=0.8, zorder=6))
    axS.add_patch(Rectangle((58, PLATE_Z - HANGER_H), 6, HANGER_H, fc="#475569", ec="#0f172a", lw=0.8, zorder=6))
    axS.add_patch(Rectangle((-68, G1_Z - 18.5), 102, 37, fc="#64748b", ec="#0f172a", lw=0.9, zorder=7))
    axS.add_patch(Rectangle((34, G1_Z - 4), 26, 8, fc="#e2e8f0", ec="#334155", lw=0.7, zorder=7))
    axS.add_patch(Rectangle((43, G1_Z - 14), 10, 28, fc="#eab308", ec="#713f12", lw=0.9, zorder=8))
    axS.add_patch(Rectangle((43, G2_Z - 20), 10, 40, fc="#94a3b8", ec="#334155", lw=0.9, zorder=8))
    axS.add_patch(Rectangle((42, G3_Z - 35), 12, 70, fc="#64748b", ec="#0f172a", lw=0.9, zorder=8))
    axS.add_patch(Rectangle((-50, PIVOT_Z - 6), 116, 12, fc="#e2e8f0", ec="#334155", lw=0.8, zorder=7))
    axS.add_patch(Rectangle((-75.5, -225), 151, 94, fc="#dc2626", alpha=0.85, ec="#7f1d1d", lw=1.0, zorder=10))
    axS.add_patch(Rectangle((-80, -233), 160, 8, fc="#334155", ec="#0f172a", lw=0.8, zorder=9))

    # Side Dimensions
    dim_arrow(axS, (-350, -395), (350, -395), "Ø700.0 Shell Span")
    dim_arrow(axS, (240, 35), (338.5, 35), "Trunnion 98.5\n(r=240→338.5)", offset=(0, 34))
    dim_arrow(axS, (-46, 118), (58, 118), "Hanger Span 104", offset=(0, 18))
    dim_arrow(axS, (-75.5, -265), (75.5, -265), "SLA Len 151.0 (Cradle 160)")
    dim_arrow(axS, (-378, ROD_BOT_Z), (-378, PLATE_Z), f"Rod L={ROD_LEN:.1f}", offset=(-46, 0))
    dim_arrow(axS, (378, Z_FLY_DRUM), (378, Z_FLY_DRUM + FLY_H), f"Drum H={FLY_H:.0f}", offset=(38, 0))

    callout(axS, (194, 80), (260, 260), "USB Cam (+194,+48)\nFacing +Y Forward")
    callout(axS, (48, -20), (195, -145), "2.5:1 Gear Plane (Y=+48)\n14T→20T→35T (m=2.0)")
    callout(axS, (-290, 0), (-260, -140), "±Y Polar Pitch\nTrunnion Pin (Ø16)")

    axS.set_xlim(-465, 455); axS.set_ylim(-430, 425)
    axS.set_aspect("equal"); axS.set_xlabel("Y (mm)"); axS.set_ylabel("Z (mm)")
    axS.grid(alpha=0.22)

    # ==================================================================
    # 3. TOP PLAN VIEW (X-Y PLANE, Looking Down -Z)
    # ==================================================================
    axT = fig.add_subplot(gs[1, 0])
    axT.set_title("TOP PLAN VIEW (X–Y PLANE · Plate, Flywheel, Electronics & Trunnions)", fontsize=10.5, fontweight="bold", pad=8)
    draw_shell(axT)

    # Mounting plate
    axT.add_patch(Circle((0, 0), PLATE_R, fc="#e2e8f0", alpha=0.55, ec="#475569", lw=1.4, zorder=3))
    for deg in (45, 135, 225, 315):
        rad = math.radians(deg)
        axT.add_patch(Circle((185 * math.cos(rad), 185 * math.sin(rad)), 32, fc="white", ec="#94a3b8", lw=0.8, zorder=4))

    # 4x Support rods & 360 Freewheels (r=240)
    for deg in (0, 90, 180, 270):
        rad = math.radians(deg)
        rx, ry = ROD_R * math.cos(rad), ROD_R * math.sin(rad)
        axT.add_patch(Circle((rx, ry), 22, fc="#cbd5e1", ec="#334155", lw=0.9, zorder=5))
        axT.add_patch(Circle((rx, ry), 7, fc="#64748b", ec="#0f172a", lw=0.8, zorder=6))

    # +/-Y Polar Pitch Trunnions extending out from Y=±240 to Y=±338.5
    axT.add_patch(Rectangle((-11, 240), 22, 98.5, fc="#d97706", ec="#78350f", lw=1.0, zorder=7))
    axT.add_patch(Rectangle((-11, -338.5), 22, 98.5, fc="#d97706", ec="#78350f", lw=1.0, zorder=7))

    # Flywheel Drum & Offset 36T->12T gears
    axT.add_patch(Circle((0, 0), FLY_DIA / 2.0, fc="#f59e0b", alpha=0.45, ec="#b45309", lw=1.6, zorder=8))
    axT.add_patch(Circle((FLY_MX, 0), 36, fc="#eab308", alpha=0.4, ec="#713f12", lw=0.9, ls="--", zorder=7))
    axT.add_patch(Circle((0, 0), 12, fc="#94a3b8", ec="#0f172a", lw=0.9, zorder=9))

    # On-Plate Electronics
    axT.add_patch(Rectangle((-155 - 40, -35), 80, 70, fc="#dc2626", alpha=0.8, ec="#7f1d1d", lw=0.9, zorder=7))
    axT.add_patch(Rectangle((157.5 - 42.5, -35), 85, 70, fc="#16a34a", alpha=0.8, ec="#14532d", lw=0.9, zorder=7))
    axT.add_patch(Rectangle((-125 - 25, -120 - 25), 50, 50, fc="#334155", alpha=0.85, ec="#0f172a", lw=0.9, zorder=7))
    axT.add_patch(Rectangle((140 - 25, -120 - 25), 50, 50, fc="#334155", alpha=0.85, ec="#0f172a", lw=0.9, zorder=7))
    axT.add_patch(Rectangle((-42.5, 143 - 28), 85, 56, fc="#15803d", alpha=0.85, ec="#052e16", lw=0.9, zorder=7))
    axT.add_patch(Rectangle((-18, 194 - 9), 36, 18, fc="#0284c7", ec="#0f172a", lw=0.9, zorder=8))

    # Top View Dimensions
    dim_arrow(axT, (-350, -395), (350, -395), "Ø700.0 Outer Shell")
    dim_arrow(axT, (-240, 385), (240, 385), "Freewheel Rod Circle Ø480.0 (R=240)")
    dim_arrow(axT, (385, 0), (385, 338.5), "Trunnion Reach\nr=338.5", offset=(46, 0))
    dim_arrow(axT, (385, -285), (385, 0), "Plate R=285", offset=(44, 0))
    callout(axT, (-155, 0), (-305, 250), "Rule 9 RF E-Stop\n(-155, 0) 80×70")
    callout(axT, (157.5, 0), (300, -250), "ESP32 + MPU-6050\n(+157.5, 0) 85×70")
    callout(axT, (0, 194), (225, 315), "RPi 3B+ (Y=+143)\nUSB Cam (Y=+194)")
    callout(axT, (-125, -120), (-290, -290), "2× BTS7960 (50×50)\nY=-120 (No FlySky)")

    axT.set_xlim(-465, 455); axT.set_ylim(-430, 425)
    axT.set_aspect("equal"); axT.set_xlabel("X (mm)"); axT.set_ylabel("Y (mm)")
    axT.grid(alpha=0.22)

    # ==================================================================
    # 4. RIGHT LOWER QUADRANT: DIMENSIONED GEAR & SPECIFICATION TABLE
    # ==================================================================
    axD = fig.add_subplot(gs[1, 1])
    axD.axis("off")

    spec_text = (
        "DIMENSION & DESIGN SPECIFICATION SUMMARY (CAD LOCKED: build_aegis_pendulum_cad.py)\n"
        "──────────────────────────────────────────────────────────────────────────────────────\n"
        "1. OUTER SHELL & CHASSIS STRUCTURE\n"
        "   • Outer PC Shell            : D_out = 700.0 mm | R_out = 350.0 | R_in = 344–346 | t = 4.0 mm\n"
        "   • Main Mounting Plate       : Ø570.0 mm (R = 285.0 mm) | t = 8.0 mm | @ Z = +40.0..+48.0 mm\n"
        f"   • 4× Support Rods & Omni    : Ø14.0 mm Al 6061 (L = {ROD_LEN:.1f} mm) @ r = 240.0 mm (0°,90°,180°,270°)\n"
        f"   • 4× 360° Freewheel Balls   : Ø28.0 mm (R = 14.0 mm) | Centers @ Z = {Z_FW_CENTER:.1f} mm (Ø38 mm cup)\n"
        "   • Tie-Frame & Spherical Hub : Z = -55.0 mm | Ring R = 230..250 mm | Central Hub Ø56.0 mm\n"
        "   • 2× Polar Pitch Trunnions  : Arm 88×22×14 mm + Ø16×14.5 mm Pin | @ ±Y, Z=0 (r=240→338.5)\n\n"
        "2. 2.5:1 PENDULUM PROPULSION & DUAL SLA BALLAST (Coplanar Gear Plane @ Y = +48.0 mm, m = 2.0)\n"
        "   • Gear 1 (14T Brass Pinion) : R_p = 14.0 mm (Ø28 PD / Ø32 OD) | b = 10 | (-60.85, +8.50)\n"
        "   • Gear 2 (20T Steel Idler)  : R_p = 20.0 mm (Ø40 PD / Ø44 OD) | b = 10 | (-33.0, -11.0, C=34)\n"
        "   • Gear 3 (35T Steel Output) : R_p = 35.0 mm (Ø70 PD / Ø74 OD) | b = 12 | (0.0, -55.0, C=55)\n"
        f"   • Hangers & Pivot Shaft     : 2× 142×6×{HANGER_H:.0f} mm @ Y=-46/+58 (104 span) | Shaft Ø12×116 mm\n"
        "   • Pendulum & SLA Cradle     : Arm L = 160.0 mm (Z=-55 → -215 bob Ø72 mm) | ±60° Stops\n"
        "   • 2× 12V 7Ah SLA Batteries  : Each 65×151×94 mm @ X = ±35.5 | Cradle 140×160×30 (Z=-233)\n\n"
        "3. 3:1 REACTION FLYWHEEL & YAW STEERING (Horizontal Gears @ Z = +166.0 mm, m = 2.0, C = 48.0)\n"
        "   • Offset Johnson Motor #2   : Ø37.0 × 102.0 mm vertical @ X = -48.0 mm (Z = +50..+152)\n"
        "   • Step-Up Gears (36T → 12T) : 36T (Ø72 PD, -48) → 12T (Ø24 PD, X=0) | Ø12×132 Spindle\n"
        "   • Weighted Flywheel Drum    : Ø240.0 mm (R = 120.0 mm) × H = 42.0 mm (@ Z = +178..+220, 900 RPM)\n\n"
        "4. MASS, PERFORMANCE & SAFETY SUMMARY (NO FLYSKY RC — 100% AUTONOMOUS)\n"
        "   • Total Mass: 14.50 kg (3.50 Shell + 4.80 Plate/Flywheel/Frame + 6.20 Pendulum)\n"
        "   • Rated/Stall Pendulum Torque: 6.30 / 19.125 N·m (SF 1.69 @ ±60°) | Rule 9 E-Stop: 16.8 ms"
    )

    axD.text(
        0.0, 0.98, spec_text, transform=axD.transAxes,
        fontsize=6.9, fontfamily="DejaVu Sans Mono", color="#0f172a",
        va="top", ha="left", linespacing=1.42,
        bbox=dict(boxstyle="round,pad=0.55", fc="#f8fafc", ec="#0284c7", lw=1.4)
    )

    fig.text(
        0.5, 0.02,
        "CAD Reference: /home/piyush/aegis_ws/cad/Aegis_Pendulum_700mm_Assembly.FCStd (50 Solids · 28 Parts · Verified Zero Boolean Interference) | Team Kyoto (TM-61E0F989D67)",
        ha="center", fontsize=8.5, color="#475569", style="italic"
    )

    plt.savefig(OUT_PNG, dpi=180)
    plt.close()
    print("Saved 2D Blueprint PNG:", OUT_PNG)

    # Export clean A3 Landscape PDF wrapping the vector/high-DPI blueprint
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    @page {{ size: A3 landscape; margin: 6mm; }}
    body {{ margin: 0; padding: 0; text-align: center; }}
    img {{ width: 100%; height: auto; display: block; }}
    </style></head><body><img src="file://{OUT_PNG}" /></body></html>"""
    weasyprint.HTML(string=html, base_url="/").write_pdf(OUT_PDF)
    print("Saved 2D Design Spec PDF:", OUT_PDF)


if __name__ == "__main__":
    main()
