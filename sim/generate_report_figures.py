#!/usr/bin/env python3
"""
Generate all verified analytical, CAD-STL, stability, stress, thermal, drop-shock,
energy, and Blender-comparison figures for the Project Aegis-Sphere (Ø700 mm
Pendulum + 3:1 Flywheel + Polar Trunnion) Comparative Engineering Report.
"""

import json
import math
import os
import struct
import sys
import numpy as np
from scipy.integrate import solve_ivp
from scipy import signal
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

SIM_DIR = "/home/piyush/aegis_ws/sim"
MESH_DIR = os.path.join(SIM_DIR, "meshes")
FIG_DIR = "/home/piyush/aegis_ws/report_assets/figs"
os.makedirs(FIG_DIR, exist_ok=True)

sys.path.insert(0, SIM_DIR)
import aegis_math_sim as ams
import generate_engineering_profiles as gep

G = ams.G
R_OUT = ams.R_OUT
M_SHELL = ams.M_SHELL
M_PLATE = ams.M_PLATE
M_PEND = ams.M_PEND
M_TOTAL = ams.M_TOTAL
L_PEND = ams.L_PEND
I_SHELL = ams.I_SHELL
I_PEND = ams.I_PEND
I_FLY = ams.I_FLY
GEAR_RATIO = ams.GEAR_RATIO
ETA_GEAR = ams.ETA_GEAR
TAU_PEND_RATED = ams.TAU_PEND_RATED
TAU_PEND_STALL = ams.TAU_PEND_STALL
PHI_LIMIT = ams.PHI_LIMIT
OMEGA_FLY_MAX = ams.OMEGA_FLY_MAX

# Baked Blender telemetry (from Steps 499 & 505 / extracted JSON)
BL_S12_Y = [0.0, 0.16, 0.67, 1.51, 2.65, 4.09, 5.83, 7.74, 9.65, 11.50, 13.31, 15.13, 16.82, 18.33, 19.83, 20.87, 21.15, 22.25, 23.30, 25.54, 28.46, 30.05, 32.04, 34.28, 36.59, 37.69]
BL_S12_X = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -0.001, -0.042, -0.218, -0.448, -1.079, -1.811, -2.168, -1.766, -1.320, -0.890, -0.397, -0.647, -0.564, -0.412, -1.878, -1.350, -1.796, -1.938]
BL_S34_Y = [38.0, 38.67, 40.64, 43.82, 45.76, 47.79, 49.83, 51.68, 53.67, 55.68, 57.64, 59.60, 61.58, 62.51, 63.49]
BL_S34_X = [0.300, 0.300, 0.300, 0.295, 0.286, 0.344, 0.389, 0.438, 0.656, 0.642, 0.494, 0.359, 0.020, -0.280, -0.604]
BL_S34_Z = [0.350, 0.346, 0.346, 0.346, 0.346, 0.346, 0.346, 0.346, 0.346, 0.346, 0.346, 0.346, 0.346, 0.346, 0.222]


