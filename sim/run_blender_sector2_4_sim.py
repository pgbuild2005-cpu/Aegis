"""Blender Bullet Rigid-Body Physics Simulation for Sectors 2-4 (Y = 27m -> 62.5m)
on IIT_BOMBAY_Track.blend:
  - 0.8 ft Wedge Ramp (Cube.003 + Plane.001 at Y = 33.2..37.2 m)
  - Wrecking Zone (Active 1.5 kg boxes Cube.004..008 at Y = 44.1..50.6 m)
  - Swinging 6 kg Overhead Wrecking Ball Gantry (Y = 58.19 m)
  - Finish Line (Y = 62.5 m)
"""

import math
import os
import bpy
from mathutils import Vector, Euler

SIM_DIR = "/home/piyush/aegis_ws/sim"
MESH_DIR = os.path.join(SIM_DIR, "meshes")
TRACK_BLEND = "/home/piyush/Downloads/IIT_BOMBAY_Track.blend"
OUT_BLEND = os.path.join(SIM_DIR, "Aegis_Pendulum_IIT_Bombay_Sector2_4_Sim.blend")
RENDER_DIR = os.path.join(SIM_DIR, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)


def set_origin_to_world_point(obj, world_pt):
    mesh = obj.data
    inv = obj.matrix_world.inverted()
    local_pt = inv @ Vector(world_pt)
    for v in mesh.vertices:
        v.co -= local_pt
    mesh.update()
    obj.location = Vector(world_pt)


