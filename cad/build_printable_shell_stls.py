#!/usr/bin/env freecadcmd
"""Generate 3D-printable 6.5mm gyroid-sandwich segmented shell (.STL & .STEP)
for Aegis 700 (Config B-R) sized to fit standard <=220x220 mm FDM print beds.

Geometry:
  - Inner radius R_in = 346.0 mm (preserves 3.8 mm clearance to Ø28 ball transfers)
  - Outer radius R_out = 352.5 mm (6.5 mm wall for 35% gyroid sandwich print)
  - Sphere polar axis = Y (axisymmetric zones split cleanly by colatitude psi from +Y)
  - Templates generated:
      1) 01_Polar_Cap_61902Boss   (psi 0..16 deg, Ø194mm chord, x2 pcs)
      2) 02_Band1_Gore            (psi 16..41 deg, 30 deg width, x12 per side = 24? Wait: 16..40.5, 40.5..65, 65..82.5)
      3) 03_Band2_Gore            (psi 40.5..65 deg, 30 deg width)
      4) 04_Band3_SideGore        (psi 65..82.5 deg, 30 deg width)
      5) 05_Camera_Window_Segment (psi 82.5..97.5 deg, y = +/-45.9mm, 30 deg width, open window frame for clear PC strip)
      6) 06_Clear_PC_Window_Strip (R=348.5..351.0mm, cold-bent 2.5mm clear polycarbonate window insert)
"""

import math
import os
import FreeCAD as App
import Part
import Mesh
import MeshPart

OUT_DIR = "/home/piyush/aegis_ws/cad/printable_shell_6p5mm"
os.makedirs(OUT_DIR, exist_ok=True)

R_IN = 346.0
R_MID = 349.25
R_OUT = 352.5
M4_CLEAR_R = 2.15  # Ø4.3 mm clearance hole


def make_spherical_shell_wedge(psi1_deg, psi2_deg, alpha_deg, r_in, r_out, n_arc=24):
    """Build exact solid spherical wedge revolved around Z axis from -alpha/2 to +alpha/2."""
    p1 = math.radians(psi1_deg)
    p2 = math.radians(psi2_deg)
    pts_outer = [
        App.Vector(r_out * math.sin(p1 + (p2 - p1) * i / n_arc), 0, r_out * math.cos(p1 + (p2 - p1) * i / n_arc))
        for i in range(n_arc + 1)
    ]
    pts_inner = [
        App.Vector(r_in * math.sin(p2 - (p2 - p1) * i / n_arc), 0, r_in * math.cos(p2 - (p2 - p1) * i / n_arc))
        for i in range(n_arc + 1)
    ]
    edges = []
    for a, b in zip(pts_outer[:-1], pts_outer[1:]):
        edges.append(Part.makeLine(a, b))
    edges.append(Part.makeLine(pts_outer[-1], pts_inner[0]))
    for a, b in zip(pts_inner[:-1], pts_inner[1:]):
        edges.append(Part.makeLine(a, b))
    edges.append(Part.makeLine(pts_inner[-1], pts_outer[0]))
    face = Part.Face(Part.Wire(edges))
    solid = face.revolve(App.Vector(0, 0, 0), App.Vector(0, 0, 1), alpha_deg)
    # Center azimuthally around XZ plane (Y=0)
    solid.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -alpha_deg / 2.0)
    return solid


