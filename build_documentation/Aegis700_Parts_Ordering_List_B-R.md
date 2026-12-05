# Aegis 700 — Parts Ordering List (Configuration B-R)

**Source:** Aegis700_Design_Report.pdf + Aegis_Pendulum_700mm_Assembly_ConfigB-R.step  
**Total mass:** 25.49 kg  
**Status:** Recommended configuration (B-R) — all corrections applied

---

## 1. Manufactured Parts (from STEP geometry / CAD volumes)

| # | Part | Qty | Material | Spec | Mass each (kg) | Total (kg) | Key Dimensions | Notes |
|---|------|-----|----------|------|----------------|------------|----------------|-------|
| 1 | Upper hemisphere | 1 | Polycarbonate | ASTM D3935, moulding/extrusion grade | 3.646 | 3.646 | Ø700 × 4 mm wall, inner radius 346 mm | Lexan 144R resin recommended |
| 2 | Lower hemisphere | 1 | Polycarbonate | ASTM D3935, moulding/extrusion grade | 3.775 | 3.775 | Ø700 × 4 mm wall, inner radius 346 mm | Lexan 144R resin recommended |
| 3 | Equatorial joiner ring | 1 | Aluminium 6061-T6 | ASTM B209/B221 | 0.555 | 0.555 | Radial thickness 6 mm, height 16 mm, r 340–346 mm | Joins hemispheres at equator |
| 4 | Pole bearing boss (new) | 2 | Aluminium 6061-T6 | ASTM B209/B221 | 0.045 | 0.090 | Houses 61902-2RS bearing (15 × 28 × 7 mm) | NEW in config B — bond to joiner ring at poles |
| 6 | Output gear 35T, m2 | 1 | Free-cutting brass C36000 | ASTM B16/B16M half-hard | 0.370 | 0.370 | Module 2, 35 teeth, face width 12 mm recommended | Fixed to +Y pole boss |
| 7 | Polar trunnion pin Ø16 | 2 | Aluminium 6061-T6 | ASTM B209/B221 | 0.154 | 0.309 | Ø16 pin, turned to Ø15 at bearing seat | Carried by shell on polar axis |
| 8 | Main deck | 1 | G-10 glass-epoxy | ASTM D709 Type I Grade G-10 | 2.319 | 2.319 | Ø570 × 8 mm, 35% lightening pockets | Keep 20 mm land around mounting holes |
| 9 | Support rod Ø14 | 4 | Aluminium 6061-T6 | ASTM B209/B221 | 0.112 | 0.448 | Ø14 × 248 mm solid bar | Radius 240 mm from centre |
| 10 | Tie ring | 1 | Aluminium 6061-T6 | ASTM B209/B221 | 1.136 | 1.136 | r 230–250 mm at z −55 mm | Ties rods together |
| 11 | Ball-transfer housing | 4 | Aluminium 6061-T6 | ASTM B209/B221 | 0.066 | 0.266 | For Ø28 ball transfers | Ball centres 328.2 mm from O |
| 12 | Ball-transfer ball Ø28 | 4 | Bearing steel 52100 | ASTM A295 | 0.090 | 0.359 | Ø28 ball | Running clearance 3.8 mm to shell inside |
| 13 | Drive hanger bracket | 2 | Aluminium 6061-T6 | ASTM B209/B221 | 0.178 | 0.357 | Carries pitch motor on +Y trunnion | Pendulum lock pin passes through |
| 17 | Idler shaft | 1 | Carbon steel 1045 CD | ASTM A108 | 0.043 | 0.043 | Ø12 mm (upgraded from Ø8) | ASME B106.1M requires 10.5 mm minimum |
| 18 | Pivot shaft Ø12 | 1 | Carbon steel 1045 CD | ASTM A108 | 0.103 | 0.103 | Ø12 × 104 mm span | Locked by pin through hub |
| 19 | Pivot hub | 1 | Aluminium 6061-T6 | ASTM B209/B221 | 0.102 | 0.102 | Spherical hub at z −55 mm | Pendulum pivot point |
| 20 | Pendulum arm and bob | 1 | Carbon steel A36 | ASTM A36/A36M | 1.913 | 1.913 | 26 × 20 mm bar, arm to z −324 mm | Carries batteries at 0.246 m below hub |
| 21 | Battery cradle | 1 | Aluminium 6061-T6 | ASTM B209/B221 | 0.634 | 0.634 | Lowered 60 mm on arm (B-R) | Holds 2 SLA batteries |
| 23 | Reaction-wheel drum | 1 | Aluminium 6061-T6 | ASTM B209/B221 | 2.420 | 2.420 | Ø240 × 42 mm at z 178–220 mm | Inverted drum, vertical axis |
| 24 | Wheel spindle Ø12 | 1 | Carbon steel 1045 CD | ASTM A108 | 0.117 | 0.117 | Ø12 spindle, overhangs upper bearing by 45 mm | 2 × 6001-2RSH bearings |
| 25 | Pinion 12T, m2 | 1 | Carbon steel 1045 CD | ASTM A108 | 0.024 | 0.024 | Module 2, 12 teeth | Reaction wheel drive |
| 26 | Gear 36T, m2 | 1 | Polyamide 66 (nylon) | ASTM D4066 PA0121 | 0.045 | 0.045 | Module 2, 36 teeth | Reaction wheel step-up (3:1) |
| 28 | Step-up mount | 1 | Aluminium 6061-T6 | ASTM B209/B221 | 0.339 | 0.339 | Mounts wheel motor for 36T/12T step-up | |

**Subtotal manufactured parts: 19.56 kg**

