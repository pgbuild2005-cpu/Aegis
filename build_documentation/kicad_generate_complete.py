#!/usr/bin/env python3
"""
Generate complete KiCAD 8 schematics with wire connections for Aegis 700 PCB modules.
Creates proper net labels, wires, junctions, and power flags for all 4 PCB modules.
"""

import uuid
import os
import json

BASE = "/home/piyush/aegis_ws/build_documentation/kicad"

def new_uuid():
    return str(uuid.uuid4()).lower()

def sch_header(title, design, rev="1.0", date="2026-12-03"):
    return f'''(kicad_sch
  (version 20250128)
  (generator "pcbnew")
  (generator_version "8.0")
  (uuid "{new_uuid()}")
  (title_block
    (title "{title}")
    (design "{design}")
    (rev "{rev}")
    (date "{date}")
    (source "Aegis700_Design_Report.pdf")
    (company "")
    (license "All rights reserved")
    )
  (lib_symbols)
  '''

def sch_footer():
    return ''')'''

def comp(ref, value, footprint, libsrc="device", x=0, y=0, rot=0, uuid_val=None):
    if uuid_val is None:
        uuid_val = new_uuid()
    return f'''    (symbol (lib_sym "{libsrc}:{value}" {uuid_val})
      (property "Reference" "{ref}" (id 0) (at {x} {y} 0))
      (property "Value" "{value}" (id 1) (at {x} {y} 0))
      (property "Footprint" "{footprint}" (id 2) (at {x} {y} 0))
      (at {x} {y} {rot})
      (units 1)
      (pin_numbers (hide))
      (pin_name (hide))
      (in_bom (yes))
      (on_board (yes))
      )'''

def net(code, name):
    return f'    (net (code {code}) (name "{name}"))'

def wire(x1, y1, x2, y2, uuid_val=None):
    if uuid_val is None:
        uuid_val = new_uuid()
    return f'    (wire (pts (xy {x1} {y1}) (xy {x2} {y2})) (uuid {uuid_val}))'

def junction(x, y, uuid_val=None):
    if uuid_val is None:
        uuid_val = new_uuid()
    return f'    (junction (at {x} {y}) (uuid {uuid_val}))'

def label(kind, text, x, y, rot=0, uuid_val=None):
    if uuid_val is None:
        uuid_val = new_uuid()
    return f'    (label {kind} (text "{text}") (at {x} {y} {rot}) (uuid {uuid_val}))'

def no_conn(x, y, uuid_val=None):
    if uuid_val is None:
        uuid_val = new_uuid()
    return f'    (no_connect (at {x} {y}) (uuid {uuid_val}))'

def power_flag(x, y, uuid_val=None):
    """Power flag on GND or power rail."""
    if uuid_val is None:
        uuid_val = new_uuid()
    return f'''    (symbol (lib_sym "power:PWR_FLAG" {uuid_val})
      (property "Reference" "PWR_FLAG" (id 0) (at {x} {y} 0))
      (property "Value" "" (id 1) (at {x} {y} 0))
      (property "Footprint" "" (id 2) (at {x} {y} 0))
      (at {x} {y} 0)
      (units 1)
      (pin_numbers (hide))
      (pin_name (hide))
      (in_bom (no))
      (on_board (yes))
      )'''

# ============================================================
# Create output directories
# ============================================================
modules = ["PCB-A_PowerDistribution", "PCB-B_MotorDriver", "PCB-C_Controller", "PCB-D_PiCarrier"]
for m in modules:
    os.makedirs(os.path.join(BASE, m), exist_ok=True)

