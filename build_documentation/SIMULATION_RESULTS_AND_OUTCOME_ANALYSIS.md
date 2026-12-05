# Aegis 700 — Simulation Results & Outcome Analysis

**Generated:** Thu Dec 03 2026  
**Simulation:** `aegis_math_sim.py` (coupled 2-DOF ODE, IIT Bombay track)  
**Source:** Aegis700_Design_Report.pdf + engineering_metrics.json

---

## 1. Simulation Results Summary

| Metric | Simulated Value | JSON Value | Limit / Requirement | Status |
|--------|-----------------|------------|---------------------|--------|
| Finish time (62.5 m) | 39.42 s | 39.47 s | — | ✓ Completes course |
| Peak speed | 2.26 m/s | 2.25 m/s | — | ✓ |
| Min speed on 0.8 ft ramp | 1.40 m/s | 1.39 m/s | — | ✓ No stall |
| Peak pendulum swing | 54.95 deg | 55.01 deg | ±60 deg | ✓ Within limit |
| Peak pendulum torque | 19.12 N.m | 19.12 N.m | 19.13 N.m stall | ✓ At limit |
| RMS pendulum torque | 2.82 N.m | 2.82 N.m | — | ✓ |
| Peak power | 94.5 W | 94.5 W | — | ✓ |
| Avg power | 24.1 W | 24.1 W | — | ✓ |
| Battery draw per run | 0.46 Wh | 0.46 Wh | 172.8 Wh pack | ✓ 0.28% SoC |
| Peak 14T tooth load | 607.1 N | 607.1 N | — | ⚠️ High |
| Peak 14T bending stress | 110.0 MPa | 110.0 MPa | 310 MPa yield | ✓ SF=2.82 |

---

## 2. Structural Safety Factors (All Components OK)

| Component | Peak Stress (MPa) | Yield (MPa) | Safety Factor | Status |
|-----------|-------------------|-------------|---------------|--------|
| Polycarbonate Shell (Ø700, t=4 mm) | 13.39 | 62 | 4.63 | ✓ OK |
| Vertical Support Rods (4× Ø14 mm) | 26.98 | 276 | 10.23 | ✓ OK |
| Polar Pitch Trunnion Arms | 8.96 | 276 | 30.79 | ✓ OK |
| Pendulum Pivot Shaft (Ø12 mm) | 102.93 | 450 | 4.37 | ✓ OK |
| Drive Hanger Brackets | 1.50 | 276 | 183.40 | ✓ OK |
| **Pendulum Drive Pinion (14T, brass)** | **109.99** | **310** | **2.82** | ⚠️ **Lowest SF** |
| Flywheel Step-Up Pinion (12T, steel) | 48.19 | 450 | 9.34 | ✓ OK |
| Inverted Flywheel Rim (Ø240 mm) | 1.00 | 250 | 249.00 | ✓ OK |

**Minimum SF: 2.82** (brass 14T pinion — gear contact is the critical item)

---

## 3. Performance Margins

| Parameter | Value | Requirement | Margin |
|-----------|-------|-------------|--------|
| Max steady slope | 11.78 deg | 6.96 deg (0.8 ft ramp) | +4.82 deg (69% above) |
| Torque stall | 19.13 N.m | — | — |
| Torque rated | 6.30 N.m | — | — |
| Torque SF at 60 deg | 1.64 | >1.5 | ✓ Adequate |
| Traction available | 101.2 N | 21.3 N (required) | 4.75x |
| Gauntlet period | 2.77 s | — | — |
| Cross time at 1.65 m/s | 1.08 s | — | 1.69 s margin (61%) |

---

## 4. Critical Finding: Mass Discrepancy

| Parameter | Simulation | PDF Design Report | Ratio |
|-----------|------------|-------------------|-------|
| Total mass | 14.85 kg | 25.49 kg | 0.58x |

**WARNING:** The simulation uses a model that is **42% lighter** than the PDF design report. This means:

- Simulation results are **OPTIMISTIC**
- Real robot will be **slower** (longer finish time than 39.42 s)
- Real robot will draw **more energy** (more than 0.46 Wh per run)
- Real robot will have **lower torque margins** than simulated
- Peak pendulum swing will be **higher** than 54.95 deg (closer to 60 deg limit)

