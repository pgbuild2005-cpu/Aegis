# Aegis 700 — PCB Layout Design & Error Analysis (Configuration B-R)

**Source:** Aegis700_Design_Report.pdf + PCB Schematic (Aegis700_PCB_Schematic.md)  
**Updated:** Thu Dec 03 2026  
**Status:** Layout-ready for KiCAD / Altium / EasyEDA import

---

## 1. PCB Layer Stackup Recommendation

Given the mixed-signal nature (high-current motors + sensitive IMU + microcontroller), a **4-layer stackup** is strongly recommended. A 2-layer board is possible but risks ground loops and motor noise coupling.

### Recommended 4-Layer Stackup

| Layer | Function | Thickness | Notes |
|-------|----------|-----------|-------|
| Top | Component placement + signal routing | 1.6mm FR-4 | Motor PWM, I2C, UART, ADC |
| Inner 1 | **Ground plane (solid)** | — | Continuous, no splits |
| Inner 2 | **Power plane** | — | 12.4V motor rail, 5V logic rail (split planes ok) |
| Bottom | Component placement + signal routing | — | Secondary signals, escape routing |

**Total thickness:** 1.6mm (63 mil) standard  
**Copper weight:** 2 oz (70 µm) on power layers, 1 oz (35 µm) on signal layers

### If 2-Layer is Required (Cost-Constrained)

| Layer | Function |
|-------|----------|
| Top | Components + signals + **ground pour with stitching vias** |
| Bottom | Power traces (wide), motor connections, secondary signals |

**Critical:** Use multiple ground stitching vias (≥ 1 per 10mm² of ground pour area). Keep motor return traces directly under motor output traces to minimize loop area.

---

## 2. Module-by-Module Placement Guidance

### PCB-A: Power Distribution Module

```
┌─────────────────────────────────────────────────────────────┐
│  J1(XT60)   J2(XT60)                                        │
│  Batt1      Batt2                                           │
│    │         │                                               │
│    └────┬────┘                                               │
│         │                                                    │
│    ┌────▼────┐      ┌─────────┐    ┌─────────┐             │
│    │  F1 20A │──────│ C1,C2   │    │   K1    │             │
│    │  Fuse   │      │ 470uF   │    │ E-Stop  │             │
│    └────┬────┘      │  25V    │    │ Relay   │             │
│         │           └─────────┘    └────┬────┘             │
│         │                               │                   │
│    ┌────▼────┐                ┌────────▼────────┐          │
│    │   U1    │                │    J4 (5V Out)  │          │
│    │ Buck    │────────────────│   (to PCB-C/D)  │          │
│    │12V→5V   │                └─────────────────┘          │
│    └────┬────┘                                             │
│         │                                                  │
│    ┌────▼────┐             ┌──────────┐                   │
│    │ C3 100uF│             │ J3 (12V  │                   │
│    │ 10V     │             │  Out to  │                   │
│    └─────────┘             │  BTS7960)│                   │
│                            └──────────┘                   │
└─────────────────────────────────────────────────────────────┘
```

**Placement rules:**
- F1 (fuse) must be **first component** after battery connector (closest to input)
- C1/C2 bulk capacitors immediately after fuse, before E-stop relay
- K1 (E-stop relay) close to battery input, before motor power split
- U1 buck converter: input cap C1/C2 on VIN pin, output cap C3 close to VOUT pin
- J4 (5V out) close to buck output
- **Ground plane cutout:** None — keep solid under all components

### PCB-B: Motor Driver Dual Module

