"""
Cage Pendant — Blender Python script (FINAL COMBINED VERSION)
Judge Agent: Best elements from each specialist agent:
- Ribbon from Agent A: parallel transport frame, bold 2.8mm band, tendril to blob
- Blob from Agent B: dramatic finger extensions, 5 drip streams, surface lumps
- Grid/Loop/Cube from Agent C: intersection spheres, cone taper connector, bevel cube
- Proportions from Agent D: thinner bars (0.50mm), compact loop, refined sizing

Run headless: blender --background --python cage_pendant_blender_final.py
"""

import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix

# ── Parameters (Agent D proportions as base) ─────────────────
WIDTH = 25      # mm
HEIGHT = 40     # mm
COLS = 5
ROWS = 8
BAR_RADIUS = 0.50       # Agent D: thinner bars for elegance

RIBBON_TURNS = 1.5
RIBBON_RADIUS = 1.15     # Agent D: slightly bolder

LOOP_MAJOR_R = 2.2       # Agent D: compact loop
LOOP_MINOR_R = 0.6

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


# ── Grid from Agent C (with intersection spheres) ────────────
def create_grid():
    """Create the single-layer flat grid at y=0.
    Agent C: small spheres at intersections for smooth joints and print quality."""
    bars = []

    # Vertical bars
    for i in range(COLS):
        x = i * dx
        bars.append(create_bar((x, 0, 0), (x, 0, HEIGHT), name=f"vbar_{i}"))

    # Horizontal bars
    for j in range(ROWS):
        z = j * dz
        bars.append(create_bar((0, 0, z), (WIDTH, 0, z), name=f"hbar_{j}"))

    # Small spheres at intersections for smoother joints (Agent C)
    for i in range(COLS):
        for j in range(ROWS):
            x = i * dx
            z = j * dz
            bpy.ops.mesh.primitive_uv_sphere_add(
                radius=BAR_RADIUS * 1.1,
                segments=12,
                ring_count=8,
                location=(x, 0, z),
            )
            sphere = bpy.context.active_object
            sphere.name = f"joint_{i}_{j}"
            bars.append(sphere)

    return bars


# ── Hanging Loop from Agent C (cone taper connector) ─────────
def create_hanging_loop():
    """Create a torus loop at the top with a tapered cone connector.
    Agent C: cone wider at base (grid), narrower at top (post).
    Agent D: compact sizing (2.2mm major, 0.6mm minor)."""
    center_x = WIDTH / 2
    post_bottom_z = HEIGHT
    taper_height = 1.6
    taper_top_z = post_bottom_z + taper_height
    torus_z = taper_top_z + 1.0 + LOOP_MAJOR_R - LOOP_MINOR_R

    # Torus ring
    bpy.ops.mesh.primitive_torus_add(
        align='WORLD',
        location=(center_x, 0, torus_z),
        major_radius=LOOP_MAJOR_R,
        minor_radius=LOOP_MINOR_R,
        major_segments=32,
        minor_segments=12,
    )
    torus = bpy.context.active_object
    torus.name = "hanging_loop"

    # Tapered connector (cone): wider at bottom, narrower at top (Agent C)
    bpy.ops.mesh.primitive_cone_add(
        vertices=32,
        radius1=2.2,    # Wide base at grid (scaled to match D's smaller loop)
        radius2=0.70,   # Narrow top
        depth=taper_height,
        location=(center_x, 0, post_bottom_z + taper_height / 2),
    )
    connector = bpy.context.active_object
    connector.name = "loop_connector"

    # Cylindrical post bridging from cone top to torus bottom
    post_top_z = torus_z - LOOP_MAJOR_R + LOOP_MINOR_R * 0.5
    post = create_bar(
        (center_x, 0, taper_top_z - 0.2),
        (center_x, 0, post_top_z),
        radius=0.70,
        name="loop_post"
    )

    return [torus, post, connector]


