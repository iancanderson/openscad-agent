"""
Cage Pendant — Blender v2 — Fixed to match reference image
Key fixes:
- Loop ring is VERTICAL (for hanging from chain)
- Cube sits ON the grid plane, connected by stem going down
- Blob is a simple organic puddle (no fingers), just drip streams pooling
- Ribbon bottom becomes wavy/organic flowing into drips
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

RIBBON_TURNS = 1.5
LOOP_MAJOR_R = 2.2
LOOP_MINOR_R = 0.6

CUBE_SIZE = 4.0  # square block on the grid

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


def create_grid():
    """Single-layer flat grid at y=0 with intersection spheres."""
    bars = []
    for i in range(COLS):
        x = i * dx
        bars.append(create_bar((x, 0, 0), (x, 0, HEIGHT), name=f"vbar_{i}"))
    for j in range(ROWS):
        z = j * dz
        bars.append(create_bar((0, 0, z), (WIDTH, 0, z), name=f"hbar_{j}"))
    # Intersection spheres
    for i in range(COLS):
        for j in range(ROWS):
            bpy.ops.mesh.primitive_uv_sphere_add(
                radius=BAR_RADIUS * 1.1, segments=12, ring_count=8,
                location=(i * dx, 0, j * dz))
            bpy.context.active_object.name = f"joint_{i}_{j}"
            bars.append(bpy.context.active_object)
    return bars


def create_hanging_loop():
    """VERTICAL ring at top for hanging from a chain.
    The ring plane is XZ (perpendicular to the grid), rotated 90deg around X."""
    center_x = WIDTH / 2
    loop_z = HEIGHT + LOOP_MAJOR_R + 2.0

    # Torus — rotated 90 degrees around X so it's VERTICAL
    bpy.ops.mesh.primitive_torus_add(
        align='WORLD',
        location=(center_x, 0, loop_z),
        rotation=(math.radians(90), 0, 0),  # VERTICAL orientation
        major_radius=LOOP_MAJOR_R,
        minor_radius=LOOP_MINOR_R,
        major_segments=32,
        minor_segments=12,
    )
    torus = bpy.context.active_object
    torus.name = "hanging_loop"

    # Straight post from grid top to loop bottom
    post = create_bar(
        (center_x, 0, HEIGHT),
        (center_x, 0, loop_z - LOOP_MAJOR_R),
        radius=0.6,
        name="loop_post"
    )

    return [torus, post]


def create_ribbon():
    """Bold helical ribbon — 1.5 turns, parallel transport frame.
    Bottom becomes wavy/organic. Tendril flows down toward blob."""
    cx = WIDTH / 2
    cy = 0
    amp_x = WIDTH / 2 + 2.5
    amp_y = 5.5

    def smoothstep(edge0, edge1, x):
        t = max(0, min(1, (x - edge0) / (edge1 - edge0)))
        return t * t * (3 - 2 * t)

    steps = 500
    points = []
    phase_offset = -math.pi / 3

    for i in range(steps + 1):
        t = i / steps
        z_base = HEIGHT * 0.95 * (1 - t) + HEIGHT * 0.025
        angle = t * RIBBON_TURNS * 2 * math.pi + phase_offset

        # Bottom organic section
        wave_start = 0.75
        wave_blend = smoothstep(wave_start, 0.92, t)
        wave_t = max(0, (t - wave_start) / (1.0 - wave_start))

        wave_x = wave_blend * (
            math.sin(wave_t * 2.0 * math.pi + 0.2) * 2.0
            + math.sin(wave_t * 0.7 * math.pi) * 1.2
        )
        wave_z = wave_blend * math.sin(wave_t * 1.5 * math.pi + 0.3) * 1.5

        amp_fade = 1.0 - wave_blend * 0.4
        droop = smoothstep(0.88, 1.0, t) * 5.0
        taper = 1.0 - smoothstep(0.88, 1.0, t) * 0.30

        x = cx + amp_x * amp_fade * math.sin(angle) + wave_x
        y = cy + amp_y * amp_fade * math.cos(angle)
        z_final = z_base + wave_z - droop

        points.append((Vector((x, y, z_final)), taper))

    # Tendril flowing down to blob
    tendril_steps = 30
    last_pt = points[-1][0]
    blob_target = Vector((WIDTH * 0.45, 0, -1.0))
    last_taper = points[-1][1]

    for i in range(1, tendril_steps + 1):
        t_t = i / tendril_steps
        st = smoothstep(0, 1, t_t)
        pos = last_pt.lerp(blob_target, st)
        pos.x += math.sin(t_t * math.pi) * 0.5 * (1 - t_t)
        tendril_taper = last_taper * (1.0 - t_t * 0.60)
        points.append((pos, max(0.20, tendril_taper)))

    # Build mesh tube — bold elliptical cross-section
    n_ring = 20
    rw = 1.40  # ~2.8mm wide band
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

        # Parallel transport frame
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

    # Faces connecting rings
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
    """Square block sitting ON the grid plane, in the upper-right area.
    Connected to a bar by a short stem going DOWN (not projecting forward).
    Like in the reference: a solid square attached to the grid."""
    # Position: upper-right area, between first and second horizontal bar from top
    px = WIDTH * 0.72
    pz = HEIGHT - dz * 1.2  # between top bars

    # The cube sits ON the grid (same y=0 plane), slightly in front
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(px, -0.5, pz),  # slightly in front of grid
        scale=(CUBE_SIZE, CUBE_SIZE * 0.6, CUBE_SIZE)  # square in XZ plane
    )
    cube = bpy.context.active_object
    cube.name = "accent_cube"

    # Round the edges
    bevel = cube.modifiers.new(name="Bevel", type='BEVEL')
    bevel.width = 0.4
    bevel.segments = 3

    subsurf = cube.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 1

    # Short stem connecting cube bottom to the horizontal bar below
    stem_bottom_z = pz - CUBE_SIZE / 2
    bar_z = (ROWS - 2) * dz  # second bar from top
    stem = create_bar(
        (px, 0, stem_bottom_z),
        (px, 0, bar_z),
        radius=0.35,
        name="cube_stem"
    )

    return [cube, stem]


def create_drip_blob():
    """Simple organic puddle — like melted liquid pooling at the bottom.
    NOT multi-fingered. Just a few drip streams and a smooth organic puddle.
    Matches the reference: small, contained, organic."""
    mball = bpy.data.metaballs.new("drip_mball")
    mball.resolution = 0.3
    mball.render_resolution = 0.15
    mball.threshold = 0.5

    cx = WIDTH * 0.45
    pz = -3.5

    # Main puddle — simple flat organic mass
    elem = mball.elements.new()
    elem.co = (cx, 0, pz)
    elem.radius = 5.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 2.5
    elem.size_y = 1.5
    elem.size_z = 0.5

    # Slight asymmetric offset mass
    elem = mball.elements.new()
    elem.co = (cx + 2, -0.3, pz + 0.1)
    elem.radius = 3.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.8
    elem.size_y = 1.2
    elem.size_z = 0.45

    elem = mball.elements.new()
    elem.co = (cx - 1.5, 0.3, pz + 0.05)
    elem.radius = 2.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.5
    elem.size_y = 1.0
    elem.size_z = 0.4

    # 3 drip streams from grid bottom flowing into puddle
    drip_positions = [
        (WIDTH * 0.35, 0),
        (WIDTH * 0.48, 0),
        (WIDTH * 0.60, 0),
    ]
    for dx_pos, dy in drip_positions:
        # Chain of balls from grid bottom to puddle
        for i in range(5):
            t = i / 4.0
            z = 0.2 - t * 3.5
            r = 0.5 + t * 0.8  # widens toward puddle
            elem = mball.elements.new()
            elem.co = (dx_pos, dy, z)
            elem.radius = r
            elem.type = 'BALL'

    # A couple of small bumps for organic texture
    random.seed(42)
    for _ in range(5):
        elem = mball.elements.new()
        elem.co = (cx + random.uniform(-3, 3), random.uniform(-1, 1), pz + random.uniform(-0.2, 0.3))
        elem.radius = random.uniform(0.5, 1.2)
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


# ── Main ─────────────────────────────────────────────────────
if __name__ == "__main__":
    import os

    base_dir = os.path.dirname(os.path.abspath(__file__))

    clear_scene()

    print("Creating grid...")
    create_grid()

    print("Creating hanging loop (VERTICAL)...")
    create_hanging_loop()

    print("Creating ribbon helix...")
    create_ribbon()

    print("Creating accent cube (on grid plane)...")
    create_accent_cube()

    print("Creating drip blob (simple puddle)...")
    create_drip_blob()

    print("Converting to mesh...")
    convert_all_to_mesh()

    print("Joining objects...")
    pendant = join_all()
    pendant.name = "cage_pendant"

    stl_path = os.path.join(base_dir, "cage_pendant_blender_v2.stl")
    print(f"Exporting STL: {stl_path}")
    export_stl(stl_path)

    print("Done!")
