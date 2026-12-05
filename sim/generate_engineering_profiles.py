#!/usr/bin/env python3
"""
Project Aegis-Sphere (700 mm) — Full Energy, Torque, Movement, Stress & Strain Analysis
Reuses the exact coupled Euler-Lagrange ODE solver from aegis_math_sim.py and computes
transient Energy, Torque, Movement, and Roark/Lewis/Hertzian Structural Stress & Strain.
"""

import json
import math
import os
import sys
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SIM_DIR = "/home/piyush/aegis_ws/sim"
sys.path.insert(0, SIM_DIR)
import aegis_math_sim as ams

OUT_JSON = os.path.join(SIM_DIR, "aegis_engineering_metrics.json")
OUT_PNG = os.path.join(SIM_DIR, "aegis_engineering_profiles.png")

G = ams.G
R_OUT = ams.R_OUT
M_TOTAL = ams.M_TOTAL
M_PLATE = ams.M_PLATE
M_PEND = ams.M_PEND
L_PEND = ams.L_PEND
I_SHELL = ams.I_SHELL
I_PEND = ams.I_PEND
I_FLY = ams.I_FLY
GEAR_RATIO = ams.GEAR_RATIO
ETA_GEAR = ams.ETA_GEAR
TAU_MOTOR_RATED = ams.TAU_MOTOR_RATED
TAU_MOTOR_STALL = ams.TAU_MOTOR_STALL
TAU_PEND_RATED = ams.TAU_PEND_RATED
TAU_PEND_STALL = ams.TAU_PEND_STALL
OMEGA_PEND_MAX = ams.OMEGA_PEND_MAX
PHI_LIMIT = ams.PHI_LIMIT
OMEGA_FLY_MAX = ams.OMEGA_FLY_MAX


def elev_at(y):
    if 17.9 <= y <= 20.1:
        return 0.122
    if 33.234 <= y < 35.234:
        return 0.244 * ((y - 33.234) / 2.0)
    if 35.234 <= y <= 37.228:
        return 0.244 * (1.0 - (y - 35.234) / 1.994)
    return 0.0


def eval_actuator_and_losses(y, v_s, phi, phi_dot):
    """Evaluate exact controller torque & drag at state (matching aegis_math_sim.py)."""
    theta = ams.track_slope_and_events(y)
    v_err = 1.65 - v_s
    phi_eq = math.asin(ams.C_RR * M_TOTAL * R_OUT / (M_PEND * L_PEND))
    phi_ff = math.radians(24.0) if theta > 0.02 else phi_eq
    phi_ref = float(np.clip(0.55 * v_err + phi_ff, -math.radians(55.0), math.radians(55.0)))

    psi_dot = phi_dot + (v_s / R_OUT)
    tau_eq = M_PEND * G * L_PEND * math.sin(phi_ref)
    tau_cmd = tau_eq + 45.0 * (phi_ref - phi) - 4.0 * phi_dot
    speed_frac = min(1.0, abs(psi_dot) / OMEGA_PEND_MAX)
    tau_avail = TAU_PEND_STALL * (1.0 - 0.67 * speed_frac)
    tau_m = float(np.clip(tau_cmd, -tau_avail, tau_avail))

    f_rr = ams.C_RR * M_TOTAL * G * math.cos(theta) * math.tanh(v_s * 10.0)
    f_box = sum(18.0 for by in (44.62, 45.61, 47.02, 48.33, 50.09) if abs(y - by) < 0.25 and v_s > 0.2)

    yaw_activity = 0.0
    if 13.5 <= y <= 28.5:
        yaw_activity = abs(math.sin(math.pi * (y - 13.5) / 4.5))
    elif 43.0 <= y <= 59.0:
        yaw_activity = 0.65 * abs(math.sin(math.pi * (y - 43.0) / 5.5))
    omega_fly = OMEGA_FLY_MAX * yaw_activity
    tau_fly = 0.84 * yaw_activity
    return tau_m, psi_dot, f_rr, f_box, tau_fly, omega_fly, theta


def lewis_gear_stress(tau_motor_nm, n_teeth, m_mm=2.0, b_mm=10.0, lewis_y=0.276):
    r_m = (m_mm * n_teeth / 2.0) / 1000.0
    wt = tau_motor_nm / r_m
    sigma_mpa = wt / (b_mm * m_mm * lewis_y)
    return wt, sigma_mpa