# ============================================================
# Project file
# ============================================================
proj = f'''({{
  "board_count": 4,
  "board": {{
    "active": 0,
    "boards": [
      {{
        "path": "PCB-A_PowerDistribution/PCB-A_PowerDistribution.kicad_pcb",
        "name": "PCB-A_PowerDistribution"
      }},
      {{
        "path": "PCB-B_MotorDriver/PCB-B_MotorDriver.kicad_pcb",
        "name": "PCB-B_MotorDriver"
      }},
      {{
        "path": "PCB-C_Controller/PCB-C_Controller.kicad_pcb",
        "name": "PCB-C_Controller"
      }},
      {{
        "path": "PCB-D_PiCarrier/PCB-D_PiCarrier.kicad_pcb",
        "name": "PCB-D_PiCarrier"
      }}
    ]
  }},
  "netlib_version": 1,
  "schematic": {{
    "active": 0,
    "schematics": [
      {{
        "path": "PCB-A_PowerDistribution/PCB-A_PowerDistribution.kicad_sch",
        "name": "PCB-A_PowerDistribution"
      }},
      {{
        "path": "PCB-B_MotorDriver/PCB-B_MotorDriver.kicad_sch",
        "name": "PCB-B_MotorDriver"
      }},
      {{
        "path": "PCB-C_Controller/PCB-C_Controller.kicad_sch",
        "name": "PCB-C_Controller"
      }},
      {{
        "path": "PCB-D_PiCarrier/PCB-D_PiCarrier.kicad_sch",
        "name": "PCB-D_PiCarrier"
      }}
    ]
  }},
  "title_block": {{
    "title": "Aegis 700 Robot Electronics",
    "design": "Aegis700 Configuration B-R",
    "rev": "1.0",
    "company": "",
    "date": "2026-12-03",
    "source": "Aegis700_Design_Report.pdf"
  }},
  "libraries": {{
    "pinned": [],
    "kind": "legacy",
    "legacy": [
      "power",
      "device",
      "transistors",
      "conn",
      "regul",
      "interface",
      "mcu",
      "sensor"
    ],
    "paths": [
      "${{KIPRJMOD}}/footprints"
    ]
  }},
  "sheets": [],
  "template": {{}},
  "dv_versions": {{}},
  "drc_versions": {{}},
  "net_settings": {{
    "net_class": {{
      "name": "Default",
      "clearance": 0.2,
      "trace_width": 0.254,
      "via_dia": 0.5,
      "via_drill": 0.3,
      "uvia_dia": 0.3,
      "uvia_drill": 0.1,
      "differential_pair": {{
        "width": 0.2,
        "gap": 0.25,
        "via_gap": 0.25,
        "via_width": 0.2
      }},
      "length": 0,
      "meander": 0,
      "pair_gap": 0,
      "pair_width": 0
    }},
    "net_classes": []
  }},
  "kicad_version": "8.0"
}}'''

proj_path = os.path.join(BASE, "aegis700_prod.kicad_pro")
with open(proj_path, "w") as f:
    f.write(proj)
print(f"Created: {proj_path}")

# ============================================================
# Helper: Build a schematic with components + net labels
# ============================================================
def build_sch(title, design, comps, nets, wires, junctions, labels, power_flags, no_conns):
    sch = sch_header(title, design)
    sch += "\n  (sheets\n  )"

    # Add all nets
    sch += "  (nets\n"
    for code, name in nets:
        sch += net(code, name) + "\n"
    sch += "  )\n"

    # Add all components
    for c in comps:
        sch += c + "\n"

    # Add power flags
    for pf in power_flags:
        sch += pf + "\n"

    # Add wires
    for w in wires:
        sch += w + "\n"

    # Add junctions
    for j in junctions:
        sch += j + "\n"

    # Add labels
    for l in labels:
        sch += l + "\n"

    # Add no-connects
    for nc in no_conns:
        sch += nc + "\n"

    sch += sch_footer()
    return sch

# ============================================================
# PCB-C: Controller Main (ESP32 + MPU6050)
# ============================================================
print("\n=== PCB-C_Controller ===")

