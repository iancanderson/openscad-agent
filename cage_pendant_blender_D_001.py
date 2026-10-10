"""
Cage Pendant — Blender Python script (Agent D, Iteration 001)
COMPOSITION & PROPORTIONS focus:
- Ribbon: dominant, bold, 1.5 turns, extends 2-3mm beyond grid, terminus flows into blob
- Blob: organic puddle 8-10mm below grid
- Cube: small accent upper-right, barely noticeable
- Loop: compact and clean at top
- Overall: ~55-60mm total height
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
BAR_RADIUS = 0.55   # slightly thinner bars so ribbon stands out more

RIBBON_TURNS = 1.5
RIBBON_RADIUS = 1.15     # cross-section radius — bold ribbon

LOOP_MAJOR_R = 2.2    # slightly smaller loop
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
    """Create a compact torus loop at the top center."""
    loop_z = HEIGHT + LOOP_MAJOR_R + 0.8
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

    # Short connector post from grid top to loop bottom
    post = create_bar(
        (WIDTH / 2, 0, HEIGHT),
        (WIDTH / 2, 0, HEIGHT + 1.0),
        radius=0.7,
        name="loop_post"
    )
    return [torus, post]


def create_ribbon():
    """Create the helical ribbon as a mesh tube.
    Key proportions:
    - 1.5 turns around the grid
    - Extends 2-3mm beyond grid edges at peaks
    - Bold cross-section (~2.3mm wide)
    - Terminus flows down into blob area at bottom
    """
    cx = WIDTH / 2
    cy = 0
    # Amplitude: ribbon extends 2.5mm beyond grid edge in X
    amp_x = WIDTH / 2 + 2.5
    amp_y = 5.0   # front-to-back amplitude

    def smoothstep(edge0, edge1, x):
        t = max(0, min(1, (x - edge0) / (edge1 - edge0)))
        return t * t * (3 - 2 * t)

    steps = 300
    points = []
    for i in range(steps + 1):
        t = i / steps
        # z goes from near top to near bottom
        # Ribbon spans most of the grid height
        z_top = HEIGHT * 0.93
        z_bot = HEIGHT * 0.03
        z = z_top * (1 - t) + z_bot

        angle = t * RIBBON_TURNS * 2 * math.pi

        # At the very end (bottom), ribbon terminus flows downward into blob
        # Smooth transition from helix to downward drip
        end_blend = smoothstep(0.88, 1.0, t)

        # Taper the cross-section at the end
        taper = 1.0 - smoothstep(0.92, 1.0, t) * 0.5

        # Small wave near bottom for organic feel
        wave_blend = smoothstep(0.75, 0.92, t)
        wave_x = wave_blend * math.sin((t - 0.75) / 0.17 * 2 * math.pi) * 1.5

        # The helix path
        x = cx + amp_x * math.sin(angle) + wave_x * (1 - end_blend)
        y = cy + amp_y * math.cos(angle) * (1 - end_blend * 0.7)

        # At end, droop down toward blob center
        droop = end_blend * 5.0
        # Pull toward center-bottom
        x_target = WIDTH * 0.48
        x = x * (1 - end_blend) + x_target * end_blend
        z_final = z - droop

        points.append((Vector((x, y, z_final)), taper))

    # Build mesh tube
    n_ring = 12
    rw = RIBBON_RADIUS * 1.2   # wider direction (tangential)
    rt = RIBBON_RADIUS * 0.55  # thinner direction (radial)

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
    """Create a small rounded cube on a thin stem, upper-right area.
    Barely noticeable accent — 4.5mm cube."""
    # Position: upper-right of grid
    px = WIDTH * 0.82   # right side
    pz = HEIGHT * 0.82  # upper area
    stem_len = 2.5      # short stem, not too far from grid

    # Stem from grid outward (in -Y direction)
    stem = create_bar(
        (px, 0, pz),
        (px, -stem_len + 0.5, pz),
        radius=0.35,
        name="cube_stem"
    )

    # Rounded cube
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
    """Create organic drip blob using metaballs.
    Should extend 8-10mm below grid bottom, organic melting form.
    ~20% of grid height."""
    mball = bpy.data.metaballs.new("drip_mball")
    mball.resolution = 0.3
    mball.render_resolution = 0.15
    mball.threshold = 0.6

    # Main puddle — centered below grid, extending 8-10mm down
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.45, 0, -5.5)
    elem.radius = 6.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 4.0
    elem.size_y = 2.5
    elem.size_z = 0.7

    # Drip streams from grid bottom connecting to puddle
    drips = [
        ((WIDTH * 0.45, 0, -2.0), 2.5, (0.7, 0.7, 1.8)),
        ((WIDTH * 0.60, 0, -1.5), 2.0, (0.6, 0.6, 1.5)),
        ((WIDTH * 0.30, 0, -1.2), 1.5, (0.5, 0.5, 1.2)),
        ((WIDTH * 0.50, 0, -3.5), 2.2, (0.8, 0.8, 1.0)),
    ]
    for pos, rad, size in drips:
        elem = mball.elements.new()
        elem.co = pos
        elem.radius = rad
        elem.type = 'ELLIPSOID'
        elem.size_x = size[0]
        elem.size_y = size[1]
        elem.size_z = size[2]

    # Left lobe for organic spread
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.15, -0.5, -6.0)
    elem.radius = 3.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.8
    elem.size_y = 1.2
    elem.size_z = 0.4

    # Right lobe
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.80, 0.5, -6.0)
    elem.radius = 3.2
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.5
    elem.size_y = 1.0
    elem.size_z = 0.35

    # Central connection blob
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.45, 0, -4.0)
    elem.radius = 3.0
    elem.type = 'BALL'

    # Front lobe
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.40, -1.2, -5.8)
    elem.radius = 2.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.2
    elem.size_y = 0.8
    elem.size_z = 0.3

    # Ribbon terminus connection — blob reaching up toward ribbon end
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.48, 0, -1.0)
    elem.radius = 2.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 0.8
    elem.size_y = 0.8
    elem.size_z = 1.5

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
    """Render a preview image from a good 3/4 angle."""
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

    cam.location = (70, -60, 25)
    direction = Vector((WIDTH/2, 0, HEIGHT/2 - 3)) - cam.location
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

    print("Done!")
