# AEGIS 700 — Universal Master Engineering Report

**Project:** Aegis 700 Pendulum + Reaction-Wheel Spherical Robot  
**Competition:** IIT Bombay Techfest — *The Wrecking Ball Challenge* (Team Kyoto, MGM CET)  
**Active Configuration:** **Config B-R** *(baseline)* & **Config B-R2** *(upgraded for `4 × 4 ft` `11.34°` elevated ramp)*  
**Last Updated:** 2026-12-06  
**Workspace Root:** `/home/piyush/aegis_ws`

> **Design Isolation Rule:** Older workspace files referencing a `Ø600 mm` omni-wheel architecture (`parts_list.csv`, `Aegis_Sphere_Assembly.scad`) belong to an obsolete concept and **must not be mixed** with this `Ø700 mm` Config B-R / B-R2 pendulum architecture.

---

## 1. Executive Project State

| Subsystem | Current Status | Verification State |
|---|---|---|
| **Mechanical CAD (`Config B-R`)** | `Ø700 mm` split hemisphere + equatorial joiner ring, pole bosses, `14T–20T–35T` pitch train, lowered battery cradle | Master STEP & 25 FreeCAD parts exported; 2D & 3D HTML viewers live |
| **3D-Printed Segmented Shell (`Config B-R2`)** | `6.5 mm` gyroid-sandwich shell (`Ø705 mm OD / Ø692 mm ID`), 6 STL/STEP templates (`220×220 mm` bed compatible), clear PC viewing belt | **100% Verified** (`Valid=True`, `ClosedMesh=True`, `Fits220=True` in FreeCAD `1.1.3`) |
| **Dynamics & Ramp Physics** | True-mass coupled 2-DOF ODE updated for **`4 × 4 ft` ramps (`2.70°`, `5.17°`, `11.34°`)** + `7.35°` seesaw | Baseline (`11.73 N·m`) stalls at `Y=24.52 m`; **Upgraded `B-R2` (`23.18 N·m`) finishes `62.5 m` in `85.33 s`** |
| **KiCad 10 Hardware (`4 Modules`)** | `PCB-A` (Power/E-stop), `PCB-B` (`BTS7960` + `74HCT245`), `PCB-C` (`ESP32` + `MPU6050` + `Encoders`), `PCB-D` (`Pi Carrier + USB ESD`) | **100% Pass** (`kicad-cli 10.0.6` ERC=`0`, DRC=`0`, Unconnected=`0` across all 4 PCBs) |
| **Firmware (`ESP32` + `RPi`)** | `1 kHz` `PCNT` quadrature + `MPU6050` + current-clamped PD (`ESP32`), `20 Hz` OpenCV lane/gauntlet planner (`RPi`) w/ CRC8 UART | `esp32_aegis_ctrl.ino` C++ syntax clean (stub check); `aegis_planner.py` `py_compile` & `--dry-run` pass |
| **BOM & Cost Engineering** | 65-line BOM + 5 Spares analyzed across **Baseline → Option A → Option B → Option C** | Cut from **`₹102,382`** (`₹116,888` w/ contig.+spares) down to **`₹61,193.50` / `₹32,454.50` / `₹23,524.50`** |

---

## 2. Master File Inventory (`/home/piyush/aegis_ws`)

### 2.1 Core Engineering & Build Docs
- `README_Aegis700_Design.md` — Top-level architecture facts & warnings
- `design_report/pdf/Aegis700_Design_Report.pdf` & `design_report/extracted_text/aegis_design_report.txt` — 73-page design report
- `build_documentation/Aegis700_Machining_Drawing_Summary_B-R.md` — Master dimensions, gear/shaft tolerances, structural & controller specs
- `build_documentation/Aegis700_Parts_Ordering_List_B-R.md` — Mass-verified parts list (`25.49 kg`) & hardware requirements
- `build_documentation/Aegis700_Build_Checklist_B-R.md` — 6-phase fabrication, wiring & pre-flight checklist
- `build_documentation/SIMULATION_RESULTS_AND_OUTCOME_ANALYSIS.md` — Stress, failure modes, and mass-discrepancy findings
- `build_documentation/Aegis700_PCB_Schematic.md` & `build_documentation/Aegis700_PCB_Layout_and_Error_Analysis.md`
- `build_documentation/Aegis700_Cost_Reduced_BOM_B-R.csv` — Line-by-line Baseline vs Option A vs Option B BOM (`65` lines)
- `corrections/documentation/CORRECTIONS_MASTER_SUMMARY.md` — Gear face width (`12 mm`), idler shaft (`Ø12 mm`), equator washers, pitch current clamp

