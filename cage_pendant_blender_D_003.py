"""
Cage Pendant — Blender Python script (Agent D, Iteration 003)
COMPOSITION & PROPORTIONS focus:
Changes from D_002:
- Blob scaled down in width — should NOT be wider than the grid
- Blob more organic/melting, less pancake-like
- Better drip merge — less visible separate columns
- Ribbon terminus merges more smoothly into blob top
- Cube slightly more visible with better positioning
- Overall proportions: grid dominant rectangle, ribbon wrapping it,
  blob as organic bottom accent, cube as tiny upper-right accent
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
BAR_RADIUS = 0.50

RIBBON_TURNS = 1.5
RIBBON_RADIUS = 1.15

LOOP_MAJOR_R = 2.2
LOOP_MINOR_R = 0.6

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
    """Flat grid at y=0, spans z=0 to z=HEIGHT."""
    bars = []
    for i in range(COLS):
        x = i * dx
        bars.append(create_bar((x, 0, 0), (x, 0, HEIGHT), name=f"vbar_{i}"))
    for j in range(ROWS):
        z = j * dz
        bars.append(create_bar((0, 0, z), (WIDTH, 0, z), name=f"hbar_{j}"))
    return bars


def create_hanging_loop():
    """Compact torus loop at top center."""
    post_height = 1.0
    loop_z = HEIGHT + post_height + LOOP_MAJOR_R * 0.7
    bpy.ops.mesh.primitive_torus_add(
        align='WORLD',
        location=(WIDTH / 2, 0, loop_z),
        major_radius=LOOP_MAJOR_R,
        minor_radius=LOOP_MINOR_R,
        major_segments=32,
        minor_segments=12,
    )
    torus = bpy.context.active_object
    torus.name = "hanging_loop"

    post = create_bar(
        (WIDTH / 2, 0, HEIGHT),
        (WIDTH / 2, 0, loop_z - LOOP_MAJOR_R + LOOP_MINOR_R),
        radius=0.65,
        name="loop_post"
    )
    return [torus, post]


def create_ribbon():
    """Helical ribbon: 1.5 turns, bold, dominant visual element.
    Terminus flows smoothly into blob area below grid."""
    cx = WIDTH / 2
    cy = 0
    amp_x = WIDTH / 2 + 2.5   # extends 2.5mm beyond grid edge
    amp_y = 5.0

    def smoothstep(edge0, edge1, x):
        t = max(0, min(1, (x - edge0) / (edge1 - edge0)))
        return t * t * (3 - 2 * t)

    steps = 350
    points = []
    for i in range(steps + 1):
        t = i / steps

        z_top = HEIGHT * 0.93
        z_bot = HEIGHT * 0.05
        z_base = z_top * (1 - t) + z_bot * t

        angle = t * RIBBON_TURNS * 2 * math.pi

        # End transition: ribbon terminus flows down into blob
        end_blend = smoothstep(0.90, 1.0, t)
        end_blend2 = smoothstep(0.85, 1.0, t)

        # Taper cross-section at the end
        taper = 1.0 - smoothstep(0.93, 1.0, t) * 0.45

        # Gentle wave for organic feel near bottom
        wave_blend = smoothstep(0.70, 0.88, t)
        wave_x = wave_blend * math.sin((t - 0.70) / 0.18 * 1.5 * math.pi) * 1.0 * (1 - end_blend)

        # Helix path
        helix_x = cx + amp_x * math.sin(angle)
        helix_y = cy + amp_y * math.cos(angle)

        # Terminus flows down toward blob top
        target_x = WIDTH * 0.45
        target_y = 0
        target_z = -3.0  # enters blob region

        x = helix_x * (1 - end_blend) + target_x * end_blend + wave_x
        y = helix_y * (1 - end_blend) + target_y * end_blend
        z_final = z_base * (1 - end_blend) + target_z * end_blend

        # Additional gentle droop
        droop = end_blend2 * 2.5
        z_final -= droop

        points.append((Vector((x, y, z_final)), taper))

    # Build mesh tube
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

    # Caps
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
    """Small 4.5mm rounded cube, upper-right, short stem from grid bar.
    Positioned clearly on the right side of the grid."""
    # Position on right side, upper area — on a grid intersection
    px = WIDTH * 0.85   # near right edge
    pz = HEIGHT * 0.80  # upper portion
    stem_len = 1.8      # short stem

    stem = create_bar(
        (px, 0, pz),
        (px, -stem_len + 0.2, pz),
        radius=0.35,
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
    """Organic blob extending 8-10mm below grid bottom.
    KEY: blob width should be LESS than grid width.
    Organic melting form, not a flat pancake.
    More vertical, teardrop-like with some spread at bottom."""
    mball = bpy.data.metaballs.new("drip_mball")
    mball.resolution = 0.25
    mball.render_resolution = 0.15
    mball.threshold = 0.6

    # Central blob mass — NOT wider than grid
    # Grid is 25mm wide, so blob should be ~18-20mm wide
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.48, 0, -5.0)
    elem.radius = 5.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 3.0    # ~16.5mm diameter in X (within 25mm grid)
    elem.size_y = 2.0     # ~11mm in Y
    elem.size_z = 1.0     # ~5.5mm tall

    # Connecting column — wide enough to merge grid bottom into blob
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.45, 0, -1.5)
    elem.radius = 3.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.5
    elem.size_y = 1.0
    elem.size_z = 2.0     # tall and narrow — drip column

    # Second connecting column slightly offset
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.58, 0, -1.8)
    elem.radius = 2.8
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.0
    elem.size_y = 0.8
    elem.size_z = 1.8

    # Third drip from left-center
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.30, 0, -1.2)
    elem.radius = 2.2
    elem.type = 'ELLIPSOID'
    elem.size_x = 0.8
    elem.size_y = 0.7
    elem.size_z = 1.5

    # Merge bridge between drips and main puddle
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.48, 0, -3.5)
    elem.radius = 3.0
    elem.type = 'BALL'

    # Slight left asymmetric lobe (organic, not centered)
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.25, -0.5, -5.5)
    elem.radius = 3.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.2
    elem.size_y = 0.8
    elem.size_z = 0.5

    # Slight right lobe
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.70, 0.3, -5.3)
    elem.radius = 2.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.0
    elem.size_y = 0.7
    elem.size_z = 0.45

    # Small drip tip hanging below main mass
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.42, 0.2, -7.5)
    elem.radius = 2.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 0.6
    elem.size_y = 0.5
    elem.size_z = 0.6

    # Upper connection to grid — ensures smooth merge at z=0
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.48, 0, -0.3)
    elem.radius = 2.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.2
    elem.size_y = 0.8
    elem.size_z = 1.0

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

    print("Done!")