```
┌─────────────────────────────────────────────────────────────┐
│  J4 (12V In)                                          J3(Ctl)│
│  from PCB-A                                          to PCB-C│
│    │                                                       │ │
│    ▼                                                       ▼ ▼
│ ┌─────────┐          ┌─────────┐                    ┌──────┐│
│ │  C5,C6  │          │  C7,C8  │                    │ IS1  ││
│ │  220uF  │          │  220uF  │                    │ IS2  ││
│ │  Bulk   │          │  Bulk   │                    │ FB1  ││
│ └────┬────┘          └────┬────┘                    │ FB2  ││
│     │                    │                           └──┬───┘│
│ ┌────▼────┐        ┌─────▼─────┐                       │   ││
│ │   U1    │        │   U2      │                    PWM1│   ││
│ │ BTS7960 │        │ BTS7960   │                    DIR1│   ││
│ │ Pitch   │        │  Wheel    │                    PWM2│   ││
│ └────┬────┘        └─────┬─────┘                    DIR2│   ││
│     │                    │                              └──┬──┘│
│ ┌────▼────┐        ┌─────▼─────┐                              ││
│ │  J1 M+  │        │  J2 M+    │                              ││
│ │  J1 M-  │        │  J2 M-    │                              ││
│ │ Pitch   │        │  Wheel    │                              ││
│ │ Motor   │        │  Motor    │                              ││
│ └─────────┘        └───────────┘                              ││
│                                                               ││
│  ┌─────────────┐                                               ││
│  │  Heatsink   │◄─── Mount both BTS7960 to common heatsink   ││
│  │  (aluminum) │                                               ││
│  └─────────────┘                                               ││
└─────────────────────────────────────────────────────────────────┘
```

**Placement rules:**
- U1 and U2 mounted to **common aluminum heatsink** (thermal coupling)
- C5/C6 bulk caps within 5mm of U1 VCC/GND pins
- C7/C8 bulk caps within 5mm of U2 VCC/GND pins
- C1-C4 decoupling (100nF) within 3mm of each BTS7960 VCC pin
- Motor output traces (J1, J2) as short and wide as possible
- Control inputs (J3) on opposite side from motor power
- **Critical:** Keep high-current motor loop (BTS7960 OUT → Motor → GND return) as small loop area as possible

### PCB-C: Controller Main Module

```
┌─────────────────────────────────────────────────────────────┐
│  J1(UART)     J2(I2C)     J3(Ctl)     J4(E-stop)   J5(Bat)  │
│  to Pi        to MPU6050  to PCB-B   to RF RX     to Divider │
│                                                                 │
│   ┌─────┐   ┌─────┐   ┌─────┐   ┌─────┐   ┌─────┐            │
│   │U3   │   │ U2  │   │ R1  │   │ R5  │   │ R6  │            │
│   │Lvl  │   │MPU  │   │4.7k │   │10k  │   │100k │            │
│   │Shifter│   │6050 │   │Pull │   │Reset│   │Div  │            │
│   └─────┘   └─────┘   │ up  │   │     │   │ider │            │
│        │              └─────┘   └─────┘   └─────┘            │
│        │                                                      │
│   ┌────▼──────────────────────────────────────────────┐      │
│   │                  U1 ESP32-WROOM                   │      │
│   │                                                   │      │
│   │  GPIO1-TX  GPIO3-RX                              │      │
│   │  GPIO5-PitchPWM  GPIO18-PitchDIR                 │      │
│   │  GPIO19-WheelPWM  GPIO23-WheelDIR                │      │
│   │  GPIO21-SDA   GPIO22-SCL                         │      │
│   │  GPIO25-Fault1 GPIO26-Fault2                     │      │
│   │  GPIO27-Estop    GPIO32-BatSense                 │      │
│   │  GPIO34-PitchIS   GPIO35-WheelIS                 │      │
│   │                                                   │      │
│   └───────────────────────────────────────────────────┘      │
│                        │                                      │
│                  ┌─────▼─────┐                                │
│                  │   C7 10uF │                                │
│                  │  ESP32    │                                │
│                  │  Decouple │                                │
│                  └───────────┘                                │
└─────────────────────────────────────────────────────────────────┘
```

