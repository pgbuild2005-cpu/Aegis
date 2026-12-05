# Aegis 700 — Machining Drawing Summary (Configuration B-R)

**Source:** Aegis700_Design_Report.pdf + Aegis_Pendulum_700mm_Assembly_ConfigB-R.step  
**Units:** mm unless noted  
**Coordinate system:** Origin O at shell centre. X = direction of travel, Y = polar (rolling) axis, Z = vertical

---

## 1. Shell Assembly

| Feature | Dimension | Tolerance | Material | Notes |
|---------|-----------|-----------|----------|-------|
| Outer diameter | Ø700 mm | — | Polycarbonate ASTM D3935 | Two hemispheres |
| Wall thickness | 4 mm | — | Polycarbonate | Inner radius 346 mm |
| Outer radius | 350 mm | — | — | |
| Inner radius | 346 mm | — | — | |
| Equatorial joiner ring radial thickness | 6 mm | — | 6061-T6 Al | r 340–346 mm |
| Equatorial joiner ring height | 16 mm | — | 6061-T6 Al | z ±8 mm |
| Joiner ring to hemispheres | 12 × M4 countersunk | Property class 8.8 | — | 6 per hemisphere, use washers/bonded inserts |
| Pole boss locations | At poles (z = ±R on Y axis) | — | 6061-T6 Al | NEW in config B |
| Pole boss bearing seat | Ø28 × 7 mm deep | — | For 61902-2RS1 (15 × 28 × 7) | Press fit |
| Trunnion pin bearing seat | Turned to Ø15 | — | On trunnion pins | Matches bearing inner race |
| Shell equator to ball transfer centres | 328.2 mm from O | Clearance 3.8 mm | — | Ball transfers run inside shell |
| Ball transfer ball Ø28 | 4 off | — | 52100 steel | Radial forces only |

**Shell mass:** 8.468 kg total (upper 3.646 kg + lower 3.775 kg + ring 0.555 kg + pole bosses 0.090 kg + bearings 0.032 kg + 35T gear 0.370 kg)

---

## 2. Main Deck & Frame

| Feature | Dimension | Tolerance | Material | Notes |
|---------|-----------|-----------|----------|-------|
| Main deck diameter | Ø570 mm | — | G-10 ASTM D709 | At z = 40–48 mm |
| Main deck thickness | 8 mm | — | G-10 | 35% lightening pockets (B-R) |
| Deck lightening | 35% mass removal (1.25 kg saved) | Keep 20 mm land around mounting holes | — | Does not reduce strength (FOS 166) |
| Deck clearance holes | 4 × Ø64 mm | — | — | |
| Support rods | Ø14 × 248 mm | — | 6061-T6 Al | 4 off, radius 240 mm from centre |
| Rod slenderness ratio | λ = 70.9 | — | — | Euler buckling applies |
| Rod buckling FOS | 16.7 | Required ≥ 3.0 | — | Adequate |
| Tie ring radius | r 230–250 mm at z −55 mm | — | 6061-T6 Al | Ties rods together |
| Tie ring mass | 1.136 kg | — | — | |

**Frame mass (B-R):** 9.569 kg (down from 17.073 kg heavy materials)

---

## 3. Pitch Drive Train

