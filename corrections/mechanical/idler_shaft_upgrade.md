# Aegis 700 — Mechanical Correction: Idler Shaft Upgrade Ø8→Ø12

**Configuration:** B-R (Recommended)  
**Source:** Aegis700_Design_Report.pdf §5.5, Table 5.4  
**Status:** MUST REQUIRED — As-modeled Ø8 shaft is inadequate

---

## Problem

| Parameter | As Modeled | Required | Status |
|-----------|------------|----------|--------|
| Idler shaft diameter | Ø8 mm | Ø10.5 mm minimum | ❌ INADEQUATE |
| Adopted diameter (B-R) | Ø12 mm | Ø10.5 mm minimum | ✓ Adequate |

The idler shaft carries the resultant of the two mesh forces at stall:
- W = 2 × Wt × cos(30°) / cos(20°) = 790 N
- Overhang from bracket: 13 mm
- Required diameter per ASME B106.1M (ns = 2): **10.5 mm**

The modeled Ø8 shaft has a factor of safety of only 2.6 on the required size and will fail under stall conditions.

---

## Correction

**Replace Ø8 idler shaft with Ø12 mm AISI 1045 cold-drawn steel shaft.**

### Part Specification

| Parameter | Value |
|-----------|-------|
| Part name | Idler Shaft D12 1045 |
| Material | AISI 1045 cold-drawn steel |
| Diameter | Ø12 mm |
| Length | Per STEP assembly |
| Yield strength (Sy) | 530 MPa |
| Endurance strength (Se) | 254 MPa |
| Fatigue stress concentration (Kf) | 1.4 |
| Required diameter (ASME B106.1M, ns=2) | 10.5 mm |
| Adopted diameter | 12 mm |
| Factor of safety on required size | 3.0 |
| Mass | 0.043 kg |

### STEP File Reference

- Part ID: `Idler_Shaft_D12_1045` (#93906)
- File: `Aegis_Pendulum_700mm_Assembly_ConfigB-R.step`
- BOM Item: #17

### Installation Notes

1. Press-fit or keyway-mount the 20T idler gear onto the Ø12 shaft
2. Ensure shaft runs true (TIR < 0.05 mm)
3. Lubricate bearing interfaces with high-pressure grease
4. Check shaft deflection under 790 N stall load (< 0.1 mm)

---

## Verification Checklist

- [ ] Ø12 shaft machined to AISI 1045 CD specification
- [ ] Shaft diameter measured at multiple points (12.00 ± 0.05 mm)
- [ ] 20T gear mounted with proper keyway/press fit
- [ ] Shaft rotates freely in bearings
- [ ] No visible deflection under hand-applied stall torque
- [ ] ASME B106.1M calculation verified (FOS ≥ 3.0)

---

## Files Affected

- `Aegis_Pendulum_700mm_Assembly_ConfigB-R.step` — Part #93906 (already updated in ConfigB-R)
- `Aegis700_Design_Report.pdf` — Table 5.4, §5.5 (already reflects Ø12 in B-R)
- `Aegis700_Parts_Ordering_List_B-R.md` — Item #17 (already lists Ø12 recommended)
- `Aegis700_Machining_Drawing_Summary_B-R.md` — Section 7 (already lists Ø12)