### 2.2 CAD, 2D Drawings, Interactive HTML Viewers & Printable STLs
- `cad/pendulum_configB-R/Aegis_Pendulum_700mm_Assembly_ConfigB-R.step` — Reference Config B-R STEP assembly
- `cad/Aegis_Pendulum_700mm_Assembly.FCStd`, `.step`, & `Aegis_Pendulum_700mm_Internal.step`
- `cad/parts/` — `01` through `25` individual `.FCStd` & `.step` subparts
- **3D-Printable Segmented Shell (`cad/build_printable_shell_stls.py` → `cad/printable_shell_6p5mm/`):**
  - `01_Polar_Cap_61902Boss.stl` / `.step` (`Qty 2`)
  - `02_Band1_Gore_psi14_40p5.stl` / `.step` (`Qty 24`)
  - `03_Band2_Gore_psi40p5_65.stl` / `.step` (`Qty 24`)
  - `04_Band3_Side_psi65_82p5.stl` / `.step` (`Qty 24`)
  - `05_Camera_Band_psi82p5_97p5.stl` / `.step` (`Qty 12`, windowed frame)
  - `06_Clear_PC_Window_Insert.stl` / `.step` (`Qty 12`, clear `2.5 mm` PC insert)
  - `Aegis700_Printable_Shell_Sample_Stack.step` (staggered multi-band preview)
- **PDFs & HTML Viewers:**
  - `Aegis_Shell_700mm_2D_3View.pdf` (`cad/Aegis_Shell_700mm_2D_3View.png`, `cad/Aegis_Shell_700mm_2D_Page2_Separated.png`)
  - `Aegis_Sphere_2D_Design_Spec.pdf`, `Aegis_Sphere_Full_Specifications.pdf`, `Aegis_Sphere_BOM_And_System_Architecture.pdf`, `Aegis_Sphere_Complete_Components_And_Mechanisms.pdf`, `Aegis_Sphere_Electrical_Wiring_Sketch.pdf`
  - `aegis_3d_cad_viewer.html`, `aegis_enclosure_3d_animation.html`, `aegis_track_simulation.html`, `aegis_electrical_wiring_sketch.html`, `spherical_robot_2d_view.html`

### 2.3 KiCad 10 Project (`build_documentation/kicad/`)
- Generator: `build_documentation/kicad_rebuild_verified.py`
- Project & Libraries: `aegis700_prod.kicad_pro`, `Aegis_Symbols.kicad_sym`, `sym-lib-table`, `MANIFEST.json`, `DRC_Summary.md`
- 4-Layer Modules (`.kicad_sch` + `.kicad_pcb` each):
  - `PCB-A_PowerDistribution/` (`130 × 95 mm`)
  - `PCB-B_MotorDriver/` (`168 × 125 mm`)
  - `PCB-C_Controller/` (`155 × 125 mm`)
  - `PCB-D_PiCarrier/` (`110 × 80 mm`)

### 2.4 Simulations & Firmware
- `sim/aegis_math_sim.py` — True-mass coupled 2-DOF Euler-Lagrange ODE (`Baseline B-R` vs `Upgraded B-R2`)
- `sim/aegis_engineering_metrics.json` & `sim/aegis_math_sim_results.png`
- `sim/Aegis_Pendulum_IIT_Bombay_Sim.blend`, `run_blender_track_sim.py`, `run_blender_sector2_4_sim.py`, `meshes/`, `renders/`
- `firmware/esp32_aegis_ctrl/esp32_aegis_ctrl.ino` — `1 kHz` ESP32 controller (`PCNT` + `MPU6050` + `BTS7960` + `CRC8 UART`)
- `firmware/rpi_aegis_planner/aegis_planner.py` — `20 Hz` OpenCV lane & gauntlet planner

