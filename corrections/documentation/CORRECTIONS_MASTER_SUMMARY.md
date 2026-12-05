# Aegis 700 — Master Corrections Summary (Configuration B-R)

**Generated:** Thu Dec 03 2026  
**Source:** Aegis700_Design_Report.pdf + Simulation Analysis + Error Analysis  
**Location:** /home/piyush/aegis_ws/corrections/

---

## Overview

This document summarizes all **must-required corrections** for the Aegis 700 Configuration B-R design, derived from:

1. PDF design report analysis (Table 5.3, 5.4, 5.6, §5.4, §5.5, §5.12)
2. Simulation results (aegis_math_sim.py — 39.42 s course time, 54.95° peak pendulum)
3. Structural safety factor analysis (min SF = 2.82 on brass 14T pinion)
4. Error analysis (15 errors identified across 6 categories)

---

## Correction Priority Matrix

| # | Correction | Category | Priority | Files | Effort |
|---|-----------|----------|----------|-------|--------|
| C1 | Firmware current limit at 85% stall | Firmware | **CRITICAL** | firmware/ | Low (software) |
| C2 | Gear face width 10mm→12mm (14T/20T) | Mechanical | **CRITICAL** | mechanical/ | Medium (reorder parts) |
| C3 | Idler shaft Ø8→Ø12 | Mechanical | **CRITICAL** | mechanical/ | Medium (machine part) |
| C4 | Metal washers/bonded inserts under M4 | Mechanical | **HIGH** | mechanical/ | Low (add hardware) |
| C5 | Battery voltage sag mitigation (24V series) | Electrical | **HIGH** | electrical/ | Major (redesign power) |
| C6 | Brownout protection on ESP32 | Electrical | **MEDIUM** | firmware/ | Low (add supervisor IC) |
| C7 | MPU6050 vibration isolation | Mechanical | **MEDIUM** | — | Low (add grommets) |

---

## C1: Firmware Current Limit at 85% Stall (CRITICAL)

**Problem:** Brass 14T/20T mesh contact FOS = 0.97 at full stall (< 1.0 = failure)

**Solution:** Limit motor current to 85% of stall current in firmware

- Stall current: 9.0 A (pitch motor)
- Current limit: 7.65 A (85% of 9.0 A)
- Shell-side torque at limit: 11.73 N·m
- Contact FOS at limit: 1.15 (with 12 mm face width) — ADEQUATE

**Files:**
- `corrections/firmware/pitch_motor_current_limit.h` — Header with constants
- `corrections/firmware/pitch_motor_current_limit.c` — Implementation

**Integration:** Call `compute_pitch_torque_with_limit()` in the 1 kHz torque loop before sending PWM to H-bridge.

---

## C2: Gear Face Width 10mm→12mm (CRITICAL)

**Problem:** 14T/20T brass mesh contact FOS = 0.97 at stall with 10 mm face width

**Solution:** Order 14T pinion and 20T idler with 12 mm face width

- Contact stress scales inversely with face width
- FOS at 12 mm: 1.15 (adequate) vs 0.97 (failure) at 10 mm
- Materials: C36000 brass, ASTM B16/B16M, module 2

**Files:**
- `corrections/mechanical/gear_face_width_upgrade.md`

**Parts to reorder:**
- Item #15: Pinion 14T, m2 — specify 12 mm face width
- Item #16: Idler gear 20T, m2 — specify 12 mm face width

---

## C3: Idler Shaft Ø8→Ø12 (CRITICAL)

**Problem:** Modeled Ø8 idler shaft requires 10.5 mm minimum per ASME B106.1M (ns = 2)

**Solution:** Replace with Ø12 mm AISI 1045 cold-drawn steel shaft

- Mesh force at stall: 790 N
- Overhang: 13 mm
- Required: 10.5 mm; Adopted: 12 mm
- FOS on required size: 3.0

**Files:**
- `corrections/mechanical/idler_shaft_upgrade.md`