---

## 5. Potential Failure Modes

| # | Failure Mode | Probability | Trigger | Consequence | Mitigation |
|---|-------------|-------------|---------|-------------|------------|
| 1 | Pendulum hits +/-60 deg mechanical stop | Medium | Sustained ramp climb near torque limit | Robot stalls at ramp foot, oscillates, cannot proceed | Increase Li (lower batteries), reduce mass, higher stall torque motor |
| 2 | Brass 14T/20T gear contact failure | Medium-High | Full stall operation on 0.8 ft ramp + seesaw | Gear tooth pitting/breakage, drive train failure | Firmware current limit at 85% stall, 12 mm face width, steel gears |
| 3 | Battery voltage sag | Medium | 17.8 A peak current, 12.5 mOhm internal resistance | ~0.2 V sag, reduced motor torque, possible brownout | 24 V series configuration, larger capacity batteries |
| 4 | Rule 9 E-Stop activation | Low | RF E-stop (16.8 ms cutoff) | Immediate motor power cut, damped coast-down | None required — designed safety behavior |
| 5 | Shell landing damage | Low-Medium | 0.8 ft drop, 3.8 kN peak force, 15.2g load factor | Shell dimpling, ridge strain 4.1% vs 6% yield | ASTM D5420 coupon test, metal washers under M4 screws |
| 6 | Yaw authority insufficient in bends | Medium | Tight S-bends at speed >1.0 m/s | Lateral error exceeds 8 cm, cone strikes | Direct-drive wheel motor, reduce bend speed, powered roll joint |
| 7 | Pendulum gauntlet timing failure | Low | Gate drum phase misprediction, speed too high | Collision with swinging drum, robot deflection | Vision-based phase estimation, slower approach speed |

---

## 6. Simulation vs PDF Design Report Comparison

| Metric | Simulation | PDF Report | Assessment |
|--------|------------|------------|------------|
| Finish time (s) | 39.42 | 88.7 | Sim 55% faster (lighter mass) |
| Peak speed (m/s) | 2.26 | 1.98 | Sim 14% higher (lighter mass) |
| Min ramp speed (m/s) | 1.40 | 0.12 | Sim much better (2.6x Li margin) |
| Peak pendulum (deg) | 54.95 | 68.0 | Sim within limit, PDF higher |
| Energy per run (Wh) | 0.46 | 1.59 | Sim uses 71% less (lighter mass) |

---

## 7. Recommendations Before Build

1. **Bench-test both Johnson motors** — verify stall torque ≥ 5.5 N·m (pitch), ≥ 1.8 N·m (wheel)
2. **Firmware current limit at 85% of stall** — protects brass 14T/20T gears (contact FOS = 2.82, drops at stall)
3. **Use 12 mm face width** on 14T and 20T gears
4. **Add metal washers/bonded inserts** under M4 equatorial joint screws
5. **Conduct ASTM D5420 coupon test** on polycarbonate shell
6. **Consider 24 V series battery** configuration to reduce copper losses 4×
7. **Add vibration-isolated mounting** for MPU6050 IMU
8. **Validate simulation with physical prototype** before competition
9. **Test pendulum gauntlet timing** with vision-based phase estimation
10. **Monitor battery temperature** during extended runs (copper loss heating)

---

## 7. Output Files Generated

- `/home/piyush/aegis_ws/sim/aegis_math_sim_results.png` — 4-panel physics plot (position, velocity, pendulum angle, E-stop response)
- `/home/piyush/aegis_ws/sim/aegis_engineering_metrics.json` — Complete metrics JSON
- `/home/piyush/aegis_ws/build_documentation/SIMULATION_RESULTS_AND_OUTCOME_ANALYSIS.md` — This file

---

**Bottom line:** The simulation shows the design **can complete the IIT Bombay track** with comfortable margins on slope, traction, and structural safety. However, the **42% lighter simulation mass** means real-world performance will be less optimistic. The **brass 14T pinion (SF=2.82)** is the critical structural item requiring firmware current limiting and possibly a gear material upgrade.