### 2.5 Fundraising & Budgets (`fundraising/`)
- `Itemized_Master_Budget_and_Quotations.md`, `College_Funding_Proposal_MGM.md`, `Aegis_Investor_Pitch_Deck.pdf`, `Letter_to_Director_MGM.pdf`, `Letter_to_HOD_Cheque_Grant_MGM.pdf`, `Aegis_Executive_OnePager.pdf`, `Aegis_Proof_of_Concept_Report.pdf`

---

## 3. Mechanical Specifications, Safety Factors & Structural Design (`Config B-R`)

Coordinate frame: Origin `O` at sphere center, **`+X` = forward travel**, **`Y` = polar rolling axis**, **`+Z` = vertical up**.

| Subsystem | Key Specs & Tolerances | Mass (kg) | Critical Limits / Notes |
|---|---|---:|---|
| **Outer Shell Assembly** | `Ø700 mm` OD (`4 mm` extruded PC, `R_in = 346 mm`) + `6061-T6` equator ring (`16 × 6 mm`) + `2×` pole bosses (`Ø28 H7`) + `61902-2RS1` (`15×28×7 mm`) + `35T m2` brass output gear (`+Y`) | `8.47` | `0.8 ft` drop (`61.0 J`): `3.80 kN`, `15.2 g`, `25.7 MPa` (`FOS 2.4`), ridge strain `4.1%` vs `6%` yield. **Minimum `12×` Class 8.8 M4 screws w/ washers/inserts at equator (`FOS 10.4` shear).** |
| **Internal Frame & Deck** | `Ø570 × 8 mm` G-10 deck (`35%` pockets, `FOS 166`) + `4× Ø14 × 248 mm` `6061-T6` rods (`λ=70.9`, buckling `FOS 16.7`) + `6061-T6` tie ring (`r 230–250, z=-55`) + `4× CY-25` ball transfers (`Ø28`, `r=328.2`, `3.8 mm` clearance) + `2×` polar trunnions (`Ø15 k6`) + hanger brackets | `9.57` | Upper/mid placement raises CoG; lightening G-10 → `12 mm` marine ply & hollow MS-rim flywheel saves `~2–3 kg` above `O`. |
| **Pendulum & Batteries** | `1045 CD` `Ø12` pivot shaft (locked by `Ø8 H7` pin), `A36` arm+bob (`26×20 mm`), lowered `6061-T6` cradle (`z=-305`), `2× 12 V 7.2 Ah` SLA parallel (`14.4 Ah`, `172.8 Wh`, `2.35 kg/ea`) | `7.45` | Keeps CoG `79.6 mm` below `O` (`mi·g·Li = 13.29 N·m` in `B-R`). **Do NOT swap SLA for light Li-ion** without compensating ballast. |
| **Pitch Drive Train** | Johnson `12 V 100 rpm` (`Ts=6.0 N·m` assumed) → `14T` → `20T` (on **`Ø12` 1045 idler**, `d_min=10.5 mm`) → `35T` (`n=2.5:1`, center dist `34 / 55 mm`, `b=12 mm`) | *(incl. above)* | **`14T/20T` C36000 brass contact `FOS = 0.97` at full stall (`110 MPa` bending, `SF=2.82`)** → requires `85%` current limit OR **steel (`EN8/C45`) gears + `4.2:1` upgrade**. |
| **Reaction Wheel (Yaw)** | Johnson `12 V 300 rpm` (`Ts=1.8 N·m`) → `3:1` step-up (`36T:12T m2` or `GT2 60T:20T`) → `Ø12` spindle (`2× 6001-2RSH`, `45 mm` overhang) → `Ø240×42 mm` drum (`900 rpm` max, `Iw=0.0227 kg·m²`) | *(incl. above)* | Peak torque `0.552 N·m` (`3.4×` `0.16 N·m` breakaway), hoop stress `0.35 MPa`, `ω_crit = 16,100 rpm` (`18×` max). |
| **Total Robot (`B-R`)** | — | **`25.49`** | Bench-test Johnson stall torques (`≥5.5 N·m` pitch, `≥1.8 N·m` wheel) before final freeze. |

---

## 4. Competition Ramp Physics (`4 × 4 ft` Ramps) & Pendulum Mass Windows