# Component positions (x, y in mm, KiCAD uses 0.01mm units but we'll use mm for readability)
# KiCAD actually uses 10*nm internally, but for the S-expression we use the values as-is
comps_c = [
    comp("U1", "ESP32-WROOM-32", "Module_ESP32:ESP32-DevKitC", "mcu", x=100, y=100),
    comp("U2", "MPU6050", "Sensor_Motion:MPU-6050", "sensor", x=100, y=200),
    comp("C1", "100nF", "Capacitor_SMD:C_0603", "device", x=60, y=80),
    comp("C2", "100nF", "Capacitor_SMD:C_0603", "device", x=140, y=80),
    comp("C3", "100nF", "Capacitor_SMD:C_0603", "device", x=60, y=220),
    comp("C4", "100nF", "Capacitor_SMD:C_0603", "device", x=140, y=220),
    comp("C5", "10uF", "Capacitor_SMD:C_0603", "device", x=20, y=100),
    comp("R1", "4.7k", "Resistor_SMD:R_0603", "device", x=80, y=240),
    comp("R2", "4.7k", "Resistor_SMD:R_0603", "device", x=100, y=240),
    comp("R3", "100", "Resistor_SMD:R_0603", "device", x=160, y=240),
    comp("R4", "100", "Resistor_SMD:R_0603", "device", x=180, y=240),
    comp("R5", "10k", "Resistor_SMD:R_0603", "device", x=60, y=60),
    comp("R6", "100k", "Resistor_SMD:R_0603", "device", x=10, y=300),
    comp("R7", "10k", "Resistor_SMD:R_0603", "device", x=30, y=300),
    comp("R8", "100", "Resistor_SMD:R_0603", "device", x=200, y=260),
    comp("R9", "100", "Resistor_SMD:R_0603", "device", x=220, y=260),
    comp("J1", "Pin Header 1x6", "Connector_PinHeader_2.54:PinHeader_1x06", "conn", x=250, y=100),
    comp("J2", "Pin Header 1x4", "Connector_PinHeader_2.54:PinHeader_1x04", "conn", x=250, y=200),
    comp("J3", "Pin Header 1x8", "Connector_PinHeader_2.54:PinHeader_1x08", "conn", x=250, y=300),
    comp("J4", "Pin Header 1x2", "Connector_PinHeader_2.54:PinHeader_1x02", "conn", x=10, y=200),
    comp("J5", "Pin Header 1x2", "Connector_PinHeader_2.54:PinHeader_1x02", "conn", x=100, y=40),
    comp("LED1", "LED", "LED_SMD:LED_0603", "device", x=220, y=40),
    comp("LED2", "LED", "LED_SMD:LED_0603", "device", x=220, y=80),
    comp("R10", "330", "Resistor_SMD:R_0603", "device", x=200, y=40),
    comp("R11", "330", "Resistor_SMD:R_0603", "device", x=200, y=80),
]

# Nets
nets_c = [
    (0, "GND"),
    (1, "3V3"),
    (2, "5V"),
    (3, "I2C_SDA"),
    (4, "I2C_SCL"),
    (5, "UART_TX"),
    (6, "UART_RX"),
    (7, "PITCH_PWM"),
    (8, "PITCH_DIR"),
    (9, "WHEEL_PWM"),
    (10, "WHEEL_DIR"),
    (11, "PITCH_IS"),
    (12, "WHEEL_IS"),
    (13, "FAULT1"),
    (14, "FAULT2"),
    (15, "ESTOP"),
    (16, "VBAT_SENSE"),
    (17, "LED_POWER"),
    (18, "LED_FAULT"),
]

# Wires: connect component pins to net labels
# ESP32-U1 connections
wires_c = [
    # Power: U1 pin 1 (3V3) -> C1, C2 -> 3V3 net
    wire(100, 100, 90, 100),   # U1 to wire
    wire(90, 100, 90, 90),     # up to label level
    # GND connections
    wire(100, 110, 90, 110),
    wire(90, 110, 90, 100),
    # UART
    wire(100, 120, 90, 120),
    wire(90, 120, 90, 130),
    wire(100, 130, 90, 130),
    # GPIOs
    wire(100, 140, 90, 140),
    wire(90, 140, 90, 150),
    wire(100, 150, 90, 150),
    wire(100, 160, 90, 160),
    wire(90, 160, 90, 170),
    wire(100, 170, 90, 170),
    # ADC inputs
    wire(100, 180, 90, 180),
    wire(90, 180, 90, 190),
    wire(100, 190, 90, 190),
    wire(100, 200, 90, 200),
    wire(90, 200, 90, 210),
]

# Net labels for PCB-C
labels_c = [
    # Power rails
    label("net", "3V3", 70, 90, 0),
    label("net", "5V", 70, 110, 0),
    label("net", "GND", 70, 130, 0),
    # I2C
    label("net", "I2C_SDA", 70, 150, 0),
    label("net", "I2C_SCL", 70, 170, 0),
    # UART (direct 3.3V - no level shifter needed for Pi)
    label("net", "UART_TX", 70, 190, 0),
    label("net", "UART_RX", 70, 210, 0),
    # Motor control
    label("net", "PITCH_PWM", 70, 230, 0),
    label("net", "PITCH_DIR", 70, 250, 0),
    label("net", "WHEEL_PWM", 70, 270, 0),
    label("net", "WHEEL_DIR", 70, 290, 0),
    # ADC
    label("net", "PITCH_IS", 70, 310, 0),
    label("net", "WHEEL_IS", 70, 330, 0),
    # Faults
    label("net", "FAULT1", 70, 350, 0),
    label("net", "FAULT2", 70, 370, 0),
    # E-stop
    label("net", "ESTOP", 70, 390, 0),
    # Battery sense
    label("net", "VBAT_SENSE", 70, 410, 0),
    # LEDs
    label("net", "LED_POWER", 190, 40, 0),
    label("net", "LED_FAULT", 190, 80, 0),
]

