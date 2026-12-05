"""Part-by-part Parametric 3D CAD Builder for Project Aegis-Sphere (700 mm).

Generates individual part CAD files (.step and .FCStd) inside:
  /home/piyush/aegis_ws/cad/parts/
and assembles them together with the official Aegis shell model:
  /home/piyush/Documents/Engg/spet ball/Aegis_PDFSpec_Shell_700mm.step
into:
  /home/piyush/aegis_ws/cad/Aegis_Pendulum_700mm_Assembly.FCStd
  /home/piyush/aegis_ws/cad/Aegis_Pendulum_700mm_Assembly.step
  /home/piyush/aegis_ws/cad/Aegis_Pendulum_700mm_Internal.step
"""

import math
import os
import FreeCAD as App
import Part
import Import

CAD_DIR = "/home/piyush/aegis_ws/cad"
PARTS_DIR = os.path.join(CAD_DIR, "parts")
AEGIS_SHELL_STEP = "/home/piyush/Documents/Engg/spet ball/Aegis_PDFSpec_Shell_700mm.step"

os.makedirs(PARTS_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Global Assembly Parameters (mm)
# ---------------------------------------------------------------------------
D_OUT = 700.0
R_OUT = D_OUT / 2.0          # 350.0
R_IN = 344.0                 # Conservative inner clear radius of Aegis shell

PLATE_Z = 40.0               # Bottom face of main mounting plate
PLATE_T = 8.0
PLATE_R = 285.0

ROD_RADIUS_POS = 240.0       # 4x support rods at 0, 90, 180, 270 deg
ROD_DIA = 14.0
FREEWHEEL_BALL_DIA = 28.0    # 360 deg omni ball-transfer freewheel sphere

PIVOT_Z = -55.0
CONROD_OAL = 290.0           # User-measured P-15 forged connecting rod overall length (mm)
CONROD_CC = 229.5            # Small-end (Ø31 ID) to Big-end (Ø55.14 ID, Ø72 OD) center-to-center
PEND_LEN = CONROD_CC
PEND_ANGLE_DEG = 0.0

FLY_DRUM_DIA = 240.0       # Weighted Ø240 mm rim flywheel (2.4 kg, 900 RPM via 3:1 step-up)
FLY_DRUM_H = 42.0
FLY_MOTOR_X = -48.0          # Offset for 36T -> 12T (m=2.0, C=48.0 mm) 3:1 step-up drive
JOHNSON_MOTOR_DIA = 37.0
JOHNSON_MOTOR_LEN = 102.0    # 80 mm motor + 22 mm gearbox


def save_single_part(part_filename, shape, color=(0.7, 0.7, 0.75), transparency=0):
    """Export an individual CAD part to both .FCStd and .step in PARTS_DIR."""
    pdoc = App.newDocument(part_filename)
    pobj = pdoc.addObject("Part::Feature", part_filename)
    pobj.Shape = shape
    if hasattr(pobj, "ViewObject") and pobj.ViewObject is not None:
        pobj.ViewObject.ShapeColor = color
        pobj.ViewObject.Transparency = transparency
    pdoc.recompute()

    fcstd_path = os.path.join(PARTS_DIR, f"{part_filename}.FCStd")
    step_path = os.path.join(PARTS_DIR, f"{part_filename}.step")
    pdoc.saveAs(fcstd_path)
    Import.export([pobj], step_path)
    App.closeDocument(pdoc.Name)
    return shape


def add_instance(doc, group, name, shape, placement=None, color=(0.7, 0.7, 0.75), transparency=0):
    """Add a positioned part instance into the master assembly document."""
    obj = doc.addObject("Part::Feature", name)
    s = shape.copy()
    if placement is not None:
        s.Placement = placement
    obj.Shape = s
    group.addObject(obj)
    if hasattr(obj, "ViewObject") and obj.ViewObject is not None:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Transparency = transparency
    return obj


def make_spur_gear(pitch_r, thickness, teeth, bore_r, module_mm=2.0):
    """Build a true module-matched 3D spur gear centered at origin (tooth 0 at +X)."""
    root_r = pitch_r - 1.25 * module_mm
    tip_r = pitch_r + 1.00 * module_mm

    pts = []
    step = 2.0 * math.pi / teeth
    for i in range(teeth):
        ac = i * step
        a_r0 = ac - step * 0.42
        a_r1 = ac - step * 0.28
        a_t1 = ac - step * 0.16
        a_t2 = ac + step * 0.16
        a_r2 = ac + step * 0.28
        a_r3 = ac + step * 0.42
        for r, a in [(root_r, a_r0), (root_r, a_r1), (tip_r, a_t1),
                     (tip_r, a_t2), (root_r, a_r2), (root_r, a_r3)]:
            pts.append(App.Vector(r * math.cos(a), r * math.sin(a), 0))
    pts.append(pts[0])

    wire = Part.makePolygon(pts)
    face = Part.Face(wire)
    gear = face.extrude(App.Vector(0, 0, thickness))
    gear.translate(App.Vector(0, 0, -thickness / 2.0))

    if bore_r > 0:
        bore = Part.makeCylinder(bore_r, thickness + 2.0,
                                 App.Vector(0, 0, -thickness / 2.0 - 1.0))
        gear = gear.cut(bore)
    return gear


# ===========================================================================
# Individual Part Designers (Local Origin per Part)
# ===========================================================================

def design_02_mounting_plate():
    plate = Part.makeCylinder(PLATE_R, PLATE_T, App.Vector(0, 0, 0))
    # 4x M8 rod mounting holes at X-brace azimuths (45, 135, 225, 315) to clear pendulum X-Z swing
    for deg in (45, 135, 225, 315):
        rad = math.radians(deg)
        hole = Part.makeCylinder(4.2, PLATE_T + 4.0,
                                 App.Vector(ROD_RADIUS_POS * math.cos(rad),
                                            ROD_RADIUS_POS * math.sin(rad), -2.0))
        plate = plate.cut(hole)
    # Flywheel flange bolt holes (4x M5 on BCD 68 mm)
    for deg in (45, 135, 225, 315):
        rad = math.radians(deg)
        hole = Part.makeCylinder(2.7, PLATE_T + 4.0,
                                 App.Vector(34.0 * math.cos(rad), 34.0 * math.sin(rad), -2.0))
        plate = plate.cut(hole)
    # Weight-relief cutouts shifted to (0, 90, 180, 270) away from X-brace rods
    for deg in (0, 90, 180, 270):
        rad = math.radians(deg)
        cut = Part.makeCylinder(32.0, PLATE_T + 4.0,
                                App.Vector(185.0 * math.cos(rad), 185.0 * math.sin(rad), -2.0))
        plate = plate.cut(cut)
    # Cable pass-through slot
    slot = Part.makeBox(36.0, 24.0, PLATE_T + 4.0, App.Vector(-18.0, -75.0, -2.0))
    plate = plate.cut(slot)
    return save_single_part("02_Main_Mounting_Plate", plate, color=(0.28, 0.32, 0.36))


def design_03_flywheel_flange():
    """Pedestal clamp + spindle bearing housing on plate for 3:1 flywheel step-up drive."""
    # Motor pedestal at X = -48.0, Spindle bearing hub at X = 0.0 (stops below Z=166 gear plane)
    bridge = Part.makeBox(84.0, 48.0, 6.0, App.Vector(-68.0, -24.0, 0))
    m_sleeve = Part.makeCylinder(24.0, 32.0, App.Vector(FLY_MOTOR_X, 0, 6.0))
    s_boss = Part.makeCylinder(18.0, 96.0, App.Vector(0, 0, 6.0))
    flange = bridge.fuse(m_sleeve).fuse(s_boss)
    motor_bore = Part.makeCylinder(JOHNSON_MOTOR_DIA / 2.0 + 0.2, 42.0, App.Vector(FLY_MOTOR_X, 0, -2.0))
    spindle_bore = Part.makeCylinder(6.2, 108.0, App.Vector(0, 0, -2.0))
    flange = flange.cut(motor_bore).cut(spindle_bore)
    return save_single_part("03_Flywheel_StepUp_Mount", flange, color=(0.45, 0.48, 0.52))


def design_04a_flywheel_drive_gear_36t():
    """36T brass driver spur gear (m=2.0, r=36 mm) mounted on 2nd Johnson motor shaft."""
    g = make_spur_gear(pitch_r=36.0, thickness=10.0, teeth=36, bore_r=4.0)
    return save_single_part("04a_Flywheel_Gear_36T", g, color=(0.85, 0.65, 0.22))


def design_04b_flywheel_pinion_12t():
    """12T steel step-up pinion (m=2.0, r=12 mm, 3:1 -> 900 RPM) on flywheel spindle."""
    g = make_spur_gear(pitch_r=12.0, thickness=10.0, teeth=12, bore_r=6.0)
    return save_single_part("04b_Flywheel_Pinion_12T", g, color=(0.65, 0.68, 0.72))


def design_04c_flywheel_spindle():
    """Ø12 mm steel flywheel spindle shaft carrying 12T pinion & Ø240 mm flywheel drum."""
    shaft = Part.makeCylinder(6.0, 132.0, App.Vector(0, 0, 0))
    return save_single_part("04c_Flywheel_Spindle_Shaft", shaft, color=(0.82, 0.84, 0.86))


def design_05_inverted_flywheel():
    outer = Part.makeCylinder(FLY_DRUM_DIA / 2.0, FLY_DRUM_H, App.Vector(0, 0, 0))
    recess = Part.makeCylinder(FLY_DRUM_DIA / 2.0 - 20.0, FLY_DRUM_H - 10.0,
                               App.Vector(0, 0, 10.0))
    drum = outer.cut(recess)
    hub = Part.makeCylinder(26.0, FLY_DRUM_H, App.Vector(0, 0, 0))
    drum = drum.fuse(hub)
    bore = Part.makeCylinder(6.1, FLY_DRUM_H + 4.0, App.Vector(0, 0, -2.0))
    drum = drum.cut(bore)
    for i in range(6):
        ang = math.radians(i * 60.0)
        vent = Part.makeCylinder(18.0, FLY_DRUM_H + 4.0,
                                 App.Vector(66.0 * math.cos(ang), 66.0 * math.sin(ang), -2.0))
        drum = drum.cut(vent)
    return save_single_part("05_Inverted_Flywheel_Drum", drum, color=(0.72, 0.75, 0.78))


def design_06_support_rod(rod_len):
    # Origin at top shoulder (plate underside), extending downward along -Z
    rod = Part.makeCylinder(ROD_DIA / 2.0, rod_len, App.Vector(0, 0, -rod_len))
    collar = Part.makeCylinder(14.0, 10.0, App.Vector(0, 0, -10.0))
    stud = Part.makeCylinder(4.0, 12.0, App.Vector(0, 0, 0.0))
    assy = rod.fuse(collar).fuse(stud)
    return save_single_part("06_Support_Rod", assy, color=(0.68, 0.72, 0.76))


def design_07_ball_transfer_housing():
    """360-deg ball-transfer cup housing bolted to bottom of support rod (origin at ball center)."""
    ball_r = FREEWHEEL_BALL_DIA / 2.0
    # Upper mounting boss (connects to support rod) + main cup body + retaining flange
    stem = Part.makeCylinder(12.0, 18.0, App.Vector(0, 0, ball_r + 2.0))
    cup = Part.makeCylinder(ball_r + 5.0, 22.0, App.Vector(0, 0, -4.0))
    flange = Part.makeCylinder(ball_r + 8.0, 4.0, App.Vector(0, 0, 4.0))
    housing = stem.fuse(cup).fuse(flange)
    # Spherical socket cavity holding the 360-deg freewheel ball
    socket = Part.makeSphere(ball_r + 0.6, App.Vector(0, 0, 0))
    housing = housing.cut(socket)
    return save_single_part("07_Ball_Transfer_Housing", housing, color=(0.38, 0.42, 0.48))


def design_08_freewheel_360_ball():
    """Hardened 360-deg omnidirectional freewheel ball (origin at sphere center)."""
    ball = Part.makeSphere(FREEWHEEL_BALL_DIA / 2.0, App.Vector(0, 0, 0))
    return save_single_part("08_Freewheel_360_Ball", ball, color=(0.82, 0.85, 0.88))


def design_09_drive_hanger_bracket(hanger_h, motor_pass_through=False):
    """Vertical structural hanger plate with motor mount & 3 coplanar 2.5:1 gear-shaft bores."""
    # Local origin: (0, 0, 0) corresponds to X=0, Z=PLATE_Z; trimmed lower clearance for +/-60 deg battery swing
    bracket = Part.makeBox(142.0, 6.0, hanger_h, App.Vector(-100.0, 0, -hanger_h))
    flange = Part.makeBox(142.0, 18.0, 6.0, App.Vector(-100.0, -6.0, -6.0))
    bracket = bracket.fuse(flange)
    # Trim lower front (+X) & rear (-X) corners so SLA battery tray clears full +/-60 deg swing
    trim_front = Part.makeBox(30.0, 12.0, hanger_h - 42.0, App.Vector(16.0, -3.0, -hanger_h - 1.0))
    trim_rear = Part.makeBox(84.0, 12.0, hanger_h - 62.0, App.Vector(-102.0, -3.0, -hanger_h - 1.0))
    bracket = bracket.cut(trim_front).cut(trim_rear)

    g1_x = -33.0 - 34.0 * math.cos(math.radians(35.0))
    g1_z_local = (-11.0 + 34.0 * math.sin(math.radians(35.0))) - PLATE_Z
    g1_bore_r = 18.7 if motor_pass_through else 4.1
    for bx, bz, br in [(g1_x, g1_z_local, g1_bore_r), (-33.0, -11.0 - PLATE_Z, 4.1), (0.0, -95.0, 6.1)]:
        bore = Part.makeCylinder(br, 12.0, App.Vector(bx, -3.0, bz), App.Vector(0, 1, 0))
        bracket = bracket.cut(bore)
    part_name = "09a_Drive_Hanger_MotorSide" if motor_pass_through else "09b_Drive_Hanger_GearSide"
    return save_single_part(part_name, bracket, color=(0.38, 0.42, 0.46))


def design_10_johnson_dc_motor():
    # Origin at rear face, extending along +X (total body+gearbox = 102 mm, shaft = 26 mm)
    body = Part.makeCylinder(18.5, 80.0, App.Vector(0, 0, 0), App.Vector(1, 0, 0))
    gearbox = Part.makeCylinder(18.5, 22.0, App.Vector(80.0, 0, 0), App.Vector(1, 0, 0))
    shaft = Part.makeCylinder(4.0, 26.0, App.Vector(102.0, 0, 0), App.Vector(1, 0, 0))
    motor = body.fuse(gearbox).fuse(shaft)
    return save_single_part("10_Johnson_DC_Motor", motor, color=(0.45, 0.48, 0.52))


def design_11_gear_primary():
    # Module m = 2.0 mm, Z1 = 14 -> pitch_r = 14.0 mm, bore = 4.0 mm (Ø8 mm shaft)
    g = make_spur_gear(pitch_r=14.0, thickness=10.0, teeth=14, bore_r=4.0)
    return save_single_part("11_Spur_Gear_Brass_14T", g, color=(0.85, 0.65, 0.22))


def design_12_gear_idler():
    # Module m = 2.0 mm, Z2 = 20 -> pitch_r = 20.0 mm, bore = 4.0 mm (Ø8 mm shaft)
    g = make_spur_gear(pitch_r=20.0, thickness=10.0, teeth=20, bore_r=4.0)
    return save_single_part("12_Spur_Gear_Idler_20T", g, color=(0.65, 0.68, 0.72))


def design_13_gear_pendulum():
    # Module m = 2.0 mm, Z3 = 35 -> pitch_r = 35.0 mm (2.5:1 reduction), bore = 6.0 mm
    g = make_spur_gear(pitch_r=35.0, thickness=12.0, teeth=35, bore_r=6.0)
    return save_single_part("13_Spur_Gear_Pendulum_35T", g, color=(0.75, 0.77, 0.80))


def design_14_pivot_shaft():
    # Spans Y = -50 to +66 mm across both hanger brackets, spherical hub, and 32T gear
    shaft = Part.makeCylinder(6.0, 116.0, App.Vector(0, -50.0, 0), App.Vector(0, 1, 0))
    return save_single_part("14_Pendulum_Pivot_Shaft", shaft, color=(0.82, 0.84, 0.86))


def design_15_pendulum_arm_bob():
    """Forged P-15 steel connecting rod (290 mm OAL, 1.50 kg) + keyed Ø31->Ø12 mm pivot bushing."""
    # Small-end eye centered at (0,0,0): Ø43 OD, Ø31 ID, 27 mm width along Y
    small_outer = Part.makeCylinder(21.5, 27.0, App.Vector(0, -13.5, 0), App.Vector(0, 1, 0))
    # Keyed reducer bushing press-fit inside Ø31 small-end to lock onto Ø12 mm pivot shaft
    bushing = Part.makeCylinder(15.5, 29.0, App.Vector(0, -14.5, 0), App.Vector(0, 1, 0))
    # Forged I-beam shank spanning Z = -18 to -198 mm (flanges 26 mm wide along X, 20 mm along Y)
    shank = Part.makeBox(26.0, 20.0, CONROD_CC - 50.0, App.Vector(-13.0, -10.0, -(CONROD_CC - 32.0)))
    pocket_py = Part.makeBox(12.0, 5.0, CONROD_CC - 78.0, App.Vector(-6.0, 5.5, -(CONROD_CC - 46.0)))
    pocket_ny = Part.makeBox(12.0, 5.0, CONROD_CC - 78.0, App.Vector(-6.0, -10.5, -(CONROD_CC - 46.0)))
    shank = shank.cut(pocket_py).cut(pocket_ny)
    # Split big-end at Z = -CONROD_CC (-229.5 mm): Ø72 mm OD, Ø55.14 mm ID, cap ears (OAL = 290 mm)
    big_outer = Part.makeCylinder(36.0, 27.0, App.Vector(0, -13.5, -CONROD_CC), App.Vector(0, 1, 0))
    big_cap_ears = Part.makeBox(84.0, 27.0, 18.0, App.Vector(-42.0, -13.5, -CONROD_CC - 9.0))
    big_tip_pad = Part.makeBox(44.0, 27.0, 4.0, App.Vector(-22.0, -13.5, -CONROD_CC - 39.0))
    big_bore = Part.makeCylinder(27.57, 31.0, App.Vector(0, -15.5, -CONROD_CC), App.Vector(0, 1, 0))
    # Aluminum insert plug inside big-end bore for straddling SLA battery cradle mount
    big_plug = Part.makeCylinder(27.50, 32.0, App.Vector(0, -16.0, -CONROD_CC), App.Vector(0, 1, 0))

    assy = small_outer.fuse(bushing).fuse(shank).fuse(big_outer).fuse(big_cap_ears).fuse(big_tip_pad)
    assy = assy.cut(big_bore).fuse(big_plug)
    pivot_bore = Part.makeCylinder(6.0, 34.0, App.Vector(0, -17.0, 0), App.Vector(0, 1, 0))
    assy = assy.cut(pivot_bore)
    return save_single_part("15_Pendulum_Arm_And_Bob", assy, color=(0.35, 0.37, 0.40))


def design_16_battery_cradle():
    """Al 6061 twin-SLA tray bolted atop P-15 conrod big-end shoulder with central shank slot."""
    base = Part.makeBox(166.0, 160.0, 8.0, App.Vector(-83.0, -80.0, 0))
    lip_l = Part.makeBox(4.0, 160.0, 22.0, App.Vector(-83.0, -80.0, 8.0))
    lip_r = Part.makeBox(4.0, 160.0, 22.0, App.Vector(79.0, -80.0, 8.0))
    cradle = base.fuse(lip_l).fuse(lip_r)
    shank_slot = Part.makeBox(28.0, 26.0, 12.0, App.Vector(-14.0, -13.0, -2.0))
    cradle = cradle.cut(shank_slot)
    return save_single_part("16_Pendulum_Battery_Cradle", cradle, color=(0.30, 0.34, 0.38))


def design_17_sla_battery():
    # 12V 7Ah SLA: 65 x 151 x 94 mm, centered on X/Y, base at Z=0
    case = Part.makeBox(65.0, 151.0, 94.0, App.Vector(-32.5, -75.5, 0))
    t1 = Part.makeBox(6.0, 12.0, 8.0, App.Vector(-22.0, 52.0, 94.0))
    t2 = Part.makeBox(6.0, 12.0, 8.0, App.Vector(16.0, 52.0, 94.0))
    bat = case.fuse(t1).fuse(t2)
    return save_single_part("17_SLA_Battery_12V_7Ah", bat, color=(0.14, 0.16, 0.19))


def design_18_rule9_module():
    pcb = Part.makeBox(80.0, 70.0, 3.0, App.Vector(-40.0, -35.0, 6.0))
    relay = Part.makeBox(30.0, 26.0, 22.0, App.Vector(-33.0, -15.0, 9.0))
    rf = Part.makeBox(22.0, 20.0, 10.0, App.Vector(5.0, -10.0, 9.0))
    ant = Part.makeCylinder(1.5, 48.0, App.Vector(16.0, 0.0, 19.0))
    fuse = Part.makeBox(18.0, 12.0, 14.0, App.Vector(-30.0, 18.0, 9.0))
    mod = pcb.fuse(relay).fuse(rf).fuse(ant).fuse(fuse)
    return save_single_part("18_Rule9_RF_EStop_Module", mod, color=(0.68, 0.14, 0.14))


def design_19_esp32_pcb():
    pcb = Part.makeBox(85.0, 70.0, 3.0, App.Vector(-42.5, -35.0, 6.0))
    esp = Part.makeBox(28.0, 18.0, 5.0, App.Vector(-22.5, -10.0, 9.0))
    imu = Part.makeBox(20.0, 16.0, 3.0, App.Vector(10.5, -8.0, 9.0))
    assy = pcb.fuse(esp).fuse(imu)
    return save_single_part("19_ESP32_MPU6050_PCB", assy, color=(0.08, 0.48, 0.22))


def design_20_bts7960_driver():
    pcb = Part.makeBox(50.0, 50.0, 4.0, App.Vector(-25.0, -25.0, 4.0))
    sink = Part.makeBox(46.0, 46.0, 28.0, App.Vector(-23.0, -23.0, 8.0))
    drv = pcb.fuse(sink)
    return save_single_part("20_BTS7960_Motor_Driver", drv, color=(0.18, 0.22, 0.28))


def design_21_raspberry_pi():
    pcb = Part.makeBox(85.0, 56.0, 3.0, App.Vector(-42.5, -28.0, 6.0))
    ports = Part.makeBox(22.0, 52.0, 15.0, App.Vector(20.0, -26.0, 9.0))
    rpi = pcb.fuse(ports)
    return save_single_part("21_Raspberry_Pi_3B_Plus", rpi, color=(0.10, 0.52, 0.25))


def design_22_usb_camera():
    body = Part.makeBox(36.0, 18.0, 32.0, App.Vector(-18.0, -9.0, 4.0))
    lens = Part.makeCylinder(12.0, 16.0, App.Vector(0.0, 9.0, 20.0), App.Vector(0, 1, 0))
    cam = body.fuse(lens)
    return save_single_part("22_USB_WideAngle_Camera", cam, color=(0.15, 0.15, 0.18))


def design_23_pivot_spherical_hub():
    """Central spherical housing holding the pendulum pivot shaft (origin at pivot)."""
    sphere = Part.makeSphere(28.0, App.Vector(0, 0, 0))
    # Side collars along Y-axis where radial tie-rods & pivot shaft enter
    collar = Part.makeCylinder(15.0, 80.0, App.Vector(0, -40.0, 0), App.Vector(0, 1, 0))
    hub = sphere.fuse(collar)
    # Central slot for 27 mm wide P-15 connecting rod small-end + 29 mm keyed bushing
    slot = Part.makeBox(60.0, 31.0, 60.0, App.Vector(-30.0, -15.5, -30.0))
    hub = hub.cut(slot)
    # Through-bore for pendulum pivot shaft (Ø12.2 mm)
    bore = Part.makeCylinder(6.1, 84.0, App.Vector(0, -42.0, 0), App.Vector(0, 1, 0))
    hub = hub.cut(bore)
    return save_single_part("23_Pivot_Spherical_Hub", hub, color=(0.52, 0.56, 0.62))


def design_24_support_rod_tie_frame():
    """Outer ring + radial tie-rods at equatorial sphere diameter (z=0.0) tying all 4 rods to hangers."""
    # Outer ring linking all 4 vertical support rods at r = ROD_RADIUS_POS on sphere equator Z = 0.0
    ring_out = Part.makeCylinder(ROD_RADIUS_POS + 10.0, 12.0, App.Vector(0, 0, -6.0))
    ring_in = Part.makeCylinder(ROD_RADIUS_POS - 10.0, 14.0, App.Vector(0, 0, -7.0))
    ring = ring_out.cut(ring_in)

    # 4 clamping bosses around the 4 vertical support rods (45, 135, 225, 315 deg)
    for deg in (45, 135, 225, 315):
        rad = math.radians(deg)
        rx = ROD_RADIUS_POS * math.cos(rad)
        ry = ROD_RADIUS_POS * math.sin(rad)
        boss = Part.makeCylinder(14.0, 16.0, App.Vector(rx, ry, -8.0))
        ring = ring.fuse(boss)

    # Twin radial tie-rods along +/-Y connecting equatorial ring (r=230..240) to drive hangers at Z=0
    tie_pos_y = Part.makeCylinder(7.0, ROD_RADIUS_POS - 64.0,
                                  App.Vector(0, 64.0, 0), App.Vector(0, 1, 0))
    tie_neg_y = Part.makeCylinder(7.0, ROD_RADIUS_POS - 46.0,
                                  App.Vector(0, -ROD_RADIUS_POS, 0), App.Vector(0, 1, 0))
    frame = ring.fuse(tie_pos_y).fuse(tie_neg_y)

    # Bore holes at the 4 support rod positions (Ø14.2 mm)
    for deg in (45, 135, 225, 315):
        rad = math.radians(deg)
        rx = ROD_RADIUS_POS * math.cos(rad)
        ry = ROD_RADIUS_POS * math.sin(rad)
        hole = Part.makeCylinder(ROD_DIA / 2.0 + 0.1, 20.0, App.Vector(rx, ry, -10.0))
        frame = frame.cut(hole)

    return save_single_part("24_Support_Rod_Tie_Frame", frame, color=(0.58, 0.62, 0.68))


def design_25_polar_pitch_trunnion():
    """Equatorial pitch trunnion arm bolted between Main Plate (z=+40), Tie Frame (r=250, z=0) & Joiner_Ring (r=338.5)."""
    # Local origin at (r=240, z=0); upper gusset sits above Tie_Frame (Z=+6..+40), radial arm starts at X=+10 (r=250)
    upper_gusset = Part.makeBox(20.0, 22.0, 32.9, App.Vector(-10.0, -11.0, 7.1))
    arm = Part.makeBox(78.0, 22.0, 14.0, App.Vector(10.2, -11.0, -7.0))
    bearing_cup = Part.makeCylinder(14.0, 12.0, App.Vector(84.0, 0, 0), App.Vector(1, 0, 0))
    pin = Part.makeCylinder(8.0, 14.5, App.Vector(84.0, 0, 0), App.Vector(1, 0, 0))
    trunnion = upper_gusset.fuse(arm).fuse(bearing_cup).fuse(pin)
    return save_single_part("25_Polar_Pitch_Trunnion_Arm", trunnion, color=(0.78, 0.56, 0.18))


def load_aegis_shell_parts():
    """Load official Aegis 700mm shell parts from Aegis_PDFSpec_Shell_700mm.step."""
    tmp = App.newDocument("ShellLoader")
    Import.insert(AEGIS_SHELL_STEP, "ShellLoader")
    shell_shapes = {}
    for o in tmp.Objects:
        if hasattr(o, "Shape") and o.Label in ("Lower_Hemisphere", "Joiner_Ring", "Upper_Hemisphere"):
            shell_shapes[o.Label] = o.Shape.copy()
    App.closeDocument(tmp.Name)

    # Save shell subassembly to parts folder as well
    sdoc = App.newDocument("01_Aegis_Outer_Shell")
    sobjs = []
    for label, shp in shell_shapes.items():
        so = sdoc.addObject("Part::Feature", f"Aegis_Shell_{label}")
        so.Shape = shp
        if hasattr(so, "ViewObject") and so.ViewObject is not None:
            so.ViewObject.ShapeColor = (0.75, 0.88, 0.98)
            so.ViewObject.Transparency = 75
        sobjs.append(so)
    sdoc.recompute()
    sdoc.saveAs(os.path.join(PARTS_DIR, "01_Aegis_Outer_Shell.FCStd"))
    Import.export(sobjs, os.path.join(PARTS_DIR, "01_Aegis_Outer_Shell.step"))
    App.closeDocument(sdoc.Name)
    return shell_shapes


# ===========================================================================
# Master Assembly Builder
# ===========================================================================

def main():
    # Compute rod length to seat 360-deg ball-transfer freewheels tangent to Aegis shell
    ball_r = FREEWHEEL_BALL_DIA / 2.0
    z_fw_center = -math.sqrt(R_IN ** 2 - (ROD_RADIUS_POS + ball_r * 0.5) ** 2) + ball_r + 1.5
    rod_bottom_z = z_fw_center + ball_r + 14.0
    rod_len = PLATE_Z - rod_bottom_z
    hanger_h = PLATE_Z - (PIVOT_Z - 16.0)

    # 1. Design all individual parts & save into /cad/parts/
    shell_shapes = load_aegis_shell_parts()
    s_plate = design_02_mounting_plate()
    s_flange = design_03_flywheel_flange()
    s_fly_g36 = design_04a_flywheel_drive_gear_36t()
    s_fly_g12 = design_04b_flywheel_pinion_12t()
    s_fly_spindle = design_04c_flywheel_spindle()
    s_fly_drum = design_05_inverted_flywheel()
    s_rod = design_06_support_rod(rod_len)
    s_ball_cup = design_07_ball_transfer_housing()
    s_ball_360 = design_08_freewheel_360_ball()
    s_hanger_motor = design_09_drive_hanger_bracket(hanger_h, motor_pass_through=True)
    s_hanger_gear = design_09_drive_hanger_bracket(hanger_h, motor_pass_through=False)
    s_dc_motor = design_10_johnson_dc_motor()
    s_g1 = design_11_gear_primary()
    s_g2 = design_12_gear_idler()
    s_g3 = design_13_gear_pendulum()
    s_shaft = design_14_pivot_shaft()
    s_pend = design_15_pendulum_arm_bob()
    s_cradle = design_16_battery_cradle()
    s_bat = design_17_sla_battery()
    s_rule9 = design_18_rule9_module()
    s_esp32 = design_19_esp32_pcb()
    s_bts = design_20_bts7960_driver()
    s_rpi = design_21_raspberry_pi()
    s_cam = design_22_usb_camera()
    s_sph_hub = design_23_pivot_spherical_hub()
    s_tie_frame = design_24_support_rod_tie_frame()
    s_trunnion = design_25_polar_pitch_trunnion()

    # 2. Assemble all parts into Master Document
    doc = App.newDocument("Aegis_Pendulum_700mm")
    grp_shell = doc.addObject("App::DocumentObjectGroup", "01_Aegis_Outer_Shell")
    grp_plate = doc.addObject("App::DocumentObjectGroup", "02_Mounting_Plate")
    grp_fly = doc.addObject("App::DocumentObjectGroup", "03_Inverted_Flywheel")
    grp_rods = doc.addObject("App::DocumentObjectGroup", "04_Support_Rods_Freewheels")
    grp_pend = doc.addObject("App::DocumentObjectGroup", "05_Pendulum_Drive_Assembly")
    grp_elec = doc.addObject("App::DocumentObjectGroup", "06_Electronics_Rule9")

    # Shell (official Aegis 700mm STEP)
    for label, shp in shell_shapes.items():
        add_instance(doc, grp_shell, f"Aegis_Shell_{label}", shp,
                     color=(0.75, 0.88, 0.98), transparency=75)

    # Mounting plate
    add_instance(doc, grp_plate, "Main_Mounting_Plate", s_plate,
                 App.Placement(App.Vector(0, 0, PLATE_Z), App.Rotation()),
                 color=(0.28, 0.32, 0.36))

    # Inverted flywheel assembly driven by 2nd Johnson motor via 3:1 step-up (36T -> 12T = 900 RPM)
    z_top = PLATE_Z + PLATE_T
    add_instance(doc, grp_fly, "Flywheel_StepUp_Mount", s_flange,
                 App.Placement(App.Vector(0, 0, z_top), App.Rotation()),
                 color=(0.45, 0.48, 0.52))
    # Rotate Johnson motor from +X to +Z at X = -48.0 mm
    rot_motor_z = App.Rotation(App.Vector(0, 1, 0), -90.0)
    add_instance(doc, grp_fly, "Flywheel_Johnson_DC_Motor", s_dc_motor,
                 App.Placement(App.Vector(FLY_MOTOR_X, 0, z_top + 2.0), rot_motor_z),
                 color=(0.45, 0.48, 0.52))
    z_fly_gear = z_top + 2.0 + JOHNSON_MOTOR_LEN + 14.0
    add_instance(doc, grp_fly, "Flywheel_Gear_36T", s_fly_g36,
                 App.Placement(App.Vector(FLY_MOTOR_X, 0, z_fly_gear), App.Rotation()),
                 color=(0.85, 0.65, 0.22))
    add_instance(doc, grp_fly, "Flywheel_Pinion_12T", s_fly_g12,
                 App.Placement(App.Vector(0, 0, z_fly_gear), App.Rotation(App.Vector(0, 0, 1), 15.0)),
                 color=(0.65, 0.68, 0.72))
    add_instance(doc, grp_fly, "Flywheel_Spindle_Shaft", s_fly_spindle,
                 App.Placement(App.Vector(0, 0, z_fly_gear - 86.0), App.Rotation()),
                 color=(0.82, 0.84, 0.86))
    add_instance(doc, grp_fly, "Inverted_Flywheel_Drum", s_fly_drum,
                 App.Placement(App.Vector(0, 0, z_fly_gear + 12.0), App.Rotation()),
                 color=(0.72, 0.75, 0.78))

    # 4x Support rods & 360-deg ball-transfer freewheels on 45/135/225/315 deg X-brace
    for idx, deg in enumerate((45, 135, 225, 315)):
        rad = math.radians(deg)
        rx = ROD_RADIUS_POS * math.cos(rad)
        ry = ROD_RADIUS_POS * math.sin(rad)
        rot_z = App.Rotation(App.Vector(0, 0, 1), deg)
        add_instance(doc, grp_rods, f"Support_Rod_{idx + 1}", s_rod,
                     App.Placement(App.Vector(rx, ry, PLATE_Z), rot_z),
                     color=(0.68, 0.72, 0.76))
        add_instance(doc, grp_rods, f"Ball_Transfer_Housing_{idx + 1}", s_ball_cup,
                     App.Placement(App.Vector(rx, ry, z_fw_center), rot_z),
                     color=(0.38, 0.42, 0.48))
        add_instance(doc, grp_rods, f"Freewheel_360_Ball_{idx + 1}", s_ball_360,
                     App.Placement(App.Vector(rx, ry, z_fw_center), rot_z),
                     color=(0.82, 0.85, 0.88))

    # +/-Y Equatorial Polar Pitch Trunnions anchored from Main_Mounting_Plate to Joiner_Ring
    for idx, deg in enumerate((90, 270)):
        rad = math.radians(deg)
        tx = ROD_RADIUS_POS * math.cos(rad)
        ty = ROD_RADIUS_POS * math.sin(rad)
        rot_z = App.Rotation(App.Vector(0, 0, 1), deg)
        add_instance(doc, grp_rods, f"Polar_Pitch_Trunnion_{idx + 1}", s_trunnion,
                     App.Placement(App.Vector(tx, ty, 0.0), rot_z),
                     color=(0.78, 0.56, 0.18))

    # Pendulum drive hangers, motor (parallel along +Y), coplanar 2.5:1 m=2.0 gear train at Y=+48 mm
    add_instance(doc, grp_pend, "Drive_Hanger_Bracket_1", s_hanger_motor,
                 App.Placement(App.Vector(0.0, -46.0, PLATE_Z), App.Rotation()),
                 color=(0.38, 0.42, 0.46))
    add_instance(doc, grp_pend, "Drive_Hanger_Bracket_2", s_hanger_gear,
                 App.Placement(App.Vector(0.0, 58.0, PLATE_Z), App.Rotation()),
                 color=(0.38, 0.42, 0.46))

    # 2.5:1 Pendulum Gear Train (14T -> 20T -> 35T, C12=34.0 mm, C23=55.0 mm)
    g2_x, g2_z = -33.0, -11.0
    g1_x, g1_z = g2_x - 34.0 * math.cos(math.radians(35.0)), g2_z + 34.0 * math.sin(math.radians(35.0))
    g3_x, g3_z = 0.0, PIVOT_Z
    gear_plane_y = 48.0

    rot_motor_y = App.Rotation(App.Vector(0, 0, 1), 90.0)
    add_instance(doc, grp_pend, "Johnson_DC_Motor", s_dc_motor,
                 App.Placement(App.Vector(g1_x, -68.0, g1_z), rot_motor_y),
                 color=(0.45, 0.48, 0.52))

    idler_shaft = Part.makeCylinder(4.0, 110.0, App.Vector(0, -46.0, 0), App.Vector(0, 1, 0))
    add_instance(doc, grp_pend, "Idler_Gear_Shaft", idler_shaft,
                 App.Placement(App.Vector(g2_x, 0.0, g2_z), App.Rotation()),
                 color=(0.82, 0.84, 0.86))

    def gear_rot_y(phase_deg):
        return App.Rotation(App.Vector(1, 0, 0), 90.0).multiply(
            App.Rotation(App.Vector(0, 0, 1), phase_deg)
        )

    ang_21 = math.degrees(math.atan2(g1_z - g2_z, g1_x - g2_x))
    ang_12 = ang_21 - 180.0
    ang_23 = math.degrees(math.atan2(g3_z - g2_z, g3_x - g2_x))
    ang_32 = ang_23 + 180.0

    p2 = ang_21
    p1 = ang_12 + (180.0 / 14.0)
    g2_phase_at_23 = ((ang_23 - p2) / (360.0 / 20.0)) % 1.0
    p3 = ang_32 - (0.5 - g2_phase_at_23) * (360.0 / 35.0)

    add_instance(doc, grp_pend, "Spur_Gear_Brass_14T", s_g1,
                 App.Placement(App.Vector(g1_x, gear_plane_y, g1_z), gear_rot_y(p1)),
                 color=(0.85, 0.65, 0.22))
    add_instance(doc, grp_pend, "Spur_Gear_Idler_20T", s_g2,
                 App.Placement(App.Vector(g2_x, gear_plane_y, g2_z), gear_rot_y(p2)),
                 color=(0.65, 0.68, 0.72))
    add_instance(doc, grp_pend, "Spur_Gear_Pendulum_35T", s_g3,
                 App.Placement(App.Vector(g3_x, gear_plane_y, g3_z), gear_rot_y(p3)),
                 color=(0.75, 0.77, 0.80))
    add_instance(doc, grp_pend, "Pendulum_Pivot_Shaft", s_shaft,
                 App.Placement(App.Vector(0.0, 0.0, PIVOT_Z), App.Rotation()),
                 color=(0.82, 0.84, 0.86))
    add_instance(doc, grp_pend, "Pivot_Spherical_Hub", s_sph_hub,
                 App.Placement(App.Vector(0.0, 0.0, PIVOT_Z), App.Rotation()),
                 color=(0.52, 0.56, 0.62))
    add_instance(doc, grp_rods, "Support_Rod_Tie_Frame", s_tie_frame,
                 App.Placement(App.Vector(0.0, 0.0, 0.0), App.Rotation()),
                 color=(0.58, 0.62, 0.68))

    # Pendulum swing placement around pivot (0, 0, PIVOT_Z)
    pend_rot = App.Rotation(App.Vector(0, 1, 0), PEND_ANGLE_DEG)
    add_instance(doc, grp_pend, "Pendulum_Arm_And_Bob", s_pend,
                 App.Placement(App.Vector(0, 0, PIVOT_Z), pend_rot),
                 color=(0.60, 0.64, 0.68))

    # Battery cradle straddles the P-15 I-beam shank resting directly atop the big-end shoulder (-192 mm)
    bob_offset = pend_rot.multVec(App.Vector(0, 0, -(CONROD_CC - 37.5)))
    add_instance(doc, grp_pend, "Pendulum_Battery_Cradle", s_cradle,
                 App.Placement(App.Vector(0, 0, PIVOT_Z) + bob_offset, pend_rot),
                 color=(0.30, 0.34, 0.38))

    for b_idx, bx in enumerate((-46.5, 46.5)):
        bat_offset = pend_rot.multVec(App.Vector(bx, 0, -(CONROD_CC - 45.5)))
        add_instance(doc, grp_pend, f"Pendulum_SLA_Battery_{b_idx + 1}", s_bat,
                     App.Placement(App.Vector(0, 0, PIVOT_Z) + bat_offset, pend_rot),
                     color=(0.14, 0.16, 0.19))

    # On-Plate Electronics & Rule 9 E-Stop
    add_instance(doc, grp_elec, "Rule9_RF_EStop_Module", s_rule9,
                 App.Placement(App.Vector(-155.0, 0.0, z_top), App.Rotation()),
                 color=(0.68, 0.14, 0.14))
    add_instance(doc, grp_elec, "ESP32_MPU6050_PCB", s_esp32,
                 App.Placement(App.Vector(157.5, 0.0, z_top), App.Rotation()),
                 color=(0.08, 0.48, 0.22))
    add_instance(doc, grp_elec, "BTS7960_Motor_Driver_1", s_bts,
                 App.Placement(App.Vector(-125.0, -120.0, z_top), App.Rotation()),
                 color=(0.18, 0.22, 0.28))
    add_instance(doc, grp_elec, "BTS7960_Motor_Driver_2", s_bts,
                 App.Placement(App.Vector(140.0, -120.0, z_top), App.Rotation()),
                 color=(0.18, 0.22, 0.28))
    add_instance(doc, grp_elec, "Raspberry_Pi_3B_Plus", s_rpi,
                 App.Placement(App.Vector(0.0, 143.0, z_top), App.Rotation()),
                 color=(0.10, 0.52, 0.25))
    add_instance(doc, grp_elec, "USB_WideAngle_Camera", s_cam,
                 App.Placement(App.Vector(0.0, 194.0, z_top), App.Rotation()),
                 color=(0.15, 0.15, 0.18))

    doc.recompute()

    fcstd_path = os.path.join(CAD_DIR, "Aegis_Pendulum_700mm_Assembly.FCStd")
    step_full_path = os.path.join(CAD_DIR, "Aegis_Pendulum_700mm_Assembly.step")
    step_int_path = os.path.join(CAD_DIR, "Aegis_Pendulum_700mm_Internal.step")

    doc.saveAs(fcstd_path)
    all_objs = [o for o in doc.Objects if o.isDerivedFrom("Part::Feature")]
    internal_objs = [o for o in all_objs if not o.Name.startswith("Aegis_Shell")]
    Import.export(all_objs, step_full_path)
    Import.export(internal_objs, step_int_path)

    print("Part files generated in:", PARTS_DIR)
    print("Master FCStd:", fcstd_path)
    print("Master STEP:", step_full_path)
    print("Internal STEP:", step_int_path)


if __name__ in ("__main__", "build_aegis_pendulum_cad"):
    main()
