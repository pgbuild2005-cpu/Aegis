# Aegis 700 — Electrical Correction: Battery Voltage Sag Mitigation

**Configuration:** B-R (Recommended)  
**Source:** Aegis700_Design_Report.pdf §5.14, §8.8  
**Status:** MUST REQUIRED — 17.8 A peak current causes ~0.2 V sag, reduced motor torque

---

## Problem

| Parameter | Value |
|-----------|-------|
| Peak battery current | 17.8 A |
| Internal resistance (pair) | ~12.5 mΩ |
| Voltage sag at peak | ~0.2 V |
| Pack voltage (nominal) | 12.4 V |
| Pack voltage (under peak load) | ~12.2 V |

The 0.2 V voltage sag reduces motor torque proportionally (τ = Kt × I, but available voltage affects current delivery). Under sustained stall conditions on ramps, this compounds with copper losses (4.29 kJ of 5.74 kJ = 75% lost as heat).

---

## Correction Options

### Option A: 24 V Series Configuration (RECOMMENDED)

Connect the two 12 V 7.2 Ah SLA batteries in **series** (24 V) instead of parallel, and use 24 V motors.

| Parameter | Parallel (12 V) | Series (24 V) | Improvement |
|-----------|-----------------|---------------|-------------|
| Pack voltage | 12.4 V | 24.8 V | 2× |
| Capacity | 14.4 Ah | 7.2 Ah | 0.5× |
| Energy | 172.8 Wh | 172.8 Wh | Same |
| Peak current (same torque) | 17.8 A | 8.9 A | 50% ↓ |
| Voltage sag at peak | ~0.2 V | ~0.1 V | 50% ↓ |
| Copper losses (I²R) | Baseline | 25% of baseline | 4× ↓ |
| Battery mass | 4.70 kg | 4.70 kg | Same |

**Benefit:** Halves current for same torque, reduces copper losses by factor of 4.

**Required changes:**
- 24 V Johnson motors (or 12 V motors with 2:1 series-parallel switch)
- 24 V-compatible BTS7960 or equivalent H-bridge (check voltage rating)
- 24 V→5 V buck converter (replace MP1584 with higher input voltage part)
- Wiring gauge can be reduced (lower current)

### Option B: Larger Capacity Batteries (ALTERNATIVE)

Keep 12 V parallel but upgrade to higher capacity SLA batteries with lower internal resistance.

| Parameter | Current | Upgraded |
|-----------|---------|----------|
| Battery model | WP7.2-12 / FP1272 | WP12-12 (12 Ah) or equivalent |
| Capacity | 7.2 Ah | 12 Ah |
| Internal resistance (pair) | 12.5 mΩ | ~8 mΩ |
| Voltage sag at 17.8 A | ~0.2 V | ~0.14 V |
| Mass | 4.70 kg | ~6.5 kg |

**Benefit:** Modest sag reduction, but mass increases (affects pendulum moment Li).

### Option C: Add Bulk Capacitance (SUPPLEMENTARY)

Add large electrolytic capacitors at the motor driver input to absorb transient current spikes.

| Parameter | Value |
|-----------|-------|
| Additional capacitance | 4700 µF × 2 (per motor) |
| Voltage rating | 25 V |
| Location | PCB-B, at BTS7960 VCC input |
| Benefit | Reduces voltage sag during transient peaks |

---

## Implementation (Option A - 24 V Series)

### Wiring Change

```
BEFORE (Parallel, 12 V):
  BATT1(+) ──┬──► Main Fuse ──► E-Stop ──► Motor Drivers ──► Motors
             │
  BATT2(+) ──┘
  BATT1(-) ──┬──► Ground
             │
  BATT2(-) ──┘

AFTER (Series, 24 V):
  BATT1(+) ──► Main Fuse ──► E-Stop ──► Motor Drivers ──► Motors ──► Ground ──► BATT2(-)
                                                              │
                                                              BATT2(+) ──► BATT1(-) (series link)
```

### Component Changes

| Component | 12 V (Current) | 24 V (Corrected) |
|-----------|----------------|------------------|
| Pitch motor | Johnson 12V 100 rpm | Johnson 24V 100 rpm |
| Wheel motor | Johnson 12V 300 rpm | Johnson 24V 300 rpm |
| H-bridge | BTS7960 (45V max) | BTS7960 (45V max) ✓ OK |
| Buck converter | MP1584 (36V max) | MP1584 (36V max) ✓ OK |
| Logic rail | 5V | 5V ✓ OK |
| Battery fuse | 20A | 15A (lower current) |
| Wire gauge | 10 AWG motor | 12 AWG motor (lower current) |

---

## Verification Checklist

- [ ] Battery configuration decided (parallel 12V or series 24V)
- [ ] Motors selected for chosen voltage
- [ ] H-bridge voltage rating verified (≥ 30V for 24V system)
- [ ] Buck converter input voltage range verified
- [ ] Wiring gauge recalculated for new current
- [ ] Fuse rating recalculated
- [ ] Firmware current limits adjusted for new voltage/torque characteristics

---

## Files Affected

- `Aegis700_Design_Report.pdf` — §5.14, §8.8 (recommends 24V in §10.1 #6)
- `Aegis700_Parts_Ordering_List_B-R.md` — Battery section
- `Aegis700_PCB_Schematic.md` — Power distribution section
- `Aegis700_PCB_Layout_and_Error_Analysis.md` — Error E-004 (brownout protection)
