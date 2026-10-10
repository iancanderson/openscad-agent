"""
Cage Pendant — Blender v5
Fixes:
- Grid: 4 cols x 7 rows
- Spiral starts at CENTER under the loop, ends coming from the right into blob
- Sinusoidal drip CONNECTS to the cube bottom directly
- Blob = tall wavy trunk from cube down, ending in blobby roots at bottom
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

CUBE_SIZE = 5.0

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
    """4x7 grid with rounded corner frame."""
    parts = []
    r = CORNER_RADIUS
    n_corner = 8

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

    parts.append(create_curve_bar(frame_pts, radius=BAR_RADIUS, name="frame"))

    for i in range(1, COLS - 1):
        parts.append(create_bar((i * dx, 0, 0), (i * dx, 0, HEIGHT), name=f"vbar_{i}"))
    for j in range(1, ROWS - 1):
        parts.append(create_bar((0, 0, j * dz), (WIDTH, 0, j * dz), name=f"hbar_{j}"))

    for i in range(COLS):
        for j in range(ROWS):
            if (i == 0 or i == COLS - 1) and (j == 0 or j == ROWS - 1):
                continue
            bpy.ops.mesh.primitive_uv_sphere_add(
                radius=BAR_RADIUS * 1.05, segments=10, ring_count=6,
                location=(i * dx, 0, j * dz))
            bpy.context.active_object.name = f"joint_{i}_{j}"
            parts.append(bpy.context.active_object)

    return parts


def create_hanging_loop():
    """Vertical ring, close to frame top."""
    cx = WIDTH / 2
    loop_z = HEIGHT + LOOP_MAJOR_R + 1.0

    bpy.ops.mesh.primitive_torus_add(
        align='WORLD',
        location=(cx, 0, loop_z),
        rotation=(math.radians(90), 0, 0),
        major_radius=LOOP_MAJOR_R,
        minor_radius=LOOP_MINOR_R,
        major_segments=32, minor_segments=12)
    torus = bpy.context.active_object
    torus.name = "hanging_loop"

    post = create_bar((cx, 0, HEIGHT), (cx, 0, loop_z - LOOP_MAJOR_R),
                       radius=0.5, name="loop_post")
    return [torus, post]


def create_ribbon():
    """Ribbon starts at CENTER TOP (under loop), spirals 1.5 turns,
    ends coming from the RIGHT side flowing into the blob area."""
    cx = WIDTH / 2
    cy = 0
    amp_x = WIDTH / 2 + 2.0
    amp_y = 5.0

    def smoothstep(edge0, edge1, x):
        t = max(0, min(1, (x - edge0) / (edge1 - edge0)))
        return t * t * (3 - 2 * t)

    steps = 400
    points = []

    # Start at center top — phase so sin(phase)=0 at t=0 (center x),
    # cos(phase) negative (toward viewer)
    # sin(0)=0, cos(0)=1 (behind). We want to start at center going toward viewer.
    # sin(pi/2)=1 (right), cos(pi/2)=0 (center y).
    # sin(-pi/2)=-1 (left), cos(-pi/2)=0.
    # For starting at center x going forward: need sin(phase)≈0, cos(phase)<0
    # That's phase ≈ pi. sin(pi)=0, cos(pi)=-1 (toward viewer). Perfect.
    phase_offset = math.pi

    for i in range(steps + 1):
        t = i / steps
        z_base = HEIGHT * 0.95 * (1 - t) + HEIGHT * 0.025
        angle = t * RIBBON_TURNS * 2 * math.pi + phase_offset

        # Gentle organic waviness at bottom
        wave_blend = smoothstep(0.80, 0.95, t)
        wave_t = max(0, (t - 0.80) / 0.20)
        wave_x = wave_blend * math.sin(wave_t * math.pi) * 1.0

        amp_fade = 1.0 - wave_blend * 0.3
        droop = smoothstep(0.90, 1.0, t) * 3.0
        taper = 1.0 - smoothstep(0.92, 1.0, t) * 0.15

        x = cx + amp_x * amp_fade * math.sin(angle) + wave_x
        y = cy + amp_y * amp_fade * math.cos(angle)
        z_final = z_base - droop

        points.append((Vector((x, y, z_final)), taper))

    # Build round tube
    n_ring = 16
    tube_r = 1.1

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
            faces.append((i*n_ring+k, i*n_ring+k_next, (i+1)*n_ring+k_next, (i+1)*n_ring+k))

    ci = len(verts)
    verts.append(points[0][0])
    for k in range(n_ring):
        faces.append((ci, (k+1)%n_ring, k))
    ci = len(verts)
    verts.append(points[-1][0])
    lr = (total_rings-1)*n_ring
    for k in range(n_ring):
        faces.append((ci, lr+k, lr+(k+1)%n_ring))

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
    """Square block on the grid, upper-right. Short stem up from the bar above."""
    px = WIDTH * 0.68
    pz = HEIGHT - dz * 1.5

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(px, 0, pz),
        scale=(CUBE_SIZE, CUBE_SIZE * 0.5, CUBE_SIZE))
    cube = bpy.context.active_object
    cube.name = "accent_cube"

    bevel = cube.modifiers.new(name="Bevel", type='BEVEL')
    bevel.width = 0.5
    bevel.segments = 3
    subsurf = cube.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 1

    # Stem connecting cube to bar above
    bar_above_z = (ROWS - 2) * dz
    stem_up = create_bar(
        (px, 0, pz + CUBE_SIZE / 2),
        (px, 0, bar_above_z),
        radius=0.35, name="cube_stem_up")

    return [cube, stem_up]


def create_wavy_trunk_and_roots():
    """The sinusoidal drip + blob as ONE continuous element:
    A wavy trunk growing from the cube bottom, getting increasingly sinusoidal,
    ending in blobby root-like splashes at the bottom.

    DIRECTLY CONNECTED to the cube bottom."""
    cube_x = WIDTH * 0.68
    cube_bottom_z = HEIGHT - dz * 1.5 - CUBE_SIZE / 2

    # The trunk starts straight from the cube, then becomes wavy
    # It's tall — runs from cube down past the grid bottom into roots
    trunk_end_z = -4.0  # well below grid

    n_pts = 120
    trunk_pts = []
    for i in range(n_pts + 1):
        t = i / n_pts
        z = cube_bottom_z - t * (cube_bottom_z - trunk_end_z)

        # Sinusoidal wave: starts almost straight, progressively wavier
        # Like a plant stem that gets more organic/curvy toward the roots
        amplitude = t * t * t * 4.0  # cubic increase — very gradual onset
        freq = 2.5
        x = cube_x + amplitude * math.sin(t * freq * 2 * math.pi)

        trunk_pts.append((x, 0, z))

    # Create trunk as curve with varying thickness
    curve_data = bpy.data.curves.new(name="wavy_trunk", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.resolution_u = 12
    curve_data.bevel_depth = 0.5
    curve_data.bevel_resolution = 4
    curve_data.use_fill_caps = True

    spline = curve_data.splines.new('POLY')
    spline.points.add(len(trunk_pts) - 1)
    for i, p in enumerate(trunk_pts):
        t = i / n_pts
        spline.points[i].co = (*p, 1)
        # Thicker at bottom (roots area), thinner at top
        spline.points[i].radius = 0.6 + t * 0.8

    trunk_obj = bpy.data.objects.new("wavy_trunk", curve_data)
    bpy.context.collection.objects.link(trunk_obj)

    # ── Blobby roots at bottom ──
    # Metaballs for organic root splashes
    mball = bpy.data.metaballs.new("roots_mball")
    mball.resolution = 0.25
    mball.render_resolution = 0.12
    mball.threshold = 0.5

    root_z = trunk_end_z
    # Where the trunk ends (last point x)
    last_x = trunk_pts[-1][0]

    # Central root mass where trunk meets ground
    elem = mball.elements.new()
    elem.co = (last_x, 0, root_z)
    elem.radius = 3.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.8
    elem.size_y = 1.2
    elem.size_z = 0.6

    # Connection upward to trunk
    elem = mball.elements.new()
    elem.co = (last_x, 0, root_z + 1.5)
    elem.radius = 2.0
    elem.type = 'BALL'

    elem = mball.elements.new()
    elem.co = (last_x, 0, root_z + 3.0)
    elem.radius = 1.5
    elem.type = 'BALL'

    # Root tendrils spreading outward — like tree roots
    # Root left
    for i in range(5):
        t = i / 4.0
        elem = mball.elements.new()
        elem.co = (last_x - 1 - t * 4.0, -0.3 * t, root_z - t * 0.5)
        elem.radius = 1.5 * (1 - t * 0.5)
        elem.type = 'BALL'

    # Root right
    for i in range(4):
        t = i / 3.0
        elem = mball.elements.new()
        elem.co = (last_x + 1 + t * 3.0, 0.2 * t, root_z - t * 0.3)
        elem.radius = 1.3 * (1 - t * 0.5)
        elem.type = 'BALL'

    # Root forward
    for i in range(3):
        t = i / 2.0
        elem = mball.elements.new()
        elem.co = (last_x + 0.5, -0.5 - t * 2.0, root_z - t * 0.2)
        elem.radius = 1.0 * (1 - t * 0.4)
        elem.type = 'BALL'

    # Root backward
    for i in range(3):
        t = i / 2.0
        elem = mball.elements.new()
        elem.co = (last_x - 0.5, 0.5 + t * 1.5, root_z - t * 0.2)
        elem.radius = 0.9 * (1 - t * 0.4)
        elem.type = 'BALL'

    # Small splatter bumps
    random.seed(42)
    for _ in range(6):
        ang = random.uniform(0, 2 * math.pi)
        dist = random.uniform(2, 5)
        elem = mball.elements.new()
        elem.co = (last_x + dist * math.cos(ang), dist * math.sin(ang) * 0.5, root_z - random.uniform(0, 0.5))
        elem.radius = random.uniform(0.4, 0.8)
        elem.type = 'BALL'

    mball_obj = bpy.data.objects.new("roots_blob", mball)
    bpy.context.collection.objects.link(mball_obj)

    return [trunk_obj, mball_obj]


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
    print("Creating hanging loop (vertical, close)...")
    create_hanging_loop()
    print("Creating ribbon (starts center under loop)...")
    create_ribbon()
    print("Creating accent cube...")
    create_accent_cube()
    print("Creating wavy trunk + blobby roots...")
    create_wavy_trunk_and_roots()

    print("Converting to mesh...")
    convert_all_to_mesh()
    print("Joining...")
    pendant = join_all()
    pendant.name = "cage_pendant"

    stl_path = os.path.join(base_dir, "cage_pendant_blender_v5.stl")
    print(f"Exporting: {stl_path}")
    export_stl(stl_path)
    print("Done!")
