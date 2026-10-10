"""
Cage Pendant — Blender v4 — Accurate to reference
Fixes from self-critique:
- Grid: 4 cols x 7 rows (more square cells)
- Cube: larger, more prominent, upper-right
- Sinusoidal drip: continuous from cube stem, gradually becomes wavy
- Blob: small compact splat with 2-3 small tendrils
- Ribbon: more tubular/round cross-section (rope-like)
- Loop: closer to frame top
- Frame: same bar thickness throughout
"""

import bpy
import math
import random
from mathutils import Vector

# ── Parameters ──────────────────────────────────────────────
WIDTH = 24
HEIGHT = 36
COLS = 4
ROWS = 7
BAR_RADIUS = 0.6
CORNER_RADIUS = 2.5

RIBBON_TURNS = 1.5
LOOP_MAJOR_R = 2.0
LOOP_MINOR_R = 0.55

CUBE_SIZE = 5.0  # bigger, more prominent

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
    for block in bpy.data.metaballs:
        if block.users == 0:
            bpy.data.metaballs.remove(block)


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


def create_curve_bar(points_list, radius=BAR_RADIUS, name="curve_bar"):
    curve_data = bpy.data.curves.new(name=name, type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.resolution_u = 12
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 4
    curve_data.use_fill_caps = True
    spline = curve_data.splines.new('POLY')
    spline.points.add(len(points_list) - 1)
    for i, p in enumerate(points_list):
        spline.points[i].co = (*p, 1)
    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.collection.objects.link(obj)
    return obj


def create_grid():
    """Grid with rounded corner frame. Same bar thickness for frame and internals."""
    parts = []
    r = CORNER_RADIUS
    n_corner = 8

    # Rounded rectangle frame
    frame_pts = []
    for i in range(n_corner + 1):
        a = math.pi + (math.pi / 2) * i / n_corner
        frame_pts.append((r + r * math.cos(a), 0, r + r * math.sin(a)))
    for i in range(n_corner + 1):
        a = (3 * math.pi / 2) + (math.pi / 2) * i / n_corner
        frame_pts.append((WIDTH - r + r * math.cos(a), 0, r + r * math.sin(a)))
    for i in range(n_corner + 1):
        a = 0 + (math.pi / 2) * i / n_corner
        frame_pts.append((WIDTH - r + r * math.cos(a), 0, HEIGHT - r + r * math.sin(a)))
    for i in range(n_corner + 1):
        a = (math.pi / 2) + (math.pi / 2) * i / n_corner
        frame_pts.append((r + r * math.cos(a), 0, HEIGHT - r + r * math.sin(a)))
    frame_pts.append(frame_pts[0])

    # Frame same thickness as internal bars
    parts.append(create_curve_bar(frame_pts, radius=BAR_RADIUS, name="frame"))

    # Internal vertical bars (skip edges)
    for i in range(1, COLS - 1):
        x = i * dx
        parts.append(create_bar((x, 0, 0), (x, 0, HEIGHT), name=f"vbar_{i}"))

    # Internal horizontal bars (skip edges)
    for j in range(1, ROWS - 1):
        z = j * dz
        parts.append(create_bar((0, 0, z), (WIDTH, 0, z), name=f"hbar_{j}"))

    # Intersection spheres (skip frame corners)
    for i in range(COLS):
        for j in range(ROWS):
            x = i * dx
            z = j * dz
            if (i == 0 or i == COLS - 1) and (j == 0 or j == ROWS - 1):
                continue
            bpy.ops.mesh.primitive_uv_sphere_add(
                radius=BAR_RADIUS * 1.05, segments=10, ring_count=6,
                location=(x, 0, z))
            bpy.context.active_object.name = f"joint_{i}_{j}"
            parts.append(bpy.context.active_object)

    return parts


def create_hanging_loop():
    """Vertical ring, close to frame top."""
    center_x = WIDTH / 2
    # Much closer to the top - short post
    loop_z = HEIGHT + LOOP_MAJOR_R + 1.0

    bpy.ops.mesh.primitive_torus_add(
        align='WORLD',
        location=(center_x, 0, loop_z),
        rotation=(math.radians(90), 0, 0),
        major_radius=LOOP_MAJOR_R,
        minor_radius=LOOP_MINOR_R,
        major_segments=32,
        minor_segments=12,
    )
    torus = bpy.context.active_object
    torus.name = "hanging_loop"

    # Short post
    post = create_bar(
        (center_x, 0, HEIGHT),
        (center_x, 0, loop_z - LOOP_MAJOR_R),
        radius=0.5,
        name="loop_post"
    )
    return [torus, post]


def create_ribbon():
    """Tubular ribbon — round cross-section like a rope, not a flat band.
    Starts toward viewer, spirals 1.5 turns around grid."""
    cx = WIDTH / 2
    cy = 0
    amp_x = WIDTH / 2 + 2.0
    amp_y = 5.0

    def smoothstep(edge0, edge1, x):
        t = max(0, min(1, (x - edge0) / (edge1 - edge0)))
        return t * t * (3 - 2 * t)

    steps = 400
    points = []
    # Start toward viewer
    phase_offset = math.pi * 0.8

    for i in range(steps + 1):
        t = i / steps
        z_base = HEIGHT * 0.95 * (1 - t) + HEIGHT * 0.025
        angle = t * RIBBON_TURNS * 2 * math.pi + phase_offset

        wave_blend = smoothstep(0.78, 0.95, t)
        wave_t = max(0, (t - 0.78) / 0.22)
        wave_x = wave_blend * math.sin(wave_t * 1.5 * math.pi) * 1.5
        wave_z = wave_blend * math.sin(wave_t * math.pi) * 1.0

        amp_fade = 1.0 - wave_blend * 0.35
        droop = smoothstep(0.90, 1.0, t) * 3.0
        taper = 1.0 - smoothstep(0.90, 1.0, t) * 0.2

        x = cx + amp_x * amp_fade * math.sin(angle) + wave_x
        y = cy + amp_y * amp_fade * math.cos(angle)
        z_final = z_base + wave_z - droop

        points.append((Vector((x, y, z_final)), taper))

    # Build mesh tube — ROUND cross-section (rope-like, not flat band)
    n_ring = 16
    tube_r = 1.1  # round tube radius

    verts = []
    faces = []
    prev_normal = None

    for i, (center, taper) in enumerate(points):
        if i < len(points) - 1:
            tangent = points[i + 1][0] - center
        else:
            tangent = center - points[i - 1][0]
        if tangent.length < 1e-8:
            tangent = Vector((0, 0, -1))
        tangent.normalize()

        if prev_normal is None:
            up = Vector((0, 0, 1)) if abs(tangent.z) < 0.99 else Vector((1, 0, 0))
            normal = tangent.cross(up).normalized()
        else:
            normal = prev_normal - tangent * prev_normal.dot(tangent)
            if normal.length < 1e-6:
                up = Vector((0, 0, 1)) if abs(tangent.z) < 0.99 else Vector((1, 0, 0))
                normal = tangent.cross(up).normalized()
            else:
                normal.normalize()

        binormal = tangent.cross(normal).normalized()
        prev_normal = normal.copy()

        r = tube_r * taper
        for k in range(n_ring):
            a = 2 * math.pi * k / n_ring
            offset = normal * (r * math.cos(a)) + binormal * (r * math.sin(a))
            verts.append(center + offset)

    total_rings = len(points)
    for i in range(total_rings - 1):
        for k in range(n_ring):
            k_next = (k + 1) % n_ring
            v0 = i * n_ring + k
            v1 = i * n_ring + k_next
            v2 = (i + 1) * n_ring + k_next
            v3 = (i + 1) * n_ring + k
            faces.append((v0, v1, v2, v3))

    ci = len(verts)
    verts.append(points[0][0])
    for k in range(n_ring):
        faces.append((ci, (k + 1) % n_ring, k))
    ci = len(verts)
    verts.append(points[-1][0])
    lr = (total_rings - 1) * n_ring
    for k in range(n_ring):
        faces.append((ci, lr + k, lr + (k + 1) % n_ring))

    mesh = bpy.data.meshes.new("ribbon_mesh")
    mesh.from_pydata([(v.x, v.y, v.z) for v in verts], [], faces)
    mesh.update()

    ribbon_obj = bpy.data.objects.new("ribbon", mesh)
    bpy.context.collection.objects.link(ribbon_obj)
    for poly in ribbon_obj.data.polygons:
        poly.use_smooth = True

    subsurf = ribbon_obj.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 1
    subsurf.render_levels = 2

    return [ribbon_obj]


def create_accent_cube():
    """Larger cube, prominent, upper-right quadrant on the grid.
    Stem goes straight down to next horizontal bar."""
    # Upper-right: between col 2-3, row 1-2 from top
    px = WIDTH * 0.68
    pz = HEIGHT - dz * 1.5

    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(px, 0, pz),
        scale=(CUBE_SIZE, CUBE_SIZE * 0.5, CUBE_SIZE)
    )
    cube = bpy.context.active_object
    cube.name = "accent_cube"

    bevel = cube.modifiers.new(name="Bevel", type='BEVEL')
    bevel.width = 0.5
    bevel.segments = 3
    subsurf = cube.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 1

    # Clear vertical stem from cube bottom to the bar below
    bar_below_z = (ROWS - 3) * dz  # 3rd bar from top
    stem = create_bar(
        (px, 0, pz - CUBE_SIZE / 2),
        (px, 0, bar_below_z),
        radius=0.4,
        name="cube_stem"
    )

    return [cube, stem]