**STEP part:** `Idler_Shaft_D12_1045` (#93906) — already in ConfigB-R STEP

---

## C4: Equatorial Joint Washers/Bonded Inserts (HIGH)

**Problem:** Polycarbonate shell creeps under sustained bearing stress from M4 screws

**Solution:** Add metal washers (OD ≥ 9 mm) or bonded inserts under all 12 M4 screws

- FOS without washers: 3.2
- FOS with washers: 9.5
- Required: ≥ 2.0

**Files:**
- `corrections/mechanical/equatorial_joint_washers.md`

**Additional hardware:**
- 12 × M4 class 8.8 countersunk screws
- 12 × metal washers (SS or Al, OD ≥ 9 mm, thickness ≥ 1.0 mm)
- OR bonded brass inserts

---

## C5: Battery Voltage Sag Mitigation (HIGH)

**Problem:** 17.8 A peak current causes ~0.2 V sag (12.5 mΩ internal resistance)

**Solution Options:**
- **Option A (RECOMMENDED):** 24 V series battery config → halves current, 4× less copper loss
- **Option B:** Larger capacity batteries (12 Ah vs 7.2 Ah) → modest sag reduction
- **Option C:** Bulk capacitance at motor driver (4700 µF × 2) → transient sag reduction

**Files:**
- `corrections/electrical/battery_voltage_sag.md`

**Components to change (Option A):**
- Pitch motor: Johnson 24V 100 rpm (instead of 12V)
- Wheel motor: Johnson 24V 300 rpm (instead of 12V)
- Battery fuse: 15A (instead of 20A)
- Wire gauge: 12 AWG motor (instead of 10 AWG)

---

## C6: Brownout Protection on ESP32 (MEDIUM)

**Problem:** Battery voltage drop below ~6V causes ESP32 brownout → unpredictable GPIO → possible motor runaway

**Solution:** Add external supervisor IC (TPS3808) to hold ESP32 in reset if 5V rail drops below 4.5V

**Files:** None yet — add to PCB-C schematic

---

## C7: MPU6050 Vibration Isolation (MEDIUM)

**Problem:** Motor vibration and impacts (carton strikes) cause IMU noise → degraded pitch control

**Solution:** Mount MPU6050 on vibration-isolated PCB or rubber grommets + software low-pass filter

**Files:** None yet — add to PCB-C placement

---

## Implementation Order

```
Week 1:  C1 Firmware current limit (software — immediate)
Week 1:  C2 Gear face width order (place order with gear supplier)
Week 2:  C3 Idler shaft Ø12 (machine or order replacement)
Week 2:  C4 Washers/inserts (add to BOM, install at assembly)
Week 3:  C5 Battery voltage decision (12V parallel vs 24V series)
Week 3:  C6 Brownout protection (add to PCB-C rev 2)
Week 4:  C7 IMU isolation (add grommets, test)
Week 4:  Full system validation on track replica
```

---

## Verification After Corrections

| Test | Pass Criterion |
|------|---------------|
| Gear contact at stall | FOS ≥ 1.15 (with 12mm face + 85% current limit) |
| Idler shaft deflection | < 0.1 mm under 790 N load |
| Equatorial joint | No screw head embedding after 10 hours |
| Battery voltage sag | < 0.1 V at peak (with 24V) or < 0.2 V (with 12V) |
| ESP32 brownout | No reset at battery voltage > 6V |
| IMU noise | Pendulum angle noise < 2° RMS |
| Full course | Completes 64.6 m in < 90 s |

---

## Files in Corrections Folder

```
corrections/
├── documentation/
│   └── CORRECTIONS_MASTER_SUMMARY.md  (this file)
├── firmware/
│   ├── pitch_motor_current_limit.h    (C1 - header)
│   └── pitch_motor_current_limit.c    (C1 - implementation)
├── mechanical/
│   ├── idler_shaft_upgrade.md         (C3)
│   ├── gear_face_width_upgrade.md     (C2)
│   └── equatorial_joint_washers.md    (C4)
└── electrical/
    └── battery_voltage_sag.md         (C5)
```

---

**Bottom line:** Apply corrections C1–C4 before first power-on. These address the three critical failure modes: gear contact failure (C1, C2), shaft failure (C3), and shell creep (C4). Correction C5 (battery voltage) should be decided before ordering motors and electronics.