Because the actual track ramps have a **`4 × 4 ft` (`1.219 m`) footprint** with heights **`0.2 ft` (`2.70°`), `0.4 ft` (`5.17°`), and `0.8 ft` (`11.34°`)** (steeper than the `6.96°` `2.0 m` ramp in the original PDF), quasi-static torque balance requires:
$$\tau_{\text{grav}} = (m_p \cdot L_{\text{bob}} - 0.731)\,g\,\sin(80^\circ) \ge (M_{\text{rest}} + m_p)\,g\,R\,(\sin\gamma + C_{rr}\cos\gamma) \le \tau_{\text{motor,max}}$$
with $R = 0.350\,\text{m}$, $C_{rr} = 0.012$, $L_{\text{bob}} = 0.300\,\text{m}$, $M_{\text{rest}} = 18.04\,\text{kg}$.

### 4.1 Feasible Pendulum Mass Window (`m_p` = Batteries + Cradle + Arm + Bob)

| Configuration | `0.2 ft` (`2.70°`) `[min, max]` | `0.4 ft` (`5.17°`) `[min, max]` | **`0.8 ft` (`11.34°`) `[min, max]`** | Verdict on `11.34°` Ramp |
|---|---|---|---|---|
| **`Config B-R` Current** (`18.04 kg` frame, `13.80 N·m` `2.5:1`) | `3.98 – 49.98 kg` | `5.25 – 21.34 kg` | **`9.15 – 1.25 kg` ❌** | **Infeasible statically** (`m_min > m_max`). Needs `v0 ≥ 1.05–1.5 m/s` momentum or motor stalls at `Y=24.52 m`. |
| **`B-R` + `25 N·m` Drive** (`4.5:1` steel or `60 rpm` motor) | `3.98 – 105.2 kg`* | `5.25 – 53.3 kg`* | **`9.15 – 16.90 kg`** (`M_tot = 27.2–34.9 kg`) | **Feasible** (`10.5–12.5 kg` sweet spot; `+3 to +5 kg` bob). |
| **`Config B-R2` Lightened Upper** (`-3 kg` → `15.04 kg`, `25 N·m` Drive) | `2.39 – 108.2 kg`* | `3.40 – 56.3 kg`* | **`6.48 – 19.90 kg`** (`M_tot = 21.5–34.9 kg`) | **OPTIMAL (`7.5–10.0 kg`):** Existing `7.45 kg` SLA+arm climbs statically! |

*\*Keep total robot mass `M_tot ≤ 30–32 kg` (`m_p ≤ ~14 kg`) so `61902-2RS1` pole bearings (`C0 = 2.24 kN`) retain `s0 ≥ 1.3` on landing.*

### 4.2 Verified ODE Simulation Results (`sim/aegis_math_sim.py`)

| Metric (`aegis_engineering_metrics.json`) | `Config B-R` Baseline | `Config B-R2` Upgraded |
|---|---:|---:|
| Total Mass / Internal CoG `L_i` | `25.49 kg` / `79.6 mm` | **`24.00 kg` / `114.0 mm`** |
| Max Pendulum Moment (`80°`) / Motor Stall | `13.09 N·m` / `11.73 N·m` | **`17.29 N·m` / `23.18 N·m`** |
| Max Static Gradeability | `7.91°` | **`11.32°`** |
| `62.5 m` Course Completion (`4×4 ft` ramps + seesaw) | **Failed (`24.52 m` stall)** | **Completed (`85.33 s`, `77.22°` peak)** |

---

## 5. 3D-Printed Segmented Sphere (`6.5 mm` Gyroid Sandwich, `≤ 220×220 mm` Beds)

