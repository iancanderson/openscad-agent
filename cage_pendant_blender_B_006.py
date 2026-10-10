"""
Cage Pendant — Blender Python script (Agent B iteration 006)
Focus: Maximum finger visibility from standard 3/4 viewing angle.
Changes from B_005:
- Made fingers extend 12-15mm outward (very dramatic)
- Increased finger base radius to 4.0+ for better connection
- Lowered threshold slightly to 0.5 for smoother finger-to-puddle merge
- Added more organic undulation to finger paths
- Fingers droop more at tips for melting/flowing look
- Made puddle slightly thicker for more mass
- Enhanced drip streams with larger beads
"""

import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix

# ── Parameters ──────────────────────────────────────────────
WIDTH = 25      # mm
HEIGHT = 40     # mm
COLS = 5
ROWS = 8
BAR_RADIUS = 0.65

RIBBON_TURNS = 1.5
RIBBON_RADIUS = 1.1

LOOP_MAJOR_R = 2.5
LOOP_MINOR_R = 0.7

CUBE_W = 4.5
CUBE_H = 2.0
CUBE_D = 2.5

dx = WIDTH / (COLS - 1)
dz = HEIGHT / (ROWS - 1)


def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for block in bpy.data.meshes:
        if block.users == 0:
            bpy.data.meshes.remove(block)
    for block in bpy.data.curves:
        if block.users == 0:
            bpy.data.curves.remove(block)


def create_bar(p1, p2, radius=BAR_RADIUS, name="bar"):
    curve_data = bpy.data.curves.new(name=name, type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.resolution_u = 8
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 4
    curve_data.use_fill_caps = True
    spline = curve_data.splines.new('POLY')
    spline.points.add(1)
    spline.points[0].co = (*p1, 1)
    spline.points[1].co = (*p2, 1)
    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.collection.objects.link(obj)
    return obj


def create_grid():
    bars = []
    for i in range(COLS):
        x = i * dx
        bars.append(create_bar((x, 0, 0), (x, 0, HEIGHT), name=f"vbar_{i}"))
    for j in range(ROWS):
        z = j * dz
        bars.append(create_bar((0, 0, z), (WIDTH, 0, z), name=f"hbar_{j}"))
    return bars


def create_hanging_loop():
    bpy.ops.mesh.primitive_torus_add(
        align='WORLD',
        location=(WIDTH / 2, 0, HEIGHT + LOOP_MAJOR_R + 1.2),
        major_radius=LOOP_MAJOR_R,
        minor_radius=LOOP_MINOR_R,
        major_segments=32,
        minor_segments=12,
    )
    torus = bpy.context.active_object
    torus.name = "hanging_loop"
    post = create_bar(
        (WIDTH / 2, 0, HEIGHT),
        (WIDTH / 2, 0, HEIGHT + 1.5),
        radius=0.8,
        name="loop_post"
    )
    return [torus, post]


def create_ribbon():
    cx = WIDTH / 2
    cy = 0
    amp_x = WIDTH / 2 + 2.5
    amp_y = 5.5

    def smoothstep(edge0, edge1, x):
        t = max(0, min(1, (x - edge0) / (edge1 - edge0)))
        return t * t * (3 - 2 * t)

    steps = 300
    points = []
    for i in range(steps + 1):
        t = i / steps
        z = HEIGHT * 0.95 * (1 - t) + HEIGHT * 0.02
        angle = t * RIBBON_TURNS * 2 * math.pi
        wave_blend = smoothstep(0.68, 0.90, t)
        wave_x = wave_blend * (math.sin((t - 0.68) / 0.32 * 3 * math.pi) * 3.0
                  + math.sin((t - 0.68) / 0.32 * 1.5 * math.pi) * 1.5)
        wave_z = wave_blend * math.sin((t - 0.68) / 0.32 * 380 * math.pi / 180) * 1.2
        spread = 1 + wave_blend * 0.2
        droop = smoothstep(0.92, 1.0, t) * 4.0
        taper = 1.0 - smoothstep(0.90, 1.0, t) * 0.4
        x = cx + amp_x * spread * math.sin(angle) + wave_x
        y = cy + amp_y * math.cos(angle)
        z_final = z + wave_z - droop
        points.append((Vector((x, y, z_final)), taper))

    n_ring = 12
    rw = RIBBON_RADIUS * 1.2
    rt = RIBBON_RADIUS * 0.55
    verts = []
    faces = []

    for i, (center, taper) in enumerate(points):
        if i < len(points) - 1:
            tangent = points[i + 1][0] - center
        else:
            tangent = center - points[i - 1][0]
        tangent.normalize()
        if abs(tangent.z) < 0.99:
            up = Vector((0, 0, 1))
        else:
            up = Vector((1, 0, 0))
        normal = tangent.cross(up).normalized()
        binormal = tangent.cross(normal).normalized()
        for k in range(n_ring):
            a = 2 * math.pi * k / n_ring
            offset = normal * (rt * taper * math.cos(a)) + binormal * (rw * taper * math.sin(a))
            verts.append(center + offset)

    for i in range(len(points) - 1):
        for k in range(n_ring):
            k_next = (k + 1) % n_ring
            v0 = i * n_ring + k
            v1 = i * n_ring + k_next
            v2 = (i + 1) * n_ring + k_next
            v3 = (i + 1) * n_ring + k
            faces.append((v0, v1, v2, v3))

    center_idx = len(verts)
    verts.append(points[0][0])
    for k in range(n_ring):
        k_next = (k + 1) % n_ring
        faces.append((center_idx, k_next, k))
    center_idx = len(verts)
    verts.append(points[-1][0])
    last_ring = (len(points) - 1) * n_ring
    for k in range(n_ring):
        k_next = (k + 1) % n_ring
        faces.append((center_idx, last_ring + k, last_ring + k_next))

    mesh = bpy.data.meshes.new("ribbon_mesh")
    mesh.from_pydata([(v.x, v.y, v.z) for v in verts], [], faces)
    mesh.update()
    ribbon_obj = bpy.data.objects.new("ribbon", mesh)
    bpy.context.collection.objects.link(ribbon_obj)
    for poly in ribbon_obj.data.polygons:
        poly.use_smooth = True
    return [ribbon_obj]


def create_accent_cube():
    px = WIDTH * 0.72
    pz = HEIGHT - dz * 0.8
    stem_len = 3.5
    stem = create_bar(
        (px, 0, pz), (px, -stem_len + 1, pz),
        radius=0.4, name="cube_stem"
    )
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(px, -stem_len, pz),
        scale=(CUBE_W, CUBE_D, CUBE_H)
    )
    cube = bpy.context.active_object
    cube.name = "accent_cube"
    subsurf = cube.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 2
    subsurf.render_levels = 2
    return [stem, cube]


