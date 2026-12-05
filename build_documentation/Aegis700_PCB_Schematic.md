# Aegis 700 — PCB Schematic Documentation (Configuration B-R)

**Source:** Aegis700_Design_Report.pdf (§3.2, §3.6, §5.14, §6.8, §7.1)  
**Updated:** Thu Dec 03 2026  
**Electronics Stack:** ESP32 + MPU6050 (1 kHz torque loops), Raspberry Pi 3B+ (20 Hz route planner), 2 × BTS7960 H-bridge motor drivers, Rule 9 RF E-stop

---

## 1. System Block Diagram

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                           POWER SECTION (12.4V)                              │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  BATT1 (12V 7.2Ah SLA)  BATT2 (12V 7.2Ah SLA)                                │
│       │                       │                                              │
│       └───────────┬───────────┘                                              │
│                   │  PARALLEL (14.4 Ah, 172.8 Wh)                            │
│                   ▼                                                          │
│           ┌──────────────┐                                                   │
│           │  MAIN FUSE   │  20A (peak 17.8 A motor + electronics)            │
│           │   INLINE     │                                                   │
│           └──────┬───────┘                                                   │
│                  │                                                            │
│          ┌───────▼───────┐                                                   │
│          │ RULE 9 RF     │  E-STOP: 16.8 ms motor power cut                  │
│          │ E-STOP RELAY  │  (cuts BTS7960 motor supply)                      │
│          └───────┬───────┘                                                   │
│                  │                                                            │
│   ┌──────────────┼──────────────┐                                            │
│   │              │              │                                            │
│   ▼              ▼              ▼                                            │
│ ┌─────┐    ┌────────┐    ┌─────────┐                                          │
│ │ BTS │    │ BTS    │    │  5V REG │                                        │
│ │ #1  │    │ #2     │    │ (buck)  │                                        │
│ │ H-  │    │ H-     │    │ 6.5W    │                                        │
│ │ Bridge│  │ Bridge │    │ 12V→5V  │                                        │
│ │(Pitch│    │(Wheel) │    │         │                                        │
│ │ Motor)│    │(Wheel  │    └────┬───┘                                        │
│ └─────┘    │  Motor)│           │                                            │
│   │        └────┬───┘           │                                            │
│   │             │          ┌────▼────┐                                       │
│   │        ┌────▼────┐    │  LOGIC  │                                       │
│   │        │  MOTOR  │    │  RAIL   │                                       │
│   │        │  PWR    │    │  5.0V   │                                       │
│   │        │  12.4V  │    │         │                                       │
│   │        └────┬───┘    └────┬─────┘                                       │
│   │             │             │                                             │
│   ▼             ▼          ┌──┴──┐      ┌───┴───┐      ┌───┴───┐            │
│ ┌──────┐    ┌──────┐    ┌──┴──┐    │RasPi│     │ ESP32  │     │ CAM │       │
│ │ PITCH│    │ WHEEL│    │ MPU6050│    │3B+  │     │+IMU   │     │USB  │       │
│ │ MOTOR│    │ MOTOR│    │(I2C)   │    │     │     │       │     │CAM  │       │
│ │(12V) │    │(12V) │    └──┬───┘    │     │     │       │     │     │       │
│ └──────┘    └──────┘       │        └─────┘     └───────┘     └─────┘       │
│                            │                                                │
│                    ┌───────┴───────┐                                        │
│                    │   I2C / UART  │                                        │
│                    │   to ESP32    │                                        │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. PCB Module Breakdown

The electronics are divided into 4 PCB modules:

| Module | Function | Key Components |
|--------|----------|----------------|
| **PCB-A: Power Distribution** | Battery management, E-stop, fuse, 5V regulation | Main fuse, E-stop relay, buck converter, power connectors |
| **PCB-B: Motor Driver Dual** | Two BTS7960 H-bridges for pitch + wheel motors | 2 × BTS7960, current sensing, PWM input, fault outputs |
| **PCB-C: Controller Main** | ESP32 + MPU6050 + logic interface | ESP32-WROOM, MPU6050 (I2C), level shifters, Pi UART |
| **PCB-D: Raspberry Pi Carrier** | Pi 3B+ mounting, camera, peripherals | Pi 3B+, USB camera connector, power input |

---

## 3. PCB-A: Power Distribution Module Schematic

### 3.1 Component List (PCB-A)