# ── Ribbon from Agent A (parallel transport, bold band, tendril) ──
def create_ribbon():
    """Create the helical ribbon as a bold mesh tube along a helix path.

    Agent A final: Parallel transport frame, 2.8mm wide band, phase offset,
    organic bottom waves, tendril to blob connection.
    500 path steps, 20-vertex rings + subdivision for smoothness.
    """
    cx = WIDTH / 2
    cy = 0
    amp_x = WIDTH / 2 + 2.5   # extends ~2.5mm beyond grid at peaks
    amp_y = 6.0                # front-back depth

    def smoothstep(edge0, edge1, x):
        t = max(0, min(1, (x - edge0) / (edge1 - edge0)))
        return t * t * (3 - 2 * t)

    # ── Main helix path ──
    steps = 500
    points = []

    # Phase: upper-left, behind grid at start (Agent A)
    phase_offset = -math.pi / 3

    for i in range(steps + 1):
        t = i / steps

        # Z: top to bottom
        z_base = HEIGHT * 0.95 * (1 - t) + HEIGHT * 0.025

        # Helix angle: 1.5 turns
        angle = t * RIBBON_TURNS * 2 * math.pi + phase_offset

        # ── Bottom organic section (last ~25%) ──
        wave_start = 0.75
        wave_blend = smoothstep(wave_start, 0.92, t)
        wave_t = max(0, (t - wave_start) / (1.0 - wave_start))

        # Moderate organic waves - stay contained near the grid
        wave_x = wave_blend * (
            math.sin(wave_t * 2.0 * math.pi + 0.2) * 2.0
            + math.sin(wave_t * 0.7 * math.pi) * 1.2
            + math.sin(wave_t * 4.0 * math.pi) * 0.4
        )
        wave_z = wave_blend * (
            math.sin(wave_t * 1.5 * math.pi + 0.3) * 1.5
            + math.sin(wave_t * 3.0 * math.pi) * 0.4
        )
        wave_y = wave_blend * (
            math.sin(wave_t * 1.2 * math.pi + 0.6) * 0.8
        )

        # Reduce helix amplitude in bottom section (shrink toward center)
        amp_fade = 1.0 - wave_blend * 0.4

        # Droop toward blob at end
        droop = smoothstep(0.88, 1.0, t) * 5.0

        # Cross-section taper near end
        taper = 1.0 - smoothstep(0.88, 1.0, t) * 0.30

        # Position
        x = cx + amp_x * amp_fade * math.sin(angle) + wave_x
        y = cy + amp_y * amp_fade * math.cos(angle) + wave_y
        z_final = z_base + wave_z - droop

        points.append((Vector((x, y, z_final)), taper))

    # ── Tendril to blob (Agent A) ──
    tendril_steps = 35
    last_pt = points[-1][0]
    # Target: directly above blob center (adjusted for Agent B's blob position)
    blob_target = Vector((WIDTH * 0.46, 0, -1.5))
    last_taper = points[-1][1]

    for i in range(1, tendril_steps + 1):
        t_t = i / tendril_steps
        st = smoothstep(0, 1, t_t)
        pos = last_pt.lerp(blob_target, st)
        # Very gentle wave
        pos.x += math.sin(t_t * math.pi) * 0.5 * (1 - t_t)
        # Taper to thin tendril
        tendril_taper = last_taper * (1.0 - t_t * 0.60)
        points.append((pos, max(0.22, tendril_taper)))

    # ── Build mesh: BOLD elliptical cross-section (Agent A) ──
    n_ring = 20

    # Wide band: ~2.8mm tangential, ~1.0mm radial
    rw = 1.40
    rt = 0.50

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

        # Parallel transport frame (Agent A -- eliminates twist artifacts)
        if prev_normal is None:
            if abs(tangent.z) < 0.99:
                up = Vector((0, 0, 1))
            else:
                up = Vector((1, 0, 0))
            normal = tangent.cross(up).normalized()
        else:
            normal = prev_normal - tangent * prev_normal.dot(tangent)
            if normal.length < 1e-6:
                if abs(tangent.z) < 0.99:
                    up = Vector((0, 0, 1))
                else:
                    up = Vector((1, 0, 0))
                normal = tangent.cross(up).normalized()
            else:
                normal.normalize()

        binormal = tangent.cross(normal).normalized()
        prev_normal = normal.copy()

        for k in range(n_ring):
            a = 2 * math.pi * k / n_ring
            offset = normal * (rt * taper * math.cos(a)) + binormal * (rw * taper * math.sin(a))
            verts.append(center + offset)

    # Faces
    total_rings = len(points)
    for i in range(total_rings - 1):
        for k in range(n_ring):
            k_next = (k + 1) % n_ring
            v0 = i * n_ring + k
            v1 = i * n_ring + k_next
            v2 = (i + 1) * n_ring + k_next
            v3 = (i + 1) * n_ring + k
            faces.append((v0, v1, v2, v3))

    # Start cap
    center_idx = len(verts)
    verts.append(points[0][0])
    for k in range(n_ring):
        k_next = (k + 1) % n_ring
        faces.append((center_idx, k_next, k))
    # End cap
    center_idx = len(verts)
    verts.append(points[-1][0])
    last_ring = (total_rings - 1) * n_ring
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

    # Subdivision for extra smoothness (Agent A)
    subsurf = ribbon_obj.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 1
    subsurf.render_levels = 2

    return [ribbon_obj]