**Placement rules:**
- ESP32 near center, with antenna clearance (no ground plane under antenna area)
- MPU6050 on stable vibration-isolated mount, close to ESP32 I2C pins
- Level shifter between ESP32 and Pi UART (separates 3.3V and 5V domains)
- Decoupling C7 within 5mm of ESP32 power pins
- I2C pull-ups R1-R4 close to MPU6050
- ADC inputs (GPIO32, 34, 35) with input protection (100Ω series + clamping diode optional)
- E-stop input (GPIO27) with debounce RC (10k + 100nF) near connector

### PCB-D: Raspberry Pi Carrier Module

```
┌─────────────────────────────────────────────────────────────┐
│  J1 (40-pin Pi Header)                                      │
│  Raspberry Pi 3B+ mounts here                               │
│                                                                 │
│  ┌─────┐  ┌─────┐  ┌─────┐                                   │
│  │ C1  │  │ U1  │  │ J2  │                                   │
│  │100uF│  │ESD  │  │USB  │                                   │
│  │Decou│  │Prot │  │Cam  │                                   │
│  └─────┘  └─────┘  └─────┘                                   │
│        │       │       │                                     │
│        └───────┴───────┘                                     │
│                  │                                           │
│        ┌────────▼────────┐                                   │
│        │   J3 Power In   │  5V from PCB-A                   │
│        │   J4 UART to    │  to ESP32                        │
│        │   ESP32         │                                   │
│        └─────────────────┘                                   │
└─────────────────────────────────────────────────────────────────┘
```

**Placement rules:**
- Pi 3B+ header J1 centered, with mounting holes at corners
- C1 decoupling close to Pi 5V pins (pins 2, 4)
- USB ESD protection U1 on camera data lines, close to USB port
- J3 power input from PCB-A buck converter
- J4 UART to ESP32 controller

---

## 3. Trace Width & Spacing Rules

### 3.1 Trace Width Table (2 oz copper outer, 1 oz inner)

| Net Type | Max Current | Trace Width (Outer) | Trace Width (Inner) | Min Clearance |
|----------|-------------|---------------------|---------------------|---------------|
| Battery main (12.4V) | 20 A | 5.0 mm (200 mil) | 2.5 mm | 1.0 mm |
| Motor driver output | 12 A | 3.0 mm (120 mil) | 1.5 mm | 0.8 mm |
| Motor driver VCC input | 12 A | 3.0 mm (120 mil) | 1.5 mm | 0.8 mm |
| 5V logic rail | 2 A | 1.0 mm (40 mil) | 0.5 mm | 0.3 mm |
| Signal (PWM, DIR, I2C, UART) | <100 mA | 0.2 mm (8 mil) | 0.2 mm | 0.2 mm |
| ADC sense (battery, current) | <10 mA | 0.2 mm (8 mil) | 0.2 mm | 0.2 mm |
| Relay coil (E-stop) | <1 A | 0.5 mm (20 mil) | 0.2 mm | 0.3 mm |
| Ground (pour/plane) | — | N/A (pour) | N/A (plane) | N/A |

### 3.2 Spacing Rules

| Parameter | Value | Notes |
|-----------|-------|-------|
| Minimum trace-to-trace (signal) | 0.2 mm (8 mil) | Standard |
| Minimum trace-to-trace (power >10A) | 1.0 mm (40 mil) | High voltage spacing |
| Trace-to-edge clearance | 0.5 mm (20 mil) | Board edge |
| Via size (power) | 0.5mm hole / 1.0mm pad | For high current |
| Via size (signal) | 0.3mm hole / 0.6mm pad | Standard |
| Via stitching (ground) | 1 per 10mm² | Ground plane stitching |

---

## 4. Power Plane Split Strategy (4-Layer)

**Layer 2 (Ground):** Solid, continuous, no splits. All component ground pins connect via vias to this plane.