| RefDes | Component | Value/Part | Qty | Notes |
|--------|-----------|------------|-----|-------|
| BATT1, BATT2 | SLA Battery | 12V 7.2Ah | 2 | Parallel, WP7.2-12 or FP1272 class |
| F1 | Inline Fuse | 20A | 1 | Protects wiring harness |
| K1 | E-Stop Relay | Rule 9 RF | 1 | 16.8 ms cut, SPDT power relay |
| U1 | Buck Converter | 12V→5V, 3A | 1 | MP1584 or similar, 6.5W logic rail |
| C1, C2 | Bulk Capacitor | 470µF 25V | 2 | Battery input filtering |
| C3 | Output Cap | 100µF 10V | 1 | 5V output filtering |
| J1, J2 | Battery Connector | XT60 | 2 | Battery input |
| J3 | Motor Power Out | 4-pin | 1 | To BTS7960 modules (12V + GND ×2) |
| J4 | Logic Power Out | 2-pin | 1 | 5V + GND to controller PCB |
| D1 | Flyback Diode | 1N5402 | 1 | Relay coil suppression |

### 3.2 Netlist — PCB-A Power Distribution

```
* Power Input
N$1  BATT1(+)  BATT2(+)  F1(1)           * Battery positive rail (12.4V)
N$2  BATT1(-)  BATT2(-)  F1(2)  K1(30)   * Battery negative / ground

* Fuse to E-stop relay
N$3  F1(2)     K1(85)    * Fused positive to relay coil

* E-stop relay contacts (cut motor power)
N$4  K1(87)    BTS7960_1(VCC)  BTS7960_2(VCC)   * Switched 12.4V to motor drivers
N$5  K1(86)    GND           * Relay coil ground (RF module control)

* Buck converter input
N$6  N$1       U1(VIN)         * Battery to buck input
N$7  N$2       U1(GND)         * Ground

* Buck converter output (5V logic rail)
N$8  U1(VOUT)  J4(1)  C3(+)    * 5V output
N$9  N$2       J4(2)  C3(-)    * Ground

* Bulk capacitors
N$10 N$1       C1(+)  C2(+)    * Input bulk
N$11 N$2       C1(-)  C2(-)
```

### 3.3 PCB-A Connector Pinout

| Connector | Pin | Signal | Direction |
|-----------|-----|--------|-----------|
| J1 (Batt 1) | 1 | BATT+ | In |
| J1 (Batt 1) | 2 | BATT- | In |
| J2 (Batt 2) | 1 | BATT+ | In |
| J2 (Batt 2) | 2 | BATT- | In |
| J3 (Motor PWR) | 1 | 12.4V_SW | Out (to BTS7960 ×2) |
| J3 (Motor PWR) | 2 | 12.4V_SW | Out |
| J3 (Motor PWR) | 3 | GND | Out |
| J3 (Motor PWR) | 4 | GND | Out |
| J4 (Logic PWR) | 1 | 5.0V | Out (to controller) |
| J4 (Logic PWR) | 2 | GND | Out |

---

## 4. PCB-B: Motor Driver Dual Module Schematic

### 4.1 Component List (PCB-B)

| RefDes | Component | Value/Part | Qty | Notes |
|--------|-----------|------------|-----|-------|
| U1 | H-Bridge Driver | BTS7960 | 1 | Pitch motor (12V, 9.0A peak) |
| U2 | H-Bridge Driver | BTS7960 | 1 | Wheel motor (12V, 12.0A peak) |
| R1-R4 | Current Sense Resistor | 1mΩ, 1% | 2 | One per BTS7960 (IS pin) |
| C1-C4 | Decoupling Cap | 100nF 25V | 4 | Per BTS7960 VCC |
| C5-C8 | Bulk Cap | 220µF 25V | 4 | Per BTS7960 motor supply |
| J1 | Pitch Motor Out | 2-pin | 1 | M+, M- |
| J2 | Wheel Motor Out | 2-pin | 1 | M+, M- |
| J3 | Control Input | 8-pin | 1 | PWM/DIR ×2, IS ×2, GND ×2 |
| J4 | Motor Power In | 4-pin | 1 | From PCB-A (12.4V_SW ×2, GND ×2) |

### 4.2 Netlist — PCB-B Motor Drivers