def compute_structural_table():
    shock_g = 3.5
    F_total_1g = M_TOTAL * G                # 142.2 N
    F_total_3g5 = M_TOTAL * G * shock_g     # 497.7 N
    F_pend_3g5 = M_PEND * G * shock_g       # 212.8 N

    rows = []

    # 1. Polycarbonate Shell (700 mm OD, t=4 mm, Sy=62 MPa, E=2.3 GPa)
    E_pc, nu_pc, Sy_pc = 2300.0, 0.37, 62.0
    a_3g = (3.0 * F_total_3g5 * 350.0 * (1 - nu_pc**2) / (4.0 * E_pc)) ** (1.0 / 3.0)
    p_max_3g = 1.5 * F_total_3g5 / (math.pi * a_3g ** 2)
    sig_shell_1g = 0.42 * F_total_1g / (4.0 ** 2) * 0.55
    sig_shell_3g = 0.42 * F_total_3g5 / (4.0 ** 2) * 0.55 + p_max_3g * 0.35
    rows.append({
        "component": "01 Polycarbonate Shell (Ø700, t=4 mm)",
        "material": "Polycarbonate (Sy=62 MPa, E=2.3 GPa)",
        "load_1g": f"{F_total_1g:.1f} N contact",
        "load_peak": f"{F_total_3g5:.1f} N (3.5g step impact)",
        "stress_1g_MPa": round(sig_shell_1g, 2),
        "stress_peak_MPa": round(sig_shell_3g, 2),
        "strain_peak_ue": round((sig_shell_3g / E_pc) * 1e6, 0),
        "sf_peak": round(Sy_pc / sig_shell_3g, 2),
    })

    # 2. 4x Support Rods (Ø14 mm Al 6061-T6, L=240 mm)
    E_al, Sy_al = 69000.0, 276.0
    d_rod, L_rod = 14.0, 240.0
    A_rod = math.pi * (d_rod / 2.0) ** 2
    I_rod = math.pi * (d_rod ** 4) / 64.0
    W_rod = math.pi * (d_rod ** 3) / 32.0
    F_ax_rod = F_total_3g5 * 0.4
    F_lat_rod = (M_PLATE * G * shock_g) * 0.35
    M_rod = F_lat_rod * (L_rod / 2.0)
    sig_rod_1g = ((F_total_1g / 4.0) / A_rod) + (M_PLATE * G * 0.25 * 60.0 / W_rod)
    sig_rod_3g = (F_ax_rod / A_rod) + (M_rod / W_rod)
    P_cr = (math.pi ** 2 * E_al * I_rod) / (L_rod ** 2)
    rows.append({
        "component": "06 Vertical Support Rods (4× Ø14 mm)",
        "material": "Al 6061-T6 (Sy=276 MPa, E=69 GPa)",
        "load_1g": "35.6 N axial",
        "load_peak": f"{F_ax_rod:.1f} N axial + {F_lat_rod:.1f} N lateral",
        "stress_1g_MPa": round(sig_rod_1g, 2),
        "stress_peak_MPa": round(sig_rod_3g, 2),
        "strain_peak_ue": round((sig_rod_3g / E_al) * 1e6, 0),
        "sf_peak": round(Sy_al / sig_rod_3g, 2),
    })

    # 3. Equatorial Polar Pitch Trunnion Arms (2x, Al 6061-T6, 22x14 mm)
    F_trun_1g = (TAU_PEND_RATED / 2.0) / 0.339
    F_trun_stall = (TAU_PEND_STALL / 2.0) / 0.339
    W_trun_vert = (22.0 * (14.0 ** 2)) / 6.0
    sig_trun_1g = (F_trun_1g * 88.0) / W_trun_vert
    sig_trun_peak = ((F_trun_stall + 45.0) * 88.0) / W_trun_vert
    rows.append({
        "component": "25 Polar Pitch Trunnion Arms (2× 22×14 mm)",
        "material": "Al 6061-T6 (Sy=276 MPa, E=69 GPa)",
        "load_1g": f"{F_trun_1g:.1f} N @ r=339 mm",
        "load_peak": f"{F_trun_stall + 45.0:.1f} N (19.1 Nm stall + 3.5g)",
        "stress_1g_MPa": round(sig_trun_1g, 2),
        "stress_peak_MPa": round(sig_trun_peak, 2),
        "strain_peak_ue": round((sig_trun_peak / E_al) * 1e6, 0),
        "sf_peak": round(Sy_al / sig_trun_peak, 2),
    })

    # 4. Pendulum Pivot Shaft (Ø12 mm Alloy Steel 4140, span=104 mm)
    E_st, Sy_st = 205000.0, 450.0
    W_sh = math.pi * (12.0 ** 3) / 32.0
    J_sh = math.pi * (12.0 ** 3) / 16.0
    M_sh_1g = (M_PEND * G * 104.0) / 4.0
    M_sh_peak = (F_pend_3g5 * 104.0) / 4.0
    tau_sh_1g = (TAU_PEND_RATED * 1000.0) / J_sh
    tau_sh_peak = (TAU_PEND_STALL * 1000.0) / J_sh
    sig_sh_1g = math.sqrt((M_sh_1g / W_sh) ** 2 + 3.0 * (tau_sh_1g ** 2))
    sig_sh_peak = math.sqrt((M_sh_peak / W_sh) ** 2 + 3.0 * (tau_sh_peak ** 2))
    rows.append({
        "component": "14 Pendulum Pivot Shaft (Ø12 mm)",
        "material": "Alloy Steel 4140 (Sy=450 MPa, E=205 GPa)",
        "load_1g": "60.8 N bend + 6.30 Nm",
        "load_peak": f"{F_pend_3g5:.1f} N bend + 19.13 Nm stall",
        "stress_1g_MPa": round(sig_sh_1g, 2),
        "stress_peak_MPa": round(sig_sh_peak, 2),
        "strain_peak_ue": round((sig_sh_peak / E_st) * 1e6, 0),
        "sf_peak": round(Sy_st / sig_sh_peak, 2),
    })

    # 5. Drive Hanger Brackets (2x, 6 mm Al 6061-T6, lower neck 34x6 mm)
    A_hng_net = 21.8 * 6.0 * 2.0
    sig_hng_1g = (M_PEND * G) / A_hng_net
    sig_hng_peak = (F_pend_3g5 / A_hng_net) * 1.85
    rows.append({
        "component": "09a/b Drive Hanger Brackets (2× 6 mm Al)",
        "material": "Al 6061-T6 (Sy=276 MPa, Kt=1.85)",
        "load_1g": "60.8 N tension",
        "load_peak": f"{F_pend_3g5:.1f} N @ bore (Kt=1.85)",
        "stress_1g_MPa": round(sig_hng_1g, 2),
        "stress_peak_MPa": round(sig_hng_peak, 2),
        "strain_peak_ue": round((sig_hng_peak / E_al) * 1e6, 0),
        "sf_peak": round(Sy_al / sig_hng_peak, 2),
    })

    # 6. Pendulum 2.5:1 Pinion Gear (14T, m=2.0 mm, b=10 mm, C360 Brass)
    E_br, Sy_br = 97000.0, 310.0
    wt_14_rated, sig_14_rated = lewis_gear_stress(TAU_MOTOR_RATED, 14, m_mm=2.0, b_mm=10.0, lewis_y=0.276)
    wt_14_stall, sig_14_stall = lewis_gear_stress(TAU_MOTOR_STALL, 14, m_mm=2.0, b_mm=10.0, lewis_y=0.276)
    rows.append({
        "component": "11 Pendulum Drive Pinion (14T, m=2.0 mm)",
        "material": "C360 Brass (Sy=310 MPa, E=97 GPa)",
        "load_1g": f"{wt_14_rated:.1f} N tooth load",
        "load_peak": f"{wt_14_stall:.1f} N @ 8.5 Nm motor stall",
        "stress_1g_MPa": round(sig_14_rated, 2),
        "stress_peak_MPa": round(sig_14_stall, 2),
        "strain_peak_ue": round((sig_14_stall / E_br) * 1e6, 0),
        "sf_peak": round(Sy_br / sig_14_stall, 2),
    })

    # 7. Flywheel 3:1 Pinion (12T, m=2.0 mm, b=10 mm, Steel)
    wt_12_rated, sig_12_rated = lewis_gear_stress(TAU_MOTOR_RATED / 3.0, 12, m_mm=2.0, b_mm=10.0, lewis_y=0.245)
    wt_12_stall, sig_12_stall = lewis_gear_stress(TAU_MOTOR_STALL / 3.0, 12, m_mm=2.0, b_mm=10.0, lewis_y=0.245)
    rows.append({
        "component": "04b Flywheel Step-Up Pinion (12T, m=2.0 mm)",
        "material": "Alloy Steel (Sy=450 MPa, E=205 GPa)",
        "load_1g": f"{wt_12_rated:.1f} N tooth load",
        "load_peak": f"{wt_12_stall:.1f} N @ 900 RPM step-up stall",
        "stress_1g_MPa": round(sig_12_rated, 2),
        "stress_peak_MPa": round(sig_12_stall, 2),
        "strain_peak_ue": round((sig_12_stall / E_st) * 1e6, 0),
        "sf_peak": round(Sy_st / sig_12_stall, 2),
    })

    # 8. Inverted Flywheel Rim Hoop Stress (Ø240 mm, 900 RPM)
    v_rim = OMEGA_FLY_MAX * 0.120
    sig_rim_peak = (7850.0 * (v_rim ** 2)) / 1e6
    sig_rim_1g = sig_rim_peak * (300.0 / 900.0) ** 2
    rows.append({
        "component": "05 Inverted Flywheel Rim (Ø240 mm, 900 RPM)",
        "material": "Mild Steel (Sy=250 MPa, E=200 GPa)",
        "load_1g": "300 RPM idle",
        "load_peak": f"900 RPM (v_rim={v_rim:.2f} m/s)",
        "stress_1g_MPa": round(sig_rim_1g, 3),
        "stress_peak_MPa": round(sig_rim_peak, 3),
        "strain_peak_ue": round((sig_rim_peak / 200000.0) * 1e6, 2),
        "sf_peak": round(250.0 / max(1e-6, sig_rim_peak), 1),
    })

    return rows, {"P_cr_rod_N": round(P_cr, 1), "a_patch_3g_mm": round(a_3g, 2), "p_hertz_3g_MPa": round(p_max_3g, 2)}