def make_finger(mball, start_x, start_y, start_z, angle_deg, length,
                base_rad, n_steps=8, droop=1.5, wave_amp=0.6):
    """Create a finger extension: chain of shrinking ellipsoid metaballs
    with organic waviness and tip droop for a melting look."""
    angle = math.radians(angle_deg)
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)

    for i in range(n_steps):
        t = i / max(n_steps - 1, 1)

        dist = length * t
        # Organic waviness perpendicular to finger
        wave = math.sin(t * math.pi * 2.2 + 0.3) * wave_amp * (1 - t * 0.6)

        x = start_x + cos_a * dist - sin_a * wave
        y = start_y + sin_a * dist + cos_a * wave
        # Droop at tip: gentle parabolic curve
        z = start_z - t * t * droop

        # Smooth taper with gentle cubic curve
        taper = (1 - t) ** 1.2
        rad = base_rad * max(taper, 0.05)

        # Ellipsoid dimensions
        elem = mball.elements.new()
        elem.co = (x, y, z)
        elem.radius = rad
        elem.type = 'ELLIPSOID'
        elem.size_x = 0.85 + 0.25 * (1 - t)   # along finger
        elem.size_y = 0.50 + 0.20 * (1 - t)   # width
        elem.size_z = 0.35 + 0.20 * (1 - t)   # height (flat)


