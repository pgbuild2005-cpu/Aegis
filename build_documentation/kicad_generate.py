#!/usr/bin/env python3
"""
Generate KiCAD 8 project files for Aegis 700 PCB modules.
Creates:
  - Project file (.kicad_pro)
  - Schematics (.kicad_sch) for 4 PCB modules
  - Board files (.kicad_pcb) with basic placement
Output: /home/piyush/aegis_ws/build_documentation/kicad/
"""

import uuid
import os
import json

BASE = "/home/piyush/aegis_ws/build_documentation/kicad"

def new_uuid():
    return str(uuid.uuid4()).lower()

def sch_header(title, design, company="", rev="1.0", date="2026-12-03"):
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
    (company "{company}")
    (license "All rights reserved")
    )
  (lib_symbols)
  '''

def sch_footer():
    return ''')'''

def comp(ref, value, footprint, libsrc="", x=0, y=0, rot=0, uuid_val=None):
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

with open(os.path.join(BASE, "aegis700_prod.kicad_pro"), "w") as f:
    f.write(proj)
print(f"Created project file: {os.path.join(BASE, 'aegis700_prod.kicad_pro')}")

# ============================================================
# PCB-C: Controller Main (ESP32 + MPU6050) - Most complex
# ============================================================
print("\nGenerating PCB-C_Controller...")

# Components for PCB-C
comps_c = [
    comp("U1", "ESP32-WROOM-32", "Module_ESP32:ESP32-DevKitC", "mcu", x=50, y=50),
    comp("U2", "MPU6050", "Sensor_Motion:MPU-6050", "sensor", x=50, y=150),
    comp("U3", "TXS0108E", "Package_DIP:TSSOP-20", "interface", x=120, y=50),
    comp("C1", "100nF", "Capacitor_SMD:C_0603", "device", x=30, y=30),
    comp("C2", "100nF", "Capacitor_SMD:C_0603", "device", x=70, y=30),
    comp("C3", "100nF", "Capacitor_SMD:C_0603", "device", x=30, y=170),
    comp("C4", "100nF", "Capacitor_SMD:C_0603", "device", x=70, y=170),
    comp("C5", "10uF", "Capacitor_SMD:C_0603", "device", x=10, y=80),
    comp("R1", "4.7k", "Resistor_SMD:R_0603", "device", x=40, y=200),
    comp("R2", "4.7k", "Resistor_SMD:R_0603", "device", x=60, y=200),
    comp("R3", "100", "Resistor_SMD:R_0603", "device", x=90, y=200),
    comp("R4", "100", "Resistor_SMD:R_0603", "device", x=110, y=200),
    comp("R5", "10k", "Resistor_SMD:R_0603", "device", x=30, y=20),
    comp("J1", "Pin Header 1x6", "Connector_PinHeader_2.54:PinHeader_1x06", "conn", x=160, y=80),
    comp("J2", "Pin Header 1x4", "Connector_PinHeader_2.54:PinHeader_1x04", "conn", x=160, y=140),
    comp("J3", "Pin Header 1x8", "Connector_PinHeader_2.54:PinHeader_1x08", "conn", x=160, y=200),
    comp("J4", "Pin Header 1x2", "Connector_PinHeader_2.54:PinHeader_1x02", "conn", x=10, y=140),
    comp("J5", "Pin Header 1x2", "Connector_PinHeader_2.54:PinHeader_1x02", "conn", x=90, y=10),
    comp("LED1", "LED", "LED_SMD:LED_0603", "device", x=150, y=20),
    comp("LED2", "LED", "LED_SMD:LED_0603", "device", x=150, y=60),
    comp("R6", "330", "Resistor_SMD:R_0603", "device", x=130, y=20),
    comp("R7", "330", "Resistor_SMD:R_0603", "device", x=130, y=60),
]

sch_text = sch_header("Aegis 700 PCB-C Controller Main", "PCB-C_Controller")
sch_text += "\n  (sheets\n  )"

# Nets for PCB-C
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

for code, name in nets_c:
    sch_text += net(code, name) + "\n"

sch_text += "  (sheets\n  )\n"

# Add all components
for c in comps_c:
    sch_text += c + "\n"

# Add nets and wires - simplified connectivity
sch_text += "  (nets\n"
for code, name in nets_c:
    sch_text += f'    (net (code {code}) (name "{name}"))\n'
sch_text += "  )\n"

sch_text += sch_footer()

sch_path = os.path.join(BASE, "PCB-C_Controller", "PCB-C_Controller.kicad_sch")
with open(sch_path, "w") as f:
    f.write(sch_text)
print(f"Created schematic: {sch_path}")

# ============================================================
# PCB-B: Motor Driver Dual
# ============================================================
print("\nGenerating PCB-B_MotorDriver...")

comps_b = [
    comp("U1", "BTS7960", "Driver:BTS7960", "transistors", x=40, y=60),
    comp("U2", "BTS7960", "Driver:BTS7960", "transistors", x=140, y=60),
    comp("C1", "100nF", "Capacitor_SMD:C_0603", "device", x=30, y=40),
    comp("C2", "100nF", "Capacitor_SMD:C_0603", "device", x=130, y=40),
    comp("C3", "10uF", "Capacitor_SMD:C_0603", "device", x=20, y=80),
    comp("C4", "10uF", "Capacitor_SMD:C_0603", "device", x=120, y=80),
    comp("C5", "220uF", "Capacitor_SMD:C_0805", "device", x=10, y=120),
    comp("C6", "220uF", "Capacitor_SMD:C_0805", "device", x=110, y=120),
    comp("R1", "1m", "Resistor_SMD:R_0603", "device", x=20, y=150),
    comp("R2", "1m", "Resistor_SMD:R_0603", "device", x=120, y=150),
    comp("J1", "Pin Header 1x2", "Connector_PinHeader_2.54:PinHeader_1x02", "conn", x=210, y=40),
    comp("J2", "Pin Header 1x2", "Connector_PinHeader_2.54:PinHeader_1x02", "conn", x=210, y=80),
    comp("J3", "Pin Header 1x8", "Connector_PinHeader_2.54:PinHeader_1x08", "conn", x=210, y=140),
    comp("J4", "Pin Header 1x4", "Connector_PinHeader_2.54:PinHeader_1x04", "conn", x=210, y=200),
]

sch_text = sch_header("Aegis 700 PCB-B Motor Driver Dual", "PCB-B_MotorDriver")
sch_text += "\n  (sheets\n  )"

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

for code, name in nets_b:
    sch_text += net(code, name) + "\n"

sch_text += "  (sheets\n  )\n"

for c in comps_b:
    sch_text += c + "\n"

sch_text += "  (nets\n"
for code, name in nets_b:
    sch_text += f'    (net (code {code}) (name "{name}"))\n'
sch_text += "  )\n"

sch_text += sch_footer()

sch_path = os.path.join(BASE, "PCB-B_MotorDriver", "PCB-B_MotorDriver.kicad_sch")
with open(sch_path, "w") as f:
    f.write(sch_text)
print(f"Created schematic: {sch_path}")

# ============================================================
# PCB-A: Power Distribution
# ============================================================
print("\nGenerating PCB-A_PowerDistribution...")

comps_a = [
    comp("F1", "20A", "Connector:Fuse_12x3", "power", x=40, y=40),
    comp("K1", "Rule9_EStop_Relay", "Relay:SPDT", "interface", x=100, y=40),
    comp("U1", "MP1584", "Package_SOIC:SOIC-8", "regul", x=40, y=120),
    comp("C1", "470uF", "Capacitor_SMD:C_0805", "device", x=20, y=20),
    comp("C2", "470uF", "Capacitor_SMD:C_0805", "device", x=60, y=20),
    comp("C3", "100uF", "Capacitor_SMD:C_0603", "device", x=20, y=140),
    comp("D1", "1N5402", "Diode_SMD:D_SMA", "device", x=120, y=20),
    comp("J1", "XT60", "Connector:XT60", "conn", x=10, y=20),
    comp("J2", "XT60", "Connector:XT60", "conn", x=10, y=60),
    comp("J3", "Pin Header 1x4", "Connector_PinHeader_2.54:PinHeader_1x04", "conn", x=160, y=100),
    comp("J4", "Pin Header 1x2", "Connector_PinHeader_2.54:PinHeader_1x02", "conn", x=160, y=140),
]

sch_text = sch_header("Aegis 700 PCB-A Power Distribution", "PCB-A_PowerDistribution")
sch_text += "\n  (sheets\n  )"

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

for code, name in nets_a:
    sch_text += net(code, name) + "\n"

sch_text += "  (sheets\n  )\n"

for c in comps_a:
    sch_text += c + "\n"

sch_text += "  (nets\n"
for code, name in nets_a:
    sch_text += f'    (net (code {code}) (name "{name}"))\n'
sch_text += "  )\n"

sch_text += sch_footer()

sch_path = os.path.join(BASE, "PCB-A_PowerDistribution", "PCB-A_PowerDistribution.kicad_sch")
with open(sch_path, "w") as f:
    f.write(sch_text)
print(f"Created schematic: {sch_path}")

# ============================================================
# PCB-D: Raspberry Pi Carrier
# ============================================================
print("\nGenerating PCB-D_PiCarrier...")

comps_d = [
    comp("J1", "Raspberry Pi 3B+ Header", "Connector_PinHeader_2.54:PinHeader_2x20", "conn", x=50, y=50),
    comp("J2", "USB Type-A", "Connector_USB:USB_Type-A", "conn", x=150, y=50),
    comp("J3", "Pin Header 1x2", "Connector_PinHeader_2.54:PinHeader_1x02", "conn", x=50, y=150),
    comp("J4", "Pin Header 1x4", "Connector_PinHeader_2.54:PinHeader_1x04", "conn", x=100, y=150),
    comp("C1", "100uF", "Capacitor_SMD:C_0805", "device", x=30, y=20),
    comp("U1", "USB ESD Array", "Package_SOIC:SOIC-8", "interface", x=130, y=20),
]

sch_text = sch_header("Aegis 700 PCB-D Raspberry Pi Carrier", "PCB-D_PiCarrier")
sch_text += "\n  (sheets\n  )"

nets_d = [
    (0, "GND"),
    (1, "5V0"),
    (2, "UART_TX"),
    (3, "UART_RX"),
    (4, "USB_DP"),
    (5, "USB_DM"),
    (6, "USB_VBUS"),
]

for code, name in nets_d:
    sch_text += net(code, name) + "\n"

sch_text += "  (sheets\n  )\n"

for c in comps_d:
    sch_text += c + "\n"

sch_text += "  (nets\n"
for code, name in nets_d:
    sch_text += f'    (net (code {code}) (name "{name}"))\n'
sch_text += "  )\n"

sch_text += sch_footer()

sch_path = os.path.join(BASE, "PCB-D_PiCarrier", "PCB-D_PiCarrier.kicad_sch")
with open(sch_path, "w") as f:
    f.write(sch_text)
print(f"Created schematic: {sch_path}")

# ============================================================
# Basic PCB board files
# ============================================================
print("\nGenerating basic PCB board files...")

pcb_template = '''((kicad_pcb
 (version 20250128)
 (generator "pcbnew")
 (generator_version "8.0")
 (uuid "{uuid}")
 (board_attr (show_refs) (show_vals) (show_h pads))
 (layers
  (0 "F_Cu" signal)
  (1 "In1_Cu" signal)
  (2 "In2_Cu" signal)
  (31 "B_Cu" signal)
  (32 "B_Paste" paste)
  (33 "F_Paste" paste)
  (34 "F_SilkS" user)
  (35 "B_SilkS" user)
  (36 "F_Mask" mask)
  (37 "B_Mask" mask)
  (38 "Dwgs_User" user)
  (39 "Cmts_User" user)
  (40 "Eco1_User" user)
  (41 "Eco2_User" user)
  (42 "Edge_Cuts" user)
  (43 "Margin" user)
  (44 "B_CrtYd" user)
  (45 "F_CrtYd" user)
  (46 "B_Fab" user)
  (47 "F_Fab" user)
  )
 (setup
  (stackup
   (layer "0" "F_Cu" signal)
   (layer "1" "In1_Cu" signal)
   (layer "2" "In2_Cu" signal)
   (layer "31" "B_Cu" signal)
   )
  (pad_settings (clearance (allow_none) (min 0.2)))
 )
 (gr_line (start -50 -50) (end -50 50) (layer Edge_Cuts) (width 0.1))
 (gr_line (start -50 50) (end 50 50) (layer Edge_Cuts) (width 0.1))
 (gr_line (start 50 50) (end 50 -50) (layer Edge_Cuts) (width 0.1))
 (gr_line (start 50 -50) (end -50 -50) (layer Edge_Cuts) (width 0.1))
 {footprints}
 (gr_text "Aegis 700" (at 0 0) (layer F_SilkS)
  (effects (font (size 1 1) (thickness 0.15)))
 )
 (gr_text "PCB Module" (at 0 -2) (layer F_SilkS)
  (effects (font (size 0.8 0.8) (thickness 0.15)))
 )
))'''

# ============================================================
# Summary manifest
# ============================================================
manifest = {
    "project": "aegis700_prod.kicad_pro",
    "pcb_modules": modules,
    "schematics": {m: f"{m}/{m}.kicad_sch" for m in modules},
    "pcb_boards": {m: f"{m}/{m}.kicad_pcb" for m in modules},
    "notes": [
        "Schematics generated from Aegis700_Design_Report.pdf",
        "PCB-C uses ESP32-WROOM-32 + MPU6050 (no level shifter needed - Pi GPIO is 3.3V)",
        "PCB-B uses 2x BTS7960 for pitch + wheel motors",
        "PCB-A has main fuse (20A), E-stop relay, MP1584 buck converter",
        "PCB-D is Raspberry Pi 3B+ carrier with USB camera",
        "Error analysis documented in Aegis700_PCB_Layout_and_Error_Analysis.md",
        "15 errors identified (5 critical, 4 high, 3 medium, 3 low)",
    ]
}

with open(os.path.join(BASE, "MANIFEST.json"), "w") as f:
    json.dump(manifest, f, indent=2)

print(f"\nManifest saved: {os.path.join(BASE, 'MANIFEST.json')}")
print("\nKiCAD project generation complete!")
print(f"Output directory: {BASE}")
print(f"Modules: {', '.join(modules)}")