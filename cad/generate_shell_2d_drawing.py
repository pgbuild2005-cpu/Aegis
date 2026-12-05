#!/usr/bin/env python3
"""
Generate a dimensioned 3-View + Magnified Joint Detail 2D Engineering Drawing
for the Official Aegis Outer Shell ONLY:
  /home/piyush/Documents/Engg/spet ball/Aegis_PDFSpec_Shell_700mm.step
Outputs:
  - /home/piyush/aegis_ws/cad/Aegis_Shell_700mm_2D_3View.png
  - /home/piyush/aegis_ws/Aegis_Shell_700mm_2D_3View.pdf
"""

import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Wedge, Polygon
import weasyprint

OUT_PNG = "/home/piyush/aegis_ws/cad/Aegis_Shell_700mm_2D_3View.png"
OUT_PNG_P2 = "/home/piyush/aegis_ws/cad/Aegis_Shell_700mm_2D_Page2_Separated.png"
OUT_PDF = "/home/piyush/aegis_ws/Aegis_Shell_700mm_2D_3View.pdf"

R_OUT = 350.0     # Ø700.00 mm OD
R_IN = 346.0      # Ø692.00 mm ID (wall t = 4.00 mm)
R_JR_IN = 340.0   # Ø680.00 mm Joiner Ring inner bore


def dim_arrow(ax, p1, p2, text, offset=(0, 0), color="#0369a1", fs=7.8):
    x1, y1 = p1
    x2, y2 = p2
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="<->", color=color, lw=1.1, shrinkA=0, shrinkB=0),
        zorder=19
    )
    mx, my = (x1 + x2) / 2.0 + offset[0], (y1 + y2) / 2.0 + offset[1]
    ax.text(
        mx, my, text, color=color, fontsize=fs, fontweight="bold",
        ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.16", fc="white", ec=color, lw=0.65, alpha=0.95),
        zorder=20
    )


def callout(ax, target, label_pos, text, color="#0f172a", fs=7.5):
    ax.annotate(
        text, xy=target, xytext=label_pos,
        arrowprops=dict(arrowstyle="->", color=color, lw=0.95),
        fontsize=fs, color=color, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.2", fc="#f8fafc", ec="#64748b", lw=0.7, alpha=0.96),
        zorder=22
    )


def draw_elevation_view(ax, title, axis_xlabel):
    """Draw Front (X-Z) or Side (Y-Z) cutaway cross-section of the Aegis 700mm Shell."""
    ax.set_title(title, fontsize=10.5, fontweight="bold", pad=8)
    # Outer & inner spherical walls (t=4.0 mm)
    ax.add_patch(Circle((0, 0), R_OUT, fc="#bae6fd", alpha=0.28, ec="#0284c7", lw=2.2, zorder=2))
    ax.add_patch(Circle((0, 0), R_IN, fc="white", alpha=1.0, ec="#0284c7", lw=1.1, ls="--", zorder=3))
    ax.axhline(0, color="#94a3b8", lw=0.8, ls="-.", zorder=4)
    ax.axvline(0, color="#94a3b8", lw=0.8, ls="-.", zorder=4)

    # Equatorial Joiner Ring (R=340..346, Z=-8..+8) & Stepped Tongue/Groove walls
    for sx in (-1, 1):
        # Joiner Ring inner band (Z=-8..+8, R=340..346)
        rx = 340.0 if sx == 1 else -346.0
        ax.add_patch(Rectangle((rx, -8.0), 6.0, 16.0, fc="#f59e0b", alpha=0.85, ec="#78350f", lw=0.9, zorder=6))
        # Upper Hemisphere Outer Groove Collar (Z=0..+9, R=346.2..350.0)
        gx = 346.2 if sx == 1 else -350.0
        ax.add_patch(Rectangle((gx, 0.0), 3.8, 9.0, fc="#0284c7", alpha=0.80, ec="#0c4a6e", lw=0.9, zorder=7))
        # Flush M4 countersunk bolt line at Z=+4.0
        bx_min = 340.0 if sx == 1 else -350.0
        ax.plot([bx_min, bx_min + 10.0], [4.0, 4.0], color="#dc2626", lw=2.0, zorder=9)

    ax.set_xlim(-465, 465)
    ax.set_ylim(-440, 430)
    ax.set_aspect("equal")
    ax.set_xlabel(axis_xlabel)
    ax.set_ylabel("Z (mm)")
    ax.grid(alpha=0.22)


