# Aegis 700 — Mechanical Correction: Gear Face Width 10mm→12mm

**Configuration:** B-R (Recommended)  
**Source:** Aegis700_Design_Report.pdf §5.4, Table 5.3, Table 5.6  
**Status:** MUST REQUIRED — Brass 14T/20T contact FOS = 0.97 at full stall (< 1.0)

---

## Problem

| Mesh | Face Width (Modeled) | Face Width (Required) | Contact FOS at Stall | Status |
|------|---------------------|----------------------|---------------------|--------|
| 14T pinion / 20T idler (brass) | 10 mm | 12 mm | 0.97 | ❌ FAILS at stall |
| 14T pinion / 20T idler (brass) | 10 mm | 12 mm | 2.35 | ✓ OK at rated torque |

The brass 14T/20T mesh reaches its static contact limit (FOS 0.97) only if the pitch motor is held at full stall. Since the robot works near stall on the 0.8 ft ramp and seesaw, this is a real operating condition.

---

## Correction

**Increase face width of 14T pinion and 20T idler gears from 10 mm to 12 mm.**

### Part Specification

| Parameter | 14T Pinion | 20T Idler |
|-----------|------------|-----------|
| Part name | Spur Gear Brass 14T | Spur Gear Idler 20T |
| Material | C36000 free-cutting brass | C36000 free-cutting brass |
| Specification | ASTM B16/B16M | ASTM B16/B16M |
| Module | 2 mm | 2 mm |
| Teeth | 14 | 20 |
| Pressure angle | 20° | 20° |
| Face width (OLD) | 10 mm | 10 mm |
| Face width (NEW) | **12 mm** | **12 mm** |
| Center distance | 34 mm | 55 mm |
| Contact FOS at stall (10 mm) | 0.97 | — |
| Contact FOS at stall (12 mm) | **1.15** | — |
| Contact FOS at rated torque | 2.35 | 2.92 |
| Mass | 0.045 kg | 0.099 kg |

### Contact Stress Calculation

The contact stress σ_H scales inversely with face width:

σ_H(12mm) = σ_H(10mm) × (10/12) = σ_H(10mm) × 0.833

At stall:
- σ_H(10mm) = 533 MPa (reaches py = 1.67 × Sy = static limit)
- σ_H(12mm) = 533 × 0.833 = 444 MPa
- FOS at 12mm = 444 / (1.67 × 310 × 0.833) ≈ 1.15 — ADEQUATE

### STEP File Reference

- Part IDs: `Spur_Gear_Brass_14T` (#60647), `Spur_Gear_Idler_20T` (#67320)
- File: `Aegis_Pendulum_700mm_Assembly_ConfigB-R.step`
- BOM Items: #15, #16

### Installation Notes

1. Order gears with **12 mm face width** (not standard 10 mm)
2. Verify gear blank diameter accommodates wider face
3. Check center distances unchanged (34 mm and 55 mm)
4. Ensure proper gear mesh alignment (backlash 0.1–0.2 mm)
5. Use threadlocker on gear set screws

---

## Verification Checklist

- [ ] 14T pinion ordered with 12 mm face width (C36000 brass, ASTM B16)
- [ ] 20T idler gear ordered with 12 mm face width (C36000 brass, ASTM B16)
- [ ] Gear tooth contact pattern verified (centered on tooth face)
- [ ] Backlash measured (0.1–0.2 mm)
- [ ] Center distances verified (34 mm motor-idler, 55 mm idler-output)
- [ ] Firmware current limit set to 85% of stall (see firmware correction)

---

## Files Affected

- `Aegis700_Design_Report.pdf` — Table 5.3, §5.4, Table 5.6 (already lists 12 mm rec.)
- `Aegis700_Parts_Ordering_List_B-R.md` — Items #15, #16 (already lists 12 mm rec.)
- `Aegis700_Machining_Drawing_Summary_B-R.md` — Section 5 (already lists 12 mm rec.)
- `Aegis700_Build_Checklist_B-R.md` — Pre-flight item (already lists 12 mm face)