def create_drip_blob():
    """Create organic drip blob — v6 with dramatically visible fingers
    and rich organic character, optimized for standard 3/4 viewing angle."""
    mball = bpy.data.metaballs.new("drip_mball")
    mball.resolution = 0.25
    mball.render_resolution = 0.12
    mball.threshold = 0.5    # smooth merging for organic look

    cx = WIDTH * 0.46
    pz = -4.0

    # ════════════════════════════════════════════════════════
    # MAIN PUDDLE — wide flat organic mass
    # ════════════════════════════════════════════════════════
    # Core
    elem = mball.elements.new()
    elem.co = (cx, 0, pz)
    elem.radius = 6.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 3.5
    elem.size_y = 2.2
    elem.size_z = 0.55

    # Right offset mass
    elem = mball.elements.new()
    elem.co = (cx + 2.5, -0.5, pz - 0.1)
    elem.radius = 4.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 2.2
    elem.size_y = 1.6
    elem.size_z = 0.50

    # Left offset mass
    elem = mball.elements.new()
    elem.co = (cx - 2.5, 0.3, pz - 0.05)
    elem.radius = 3.8
    elem.type = 'ELLIPSOID'
    elem.size_x = 2.0
    elem.size_y = 1.4
    elem.size_z = 0.48

    # Front-center mass
    elem = mball.elements.new()
    elem.co = (cx + 0.5, -1.5, pz - 0.08)
    elem.radius = 3.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.5
    elem.size_y = 1.3
    elem.size_z = 0.42

    # ════════════════════════════════════════════════════════
    # DRIP STREAMS — visible thin streams from grid bottom
    # ════════════════════════════════════════════════════════
    drip_configs = [
        (0.22, 0.0, 0.50),
        (0.35, 0.0, 0.70),
        (0.48, 0.0, 1.00),   # center - thickest
        (0.62, 0.0, 0.75),
        (0.75, 0.0, 0.55),
    ]

    for x_frac, y_off, thick in drip_configs:
        x = WIDTH * x_frac
        # Drip chain: from grid bottom to puddle
        for i in range(7):
            t = i / 6.0
            z = 0.3 - t * 3.8
            # Widens toward puddle
            r = thick * (0.45 + t * 0.65)
            elem = mball.elements.new()
            elem.co = (x, y_off, z)
            elem.radius = r
            elem.type = 'BALL'

        # Hanging bead at grid bottom
        elem = mball.elements.new()
        elem.co = (x, y_off, 0.5)
        elem.radius = thick * 0.5
        elem.type = 'BALL'

    # Wider transition where drips meet puddle
    for x_frac, y_off, thick in drip_configs:
        x = WIDTH * x_frac
        elem = mball.elements.new()
        elem.co = (x, y_off, -3.0)
        elem.radius = thick * 2.8
        elem.type = 'BALL'

    # ════════════════════════════════════════════════════════
    # FINGER EXTENSIONS — 5 dramatic fingers radiating outward
    # ════════════════════════════════════════════════════════

    # Finger 1: Left-forward (~210 deg) — LONGEST, most dramatic
    # This finger extends toward the viewer's left, highly visible
    make_finger(mball, cx - 3.0, -0.8, pz - 0.1,
                angle_deg=205, length=12.0, base_rad=4.0,
                n_steps=9, droop=1.8, wave_amp=0.7)

    # Finger 2: Right (~350 deg) — second longest
    make_finger(mball, cx + 3.5, -0.3, pz - 0.12,
                angle_deg=-10, length=11.0, base_rad=3.8,
                n_steps=8, droop=1.5, wave_amp=0.6)

    # Finger 3: Back-left (~130 deg)
    make_finger(mball, cx - 1.5, 1.5, pz - 0.05,
                angle_deg=130, length=8.5, base_rad=3.2,
                n_steps=7, droop=1.2, wave_amp=0.5)

    # Finger 4: Right-back (~50 deg)
    make_finger(mball, cx + 2.5, 1.2, pz - 0.08,
                angle_deg=50, length=8.0, base_rad=3.0,
                n_steps=7, droop=1.2, wave_amp=0.5)

    # Finger 5: Forward (~270 deg, straight toward viewer)
    make_finger(mball, cx + 0.5, -1.5, pz - 0.12,
                angle_deg=-85, length=8.0, base_rad=3.0,
                n_steps=7, droop=1.5, wave_amp=0.5)

    # ── Mini-nubs: short organic branches ──
    make_finger(mball, cx - 4.5, 0.3, pz - 0.05,
                angle_deg=175, length=4.0, base_rad=2.0,
                n_steps=4, droop=0.5, wave_amp=0.3)
    make_finger(mball, cx + 5.0, 0.0, pz - 0.08,
                angle_deg=-30, length=3.5, base_rad=1.8,
                n_steps=4, droop=0.5, wave_amp=0.3)
    make_finger(mball, cx - 0.5, 2.0, pz - 0.03,
                angle_deg=95, length=3.0, base_rad=1.8,
                n_steps=3, droop=0.4, wave_amp=0.3)
    make_finger(mball, cx - 2.0, -2.0, pz - 0.1,
                angle_deg=240, length=3.5, base_rad=1.8,
                n_steps=4, droop=0.6, wave_amp=0.3)

    # ════════════════════════════════════════════════════════
    # SURFACE VARIATION — organic lumps, bumps, texture
    # ════════════════════════════════════════════════════════
    random.seed(42)
    # Puddle body lumps
    for _ in range(14):
        rx = cx + random.uniform(-5, 5)
        ry = random.uniform(-2, 2)
        rz = pz + random.uniform(-0.4, 0.4)
        rr = random.uniform(0.8, 2.0)
        elem = mball.elements.new()
        elem.co = (rx, ry, rz)
        elem.radius = rr
        elem.type = 'BALL'

    # Raised bumps on top for organic lumpiness
    random.seed(77)
    for _ in range(8):
        rx = cx + random.uniform(-4, 4)
        ry = random.uniform(-1.5, 1.5)
        rz = pz + 0.6 + random.uniform(0, 0.4)
        rr = random.uniform(0.5, 1.2)
        elem = mball.elements.new()
        elem.co = (rx, ry, rz)
        elem.radius = rr
        elem.type = 'BALL'

    # Scatter along finger directions for texture continuity
    random.seed(123)
    for _ in range(10):
        ang = random.uniform(0, 360)
        dist = random.uniform(4, 8)
        rx = cx + dist * math.cos(math.radians(ang))
        ry = dist * math.sin(math.radians(ang))
        rz = pz - random.uniform(0.1, 0.7)
        rr = random.uniform(0.6, 1.3)
        elem = mball.elements.new()
        elem.co = (rx, ry, rz)
        elem.radius = rr
        elem.type = 'BALL'

    mball_obj = bpy.data.objects.new("drip_blob", mball)
    bpy.context.collection.objects.link(mball_obj)
    return [mball_obj]