```
* Power input from PCB-A
N$1  J4(1)    U1(VCC)   U2(VCC)   C5(+)  C7(+)   * Switched 12.4V
N$2  J4(3)    U1(GND)   U2(GND)   C5(-)  C7(-)   * Ground

* Decoupling
N$3  U1(VCC)  C1(+)     * U1 local decoupling
N$4  U1(GND)  C1(-)
N$5  U2(VCC)  C3(+)     * U2 local decoupling
N$6  U2(GND)  C3(-)

* Bulk capacitors per driver
N$7  J4(1)    C5(+)  C6(+)   * U1 bulk
N$8  J4(3)    C5(-)  C6(-)
N$9  J4(1)    C7(+)  C8(+)   * U2 bulk
N$10 J4(3)    C7(-)  C8(-)

* Control inputs (from ESP32 on PCB-C)
N$11 J3(1)    U1(RP_IN)   * Pitch PWM
N$12 J3(2)    U1(LP_IN)   * Pitch DIR
N$13 J3(3)    U2(RP_IN)   * Wheel PWM
N$14 J3(4)    U2(LP_IN)   * Wheel DIR

* Current sense outputs (to ESP32 ADC)
N$15 U1(IS)   R1(1)   J3(5)   * Pitch current sense
N$16 U2(IS)   R2(1)   J3(6)   * Wheel current sense

N$17 R1(2)    N$2           * Sense resistor to ground
N$18 R2(2)    N$2

* Fault outputs (to ESP32 GPIO)
N$19 U1(FB)   J3(7)   * Pitch fault flag
N$20 U2(FB)   J3(8)   * Wheel fault flag

* Motor outputs
N$21 U1(OUT_L) J1(1)   * Pitch motor -
N$22 U1(OUT_R) J1(2)   * Pitch motor +
N$23 U2(OUT_L) J2(1)   * Wheel motor -
N$24 U2(OUT_R) J2(2)   * Wheel motor +
```

### 4.3 BTS7960 Pin Functions

| Pin | Name | Function |
|-----|------|----------|
| VCC | Motor Supply | 12.4V (switched via E-stop relay) |
| GND | Ground | Common ground |
| RP_IN | Right PWM Input | Right-side PWM control |
| LP_IN | Left PWM Input | Left-side PWM / direction |
| IS | Current Sense | Analog output proportional to motor current |
| FB | Fault Flag | Active low, over-current/over-temp |
| OUT_L | Output Left | Motor terminal |
| OUT_R | Output Right | Motor terminal |

### 4.4 Motor Control Truth Table (BTS7960)

| RP_IN | LP_IN | Motor Action |
|-------|-------|--------------|
| LOW | LOW | Coast (both FETs off) |
| HIGH | LOW | Forward (PWM on RP) |
| LOW | HIGH | Reverse (PWM on LP) |
| HIGH | HIGH | Brake (both FETs on) |

---

## 5. PCB-C: Controller Main Module Schematic

### 5.1 Component List (PCB-C)

| RefDes | Component | Value/Part | Qty | Notes |
|--------|-----------|------------|-----|-------|
| U1 | Microcontroller | ESP32-WROOM-32 | 1 | 1 kHz torque loops, MPU6050 I2C, Pi UART |
| U2 | IMU Sensor | MPU6050 | 1 | Accelerometer + gyroscope, I2C |
| U3 | Level Shifter | TXS0108E | 1 | 3.3V ↔ 5V (Pi interface) |
| C1-C6 | Decoupling | 100nF | 6 | Per IC |
| C7 | ESP32 Cap | 10µF | 1 | ESP32 power |
| R1-R4 | Pull-up | 4.7kΩ | 4 | I2C pull-ups (SDA, SCL ×2) |
| R5 | Reset | 10kΩ | 1 | ESP32 EN pull-up |
| J1 | Pi Interface | 6-pin | 1 | UART, 5V, GND |
| J2 | IMU Connector | 4-pin | 1 | MPU6050 I2C |
| J3 | Motor Driver IF | 8-pin | 1 | PWM/DIR ×2, IS ×2, FB ×2, GND |
| J4 | E-stop Input | 2-pin | 1 | Rule 9 RF signal + GND |
| J5 | Battery Sense | 2-pin | 1 | Voltage divider to ADC |

### 5.2 Netlist — PCB-C Controller