# ── Accent Cube from Agent C (bevel + subdivision) ───────────
def create_accent_cube():
    """Create a small FLAT rounded cube on a thin stem projecting forward.
    Agent C: bevel modifier for edge rounding, then light subdivision.
    Position adjusted for Agent D proportions."""
    px = WIDTH * 0.78
    pz = HEIGHT - dz * 0.5

    stem_len = 2.5

    # Thin stem projecting forward
    stem = create_bar(
        (px, 0, pz),
        (px, -stem_len, pz),
        radius=0.3,
        name="cube_stem"
    )

    # Flat rounded cube at the end of the stem
    cube_center_y = -stem_len - CUBE_D * 0.25
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(px, cube_center_y, pz),
        scale=(CUBE_W, CUBE_D, CUBE_H)
    )
    cube = bpy.context.active_object
    cube.name = "accent_cube"

    # Bevel for edge rounding, then light subdivision (Agent C)
    bevel = cube.modifiers.new(name="Bevel", type='BEVEL')
    bevel.width = 0.35
    bevel.segments = 3

    subsurf = cube.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 1
    subsurf.render_levels = 1

    return [stem, cube]


# ── Drip Blob from Agent B (dramatic fingers, drip streams) ──
def make_finger(mball, start_x, start_y, start_z, angle_deg, length,
                base_rad, n_steps=8, droop=1.5, wave_amp=0.6):
    """Create a finger extension: chain of shrinking ellipsoid metaballs
    with organic waviness and tip droop for a melting look. (Agent B)"""
    angle = math.radians(angle_deg)
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)

    for i in range(n_steps):
        t = i / max(n_steps - 1, 1)

        dist = length * t
        wave = math.sin(t * math.pi * 2.2 + 0.3) * wave_amp * (1 - t * 0.6)

        x = start_x + cos_a * dist - sin_a * wave
        y = start_y + sin_a * dist + cos_a * wave
        z = start_z - t * t * droop

        taper = (1 - t) ** 1.2
        rad = base_rad * max(taper, 0.05)

        elem = mball.elements.new()
        elem.co = (x, y, z)
        elem.radius = rad
        elem.type = 'ELLIPSOID'
        elem.size_x = 0.85 + 0.25 * (1 - t)
        elem.size_y = 0.50 + 0.20 * (1 - t)
        elem.size_z = 0.35 + 0.20 * (1 - t)