- **Why NOT solid `6 mm`:** `100%`-solid `6 mm` PETG weighs `12.4–13.8 kg`, dropping max gradeability to **`6.60°`** (stalls on ramps).
- **Selected Wall Design (`6.5 mm` Sandwich):** `1.5 mm` outer skin + `35%` gyroid infill core + `1.2 mm` inner skin (`R_in = 346.0 mm` kept fixed → `OD = 705 mm`). Delivers **`3.42×` bending stiffness** of `4 mm` solid PC while holding shell weight to **`~8.3 kg`** (`7.75°+` baseline gradeability).
- **Filament Ranking:**
  1. **Impact-Modified PC / PC-PBT (`PolyMax PC-PBT`):** `25–35 kJ/m²` impact; needs enclosed `260–280°C` printer; **`10–11 × 1 kg` spools** (`~₹28k–₹40k`).
  2. **Tough / Impact-Modified PETG (`PETG+`):** Best practical choice on college printers (`235–245°C`, `8–10%` break elongation, strong Z-fusion); **`11 × 1 kg` spools** incl. `+22%` support/scrap (`₹10.5k–₹13.5k`).
  3. **Avoid:** **PLA/PLA+** (shatters `<2%`), **ABS** (warps), **CF/GF filaments** (Z-layer delamination under `15.2 g` shock).
- **Generated Printable STLs (`cad/printable_shell_6p5mm/`):**
  - `01_Polar_Cap_61902Boss.stl` (`Qty 2`, `194.9×194.8×20.1 mm`, `172.1 cm³`) — monolithic pole hub w/ `Ø28 H7` pocket & `6× M4` steel-washer backing holes.
  - `02_Band1_Gore_psi14_40p5.stl` (`Qty 24`, `177.7×128.9×21.5 mm`, `90.1 cm³`), `03_Band2_Gore_psi40p5_65.stl` (`Qty 24`, `168.6×177.6×25.7 mm`, `142.0 cm³`), `04_Band3_Side_psi65_82p5.stl` (`Qty 24`, `125.4×194.3×24.7 mm`, `121.7 cm³`).
  - `05_Camera_Band_psi82p5_97p5.stl` (`Qty 12`, `115.2×198.6×25.0 mm`, `43.4 cm³`) + `06_Clear_PC_Window_Insert.stl` (`Qty 12`, `71.2×159.8×13.5 mm`, `29.6 cm³` cold-bent clear `2.5 mm` PC strips keeping `360°` optical visibility along the rolling circle).
  - **Joining:** `15 mm` stepped overlap flanges + `100%` solid perimeter walls + `M4` heat-set inserts + flexible **Sikaflex 221 / Araldite AW106** (staggered `15°`, bolted equator seam kept removable).

---

## 6. Electronics, Encoders, Rule 9 E-Stop & KiCad 10 Hardware

### 6.1 Key Electrical Specs & Safety Design
- **Power:** `2× 12 V 7.2 Ah` SLA parallel → `25 A` ATO fuse → `50 A` isolator → `40 A` Rule 9 relay switching **only Motor `12V4_SW`**. `MP1584`/`XL4015` `5.1 V 5 A` buck taps *upstream* of relay (`SR560` reverse-polarity guard) feeding RPi + camera + ESP32 + `AMS1117-3.3` + `TPS3808G50` brownout reset.
- **Drivers (`PCB-B`):** `2× BTS7960 (IBT-2)` (`43 A`), `U3` **`74HCT245N`** `3.3 V → 5 V` octal buffer (`V_IH` fix for `74HC244`), `1 kΩ + 100 Ω + BAT54S` `IS` current-sense clamps (`GPIO34/35`, `~0.118 V/A`), `GPIO33 (DRV_EN)` dual `10 kΩ` pull-downs.
- **Encoders (`2×`, Added on `PCB-C` `J6`/`J7`):** Incremental Quadrature `A/B`, **`360–600 PPR` (`1,440–2,400 CPR` `4×` on ESP32 `PCNT`)**, `LPD3806-360BM-G5-24C` (`Ø6 mm` shaft, `5 V` supply, **NPN open-collector pulled up to `3.3 V`** via `2.2 kΩ` + `10 nF` cap). Avoid `AS5600` (`0x36` I2C clash).
- **Rule 9 Wireless E-Stop:** Continuous heartbeat TX (`< 200 ms` dead-man cutoff). If replacing dual Nanos with `433 MHz ASK` RX/TX + `555` watchdog, **gate via `HT12E`/`HT12D` (`VT` pin)** so idle AGC RF noise cannot falsely latch the `555`.
- **KiCad Verification (`kicad-cli 10.0.6`):** `PCB-A` (`130×95 mm`), `PCB-B` (`168×125 mm`), `PCB-C` (`155×125 mm`), and `PCB-D` (`110×80 mm`) all verified with **`0` ERC errors, `0` DRC violations, and `0` unconnected nets**.

