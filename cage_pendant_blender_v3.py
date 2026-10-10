"""
Cage Pendant — Blender v3 — Matching reference closely
Fixes:
- Frame has ROUNDED CORNERS (outer rectangle is rounded rect, inner bars meet it)
- Ribbon starts coming TOWARD viewer at top, spirals around into blob
- Cube has sinusoidal drip going down from its center
- Blob forms under the sinusoidal drip (where liquid pools)
- Loop is vertical
"""

import bpy
import math
import random
from mathutils import Vector

# ── Parameters ──────────────────────────────────────────────
WIDTH = 25
HEIGHT = 40
COLS = 5
ROWS = 8
BAR_RADIUS = 0.55
CORNER_RADIUS = 3.0  # rounded corner radius for frame

RIBBON_TURNS = 1.5
LOOP_MAJOR_R = 2.2
LOOP_MINOR_R = 0.6

CUBE_SIZE = 4.0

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
    """Create a bar along multiple points (for rounded corners)."""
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
    """Grid with ROUNDED CORNER frame. Outer rectangle has rounded corners,
    internal bars meet the frame edges."""
    parts = []
    r = CORNER_RADIUS

    # ── Outer frame with rounded corners ──
    # Generate rounded rectangle path points
    n_corner = 8  # points per corner arc

    frame_pts = []
    # Bottom-left corner (0, 0)
    for i in range(n_corner + 1):
        a = math.pi + (math.pi / 2) * i / n_corner  # 180 to 270 deg
        frame_pts.append((r + r * math.cos(a), 0, r + r * math.sin(a)))
    # Bottom-right corner (WIDTH, 0)
    for i in range(n_corner + 1):
        a = (3 * math.pi / 2) + (math.pi / 2) * i / n_corner  # 270 to 360 deg
        frame_pts.append((WIDTH - r + r * math.cos(a), 0, r + r * math.sin(a)))
    # Top-right corner (WIDTH, HEIGHT)
    for i in range(n_corner + 1):
        a = 0 + (math.pi / 2) * i / n_corner  # 0 to 90 deg
        frame_pts.append((WIDTH - r + r * math.cos(a), 0, HEIGHT - r + r * math.sin(a)))
    # Top-left corner (0, HEIGHT)
    for i in range(n_corner + 1):
        a = (math.pi / 2) + (math.pi / 2) * i / n_corner  # 90 to 180 deg
        frame_pts.append((r + r * math.cos(a), 0, HEIGHT - r + r * math.sin(a)))
    # Close the loop
    frame_pts.append(frame_pts[0])

    parts.append(create_curve_bar(frame_pts, radius=BAR_RADIUS * 1.1, name="frame"))

    # ── Internal vertical bars (skip first and last column — they're part of frame) ──
    for i in range(1, COLS - 1):
        x = i * dx
        parts.append(create_bar((x, 0, 0), (x, 0, HEIGHT), name=f"vbar_{i}"))

    # ── Internal horizontal bars (skip first and last row — they're part of frame) ──
    for j in range(1, ROWS - 1):
        z = j * dz
        parts.append(create_bar((0, 0, z), (WIDTH, 0, z), name=f"hbar_{j}"))

    # Intersection spheres at all grid points
    for i in range(COLS):
        for j in range(ROWS):
            x = i * dx
            z = j * dz
            # Skip corners (frame handles them)
            if (i == 0 or i == COLS - 1) and (j == 0 or j == ROWS - 1):
                continue
            bpy.ops.mesh.primitive_uv_sphere_add(
                radius=BAR_RADIUS * 1.1, segments=10, ring_count=6,
                location=(x, 0, z))
            bpy.context.active_object.name = f"joint_{i}_{j}"
            parts.append(bpy.context.active_object)

    return parts


def create_hanging_loop():
    """VERTICAL ring at top for hanging."""
    center_x = WIDTH / 2
    loop_z = HEIGHT + LOOP_MAJOR_R + 2.0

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

    post = create_bar(
        (center_x, 0, HEIGHT),
        (center_x, 0, loop_z - LOOP_MAJOR_R),
        radius=0.6,
        name="loop_post"
    )
    return [torus, post]


