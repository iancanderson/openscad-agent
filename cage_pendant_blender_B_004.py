"""
Cage Pendant — Blender Python script (Agent B iteration 004)
Focus: Dramatically more visible finger extensions, splat-like puddle.
Changes from B_003:
- Higher threshold (0.7) so fingers stay distinct, not swallowed by puddle
- Smaller main puddle radius so fingers protrude more
- Much thicker finger bases (radius 4+) so they are visible after metaball smoothing
- More gradual taper with more chain links per finger
- Fingers are thicker in Z (not paper-thin) for visibility in side views
- Added wavy undulation to finger paths for organic feel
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
RIBBON_RADIUS = 1.1     # cross-section radius

LOOP_MAJOR_R = 2.5
LOOP_MINOR_R = 0.7

CUBE_W = 4.5
CUBE_H = 2.0
CUBE_D = 2.5

dx = WIDTH / (COLS - 1)
dz = HEIGHT / (ROWS - 1)


def clear_scene():
    """Remove all objects from scene."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for block in bpy.data.meshes:
        if block.users == 0:
            bpy.data.meshes.remove(block)
    for block in bpy.data.curves:
        if block.users == 0:
            bpy.data.curves.remove(block)


def create_bar(p1, p2, radius=BAR_RADIUS, name="bar"):
    """Create a cylindrical bar between two points using a curve with bevel."""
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
    """Create the single-layer flat grid at y=0."""
    bars = []
    for i in range(COLS):
        x = i * dx
        bars.append(create_bar((x, 0, 0), (x, 0, HEIGHT), name=f"vbar_{i}"))
    for j in range(ROWS):
        z = j * dz
        bars.append(create_bar((0, 0, z), (WIDTH, 0, z), name=f"hbar_{j}"))
    return bars


def create_hanging_loop():
    """Create a torus loop at the top."""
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
    """Create the helical ribbon as a mesh tube along a helix path."""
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
    """Create a small rounded cube on a thin stem, upper-right area."""
    px = WIDTH * 0.72
    pz = HEIGHT - dz * 0.8
    stem_len = 3.5

    stem = create_bar(
        (px, 0, pz),
        (px, -stem_len + 1, pz),
        radius=0.4,
        name="cube_stem"
    )

    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(px, -stem_len, pz),
        scale=(CUBE_W, CUBE_D, CUBE_H)
    )
    cube = bpy.context.active_object
    cube.name = "accent_cube"

    subsurf = cube.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 2
    subsurf.render_levels = 2

    return [stem, cube]


def make_finger(mball, cx, cy, cz, angle_deg, length, base_rad, steps=7):
    """Create a finger extension as a chain of shrinking metaball elements.
    angle_deg: direction in XY plane (0=+X, 90=+Y)
    length: total reach of finger
    base_rad: starting radius
    steps: number of chain links
    """
    angle = math.radians(angle_deg)
    dx = math.cos(angle)
    dy = math.sin(angle)

    for i in range(steps):
        t = i / (steps - 1)  # 0 to 1
        # Position along the finger
        dist = length * t
        # Slight Z droop at tip
        z_droop = t * t * 1.0
        # Organic waviness
        wave = math.sin(t * math.pi * 2.5) * 0.3 * (1 - t)

        x = cx + dx * dist + dy * wave
        y = cy + dy * dist - dx * wave
        z = cz - z_droop

        # Radius tapers: cubic falloff for organic look
        taper = (1 - t) ** 1.5
        rad = base_rad * max(taper, 0.08)

        # Ellipsoid shape: elongated along finger direction, flat in Z
        sx_along = 0.8 + 0.3 * (1 - t)  # slightly longer along direction
        sz_flat = 0.3 + 0.15 * (1 - t)   # flat but not paper-thin

        elem = mball.elements.new()
        elem.co = (x, y, z)
        elem.radius = rad
        elem.type = 'ELLIPSOID'
        # Orient ellipsoid roughly along the finger direction
        elem.size_x = sx_along
        elem.size_y = 0.5 + 0.2 * (1 - t)
        elem.size_z = sz_flat


