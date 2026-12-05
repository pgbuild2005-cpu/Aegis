# Aegis 700 — Build Checklist (Configuration B-R)

**Source:** Aegis700_Design_Report.pdf + Aegis_Pendulum_700mm_Assembly_ConfigB-R.step  
**Phase:** Build → Verify → Test → Compete  
**Total mass target:** 25.49 kg

---

## Phase 1: Parts Receipt & Inspection

### 1.1 Shell Components
- [ ] Upper polycarbonate hemisphere Ø700 × 4 mm (3.646 kg)
- [ ] Lower polycarbonate hemisphere Ø700 × 4 mm (3.775 kg)
- [ ] Aluminium 6061-T6 equatorial joiner ring (0.555 kg)
- [ ] Verify shell wall thickness = 4 mm (measure at multiple points)
- [ ] Verify inner radius = 346 mm
- [ ] Lexan 144R or ASTM D3935 equivalent confirmed

### 1.2 Frame & Structural
- [ ] Main deck G-10 Ø570 × 8 mm with 35% lightening pockets (2.319 kg)
- [ ] 4 × Support rods Ø14 × 248 mm 6061-T6 (0.448 kg total)
- [ ] Tie ring 6061-T6 (1.136 kg)
- [ ] 4 × Ball-transfer housings 6061-T6 (0.266 kg total)
- [ ] 4 × Ball-transfer balls Ø28 52100 steel (0.359 kg total)
- [ ] 2 × Pole bearing bosses 6061-T6 (0.090 kg total)
- [ ] 2 × Polar trunnion pins Ø16 → turned to Ø15 at bearing seat (0.309 kg total)
- [ ] Drive hanger brackets × 2 6061-T6 (0.357 kg total)

### 1.3 Drive Train
- [ ] Johnson pitch motor 12V 100 rpm class — **bench test stall torque** (target ≥ 5.5 N·m)
- [ ] Johnson wheel motor 12V 300 rpm class — **bench test stall torque** (target ≥ 1.8 N·m)
- [ ] Pinion 14T brass C36000, m2 — **12 mm face width**
- [ ] Idler gear 20T brass C36000, m2 — **12 mm face width**
- [ ] Output gear 35T brass C36000, m2
- [ ] Idler shaft Ø12 1045 CD (NOT Ø8)
- [ ] Pivot shaft Ø12 1045 CD
- [ ] Wheel spindle Ø12 1045 CD
- [ ] Reaction wheel drum Ø240 × 42 mm 6061-T6
- [ ] Wheel gear 36T PA66 nylon, m2
- [ ] Wheel pinion 12T 1045 CD, m2
- [ ] Step-up mount 6061-T6

### 1.4 Bearings
- [ ] 2 × SKF 61902-2RS1 (15 × 28 × 7 mm) for pole bosses
- [ ] 2 × SKF 6001-2RSH (12 × 28 × 8 mm) for wheel spindle

### 1.5 Power & Electronics
- [ ] 2 × SLA battery 12V 7.2 Ah (WP7.2-12 or FP1272 class) — verify 151 × 65 × 94 mm
- [ ] Battery cradle 6061-T6 lowered 60 mm design
- [ ] ESP32 + MPU6050 board
- [ ] Raspberry Pi 3B+
- [ ] USB wide-angle camera
- [ ] 2 × BTS7960 H-bridge
- [ ] Rule 9 RF E-stop module
- [ ] Fasteners & wiring allowance (M4 class 8.8 screws, wire harness)

### 1.6 Additional Hardware (Not in BOM but Required)
- [ ] 12 × M4 countersunk screws property class 8.8
- [ ] 12 × Metal washers or bonded inserts for polycarbonate shell
- [ ] Threadlocker (medium strength)
- [ ] Epoxy/adhesive for bonding pole bosses to joiner ring

---

## Phase 2: Fabrication & Machining

### 2.1 Shell Assembly
- [ ] Bond equatorial joiner ring to both hemispheres
- [ ] Install 12 × M4 screws (6 per hemisphere) with washers/bonded inserts
- [ ] Bond two pole bosses to joiner ring at poles
- [ ] Press 61902-2RS1 bearings into pole bosses
- [ ] Verify trunnion pins fit bearings (Ø15 at bearing seat)