def convert_all_to_mesh():
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.convert(target='MESH')


def join_all():
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.join()
    return bpy.context.active_object


def export_stl(filepath):
    bpy.ops.wm.stl_export(
        filepath=filepath,
        export_selected_objects=False,
        ascii_format=False,
    )


def render_preview(filepath, resolution_x=800, resolution_y=600):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = resolution_x
    scene.render.resolution_y = resolution_y
    scene.render.filepath = filepath
    scene.render.image_settings.file_format = 'PNG'

    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = 50
    cam = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    cam.location = (70, -60, 30)
    direction = Vector((WIDTH/2, 0, HEIGHT/2)) - cam.location
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam.rotation_euler = rot_quat.to_euler()

    light_data = bpy.data.lights.new("Light", type='SUN')
    light_data.energy = 3
    light = bpy.data.objects.new("Light", light_data)
    light.location = (30, -30, 50)
    light.rotation_euler = (math.radians(30), 0, math.radians(30))
    bpy.context.collection.objects.link(light)

    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get('Background')
    if bg_node:
        bg_node.inputs[0].default_value = (0.95, 0.93, 0.85, 1)
    scene.world = world

    bpy.ops.render.render(write_still=True)


# ── Main ─────────────────────────────────────────────────────
if __name__ == "__main__":
    import os
    import sys

    base_dir = os.path.dirname(os.path.abspath(__file__))
    clear_scene()

    print("Creating grid...")
    grid_bars = create_grid()
    print("Creating hanging loop...")
    loop_parts = create_hanging_loop()
    print("Creating ribbon helix...")
    ribbon_parts = create_ribbon()
    print("Creating accent cube...")
    cube_parts = create_accent_cube()
    print("Creating drip blob...")
    blob_parts = create_drip_blob()

    print("Converting to mesh...")
    convert_all_to_mesh()
    print("Joining objects...")
    pendant = join_all()
    pendant.name = "cage_pendant"

    stl_path = os.path.join(base_dir, "cage_pendant_blender_001.stl")
    print(f"Exporting STL: {stl_path}")
    export_stl(stl_path)

    png_path = os.path.join(base_dir, "cage_pendant_blender_001.png")
    print(f"Rendering preview: {png_path}")
    render_preview(png_path)

    blend_path = os.path.join(base_dir, "cage_pendant_blender_001.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"Saved: {blend_path}")
    print("Done!")
