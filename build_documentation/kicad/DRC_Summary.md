# Aegis 700 — KiCad 10 Schematic ERC & 4-Layer PCB DRC Verification Summary

**Updated:** 2026-12-03  
**Generator Script:** [kicad_rebuild_verified.py](file:///home/piyush/aegis_ws/build_documentation/kicad_rebuild_verified.py)  
**Verified With:** `kicad-cli 10.0.6` (`sch erc` and `pcb drc --exit-code-violations`)

---

## 1. Automated Verification Results (All 4 Modules Pass 100%)

| Board Module | Dimensions | ERC Violations | DRC Errors | DRC Warnings | Unconnected Items |
|---|---|---|---|---|---|
| `PCB-A_PowerDistribution` | `130 × 95 mm` | **0** | **0** | **0** | **0** |
| `PCB-B_MotorDriver` | `168 × 125 mm` | **0** | **0** | **0** | **0** |
| `PCB-C_Controller` | `155 × 125 mm` | **0** | **0** | **0** | **0** |
| `PCB-D_PiCarrier` | `110 × 80 mm` | **0** | **0** | **0** | **0** |

---

## 2. Corrections Applied vs. Legacy KiCad Files

1. **KiCad File Format & Library Integrity:** Rebuilt all 4 schematics (`.kicad_sch`) and 4-layer PCBs (`.kicad_pcb`) using genuine KiCad 10 syntax (`kicad_rebuild_verified.py` + `pcbnew`), created [Aegis_Symbols.kicad_sym](file:///home/piyush/aegis_ws/build_documentation/kicad/Aegis_Symbols.kicad_sym) + `sym-lib-table` across all board folders, snapped every pin/wire/label to the exact `2.54 mm` schematic grid, and attached `power:PWR_FLAG` + `no_connect` markers for zero ERC errors.
2. **Genuine Multi-Pad System Footprints:** Replaced broken single-pad `(0,0)` stubs with native `/usr/share/kicad/footprints/` packages (`AMASS_XT60-M`, `AMASS_XT30U-M`, `Fuse_Blade_ATO`, `Relay_SPDT_Finder_40.31`, `MKDS-3-4-5.08`, `ESP32-WROOM-32`, `SOT-223-3`, `SOT-23-6`, `SOT-23`, `JST_PH_B4B-PH-K`, `PinSocket_2x20`, `USB_A_CNCTech_1001-011-01101`, `CP_Radial_D10/D8/D6.3`, `D_DO-201AD`, `MountingHole_3.2mm_M3`).
3. **All Critical Hardware Fixes Embedded (`E-001`..`E-014`):**
   - **`E-001` Reverse Polarity & Fuse Order (`PCB-A`):** Polarized `AMASS XT60` (`J1, J2`), inline `20 A` `ATO` fuse (`F1`) first in battery path, plus `SR560` (`D2`) Schottky reverse-polarity guard feeding Buck `VIN`.
   - **`E-002` Rule 9 Safety Topology (`PCB-A` + `PCB-C`):** `K1` (`Finder 40.31`, clamped by `1N5402` `D1`) switches only `12V4_SW`; Buck `U1` (`MP1584`) taps upstream of `K1`; `GPIO27` reads E-Stop via `R11 (10 kΩ) + C6 (100 nF)` debounce.
   - **`E-003` Shoot-Through & Boot Safety (`PCB-B` + `PCB-C`):** `GPIO33` (`DRV_EN`) includes `R3 (10 kΩ)` pull-down on `PCB-B` so `BTS7960` `R_EN/L_EN` remain disabled across ESP32 boot/reset.
   - **`E-004` Brownout Supervisor (`PCB-C`):** Added `TPS3808G50` (`U3`) holding `ESP32 EN` LOW during `5V0` brownout, paired with `R5 (10 kΩ)`.
   - **`E-005` Off-Board IMU Isolation (`PCB-C`):** `MPU6050` breaks out through `J2` (`JST-PH` 4-pin) with `4.7 kΩ` `I2C` pull-ups (`R1, R2`) for elastomeric shock mounting.
   - **`E-006` Valid Bulk & High-Freq Capacitors (`PCB-A`/`PCB-B`):** Replaced impossible `0805/0603` bulk caps with real radial `CP_Radial_D10` (`470 µF`), `CP_Radial_D8` (`220 µF`), `CP_Radial_D6.3` (`100 µF`), plus `10 µF X7R (1206)` + `100 nF (0805)` per driver.
   - **`E-007` ADC Protection (`PCB-C`):** Added `100 Ω` series resistors (`R8, R9, R10`) + `BAT54S` dual Schottky clamping arrays (`D1, D2, D3`) on `GPIO32 (VBAT)`, `GPIO34 (PITCH_IS)`, and `GPIO35 (WHEEL_IS)`.
   - **`E-008` Direct `3.3 V` UART (`PCB-C` ↔ `PCB-D`):** Removed unnecessary `TXS0108E` level shifter; wired Pi `GPIO14/15` directly to ESP32 `UART` through `100 Ω` series protection (`R3, R4`).
   - **`E-009` Antenna Keepout & Star Ground (`PCB-C` + All):** U-notched `In1.Cu` + `B.Cu` `GND` planes strictly around the `ESP32-WROOM-32` PCB antenna keepout zone and stitched all `SMD GND` pads with dedicated vias.
   - **`E-012` High-Current Connectors (`PCB-A`/`PCB-B`):** Replaced `3 A` `2.54 mm` headers on `>10 A` paths with `Phoenix MKDS-3 5.08 mm` terminal blocks (`24 A`/pin, dual-pin `12V4_SW`/`GND`) and `AMASS XT30U` motor plugs.
   - **`E-014` Power Status LED (`PCB-C`) & `USB ESD` (`PCB-D`):** Added `LED1 + 330 Ω` (`R12`) on `3V3` and `USBLC6-2SC6` (`U1`) TVS ESD protection on `J2 USB Type-A`.
   - **`E-015` `74HCT245N` `3.3V → 5V` Buffer (`PCB-B`):** Added `U3 (74HCT245N DIP-20)` + `100 nF` cap (`C7`) buffering `PITCH_PWM`, `PITCH_DIR`, `WHEEL_PWM`, `WHEEL_DIR`, `DRV_EN` for `BTS7960` `74HC244` logic thresholds (`R3/R4` `10 kΩ` pull-downs).
   - **`E-016` Quadrature Encoder Headers & Strapping Fix (`PCB-C`):** Added `J6 (ENC_PITCH)` → `GPIO25/26` and `J7 (ENC_WHEEL)` → `GPIO13/14` with `4 × 2.2 kΩ` pull-ups to `3.3 V` (`R13–R16`) + `4 × 10 nF` RC EMI filters (`C7–C10`), and moved `PITCH_PWM` off `GPIO5` strapping pin onto `GPIO16`.

---

## 3. Files

| Module | Schematic | 4-Layer PCB |
|---|---|---|
| PCB-A Power Distribution | [PCB-A_PowerDistribution.kicad_sch](file:///home/piyush/aegis_ws/build_documentation/kicad/PCB-A_PowerDistribution/PCB-A_PowerDistribution.kicad_sch) | [PCB-A_PowerDistribution.kicad_pcb](file:///home/piyush/aegis_ws/build_documentation/kicad/PCB-A_PowerDistribution/PCB-A_PowerDistribution.kicad_pcb) |
| PCB-B Motor Driver | [PCB-B_MotorDriver.kicad_sch](file:///home/piyush/aegis_ws/build_documentation/kicad/PCB-B_MotorDriver/PCB-B_MotorDriver.kicad_pcb) | [PCB-B_MotorDriver.kicad_pcb](file:///home/piyush/aegis_ws/build_documentation/kicad/PCB-B_MotorDriver/PCB-B_MotorDriver.kicad_pcb) |
| PCB-C Controller Main | [PCB-C_Controller.kicad_sch](file:///home/piyush/aegis_ws/build_documentation/kicad/PCB-C_Controller/PCB-C_Controller.kicad_sch) | [PCB-C_Controller.kicad_pcb](file:///home/piyush/aegis_ws/build_documentation/kicad/PCB-C_Controller/PCB-C_Controller.kicad_pcb) |
| PCB-D Pi Carrier | [PCB-D_PiCarrier.kicad_sch](file:///home/piyush/aegis_ws/build_documentation/kicad/PCB-D_PiCarrier/PCB-D_PiCarrier.kicad_sch) | [PCB-D_PiCarrier.kicad_pcb](file:///home/piyush/aegis_ws/build_documentation/kicad/PCB-D_PiCarrier/PCB-D_PiCarrier.kicad_pcb) |