| Feature | Dimension | Tolerance | Material | Notes |
|---------|-----------|-----------|----------|-------|
| Gear module | m = 2 mm | — | — | All gears |
| Pressure angle | 20° | — | — | All gears |
| Face width (standard) | b = 10 mm | — | — | From model |
| Face width (recommended 14T/20T) | b = 12 mm | — | — | Improves contact FOS to 1.15 at current limit |
| Pinion 14T | C36000 brass | — | Centre distance 34 mm | From motor |
| Idler 20T | C36000 brass | — | Centre distance 55 mm | On Ø12 shaft |
| Output gear 35T | C36000 brass | — | Fixed to +Y pole boss | Coaxial with polar axis |
| Gear ratio | n = 35/14 = 2.5:1 | — | — | Idler reverses direction only |
| Pitch motor | Johnson 12V geared, 100 rpm class | — | Bought-out | Ts = 6.0 N·m stall assumed |
| Motor axis (as modelled) | (x,z) = (−60.9, 8.5) mm | — | — | Original position |
| Motor axis (config B) | (x,z) = (−60.9, −63.5) mm | — | — | Moved into plane of 35T gear |
| Motor axis (config B) y | y ≈ 315 mm | — | — | In plane of 35T gear |
| 14T/20T contact FOS at stall | 0.97 | Required ≥ 1.0 | — | Current limit at 85% stall required |
| 14T/20T contact FOS at rated | 2.35 | Required ≥ 1.0 | — | Adequate at rated torque |
| 20T/35T contact FOS | 1.21 / 2.92 | Required ≥ 1.0 | — | Adequate |
| 36T/12T contact FOS | 1.43 / 2.47 | Required ≥ 1.0 | — | Adequate |

**Critical:** 14T/20T brass mesh reaches static contact limit (FOS 0.97) at full stall. Firmware current limit at 85% + 12 mm face width mandatory.

---

## 4. Reaction Wheel (Yaw)

| Feature | Dimension | Tolerance | Material | Notes |
|---------|-----------|-----------|----------|-------|
| Drum diameter | Ø240 mm | — | 6061-T6 Al | Inverted drum at z 178–220 mm |
| Drum width | 42 mm | — | 6061-T6 Al | Mass 2.420 kg |
| Spindle diameter | Ø12 mm | — | 1045 CD steel | Overhangs upper bearing by 45 mm |
| Spindle bearings | 2 × 6001-2RSH | — | 12 × 28 × 8 mm | 50 mm apart |
| Step-up gear 36T | PA66 nylon, m2 | — | On spindle | Drives drum |
| Step-up pinion 12T | 1045 CD steel, m2 | — | On motor | 3:1 ratio |
| Wheel motor | Johnson 12V geared, 300 rpm class | — | Bought-out | Stall torque 1.8 N·m assumed |
| Wheel max speed | 900 rpm (94.2 rad/s) | — | — | |
| Drum hoop stress at max speed | 0.35 MPa | FOS ~800 on Sy | 6061-T6 | Burst speed 27,000 rpm |
| First critical speed | 1685 rad/s (16,100 rpm) | — | — | 18× max running speed |
| Drum angular inertia Iw | 0.0227 kg·m² | — | — | Spinning group 2.56 kg |
| Angular momentum at max speed | H = 2.14 N·m·s | — | — | |
| Drilling friction moment Ms | 0.16 N·m | μ = 0.35, N = 250 N | — | Break-away moment |
| Available wheel torque | 0.552 N·m | 3.4× break-away | — | Yaw authority adequate |
| Net yaw acceleration | 0.40 rad/s² | — | — | Limits bend speed |

---

## 5. Pendulum & Power

| Feature | Dimension | Tolerance | Material | Notes |
|---------|-----------|-----------|----------|-------|
| Pendulum arm | 26 × 20 mm bar | — | ASTM A36 steel | |
| Arm length to batteries | 0.246 m below hub | — | — | Batteries + cradle act here |
| Pivot shaft Ø12 | 104 mm span | — | 1045 CD steel | Locked by pin |
| Pivot spherical hub | At z −55 mm | — | 6061-T6 Al | |
| Pendulum lock pin | Ø8 | — | — | Through hub and hanger brackets |
| SLA batteries | 2 × 12 V 7.2 Ah | — | Bought-out | 151 × 65 × 94 mm, 2.350 kg each |
| Battery connection | Parallel | — | — | 14.4 Ah, 172.8 Wh nominal |
| Battery pack voltage | 12.4 V | — | — | Under load |
| Electronics power draw | 6.5 W | Constant | — | |
| Battery position (B-R) | Lowered 60 mm on arm | — | — | Cradle lowest corner 328 mm from O |
| CG of internal unit below O (Li) | 79.6 mm | — | — | Up from 53.6 mm (performance materials) |
| Pendulum moment mi·g·Li | 13.3 N·m | — | — | Up from 9.61 N·m (38% increase) |
| Max pendulum angle | θmax = 80° | — | Firmware limit | Supplies 13.1 N·m |