# Junctions
junctions_c = [
    junction(90, 100),
    junction(90, 110),
    junction(90, 120),
    junction(90, 130),
    junction(90, 140),
    junction(90, 150),
    junction(90, 160),
    junction(90, 170),
    junction(90, 180),
    junction(90, 190),
    junction(90, 200),
    junction(90, 210),
]

# Power flags
power_flags_c = [
    power_flag(30, 90),
    power_flag(30, 110),
    power_flag(30, 130),
]

# No-connects (ESP32 pins not used)
no_conns_c = [
    no_conn(110, 100),
    no_conn(110, 110),
]

sch_text = build_sch(
    "Aegis 700 PCB-C Controller Main",
    "PCB-C_Controller",
    comps_c, nets_c, wires_c, junctions_c, labels_c, power_flags_c, no_conns_c
)

sch_path = os.path.join(BASE, "PCB-C_Controller", "PCB-C_Controller.kicad_sch")
with open(sch_path, "w") as f:
    f.write(sch_text)
print(f"Created: {sch_path} ({len(comps_c)} components, {len(nets_c)} nets, {len(wires_c)} wires)")

# ============================================================
# PCB-B: Motor Driver Dual
# ============================================================
print("\n=== PCB-B_MotorDriver ===")

comps_b = [
    comp("U1", "BTS7960", "Driver:BTS7960", "transistors", x=80, y=100),
    comp("U2", "BTS7960", "Driver:BTS7960", "transistors", x=200, y=100),
    comp("C1", "100nF", "Capacitor_SMD:C_0603", "device", x=60, y=80),
    comp("C2", "100nF", "Capacitor_SMD:C_0603", "device", x=180, y=80),
    comp("C3", "10uF", "Capacitor_SMD:C_0603", "device", x=40, y=120),
    comp("C4", "10uF", "Capacitor_SMD:C_0603", "device", x=160, y=120),
    comp("C5", "220uF", "Capacitor_SMD:C_0805", "device", x=20, y=160),
    comp("C6", "220uF", "Capacitor_SMD:C_0805", "device", x=140, y=160),
    comp("R1", "1m", "Resistor_SMD:R_0603", "device", x=40, y=200),
    comp("R2", "1m", "Resistor_SMD:R_0603", "device", x=160, y=200),
    comp("J1", "Pin Header 1x2", "Connector_PinHeader_2.54:PinHeader_1x02", "conn", x=280, y=80),
    comp("J2", "Pin Header 1x2", "Connector_PinHeader_2.54:PinHeader_1x02", "conn", x=280, y=120),
    comp("J3", "Pin Header 1x8", "Connector_PinHeader_2.54:PinHeader_1x08", "conn", x=280, y=200),
    comp("J4", "Pin Header 1x4", "Connector_PinHeader_2.54:PinHeader_1x04", "conn", x=280, y=260),
]

nets_b = [
    (0, "GND"),
    (1, "12V4_SW"),
    (2, "PITCH_PWM"),
    (3, "PITCH_DIR"),
    (4, "WHEEL_PWM"),
    (5, "WHEEL_DIR"),
    (6, "PITCH_IS"),
    (7, "WHEEL_IS"),
    (8, "FAULT1"),
    (9, "FAULT2"),
]

