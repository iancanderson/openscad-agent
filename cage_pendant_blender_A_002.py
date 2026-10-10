"""
Cage Pendant — Blender Python script
Creates the pendant using Blender's native tools:
- Grid: Skin modifier on edge wireframe
- Ribbon: Bezier curve with bevel (true sweep)
- Blob: Metaballs for organic merging
- Cube: Rounded cube mesh
- Loop: Torus

Run headless: blender --background --python cage_pendant_blender.py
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
    """Create the helical ribbon as a bold mesh tube along a helix path.

    A_002: Bolder ribbon, better starting position, more organic bottom.
    - Cross-section: ~2.6mm wide tangentially, ~1.1mm thick radially
    - Start near upper-left of grid
    - Better organic waviness in bottom 25-30%
    - Thicker tendril to blob
    - Higher resolution mesh
    """
    cx = WIDTH / 2
    cy = 0
    amp_x = WIDTH / 2 + 3.0   # extends 3mm beyond grid edges
    amp_y = 6.5                # front-back depth of helix

    def smoothstep(edge0, edge1, x):
        t = max(0, min(1, (x - edge0) / (edge1 - edge0)))
        return t * t * (3 - 2 * t)

    # ── Main helix path ──
    steps = 500  # High resolution for smooth curves
    points = []

    # Phase offset: start the ribbon at the LEFT side of the grid (negative x)
    # sin(angle) = -1 when angle = -pi/2, i.e., phase = -pi/2
    # We want it to start at the upper-left, going to the back
    # At t=0: angle starts such that the ribbon is at the left, y > 0 (behind grid)
    phase_offset = -math.pi * 0.6  # Start upper-left, slightly behind

    for i in range(steps + 1):
        t = i / steps

        # Z position: top to bottom
        z_base = HEIGHT * 0.96 * (1 - t) + HEIGHT * 0.01

        # Helix angle
        angle = t * RIBBON_TURNS * 2 * math.pi + phase_offset

        # ── Bottom wavy section (last 28%) ──
        wave_start = 0.72
        wave_blend = smoothstep(wave_start, 0.85, t)

        wave_t = max(0, (t - wave_start) / (1.0 - wave_start))
        # Multiple organic wave frequencies
        wave_x = wave_blend * (
            math.sin(wave_t * 2.2 * math.pi) * 4.0
            + math.sin(wave_t * 0.8 * math.pi + 0.5) * 2.5
            + math.sin(wave_t * 3.8 * math.pi) * 1.0
        )
        wave_z = wave_blend * (
            math.sin(wave_t * 1.8 * math.pi) * 2.0
            + math.cos(wave_t * 3.0 * math.pi) * 0.8
        )
        wave_y = wave_blend * (
            math.sin(wave_t * 1.5 * math.pi + 1.0) * 1.5
        )

        # Spread slightly
        spread = 1.0 + wave_blend * 0.12

        # Droop toward blob at end
        droop = smoothstep(0.85, 1.0, t) * 7.0

        # Taper near end
        taper = 1.0 - smoothstep(0.88, 1.0, t) * 0.40

        # Final position
        x = cx + amp_x * spread * math.sin(angle) + wave_x
        y = cy + amp_y * math.cos(angle) + wave_y
        z_final = z_base + wave_z - droop

        points.append((Vector((x, y, z_final)), taper))

    # ── Tendril to blob ──
    tendril_steps = 50
    last_pt = points[-1][0]
    blob_target = Vector((WIDTH * 0.46, 0, -2.5))
    last_taper = points[-1][1]

    for i in range(1, tendril_steps + 1):
        t_t = i / tendril_steps
        st = smoothstep(0, 1, t_t)
        pos = last_pt.lerp(blob_target, st)
        # Slight waviness
        pos.x += math.sin(t_t * 2.0 * math.pi) * 1.2 * (1 - t_t)
        pos.y += math.sin(t_t * 1.5 * math.pi + 0.5) * 0.8 * (1 - t_t)
        # Taper from ribbon end to thin tendril
        tendril_taper = last_taper * (1.0 - t_t * 0.65)
        points.append((pos, max(0.20, tendril_taper)))

    # ── Build mesh tube with BOLD elliptical cross-section ──
    n_ring = 20  # More vertices for smoother band appearance

    # Bold elliptical cross-section: ~2.6mm wide, ~1.1mm thick
    rw = 1.30   # half-width tangentially
    rt = 0.55   # half-thickness radially

    verts = []
    faces = []
    prev_normal = None

    for i, (center, taper) in enumerate(points):
        # Compute tangent
        if i < len(points) - 1:
            tangent = points[i + 1][0] - center
        else:
            tangent = center - points[i - 1][0]
        if tangent.length < 1e-8:
            tangent = Vector((0, 0, -1))
        tangent.normalize()

        # Consistent frame using parallel transport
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

    # Cap start
    center_idx = len(verts)
    verts.append(points[0][0])
    for k in range(n_ring):
        k_next = (k + 1) % n_ring
        faces.append((center_idx, k_next, k))
    # Cap end
    center_idx = len(verts)
    verts.append(points[-1][0])
    last_ring = (total_rings - 1) * n_ring
    for k in range(n_ring):
        k_next = (k + 1) % n_ring
        faces.append((center_idx, last_ring + k, last_ring + k_next))

    # Create mesh
    mesh = bpy.data.meshes.new("ribbon_mesh")
    mesh.from_pydata([(v.x, v.y, v.z) for v in verts], [], faces)
    mesh.update()

    ribbon_obj = bpy.data.objects.new("ribbon", mesh)
    bpy.context.collection.objects.link(ribbon_obj)

    for poly in ribbon_obj.data.polygons:
        poly.use_smooth = True

    # Subdivision for extra smoothness
    subsurf = ribbon_obj.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 1
    subsurf.render_levels = 2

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
    """Create organic drip blob using metaballs."""
    mball = bpy.data.metaballs.new("drip_mball")
    mball.resolution = 0.3
    mball.render_resolution = 0.15
    mball.threshold = 0.6

    elem = mball.elements.new()
    elem.co = (WIDTH * 0.46, 0, -4.2)
    elem.radius = 5.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 3.5
    elem.size_y = 2.0
    elem.size_z = 0.5

    drips = [
        ((WIDTH * 0.45, 0, -1.5), 2.0, (0.6, 0.6, 1.5)),
        ((WIDTH * 0.60, 0, -1.0), 1.5, (0.5, 0.5, 1.2)),
        ((WIDTH * 0.28, 0, -0.8), 1.2, (0.4, 0.4, 1.0)),
    ]
    for pos, rad, size in drips:
        elem = mball.elements.new()
        elem.co = pos
        elem.radius = rad
        elem.type = 'ELLIPSOID'
        elem.size_x = size[0]
        elem.size_y = size[1]
        elem.size_z = size[2]

    elem = mball.elements.new()
    elem.co = (WIDTH * 0.1, -0.5, -4.6)
    elem.radius = 3.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.5
    elem.size_y = 1.0
    elem.size_z = 0.35

    elem = mball.elements.new()
    elem.co = (WIDTH * 0.85, 0.5, -4.6)
    elem.radius = 2.8
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.3
    elem.size_y = 0.8
    elem.size_z = 0.3

    elem = mball.elements.new()
    elem.co = (WIDTH * 0.3, 1.5, -4.4)
    elem.radius = 2.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.0
    elem.size_y = 0.7
    elem.size_z = 0.3

    elem = mball.elements.new()
    elem.co = (WIDTH * 0.45, 0, -3.0)
    elem.radius = 2.5
    elem.type = 'BALL'

    elem = mball.elements.new()
    elem.co = (WIDTH * 0.55, 0, -2.8)
    elem.radius = 1.8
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

    stl_path = os.path.join(base_dir, "cage_pendant_blender_A_002.stl")
    print(f"Exporting STL: {stl_path}")
    export_stl(stl_path)

    png_path = os.path.join(base_dir, "cage_pendant_blender_A_002.png")
    print(f"Rendering preview: {png_path}")
    render_preview(png_path)

    print("Done!")