---

## 6. Bearings

| Position | Bearing | Qty | C / C0 (kN) | Load P (N) | Speed (rpm) | L10h (h) | Static safety s0 | Notes |
|----------|---------|-----|-------------|------------|-------------|----------|------------------|-------|
| Pole (shell) | 61902-2RS1 | 2 | 4.36 / 2.24 | 125 | 40 | 1.8 × 10⁷ | 1.79 | Governing: landing static safety |
| Spindle (wheel) | 6001-2RSH | 2 | 5.40 / 2.36 | 83 | 900 | 5.1 × 10⁶ | 9.3 | Gyroscopic + spinning weight |

---

## 7. Shafts (ASME B106.1M, ns = 2)

| Shaft | Material | d (mm) | M (N·m) | T (N·m) | d required (mm) | Status |
|-------|----------|--------|---------|---------|-----------------|--------|
| Flywheel spindle (rotating) | 1045 CD | 12 | 3.99 | 0.55 | 8.1 | Adequate |
| Pendulum pivot shaft (locked) | 1045 CD | 12 | 3.80 | 0 | 8.0 | Adequate |
| Idler shaft | 1045 CD | 12 | 10.27 | 0 | 10.5 | Ø12 adopted (was Ø8 — inadequate) |
| Polar trunnion pin | 6061-T6 | 15 | 0.75 | 0 | 6.4 | Adequate |

**Critical:** Modelled Ø8 idler shaft requires 10.5 mm minimum. Ø12 adopted in B-R (FOS 3.0 on required size).

---

## 8. Shell Structural (Landing from 0.8 ft drop)

| Feature | Value | Limit | FOS | Notes |
|---------|-------|-------|-----|-------|
| Landing energy | 61.0 J | — | — | M·g·h, h = 0.244 m |
| Landing velocity | 2.19 m/s vertical | — | — | √(2gh) |
| Max indentation δ_max | 25.2 mm | — | — | Post-buckled dimple |
| Max force Pmax | 3.80 kN | — | — | |
| Landing load factor nL | 15.2 | — | — | Pmax / (M·g) |
| Ridge strain | 4.1% | 6–7% yield strain | 1.5 | Below yield |
| Static local bending stress | 25.7 MPa | 62 MPa yield | 2.4 | Reissner solution |
| Contact pressure p0 | 12.2 MPa | — | — | Well below PC compressive yield |
| Equatorial joint screw shear | 313 N per screw | — | FOS 10.4 | 4 of 12 M4 screws effective per pole |
| PC wall bearing stress | — | — | FOS 3.2 | Washers/inserts → 9.5 |

**Recommendation:** ASTM D5420 falling-weight coupon test to confirm landing margin.

---

## 9. Torque & Gradeability

| Feature | Slope γ (°) | τreq (N·m) | Pendulum θ, B-R (°) |
|---------|-------------|------------|---------------------|
| 0.2 ft ramp | 1.72 | 3.67 | 16.1 |
| 0.4 ft ramp | 3.49 | 6.38 | 28.7 |
| 0.8 ft ramp | 6.96 | 11.65 | 61.3 |
| Seesaw (before tipping) | 7.35 | 12.25 | 67.2 |

**Gradeability:** γmax = 8.7° (B-R) vs 7.4° seesaw requirement — adequate  
**As-modelled gradeability:** 6.0° — inadequate  
**Heavy materials gradeability:** 0.04% — cannot drive