def create_drip_blob():
    """Create organic drip blob — Agent B's dramatic version with
    finger extensions, multiple drip streams, surface lumps.
    Resolution and threshold tuned for organic melting look."""
    mball = bpy.data.metaballs.new("drip_mball")
    mball.resolution = 0.25
    mball.render_resolution = 0.12
    mball.threshold = 0.5    # smooth merging for organic look

    cx = WIDTH * 0.46
    pz = -4.0

    # ── MAIN PUDDLE — wide flat organic mass (Agent B) ──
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

    # ── DRIP STREAMS from grid bottom (Agent B) ──
    drip_configs = [
        (0.22, 0.0, 0.50),
        (0.35, 0.0, 0.70),
        (0.48, 0.0, 1.00),   # center - thickest
        (0.62, 0.0, 0.75),
        (0.75, 0.0, 0.55),
    ]

    for x_frac, y_off, thick in drip_configs:
        x = WIDTH * x_frac
        for i in range(7):
            t = i / 6.0
            z = 0.3 - t * 3.8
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

    # ── FINGER EXTENSIONS — 5 dramatic fingers (Agent B) ──
    # Finger 1: Left-forward — LONGEST
    make_finger(mball, cx - 3.0, -0.8, pz - 0.1,
                angle_deg=205, length=12.0, base_rad=4.0,
                n_steps=9, droop=1.8, wave_amp=0.7)

    # Finger 2: Right — second longest
    make_finger(mball, cx + 3.5, -0.3, pz - 0.12,
                angle_deg=-10, length=11.0, base_rad=3.8,
                n_steps=8, droop=1.5, wave_amp=0.6)

    # Finger 3: Back-left
    make_finger(mball, cx - 1.5, 1.5, pz - 0.05,
                angle_deg=130, length=8.5, base_rad=3.2,
                n_steps=7, droop=1.2, wave_amp=0.5)

    # Finger 4: Right-back
    make_finger(mball, cx + 2.5, 1.2, pz - 0.08,
                angle_deg=50, length=8.0, base_rad=3.0,
                n_steps=7, droop=1.2, wave_amp=0.5)

    # Finger 5: Forward (toward viewer)
    make_finger(mball, cx + 0.5, -1.5, pz - 0.12,
                angle_deg=-85, length=8.0, base_rad=3.0,
                n_steps=7, droop=1.5, wave_amp=0.5)

    # ── Mini-nubs: short organic branches (Agent B) ──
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

    # ── SURFACE VARIATION — organic lumps (Agent B) ──
    random.seed(42)
    for _ in range(14):
        rx = cx + random.uniform(-5, 5)
        ry = random.uniform(-2, 2)
        rz = pz + random.uniform(-0.4, 0.4)
        rr = random.uniform(0.8, 2.0)
        elem = mball.elements.new()
        elem.co = (rx, ry, rz)
        elem.radius = rr
        elem.type = 'BALL'

    # Raised bumps on top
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

    # Scatter along finger directions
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


# ── Utility functions ─────────────────────────────────────────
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

    cam.location = (70, -60, 20)
    direction = Vector((WIDTH/2, 0, HEIGHT/2 - 5)) - cam.location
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

    print("Creating grid (Agent C: intersection spheres)...")
    grid_bars = create_grid()

    print("Creating hanging loop (Agent C: cone taper + Agent D: compact)...")
    loop_parts = create_hanging_loop()

    print("Creating ribbon helix (Agent A: parallel transport, bold band)...")
    ribbon_parts = create_ribbon()

    print("Creating accent cube (Agent C: bevel + subdivision)...")
    cube_parts = create_accent_cube()

    print("Creating drip blob (Agent B: dramatic fingers, drip streams)...")
    blob_parts = create_drip_blob()

    print("Converting to mesh...")
    convert_all_to_mesh()

    print("Joining objects...")
    pendant = join_all()
    pendant.name = "cage_pendant"

    stl_path = os.path.join(base_dir, "cage_pendant_blender_final.stl")
    print(f"Exporting STL: {stl_path}")
    export_stl(stl_path)

    png_path = os.path.join(base_dir, "cage_pendant_blender_final.png")
    print(f"Rendering preview: {png_path}")
    render_preview(png_path)

    print("Done!")
