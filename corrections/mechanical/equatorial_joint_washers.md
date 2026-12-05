# Aegis 700 — Mechanical Correction: Equatorial Joint Washers/Bonded Inserts

**Configuration:** B-R (Recommended)  
**Source:** Aegis700_Design_Report.pdf §5.12, Table 5.6  
**Status:** MUST REQUIRED — Polycarbonate shell creeps under sustained bearing stress

---

## Problem

| Parameter | Without Washers | With Washers/Inserts | Required |
|-----------|-----------------|---------------------|----------|
| Bearing stress on 4 mm PC wall | FOS = 3.2 | FOS = 9.5 | ≥ 2.0 |
| Stress area per screw | As = 8.78 mm² | 3× area (spread load) | — |
| Shear force per screw (4 of 12 effective) | 313 N | 313 N | — |
| Shear stress per screw | 35.7 MPa | 35.7 MPa | — |
| Shear FOS (property class 8.8) | 10.4 | 10.4 | ≥ 2.0 |

Polycarbonate creeps under sustained bearing stress. Without washers or bonded inserts, the M4 screws will embed into the shell wall over time, loosening the equatorial joint and potentially causing shell separation.

---

## Correction

**Add metal washers or bonded inserts under all 12 M4 countersunk screws at the equatorial joint.**

### Part Specification

| Parameter | Value |
|-----------|-------|
| Screw type | M4 countersunk, property class 8.8 |
| Screw quantity | 12 (6 per hemisphere) |
| Washer material | Stainless steel or aluminum |
| Washer outer diameter | ≥ 9 mm (3× screw diameter) |
| Washer thickness | ≥ 1.0 mm |
| Alternative | Bonded brass inserts (press-fit into PC) |
| Insert outer diameter | ≥ 10 mm |
| Insert length | ≥ 6 mm |

### Load Distribution

| Configuration | Load per screw | Bearing stress on PC | FOS |
|---------------|----------------|---------------------|-----|
| Direct screw to PC (no washer) | 313 N | High (localized) | 3.2 |
| With washer (3× area) | 313 N | Reduced 3× | 9.5 |
| With bonded insert (3× area) | 313 N | Reduced 3× | 9.5 |

### Installation Notes

1. **Washers:** Place flat washer under each M4 screw head at the equatorial joint
2. **Bonded inserts:** Alternative — press-fit brass inserts into PC wall, then screw into inserts
3. **Torque:** M4 class 8.8 — tighten to 2.5–3.0 N·m (do not overtake PC)
4. **Threadlocker:** Apply medium-strength threadlocker to prevent loosening
5. **Inspection:** Check for screw head embedding after first 10 hours of operation

### STEP File Reference

- Equatorial joint: Shell joiner ring (#6047), hemispheres (#184, #11834)
- Fasteners: Item #34 in BOM (fasteners, wiring allowance — 0.450 kg)

---

## Verification Checklist

- [ ] 12 × M4 class 8.8 countersunk screws procured
- [ ] 12 × metal washers (OD ≥ 9 mm, thickness ≥ 1.0 mm) procured
- [ ] OR bonded brass inserts installed in PC shell wall
- [ ] Screw torque verified (2.5–3.0 N·m)
- [ ] Threadlocker applied to all screws
- [ ] Post-run inspection scheduled (after 10 hours operation)

---

## Files Affected

- `Aegis700_Design_Report.pdf` — §5.12, Table 5.6 (already recommends washers)
- `Aegis700_Parts_Ordering_List_B-R.md` — Additional hardware section
- `Aegis700_Machining_Drawing_Summary_B-R.md` — Section 8 (joint screws)
- `Aegis700_Build_Checklist_B-R.md` — Pre-flight item