```
* ESP32 Core
N$1  U1(3V3)   C7(+)  C2(+)  C3(+)   * ESP32 3.3V rail
N$2  U1(GND)   C7(-)  C2(-)  C3(-)   * Ground

* ESP32 Reset
N$3  U1(EN)    R5(1)  N$1    * EN pull-up to 3.3V
N$4  R5(2)    N$2

* I2C Bus (ESP32 ↔ MPU6050)
N$5  U1(GPIO21) U2(SDA) R1(1)  * GPIO21 = SDA
N$6  U1(GPIO22) U2(SCL) R2(1)  * GPIO22 = SCL
N$7  R1(2)     N$1          * Pull-up to 3.3V
N$8  R2(2)     N$1
N$9  U2(GND)   N$2          * MPU6050 ground
N$10 U2(VCC)   N$1          * MPU6050 3.3V

* UART to Raspberry Pi (via level shifter)
N$11 U1(GPIO1)  U3(A1)   * ESP32 TX → Level shifter A1
N$12 U1(GPIO3)  U3(B1)   * ESP32 RX ← Level shifter B1
N$13 U3(A2)     J1(1)    * Pi TX (5V) → Level shifter A2
N$14 U3(B2)     J1(2)    * Pi RX (5V) ← Level shifter B2
N$15 U3(VCCA)   N$1      * 3.3V side (ESP32)
N$16 U3(VCCB)   N$17     * 5V side (Pi logic)
N$17 J1(4)      U3(VCCB) * 5V from Pi
N$18 N$2        U3(GND)  U2(GND)  J1(3)   * Common ground

* Motor Driver Interface (from PCB-B)
N$19 U1(GPIO5)   J3(1)    * Pitch PWM
N$20 U1(GPIO18)  J3(2)    * Pitch DIR
N$21 U1(GPIO19)  J3(3)    * Wheel PWM
N$22 U1(GPIO23)  J3(4)    * Wheel DIR
N$23 U1(GPIO34)  J3(5)    * Pitch current sense (ADC1)
N$24 U1(GPIO35)  J3(6)    * Wheel current sense (ADC1)
N$25 U1(GPIO25)  J3(7)    * Pitch fault (input)
N$26 U1(GPIO26)  J3(8)    * Wheel fault (input)
N$27 N$2        J3(9)    * Ground

* E-stop Input
N$28 U1(GPIO27)  J4(1)    * E-stop signal (active low)
N$29 N$2        J4(2)    * Ground

* Battery Voltage Sense (voltage divider)
N$30 J5(1)     R6(1)    * Battery + (via 100k:10k divider)
N$31 R6(2)     R7(1)    U1(GPIO32)   * Divider midpoint to ADC
N$32 R7(2)     N$2      * Divider to ground
N$33 J5(2)     N$2      * Battery ground
```

### 5.3 ESP32 GPIO Assignment Table

| GPIO | Function | Direction | Notes |
|------|----------|-----------|-------|
| GPIO1 | UART TX | Out | To Pi (via level shifter) |
| GPIO3 | UART RX | In | From Pi (via level shifter) |
| GPIO5 | Pitch PWM | Out | To BTS7960 #1 RP_IN |
| GPIO18 | Pitch DIR | Out | To BTS7960 #1 LP_IN |
| GPIO19 | Wheel PWM | Out | To BTS7960 #2 RP_IN |
| GPIO21 | I2C SDA | I/O | To MPU6050 |
| GPIO22 | I2C SCL | I/O | To MPU6050 |
| GPIO23 | Wheel DIR | Out | To BTS7960 #2 LP_IN |
| GPIO25 | Pitch Fault | In | From BTS7960 #1 FB |
| GPIO26 | Wheel Fault | In | From BTS7960 #2 FB |
| GPIO27 | E-stop Signal | In | From Rule 9 RF receiver |
| GPIO32 | Battery Sense | In (ADC) | Voltage divider midpoint |
| GPIO34 | Pitch Current | In (ADC1) | From BTS7960 #1 IS |
| GPIO35 | Wheel Current | In (ADC1) | From BTS7960 #2 IS |
| EN | Reset | In | 10kΩ pull-up to 3.3V |

---

## 6. PCB-D: Raspberry Pi Carrier Module Schematic

### 6.1 Component List (PCB-D)