**Layer 3 (Power):** Split into two regions:
- **Region A (Motor Power):** 12.4V switched rail — covers BTS7960 VCC, motor outputs
- **Region B (Logic Power):** 5.0V rail — covers buck output, ESP32, Pi, level shifter

**Split gap:** Minimum 1.0 mm between regions. No signal traces crossing the split on adjacent layers without stitching via.

---

## 5. Critical Routing Guidelines

### 5.1 Motor Power Traces (Highest Priority)

- **Loop area minimization:** Route motor output (OUT_L, OUT_R) and GND return as a tightly coupled pair. The return path should directly follow the output path.
- **No ground plane cuts under motor traces:** If using 2-layer, keep motor return on same layer adjacent to output.
- **Bulk capacitors:** C5/C6 and C7/C8 placed within 5mm of BTS7960 VCC pins, connected directly to ground plane via multiple vias.
- **Heatsink thermal vias:** If BTS7960 thermal pad connects to PCB, use thermal vias to inner ground plane for heat spreading.

### 5.2 I2C Bus (ESP32 ↔ MPU6050)

- Keep traces short (< 100mm recommended for 1 kHz updates)
- 4.7kΩ pull-ups to 3.3V on both SDA and SCL
- Series termination 22-33Ω optional if trace > 150mm
- Keep away from motor PWM traces and power planes
- Ground guard ring around I2C traces optional

### 5.3 UART (ESP32 ↔ Pi via Level Shifter)

- Level shifter placed physically between ESP32 and Pi connector
- 3.3V side traces to ESP32, 5V side traces to Pi
- Keep UART traces away from motor power
- Twisted pair or differential routing not required at 20 Hz, but keep pair close together

### 5.4 ADC Sense Traces

- Battery voltage divider (R6/R7): Place divider close to ESP32 GPIO32, keep traces short
- Current sense (BTS7960 IS → ESP32 GPIO34/35): Route as differential pair if possible, keep short
- Add 100Ω series resistor at ESP32 ADC input for protection
- Add clamping diode ( Schottky, BAT54) from ADC pin to 3.3V and GND for overvoltage protection

### 5.5 E-Stop Input

- GPIO27 input with RC debounce: 10kΩ pull-up + 100nF to ground, placed at connector
- E-stop signal trace should be short and protected from EMI
- Consider hardware E-stop (relay K1) as primary safety, ESP32 GPIO as secondary monitoring

---

## 6. Error Analysis / Design Rule Check (DRC)

The following errors were identified through systematic review of the schematic and proposed layout. Each includes severity, location, description, and recommended fix.

### 6.1 Critical Errors (Must Fix Before Fabrication)

#### Error E-001: No Reverse Polarity Protection on Battery Input

| Severity | Critical |
|----------|----------|
| Location | PCB-A, J1/J2 battery connectors → F1 |
| Description | If batteries are connected in reverse, F1 may not blow quickly enough, and the buck converter, BTS7960, and ESP32 will be destroyed. SLA batteries can deliver hundreds of amps into a short. |
| Fix | Add series diode (1N5402, 3A) or ideal diode controller (LT4320) after fuse. Alternatively, use polarized connectors (XT60 is keyed) and add assembly warning. **Recommended:** Add series Schottky diode (SR560, 5A 60V) after fuse, plus reverse polarity warning silkscreen. |

#### Error E-002: E-Stop Relay Only Cuts Motor Power, Not Logic

| Severity | Critical |
|----------|----------|
| Location | PCB-A, K1 relay contacts |
| Description | The Rule 9 E-stop relay K1 switches the 12.4V motor supply to BTS7960 modules, but the 5V logic rail (ESP32, Pi) remains powered. If the E-stop is triggered due to a motor controller fault (e.g., BTS7960 shorted), the motors may still receive gate signals from ESP32 even without power. However, if the fault is in the logic side, E-stop won't cut logic power. |
| Fix | **Primary safety is hardware relay cutting motor power** — this is correct for motor runaway. Add secondary E-stop signal to ESP32 GPIO27 for software-mediated shutdown (already in schematic). Consider adding second relay pole to cut 5V logic rail if full system shutdown is required. |