### 6.2 Verified ESP32-WROOM-32 (`PCB-C`) Pin Map & UART Protocol
- **Pitch Axis:** `PITCH_PWM = GPIO16`, `PITCH_DIR = GPIO18`, `PITCH_IS = GPIO34`, `ENC_PITCH_A/B = GPIO25/26` (`PCNT_UNIT_0`)
- **Wheel Axis:** `WHEEL_PWM = GPIO19`, `WHEEL_DIR = GPIO23`, `WHEEL_IS = GPIO35`, `ENC_WHEEL_A/B = GPIO13/14` (`PCNT_UNIT_1`)
- **System / Bus:** `DRV_EN = GPIO33`, `ESTOP_RC = GPIO27`, `VBAT_ADC = GPIO32`, `I2C_SDA/SCL = GPIO21/22` (`MPU6050`), `UART = GPIO1/3` (`115200 bps` direct `3.3 V` via `100 Ω` to RPi `GPIO14/15`, `20 Hz` binary frames w/ `CRC8-0x07`).

---

## 7. BOM & Cost-Reduction Summary (`INR ₹`)

| Cost Tier | Subtotal (`₹`) | w/ `12%` Contingency (`₹`) | Spares `S1–S5` (`₹`) | Key Strategy |
|---|---:|---:|---:|---|
| **Baseline** (`Config B-R` Excel) | `102,382.00` | `114,667.84` | `2,220.50` | Retail/single-off CNC + plug mould (`F1+F2+R8 = ₹28,750`) + custom gears (`₹4,850`) |
| **Option A** (Zero-Redesign DFM + Wholesale) | `61,193.50` (`-40.2%`) | `68,536.72` | `1,143.00` | Free-blow open ring, nest `R2` inside `R1` center drop, MS-rim flywheel, stock gear blanks, wholesale `NBC 61902` & `CY-25A` |
| **Option B** (College Workshop Max Cut) | `32,454.50` (`-68.3%`) | `36,349.04` | `1,143.00` | Stock `Ø700` domes, 4-arc split ring (`500×500×8` plate), `Pi Zero 2 W` (`₹1,750`), `MPU6050` (`₹180`), college lathe/drill, skip anodising |
| **Option C** (Deep Cut w/ Lab-Loaned `Pi`) | **`23,524.50`** (`-77.0%`) | **`26,347.44`** | `1,143.00` | Above + `12 mm` marine ply deck (`FOS 166` G-10 replaced), `GT2` belt step-up, `HT12E/D+555` E-stop, `EN8` steel pitch gears, Nagdevi/Lamington batch buying |

**Non-Negotiable Items (Do NOT Cut):** `E10 74HCT245 (₹60)`, `E11 BAT54S+1kΩ (₹80)`, `E3` `2× SLA` ballast (`₹1,780`), bolted equator M4 hardware (`C1`), and `12 mm` steel `14T/20T` pitch gear face width (`EN8` steel upgrade fixes `FOS = 0.97` stall limit).

---

## 8. Immediate Pre-Build Action Plan

1. **Bench-test Johnson pitch & wheel motors** (verify `≥ 5.5–6.0 N·m` stall torque, or procure `60 rpm` variant / `4.2:1` `EN8` steel gearset for the `11.34°` ramp).
2. **Test print 1× `01_Polar_Cap_61902Boss.stl` + 1× `02_Band1_Gore_psi14_40p5.stl`** (`6.5 mm` gyroid sandwich in Tough PETG) to validate lap-joint fit, `61902` press fit, and M4 insert pull-out.
3. **Send 4-layer Gerbers from updated KiCad `PCB-A..D`** (all `0 ERC / 0 DRC`) and wire `2× 360 PPR` `LPD3806` open-collector encoders to `J6/J7` (`3.3 V` pull-ups).
4. **Flash `esp32_aegis_ctrl.ino` & deploy `aegis_planner.py`**, tune inner/outer PID & `CURRENT_CLAMP_A` on a `11.34°` (`4 × 4 ft`) plywood test ramp, and run an ASTM-style `0.8 ft` drop test on the shell before competition.