### 2.2 Frame Assembly
- [ ] Machine lightening pockets in G-10 deck (35% mass removal, keep 20 mm land around holes)
- [ ] Install 4 × Ø64 clearance holes in deck
- [ ] Install 4 × support rods at radius 240 mm
- [ ] Install tie ring at z −55 mm, r 230–250 mm
- [ ] Install 4 × ball-transfer housings and Ø28 balls
- [ ] Verify ball centres 328.2 mm from shell centre O
- [ ] Verify running clearance 3.8 mm to inside of shell

### 2.3 Pitch Drive Train
- [ ] Mount pitch motor on drive hanger bracket from +Y trunnion
- [ ] Install 14T pinion on motor shaft
- [ ] Install 20T idler on Ø12 idler shaft
- [ ] Install 35T output gear on pendulum pivot shaft at z = −55 mm
- [ ] **Config B:** Move motor to (x,z) = (−60.9, −63.5) mm, y ≈ 315 mm (plane of 35T gear)
- [ ] **Config B:** Fix 35T output gear to inboard face of +Y pole boss (torque path to shell)
- [ ] **Config B:** Mirror 14T–20T train about original pivot level
- [ ] Verify centre distances: 34 mm (motor-idler), 55 mm (idler-output)
- [ ] Verify farthest point of train ≤ 328 mm from O (inside 346 mm shell inner radius)

### 2.4 Reaction Wheel
- [ ] Mount 36T gear on wheel spindle
- [ ] Mount 12T pinion on wheel motor
- [ ] Install 2 × 6001-2RSH bearings on spindle
- [ ] Mount inverted Ø240 drum on spindle
- [ ] Verify drum overhangs upper bearing by 45 mm
- [ ] Verify first critical speed 1685 rad/s (16,100 rpm) — 18× max running speed

### 2.5 Pendulum & Power
- [ ] Install pivot shaft Ø12 through spherical hub at z −55 mm
- [ ] Install pendulum arm and bob (ASTM A36)
- [ ] Install battery cradle lowered 60 mm on arm
- [ ] Install 2 × SLA batteries in cradle, connect in parallel
- [ ] **Config B:** Lock pendulum to frame via pin through hub and hanger brackets
- [ ] Verify internal unit CG at Li = 79.6 mm below O
- [ ] Verify pendulum moment mi·g·Li = 13.3 N·m

### 2.6 Electronics Installation
- [ ] Mount ESP32 + MPU6050 on main deck
- [ ] Mount Raspberry Pi 3B+ on main deck
- [ ] Mount USB wide-angle camera (forward facing)
- [ ] Mount 2 × BTS7960 H-bridges on main deck
- [ ] Mount Rule 9 RF E-stop module
- [ ] Wire battery pack → E-stop → H-bridges → motors
- [ ] Wire electronics → 5 V regulator from battery pack

---

## Phase 3: Electrical & Firmware

### 3.1 Wiring
- [ ] Battery pack (12.4 V nominal) → E-stop → power distribution
- [ ] E-stop → BTS7960 H-bridges (pitch + wheel)
- [ ] H-bridges → Johnson motors
- [ ] Battery → 5 V regulator → ESP32, Pi, sensors
- [ ] MPU6050 → ESP32 (IMU data)
- [ ] Motor encoders → ESP32 (closed-loop feedback)
- [ ] Pi → ESP32 (route commands at 20 Hz)

### 3.2 Firmware Configuration
- [ ] ESP32 torque loops at 1 kHz
- [ ] Outer speed loop PI: Kv = 0.9, Ki = 0.3, with slope feedforward
- [ ] Inner pitch loop PD: Kp = 120, Kd = 25, with gravity compensation
- [ ] Torque rate limit: 0.5 N·m per ms
- [ ] **Current limit at 85% of stall current** (critical — brass gear contact protection)
- [ ] Pendulum angle limit: θmax = 80°
- [ ] Heading loop: Kh = 2.0 s⁻¹, Kr = 5 s⁻¹
- [ ] Look-ahead: La = 0.6 + 0.6u m
- [ ] Yaw desaturation torque below Ms = 0.16 N·m
- [ ] Pi route planner at 20 Hz
- [ ] Pendulum gate timing: predict bob motion 7 s ahead

---

## Phase 4: Pre-Flight Verification

### 4.1 Mechanical Checks
- [ ] Shell hemispheres sealed at equator, no gaps
- [ ] Pole bosses securely bonded, bearings spin freely
- [ ] Trunnion pins seated in bearings, no binding
- [ ] 35T gear fixed to shell (not spinning relative to shell)
- [ ] Pendulum locked to frame (no relative motion)
- [ ] Ball transfers roll freely, carry only radial forces
- [ ] All gear mesh centre distances correct (34 mm, 55 mm)
- [ ] No interference between drive train and shell interior (max 328 mm from O)
- [ ] Fasteners torqued, threadlocker applied