def make_polar_cap(psi_edge_deg=16.0, lip_deg=2.4):
    """Monolithic polar cap (psi 0..16 deg) + 61902-2RS1 Ø28 H7 boss seat + 15mm inner male lap lip."""
    # Revolve outer profile from axis to psi_edge_deg + inner lap lip to psi_edge_deg + lip_deg
    n_arc = 28
    p_edge = math.radians(psi_edge_deg)
    p_lip = math.radians(psi_edge_deg + lip_deg)

    # Outer dome arc from 0 to p_edge
    pts = [
        App.Vector(R_OUT * math.sin(p_edge * i / n_arc), 0, R_OUT * math.cos(p_edge * i / n_arc))
        for i in range(n_arc + 1)
    ]
    # Step down at p_edge to R_MID for lap tongue out to p_lip
    pts.append(App.Vector(R_MID * math.sin(p_edge), 0, R_MID * math.cos(p_edge)))
    for i in range(1, 6):
        ang = p_edge + (p_lip - p_edge) * i / 5.0
        pts.append(App.Vector(R_MID * math.sin(ang), 0, R_MID * math.cos(ang)))
    # Inner face down from p_lip back to axis (flat strengthened hub boss inside r<=35mm)
    for i in range(n_arc + 6):
        ang = p_lip * (1.0 - i / float(n_arc + 5))
        r_cur = R_IN
        # Slightly thicken inner hub zone (r <= 34 mm -> psi <= 5.5 deg) inward by 3 mm for bearing pocket depth
        if r_cur * math.sin(ang) <= 34.0:
            z_hub = R_IN - 2.5
            pts.append(App.Vector(r_cur * math.sin(ang), 0, min(z_hub, r_cur * math.cos(ang))))
        else:
            pts.append(App.Vector(R_IN * math.sin(ang), 0, R_IN * math.cos(ang)))
    pts.append(pts[0])
    edges = [Part.makeLine(a, b) for a, b in zip(pts[:-1], pts[1:]) if (a - b).Length > 1e-6]
    face = Part.Face(Part.Wire(edges))
    cap = face.revolve(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 360.0)

    # Cut 61902-2RS1 bearing pocket (Ø28 H7 mm x 7.5 mm deep from inside face) + Ø20 center bore
    bore_20 = Part.makeCylinder(10.0, 40.0, App.Vector(0, 0, R_IN - 15.0))
    pocket_28 = Part.makeCylinder(14.0, 10.0, App.Vector(0, 0, R_IN - 4.0))
    cap = cap.cut(bore_20).cut(pocket_28)

    # 6x M4 bolt holes on Ø52 mm PCD for 35T output gear / metal reinforcement washer
    for k in range(6):
        ang = math.radians(k * 60.0)
        hx, hy = 26.0 * math.cos(ang), 26.0 * math.sin(ang)
        cap = cap.cut(Part.makeCylinder(M4_CLEAR_R, 40.0, App.Vector(hx, hy, R_IN - 15.0)))

    # 12x radial M4 holes along the stepped perimeter lap lip (psi = 17.2 deg)
    p_bolt = math.radians(psi_edge_deg + lip_deg * 0.5)
    for k in range(12):
        az = math.radians(k * 30.0)
        dir_v = App.Vector(math.sin(p_bolt) * math.cos(az), math.sin(p_bolt) * math.sin(az), math.cos(p_bolt))
        p0 = dir_v * (R_IN - 10.0)
        cap = cap.cut(Part.makeCylinder(M4_CLEAR_R, 30.0, p0, dir_v))

    return cap


def make_gore_tile(psi1_deg, psi2_deg, alpha_deg=30.0, lip_deg=2.4, azimuth_lip_deg=2.45, has_window=False):
    """Curved shell tile with stepped 15mm male/female lap flanges and M4 bolt holes."""
    # Main body: r from R_IN to R_OUT, psi1..psi2, alpha width
    body = make_spherical_shell_wedge(psi1_deg, psi2_deg, alpha_deg, R_IN, R_OUT)

    # Male tongue on high-psi side (r: R_IN..R_MID, psi2..psi2+lip_deg)
    t_psi = make_spherical_shell_wedge(psi2_deg - 0.1, psi2_deg + lip_deg, alpha_deg - 0.2, R_IN, R_MID)
    # Female recess on low-psi side (r: R_IN..R_MID, psi1..psi1+lip_deg)
    r_psi = make_spherical_shell_wedge(psi1_deg - 0.1, psi1_deg + lip_deg, alpha_deg + 1.0, R_IN - 0.5, R_MID)

    # Male tongue on +alpha side (r: R_IN..R_MID, rotated by +alpha/2 + azimuth_lip_deg/2)
    t_az = make_spherical_shell_wedge(psi1_deg + 0.1, psi2_deg - 0.1, azimuth_lip_deg + 0.2, R_IN, R_MID)
    t_az.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), (alpha_deg + azimuth_lip_deg) / 2.0 - 0.1)

    # Female recess on -alpha side (r: R_IN..R_MID)
    r_az = make_spherical_shell_wedge(psi1_deg - 0.5, psi2_deg + 0.5, azimuth_lip_deg + 0.2, R_IN - 0.5, R_MID)
    r_az.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -(alpha_deg - azimuth_lip_deg) / 2.0 - 0.05)

    part = body.fuse(t_psi).fuse(t_az).cut(r_psi).cut(r_az)

    if has_window:
        # Cut central optical viewport for 2.5mm curved polycarbonate strip (keeps 14mm border frame)
        win = make_spherical_shell_wedge(psi1_deg + 2.6, psi2_deg - 2.6, alpha_deg - 6.0, R_IN - 2.0, R_OUT + 2.0)
        # Stepped inner frame seat for 2.5mm PC insert (r: R_MID..R_OUT, extra 5mm border)
        seat = make_spherical_shell_wedge(psi1_deg + 1.6, psi2_deg - 1.6, alpha_deg - 3.6, R_OUT - 2.8, R_OUT + 1.0)
        part = part.cut(win).cut(seat)

    # Cut radial M4 bolt holes along psi lap flanges (2 bolts per seam)
    for p_b in [psi1_deg + lip_deg * 0.5, psi2_deg + lip_deg * 0.5]:
        for az_b in [-alpha_deg * 0.28, alpha_deg * 0.28]:
            pb, ab = math.radians(p_b), math.radians(az_b)
            dv = App.Vector(math.sin(pb) * math.cos(ab), math.sin(pb) * math.sin(ab), math.cos(pb))
            part = part.cut(Part.makeCylinder(M4_CLEAR_R, 30.0, dv * (R_IN - 10.0), dv))

    # Cut radial M4 bolt holes along azimuth lap flanges (2 bolts per meridian seam)
    for p_b in [psi1_deg + (psi2_deg - psi1_deg) * 0.3, psi1_deg + (psi2_deg - psi1_deg) * 0.7]:
        for az_b in [-(alpha_deg * 0.5 - azimuth_lip_deg * 0.5), (alpha_deg * 0.5 + azimuth_lip_deg * 0.5)]:
            pb, ab = math.radians(p_b), math.radians(az_b)
            dv = App.Vector(math.sin(pb) * math.cos(ab), math.sin(pb) * math.sin(ab), math.cos(pb))
            part = part.cut(Part.makeCylinder(M4_CLEAR_R, 30.0, dv * (R_IN - 10.0), dv))

    return part