def create_ribbon():
    """Bold helical ribbon — starts coming TOWARD viewer at top,
    spirals around 1.5 turns, bottom becomes wavy flowing into blob area."""
    cx = WIDTH / 2
    cy = 0
    amp_x = WIDTH / 2 + 2.5
    amp_y = 5.5

    def smoothstep(edge0, edge1, x):
        t = max(0, min(1, (x - edge0) / (edge1 - edge0)))
        return t * t * (3 - 2 * t)

    steps = 500
    points = []

    # Phase offset: start coming TOWARD viewer (positive Y = behind, negative Y = toward)
    # At t=0, angle should put the ribbon in front (y negative)
    # cos(angle) gives Y component. cos(0)=1 (behind). cos(pi)=-1 (front).
    # So phase_offset = pi to start in front, toward viewer
    phase_offset = math.pi * 0.8  # starts coming toward viewer, slightly to the left

    for i in range(steps + 1):
        t = i / steps
        z_base = HEIGHT * 0.95 * (1 - t) + HEIGHT * 0.025
        angle = t * RIBBON_TURNS * 2 * math.pi + phase_offset

        # Bottom organic section
        wave_blend = smoothstep(0.75, 0.92, t)
        wave_t = max(0, (t - 0.75) / 0.25)

        wave_x = wave_blend * (
            math.sin(wave_t * 2.0 * math.pi) * 2.0
            + math.sin(wave_t * 0.7 * math.pi) * 1.2
        )
        wave_z = wave_blend * math.sin(wave_t * 1.5 * math.pi) * 1.5

        amp_fade = 1.0 - wave_blend * 0.4
        droop = smoothstep(0.88, 1.0, t) * 4.0
        taper = 1.0 - smoothstep(0.88, 1.0, t) * 0.25

        x = cx + amp_x * amp_fade * math.sin(angle) + wave_x
        y = cy + amp_y * amp_fade * math.cos(angle)
        z_final = z_base + wave_z - droop

        points.append((Vector((x, y, z_final)), taper))

    # Build mesh tube
    n_ring = 20
    rw = 1.40  # ~2.8mm wide
    rt = 0.50  # ~1.0mm thick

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

        for k in range(n_ring):
            a = 2 * math.pi * k / n_ring
            offset = normal * (rt * taper * math.cos(a)) + binormal * (rw * taper * math.sin(a))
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

    # Caps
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
    """Square block on the grid, upper-right area.
    Has a sinusoidal drip stream going DOWN from its center to the blob."""
    px = WIDTH * 0.70
    pz = HEIGHT - dz * 1.5  # between 1st and 2nd bar from top

    # Cube on the grid plane
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(px, 0, pz),
        scale=(CUBE_SIZE, CUBE_SIZE * 0.5, CUBE_SIZE)
    )
    cube = bpy.context.active_object
    cube.name = "accent_cube"

    bevel = cube.modifiers.new(name="Bevel", type='BEVEL')
    bevel.width = 0.4
    bevel.segments = 3
    subsurf = cube.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 1

    # Short stem from cube bottom to the bar below
    stem = create_bar(
        (px, 0, pz - CUBE_SIZE / 2),
        (px, 0, pz - CUBE_SIZE / 2 - 1.5),
        radius=0.35,
        name="cube_stem"
    )

    return [cube, stem]