def make_material(name, rgba, metallic=0.2, roughness=0.4, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
    if alpha < 1.0:
        mat.blend_method = "BLEND" if hasattr(mat, "blend_method") else "HASHED"
    return mat


def import_stl(filepath, name, scale=0.001, rot_z_deg=90.0):
    bpy.ops.wm.stl_import(filepath=filepath)
    obj = bpy.context.selected_objects[0]
    obj.name = name
    obj.scale = (scale, scale, scale)
    obj.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return obj


def add_rb(obj, rb_type="ACTIVE", shape="SPHERE", mass=1.0, friction=0.7,
           restitution=0.1, lin_damp=0.04, ang_damp=0.04, col_groups=None):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.rigidbody.object_add()
    rb = obj.rigid_body
    rb.type = rb_type
    rb.collision_shape = shape
    rb.mass = mass
    rb.friction = friction
    rb.restitution = restitution
    rb.linear_damping = lin_damp
    rb.angular_damping = ang_damp
    rb.use_margin = True
    rb.collision_margin = 0.004
    if col_groups is not None:
        rb.collision_collections = col_groups
    return rb


def add_constraint(name, loc, ctype, obj1, obj2, rot_euler=(0, 0, 0), disable_col=True):
    empty = bpy.data.objects.new(name, None)
    empty.location = Vector(loc)
    empty.rotation_euler = Euler(rot_euler, "XYZ")
    bpy.context.collection.objects.link(empty)
    bpy.ops.object.select_all(action="DESELECT")
    empty.select_set(True)
    bpy.context.view_layer.objects.active = empty
    bpy.ops.rigidbody.constraint_add()
    con = empty.rigid_body_constraint
    con.type = ctype
    con.object1 = obj1
    con.object2 = obj2
    con.disable_collisions = disable_col
    return empty, con


def main():
    bpy.ops.wm.open_mainfile(filepath=TRACK_BLEND)
    scene = bpy.context.scene
    if "Sphere" in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects["Sphere"], do_unlink=True)

    N_FRAMES = 720  # 30.0 s @ 24 fps
    scene.frame_start = 1
    scene.frame_end = N_FRAMES
    scene.render.fps = 24
    scene.gravity = Vector((0.0, 0.0, -9.80665))
    if scene.rigidbody_world is None:
        bpy.ops.rigidbody.world_add()
    rbw = scene.rigidbody_world
    rbw.substeps_per_frame = 10
    rbw.solver_iterations = 24
    rbw.point_cache.frame_start = 1
    rbw.point_cache.frame_end = N_FRAMES

    GRP_WORLD_SHELL = [True] + [False] * 19
    GRP_INTERNAL = [False, True] + [False] * 18

    passive_names = [
        "Plane.002", "Cube", "Cube.001", "Cube.002", "Cube.003", "Plane.001",
        "Cone", "Cone.001", "Cube.009", "Cube.010", "Cube.011", "Cube.012"
    ]
    for pname in passive_names:
        if pname in bpy.data.objects:
            add_rb(bpy.data.objects[pname], rb_type="PASSIVE", shape="MESH",
                   friction=0.78, restitution=0.10, lin_damp=0.0, ang_damp=0.0,
                   col_groups=GRP_WORLD_SHELL)

    # Wrecking Zone Active Boxes (1.5 kg foam/cardboard)
    for bname in ("Cube.004", "Cube.005", "Cube.006", "Cube.007", "Cube.008"):
        if bname in bpy.data.objects:
            o = bpy.data.objects[bname]
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
            add_rb(o, rb_type="ACTIVE", shape="BOX", mass=1.5, friction=0.45,
                   restitution=0.25, lin_damp=0.05, ang_damp=0.05,
                   col_groups=GRP_WORLD_SHELL)

    # Overhead Swinging Wrecking Ball
    if "Cube.013" in bpy.data.objects and "Cube.014" in bpy.data.objects:
        bob = bpy.data.objects["Cube.013"]
        arm = bpy.data.objects["Cube.014"]
        bpy.ops.object.select_all(action="DESELECT")
        bob.select_set(True)
        arm.select_set(True)
        bpy.context.view_layer.objects.active = bob
        bpy.ops.object.join()
        set_origin_to_world_point(bob, (0.0, 58.191, 2.83))
        bob.rotation_euler = Euler((0.0, math.radians(34.0), 0.0), "XYZ")
        set_origin_to_world_point(bob, (
            -1.90 * math.sin(math.radians(34.0)),
            58.191,
            2.83 - 1.90 * math.cos(math.radians(34.0))
        ))
        add_rb(bob, rb_type="ACTIVE", shape="CONVEX_HULL", mass=6.0,
               friction=0.4, restitution=0.5, lin_damp=0.01, ang_damp=0.01,
               col_groups=GRP_WORLD_SHELL)
        add_constraint("Wrecking_Ball_Hinge", (0.0, 58.191, 2.83), "HINGE",
                       bpy.data.objects["Cube.012"], bob,
                       rot_euler=(math.radians(90.0), 0.0, 0.0))

    # Spawn Aegis-Sphere entering Sector 3 (X = 0.30, Y = 38.0 m) -> Wrecking Zone -> Wrecking Ball -> Finish
    spawn_x, spawn_y, spawn_z = 0.30, 38.0, 0.350
    shell_obj = import_stl(os.path.join(MESH_DIR, "aegis_shell.stl"), "Aegis_Shell_RB")
    chassis_obj = import_stl(os.path.join(MESH_DIR, "aegis_chassis.stl"), "Aegis_Chassis_RB")
    fly_obj = import_stl(os.path.join(MESH_DIR, "aegis_flywheel.stl"), "Aegis_Flywheel_RB")
    pend_obj = import_stl(os.path.join(MESH_DIR, "aegis_pendulum.stl"), "Aegis_Pendulum_RB")

    for o in (shell_obj, chassis_obj, fly_obj, pend_obj):
        o.location = Vector((spawn_x, spawn_y, spawn_z))
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)

    set_origin_to_world_point(shell_obj, (spawn_x, spawn_y, spawn_z))
    # True CoM of chassis+4 rods+freewheels+tie-frame+trunnions is ~50 mm below sphere center
    set_origin_to_world_point(chassis_obj, (spawn_x, spawn_y, spawn_z - 0.050))
    set_origin_to_world_point(fly_obj, (spawn_x, spawn_y, spawn_z + 0.199))
    # Pendulum + Dual SLA Battery CoM at z = -0.215 m below sphere center
    set_origin_to_world_point(pend_obj, (spawn_x, spawn_y, spawn_z - 0.215))

    shell_obj.data.materials.append(make_material("Polycarbonate_Clear", (0.72, 0.90, 1.0, 1.0), 0.05, 0.12, alpha=0.25))
    shell_obj.color = (0.65, 0.88, 1.0, 0.25)
    chassis_obj.data.materials.append(make_material("Chassis_Metal", (0.28, 0.32, 0.38, 1.0), 0.7, 0.35))
    chassis_obj.color = (0.28, 0.32, 0.38, 1.0)
    fly_obj.data.materials.append(make_material("Flywheel_Steel", (0.75, 0.78, 0.82, 1.0), 0.85, 0.25))
    fly_obj.color = (0.85, 0.65, 0.20, 1.0)
    pend_obj.data.materials.append(make_material("Pendulum_SLA", (0.14, 0.16, 0.20, 1.0), 0.3, 0.45))
    pend_obj.color = (0.85, 0.20, 0.15, 1.0)

    add_rb(shell_obj, rb_type="ACTIVE", shape="SPHERE", mass=3.5, friction=0.85,
           restitution=0.06, lin_damp=0.03, ang_damp=0.03, col_groups=GRP_WORLD_SHELL)
    add_rb(chassis_obj, rb_type="ACTIVE", shape="SPHERE", mass=2.4, friction=0.1,
           restitution=0.0, lin_damp=0.05, ang_damp=0.15, col_groups=GRP_INTERNAL)
    add_rb(fly_obj, rb_type="ACTIVE", shape="CYLINDER", mass=2.4, friction=0.1,
           restitution=0.0, lin_damp=0.02, ang_damp=0.05, col_groups=GRP_INTERNAL)
    add_rb(pend_obj, rb_type="ACTIVE", shape="BOX", mass=6.2, friction=0.1,
           restitution=0.0, lin_damp=0.05, ang_damp=0.25, col_groups=GRP_INTERNAL)

    _, con_drive = add_constraint(
        "Pendulum_Drive_Motor", (spawn_x, spawn_y, spawn_z), "MOTOR",
        chassis_obj, shell_obj, rot_euler=(0.0, 0.0, 0.0)
    )
    con_drive.use_motor_ang = True
    con_drive.motor_ang_target_velocity = 5.80
    con_drive.motor_ang_max_impulse = 1.95

    add_constraint(
        "Chassis_Center_Hinge", (spawn_x, spawn_y, spawn_z), "HINGE",
        shell_obj, chassis_obj, rot_euler=(0.0, math.radians(90.0), 0.0)
    )

    _, con_pend = add_constraint(
        "Pendulum_Pivot_Hinge", (spawn_x, spawn_y, spawn_z - 0.055), "GENERIC_SPRING",
        chassis_obj, pend_obj, rot_euler=(0.0, math.radians(90.0), 0.0)
    )
    con_pend.use_limit_lin_x = True; con_pend.limit_lin_x_lower = 0.0; con_pend.limit_lin_x_upper = 0.0
    con_pend.use_limit_lin_y = True; con_pend.limit_lin_y_lower = 0.0; con_pend.limit_lin_y_upper = 0.0
    con_pend.use_limit_lin_z = True; con_pend.limit_lin_z_lower = 0.0; con_pend.limit_lin_z_upper = 0.0
    con_pend.use_limit_ang_x = True; con_pend.limit_ang_x_lower = 0.0; con_pend.limit_ang_x_upper = 0.0
    con_pend.use_limit_ang_y = True; con_pend.limit_ang_y_lower = 0.0; con_pend.limit_ang_y_upper = 0.0
    con_pend.use_limit_ang_z = True
    con_pend.limit_ang_z_lower = -math.radians(60.0)
    con_pend.limit_ang_z_upper = math.radians(60.0)
    con_pend.use_spring_ang_z = True
    con_pend.spring_stiffness_ang_z = 30.0
    con_pend.spring_damping_ang_z = 4.0

    _, con_fly = add_constraint(
        "Flywheel_Yaw_Motor", (spawn_x, spawn_y, spawn_z + 0.199), "MOTOR",
        chassis_obj, fly_obj, rot_euler=(0.0, math.radians(-90.0), 0.0)
    )
    con_fly.use_motor_ang = True
    con_fly.motor_ang_target_velocity = 0.0
    con_fly.motor_ang_max_impulse = 1.15
    add_constraint(
        "Flywheel_Z_Hinge", (spawn_x, spawn_y, spawn_z + 0.199), "HINGE",
        chassis_obj, fly_obj, rot_euler=(0.0, 0.0, 0.0)
    )

    def x_target(y):
        if y < 44.5:
            return 0.30   # Clip Cube.004 edge cleanly without getting wedged
        if y < 48.0:
            return 0.25   # Knock Cube.006/Cube.008 edges & start centering
        return 0.00       # Center cleanly between gantry posts (+/-2.0m) & Finish Line

    ctrl_frames = list(range(1, N_FRAMES + 1, 8))
    fly_cmds = {f: 0.0 for f in ctrl_frames}
    best_s_score = -1e9
    best_s_cmds = dict(fly_cmds)
    for _pass in range(8):
        if con_fly.id_data.animation_data:
            con_fly.id_data.animation_data_clear()
        for f in ctrl_frames:
            con_fly.motor_ang_target_velocity = fly_cmds[f]
            con_fly.keyframe_insert("motor_ang_target_velocity", frame=f)
        bpy.ops.ptcache.free_bake_all()
        bpy.ops.ptcache.bake_all(bake=True)

        xs, ys, zs, yaws = [], [], [], []
        for f in ctrl_frames:
            scene.frame_set(f)
            bpy.context.view_layer.update()
            p = shell_obj.matrix_world.translation
            xs.append(p.x); ys.append(p.y); zs.append(p.z)
            fwd = chassis_obj.matrix_world.to_3x3() @ Vector((0.0, 1.0, 0.0))
            yaws.append(math.atan2(-fwd.x, fwd.y))

        on_track_y = max((y for y, z in zip(ys, zs) if z > 0.15), default=0.0)
        fell_early = (zs[-1] < 0.1 and on_track_y < 62.5)
        score = min(64.0, on_track_y) - 1.5 * abs(xs[-1]) - (100.0 if fell_early else 0.0)
        if score > best_s_score:
            best_s_score = score
            best_s_cmds = dict(fly_cmds)

        for i in range(len(ctrl_frames) - 1):
            f = ctrl_frames[i]
            if zs[i] < 0.15:
                continue
            x_err = x_target(ys[i] + 2.0) - xs[i]
            vx = (xs[min(i + 1, len(xs) - 1)] - xs[i]) / 0.333
            yaw_dot = (yaws[i] - yaws[max(0, i - 1)]) / 0.333
            yaw_des = max(-0.42, min(0.42, -0.35 * x_err + 0.30 * vx))
            delta = max(-35.0, min(35.0, 58.0 * (yaw_des - yaws[i]) - 20.0 * yaw_dot))
            fly_cmds[f] = max(-94.25, min(94.25, 0.55 * fly_cmds[f] + delta))
        print(f"Pass {_pass+1}: Y_end={ys[-1]:.2f} m, X_end={xs[-1]:.2f} m, Z_end={zs[-1]:.2f} m (score={score:.1f})")

    fly_cmds = best_s_cmds
    if con_fly.id_data.animation_data:
        con_fly.id_data.animation_data_clear()
    for f in ctrl_frames:
        con_fly.motor_ang_target_velocity = fly_cmds[f]
        con_fly.keyframe_insert("motor_ang_target_velocity", frame=f)
    bpy.ops.ptcache.free_bake_all()
    bpy.ops.ptcache.bake_all(bake=True)

    print("\nFrame | Time(s) | Shell X | Shell Y | Shell Z | ChassisPitch | PendTilt | WreckBall X")
    for f in range(1, N_FRAMES + 1, 24):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        pos = shell_obj.matrix_world.translation
        up_c = chassis_obj.matrix_world.to_3x3() @ Vector((0.0, 0.0, 1.0))
        ch_tilt = math.degrees(math.atan2(up_c.y, up_c.z))
        up_p = pend_obj.matrix_world.to_3x3() @ Vector((0.0, 0.0, 1.0))
        p_tilt = math.degrees(math.atan2(up_p.y, up_p.z))
        wb_pos = bpy.data.objects["Cube.013"].matrix_world.translation if "Cube.013" in bpy.data.objects else Vector()
        print(f"{f:5d} | {(f-1)/24.0:7.1f} | {pos.x:7.3f} | {pos.y:7.3f} | {pos.z:7.3f} | {ch_tilt:12.2f} | {p_tilt:8.2f} | {wb_pos.x:11.3f}")

    for bname in ("Cube.004", "Cube.005", "Cube.006", "Cube.007", "Cube.008"):
        if bname in bpy.data.objects:
            scene.frame_set(1)
            p0 = bpy.data.objects[bname].matrix_world.translation.copy()
            scene.frame_set(N_FRAMES)
            p1 = bpy.data.objects[bname].matrix_world.translation.copy()
            print(f"Box {bname}: moved {(p1 - p0).length:.3f} m")

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("Saved Sector 2-4 blend:", OUT_BLEND)

    cam_data = bpy.data.cameras.new("SimCam")
    cam_obj = bpy.data.objects.new("SimCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.color_type = "OBJECT"
    scene.render.resolution_x = 800
    scene.render.resolution_y = 450

    targets = [("04_wrecking_zone", None), ("05_gantry_finish", None)]
    for f in range(1, N_FRAMES + 1, 4):
        scene.frame_set(f)
        y = shell_obj.matrix_world.translation.y
        if targets[0][1] is None and y >= 45.2:
            targets[0] = ("04_wrecking_zone", f)
        if targets[1][1] is None and y >= 58.0:
            targets[1] = ("05_gantry_finish", f)

    for label, frame in targets:
        if frame is None:
            continue
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        p = shell_obj.matrix_world.translation
        cam_obj.location = Vector((p.x + 2.8, p.y - 3.6, p.z + 1.6))
        direction = (p + Vector((0, 0.5, 0.1))) - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(RENDER_DIR, f"{label}.png")
        bpy.ops.render.render(write_still=True)
        print("Rendered:", scene.render.filepath, "at Y =", round(p.y, 2))


if __name__ == "__main__":
    main()
