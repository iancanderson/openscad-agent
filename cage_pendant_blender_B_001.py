"""
Cage Pendant — Blender Python script (Agent B iteration 001)
Focus: Enhanced drip/melt blob with more finger extensions,
visible drip streams, organic lumpiness, and tapering tips.
"""

import bpy
import bmesh
import math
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


def create_drip_blob():
    """Create organic drip blob using metaballs — enhanced version with
    more finger extensions, visible drip streams, organic lumpiness,
    and tapering finger tips for a liquid metal / melting wax look."""
    mball = bpy.data.metaballs.new("drip_mball")
    mball.resolution = 0.25        # finer resolution for detail
    mball.render_resolution = 0.12
    mball.threshold = 0.5          # lower threshold = more blobby/merged

    cx = WIDTH * 0.46   # center X of puddle (slightly left of grid center)

    # ── Main puddle core — wide flat ellipsoid ──
    elem = mball.elements.new()
    elem.co = (cx, 0, -4.5)
    elem.radius = 5.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 3.8     # wide in X
    elem.size_y = 2.2     # moderate in Y (depth)
    elem.size_z = 0.45    # very flat

    # Secondary puddle lump — offset for asymmetry
    elem = mball.elements.new()
    elem.co = (cx + 3.0, 0.5, -4.8)
    elem.radius = 3.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 2.0
    elem.size_y = 1.5
    elem.size_z = 0.4

    # Another lump — left side
    elem = mball.elements.new()
    elem.co = (cx - 3.5, -0.3, -4.6)
    elem.radius = 3.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.8
    elem.size_y = 1.2
    elem.size_z = 0.4

    # ── Drip streams from grid bottom bars ──
    # These are tall, thin ellipsoids that visually connect grid to puddle
    drip_streams = [
        # (x_frac, y, z_top, z_bottom, radius, sx, sy, sz)
        # Main center drip — thickest
        (0.45, 0, -0.3, -3.5, 1.8, 0.45, 0.45, 2.0),
        # Right-center drip
        (0.62, 0, -0.2, -3.0, 1.4, 0.35, 0.35, 1.8),
        # Left drip
        (0.28, 0, -0.1, -2.8, 1.2, 0.30, 0.30, 1.6),
        # Far right thin drip
        (0.75, 0, -0.3, -2.5, 1.0, 0.25, 0.25, 1.4),
        # Left-center drip
        (0.35, 0, -0.2, -2.2, 0.9, 0.28, 0.28, 1.3),
    ]
    for x_frac, y, z_top, z_bot, rad, sx, sy, sz in drip_streams:
        z_mid = (z_top + z_bot) / 2
        elem = mball.elements.new()
        elem.co = (WIDTH * x_frac, y, z_mid)
        elem.radius = rad
        elem.type = 'ELLIPSOID'
        elem.size_x = sx
        elem.size_y = sy
        elem.size_z = sz

    # Small drip beads near the grid bottom (visual start of drips)
    drip_beads = [
        (0.45, 0, 0.2, 0.8),
        (0.62, 0, 0.3, 0.7),
        (0.28, 0, 0.4, 0.6),
        (0.75, 0, 0.3, 0.5),
    ]
    for x_frac, y, z, rad in drip_beads:
        elem = mball.elements.new()
        elem.co = (WIDTH * x_frac, y, z)
        elem.radius = rad
        elem.type = 'BALL'

    # ── Finger extensions — 5 asymmetric fingers radiating outward ──
    # Each finger is a chain of shrinking ellipsoids to create taper

    # Finger 1: Left-forward (10 o'clock direction)
    finger1_chain = [
        (cx - 5.0, -1.5, -4.8, 2.8, 1.3, 0.8, 0.30),
        (cx - 7.5, -2.5, -5.0, 2.0, 1.0, 0.6, 0.22),
        (cx - 9.5, -3.2, -5.1, 1.3, 0.7, 0.4, 0.15),
        (cx - 11.0, -3.8, -5.2, 0.7, 0.5, 0.3, 0.10),   # thin trailing tip
    ]
    for x, y, z, rad, sx, sy, sz in finger1_chain:
        elem = mball.elements.new()
        elem.co = (x, y, z)
        elem.radius = rad
        elem.type = 'ELLIPSOID'
        elem.size_x = sx
        elem.size_y = sy
        elem.size_z = sz

    # Finger 2: Right-forward (2 o'clock direction)
    finger2_chain = [
        (cx + 6.0, -1.0, -4.9, 2.5, 1.2, 0.7, 0.28),
        (cx + 8.5, -1.8, -5.1, 1.8, 0.9, 0.5, 0.20),
        (cx + 10.5, -2.3, -5.2, 1.1, 0.6, 0.35, 0.13),
        (cx + 12.0, -2.7, -5.3, 0.6, 0.4, 0.25, 0.08),
    ]
    for x, y, z, rad, sx, sy, sz in finger2_chain:
        elem = mball.elements.new()
        elem.co = (x, y, z)
        elem.radius = rad
        elem.type = 'ELLIPSOID'
        elem.size_x = sx
        elem.size_y = sy
        elem.size_z = sz

    # Finger 3: Back-left (8 o'clock direction)
    finger3_chain = [
        (cx - 3.0, 2.0, -4.7, 2.3, 1.0, 0.7, 0.28),
        (cx - 4.5, 3.5, -4.9, 1.6, 0.8, 0.5, 0.20),
        (cx - 5.8, 4.8, -5.0, 1.0, 0.5, 0.35, 0.12),
        (cx - 6.8, 5.8, -5.1, 0.5, 0.35, 0.25, 0.08),
    ]
    for x, y, z, rad, sx, sy, sz in finger3_chain:
        elem = mball.elements.new()
        elem.co = (x, y, z)
        elem.radius = rad
        elem.type = 'ELLIPSOID'
        elem.size_x = sx
        elem.size_y = sy
        elem.size_z = sz

    # Finger 4: Right-back (4 o'clock direction)
    finger4_chain = [
        (cx + 4.0, 1.8, -4.8, 2.0, 0.9, 0.6, 0.25),
        (cx + 5.5, 3.2, -5.0, 1.4, 0.7, 0.45, 0.18),
        (cx + 6.8, 4.5, -5.1, 0.8, 0.5, 0.3, 0.11),
    ]
    for x, y, z, rad, sx, sy, sz in finger4_chain:
        elem = mball.elements.new()
        elem.co = (x, y, z)
        elem.radius = rad
        elem.type = 'ELLIPSOID'
        elem.size_x = sx
        elem.size_y = sy
        elem.size_z = sz

    # Finger 5: Forward-center (6 o'clock direction — toward viewer)
    finger5_chain = [
        (cx + 1.0, -2.5, -4.9, 2.2, 0.8, 1.0, 0.25),
        (cx + 1.5, -4.0, -5.1, 1.5, 0.6, 0.7, 0.18),
        (cx + 1.8, -5.5, -5.2, 0.9, 0.4, 0.5, 0.10),
        (cx + 2.0, -6.5, -5.3, 0.5, 0.3, 0.3, 0.07),
    ]
    for x, y, z, rad, sx, sy, sz in finger5_chain:
        elem = mball.elements.new()
        elem.co = (x, y, z)
        elem.radius = rad
        elem.type = 'ELLIPSOID'
        elem.size_x = sx
        elem.size_y = sy
        elem.size_z = sz

    # ── Surface variation lumps — small balls scattered on puddle surface ──
    import random
    random.seed(42)  # deterministic
    for _ in range(12):
        rx = cx + random.uniform(-5, 5)
        ry = random.uniform(-2, 2)
        rz = -4.2 + random.uniform(-0.8, 0.3)
        rr = random.uniform(0.8, 1.5)
        elem = mball.elements.new()
        elem.co = (rx, ry, rz)
        elem.radius = rr
        elem.type = 'BALL'

    # ── Connection blobs — help drips merge smoothly into puddle ──
    connectors = [
        (cx, 0, -3.2, 2.8),
        (cx + 2, 0, -3.5, 2.2),
        (cx - 2, 0, -3.0, 2.0),
        (cx + 4, 0, -3.8, 1.8),
    ]
    for x, y, z, rad in connectors:
        elem = mball.elements.new()
        elem.co = (x, y, z)
        elem.radius = rad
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
