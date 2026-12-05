# Project Aegis-Sphere (Ø700 mm) — Energy, Torque, Movement, Stress & Strain Engineering Report

**Configuration Evaluated (Updated Post-Modification Baseline):**
- **Outer Shell:** `Ø700 mm` polycarbonate (`t = 4 mm`, `M_shell = 3.50 kg`, `R_out = 0.350 m`)
- **Internal Frame & Electronics:** Upright mounting plate (`+40 mm`), 4× vertical Al 6061-T6 rods (`Ø14 × 240 mm`) with `360°` ball-transfer freewheels, `2× Polar Pitch Trunnion` arms (`±Y, z = 0` to Joiner Ring), ESP32 + MPU-6050, RPi 3B+ + USB camera, 2× BTS7960 43A drivers, Rule 9 `433 MHz` RF E-Stop (`16.8 ms` cutoff) — **No FlySky** (`M_plate = 4.80 kg` including weighted flywheel)
- **Pendulum Drive (`2.5:1`):** Johnson 12V 300 RPM geared motor + coplanar `m = 2.0 mm` gear train (`14T` C360 Brass → `20T` Idler → `35T` Pendulum Gear) driving `6.20 kg` pendulum + dual 12V 7Ah SLA batteries (`L_pend = 0.215 m`, `±60°` stops)
- **Yaw Flywheel (`3:1` Step-Up):** 2nd Johnson 12V 300 RPM motor + `36T → 12T` horizontal spur step-up driving `Ø240 mm`, `2.40 kg` weighted flywheel up to `900 RPM` (`94.25 rad/s`)
- **Total Robot Mass:** **`14.50 kg`**
- **Analysis Source Scripts:** [aegis_math_sim.py](file:///home/piyush/aegis_ws/sim/aegis_math_sim.py), [generate_engineering_profiles.py](file:///home/piyush/aegis_ws/sim/generate_engineering_profiles.py), [aegis_engineering_metrics.json](file:///home/piyush/aegis_ws/sim/aegis_engineering_metrics.json), and Blender Bullet runs ([run_blender_track_sim.py](file:///home/piyush/aegis_ws/sim/run_blender_track_sim.py), [run_blender_sector2_4_sim.py](file:///home/piyush/aegis_ws/sim/run_blender_sector2_4_sim.py)).

![Aegis-Sphere Energy, Torque, Movement, Stress & Strain Profiles](file:///home/piyush/aegis_ws/sim/aegis_engineering_profiles.png)

---

## 1. Movement & Kinematic Profile (`62.5 m` IIT Bombay Track)

| Phase / Metric | Coupled ODE Value (`aegis_math_sim.py`) | Baked Blender 5.3.0 Bullet Replay | Notes |
|---|---|---|---|
| **Full `62.5 m` Finish Time** | **`39.47 s`** | Sectors 1–2 (`0 → 37.685 m`, `41.0 s`) · Sectors 3–4 (`38.0 → 63.488 m`, `16.0 s`) | Autonomous cruise target `1.65 m/s` |
| **Linear Speed Range** | Peak **`2.25 m/s`** · Ramp min **`1.39 m/s`** | Smooth acceleration; crosses Finish at `~1.95 m/s` | Downhill ramp crest accelerates cleanly |
| **Pendulum Swing `φ(t)`** | Peak **`55.01°`** at launch · Equilibrium `~4.9°` | `-24.44°..+59.87°` (S1–2) · `-15.24°..+7.42°` (S3–4) | Stays inside `±60°` mechanical stops |
| **Slalom & Lateral Recovery** | `900 RPM` flywheel impulse yaw authority = **`157.6°`** | Knocked `Cube.004/006/008` (`0.085–0.995 m`), steered `+0.656 m → +0.020 m` center before Gantry (`Y=58.2 m`) | Eliminated prior S-curve yaw saturation |
| **Rule 9 E-Stop Cutoff** | `16.8 ms` power cut at `t = 10.0168 s` | N/A | Smooth damped coast-down over `~8 s` (`C_rr = 0.025`) |

---

## 2. Torque & Power Profile

| Actuator / Parameter | Value | Physical Significance |
|---|---|---|
| **Pendulum Rated Output (`2.5:1`, η=0.90)** | **`6.30 N·m`** | Upgraded from `5.04 N·m` (`2:1`); steady-state cruise requires only `~1.3 N·m` |
| **Pendulum Stall Output (`2.5:1`, η=0.90)** | **`19.125 N·m`** (`19.12 N·m` peak ODE) | **Torque Safety Factor = `1.69`** vs `11.32 N·m` gravity torque at `±60°` |
| **RMS Pendulum Torque Over `62.5 m` Run** | **`2.82 N·m`** | `< 45%` of continuous motor rating (`6.30 N·m`) — low thermal heating |
| **0.8 ft (`6.96°`) V-Ramp Climbing Margin** | `20.8 N` required vs **`98.8 N`** traction (`μ=0.70`) | Max steady slope capacity **`11.68°`** |
| **Flywheel Output (`3:1` Step-Up @ 900 RPM)** | `0.84 N·m` spindle · **`2.44 N·m·s`** angular momentum | `I_fly = 0.0259 kg·m²` (`Ø240 mm`, `2.40 kg`), `0.95 rad/s²` yaw accel |
| **Combined Actuator Power (`Pend + Fly`)** | Peak **`94.5 W`** · Average **`24.1 W`** | Well within 2× BTS7960 `43 A` capacity (`< 8 A` peak total) |

---

## 3. Energy & Battery Endurance Profile

Evaluated across the complete `39.47 s`, `62.5 m` run (plus `18 W` continuous ESP32 + RPi 3B+ + camera draw):

| Energy Bucket | Total over 62.5 m Run | Share / Remarks |
|---|---|---|
| **Pendulum Mechanical Work (`W_pend`)** | **`326.6 J`** | Propels `14.50 kg` sphere & lifts it over `0.4 ft` step + `0.8 ft` V-ramp |
| **Flywheel Yaw Control Work (`W_fly`)** | **`531.1 J`** | Active S-curve cone slalom + Wrecking Zone recentering (`900 RPM` drum) |
| **Dissipated Losses (`W_loss`)** | **`306.3 J`** | Rolling resistance (`C_rr = 0.025`), `10%` gear loss, damper & 5× box impacts |
| **Peak Instantaneous Stored Energy** | **`138.9 J`** KE · **`36.7 J`** PE | Occurs at V-ramp descent (`2.25 m/s`) and peak obstacle climb |
| **Total Electrical Battery Draw** | **`1,663.6 J` (`0.46 Wh`)** | Including motor losses (`η = 0.90`) + `710 J` (`18 W × 39.47 s`) avionics |
| **Dual `12V 7Ah` SLA Pack Capacity** | **`168.0 Wh` (`604,800 J`)** | Only **`0.28%` SoC consumed** per `62.5 m` run (~`230–350` runs / `>2.5 hr` endurance) |

---

## 4. Structural Stress & Strain Profiles (1g Steady vs. `19.13 N·m` Stall + `3.5g` Shock Impact)

Analytical Roark shell/Hertzian, Euler-Bernoulli / Von Mises shaft, and Lewis gear-bending evaluations (SI units: stresses in `MPa`, elastic microstrain $\varepsilon = \sigma / E$ in `με`):

| Component | Material (`Sy`, `E`) | 1g / Rated Load Stress (MPa) | Peak Load Case (`Stall + 3.5g Shock = 497.7 N`) | Peak Stress (MPa) | Peak Strain (με) | Safety Factor (`Sy / σ_peak`) |
|---|---|---|---|---|---|---|
| **01 Polycarbonate Shell** (`Ø700, t=4 mm`) | Polycarbonate (`62 MPa`, `2.3 GPa`) | `2.05 MPa` | `497.7 N` impact · Hertz patch `a = 3.66 mm`, `p_max = 17.74 MPa` | **`13.39 MPa`** | **`5,824 με`** | **`4.63×`** |
| **06 Vertical Support Rods** (`4× Ø14 mm`) | Al 6061-T6 (`276 MPa`, `69 GPa`) | `2.85 MPa` | `199.1 N` axial + `57.7 N` lateral (Euler `P_cr = 22,295 N`) | **`26.98 MPa`** | **`391 με`** | **`10.23×`** |
| **25 Polar Pitch Trunnions** (`2× 22×14 mm`) | Al 6061-T6 (`276 MPa`, `69 GPa`) | `1.14 MPa` | `73.2 N` per arm @ `r = 339 mm` (`19.13 N·m` stall + `3.5g`) | **`8.96 MPa`** | **`130 με`** | **`30.79×`** |
| **14 Pendulum Pivot Shaft** (`Ø12 mm`) | Alloy Steel 4140 (`450 MPa`, `205 GPa`) | `33.48 MPa` | `212.8 N` `3.5g` bending + `19.13 N·m` torsion (`478.4 με` ODE peak) | **`102.93 MPa`** | **`502 με`** | **`4.37×`** |
| **09a/b Drive Hanger Brackets** (`2× 6 mm Al`) | Al 6061-T6 (`276 MPa`, `Kt=1.85`) | `0.23 MPa` | `212.8 N` tensile load across `Ø12.2 mm` bore neck | **`1.50 MPa`** | **`22 με`** | **`183.40×`** |
| **11 Pendulum Pinion (`14T, m=2.0`)** | C360 Brass (`310 MPa`, `97 GPa`) | `36.23 MPa` | `607.1 N` tangential tooth load @ `8.5 N·m` motor stall | **`109.99 MPa`** | **`1,134 με`** | **`2.82×`** *(critical tooth)* |
| **04b Flywheel Pinion (`12T, m=2.0`)** | Alloy Steel (`450 MPa`, `205 GPa`) | `15.87 MPa` | `236.1 N` tooth load @ `900 RPM` step-up stall | **`48.19 MPa`** | **`235 με`** | **`9.34×`** |
| **05 Flywheel Rim (`Ø240, 900 RPM`)** | Mild Steel (`250 MPa`, `200 GPa`) | `0.112 MPa` | Centrifugal hoop stress (`v_rim = 11.31 m/s`) | **`1.004 MPa`** | **`5.02 με`** | **`249.0×`** |

### Key Structural & Fatigue Takeaways
1. **Highest-Stressed Element (`SF = 2.82×`):** The `14T` Brass motor pinion experiences `109.99 MPa` Lewis bending stress (`1,134 με`) under full `8.5 N·m` locked-rotor stall (`607 N` tooth force), dropping to `36.23 MPa` at rated torque and `~16 MPa` RMS cruise — safe for hardened C360 brass or upgradeable to **EN24 steel** (`SF → 4.09×`) for zero wear over long endurance.
2. **Highest Elastic Strain (`5,824 με = 0.58%`):** The `4 mm` polycarbonate outer shell absorbs `3.5g` rigid step landings locally (`a = 3.66 mm` Hertz contact radius, `13.39 MPa` combined bending/contact) well below polycarbonate's `62 MPa` yield (`SF = 4.63×`), acting as a natural impact cushion for internal aluminum/steel structures (`130–502 με`).
3. **Critical Safety Margin Confirmed:** All metallic load paths — `Ø14 mm` rods (`P_cr = 22.3 kN >> 0.20 kN`, `SF = 10.23×`), `Polar Pitch Trunnions` (`SF = 30.79×`), `Ø12 mm` pivot shaft (`SF = 4.37×`), and `Ø240 mm` flywheel rim at `900 RPM` (`1.00 MPa`, `SF = 249×`) — remain strictly linear-elastic across worst-case stall + `3.5g` obstacle impacts.