def main():
    fig = plt.figure(figsize=(16.5, 11.2), dpi=180, facecolor="white")
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1], height_ratios=[1.05, 1.0],
                          hspace=0.24, wspace=0.18, left=0.05, right=0.98, top=0.91, bottom=0.07)

    fig.suptitle(
        "AEGIS-SPHERE SHELL ONLY (Aegis_PDFSpec_Shell_700mm.step) — 2D 3-VIEW ENGINEERING DRAWING (mm)",
        fontsize=14, fontweight="bold", color="#0f172a", y=0.965
    )

    # ==================================================================
    # 1. FRONT VIEW (X-Z PLANE)
    # ==================================================================
    axF = fig.add_subplot(gs[0, 0])
    draw_elevation_view(axF, "FRONT VIEW (X–Z CUTAWAY SECTION)", "X (mm)")

    dim_arrow(axF, (-350, -395), (350, -395), "Ø700.00 OD (R_out = 350.00)")
    dim_arrow(axF, (-346, 385), (346, 385), "Ø692.00 ID (R_in = 346.00 · Wall t = 4.00)")
    dim_arrow(axF, (-340, -352), (340, -352), "Joiner Bore Ø680.00 (R = 340.00)")
    dim_arrow(axF, (395, 0), (395, 350), "Upper Hemi\nH = 350.0", offset=(36, 0))
    dim_arrow(axF, (395, -350), (395, 0), "Lower Hemi\nH = 350.0", offset=(36, 0))
    dim_arrow(axF, (-395, -8), (-395, 8), "Joiner H=16\n(Z=-8..+8)", offset=(-40, 0))

    callout(axF, (0, 348), (-235, 310), "Upper_Hemisphere\nVol = 3,038.0 cm³ · Z = 0..+350")
    callout(axF, (0, -348), (-235, -295), "Lower_Hemisphere\nVol = 3,043.7 cm³ · Z = -350..0")
    callout(axF, (343, 4), (110, 165), "Equatorial Tongue-Groove\n+ 12× M4 Flush Joint (Z=+4)")

    # ==================================================================
    # 2. SIDE VIEW (Y-Z PLANE)
    # ==================================================================
    axS = fig.add_subplot(gs[0, 1])
    draw_elevation_view(axS, "SIDE VIEW (Y–Z CUTAWAY SECTION)", "Y (mm)")

    dim_arrow(axS, (-350, -395), (350, -395), "Ø700.00 Spherical OD")
    dim_arrow(axS, (346, 270), (350, 270), "Wall t = 4.00 mm", offset=(-70, 30))
    dim_arrow(axS, (-346, 0), (-340, 0), "Ring Rad\n6.00 mm", offset=(-65, -75))
    dim_arrow(axS, (395, -350), (395, 350), "Total Height\n700.00 mm", offset=(36, 0))

    callout(axS, (-348, 4), (-220, 225), "DIN 7991 M4×12\nCountersunk @ 30° Spacing")
    callout(axS, (343, -4), (230, -185), "Joiner_Ring\nOD Ø692 / ID Ø680 · H=16 mm")
    callout(axS, (-247, 247), (-255, 315), "Zero External Protrusions\n(0.0 mm Flush Skin)")

    # ==================================================================
    # 3. TOP PLAN VIEW (X-Y EQUATORIAL PLANE)
    # ==================================================================
    axT = fig.add_subplot(gs[1, 0])
    axT.set_title("TOP PLAN VIEW (X–Y EQUATORIAL FLANGE & 12× M4 BOLT CIRCLE)", fontsize=10.5, fontweight="bold", pad=8)

    axT.add_patch(Circle((0, 0), R_OUT, fc="#bae6fd", alpha=0.25, ec="#0284c7", lw=2.2, zorder=2))
    axT.add_patch(Circle((0, 0), R_IN, fc="#f59e0b", alpha=0.30, ec="#0284c7", lw=1.1, ls="--", zorder=3))
    axT.add_patch(Circle((0, 0), R_JR_IN, fc="white", alpha=1.0, ec="#78350f", lw=1.4, zorder=4))
    axT.axhline(0, color="#94a3b8", lw=0.8, ls="-.", zorder=5)
    axT.axvline(0, color="#94a3b8", lw=0.8, ls="-.", zorder=5)

    # 12x M4 Countersunk Fastener Positions (every 30 deg at R = 340..350 mm, Z = +4.0 mm)
    for k in range(12):
        ang_deg = k * 30.0
        rad = math.radians(ang_deg)
        bx, by = 345.0 * math.cos(rad), 345.0 * math.sin(rad)
        axT.plot([335 * math.cos(rad), 355 * math.cos(rad)],
                 [335 * math.sin(rad), 355 * math.sin(rad)], color="#dc2626", lw=1.6, zorder=8)
        axT.add_patch(Circle((bx, by), 4.5, fc="#dc2626", ec="#7f1d1d", lw=0.7, zorder=9))

    dim_arrow(axT, (-350, -395), (350, -395), "Ø700.00 Outer Shell Circle")
    dim_arrow(axT, (-340, 385), (340, 385), "Ø680.00 Inner Clear Joiner Bore")
    dim_arrow(axT, (388, 0), (388, 346), "R_in = 346.0", offset=(42, 0))
    dim_arrow(axT, (-388, -350), (-388, 0), "R_out = 350.0", offset=(-42, 0))

    callout(axT, (345 * math.cos(math.radians(30)), 345 * math.sin(math.radians(30))),
            (185, 225), "12× DIN 7991 M4 Bolts\n30° Equal Pitch (Z = +4.0)")
    callout(axT, (-343, 0), (-165, -165), "Equatorial Stepped Ring\nOD 692 / ID 680 (6 mm Wall)")
    callout(axT, (0, 0), (0, 60), "Full Internal Void Ø680 mm\n(Free Clear Cavity)")

    axT.set_xlim(-465, 465)
    axT.set_ylim(-440, 430)
    axT.set_aspect("equal")
    axT.set_xlabel("X (mm)")
    axT.set_ylabel("Y (mm)")
    axT.grid(alpha=0.22)

    # ==================================================================
    # 4. DETAIL A: MAGNIFIED EQUATORIAL STEPPED JOINT CROSS-SECTION + SPEC TABLE
    # ==================================================================
    axD = fig.add_subplot(gs[1, 1])
    axD.set_title("DETAIL A — MAGNIFIED EQUATORIAL TONGUE-AND-GROOVE + M4 FLUSH JOINT (R = 337..352 mm)", fontsize=9.8, fontweight="bold", pad=8)

    # Magnified cross-section coordinates: X axis = Radial R (336..353 mm), Y axis = Vertical Z (-12..+14 mm)
    # 1. Joiner_Ring (R = 340.0..346.0, Z = -8.0..+8.0)
    axD.add_patch(Rectangle((340.0, -8.0), 6.0, 16.0, fc="#f59e0b", alpha=0.65, ec="#78350f", lw=1.4, zorder=4, label="Joiner_Ring (R=340..346)"))
    # 2. Lower_Hemisphere wall below Z=0 (R = 346.0..350.0, Z = -12.0..0.0) + Lower Tongue Solid001 (Z = 0..+8)
    axD.add_patch(Rectangle((346.0, -12.0), 4.0, 12.0, fc="#38bdf8", alpha=0.55, ec="#0284c7", lw=1.4, zorder=5, label="Lower_Hemisphere (t=4.0 mm)"))
    # 3. Upper_Hemisphere Outer Groove Wall (R = 346.2..350.0, Z = 0..+9.0) & Wall above Z=+9 (R=346.0..350.0)
    axD.add_patch(Rectangle((346.2, 0.0), 3.8, 9.0, fc="#0ea5e9", alpha=0.45, ec="#0369a1", lw=1.4, zorder=6, label="Upper_Hemisphere (Slip 0.20 mm)"))
    axD.add_patch(Rectangle((346.0, 9.0), 4.0, 5.0, fc="#0ea5e9", alpha=0.45, ec="#0369a1", lw=1.4, zorder=6))

    # 4. Countersunk DIN 7991 M4 Screw Seat (Z = +1.9..+6.1 mm from STEP vertices!)
    screw_poly = Polygon([
        (349.90, 6.1), (348.00, 5.1), (340.0, 5.1), (340.0, 2.9), (348.00, 2.9), (349.90, 1.9)
    ], closed=True, fc="#dc2626", alpha=0.80, ec="#7f1d1d", lw=1.3, zorder=8, label="DIN 7991 M4 Flush Fastener")
    axD.add_patch(screw_poly)
    axD.axhline(0, color="#475569", lw=1.0, ls="-.", zorder=7)
    axD.axhline(4.0, color="#dc2626", lw=0.8, ls=":", zorder=9)

    dim_arrow(axD, (340.0, -10.2), (346.0, -10.2), "Ring = 6.00 mm", fs=7.5)
    dim_arrow(axD, (346.0, -10.2), (350.0, -10.2), "t = 4.00", offset=(0, 0), fs=7.5)
    dim_arrow(axD, (338.2, -8.0), (338.2, 8.0), "H = 16.0", offset=(-0.5, 0), fs=7.5)
    dim_arrow(axD, (351.2, 0.0), (351.2, 9.0), "Groove\nH = 9.0", offset=(0.9, 0), fs=7.5)
    callout(axD, (346.1, 7.5), (342.5, 11.8), "0.20 mm Slip Fit\n(R=346.0 vs 346.2)")
    callout(axD, (349.0, 4.0), (342.8, -4.5), "CSK Seat Ø8.0/Ø4.2\n@ Z = +4.0 mm (1.9..6.1)")

    axD.set_xlim(336.5, 353.5)
    axD.set_ylim(-12.5, 14.5)
    axD.set_xlabel("Radial Distance R from Sphere Center (mm)")
    axD.set_ylabel("Vertical Z Around Equator (mm)")
    axD.legend(loc="upper right", fontsize=7.2)
    axD.grid(alpha=0.25)

    fig.text(
        0.5, 0.02,
        "Official Shell STEP: /home/piyush/Documents/Engg/spet ball/Aegis_PDFSpec_Shell_700mm.step | Lower Hemi: 3,146.2 cm³ | Joiner Ring: 205.6 cm³ | Upper Hemi: 3,038.0 cm³ | Total Vol: 6,389.8 cm³",
        ha="center", fontsize=8.4, color="#334155", style="italic"
    )

    plt.savefig(OUT_PNG, dpi=180)
    plt.close()
    print("Saved Shell Page 1 PNG:", OUT_PNG)

    # ==================================================================
    # PAGE 2: SEPARATED PART-BY-PART 2D SPECIFICATION SHEET
    #   Upper_Hemisphere | Lower_Hemisphere | Joiner_Ring
    # ==================================================================
    fig2 = plt.figure(figsize=(16.5, 11.2), dpi=180, facecolor="white")
    gs2 = fig2.add_gridspec(2, 3, width_ratios=[1, 1, 1], height_ratios=[1.15, 0.95],
                            hspace=0.28, wspace=0.20, left=0.04, right=0.98, top=0.90, bottom=0.07)

    fig2.suptitle(
        "AEGIS-SPHERE SHELL PARTS BREAKDOWN (SEPARATED: UPPER HEMISPHERE · LOWER HEMISPHERE · JOINER RING) — (mm)",
        fontsize=13.5, fontweight="bold", color="#0f172a", y=0.96
    )

    # --- COL 1 TOP: UPPER HEMISPHERE (FRONT SECTION) ---
    axU = fig2.add_subplot(gs2[0, 0])
    axU.set_title("1. UPPER HEMISPHERE (SECTION X–Z)", fontsize=10.5, fontweight="bold", pad=8)
    theta = [math.radians(a) for a in range(0, 181)]
    xo = [R_OUT * math.cos(t) for t in theta]
    zo = [R_OUT * math.sin(t) for t in theta]
    xi = [R_IN * math.cos(t) for t in theta]
    zi = [R_IN * math.sin(t) for t in theta]
    dome_poly = list(zip(xo, zo)) + list(zip(reversed(xi), reversed(zi)))
    axU.add_patch(Polygon(dome_poly, closed=True, fc="#bae6fd", alpha=0.55, ec="#0284c7", lw=2.0, zorder=3))
    for sx in (-1, 1):
        gx = 346.2 if sx == 1 else -350.0
        axU.add_patch(Rectangle((gx, 0.0), 3.8, 9.0, fc="#0ea5e9", alpha=0.80, ec="#0369a1", lw=1.0, zorder=5))
        axU.plot([gx, gx + 3.8], [4.0, 4.0], color="#dc2626", lw=2.2, zorder=7)
    axU.axhline(0, color="#64748b", lw=0.8, ls="-.")
    axU.axvline(0, color="#64748b", lw=0.8, ls="-.")

    dim_arrow(axU, (-350, -45), (350, -45), "Ø700.00 OD (R_out = 350.00)", fs=7.5)
    dim_arrow(axU, (-346.2, -95), (346.2, -95), "Groove ID Ø692.40 (0.20 Slip)", fs=7.5)
    dim_arrow(axU, (395, 0), (395, 350), "Height\n350.00", offset=(36, 0), fs=7.5)
    dim_arrow(axU, (-395, 0), (-395, 9), "Groove\nH = 9.0", offset=(-38, 0), fs=7.5)
    callout(axU, (348, 4), (165, 165), "12× DIN 7991 M4 CSK\n(R=348..349.9, Z=+4.0)", fs=7.2)
    callout(axU, (0, 348), (-155, 250), "Wall t = 4.00 mm\nVol = 3,038.0 cm³", fs=7.2)
    axU.set_xlim(-465, 465); axU.set_ylim(-145, 405); axU.set_aspect("equal")
    axU.set_xlabel("X (mm)"); axU.set_ylabel("Z (mm)"); axU.grid(alpha=0.22)

    # --- COL 1 BOTTOM: UPPER HEMISPHERE (TOP VIEW) ---
    axUT = fig2.add_subplot(gs2[1, 0])
    axUT.set_title("1b. UPPER HEMISPHERE (BOTTOM GROOVE PLAN)", fontsize=9.8, fontweight="bold", pad=6)
    axUT.add_patch(Circle((0, 0), R_OUT, fc="#bae6fd", alpha=0.35, ec="#0284c7", lw=2.0))
    axUT.add_patch(Circle((0, 0), 346.2, fc="white", ec="#0369a1", lw=1.1, ls="--"))
    for k in range(12):
        rad = math.radians(k * 30.0)
        axUT.add_patch(Circle((348.1 * math.cos(rad), 348.1 * math.sin(rad)), 4.2, fc="#dc2626", ec="#7f1d1d", lw=0.6))
    axUT.axhline(0, color="#94a3b8", lw=0.7, ls="-."); axUT.axvline(0, color="#94a3b8", lw=0.7, ls="-.")
    dim_arrow(axUT, (-350, -395), (350, -395), "Ø700.00 OD / Ø692.40 Groove ID", fs=7.3)
    callout(axUT, (348 * math.cos(math.radians(30)), 348 * math.sin(math.radians(30))), (0, 110), "12× CSK Ø8.0/Ø4.2\n30° Pitch (Flange Z=0..+9)", fs=7.2)
    axUT.set_xlim(-440, 440); axUT.set_ylim(-435, 410); axUT.set_aspect("equal")
    axUT.set_xlabel("X (mm)"); axUT.set_ylabel("Y (mm)"); axUT.grid(alpha=0.22)

    # --- COL 2 TOP: LOWER HEMISPHERE (FRONT SECTION) ---
    axL = fig2.add_subplot(gs2[0, 1])
    axL.set_title("2. LOWER HEMISPHERE + TONGUE (SECTION X–Z)", fontsize=10.5, fontweight="bold", pad=8)
    thetaL = [math.radians(a) for a in range(180, 361)]
    xoL = [R_OUT * math.cos(t) for t in thetaL]
    zoL = [R_OUT * math.sin(t) for t in thetaL]
    xiL = [R_IN * math.cos(t) for t in thetaL]
    ziL = [R_IN * math.sin(t) for t in thetaL]
    axL.add_patch(Polygon(list(zip(xoL, zoL)) + list(zip(reversed(xiL), reversed(ziL))),
                          closed=True, fc="#7dd3fc", alpha=0.55, ec="#0284c7", lw=2.0, zorder=3))
    for sx in (-1, 1):
        tx = 340.0 if sx == 1 else -346.0
        axL.add_patch(Rectangle((tx, 0.0), 6.0, 8.0, fc="#0369a1", alpha=0.85, ec="#0c4a6e", lw=1.0, zorder=5))
        axL.plot([tx, tx + 6.0], [4.0, 4.0], color="#dc2626", lw=2.2, zorder=7)
    axL.axhline(0, color="#64748b", lw=0.8, ls="-.")
    axL.axvline(0, color="#64748b", lw=0.8, ls="-.")

    dim_arrow(axL, (-346, 55), (346, 55), "Tongue OD Ø692.00 (R = 346.0)", fs=7.5)
    dim_arrow(axL, (-340, 115), (340, 115), "Collar Bore Ø680.00 (R = 340.0)", fs=7.5)
    dim_arrow(axL, (395, -350), (395, 8), "Total H\n358.00", offset=(36, 0), fs=7.5)
    dim_arrow(axL, (-395, 0), (-395, 8), "Tongue\nH = 8.0", offset=(-38, 0), fs=7.5)
    callout(axL, (343, 4), (165, -165), "Stepped Collar t = 6.0 mm\n12× M4 Thru (Z=+4.0)", fs=7.2)
    callout(axL, (0, -348), (-145, -245), "Bowl Wall t = 4.00 mm\nTotal Vol = 3,146.2 cm³", fs=7.2)
    axL.set_xlim(-465, 465); axL.set_ylim(-405, 165); axL.set_aspect("equal")
    axL.set_xlabel("X (mm)"); axL.set_ylabel("Z (mm)"); axL.grid(alpha=0.22)

    # --- COL 2 BOTTOM: LOWER HEMISPHERE (TOP PLAN) ---
    axLT = fig2.add_subplot(gs2[1, 1])
    axLT.set_title("2b. LOWER HEMISPHERE (TOP STEPPED TONGUE PLAN)", fontsize=9.8, fontweight="bold", pad=6)
    axLT.add_patch(Circle((0, 0), R_OUT, fc="#bae6fd", alpha=0.25, ec="#0284c7", lw=1.6))
    axLT.add_patch(Circle((0, 0), R_IN, fc="#0369a1", alpha=0.45, ec="#0c4a6e", lw=1.4))
    axLT.add_patch(Circle((0, 0), R_JR_IN, fc="white", ec="#0c4a6e", lw=1.2))
    for k in range(12):
        rad = math.radians(k * 30.0)
        axLT.add_patch(Circle((343.0 * math.cos(rad), 343.0 * math.sin(rad)), 4.2, fc="#dc2626", ec="#7f1d1d", lw=0.6))
    axLT.axhline(0, color="#94a3b8", lw=0.7, ls="-."); axLT.axvline(0, color="#94a3b8", lw=0.7, ls="-.")
    dim_arrow(axLT, (-340, -395), (340, -395), "ID Ø680.0 / Tongue OD Ø692.0 / Shell Ø700.0", fs=7.1)
    callout(axLT, (0, 343), (0, 110), "Tongue Ring Z = 0..+8 mm\nRadial Wall 6.00 mm", fs=7.2)
    axLT.set_xlim(-440, 440); axLT.set_ylim(-435, 410); axLT.set_aspect("equal")
    axLT.set_xlabel("X (mm)"); axLT.set_ylabel("Y (mm)"); axLT.grid(alpha=0.22)

    # --- COL 3 TOP: JOINER RING (SEPARATED FRONT CUTAWAY + SPEC SUMMARY) ---
    axJ = fig2.add_subplot(gs2[0, 2])
    axJ.set_title("3. JOINER RING COLLAR (SECTION X–Z)", fontsize=10.5, fontweight="bold", pad=8)
    for sx in (-1, 1):
        rx = 340.0 if sx == 1 else -346.0
        axJ.add_patch(Rectangle((rx, -8.0), 6.0, 16.0, fc="#f59e0b", alpha=0.80, ec="#78350f", lw=1.3, zorder=5))
        axJ.plot([rx, rx + 6.0], [4.0, 4.0], color="#dc2626", lw=2.2, zorder=7)
    axJ.plot([-346, 346], [8, 8], color="#b45309", lw=1.0, zorder=3)
    axJ.plot([-346, 346], [-8, -8], color="#b45309", lw=1.0, zorder=3)
    axJ.plot([-340, 340], [8, 8], color="#78350f", lw=1.0, ls=":", zorder=3)
    axJ.axhline(0, color="#64748b", lw=0.8, ls="-.")
    axJ.axvline(0, color="#64748b", lw=0.8, ls="-.")

    dim_arrow(axJ, (-346, 48), (346, 48), "Joiner OD Ø692.00 (R = 346.0)", fs=7.5)
    dim_arrow(axJ, (-340, -48), (340, -48), "Joiner ID Ø680.00 (R = 340.0)", fs=7.5)
    dim_arrow(axJ, (388, -8), (388, 8), "H = 16", offset=(36, 0), fs=7.5)
    dim_arrow(axJ, (-388, 0), (-388, 4), "Z=+4", offset=(-34, 0), fs=7.5)

    jr_box = (
        "PART-BY-PART TOLERANCE & MATERIAL SUMMARY\n"
        "────────────────────────────────────────────────\n"
        "• Upper_Hemisphere (Polycarbonate, t = 4.00 mm)\n"
        "  OD Ø700.0 | ID Ø692.0 | Groove Ø692.4×9.0 mm\n"
        "  Vol: 3,038.0 cm³ (~3.65 kg @ 1.20 g/cm³)\n\n"
        "• Lower_Hemisphere + Collar (PC, t = 4.00 mm)\n"
        "  OD Ø700.0 | ID Ø692.0 | Tongue Ø692.0×8.0 mm\n"
        "  Vol: 3,146.2 cm³ (Bowl 3,043.7 + Lip 102.4)\n\n"
        "• Joiner_Ring (Carbon-PETG / Al / PC, t = 6.00 mm)\n"
        "  OD Ø692.0 | ID Ø680.0 | Height 16.00 mm\n"
        "  12× M4 Inserts @ Z=+4.0 | Vol: 205.6 cm³"
    )
    axJ.text(0.5, 0.04, jr_box, transform=axJ.transAxes, ha="center", va="bottom",
             fontsize=7.3, fontfamily="DejaVu Sans Mono", color="#0f172a",
             bbox=dict(boxstyle="round,pad=0.45", fc="#fffbeb", ec="#d97706", lw=1.1))
    axJ.set_xlim(-455, 455); axJ.set_ylim(-290, 115)
    axJ.set_xlabel("X (mm)"); axJ.set_ylabel("Z (mm)"); axJ.grid(alpha=0.22)

    # --- COL 3 BOTTOM: JOINER RING (TOP PLAN) ---
    axJT = fig2.add_subplot(gs2[1, 2])
    axJT.set_title("3b. JOINER RING COLLAR (TOP PLAN VIEW)", fontsize=9.8, fontweight="bold", pad=6)
    axJT.add_patch(Circle((0, 0), R_IN, fc="#f59e0b", alpha=0.50, ec="#78350f", lw=1.8))
    axJT.add_patch(Circle((0, 0), R_JR_IN, fc="white", ec="#78350f", lw=1.4))
    for k in range(12):
        rad = math.radians(k * 30.0)
        bx, by = 343.0 * math.cos(rad), 343.0 * math.sin(rad)
        axJT.add_patch(Circle((bx, by), 4.5, fc="#dc2626", ec="#7f1d1d", lw=0.7))
    axJT.axhline(0, color="#94a3b8", lw=0.7, ls="-."); axJT.axvline(0, color="#94a3b8", lw=0.7, ls="-.")
    dim_arrow(axJT, (-346, -395), (346, -395), "Joiner OD Ø692.0 / ID Ø680.0 (6.0 Wall)", fs=7.2)
    callout(axJT, (343 * math.cos(math.radians(60)), 343 * math.sin(math.radians(60))), (0, 80), "12× Ø4.8 mm M4 Insert Bores\n30° Pitch · Z = +4.0 mm", fs=7.2)
    axJT.set_xlim(-440, 440); axJT.set_ylim(-435, 410); axJT.set_aspect("equal")
    axJT.set_xlabel("X (mm)"); axJT.set_ylabel("Y (mm)"); axJT.grid(alpha=0.22)

    fig2.text(
        0.5, 0.02,
        "Page 2 — Separated Shell Subcomponents from Aegis_PDFSpec_Shell_700mm.step | Slip Fit Clearance: 0.20 mm | Fasteners: 12× DIN 7991 M4×12 Flush + Loctite 243",
        ha="center", fontsize=8.4, color="#334155", style="italic"
    )

    plt.savefig(OUT_PNG_P2, dpi=180)
    plt.close()
    print("Saved Shell Page 2 PNG:", OUT_PNG_P2)

    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    @page {{ size: A3 landscape; margin: 6mm; }}
    body {{ margin: 0; padding: 0; text-align: center; }}
    img {{ width: 100%; height: auto; display: block; }}
    .pb {{ page-break-before: always; }}
    </style></head><body>
    <img src="file://{OUT_PNG}" />
    <div class="pb"></div>
    <img src="file://{OUT_PNG_P2}" />
    </body></html>"""
    weasyprint.HTML(string=html, base_url="/").write_pdf(OUT_PDF)
    print("Saved 2-Page Shell 2D PDF:", OUT_PDF)


if __name__ == "__main__":
    main()