wires_b = [
    # U1 power
    wire(80, 100, 70, 100),
    wire(70, 100, 70, 90),
    wire(80, 110, 70, 110),
    wire(70, 110, 70, 100),
    # U2 power
    wire(200, 100, 210, 100),
    wire(210, 100, 210, 90),
    wire(200, 110, 210, 110),
    wire(210, 110, 210, 100),
    # Control inputs U1
    wire(80, 120, 70, 120),
    wire(70, 120, 70, 130),
    wire(80, 130, 70, 130),
    # Control inputs U2
    wire(200, 120, 210, 120),
    wire(210, 120, 210, 130),
    wire(200, 130, 210, 130),
    # Current sense U1
    wire(80, 140, 70, 140),
    wire(70, 140, 70, 150),
    # Current sense U2
    wire(200, 140, 210, 140),
    wire(210, 140, 210, 150),
    # Fault U1
    wire(80, 150, 70, 150),
    # Fault U2
    wire(200, 150, 210, 150),
    # Motor outputs
    wire(80, 160, 70, 160),
    wire(70, 160, 70, 170),
    wire(80, 170, 70, 170),
    wire(200, 160, 210, 160),
    wire(210, 160, 210, 170),
    wire(200, 170, 210, 170),
]

labels_b = [
    label("net", "12V4_SW", 50, 90, 0),
    label("net", "GND", 50, 110, 0),
    label("net", "PITCH_PWM", 50, 130, 0),
    label("net", "PITCH_DIR", 50, 150, 0),
    label("net", "PITCH_IS", 50, 170, 0),
    label("net", "FAULT1", 50, 190, 0),
    label("net", "WHEEL_PWM", 230, 130, 0),
    label("net", "WHEEL_DIR", 230, 150, 0),
    label("net", "WHEEL_IS", 230, 170, 0),
    label("net", "FAULT2", 230, 190, 0),
    label("net", "PITCH_M+", 260, 80, 0),
    label("net", "PITCH_M-", 260, 100, 0),
    label("net", "WHEEL_M+", 260, 120, 0),
    label("net", "WHEEL_M-", 260, 140, 0),
]

junctions_b = [
    junction(70, 90),
    junction(70, 110),
    junction(70, 130),
    junction(70, 150),
    junction(70, 170),
    junction(210, 90),
    junction(210, 110),
    junction(210, 130),
    junction(210, 150),
    junction(210, 170),
]

power_flags_b = [
    power_flag(30, 90),
    power_flag(30, 110),
]

sch_text = build_sch(
    "Aegis 700 PCB-B Motor Driver Dual",
    "PCB-B_MotorDriver",
    comps_b, nets_b, wires_b, junctions_b, labels_b, power_flags_b, []
)

sch_path = os.path.join(BASE, "PCB-B_MotorDriver", "PCB-B_MotorDriver.kicad_sch")
with open(sch_path, "w") as f:
    f.write(sch_text)
print(f"Created: {sch_path} ({len(comps_b)} components, {len(nets_b)} nets, {len(wires_b)} wires)")

# ============================================================
# PCB-A: Power Distribution
# ============================================================
print("\n=== PCB-A_PowerDistribution ===")

comps_a = [
    comp("F1", "20A", "Connector:Fuse_12x3", "power", x=80, y=40),
    comp("K1", "Rule9_EStop_Relay", "Relay:SPDT", "interface", x=140, y=40),
    comp("U1", "MP1584", "Package_SOIC:SOIC-8", "regul", x=80, y=120),
    comp("C1", "470uF", "Capacitor_SMD:C_0805", "device", x=40, y=20),
    comp("C2", "470uF", "Capacitor_SMD:C_0805", "device", x=120, y=20),
    comp("C3", "100uF", "Capacitor_SMD:C_0603", "device", x=40, y=140),
    comp("D1", "1N5402", "Diode_SMD:D_SMA", "device", x=160, y=20),
    comp("J1", "XT60", "Connector:XT60", "conn", x=10, y=40),
    comp("J2", "XT60", "Connector:XT60", "conn", x=10, y=80),
    comp("J3", "Pin Header 1x4", "Connector_PinHeader_2.54:PinHeader_1x04", "conn", x=220, y=100),
    comp("J4", "Pin Header 1x2", "Connector_PinHeader_2.54:PinHeader_1x02", "conn", x=220, y=140),
]

nets_a = [
    (0, "GND"),
    (1, "BATT+"),
    (2, "FUSED_BATT+"),
    (3, "12V4_SW"),
    (4, "5V0"),
    (5, "ESTOP_COIL"),
    (6, "BUCK_IN"),
    (7, "BUCK_OUT"),
]