def create_sinusoidal_drip():
    """Sinusoidal drip stream flowing down from the cube's center to the blob.
    This is the wavy line visible in the reference between cube and blob."""
    # Start below the cube
    cube_x = WIDTH * 0.70
    cube_bottom_z = HEIGHT - dz * 1.5 - CUBE_SIZE / 2 - 1.5

    # End at the blob
    blob_z = -1.0

    # Generate sinusoidal path
    n_pts = 100
    drip_pts = []
    for i in range(n_pts + 1):
        t = i / n_pts
        z = cube_bottom_z - t * (cube_bottom_z - blob_z)
        # Sinusoidal wave in X — gets more wavy toward bottom
        amplitude = 1.5 + t * 2.5  # increases toward bottom
        freq = 3.0  # number of oscillations
        x = cube_x + amplitude * math.sin(t * freq * 2 * math.pi)
        drip_pts.append((x, 0, z))

    # Create as a curve with bevel
    curve_data = bpy.data.curves.new(name="sinusoidal_drip", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.resolution_u = 12
    # Drip gets thicker toward bottom
    curve_data.bevel_depth = 0.5
    curve_data.bevel_resolution = 4
    curve_data.use_fill_caps = True

    spline = curve_data.splines.new('POLY')
    spline.points.add(len(drip_pts) - 1)
    for i, p in enumerate(drip_pts):
        spline.points[i].co = (*p, 1)
        # Taper: thinner at top, thicker at bottom
        spline.points[i].radius = 0.4 + 0.6 * (i / n_pts)

    obj = bpy.data.objects.new("sinusoidal_drip", curve_data)
    bpy.context.collection.objects.link(obj)
    return [obj]


def create_drip_blob():
    """Simple organic puddle forming UNDER the sinusoidal drip.
    Located below where the wavy drip stream ends."""
    mball = bpy.data.metaballs.new("drip_mball")
    mball.resolution = 0.3
    mball.render_resolution = 0.15
    mball.threshold = 0.5

    # Blob centered roughly under the sinusoidal drip end point
    # The drip oscillates around cube_x = WIDTH * 0.70
    cx = WIDTH * 0.55  # slightly left of center since drip waves left
    pz = -3.0

    # Main puddle
    elem = mball.elements.new()
    elem.co = (cx, 0, pz)
    elem.radius = 4.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 2.5
    elem.size_y = 1.5
    elem.size_z = 0.5

    # Offset mass for asymmetry
    elem = mball.elements.new()
    elem.co = (cx + 2, -0.3, pz + 0.1)
    elem.radius = 3.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.5
    elem.size_y = 1.0
    elem.size_z = 0.45

    elem = mball.elements.new()
    elem.co = (cx - 2, 0.2, pz + 0.05)
    elem.radius = 2.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.3
    elem.size_y = 0.9
    elem.size_z = 0.4

    # Connection from drip stream into puddle
    elem = mball.elements.new()
    elem.co = (cx + 1, 0, -1.5)
    elem.radius = 2.0
    elem.type = 'BALL'

    elem = mball.elements.new()
    elem.co = (cx, 0, -2.0)
    elem.radius = 2.5
    elem.type = 'BALL'

    # Small organic bumps
    random.seed(42)
    for _ in range(4):
        elem = mball.elements.new()
        elem.co = (cx + random.uniform(-3, 3), random.uniform(-1, 1), pz + random.uniform(-0.2, 0.3))
        elem.radius = random.uniform(0.5, 1.0)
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


if __name__ == "__main__":
    import os
    base_dir = os.path.dirname(os.path.abspath(__file__))

    clear_scene()

    print("Creating grid (rounded corners)...")
    create_grid()

    print("Creating hanging loop (vertical)...")
    create_hanging_loop()

    print("Creating ribbon (starts toward viewer)...")
    create_ribbon()

    print("Creating accent cube...")
    create_accent_cube()

    print("Creating sinusoidal drip from cube...")
    create_sinusoidal_drip()

    print("Creating drip blob (under sinusoidal drip)...")
    create_drip_blob()

    print("Converting to mesh...")
    convert_all_to_mesh()

    print("Joining...")
    pendant = join_all()
    pendant.name = "cage_pendant"

    stl_path = os.path.join(base_dir, "cage_pendant_blender_v3.stl")
    print(f"Exporting STL: {stl_path}")
    export_stl(stl_path)

    print("Done!")