def create_drip_blob():
    """Create organic drip blob using metaballs — v4 with dramatically
    visible finger extensions and splat-like organic puddle."""
    mball = bpy.data.metaballs.new("drip_mball")
    mball.resolution = 0.25
    mball.render_resolution = 0.12
    mball.threshold = 0.7   # higher = fingers stay more distinct from puddle

    cx = WIDTH * 0.46
    pz = -4.0  # puddle center Z

    # ── Main puddle — moderate size so fingers protrude visibly ──
    elem = mball.elements.new()
    elem.co = (cx, 0, pz)
    elem.radius = 5.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 2.8
    elem.size_y = 1.8
    elem.size_z = 0.5

    # Secondary puddle mass slightly offset
    elem = mball.elements.new()
    elem.co = (cx + 1.5, -0.5, pz - 0.15)
    elem.radius = 3.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 2.0
    elem.size_y = 1.4
    elem.size_z = 0.45

    elem = mball.elements.new()
    elem.co = (cx - 1.5, 0.3, pz - 0.1)
    elem.radius = 3.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.8
    elem.size_y = 1.2
    elem.size_z = 0.4

    # ── Drip streams from grid bottom ──
    drip_x_fracs = [0.22, 0.35, 0.48, 0.62, 0.75]
    for idx, x_frac in enumerate(drip_x_fracs):
        x = WIDTH * x_frac
        # Thickness: center drips thicker, edges thinner
        center_dist = abs(x_frac - 0.48)
        thick = 1.0 - center_dist * 1.5
        thick = max(thick, 0.4)

        # Chain of balls from grid bottom to puddle
        for i in range(5):
            t = i / 4.0
            z = 0.0 - t * 3.5
            r = thick * (0.5 + t * 0.6)
            elem = mball.elements.new()
            elem.co = (x, 0, z)
            elem.radius = r
            elem.type = 'BALL'

        # Bead at grid bottom
        elem = mball.elements.new()
        elem.co = (x, 0, 0.3)
        elem.radius = thick * 0.5
        elem.type = 'BALL'

    # ── 5 FINGER EXTENSIONS — large, distinct, with taper ──
    # Each finger radiates outward from the puddle edge

    # Finger 1: Left-forward (-X, -Y) — longest, most dramatic
    make_finger(mball, cx - 3, -0.8, pz - 0.2,
                angle_deg=200, length=10.0, base_rad=3.5, steps=8)

    # Finger 2: Right (+X, slight -Y) — second longest
    make_finger(mball, cx + 3, -0.5, pz - 0.2,
                angle_deg=-15, length=9.0, base_rad=3.2, steps=7)

    # Finger 3: Back-left (-X, +Y)
    make_finger(mball, cx - 2, 1.5, pz - 0.1,
                angle_deg=130, length=7.5, base_rad=2.8, steps=6)

    # Finger 4: Right-back (+X, +Y)
    make_finger(mball, cx + 2.5, 1.2, pz - 0.15,
                angle_deg=50, length=7.0, base_rad=2.5, steps=6)

    # Finger 5: Forward center (slight +X, -Y)
    make_finger(mball, cx + 0.5, -1.5, pz - 0.2,
                angle_deg=-80, length=6.5, base_rad=2.5, steps=6)

    # ── Small secondary nubs between main fingers ──
    make_finger(mball, cx - 4, 0.5, pz - 0.15,
                angle_deg=165, length=3.5, base_rad=1.5, steps=4)
    make_finger(mball, cx + 4, 0, pz - 0.15,
                angle_deg=-40, length=3.0, base_rad=1.3, steps=4)
    make_finger(mball, cx, 1.8, pz - 0.1,
                angle_deg=90, length=3.0, base_rad=1.5, steps=4)

    # ── Surface lumps for organic texture ──
    random.seed(42)
    for _ in range(12):
        rx = cx + random.uniform(-4, 4)
        ry = random.uniform(-1.5, 1.5)
        rz = pz + random.uniform(-0.3, 0.5)
        rr = random.uniform(0.8, 1.8)
        elem = mball.elements.new()
        elem.co = (rx, ry, rz)
        elem.radius = rr
        elem.type = 'BALL'

    # Top bumps — raised areas on puddle surface
    random.seed(88)
    for _ in range(6):
        rx = cx + random.uniform(-3, 3)
        ry = random.uniform(-1, 1)
        rz = pz + 0.6 + random.uniform(0, 0.4)
        rr = random.uniform(0.5, 1.0)
        elem = mball.elements.new()
        elem.co = (rx, ry, rz)
        elem.radius = rr
        elem.type = 'BALL'

    mball_obj = bpy.data.objects.new("drip_blob", mball)
    bpy.context.collection.objects.link(mball_obj)
    return [mball_obj]


def convert_all_to_mesh():
    """Convert all curves and metaballs to meshes for STL export."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.convert(target='MESH')


def join_all():
    """Join all objects into one mesh."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.join()
    return bpy.context.active_object


def export_stl(filepath):
    """Export the joined mesh as STL."""
    bpy.ops.wm.stl_export(
        filepath=filepath,
        export_selected_objects=False,
        ascii_format=False,
    )


def render_preview(filepath, resolution_x=800, resolution_y=600):
    """Render a preview image."""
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