**Pitch motor:** τreq/(n·ηG) = 12.25/(2.5 × 0.92) = 5.33 N·m at low speed on seesaw  
**Motor stall:** Ts = 6.0 N·m → shell-side capacity n·ηG·Ts = 13.8 N·m  
**Margin:** 1.13 on seesaw  
**Continuous cruising torque:** 0.46 N·m (44% of rated)

---

## 10. Controller Parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| Outer speed loop PI | Kv = 0.9 rad·s/m, Ki = 0.3 rad/m | With slope feedforward |
| Inner pitch loop PD | Kp = 120 N·m/rad, Kd = 25 N·m·s/rad | With gravity compensation |
| Torque rate limit | 0.5 N·m per ms | |
| Heading gain Kh | 2.0 s⁻¹ | |
| Yaw-rate gain Kr | 5 s⁻¹ | |
| Look-ahead La | 0.6 + 0.6u m | u = speed |
| Control frequency | 1 kHz | ESP32 torque loops |
| Planner frequency | 20 Hz | Raspberry Pi route planner |
| Pendulum gate timing | Predicts bob motion 7 s ahead | Crosses at X ≈ 1.25 m, up to 1.35 m/s |

**Closed-loop poles (B-R):** −30.7, −3.68, −1.17, −0.544 s⁻¹ — all real, stable, non-oscillatory  
**Phase margin:** 83° at 36.6 rad/s crossover  
**Delay margin:** 40 ms (40× the 1 ms control period)  
**Speed step response:** Rise 1.14 s, overshoot 17%, settling 7.3 s (2%)

---

## 11. Simulation Results (Configuration B-R)

| Metric | Value |
|--------|-------|
| Course completed | 64.6 m in 88.7 s |
| Average speed | 0.72 m/s |
| Peak speed | 1.98 m/s (after 0.8 ft drop) |
| Peak internal-unit angle | 68° |
| Peak pitch torque | 13.8 N·m (motor limit) |
| Time at motor limit | 35 s |
| Peak battery current | 17.8 A |
| Energy per run | 5.74 kJ (1.59 Wh) |
| Runs per charge (50% DoD) | ~36 |
| Carton strikes | 3 (recovers within 1.6 s each) |
| Gate crossing | No contact, 0.33 m clear |
| Peak lateral error | 0.27 m |
| Peak heading error | 21° |
| Peak roll angle | 10.2° |

**As-modelled (configuration B):** Stalls at foot of 0.8 ft ramp (Y = 23.7 m), draws 8.07 kJ in 150 s with zero progress.

---

## 12. Build Verification Checklist (Pre-Flight)

- [ ] Both Johnson motors bench-tested; stall torque ≥ 5.5 N·m (pitch), ≥ 1.8 N·m (wheel)
- [ ] Firmware current limit set at 85% of stall current
- [ ] 14T and 20T gears ordered with 12 mm face width
- [ ] Pole bosses bonded to joiner ring with 61902-2RS bearings pressed in
- [ ] 35T output gear bolted to +Y pole boss (torque path to shell)
- [ ] Pendulum locked to frame via pin through hub and hanger brackets
- [ ] Batteries and cradle lowered 60 mm on pendulum arm
- [ ] G-10 deck pocketed (35% mass removal, 20 mm land around holes)
- [ ] Idler shaft Ø12 (not Ø8)
- [ ] M4 equatorial joint screws with washers/bonded inserts
- [ ] ASTM D5420 coupon test on polycarbonate shell
- [ ] ESP32 torque loops at 1 kHz, Pi route planner at 20 Hz
- [ ] Rule 9 E-stop functional (16.8 ms cut)

---

*Generated from Aegis700_Design_Report.pdf (Tables 4.1–4.3, 5.2–5.6, 7.1, 8.1–8.2; Sections 3.2–5.15, 6–8) and Aegis_Pendulum_700mm_Assembly_ConfigB-R.step (44 part instances).*
