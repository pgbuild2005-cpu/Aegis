# Project Aegis-Sphere (Ø700 mm) — Complete Technical & Component Specifications

**Platform:** Autonomous Pendulum + Inverted Reaction Flywheel Spherical Robot  
**Competition Target:** Techfest 2026–27 (IIT Bombay) — *The Wrecking Ball Challenge* (`62.5 m` track)  
**Master Assembly:** [Aegis_Pendulum_700mm_Assembly.FCStd](file:///home/piyush/aegis_ws/cad/Aegis_Pendulum_700mm_Assembly.FCStd) · [Aegis_Pendulum_700mm_Assembly.step](file:///home/piyush/aegis_ws/cad/Aegis_Pendulum_700mm_Assembly.step)  
**Total Robot Mass:** **`14.50 kg`** (`3.50 kg` shell + `4.80 kg` plate/frame/trunnions/flywheel/electronics + `6.20 kg` pendulum & dual SLA ballast)

---

## 1. System-Level Performance & Control Specifications

| Parameter | Value | Basis / Source |
|---|---|---|
| **Outer Envelope** | `Ø700 mm` (`R_out = 350 mm`, `R_in = 344–346 mm`) | `Aegis_PDFSpec_Shell_700mm.step` |
| **Control Architecture** | **100% Autonomous Onboard** (**No FlySky RC**); Rule 9 hardware E-Stop only | `ESP32 + MPU-6050` + `Raspberry Pi 3B+ + USB Camera` |
| **Max Steady Slope Capacity** | **`11.68°`** (vs. `6.96°` IITB `0.8 ft` V-ramp) | Coupled ODE + `2.5:1` reduction |
| **Pendulum Output Torque (`2.5:1`)** | **`6.30 N·m`** rated / **`19.125 N·m`** stall (`SF = 1.69` at `±60°`) | `14T → 20T → 35T` (`η = 0.90`) |
| **Pendulum Swing Range** | **`±60°`** mechanical stops (`12.57 rad/s` max speed; `55.01°` peak in track run) | Pivot `z = -55 mm` to bob `-215 mm` |
| **Yaw Flywheel (`3:1` Step-Up)** | **`900 RPM` (`94.25 rad/s`)**, `I = 0.0259 kg·m²`, `H = 2.44 N·m·s` | **`157.6°`** single-stroke impulse yaw authority |
| **Electrical Power & Endurance** | `24 V` motor bus (`2× 12V 7Ah SLA` = `168 Wh` / `604.8 kJ`), `0.46 Wh` per `62.5 m` run | **`0.28%` SoC** used per `39.47 s` run (`24.1 W` avg, `94.5 W` peak) |
| **Rule 9 Emergency Kill-Switch** | `433 MHz` RF optocoupled relay + `30 A` blade fuse (`< 20 ms`, **`16.8 ms`** cut) | Hardware isolated power cutoff |

---

## 2. Complete Component-by-Component CAD & Hardware Breakdown (28 Unique Part Designs · 50 Assembly Instances)

### A. Outer Shell & Internal Frame / Support Structure
| ID | Component & CAD File | Qty | Dimensions & Coordinates | Material & Function |
|---|---|---|---|---|
| **01** | `Aegis_Shell_Lower_Hemisphere`, `Joiner_Ring`, `Upper_Hemisphere` ([01_Aegis_Outer_Shell.step](file:///home/piyush/aegis_ws/cad/parts/01_Aegis_Outer_Shell.step)) | 1 set (3 pcs) | `Ø700 mm` OD, `t = 4 mm`, `R_in = 344–346 mm`, equat. joiner flange at `z = 0` | Clear Polycarbonate (`Sy = 62 MPa`, `3.50 kg`). Sealed rolling traction skin (`μ = 0.70`, `SF = 4.63×` at `3.5g` shock). |
| **02** | `Main_Mounting_Plate` ([02_Main_Mounting_Plate.step](file:///home/piyush/aegis_ws/cad/parts/02_Main_Mounting_Plate.step)) | 1 | `Ø570 mm` (`R = 285 mm`), `8.0 mm` thick, bottom face at `z = +40 mm` | Polycarbonate / Aluminum deck with `4× M8` rod holes (`r = 240 mm`), `4× Ø64 mm` relief cutouts, and `36 × 24 mm` cable slot. |
| **06** | `Support_Rod_1..4` ([06_Support_Rod.step](file:///home/piyush/aegis_ws/cad/parts/06_Support_Rod.step)) | 4 | `Ø14 mm` shaft (`Ø28 × 10 mm` collar + `Ø8 × 12 mm` top stud) at `r = 240 mm` (`0°, 90°, 180°, 270°`) | Al 6061-T6 (`Sy = 276 MPa`, `SF = 10.23×`, `P_cr = 22.3 kN`). Suspends freewheels & tie-frame from plate. |
| **07** | `Ball_Transfer_Housing_1..4` ([07_Ball_Transfer_Housing.step](file:///home/piyush/aegis_ws/cad/parts/07_Ball_Transfer_Housing.step)) | 4 | `Ø38 mm` cup (`Ø44 × 4 mm` flange) + `Ø24 × 18 mm` stem, spherical socket `Ø29.2 mm` | Hardened Steel. Holds `360°` omni ball transfers tangent to lower shell inner wall. |
| **08** | `Freewheel_360_Ball_1..4` ([08_Freewheel_360_Ball.step](file:///home/piyush/aegis_ws/cad/parts/08_Freewheel_360_Ball.step)) | 4 | `Ø28 mm` hardened steel sphere centered at `z_fw ≈ -227 mm`, `r = 240 mm` | **360° omnidirectional freewheels** allowing frictionless omni rolling & yaw spin inside shell. |
| **23** | `Pivot_Spherical_Hub` ([23_Pivot_Spherical_Hub.step](file:///home/piyush/aegis_ws/cad/parts/23_Pivot_Spherical_Hub.step)) | 1 | `Ø56 mm` central sphere + `Ø30 × 80 mm` Y-collar + `60 × 22 × 60 mm` slot + `Ø12.2 mm` bore at `z = -55 mm` | Steel / Al 6061 hub tying all 4 support rods directly around the pendulum pivot axis. |
| **24** | `Support_Rod_Tie_Frame` ([24_Support_Rod_Tie_Frame.step](file:///home/piyush/aegis_ws/cad/parts/24_Support_Rod_Tie_Frame.step)) | 1 | `R = 230–250 mm` ring (`12 mm` thick) + `4× Ø28 mm` clamps + twin `Ø14 mm` radial Y tie-rods at `z = -55 mm` | Al 6061 rigid brace tying rods `1..4` to `Pivot_Spherical_Hub` and `Drive_Hanger_Brackets`. |
| **25** | `Polar_Pitch_Trunnion_2, 4` ([25_Polar_Pitch_Trunnion_Arm.step](file:///home/piyush/aegis_ws/cad/parts/25_Polar_Pitch_Trunnion_Arm.step)) | 2 | `Ø28 × 24 mm` rod clamp + `88 × 22 × 14 mm` arm + `Ø16 × 14.5 mm` pin spanning `r = 240 → 338.5 mm` at `z = 0, ±Y` | Al 6061-T6 (`SF = 30.79×`). Couples pitch drive reaction torque into `Joiner_Ring` without freewheel slip. |

### B. Pendulum & `2.5:1` Drive Assembly (`z = +40 mm` down to `-320 mm`)
| ID | Component & CAD File | Qty | Dimensions & Coordinates | Material & Function |
|---|---|---|---|---|
| **09a / 09b** | `Drive_Hanger_Bracket_1, 2` ([09a_Drive_Hanger_MotorSide.step](file:///home/piyush/aegis_ws/cad/parts/09a_Drive_Hanger_MotorSide.step), [09b_Drive_Hanger_GearSide.step](file:///home/piyush/aegis_ws/cad/parts/09b_Drive_Hanger_GearSide.step)) | 2 | `142 × 6 × 111 mm` plates (`Y = -46` & `+58 mm`), lower corners trimmed for `±60°` SLA swing | Al 6061-T6 (`SF = 183.4×`). Supports motor (`Ø37.4 mm` pass-through), `Ø8.2 mm` idler, `Ø12.2 mm` pivot shaft. |
| **10** | `Johnson_DC_Motor` ([10_Johnson_DC_Motor.step](file:///home/piyush/aegis_ws/cad/parts/10_Johnson_DC_Motor.step)) | 2 total (1 Pend, 1 Fly) | `Ø37 × 102 mm` (`80 mm` motor + `22 mm` gearbox) + `Ø8 × 26 mm` output shaft | 12V 300 RPM high-torque DC geared (`2.8 N·m` rated / `8.5 N·m` stall). Pendulum unit mounted along `+Y` at `(-60.85, -68, +8.5)`. |
| **11** | `Spur_Gear_Brass_14T` ([11_Spur_Gear_Brass_14T.step](file:///home/piyush/aegis_ws/cad/parts/11_Spur_Gear_Brass_14T.step)) | 1 | `m = 2.0 mm`, `14T`, `R_p = 14.0 mm`, `b = 10 mm`, `Ø8 mm` bore, center `(-60.85, 48, 8.5)` | C360 Brass (`Sy = 310 MPa`, `SF = 2.82×` @ stall). Primary pinion on Johnson motor shaft. |
| **12** | `Spur_Gear_Idler_20T` ([12_Spur_Gear_Idler_20T.step](file:///home/piyush/aegis_ws/cad/parts/12_Spur_Gear_Idler_20T.step)) + `Idler_Gear_Shaft` | 1 gear + 1 shaft | `m = 2.0 mm`, `20T`, `R_p = 20.0 mm`, `b = 10 mm`, `Ø8 × 110 mm` shaft at `(-33, 48, -11)` | Hardened Steel. Bridges `C12 = 34.0 mm` & `C23 = 55.0 mm` coplanar `2.5:1` gear train. |
| **13** | `Spur_Gear_Pendulum_35T` ([13_Spur_Gear_Pendulum_35T.step](file:///home/piyush/aegis_ws/cad/parts/13_Spur_Gear_Pendulum_35T.step)) | 1 | `m = 2.0 mm`, `35T`, `R_p = 35.0 mm`, `b = 12 mm`, `Ø12 mm` bore at `(0, 48, -55)` | Alloy Steel. Output gear keyed to `Pendulum_Pivot_Shaft` (`35/14 = 2.5:1`). |
| **14** | `Pendulum_Pivot_Shaft` ([14_Pendulum_Pivot_Shaft.step](file:///home/piyush/aegis_ws/cad/parts/14_Pendulum_Pivot_Shaft.step)) | 1 | `Ø12 × 116 mm` spanning `Y = -50 → +66 mm` at `z = -55 mm` | 4140 Alloy Steel (`Sy = 450 MPa`, `SF = 4.37×`). Carries `6.20 kg` pendulum + `19.13 N·m` stall torsion. |
| **15** | `Pendulum_Arm_And_Bob` ([15_Pendulum_Arm_And_Bob.step](file:///home/piyush/aegis_ws/cad/parts/15_Pendulum_Arm_And_Bob.step)) | 1 | `14 × 16 × 160 mm` arm + `Ø24 mm` collar + `Ø72 mm` bob at `z = -215 mm` | Steel/Lead (`~1.4 kg` with cradle). Drops CoM (`L_pend = 215 mm` below center). |
| **16** | `Pendulum_Battery_Cradle` ([16_Pendulum_Battery_Cradle.step](file:///home/piyush/aegis_ws/cad/parts/16_Pendulum_Battery_Cradle.step)) | 1 | `140 × 160 × 30 mm` U-tray (`8 mm` base + `4 mm` side walls), bottom at `z = -233 mm` | Al 6061 tray rigidly mounted beneath pendulum bob. |
| **17** | `SLA_Battery_12V7Ah_1, 2` ([17_SLA_Battery_12V_7Ah.step](file:///home/piyush/aegis_ws/cad/parts/17_SLA_Battery_12V_7Ah.step)) | 2 | `65 × 151 × 94 mm` each (`±35.5 mm` in `X`), wired in series (`24 V, 7 Ah` / `168 Wh`) | Lead-Acid (`2 × 2.4 kg = 4.80 kg` active ballast + propulsion reserve). |

### C. Inverted Yaw Flywheel & `3:1` Step-Up Assembly (Mounted on Plate Top `z = +48 mm`)
| ID | Component & CAD File | Qty | Dimensions & Coordinates | Material & Function |
|---|---|---|---|---|
| **03** | `Flywheel_StepUp_Mount` ([03_Flywheel_StepUp_Mount.step](file:///home/piyush/aegis_ws/cad/parts/03_Flywheel_StepUp_Mount.step)) | 1 | `84 × 48 × 6 mm` bridge + `Ø48 × 32 mm` motor pedestal (`X = -48`) + `Ø36 × 96 mm` spindle hub (`X = 0`) | Al 6061. Aligns `36T → 12T` `48.0 mm` center distance; stops `16 mm` below gears. |
| **10** | `Flywheel_Johnson_DC_Motor` ([10_Johnson_DC_Motor.step](file:///home/piyush/aegis_ws/cad/parts/10_Johnson_DC_Motor.step)) | 1 (2nd unit) | Vertical along `+Z` at `X = -48.0, Y = 0, Z = 50..152 mm` | 12V 300 RPM Johnson geared motor driving `36T` input gear. |
| **04a** | `Flywheel_Gear_36T` ([04a_Flywheel_Gear_36T.step](file:///home/piyush/aegis_ws/cad/parts/04a_Flywheel_Gear_36T.step)) | 1 | `m = 2.0 mm`, `36T`, `R_p = 36.0 mm`, `b = 10 mm`, `Ø8 mm` bore at `(-48, 0, 166)` | C360 Brass input driver meshing `3:1` step-up. |
| **04b** | `Flywheel_Pinion_12T` ([04b_Flywheel_Pinion_12T.step](file:///home/piyush/aegis_ws/cad/parts/04b_Flywheel_Pinion_12T.step)) | 1 | `m = 2.0 mm`, `12T`, `R_p = 12.0 mm`, `b = 10 mm`, `Ø12 mm` bore at `(0, 0, 166)` | Alloy Steel (`Sy = 450 MPa`, `SF = 9.34×`) outputting `900 RPM`. |
| **04c** | `Flywheel_Spindle_Shaft` ([04c_Flywheel_Spindle_Shaft.step](file:///home/piyush/aegis_ws/cad/parts/04c_Flywheel_Spindle_Shaft.step)) | 1 | `Ø12 × 132 mm` vertical spindle (`Z = 80..212 mm`) | Steel spindle joining bearings, `12T` pinion, and flywheel hub. |
| **05** | `Inverted_Flywheel_Drum` ([05_Inverted_Flywheel_Drum.step](file:///home/piyush/aegis_ws/cad/parts/05_Inverted_Flywheel_Drum.step)) | 1 | `Ø240 × 42 mm` (`Z = 178..220 mm`), `20 mm` weighted outer rim, `6× Ø36 mm` vents | Mild Steel (`2.40 kg`, `I_fly = 0.0259 kg·m²`, `SF = 249×` @ `900 RPM`). |

### D. On-Plate Autonomous Electronics & Safety Hardware (`z = +48 mm`)
| ID | Component & CAD File | Qty | Dimensions & Placement (`X, Y, Z`) | Purpose |
|---|---|---|---|---|
| **18** | `Rule9_RF_EStop_Module` ([18_Rule9_RF_EStop_Module.step](file:///home/piyush/aegis_ws/cad/parts/18_Rule9_RF_EStop_Module.step)) | 1 | `80 × 70 × 3 mm` PCB + `30A` relay + `433 MHz` RX + `48 mm` whip antenna at `(-155, 0, 48)` | **Rule 9 Hardware E-Stop**: hard-cuts `24 V` motor bus in `16.8 ms` independent of MCUs. |
| **19** | `ESP32_MPU6050_PCB` ([19_ESP32_MPU6050_PCB.step](file:///home/piyush/aegis_ws/cad/parts/19_ESP32_MPU6050_PCB.step)) | 1 | `85 × 70 × 3 mm` PCB + ESP32 + 6-axis MPU-6050 IMU at `(+157.5, 0, 48)` | Real-time low-level PID (`500 Hz`) for pitch/yaw stabilization & IMU fusion. |
| **20** | `BTS7960_Motor_Driver_1, 2` ([20_BTS7960_Motor_Driver.step](file:///home/piyush/aegis_ws/cad/parts/20_BTS7960_Motor_Driver.step)) | 2 | `50 × 50 × 32 mm` (`46 × 46 × 28 mm` heatsink) at `(-125, -120, 48)` & `(+140, -120, 48)` | Dual `43 A` full H-bridge PWM motor drivers (1× Pendulum, 1× Flywheel). |
| **21** | `Raspberry_Pi_3B_Plus` ([21_Raspberry_Pi_3B_Plus.step](file:///home/piyush/aegis_ws/cad/parts/21_Raspberry_Pi_3B_Plus.step)) | 1 | `85 × 56 × 18 mm` at `(0, +143, 48)` | Autonomous vision & path-planning edge computer (replaces FlySky manual TX/RX). |
| **22** | `USB_WideAngle_Camera` ([22_USB_WideAngle_Camera.step](file:///home/piyush/aegis_ws/cad/parts/22_USB_WideAngle_Camera.step)) | 1 | `36 × 18 × 32 mm` body + `Ø24 × 16 mm` lens facing `+Y` at `(0, +194, 48)` | Forward-looking track cone/ramp/wrecking-box detection through clear PC shell. |