def create_sinusoidal_drip():
    """Sinusoidal drip — continuous from the cube stem, starts straight,
    gradually becomes wavy/sinusoidal toward the bottom.
    Lower frequency, increasing amplitude — like liquid dripping and swaying."""
    cube_x = WIDTH * 0.68
    # Starts where cube stem meets the bar below
    start_z = (ROWS - 3) * dz
    end_z = -1.0  # just above blob

    n_pts = 80
    drip_pts = []
    for i in range(n_pts + 1):
        t = i / n_pts
        z = start_z - t * (start_z - end_z)

        # Gradually increasing sinusoidal amplitude
        # Starts almost straight, becomes wavy at bottom
        amplitude = t * t * 3.5  # quadratic increase
        freq = 2.0  # ~2 full oscillations over the length
        x = cube_x + amplitude * math.sin(t * freq * 2 * math.pi)

        drip_pts.append((x, 0, z))

    curve_data = bpy.data.curves.new(name="sinusoidal_drip", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.resolution_u = 12
    curve_data.bevel_depth = 0.45
    curve_data.bevel_resolution = 4
    curve_data.use_fill_caps = True

    spline = curve_data.splines.new('POLY')
    spline.points.add(len(drip_pts) - 1)
    for i, p in enumerate(drip_pts):
        t = i / n_pts
        spline.points[i].co = (*p, 1)
        # Slight taper: thinner at top, same at bottom
        spline.points[i].radius = 0.7 + 0.3 * t

    obj = bpy.data.objects.new("sinusoidal_drip", curve_data)
    bpy.context.collection.objects.link(obj)
    return [obj]


def create_drip_blob():
    """Small compact organic splat with 2-3 small tendrils/splashes.
    Directly under the sinusoidal drip terminus."""
    mball = bpy.data.metaballs.new("drip_mball")
    mball.resolution = 0.25
    mball.render_resolution = 0.12
    mball.threshold = 0.55

    # Centered under drip end
    cx = WIDTH * 0.68  # same x as cube/drip
    pz = -2.5

    # Main small splat
    elem = mball.elements.new()
    elem.co = (cx, 0, pz)
    elem.radius = 3.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 2.0
    elem.size_y = 1.3
    elem.size_z = 0.45

    # Small asymmetric offset
    elem = mball.elements.new()
    elem.co = (cx - 1.5, 0.3, pz + 0.1)
    elem.radius = 2.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.3
    elem.size_y = 0.9
    elem.size_z = 0.4

    # Connection where drip hits puddle
    elem = mball.elements.new()
    elem.co = (cx, 0, -1.2)
    elem.radius = 1.8
    elem.type = 'BALL'

    # 2-3 small splash tendrils
    # Tendril left
    for i in range(4):
        t = i / 3.0
        elem = mball.elements.new()
        elem.co = (cx - 2 - t * 3.5, -0.3 - t * 0.5, pz - t * 0.3)
        elem.radius = 1.2 * (1 - t * 0.6)
        elem.type = 'BALL'

    # Tendril right-forward
    for i in range(3):
        t = i / 2.0
        elem = mball.elements.new()
        elem.co = (cx + 1.5 + t * 2.5, -0.5 - t * 0.8, pz - t * 0.2)
        elem.radius = 1.0 * (1 - t * 0.5)
        elem.type = 'BALL'

    # Small splash behind
    for i in range(3):
        t = i / 2.0
        elem = mball.elements.new()
        elem.co = (cx - 0.5, 0.5 + t * 1.5, pz - t * 0.15)
        elem.radius = 0.8 * (1 - t * 0.4)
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
        filepath=filepath, export_selected_objects=False, ascii_format=False)


if __name__ == "__main__":
    import os
    base_dir = os.path.dirname(os.path.abspath(__file__))
    clear_scene()

    print("Creating grid (4x7, rounded corners)...")
    create_grid()
    print("Creating hanging loop (vertical, close to frame)...")
    create_hanging_loop()
    print("Creating ribbon (round tube, starts toward viewer)...")
    create_ribbon()
    print("Creating accent cube (larger, prominent)...")
    create_accent_cube()
    print("Creating sinusoidal drip (gradual onset)...")
    create_sinusoidal_drip()
    print("Creating drip blob (compact splat)...")
    create_drip_blob()

    print("Converting to mesh...")
    convert_all_to_mesh()
    print("Joining...")
    pendant = join_all()
    pendant.name = "cage_pendant"

    stl_path = os.path.join(base_dir, "cage_pendant_blender_v4.stl")
    print(f"Exporting: {stl_path}")
    export_stl(stl_path)
    print("Done!")