def main():
    def finish_ev(t, y):
        return 62.5 - y[0]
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
    tau_arr = np.zeros(n)
    p_pend_arr = np.zeros(n)
    p_fly_arr = np.zeros(n)
    p_loss_arr = np.zeros(n)
    ke_arr = np.zeros(n)
    pe_arr = np.zeros(n)
    wt14_arr = np.zeros(n)
    sig14_arr = np.zeros(n)
    eps_sh_arr = np.zeros(n)

    for i in range(n):
        tau_m, psi_dot, f_rr, f_box, tau_f, om_f, th = eval_actuator_and_losses(y[i], v[i], phi[i], phi_dot[i])
        tau_arr[i] = tau_m
        p_pend_arr[i] = abs(tau_m * psi_dot)
        p_fly_arr[i] = abs(tau_f * om_f)
        p_loss_arr[i] = (f_rr + f_box) * max(0.0, v[i]) + (p_pend_arr[i] / ETA_GEAR) * (1.0 - ETA_GEAR) + 0.35 * (phi_dot[i] ** 2)

        ke_arr[i] = (
            0.5 * M_TOTAL * (v[i] ** 2)
            + 0.5 * I_SHELL * ((v[i] / R_OUT) ** 2)
            + 0.5 * (M_PEND * (L_PEND ** 2) + I_PEND) * (phi_dot[i] ** 2)
            + 0.5 * I_FLY * (om_f ** 2)
        )
        pe_arr[i] = M_TOTAL * G * elev_at(y[i]) + M_PEND * G * L_PEND * (1.0 - math.cos(phi[i]))

        wt, sig14 = lewis_gear_stress(abs(tau_m) / (GEAR_RATIO * ETA_GEAR), 14, m_mm=2.0, b_mm=10.0, lewis_y=0.276)
        wt14_arr[i] = wt
        sig14_arr[i] = sig14

        f_cent = M_PEND * L_PEND * (phi_dot[i] ** 2)
        f_dyn = M_PEND * G * (1.0 + (2.5 if (33.2 <= y[i] <= 37.3 or 44.0 <= y[i] <= 51.0) else 0.0)) + f_cent
        M_sh = (f_dyn * 104.0) / 4.0
        tau_sh = (abs(tau_m) * 1000.0) / (math.pi * (12.0 ** 3) / 16.0)
        sig_sh = math.sqrt((M_sh / (math.pi * (12.0 ** 3) / 32.0)) ** 2 + 3.0 * (tau_sh ** 2))
        eps_sh_arr[i] = (sig_sh / 205000.0) * 1e6

    w_pend_cum = np.zeros(n)
    w_fly_cum = np.zeros(n)
    w_loss_cum = np.zeros(n)
    for i in range(1, n):
        dt = t[i] - t[i - 1]
        w_pend_cum[i] = w_pend_cum[i - 1] + 0.5 * (p_pend_arr[i] + p_pend_arr[i - 1]) * dt
        w_fly_cum[i] = w_fly_cum[i - 1] + 0.5 * (p_fly_arr[i] + p_fly_arr[i - 1]) * dt
        w_loss_cum[i] = w_loss_cum[i - 1] + 0.5 * (p_loss_arr[i] + p_loss_arr[i - 1]) * dt

    p_tot = p_pend_arr / ETA_GEAR + p_fly_arr / 0.90
    pack_J = 2.0 * 12.0 * 7.0 * 3600.0
    total_elec_J = float(w_pend_cum[-1] / ETA_GEAR + w_fly_cum[-1] / 0.90 + 18.0 * t[-1])
    soc_used_pct = (total_elec_J / pack_J) * 100.0

    struct_rows, struct_extra = compute_structural_table()

    metrics = {
        "finish_time_s": round(float(t[-1]), 2),
        "peak_speed_mps": round(float(np.max(v)), 2),
        "min_ramp_speed_mps": round(float(np.min(v[(y >= 33.2) & (y <= 37.3)])), 2),
        "peak_pend_deg": round(float(np.max(np.abs(np.degrees(phi)))), 2),
        "peak_torque_pend_Nm": round(float(np.max(np.abs(tau_arr))), 2),
        "rms_torque_pend_Nm": round(float(np.sqrt(np.mean(tau_arr ** 2))), 2),
        "peak_power_W": round(float(np.max(p_tot)), 1),
        "avg_power_W": round(float(np.mean(p_tot)), 1),
        "total_pend_work_J": round(float(w_pend_cum[-1]), 1),
        "total_flywheel_work_J": round(float(w_fly_cum[-1]), 1),
        "total_dissipated_J": round(float(w_loss_cum[-1]), 1),
        "peak_KE_J": round(float(np.max(ke_arr)), 1),
        "peak_PE_J": round(float(np.max(pe_arr)), 1),
        "total_battery_draw_J": round(total_elec_J, 1),
        "total_battery_draw_Wh": round(total_elec_J / 3600.0, 2),
        "battery_pack_Wh": 168.0,
        "soc_used_pct": round(soc_used_pct, 2),
        "peak_14t_tooth_load_N": round(float(np.max(wt14_arr)), 1),
        "peak_14t_bending_MPa": round(float(np.max(sig14_arr)), 1),
        "peak_shaft_microstrain_ue": round(float(np.max(eps_sh_arr)), 1),
        "structural_table": struct_rows,
        "structural_extra": struct_extra,
    }
    with open(OUT_JSON, "w") as fp:
        json.dump(metrics, fp, indent=2)

    fig, axes = plt.subplots(3, 2, figsize=(12, 10), dpi=140)
    fig.suptitle("Project Aegis-Sphere 700mm — Energy, Torque, Movement, Stress & Strain Profiles (62.5 m Track)",
                 fontsize=12, fontweight="bold")

    ax = axes[0, 0]
    ax.plot(t, y, color="#2563eb", lw=2, label="Track Distance Y (m)")
    ax.set_xlabel("Time (s)"); ax.set_ylabel("Distance Y (m)", color="#2563eb")
    ax.set_title("1. Track Movement & Pendulum Kinematics")
    ax2 = ax.twinx()
    ax2.plot(t, np.degrees(phi), color="#d97706", lw=1.5, label="Pendulum Tilt (deg)")
    ax2.axhline(60, color="#ef4444", ls=":", lw=1.0)
    ax2.set_ylabel("Pendulum Tilt (deg)", color="#d97706")
    ax.grid(alpha=0.3)

    ax = axes[0, 1]
    ax.plot(y, v, color="#059669", lw=2)
    ax.axvspan(33.23, 37.23, color="#f59e0b", alpha=0.18, label="0.8ft V-Ramp")
    ax.axvspan(44.1, 50.6, color="#ef4444", alpha=0.15, label="Wrecking Boxes")
    ax.set_xlabel("Track Y (m)"); ax.set_ylabel("Speed (m/s)")
    ax.set_title("2. Velocity Profile Across Track Obstacles")
    ax.legend(fontsize=8); ax.grid(alpha=0.3)

    ax = axes[1, 0]
    ax.plot(t, tau_arr, color="#7c3aed", lw=1.7, label="Pendulum Torque (N·m)")
    ax.axhline(TAU_PEND_RATED, color="#10b981", ls="--", lw=1.2, label="Rated (6.30 N·m)")
    ax.axhline(TAU_PEND_STALL, color="#ef4444", ls=":", lw=1.2, label="Stall (19.13 N·m)")
    ax.set_xlabel("Time (s)"); ax.set_ylabel("Torque (N·m)")
    ax.set_title("3. 2.5:1 Pendulum Actuator Torque Profile")
    ax.legend(fontsize=8); ax.grid(alpha=0.3)

    ax = axes[1, 1]
    ax.plot(t, w_pend_cum / 1000.0, color="#2563eb", lw=2, label="Pendulum Work (kJ)")
    ax.plot(t, w_fly_cum / 1000.0, color="#f59e0b", lw=1.8, label="Flywheel Yaw Work (kJ)")
    ax.plot(t, w_loss_cum / 1000.0, color="#dc2626", lw=1.5, label="Rolling + Impact Losses (kJ)")
    ax.plot(t, (ke_arr + pe_arr) / 1000.0, color="#059669", lw=1.4, label="Instant KE+PE (kJ)")
    ax.set_xlabel("Time (s)"); ax.set_ylabel("Energy (kJ)")
    ax.set_title("4. Mechanical Energy & Dissipation Profile")
    ax.legend(fontsize=8); ax.grid(alpha=0.3)

    ax = axes[2, 0]
    ax.plot(t, sig14_arr, color="#ea580c", lw=1.6, label="14T Pinion Lewis Stress (MPa)")
    ax.set_xlabel("Time (s)"); ax.set_ylabel("14T Gear Stress (MPa)", color="#ea580c")
    ax3 = ax.twinx()
    ax3.plot(t, eps_sh_arr, color="#0284c7", lw=1.3, alpha=0.85, label="Pivot Shaft Strain (με)")
    ax3.set_ylabel("Pivot Shaft Strain (με)", color="#0284c7")
    ax.set_title("5. Dynamic Gear Stress & Pivot Shaft Microstrain")
    ax.grid(alpha=0.3)

    ax = axes[2, 1]
    labels = ["Shell", "Rods", "Trunnions", "Pivot Shaft", "Hangers", "14T Brass", "12T Steel"]
    sfs = [r["sf_peak"] for r in struct_rows[:7]]
    bars = ax.barh(labels, sfs, color=["#10b981" if s >= 2.0 else "#f59e0b" for s in sfs])
    ax.axvline(1.5, color="#ef4444", ls="--", lw=1.2, label="Min Target SF = 1.5")
    ax.set_xlabel("Safety Factor (Sy / Peak Stress @ Stall + 3.5g Shock)")
    ax.set_title("6. Structural Safety Factors by Subsystem")
    for bar, s in zip(bars, sfs):
        ax.text(s + 1.0, bar.get_y() + bar.get_height() / 2.0, f"{s:.2f}×", va="center", fontsize=8)
    ax.legend(fontsize=8); ax.grid(axis="x", alpha=0.3)

    plt.tight_layout()
    plt.savefig(OUT_PNG)
    print("Saved metrics:", OUT_JSON)
    print("Saved plot:", OUT_PNG)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