def orient_flat_for_printing(shape):
    """Rotate spherical tile so its radial centroid aligns with +Z (concave down / flattest bed footprint)."""
    bb = shape.BoundBox
    cm = shape.Solids[0].CenterOfMass if len(shape.Solids) == 1 else bb.Center
    vec = App.Vector(cm.x, cm.y, cm.z)
    if vec.Length > 1e-3:
        vec.normalize()
        rot = App.Rotation(vec, App.Vector(0, 0, 1))
        placed = shape.copy()
        placed.rotate(App.Vector(0, 0, 0), rot.Axis, math.degrees(rot.Angle))
        bb2 = placed.BoundBox
        placed.translate(App.Vector(-bb2.Center.x, -bb2.Center.y, -bb2.ZMin))
        return placed
    return shape


def export_part(name, shape, qty):
    flat = orient_flat_for_printing(shape)
    if len(flat.Solids) == 1:
        flat = flat.Solids[0]
    stl_path = os.path.join(OUT_DIR, f"{name}.stl")
    step_path = os.path.join(OUT_DIR, f"{name}.step")
    m = MeshPart.meshFromShape(Shape=flat, LinearDeflection=0.08, AngularDeflection=0.2, Relative=False)
    m.write(stl_path)
    flat.exportStep(step_path)
    m_chk = Mesh.Mesh(stl_path)
    bb = flat.BoundBox
    fits_220 = (bb.XLength <= 220.0 and bb.YLength <= 220.0)
    print(f"{name:30s} | Qty={qty:2d} | Valid={flat.isValid()} | ClosedMesh={m_chk.isSolid()} | Vol={flat.Volume/1000.0:6.1f}cm3 | Box={bb.XLength:5.1f}x{bb.YLength:5.1f}x{bb.ZLength:4.1f} mm | Fits220={fits_220}")
    return {"name": name, "qty": qty, "vol_cm3": flat.Volume / 1000.0, "box": (bb.XLength, bb.YLength, bb.ZLength), "closed": m_chk.isSolid()}


def main():
    print(f"Generating 3D-printable 6.5mm segmented shell templates in {OUT_DIR}...")
    specs = [
        ("01_Polar_Cap_61902Boss", make_polar_cap(14.0, 2.2), 2),
        ("02_Band1_Gore_psi14_40p5", make_gore_tile(14.0, 40.5, 30.0), 24),
        ("03_Band2_Gore_psi40p5_65", make_gore_tile(40.5, 65.0, 30.0), 24),
        ("04_Band3_Side_psi65_82p5", make_gore_tile(65.0, 82.5, 30.0), 24),
        ("05_Camera_Band_psi82p5_97p5", make_gore_tile(82.5, 97.5, 30.0, has_window=True), 12),
        ("06_Clear_PC_Window_Insert", make_spherical_shell_wedge(84.2, 95.8, 26.2, R_OUT - 2.6, R_OUT), 12),
    ]
    results = []
    for name, shp, qty in specs:
        results.append(export_part(name, shp, qty))

    # Build a quarter-assembly STEP showcase so user can inspect staggered alignment in CAD
    p_cap = make_polar_cap(14.0, 2.2)
    g1 = make_gore_tile(14.0, 40.5, 30.0)
    g2 = make_gore_tile(40.5, 65.0, 30.0)
    g2.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 15.0)
    g3 = make_gore_tile(65.0, 82.5, 30.0)
    gcam = make_gore_tile(82.5, 97.5, 30.0, has_window=True)
    gcam.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 15.0)
    asm = Part.makeCompound([p_cap, g1, g2, g3, gcam])
    asm.exportStep(os.path.join(OUT_DIR, "Aegis700_Printable_Shell_Sample_Stack.step"))
    print("Exported Sample Stack STEP successfully!")


if __name__ == "__main__":
    main()