#### Error E-003: BTS7960 Shoot-Through Risk (RP_IN and LP_IN Both HIGH)

| Severity | Critical |
|----------|----------|
| Location | PCB-B, BTS7960 control inputs; PCB-C, ESP32 GPIO5/18 and GPIO19/23 |
| Description | If both RP_IN and LP_IN are driven HIGH simultaneously, both high-side and low-side FETs conduct, causing shoot-through and potential BTS7960 destruction. ESP32 could glitch during boot or brownout. |
| Fix | Add firmware interlock: never set both PWM and DIR high simultaneously. Add hardware protection: AND gate or RC delay on inputs so both cannot be high at same time. Alternatively, use BTS7960's internal protection (it has cross-connection protection per datasheet), but firmware interlock is still recommended. |

#### Error E-004: No Brownout Protection on ESP32

| Severity | Critical |
|----------|----------|
| Location | PCB-C, U1 ESP32 power input |
| Description | If battery voltage drops below ~6V (SLA deep discharge), the 5V buck converter may output unstable voltage, causing ESP32 brownout and unpredictable GPIO states. Motors could drive at full power unintentionally. |
| Fix | Add brownout detector: ESP32 has internal brownout detection (programmable threshold). Set to trigger at ~4.5V. Add external supervisor IC (e.g., TPS3808) to hold ESP32 in reset if 5V rail drops below 4.5V. Firmware: on boot, set all motor PWM pins to INPUT (high-Z) until initialized. |

#### Error E-005: MPU6050 Mounting Vibration Coupling

| Severity | Critical |
|----------|----------|
| Location | PCB-C, J2 MPU6050 connector |
| Description | MPU6050 is mounted on the main PCB which experiences motor vibration and impacts (carton strikes, landings). Vibration causes IMU noise, degrading pitch control at 1 kHz. |
| Fix | Mount MPU6050 on a separate small vibration-isolated PCB or use rubber grommets. Add software low-pass filter on IMU readings. Keep IMU traces short and away from motor PWM. |

---

### 6.2 High Errors (Should Fix Before Fabrication)

#### Error E-006: Insufficient Decoupling on BTS7960

| Severity | High |
|----------|------|
| Location | PCB-B, U1/U2 VCC pins |
| Description | Schematic shows 100nF decoupling (C1-C4) but no bulk capacitance per driver at the pins. Bulk caps C5-C8 are shared. During PWM switching, BTS7960 draws instantaneous current spikes that 100nF alone cannot handle. |
| Fix | Add 10µF ceramic capacitor (X7R, 25V) within 3mm of each BTS7960 VCC pin, in addition to existing 100nF. Keep bulk caps C5/C6 and C7/C8 within 5mm. |

#### Error E-007: ADC Inputs Lack Overvoltage Protection

| Severity | High |
|----------|------|
| Location | PCB-C, GPIO32 (battery sense), GPIO34/35 (current sense) |
| Description | ESP32 ADC pins are 3.3V max. Battery voltage divider output could exceed 3.3V if divider ratio is wrong or battery is overcharged (14.4V). Current sense could spike during motor stall. |
| Fix | Verify divider ratio: 100k:10k gives 1.24V at 12.4V input — safe. Add 100Ω series resistor at each ADC input. Add Schottky clamping diodes (BAT54) from each ADC pin to 3.3V and GND. |

#### Error E-008: Level Shifter Power Domain Confusion