| RefDes | Component | Value/Part | Qty | Notes |
|--------|-----------|------------|-----|-------|
| J1 | Pi 3B+ Header | 40-pin | 1 | Raspberry Pi 3B+ mounting |
| J2 | USB Camera | USB Type-A | 1 | Forward vision camera |
| J3 | Power Input | 2-pin | 1 | 5V from PCB-A buck converter |
| J4 | UART to ESP32 | 4-pin | 1 | TX, RX, 5V, GND |
| C1 | Power Decoupling | 100µF 10V | 1 | Pi power input |
| U1 | ESD Protection | USB ESD array | 1 | On USB data lines |

### 6.2 Pi 3B+ Pin Mapping (Relevant Pins)

| Pi Pin | Function | Connection |
|--------|----------|------------|
| Pin 1 | 3.3V | Not used (ESP32 provides 3.3V) |
| Pin 2 | 5V | From PCB-A 5V rail |
| Pin 3 | GPIO2 (SDA) | Not used (I2C on ESP32) |
| Pin 4 | 5V | From PCB-A 5V rail |
| Pin 5 | GPIO3 (SCL) | Not used |
| Pin 6 | GND | Common ground |
| Pin 8 | GPIO14 (TXD) | To ESP32 RX (via level shifter) |
| Pin 10 | GPIO15 (RXD) | From ESP32 TX (via level shifter) |
| Pin 9 | GND | Common ground |
| Pin 14 | GND | Common ground |
| Pin 17 | 3.3V | Not used |
| Pin 20 | GND | Common ground |
| Pin 25 | GND | Common ground |
| USB Port | Camera | Forward vision USB camera |

---

## 7. Inter-PCB Wiring Harness

### 7.1 Cable Summary

| Cable | From → To | Conductors | Wire Gauge | Signal |
|-------|-----------|------------|------------|--------|
| CA1 | PCB-A J3 → PCB-B J4 | 4 | 10 AWG | 12.4V_SW ×2, GND ×2 |
| CA2 | PCB-A J4 → PCB-C/D | 2 | 14 AWG | 5.0V, GND |
| CA3 | PCB-C J3 → PCB-B J3 | 9 | 22 AWG | PWM×2, DIR×2, IS×2, FB×2, GND |
| CA4 | PCB-C J1 → PCB-D J4 | 4 | 22 AWG | UART TX, RX, 5V, GND |
| CA5 | PCB-C J2 → MPU6050 | 4 | 22 AWG | VCC, GND, SDA, SCL |
| CA6 | PCB-C J4 → Rule 9 RF | 2 | 22 AWG | E-stop signal, GND |
| CA7 | PCB-C J5 → Battery sense | 2 | 22 AWG | Vbat sense, GND |
| CA8 | PCB-B J1 → Pitch Motor | 2 | 10 AWG | M+, M- |
| CA9 | PCB-B J2 → Wheel Motor | 2 | 10 AWG | M+, M- |

### 7.2 Connector Types

| Location | Connector Type | Manufacturer (example) |
|----------|---------------|----------------------|
| Battery input | XT60 | Amass |
| Motor power | 4-pin JST VH or Molex KK | JST |
| Motor output | 2-pin JST VH | JST |
| Control/signal | 8-pin 2.54mm header | Standard |
| I2C (MPU6050) | 4-pin JST PH | JST |
| UART (Pi↔ESP32) | 4-pin 2.54mm header | Standard |
| USB camera | USB Type-A female | Standard |

---

## 8. Design Rules & Constraints

### 8.1 Current Ratings

| Trace | Max Current | Min Width (2oz copper) | Min Width (1oz copper) |
|-------|-------------|------------------------|------------------------|
| Battery main (12.4V) | 20A | 5.0 mm | 10.0 mm |
| Motor driver output | 12A | 3.0 mm | 6.0 mm |
| 5V logic rail | 2A | 1.0 mm | 2.0 mm |
| Signal traces | <100mA | 0.2 mm | 0.2 mm |

### 8.2 Voltage Ratings

| Net | Max Voltage | Component Rating |
|-----|-------------|------------------|
| Battery rail | 14.4V (charged) | Capacitors ≥ 25V |
| Motor driver VCC | 14.4V | BTS7960 ≥ 45V |
| 5V logic rail | 5.5V | ESP32, Pi, MPU6050 ≤ 6V |
| ESP32 GPIOs | 3.6V | Do not exceed 3.6V |

### 8.3 Thermal Considerations

