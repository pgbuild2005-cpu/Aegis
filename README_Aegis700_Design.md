# Aegis 700 — Design Report Workspace

**Updated:** Thu Dec 03 2026  
**Source:** `Aegis700_Design_Report.pdf` (73 pages) + `Aegis_Pendulum_700mm_Assembly_ConfigB-R.step` (44 parts)  
**Design:** Pendulum-driven spherical robot (Configuration B-R), IIT Bombay competition track

---

## Workspace Structure

```
aegis_ws/
├── README_Aegis700_Design.md          ← this file
├── design_report/
│   ├── pdf/
│   │   └── Aegis700_Design_Report.pdf     ← original 73-page design report
│   └── extracted_text/
│       └── aegis_design_report.txt        ← full text extraction (pypdf, 73 pages)
├── build_documentation/
│   ├── Aegis700_Parts_Ordering_List_B-R.md      ← BOM + bought-out items + ordering notes
│   ├── Aegis700_Machining_Drawing_Summary_B-R.md ← dimensions, tolerances, shafts, gears, bearings, shell, controller, simulation
│   ├── Aegis700_Build_Checklist_B-R.md          ← 6-phase build checklist + critical fail points
│   └── (wiring diagram documented in Machining Drawing Summary §11)
└── cad/
    └── pendulum_configB-R/
        └── Aegis_Pendulum_700mm_Assembly_ConfigB-R.step   ← 44-part STEP assembly (AP214, mm)
```

---

## Key Design Facts (Configuration B-R)

| Parameter | Value |
|-----------|-------|
| Shell | Ø700 mm polycarbonate, 4 mm wall |
| Total mass | 25.49 kg |
| CG below centre (Li) | 79.6 mm |
| Gradeability | 8.7° (track requires 7.4° seesaw) |
| Pitch drive | Johnson 12V, 14T–20T–35T, 2.5:1 ratio |
| Reaction wheel | Ø240 mm drum, 36T/12T step-up (3:1) |
| Batteries | 2 × 12 V 7.2 Ah SLA parallel (172.8 Wh) |
| Controller | ESP32 + MPU6050 (1 kHz) + Pi 3B+ (20 Hz) |
| Simulation result | 64.6 m course in 88.7 s, completes all features |

---

## Critical Build Warnings

1. **35T gear must be fixed to shell** — otherwise zero torque path (robot rocks in place)
2. **Pendulum must be locked to frame** — otherwise no pendulum moment
3. **85% current limit on firmware** — brass 14T/20T gear contact FOS = 0.97 at stall
4. **Idler shaft must be Ø12** — Ø8 is undersized (requires 10.5 mm min per ASME B106.1M)
5. **Bench-test both Johnson motors** — vendor stall torque ratings vary widely
6. **Washers/bonded inserts under M4 screws** — polycarbonate shell creeps under bearing stress

---

## Related Workspace Folders (Other Designs)

- `cad/` — contains `Aegis_Pendulum_700mm_Assembly.FCStd` and `.step` (related pendulum CAD)
- `sim/` — Blender track simulations, engineering metrics, renders
- `fundraising/` — pitch decks, sponsor letters, budgets
- `report_assets/` — report figures and assets

**Note:** The wheel-driven design files (`parts_list.csv`, `Aegis_Sphere_Assembly.scad`, `.FCStd`, original `.step` in Downloads) describe a different, incompatible robot (Ø600 mm, wheel-driven). Do not mix them with this Aegis 700 pendulum design.