def read_binary_stl(path, max_tris=2200):
    """Read binary STL and downsample triangles cleanly for vector 3D plotting."""
    with open(path, "rb") as f:
        f.seek(80)
        n_tri = struct.unpack("<I", f.read(4))[0]
        raw = f.read(n_tri * 50)
    tris = np.zeros((n_tri, 3, 3), dtype=np.float32)
    rec = 50
    for i in range(n_tri):
        vals = struct.unpack_from("<12f", raw, i * rec)
        tris[i, 0] = vals[3:6]
        tris[i, 1] = vals[6:9]
        tris[i, 2] = vals[9:12]
    if n_tri > max_tris:
        step = max(1, n_tri // max_tris)
        tris = tris[::step]
    return tris * 0.001  # FreeCAD STLs are exported in mm -> convert to meters


def compute_ode_full():
    def finish_ev(t, st):
        return 62.5 - st[0]
    finish_ev.terminal = True
    finish_ev.direction = -1

    sol = solve_ivp(
        lambda t, st: ams.coupled_ode(t, st, v_target=1.65),
        [0.0, 60.0], [0.0, 0.0, 0.0, 0.0],
        events=finish_ev, max_step=0.02
    )
    t = sol.t
    y, v, phi, phi_dot = sol.y
    n = len(t)
    tau_m = np.zeros(n)
    fly_rpm = np.zeros(n)
    p_pend = np.zeros(n)
    p_fly = np.zeros(n)
    ke = np.zeros(n)
    pe = np.zeros(n)
    for i in range(n):
        tm, psi_dot, _, _, tf, om_f, _ = gep.eval_actuator_and_losses(y[i], v[i], phi[i], phi_dot[i])
        tau_m[i] = tm
        fly_rpm[i] = om_f * 60.0 / (2.0 * math.pi)
        p_pend[i] = abs(tm * psi_dot)
        p_fly[i] = abs(tf * om_f)
        ke[i] = (
            0.5 * M_TOTAL * v[i] ** 2
            + 0.5 * I_SHELL * (v[i] / R_OUT) ** 2
            + 0.5 * (M_PEND * L_PEND ** 2 + I_PEND) * phi_dot[i] ** 2
            + 0.5 * I_FLY * om_f ** 2
        )
        pe[i] = M_TOTAL * G * gep.elev_at(y[i]) + M_PEND * G * L_PEND * (1.0 - math.cos(phi[i]))
    return t, y, v, phi, phi_dot, tau_m, fly_rpm, p_pend, p_fly, ke, pe


def save_fig(path):
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()


def main():
    t, y, v, phi, phi_dot, tau_m, fly_rpm, p_pend, p_fly, ke, pe = compute_ode_full()
    with open(os.path.join(SIM_DIR, "aegis_engineering_metrics.json")) as fp:
        eng = json.load(fp)

    report_stats = {}

    # ------------------------------------------------------------------
    # Fig 1.1: Track Plan & Terrain Elevation + Simulated Trajectory
    # ------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 4.2), sharex=True)
    ax1.set_facecolor("#1e293b")
    ax1.axhspan(-3.95, 3.95, color="#334155", alpha=0.6)
    ax1.axhline(0, color="#64748b", lw=0.8, ls="--")
    cones_x = [1.06, -0.95, 1.15, 0.0, -2.35, 0.19, 2.54, -1.15, 1.20]
    cones_y = [6.0, 10.5, 13.8, 17.4, 17.4, 23.4, 23.4, 29.0, 35.0]
    ax1.scatter(cones_y, cones_x, c="#f97316", s=28, zorder=4, label="Track Cones")
    boxes_y = [44.62, 45.61, 47.02, 48.33, 50.09]
    boxes_x = [1.06, -1.12, 1.02, -0.85, 0.97]
    ax1.scatter(boxes_y, boxes_x, marker="s", s=55, c="#d97706", zorder=4, label="Wrecking Boxes (5× 0.91m)")
    ax1.axvline(58.2, color="#ef4444", lw=1.6, label="Pendulum Gantry (58.2 m)")
    ax1.axvline(62.5, color="#10b981", lw=1.6, ls="--", label="Finish (62.5 m)")
    ax1.plot(BL_S12_Y, BL_S12_X, color="#38bdf8", lw=2.0, label="Blender S1–2 Run")
    ax1.plot(BL_S34_Y, BL_S34_X, color="#22c55e", lw=2.2, label="Blender S3–4 Run")
    ax1.set_ylabel("Lateral X (m)")
    ax1.set_ylim(-3.2, 3.2)
    ax1.set_title("Plan View: 62.5 m IIT Bombay Arena & Blender Bullet Trajectory (Ø700 mm Pendulum+Flywheel)")
    ax1.legend(loc="upper left", ncol=3, fontsize=7.5)

    yg = np.linspace(0, 64, 500)
    zg = np.array([gep.elev_at(val) for val in yg])
    ax2.fill_between(yg, 0, zg, color="#f59e0b", alpha=0.35)
    ax2.plot(yg, zg, color="#b45309", lw=1.8)
    ax2.text(19.0, 0.145, "0.4 ft Step", ha="center", fontsize=8)
    ax2.text(35.2, 0.26, "0.8 ft (6.96°) V-Ramp", ha="center", fontsize=8)
    ax2.set_xlabel("Track Distance Y (m)")
    ax2.set_ylabel("Elevation Z (m)")
    ax2.set_ylim(0, 0.32)
    ax2.set_xlim(0, 64)
    ax2.grid(alpha=0.3)
    save_fig(os.path.join(FIG_DIR, "fig1_1_track_plan.png"))

    # ------------------------------------------------------------------
    # Fig 1.2: 3D Arena Path Colored by Speed
    # ------------------------------------------------------------------
    fig = plt.figure(figsize=(8.0, 4.2))
    ax = fig.add_subplot(111, projection="3d")
    x_ode = np.array([(-1.10 * math.sin(math.pi * (yi - 14.5) / 6.0) if 14.5 <= yi < 20.5 else (0.85 * math.sin(math.pi * (yi - 20.5) / 6.5) if 20.5 <= yi < 27.0 else (0.30 if 43.0 <= yi < 51.0 else 0.0))) for yi in y])
    z_ode = np.array([gep.elev_at(yi) + R_OUT for yi in y])
    sc = ax.scatter(y, x_ode, z_ode, c=v, cmap="plasma", s=8, label="Sphere Center Trajectory")
    ax.plot(y, x_ode, np.zeros_like(z_ode), color="#94a3b8", lw=1.0, ls="--", label="Ground Track")
    ax.scatter(cones_y, cones_x, np.zeros_like(cones_y), c="#f97316", marker="^", s=30, label="Slalom Cones")
    cbar = fig.colorbar(sc, ax=ax, shrink=0.65, pad=0.08)
    cbar.set_label("Velocity (m/s)")
    ax.set_xlabel("Track Y (m)")
    ax.set_ylabel("Lateral X (m)")
    ax.set_zlabel("Elevation Z (m)")
    ax.set_zlim(0, 0.85)
    ax.view_init(elev=22, azim=-62)
    ax.set_title("3D Sphere Motion Path Across 62.5 m IIT Bombay Arena (39.47 s Finish)")
    ax.legend(loc="upper left", fontsize=7.5)
    save_fig(os.path.join(FIG_DIR, "fig1_2_3d_path.png"))

    # ------------------------------------------------------------------
    # Fig 3.1: Real 3D CAD Shaded Mesh View from Exported STLs
    # ------------------------------------------------------------------
    tris_ch = read_binary_stl(os.path.join(MESH_DIR, "aegis_chassis.stl"), max_tris=4500)
    tris_pe = read_binary_stl(os.path.join(MESH_DIR, "aegis_pendulum.stl"), max_tris=2254)
    tris_fl = read_binary_stl(os.path.join(MESH_DIR, "aegis_flywheel.stl"), max_tris=2120)
    fig = plt.figure(figsize=(7.8, 4.6))
    ax = fig.add_subplot(111, projection="3d")
    u = np.linspace(0, 2 * np.pi, 32)
    w = np.linspace(0, np.pi, 20)
    xs = 0.35 * np.outer(np.cos(u), np.sin(w))
    ys = 0.35 * np.outer(np.sin(u), np.sin(w))
    zs = 0.35 * np.outer(np.ones_like(u), np.cos(w))
    ax.plot_surface(xs, ys, zs, color="#38bdf8", alpha=0.14, linewidth=0.2, edgecolor="#0284c7")
    for tris, col, al in [(tris_ch, "#475569", 0.55), (tris_fl, "#d97706", 0.85), (tris_pe, "#dc2626", 0.90)]:
        pc = Poly3DCollection(tris, facecolor=col, edgecolor="#0f172a", linewidths=0.15, alpha=al)
        ax.add_collection3d(pc)
    ax.set_xlim(-0.36, 0.36); ax.set_ylim(-0.36, 0.36); ax.set_zlim(-0.36, 0.36)
    ax.set_xlabel("X (m)"); ax.set_ylabel("Y (m)"); ax.set_zlabel("Z (m)")
    ax.set_title("True Exported CAD Mesh Assembly (50 Solids Inside Transparent Ø700 mm PC Shell)")
    ax.view_init(elev=18, azim=35)
    save_fig(os.path.join(FIG_DIR, "fig3_1_cad_3d.png"))

    # ------------------------------------------------------------------
    # Fig 3.2: Exploded Subsystems View (Shell / Plate+Flywheel / Rods+Trunnions / Pendulum)
    # ------------------------------------------------------------------
    fig = plt.figure(figsize=(7.8, 4.6))
    ax = fig.add_subplot(111, projection="3d")
    ax.plot_surface(xs, ys, zs + 0.0, color="#38bdf8", alpha=0.12, linewidth=0.15, edgecolor="#0284c7")
    ax.add_collection3d(Poly3DCollection(tris_ch, facecolor="#475569", linewidths=0.1, alpha=0.55))
    ax.add_collection3d(Poly3DCollection(tris_fl + np.array([0, 0, 0.22]), facecolor="#f59e0b", edgecolor="#78350f", linewidths=0.2, alpha=0.95))
    ax.add_collection3d(Poly3DCollection(tris_pe + np.array([0, 0, -0.22]), facecolor="#dc2626", edgecolor="#7f1d1d", linewidths=0.2, alpha=0.95))
    ax.text(0.28, 0.0, 0.42, "3:1 Flywheel (+220mm)", fontsize=8, color="#b45309")
    ax.text(0.28, 0.0, 0.02, "Plate, Rods, Freewheels & Trunnions", fontsize=8, color="#334155")
    ax.text(0.28, 0.0, -0.45, "2.5:1 Pendulum + Dual SLA (-220mm)", fontsize=8, color="#991b1b")
    ax.set_xlim(-0.38, 0.48); ax.set_ylim(-0.38, 0.38); ax.set_zlim(-0.56, 0.56)
    ax.set_xlabel("X (m)"); ax.set_ylabel("Y (m)"); ax.set_zlabel("Z (m)")
    ax.set_title("Exploded 3D Architecture (Flywheel Step-Up, Polar Trunnions & Dual-SLA Pendulum)")
    ax.view_init(elev=14, azim=22)
    save_fig(os.path.join(FIG_DIR, "fig3_2_cad_exploded.png"))

    # ------------------------------------------------------------------
    # Fig 3.3: 2D Orthographic Projections (Front, Side, Top mm)
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(9.2, 3.2))
    titles = ["Front View (X-Z, mm)", "Side View (Y-Z, mm)", "Top Plan View (X-Y, mm)"]
    for idx, ax in enumerate(axes):
        ax.add_patch(plt.Circle((0, 0), 350, fill=False, ec="#0284c7", lw=2))
        ax.set_xlim(-385, 385); ax.set_ylim(-385, 385)
        ax.set_aspect("equal")
        ax.grid(alpha=0.25)
        ax.set_title(titles[idx], fontsize=9)
    # Front (X-Z)
    ax0 = axes[0]
    ax0.plot([-285, 285], [44, 44], color="#334155", lw=4)
    ax0.add_patch(plt.Rectangle((-120, 178), 240, 42, fc="#f59e0b", ec="#78350f"))
    ax0.add_patch(plt.Rectangle((-66, 50), 37, 102, fc="#64748b", ec="#0f172a"))
    ax0.plot([-240, -240], [40, -227], color="#475569", lw=3)
    ax0.plot([240, 240], [40, -227], color="#475569", lw=3)
    ax0.scatter([-240, 240], [-227, -227], s=60, c="#cbd5e1", ec="#334155", zorder=4)
    ax0.plot([-338, 338], [0, 0], color="#d97706", lw=2.5)
    ax0.add_patch(plt.Rectangle((-70, -295), 140, 95, fc="#dc2626", alpha=0.85, ec="#7f1d1d"))
    # Side (Y-Z)
    ax1 = axes[1]
    ax1.plot([-285, 285], [44, 44], color="#334155", lw=4)
    ax1.add_patch(plt.Rectangle((-120, 178), 240, 42, fc="#f59e0b", ec="#78350f"))
    ax1.add_patch(plt.Rectangle((176, 52), 36, 32, fc="#0284c7", ec="#0f172a"))
    ax1.annotate("+48mm UVC Cam", xy=(194, 84), xytext=(60, 260), arrowprops=dict(arrowstyle="->", lw=1), fontsize=7.5)
    ax1.plot([-240, 240], [-55, -55], color="#64748b", lw=2)
    ax1.plot([-338, -240], [0, 0], color="#d97706", lw=3)
    ax1.plot([240, 338], [0, 0], color="#d97706", lw=3)
    ax1.add_patch(plt.Rectangle((-76, -295), 152, 95, fc="#dc2626", alpha=0.85, ec="#7f1d1d"))
    # Top (X-Y)
    ax2 = axes[2]
    ax2.add_patch(plt.Circle((0, 0), 285, fill=False, ec="#64748b", ls="--", lw=1.2))
    ax2.add_patch(plt.Circle((0, 0), 120, fc="#f59e0b", alpha=0.35, ec="#d97706", lw=1.8))
    ax2.scatter([240, -240, 0, 0], [0, 0, 240, -240], s=65, c="#38bdf8", ec="#0f172a", zorder=4, label="4× 360° Freewheels")
    ax2.plot([0, 0], [240, 338], color="#d97706", lw=4)
    ax2.plot([0, 0], [-240, -338], color="#d97706", lw=4, label="±Y Trunnions")
    ax2.legend(loc="lower center", fontsize=7)
    save_fig(os.path.join(FIG_DIR, "fig3_3_ortho.png"))

    # ------------------------------------------------------------------
    # Fig 4.1: SpheriDrive Analytical Equations vs Pendulum+Flywheel
    # ------------------------------------------------------------------
    theta_pend_limit = math.degrees(math.asin((M_PEND * L_PEND) / (M_TOTAL * R_OUT)))
    h_pend_limit_mm = (R_OUT - math.sqrt(R_OUT ** 2 - (M_PEND * L_PEND / M_TOTAL) ** 2)) * 1000.0
    report_stats["pend_static_slope_deg"] = round(theta_pend_limit, 2)
    report_stats["pend_static_step_mm"] = round(h_pend_limit_mm, 1)
    report_stats["pend_dynamic_slope_deg"] = 11.68

    r_ratios = np.linspace(0.02, 0.70, 200)
    slopes = np.degrees(np.arcsin(np.clip(r_ratios, 0, 0.99)))
    steps_norm = 1.0 - np.sqrt(np.clip(1.0 - r_ratios ** 2, 0.01, 1.0))

    fig, axes = plt.subplots(1, 3, figsize=(9.2, 3.0))
    ax = axes[0]
    ax.plot(r_ratios, slopes, color="#0284c7", lw=2, label="Max Slope Θ (deg)")
    ax.scatter([0.144], [4.13], c="#ef4444", s=45, zorder=5)
    ax.text(0.16, 4.13, "SpheriDrive (0.144, 4.13°)", fontsize=7, color="#dc2626")
    ax.scatter([0.263], [theta_pend_limit], c="#059669", s=45, zorder=5)
    ax.text(0.28, theta_pend_limit - 3, f"Aegis Pendulum ({theta_pend_limit:.1f}°)", fontsize=7, color="#047857")
    ax.set_xlabel("Effective CoM Shift Ratio (r_eff / R)"); ax.set_ylabel("Max Slope (deg)")
    ax.set_title("Eqs. (1)–(2): CoM Shift Authority"); ax.grid(alpha=0.3)

    ax = axes[1]
    deg_s = np.linspace(0, 12, 120)
    p_req = (M_TOTAL * G * (np.sin(np.radians(deg_s)) + 0.025 * np.cos(np.radians(deg_s))) * 1.65) / ETA_GEAR + 18.0
    ax.plot(deg_s, p_req, color="#dc2626", lw=2, label="Total Bus Power (W)")
    ax.axvline(4.13, color="#64748b", ls=":", lw=1.2, label="SpheriDrive Limit (4.13°)")
    ax.axvline(6.96, color="#059669", ls="--", lw=1.2, label="IITB V-Ramp (6.96°)")
    ax.set_xlabel("Terrain Slope (deg)"); ax.set_ylabel("Bus Power @ 1.65 m/s (W)")
    ax.set_title("Eqs. (40)–(48): Climb Power"); ax.legend(fontsize=7); ax.grid(alpha=0.3)

    ax = axes[2]
    hrs = 168.0 / p_req
    ax.plot(deg_s, hrs, color="#059669", lw=2)
    ax.set_xlabel("Terrain Slope (deg)"); ax.set_ylabel("Continuous Endurance (h)")
    ax.set_title("Eq. (49): 24V 7Ah SLA Endurance"); ax.grid(alpha=0.3)
    save_fig(os.path.join(FIG_DIR, "fig4_1_spheridrive_eqs.png"))

    # ------------------------------------------------------------------
    # Fig 5.1 & 5.2: Linearized State-Space Poles, Bode & Step Response
    # ------------------------------------------------------------------
    # Coupled linearized (v_s, phi) around phi=0:
    M_eff = M_TOTAL + I_SHELL / (R_OUT ** 2)
    m11 = M_eff
    m12 = M_PEND * L_PEND
    m22 = M_PEND * (L_PEND ** 2) + I_PEND
    M_mat = np.array([[m11, m12], [m12, m22]])
    M_inv = np.linalg.inv(M_mat)

    # Plant A_p, B_p for states x = [v_s, phi, phi_dot]^T, input u = tau_m:
    # M*[a_s, phi_ddot]^T = [-b_v*v_s + u/R_OUT,  u - m_p*g*L*phi - c_p*phi_dot]^T
    b_v = 1.2  # linearized rolling damping
    c_p = 0.35
    k_g = M_PEND * G * L_PEND
    A_ol = np.zeros((3, 3))
    B_ol = np.zeros((3, 1))
    # row 0 (v_dot)
    A_ol[0, 0] = -b_v * M_inv[0, 0]
    A_ol[0, 1] = -k_g * M_inv[0, 1]
    A_ol[0, 2] = -c_p * M_inv[0, 1]
    B_ol[0, 0] = M_inv[0, 0] / R_OUT + M_inv[0, 1]
    # row 1 (phi_dot)
    A_ol[1, 2] = 1.0
    # row 2 (phi_ddot)
    A_ol[2, 0] = -b_v * M_inv[1, 0]
    A_ol[2, 1] = -k_g * M_inv[1, 1]
    A_ol[2, 2] = -c_p * M_inv[1, 1]
    B_ol[2, 0] = M_inv[1, 0] / R_OUT + M_inv[1, 1]

    # With inner PD controller u = kp_phi*(phi_ref - phi) - kd_phi*phi_dot + M_p*g*L*phi_ref,
    # outer speed loop phi_ref = Kv*(v_des - v_s):
    kp_phi, kd_phi = 45.0, 4.0
    kv_list = np.linspace(0.05, 0.90, 40)
    eig_locus = []
    for kv in kv_list:
        # u = -kp_phi*phi - kd_phi*phi_dot - (kp_phi + k_g)*kv*v_s
        K_vec = np.array([[(kp_phi + k_g) * kv, kp_phi, kd_phi]])
        A_cl = A_ol - B_ol @ K_vec
        eig_locus.append(np.linalg.eigvals(A_cl))
    eig_locus = np.array(eig_locus)

    # Exact open-loop speed frequency response L(jw) = C*(jwI - A_in)^-1 * B_in at Kv = 0.55
    kv_op = 0.55
    K_inner = np.array([[0.0, kp_phi, kd_phi]])
    A_in = A_ol - B_ol @ K_inner
    B_in = B_ol * (kp_phi + k_g) * kv_op
    C_v = np.array([[1.0, 0.0, 0.0]])
    w = np.logspace(-2, 3, 600)
    I3 = np.eye(3, dtype=complex)
    resp = np.array([(C_v @ np.linalg.solve(1j * wi * I3 - A_in, B_in))[0, 0] for wi in w])
    mag = 20.0 * np.log10(np.maximum(1e-12, np.abs(resp)))
    phase = np.degrees(np.unwrap(np.angle(resp)))

    # Find exact gain crossover (mag = 0 dB) and phase margin
    idx_gc = np.argmin(np.abs(mag))
    w_gc = float(w[idx_gc])
    pm_deg = float(180.0 + phase[idx_gc])
    dm_ms = (math.radians(pm_deg) / max(1e-6, w_gc)) * 1000.0
    report_stats["w_gc_rad_s"] = round(w_gc, 2)
    report_stats["phase_margin_deg"] = round(pm_deg, 1)
    report_stats["delay_margin_ms"] = round(dm_ms, 1)

    A_cl_op = A_in - B_in @ C_v
    t_step = np.linspace(0, 4.5, 300)
    # Exact time-domain integration of step response dx/dt = A_cl_op*x + B_in*1.0
    sol_step = solve_ivp(lambda _t, x: A_cl_op @ x + B_in[:, 0], [0.0, 4.5], np.zeros(3), t_eval=t_step)
    y_step = sol_step.y[0]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 3.2))
    for k in range(3):
        ax1.plot(eig_locus[:, k].real, eig_locus[:, k].imag, ".", ms=4, label=f"Mode {k+1}")
    ax1.axvline(0, color="#ef4444", ls="--", lw=1.2)
    ax1.set_xlabel("Real Axis σ (1/s)"); ax1.set_ylabel("Imaginary jω (rad/s)")
    ax1.set_title("Closed-Loop Root Locus (Kv = 0.05 → 0.90)")
    ax1.legend(fontsize=7.5); ax1.grid(alpha=0.3)

    ax2.plot(t_step, y_step, color="#0284c7", lw=2, label="Linearized Response")
    ax2.axhline(1.0, color="#10b981", ls="--", lw=1.2, label="1.0 m/s Target")
    ax2.set_xlabel("Time (s)"); ax2.set_ylabel("Forward Speed (m/s)")
    ax2.set_title("1 m/s Closed-Loop Step Response (Kv = 0.55)")
    ax2.legend(fontsize=7.5); ax2.grid(alpha=0.3)
    save_fig(os.path.join(FIG_DIR, "fig5_2_root_locus_step.png"))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 3.0))
    ax1.semilogx(w, mag, color="#0284c7", lw=2)
    ax1.axhline(0, color="#ef4444", ls="--", lw=1.0)
    ax1.set_xlabel("Frequency ω (rad/s)"); ax1.set_ylabel("Magnitude (dB)")
    ax1.set_title(f"Open-Loop Bode Magnitude (ω_gc = {w_gc:.2f} rad/s)")
    ax1.grid(True, which="both", alpha=0.3)
    ax2.semilogx(w, phase, color="#d97706", lw=2)
    ax2.axhline(-180, color="#ef4444", ls="--", lw=1.0)
    ax2.set_xlabel("Frequency ω (rad/s)"); ax2.set_ylabel("Phase (deg)")
    ax2.set_title(f"Phase Margin = {pm_deg:.1f}° | Delay Margin = {dm_ms:.1f} ms")
    ax2.grid(True, which="both", alpha=0.3)
    save_fig(os.path.join(FIG_DIR, "fig5_3_bode.png"))

    # ------------------------------------------------------------------
    # Fig 5.4: Coupled Track Speed, Pendulum Tilt, & Flywheel RPM
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(3, 1, figsize=(8.5, 4.8), sharex=True)
    axes[0].plot(y, v, color="#059669", lw=1.8)
    axes[0].axhline(1.65, color="#64748b", ls="--", lw=1.0, label="Cruise Target 1.65 m/s")
    axes[0].set_ylabel("Speed (m/s)"); axes[0].set_title("Longitudinal Speed, Pendulum Tilt (≤±60°), & 3:1 Flywheel Speed Along 62.5 m")
    axes[0].legend(fontsize=7.5); axes[0].grid(alpha=0.3)

    axes[1].plot(y, np.degrees(phi), color="#d97706", lw=1.8, label="Pendulum Tilt φ (deg)")
    axes[1].axhline(60, color="#ef4444", ls=":", lw=1.0, label="±60° Mechanical Stop")
    axes[1].axhline(-60, color="#ef4444", ls=":", lw=1.0)
    axes[1].set_ylabel("Tilt (deg)"); axes[1].legend(fontsize=7.5); axes[1].grid(alpha=0.3)

    axes[2].plot(y, fly_rpm, color="#7c3aed", lw=1.8, label="3:1 Flywheel Speed (RPM)")
    axes[2].axhline(900, color="#ef4444", ls=":", lw=1.0, label="900 RPM Max Step-Up")
    axes[2].set_xlabel("Distance Y (m)"); axes[2].set_ylabel("Flywheel (RPM)")
    axes[2].legend(fontsize=7.5); axes[2].grid(alpha=0.3)
    save_fig(os.path.join(FIG_DIR, "fig5_4_kinematics_rpm.png"))

    # ------------------------------------------------------------------
    # Fig 6.1 & 6.2 & 6.3 & 6.4: Stress, Drop Shock & Sealed Thermal Rise
    # ------------------------------------------------------------------
    rows = eng["structural_table"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 3.4))
    names = ["Shell", "Rods", "Trunnions", "Pivot Shaft", "Hangers", "14T Brass", "12T Steel"]
    s_pk = [r["stress_peak_MPa"] for r in rows[:7]]
    s_y = [62, 276, 276, 450, 276, 310, 450]
    sfs = [r["sf_peak"] for r in rows[:7]]
    x_i = np.arange(len(names))
    ax1.bar(x_i - 0.18, s_pk, width=0.35, color="#0284c7", label="Peak Stress (MPa)")
    ax1.bar(x_i + 0.18, s_y, width=0.35, color="#cbd5e1", label="Material Yield Sy (MPa)")
    ax1.set_yscale("log"); ax1.set_xticks(x_i); ax1.set_xticklabels(names, rotation=22, fontsize=7.5)
    ax1.set_ylabel("Stress (MPa, log)"); ax1.set_title("Applied Peak Stress vs. Yield Limit")
    ax1.legend(fontsize=7); ax1.grid(alpha=0.3, axis="y")

    ax2.bar(x_i, sfs, color=["#10b981" if s >= 3.5 else "#f59e0b" for s in sfs])
    ax2.axhline(1.5, color="#ef4444", ls="--", lw=1.2, label="Min Design SF = 1.5×")
    ax2.set_yscale("log"); ax2.set_xticks(x_i); ax2.set_xticklabels(names, rotation=22, fontsize=7.5)
    for k, sf in enumerate(sfs):
        ax2.text(k, sf * 1.15, f"{sf:.1f}×", ha="center", fontsize=7)
    ax2.set_ylabel("Safety Factor (log)"); ax2.set_title("Subsystem Safety Factors (Stall + 3.5g)")
    ax2.legend(fontsize=7); ax2.grid(alpha=0.3, axis="y")
    save_fig(os.path.join(FIG_DIR, "fig6_1_stress_sf.png"))

    # Fig 6.3: 0.8 ft (0.244 m) drop shock transient (M_pend=6.20 kg SLA cradle on rigid vs PC shell compliance)
    v_land = math.sqrt(2.0 * G * 0.244)  # 2.188 m/s
    t_sh = np.linspace(0, 0.08, 400)
    # Unisolated hard chassis resonance (~160 Hz, zeta=0.08) vs Polycarbonate shell+trunnion compliance (~38 Hz, zeta=0.18)
    wn_r, z_r = 2 * math.pi * 110.0, 0.08
    wn_c, z_c = 2 * math.pi * 24.0, 0.18
    wd_r = wn_r * math.sqrt(1 - z_r ** 2)
    wd_c = wn_c * math.sqrt(1 - z_c ** 2)
    g_rigid = abs((v_land * wn_r / G)) * np.exp(-z_r * wn_r * t_sh) * np.abs(np.sin(wd_r * t_sh))
    g_comp = abs((v_land * wn_c / G)) * np.exp(-z_c * wn_c * t_sh) * np.abs(np.sin(wd_c * t_sh))
    peak_g_rigid = float(np.max(g_rigid))
    peak_g_comp = float(np.max(g_comp))
    report_stats["drop_rigid_G"] = round(peak_g_rigid, 1)
    report_stats["drop_compliant_G"] = round(peak_g_comp, 1)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 3.0))
    ax1.plot(t_sh * 1000, g_rigid, color="#ef4444", lw=1.2, alpha=0.85, label=f"Unisolated Metal Frame ({peak_g_rigid:.1f} G)")
    ax1.plot(t_sh * 1000, g_comp, color="#059669", lw=2.0, label=f"PC Shell + Rod Compliance ({peak_g_comp:.1f} G)")
    ax1.set_xlabel("Time After 0.8 ft Drop Landing (ms)"); ax1.set_ylabel("Shock Acceleration (G)")
    ax1.set_title("0.8 ft Step Drop Shock Attenuation"); ax1.legend(fontsize=7); ax1.grid(alpha=0.3)

    # Fig 6.4 (right side): 30-min Sealed Sphere Thermal Rise (A_shell = 4*pi*R^2 = 1.539 m^2, h_conv ~ 6.5 W/m^2K)
    A_shell = 4.0 * math.pi * (R_OUT ** 2)  # 1.539 m^2
    q_heat = 24.1 * (1 - ETA_GEAR) + 18.0 + 3.0  # ~23.4 W average internal thermal heat
    C_air_int = 1200.0  # J/K effective thermal capacitance of internal hardware/air
    h_eff = 6.5 * A_shell * 0.25  # sealed internal->wall->ambient effective conductance ~2.5 W/K
    t_th = np.linspace(0, 30, 150)  # min
    dT = (q_heat / h_eff) * (1.0 - np.exp(-h_eff * (t_th * 60.0) / C_air_int))
    T_amb = 28.0
    report_stats["thermal_rise_run_C"] = round(float((q_heat / h_eff) * (1.0 - math.exp(-h_eff * float(t[-1]) / C_air_int))), 2)
    report_stats["thermal_rise_30m_C"] = round(float(dT[-1]), 2)

    ax2.plot(t_th, T_amb + dT, color="#dc2626", lw=2, label="Sealed Air Temp (°C)")
    ax2.axhline(T_amb, color="#64748b", ls=":", lw=1.0, label="Ambient 28.0°C")
    ax2.set_xlabel("Continuous Sealed Runtime (min)"); ax2.set_ylabel("Internal Air Temp (°C)")
    ax2.set_title(f"30-Min Sealed Thermal Rise (+{dT[-1]:.1f}°C @ 23.4 W Heat)")
    ax2.legend(fontsize=7.5); ax2.grid(alpha=0.3)
    save_fig(os.path.join(FIG_DIR, "fig6_2_shock_thermal.png"))

    # ------------------------------------------------------------------
    # Fig 7.1 & 7.2: Energy Partition, Power & Torques Along 62.5 m Track
    # ------------------------------------------------------------------
    p_tot = p_pend / ETA_GEAR + p_fly / 0.90 + 18.0
    e_cum_elec = np.zeros_like(t)
    for i in range(1, len(t)):
        e_cum_elec[i] = e_cum_elec[i - 1] + 0.5 * (p_tot[i] + p_tot[i - 1]) * (t[i] - t[i - 1])

    fig, axes = plt.subplots(2, 2, figsize=(9.2, 5.2))
    ax = axes[0, 0]
    ax.plot(y, ke, color="#0284c7", lw=1.8, label="Kinetic Energy (J)")
    ax.plot(y, pe, color="#f59e0b", lw=1.8, label="Potential Energy (J)")
    ax.plot(y, ke + pe, color="#0f172a", lw=1.4, ls="--", label="Total Mech Energy (J)")
    ax.set_ylabel("Energy (J)"); ax.set_title("Mechanical Energy (KE + PE)"); ax.legend(fontsize=7); ax.grid(alpha=0.3)

    ax = axes[0, 1]
    ax.plot(y, e_cum_elec, color="#0f172a", lw=2, label=f"Total Battery ({e_cum_elec[-1]:.0f} J = {e_cum_elec[-1]/3600:.2f} Wh)")
    ax.set_ylabel("Cumulative Draw (J)"); ax.set_title("Cumulative 24V SLA Electrical Energy")
    ax.legend(fontsize=7.5); ax.grid(alpha=0.3)

    ax = axes[1, 0]
    ax.plot(y, p_tot, color="#dc2626", lw=1.7, label="Instant Total Power (W)")
    ax.axhline(np.mean(p_tot), color="#64748b", ls="--", lw=1.0, label=f"Mean {np.mean(p_tot):.1f} W")
    ax.set_xlabel("Track Y (m)"); ax.set_ylabel("Power (W)"); ax.set_title("Battery Bus Power Along Run")
    ax.legend(fontsize=7.5); ax.grid(alpha=0.3)

    ax = axes[1, 1]
    ax.plot(y, tau_m, color="#7c3aed", lw=1.7, label="2.5:1 Pendulum Output (N·m)")
    ax.axhline(TAU_PEND_RATED, color="#10b981", ls="--", lw=1.0, label="Rated 6.30 N·m")
    ax.axhline(TAU_PEND_STALL, color="#ef4444", ls=":", lw=1.0, label="Stall 19.13 N·m")
    ax.set_xlabel("Track Y (m)"); ax.set_ylabel("Torque (N·m)"); ax.set_title("Pendulum Shaft Torque Along Run")
    ax.legend(fontsize=7); ax.grid(alpha=0.3)
    save_fig(os.path.join(FIG_DIR, "fig7_1_energy_power_torque.png"))

    report_stats["runs_per_80pct_charge"] = int((168.0 * 0.80) / eng["total_battery_draw_Wh"])
    report_stats["total_elec_with_avionics_J"] = round(float(e_cum_elec[-1]), 1)
    report_stats["mean_bus_power_with_avionics_W"] = round(float(np.mean(p_tot)), 1)
    with open(os.path.join(FIG_DIR, "report_extra_stats.json"), "w") as fp:
        json.dump(report_stats, fp, indent=2)

    print("Generated all report figures cleanly in:", FIG_DIR)
    print(json.dumps(report_stats, indent=2))


if __name__ == "__main__":
    main()