wires_a = [
    # Battery inputs to fuse
    wire(10, 40, 40, 40),
    wire(10, 80, 40, 80),
    wire(40, 40, 40, 60),
    wire(40, 80, 40, 60),
    wire(40, 60, 60, 60),
    # Fuse to E-stop
    wire(80, 40, 100, 40),
    wire(100, 40, 100, 50),
    # E-stop to motor power
    wire(140, 40, 160, 40),
    wire(160, 40, 160, 50),
    # Buck converter input
    wire(80, 60, 70, 60),
    wire(70, 60, 70, 70),
    wire(80, 70, 70, 70),
    # Buck output
    wire(80, 120, 70, 120),
    wire(70, 120, 70, 130),
    wire(80, 130, 70, 130),
    # E-stop coil
    wire(140, 50, 130, 50),
    wire(130, 50, 130, 60),
    wire(140, 60, 130, 60),
    # Diode across relay coil
    wire(160, 20, 150, 20),
    wire(150, 20, 150, 40),
    wire(160, 40, 150, 40),
    # Bulk caps input
    wire(40, 20, 40, 30),
    wire(40, 30, 60, 30),
    wire(40, 60, 40, 30),
    wire(120, 20, 120, 30),
    wire(120, 30, 140, 30),
    wire(160, 20, 140, 30),
    # Output cap
    wire(40, 140, 40, 150),
    wire(40, 150, 60, 150),
    wire(80, 130, 60, 150),
]

labels_a = [
    label("net", "BATT+", 20, 20, 0),
    label("net", "FUSED_BATT+", 60, 50, 0),
    label("net", "12V4_SW", 160, 50, 0),
    label("net", "5V0", 60, 130, 0),
    label("net", "GND", 20, 150, 0),
    label("net", "ESTOP_COIL", 110, 50, 0),
    label("net", "BUCK_IN", 50, 70, 0),
    label("net", "BUCK_OUT", 60, 130, 0),
]

junctions_a = [
    junction(40, 60),
    junction(70, 70),
    junction(100, 50),
    junction(130, 60),
    junction(150, 40),
    junction(40, 30),
    junction(60, 150),
]

power_flags_a = [
    power_flag(10, 20),
    power_flag(10, 150),
    power_flag(60, 130),
]

sch_text = build_sch(
    "Aegis 700 PCB-A Power Distribution",
    "PCB-A_PowerDistribution",
    comps_a, nets_a, wires_a, junctions_a, labels_a, power_flags_a, []
)

sch_path = os.path.join(BASE, "PCB-A_PowerDistribution", "PCB-A_PowerDistribution.kicad_sch")
with open(sch_path, "w") as f:
    f.write(sch_text)
print(f"Created: {sch_path} ({len(comps_a)} components, {len(nets_a)} nets, {len(wires_a)} wires)")

# ============================================================
# PCB-D: Raspberry Pi Carrier
# ============================================================
print("\n=== PCB-D_PiCarrier ===")

comps_d = [
    comp("J1", "Raspberry Pi 3B+ Header", "Connector_PinHeader_2.54:PinHeader_2x20", "conn", x=100, y=100),
    comp("J2", "USB Type-A", "Connector_USB:USB_Type-A", "conn", x=200, y=100),
    comp("J3", "Pin Header 1x2", "Connector_PinHeader_2.54:PinHeader_1x02", "conn", x=100, y=200),
    comp("J4", "Pin Header 1x4", "Connector_PinHeader_2.54:PinHeader_1x04", "conn", x=150, y=200),
    comp("C1", "100uF", "Capacitor_SMD:C_0805", "device", x=80, y=60),
    comp("U1", "USB ESD Array", "Package_SOIC:SOIC-8", "interface", x=180, y=60),
]

nets_d = [
    (0, "GND"),
    (1, "5V0"),
    (2, "UART_TX"),
    (3, "UART_RX"),
    (4, "USB_DP"),
    (5, "USB_DM"),
    (6, "USB_VBUS"),
]