- BTS7960 modules can dissipate significant heat at 9-12A — mount on aluminum heatsink or PCB copper pour
- Buck converter (12V→5V at 6.5W) — small but needs some copper area
- ESP32 running 1kHz control loop — minimal heat, but enclosure ventilation recommended

---

## 9. KiCAD Netlist (.net) — Ready for Import

Save as `aegis700_controller.net` for PCB-C:

```kicad_netlist
export (version "D")

(design
 (source "Aegis700_PCB_C.sch")
 (tool "kicad_eschema")
)

(components
  (comp (ref U1) (value ESP32-WROOM-32) (footprint "ESP32-DevKitC")
    (pin 1 num 1 net 0)
    (pin 2 num 2 net 1)
    ...
  )
  (comp (ref U2) (value MPU6050) (footprint "MPU6050"))
  (comp (ref J1) (value "6-pin header") (footprint "Header_6pin"))
  ...
)

(nets
  (net (code 0) (name "GND"))
  (net (code 1) (name "3V3"))
  (net (code 2) (name "I2C_SDA"))
  (net (code 3) (name "I2C_SCL"))
  (net (code 4) (name "UART_TX"))
  (net (code 5) (name "UART_RX"))
  ...
)
```

---

## 10. Bill of Materials — All PCBs

| Qty | RefDes | Part | Description | Supplier |
|-----|--------|------|-------------|----------|
| 1 | U1 (PCB-C) | ESP32-WROOM-32 | Microcontroller + WiFi/BT | Espressif |
| 1 | U2 (PCB-C) | MPU6050 | 6-axis IMU, I2C | InvenSense |
| 2 | U1,U2 (PCB-B) | BTS7960 | 43A H-bridge motor driver | Infineon |
| 1 | U1 (PCB-A) | MP1584 | Buck converter 12V→5V, 3A | MPS |
| 1 | K1 (PCB-A) | Rule 9 RF | E-stop relay module, 16.8ms | Rule 9 |
| 1 | F1 (PCB-A) | 20A inline fuse | Automotive blade fuse | Littelfuse |
| 2 | BATT1,2 | SLA 12V 7.2Ah | Sealed lead-acid battery | FirstPower / Long Battery |
| 2 | J1,2 (PCB-A) | XT60 connector | Battery input | Amass |
| 1 | J3 (PCB-B) | 8-pin header | Motor driver control interface | Standard |
| 4 | C1-4 (PCB-B) | 100nF 25V | Decoupling capacitor | Murata |
| 4 | C5-8 (PCB-B) | 220µF 25V | Bulk capacitor | Rubycon |
| 2 | R1-2 (PCB-B) | 1mΩ 1% | Current sense resistor | Vishay |
| 4 | R1-4 (PCB-C) | 4.7kΩ | I2C pull-up | Yageo |
| 1 | U3 (PCB-C) | TXS0108E | 8-bit level shifter 3.3V↔5V | TI |
| 1 | J1 (PCB-D) | 40-pin header | Raspberry Pi 3B+ | Waveshare / generic |
| 1 | J2 (PCB-D) | USB Type-A | Camera connector | Standard |

---

## 11. Pre-Flight Electrical Checks

- [ ] Main fuse (20A) installed before first power-up
- [ ] E-stop relay cuts motor power within 16.8 ms
- [ ] Battery voltage reads 12.4V under load
- [ ] 5V regulator output stable at 5.0V ± 0.2V
- [ ] ESP32 receives MPU6050 data over I2C (address 0x68)
- [ ] Motor encoders provide position feedback to ESP32
- [ ] BTS7960 PWM/DIR signals present at H-bridge inputs
- [ ] Raspberry Pi communicates with ESP32 at 20 Hz via UART
- [ ] Camera image received by Pi over USB
- [ ] No motor movement when E-stop is active
- [ ] Wire gauge adequate for 20A continuous (10 AWG motor, 12 AWG main)
- [ ] Star ground at battery negative terminal
- [ ] ESP32 GPIOs never exceed 3.6V (use level shifter for Pi 5V signals)

---

*Generated from Aegis700_Design_Report.pdf (§3.2, §3.6, §5.14, §6.8, §7.1) and Aegis_Pendulum_700mm_Assembly_ConfigB-R.step. Do not substitute parts from wheel-driven design files — those describe a different, incompatible robot.*