---

## 2. Bought-Out Items (Catalogue / Off-the-Shelf)

| # | Part | Qty | Material/Spec | Mass each (kg) | Total (kg) | Supplier Notes |
|---|------|-----|---------------|----------------|------------|----------------|
| 5 | Bearing 61902-2RS1 | 2 | Deep-groove ball bearing | 0.016 | 0.032 | SKF, C = 4.36 kN, C0 = 2.24 kN, 15 × 28 × 7 mm |
| 14 | Pitch motor — Johnson 12V geared | 1 | Grade A, 100 rpm class | 0.240 | 0.240 | Rated torque 103 N·cm, stall torque ~6.0 N·m assumed. Bench test before freezing design. |
| 15 | Pinion 14T, m2 | 1 | Brass C36000 | 0.045 | 0.045 | 12 mm face width recommended |
| 16 | Idler gear 20T, m2 | 1 | Brass C36000 | 0.099 | 0.099 | 12 mm face width recommended |
| 22 | SLA battery 12V 7.2 Ah | 2 | Sealed lead-acid | 2.350 | 4.700 | WP7.2-12 or FP1272 class, 151 × 65 × 94 mm. Connect in parallel. |
| 27 | Wheel motor — Johnson 12V geared | 1 | Grade A, 300 rpm class | 0.240 | 0.240 | Rated torque 5–7 kg·cm, stall torque 1.8 N·m assumed |
| 29 | ESP32 + MPU6050 board | 1 | Bought-out | 0.030 | 0.030 | Closes torque loops at 1 kHz |
| 30 | Raspberry Pi 3B+ | 1 | Bought-out | 0.050 | 0.050 | Route planner at 20 Hz, camera processing |
| 31 | USB wide-angle camera | 1 | Bought-out | 0.040 | 0.040 | Forward vision |
| 32 | BTS7960 H-bridge | 2 | Bought-out | 0.066 | 0.132 | Motor drivers for pitch and wheel motors |
| 33 | Rule 9 RF E-stop module | 1 | Bought-out | 0.060 | 0.060 | 16.8 ms cut emergency stop |
| 34 | Fasteners, wiring | 1 | Bought-out allowance | 0.450 | 0.450 | M4 screws for equatorial joint (12 off), wiring harness |

**Subtotal bought-out items: 5.93 kg**

---

## 3. Hardware Not Explicitly in BOM (Add These)

| Item | Qty | Spec | Purpose |
|------|-----|------|---------|
| M4 countersunk screws | 12 | Property class 8.8, Su = 800 MPa, Sy = 640 MPa | Equatorial joint — 4 per pole effective, shear FOS 10.4 |
| Metal washers or bonded inserts | 12 | For 4 mm polycarbonate wall | Improves bearing FOS from 3.2 to 9.5; prevents PC creep |
| 61902-2RS bearing press tools | 1 set | 15 × 28 × 7 mm | Install in pole bosses |
| Threadlocker (medium strength) | 1 | For gear set screws, motor mounts | Prevents loosening under vibration |
| Epoxy/adhesive for pole bosses | 1 | Suitable for Al-to-PC bonding | Bond bosses to joiner ring |

---

## 4. Ordering Summary by Category

| Category | Total Mass (kg) | Estimated Cost Priority |
|----------|-----------------|------------------------|
| Polycarbonate shell hemispheres | 7.421 | High — structural, impact-critical |
| Aluminium 6061-T6 machined parts | ~4.2 | High — structural frame |
| G-10 main deck | 2.319 | High — electronics platform |
| Steel shafts, pendulum arm/bob | ~2.2 | High — drive train |
| Brass gears (14T, 20T, 35T) | 0.514 | Medium — contact-critical, current limit needed |
| Bearings (pole + spindle) | ~0.05 | Medium — landing safety factor |
| Motors (2 × Johnson) | 0.480 | High — bench test stall torque before freezing |
| SLA batteries (2 × 7.2 Ah) | 4.700 | High — parallel connection |
| Electronics (ESP32, Pi, camera, drivers, E-stop) | 0.22 | High — control stack |
| Fasteners, wiring allowance | 0.450 | Medium — M4 class 8.8 + washers |
| **TOTAL** | **25.49** | |

---

## 5. Critical Ordering Notes

1. **Bench-test both Johnson motors** before final acceptance. Vendor stall torque ratings vary widely (235–700 N·cm reported). Design assumes Ts = 6.0 N·m pitch, 1.8 N·m wheel. If measured stall torque < 5.5 N·m, select 60 rpm Grade-A variant.

2. **Current limit firmware at 85% of stall current** — the brass 14T/20T mesh reaches contact FOS 0.97 at full stall. Do not skip this.

3. **12 mm face width on 14T and 20T gears** — standard face width may be insufficient; specify 12 mm when ordering.

4. **Polycarbonate shell** — specify Lexan 144R or equivalent ASTM D3935 with tensile/flexural/impact per D638/D790/D256. Elongation at yield 6–7%, elongation at break >100%.

5. **Batteries in parallel** — two 12 V 7.2 Ah SLA = 14.4 Ah, 172.8 Wh nominal. Peukert exponent applies; effective capacity ~4.68 Ah per battery at average discharge.

6. **Washers or bonded inserts under M4 screws** — polycarbonate creeps under sustained bearing stress; do not mount screws directly to 4 mm PC wall without load spreading.

---

*Generated from Aegis700_Design_Report.pdf (Tables 4.1–4.3, §5.4–5.7) and Aegis_Pendulum_700mm_Assembly_ConfigB-R.step (44 part instances).*