### 4.2 Electrical Checks
- [ ] Battery voltage 12.4 V under load
- [ ] E-stop cuts all motor power within 16.8 ms
- [ ] ESP32 receives IMU data from MPU6050
- [ ] Motor encoders provide position feedback
- [ ] BTS7960 drivers respond to ESP32 PWM
- [ ] Pi communicates with ESP32 at 20 Hz
- [ ] Camera provides image to Pi

### 4.3 Torque Path Verification (Critical — Config A Defect)
- [ ] Motor torque reacts against shell through 35T gear on pole boss
- [ ] Frame does NOT turn freely on polar axle (bearings carry it)
- [ ] Ball transfers do NOT carry axial loads
- [ ] Moment from motor reaches shell → robot can drive

---

## Phase 5: Testing

### 5.1 Static Tests
- [ ] Motor stall torque verified on bench (≥ 5.5 N·m pitch, ≥ 1.8 N·m wheel)
- [ ] 14T/20T gear contact FOS at 85% current limit ≥ 1.15
- [ ] Shell static local bending FOS ≥ 2.0 (25.7 MPa vs 62 MPa yield)
- [ ] Bearing static safety s0 ≥ 1.0 (pole bearings s0 = 1.79)

### 5.2 Dynamic Tests (Track Replica)
- [ ] Climb 0.2 ft ramp (1.7°, Y = 12.1–14.1 m)
- [ ] Land 0.2 ft drop at 1.49 m/s
- [ ] Climb 0.4 ft ramp (3.5°, Y = 18.2–20.2 m)
- [ ] Land 0.4 ft drop at 1.70 m/s
- [ ] Climb 0.8 ft ramp (7.0°, Y = 23.7–25.7 m) near stall
- [ ] Land 0.8 ft drop at 2.03 m/s (shell ridge strain ≤ 6%)
- [ ] Climb 7.4° seesaw (Y = 33.3–37.2 m)
- [ ] Navigate S-bend (Y = 20.5–27.0 m)
- [ ] Cross pendulum gate by timing (no contact, 0.33 m clear)
- [ ] Complete 64.6 m course in ~88.7 s

### 5.3 Energy & Thermal
- [ ] Energy per run ≤ 5.74 kJ (1.59 Wh)
- [ ] Motor temperature rise acceptable after full course
- [ ] Battery voltage sag < 0.2 V at 17.8 A peak
- [ ] ~36 runs per charge to 50% DoD

---

## Phase 6: Competition Readiness

- [ ] All 44 STEP part instances physically present and assembled
- [ ] Configuration B-R corrections all applied (pole bosses, 35T fixed, pendulum locked, batteries lowered, deck pocketed, idler Ø12, current limit, 12 mm gear face)
- [ ] Motor stall torque bench-tested
- [ ] ASTM D5420 shell coupon test completed
- [ ] Full course completed on track replica
- [ ] Spare parts: extra M4 screws, washers, threadlocker, epoxy

---

## Critical Fail Points (Do Not Skip)

| # | Item | Consequence if Missed |
|---|------|----------------------|
| 1 | 35T gear not fixed to shell | Zero torque path — robot rocks in place, cannot drive (Config A defect) |
| 2 | Pendulum not locked to frame | No pendulum moment — cannot generate driving torque |
| 3 | No 85% current limit | Brass 14T/20T gear contact failure at stall (FOS 0.97) |
| 4 | Idler shaft Ø8 instead of Ø12 | Shaft failure under 790 N mesh load (requires 10.5 mm min) |
| 5 | Motors not bench-tested | May be undersized; design assumes Ts = 6.0 N·m pitch |
| 6 | No washers/inserts on M4 screws | Polycarbonate shell bearing failure / creep under sustained load |
| 7 | Batteries not lowered 60 mm | Li = 53.6 mm → gradeability 6.0° < 7.4° seesaw → stalls |

---

*Generated from Aegis700_Design_Report.pdf (all sections) and Aegis_Pendulum_700mm_Assembly_ConfigB-R.step (44 part instances). Do not substitute parts from wheel-driven design files (parts_list.csv, Aegis_Sphere_Assembly.scad/.FCStd/.step) — those describe a different, incompatible robot.*