| Severity | High |
|----------|------|
| Location | PCB-C, U3 TXS0108E |
| Description | TXS0108E is an auto-direction sensing level shifter. It requires VCCA (3.3V) and VCCB (5V) to be stable. If either rail powers up first, outputs may glitch. Also, TXS0108E is not ideal for UART (it's designed for bidirectional buses like I2C). |
| Fix | Replace TXS0108E with dedicated UART level shifter: use a simple MOSFET-based bidirectional level shifter (BSS138) or dedicated TXS0102 (2-channel) for UART. Alternatively, since Pi GPIO is 3.3V logic (not 5V tolerant on some pins), verify Pi 3B+ GPIO voltage — Pi 3B+ GPIO is 3.3V, so level shifting may not be needed at all! Connect ESP32 GPIO1/TX directly to Pi GPIO15/RXD and ESP32 GPIO3/RX to Pi GPIO14/TXD, both at 3.3V. |

**Correction:** Raspberry Pi 3B+ GPIO operates at 3.3V, not 5V. The level shifter U3 (TXS0108E) is **unnecessary** for UART. Remove U3 and connect ESP32 UART directly to Pi UART at 3.3V.

#### Error E-009: Ground Loops Between Motor and Logic Sections

| Severity | High |
|----------|------|
| Location | PCB-B motor GND and PCB-C logic GND |
| Description | Motor return current flowing through shared ground traces can create ground noise that couples to ESP32 ADC readings and MPU6050 I2C. |
| Fix | Use star grounding: motor GND returns directly to battery negative (or dedicated ground plane region), logic GND connects to battery negative at single point. On 4-layer board, keep solid ground plane; on 2-layer, use ground stitching vias and keep motor return traces separate from logic ground traces. |

---

### 6.3 Medium Errors (Fix Before Production Run)

#### Error E-010: No Thermal Relief on High-Current Vias

| Severity | Medium |
|----------|--------|
| Location | PCB-B, motor output vias |
| Description | If vias connect motor power traces to inner planes without thermal relief, soldering becomes difficult and vias may crack under thermal cycling. |
| Fix | Use thermal relief pattern on all vias connecting to power planes. For high-current vias, use multiple vias in parallel (4+ vias per 10A). |

#### Error E-011: Heatsink Mounting Hole Clearance

| Severity | Medium |
|----------|--------|
| Location | PCB-B, BTS7960 mounting area |
| Description | BTS7960 TO-263 package has thermal pad that should connect to PCB copper for heat spreading. Mounting holes for heatsink must not short to traces. |
| Fix | Design heatsink mounting holes with 3mm clearance from any trace. Use isolation pads or nylon standoffs if heatsink is electrically connected to BTS7960 tab (check datasheet — BTS7960 tab is typically connected to GND or floating). |

#### Error E-012: Connector Current Rating Margin

| Severity | Medium |
|----------|--------|
| Location | PCB-A J3, PCB-B J4 motor power connectors |
| Description | JST VH connectors are typically rated 5-10A per contact. At 12A peak (wheel motor), a single contact may be marginal. |
| Fix | Use dual contacts in parallel for motor power (2 pins for 12.4V, 2 pins for GND). Or upgrade to Molex Mini-Fit Jr. (rated 9A per contact, use 2 in parallel) or Amass XT30 for motor output. |

---

### 6.4 Low Errors (Nice-to-Have Improvements)

#### Error E-013: No Test Points on Critical Signals

| Severity | Low |
|----------|-----|
| Location | All PCBs |
| Description | No dedicated test points for debugging I2C, UART, PWM, or current sense. |
| Fix | Add test points (0.025" square posts) on: I2C SDA/SCL, UART TX/RX, each PWM output, each current sense, battery voltage, 5V rail. |

#### Error E-014: No LED Status Indicators

| Severity | Low |
|----------|-----|
| Location | PCB-C |
| Description | No visual indication of power, E-stop status, or motor fault. |
| Fix | Add 3 LEDs: Power (5V rail, green), E-stop active (red), Motor fault (amber, OR of FB1/FB2). |

#### Error E-015: No Connector Keying/Polarization

| Severity | Low |
|----------|-----|
| Location | All PCB-to-PCB connectors |
| Description | If connectors are not keyed, cables can be plugged in backwards during assembly. |
| Fix | Use polarized connectors (JST with locking tabs, XT60 is keyed, Molex with polarization). Add silkscreen pin 1 markers on all connectors. |

---

## 7. Manufacturing & Assembly Notes

### 7.1 PCB Fabrication Specifications

| Parameter | Value |
|-----------|-------|
| Board thickness | 1.6mm (63 mil) |
| Copper weight | 2 oz outer, 1 oz inner (power layers) |
| Min trace/space | 0.2mm / 0.2mm (8/8 mil) |
| Min via hole | 0.3mm (signal), 0.5mm (power) |
| Silkscreen | White, top and bottom |
| Solder mask | Green, top and bottom |
| Surface finish | HASL or ENIG |

### 7.2 Assembly Notes

- BTS7960 TO-263 packages require reflow or careful hand soldering with heatsink clip
- ESP32-WROOM module: use reel-to-reel or hand place with hot air
- XT60 connectors: through-hole, solder carefully to avoid overheating plastic
- Rule 9 E-stop relay: verify coil voltage matches ESP32 GPIO (3.3V) or add transistor driver

### 7.3 Testing Before First Power-On

1. **Visual inspection:** Check for solder bridges, especially under BTS7960 and ESP32
2. **Continuity check:** Verify no shorts between 12.4V and GND, 5V and GND
3. **Resistance check:** Measure resistance from 12.4V rail to GND (should be >100kΩ with everything disconnected)
4. **Buck converter test:** Apply 12.4V, verify 5.0V output before connecting ESP32/Pi
5. **Motor test:** Connect motors one at a time, verify direction and current draw
6. **E-stop test:** Verify motor power cuts when E-stop is triggered

---

## 8. Files for PCB Design

### Recommended File Naming

| File | Purpose |
|------|---------|
| `Aegis700_PCB-A_PowerDistribution.kicad_pcb` | Power distribution PCB |
| `Aegis700_PCB-B_MotorDriver.kicad_pcb` | Motor driver PCB |
| `Aegis700_PCB-C_Controller.kicad_pcb` | Controller PCB |
| `Aegis700_PCB-D_PiCarrier.kicad_pcb` | Pi carrier PCB |
| `Aegis700_PCB_Schematic.md` | Schematic documentation (created) |
| `Aegis700_PCB_Layout_and_Error_Analysis.md` | This file |

### Next Steps

1. Import schematic netlist into KiCAD
2. Place components following placement guidance above
3. Route power traces first (motor, battery), then signals
4. Run DRC with rules from Section 3
5. Generate Gerbers for fabrication
6. Order prototype PCBs (2-3 of each module)
7. Populate and test per Section 7.3

---

## Summary of Critical Fixes Required

| # | Error | Severity | Fix |
|---|-------|----------|-----|
| E-001 | No reverse polarity protection | Critical | Add series diode or polarized connector warning |
| E-002 | E-stop doesn't cut logic power | Critical | Add second relay pole or accept hardware motor cut as primary |
| E-003 | BTS7960 shoot-through risk | Critical | Firmware interlock + hardware AND gate |
| E-004 | No brownout protection | Critical | ESP32 brownout detect + external supervisor |
| E-005 | IMU vibration coupling | Critical | Vibration-isolated mounting + software filter |
| E-006 | Insufficient BTS7960 decoupling | High | Add 10µF ceramic per driver |
| E-007 | ADC overvoltage protection | High | Series resistors + clamping diodes |
| E-008 | Unnecessary level shifter | High | Remove U3, Pi GPIO is 3.3V |
| E-009 | Ground loop risk | High | Star grounding, separate motor/logic returns |

---

*Generated from Aegis700_Design_Report.pdf and Aegis700_PCB_Schematic.md. Do not substitute parts from wheel-driven design files — those describe a different, incompatible robot.*