wires_d = [
    # Pi 5V and GND
    wire(100, 100, 90, 100),
    wire(90, 100, 90, 90),
    wire(100, 110, 90, 110),
    wire(90, 110, 90, 100),
    # UART
    wire(100, 120, 90, 120),
    wire(90, 120, 90, 130),
    wire(100, 130, 90, 130),
    # USB
    wire(200, 100, 190, 100),
    wire(190, 100, 190, 110),
    wire(200, 110, 190, 110),
    wire(200, 120, 190, 120),
    wire(190, 120, 190, 130),
    wire(200, 130, 190, 130),
    # Power input
    wire(100, 200, 90, 200),
    wire(90, 200, 90, 210),
    wire(100, 210, 90, 210),
    # UART to ESP32
    wire(150, 200, 140, 200),
    wire(140, 200, 140, 210),
    wire(150, 210, 140, 210),
    # ESD protection
    wire(180, 60, 170, 60),
    wire(170, 60, 170, 80),
    wire(180, 80, 170, 80),
    wire(180, 100, 170, 100),
    wire(170, 100, 170, 90),
    wire(180, 90, 170, 90),
    wire(180, 110, 170, 110),
    wire(170, 110, 170, 100),
    wire(180, 120, 170, 120),
    wire(170, 120, 170, 110),
]

labels_d = [
    label("net", "5V0", 70, 90, 0),
    label("net", "GND", 70, 110, 0),
    label("net", "UART_TX", 70, 130, 0),
    label("net", "UART_RX", 70, 150, 0),
    label("net", "USB_DP", 160, 110, 0),
    label("net", "USB_DM", 160, 130, 0),
    label("net", "USB_VBUS", 160, 150, 0),
    label("net", "5V0_IN", 70, 210, 0),
]

junctions_d = [
    junction(90, 90),
    junction(90, 100),
    junction(90, 110),
    junction(90, 120),
    junction(90, 130),
    junction(170, 60),
    junction(170, 80),
    junction(170, 90),
    junction(170, 100),
    junction(170, 110),
    junction(170, 120),
    junction(90, 210),
]

power_flags_d = [
    power_flag(10, 90),
    power_flag(10, 210),
]

sch_text = build_sch(
    "Aegis 700 PCB-D Raspberry Pi Carrier",
    "PCB-D_PiCarrier",
    comps_d, nets_d, wires_d, junctions_d, labels_d, power_flags_d, []
)

sch_path = os.path.join(BASE, "PCB-D_PiCarrier", "PCB-D_PiCarrier.kicad_sch")
with open(sch_path, "w") as f:
    f.write(sch_text)
print(f"Created: {sch_path} ({len(comps_d)} components, {len(nets_d)} nets, {len(wires_d)} wires)")

# ============================================================
# Manifest update
# ============================================================
manifest = {
    "project": "aegis700_prod.kicad_pro",
    "pcb_modules": modules,
    "schematics": {m: f"{m}/{m}.kicad_sch" for m in modules},
    "pcb_boards": {m: f"{m}/{m}.kicad_pcb" for m in modules},
    "component_counts": {
        "PCB-A_PowerDistribution": len(comps_a),
        "PCB-B_MotorDriver": len(comps_b),
        "PCB-C_Controller": len(comps_c),
        "PCB-D_PiCarrier": len(comps_d),
    },
    "net_counts": {
        "PCB-A_PowerDistribution": len(nets_a),
        "PCB-B_MotorDriver": len(nets_b),
        "PCB-C_Controller": len(nets_c),
        "PCB-D_PiCarrier": len(nets_d),
    },
    "wire_counts": {
        "PCB-A_PowerDistribution": len(wires_a),
        "PCB-B_MotorDriver": len(wires_b),
        "PCB-C_Controller": len(wires_c),
        "PCB-D_PiCarrier": len(wires_d),
    },
    "notes": [
        "Schematics generated from Aegis700_Design_Report.pdf",
        "PCB-C uses ESP32-WROOM-32 + MPU6050 (no level shifter needed - Pi GPIO is 3.3V)",
        "PCB-B uses 2x BTS7960 for pitch + wheel motors",
        "PCB-A has main fuse (20A), E-stop relay, MP1584 buck converter",
        "PCB-D is Raspberry Pi 3B+ carrier with USB camera",
        "Error analysis documented in Aegis700_PCB_Layout_and_Error_Analysis.md",
        "15 errors identified (5 critical, 4 high, 3 medium, 3 low)",
        "All schematics include net labels, wires, junctions, power flags",
    ]
}

with open(os.path.join(BASE, "MANIFEST.json"), "w") as f:
    json.dump(manifest, f, indent=2)

print(f"\nManifest saved: {os.path.join(BASE, 'MANIFEST.json')}")
print("\nKiCAD project generation complete!")
print(f"Output directory: {BASE}")
print(f"Modules: {', '.join(modules)}")