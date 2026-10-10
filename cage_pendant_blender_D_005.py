"""
Cage Pendant — Blender Python script (Agent D, Iteration 005 — FINAL)
COMPOSITION & PROPORTIONS — Final version:
Changes from D_004:
- Blob: even smoother merge with lower metaball threshold (0.45)
- Blob: slightly more vertical mass for thicker melting effect
- Blob: added back lobe for 3D depth
- Ribbon terminus: deeper penetration into blob for seamless connection
- Overall height check: loop top ~43.5mm, blob bottom ~-9mm = ~52.5mm + loop = ~57mm total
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
    """Flat grid at y=0, spans z=0 to z=HEIGHT (25x40mm)."""
    bars = []
    for i in range(COLS):
        x = i * dx
        bars.append(create_bar((x, 0, 0), (x, 0, HEIGHT), name=f"vbar_{i}"))
    for j in range(ROWS):
        z = j * dz
        bars.append(create_bar((0, 0, z), (WIDTH, 0, z), name=f"hbar_{j}"))
    return bars


def create_hanging_loop():
    """Compact torus loop at top center with sturdy post."""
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
        radius=0.70,
        name="loop_post"
    )
    return [torus, post]


def create_ribbon():
    """Helical ribbon: 1.5 turns, bold, dominant visual element.
    Terminus flows smoothly deep into blob volume."""
    cx = WIDTH / 2
    cy = 0
    amp_x = WIDTH / 2 + 2.5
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

        end_blend = smoothstep(0.87, 1.0, t)
        end_blend2 = smoothstep(0.83, 1.0, t)

        taper = 1.0 - smoothstep(0.91, 1.0, t) * 0.55

        wave_blend = smoothstep(0.70, 0.84, t)
        wave_x = wave_blend * math.sin((t - 0.70) / 0.14 * 1.5 * math.pi) * 0.8 * (1 - end_blend)

        helix_x = cx + amp_x * math.sin(angle)
        helix_y = cy + amp_y * math.cos(angle)

        # Terminus target: deep into blob center
        target_x = WIDTH * 0.45
        target_y = 0
        target_z = -4.5

        x = helix_x * (1 - end_blend) + target_x * end_blend + wave_x
        y = helix_y * (1 - end_blend) + target_y * end_blend
        z_final = z_base * (1 - end_blend) + target_z * end_blend

        droop = end_blend2 * 2.0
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
    """Small 4.5mm rounded cube, upper-right, short stem from grid bar."""
    px = WIDTH * 0.85
    pz = HEIGHT * 0.80
    stem_len = 1.8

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
    """Organic blob: 8-10mm below grid, width <= grid width.
    Very smooth merge with low threshold.
    Thick, organic melting form with 3D depth."""
    mball = bpy.data.metaballs.new("drip_mball")
    mball.resolution = 0.25
    mball.render_resolution = 0.15
    mball.threshold = 0.45   # low threshold for very smooth merging

    # Central blob mass
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.47, 0, -5.5)
    elem.radius = 6.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 3.0
    elem.size_y = 2.2
    elem.size_z = 1.2     # thicker vertically for meatier melting effect

    # Wide connecting bridge — eliminates visible drip columns
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.47, 0, -1.8)
    elem.radius = 4.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 2.2
    elem.size_y = 1.3
    elem.size_z = 2.5

    # Right connecting flow
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.62, 0, -2.2)
    elem.radius = 3.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.2
    elem.size_y = 0.9
    elem.size_z = 2.0

    # Left connecting drip
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.28, 0, -1.8)
    elem.radius = 2.8
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.0
    elem.size_y = 0.8
    elem.size_z = 1.8

    # Mid-level merge ball
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.48, 0, -3.8)
    elem.radius = 4.0
    elem.type = 'BALL'

    # Left organic lobe
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.20, -0.4, -6.0)
    elem.radius = 3.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.4
    elem.size_y = 1.0
    elem.size_z = 0.55

    # Right organic lobe
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.73, 0.3, -5.8)
    elem.radius = 3.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.2
    elem.size_y = 0.8
    elem.size_z = 0.5

    # Front lobe — 3D depth
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.42, -1.5, -5.8)
    elem.radius = 2.8
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.0
    elem.size_y = 0.8
    elem.size_z = 0.4

    # Back lobe — 3D depth (new in D_005)
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.52, 1.5, -5.5)
    elem.radius = 2.5
    elem.type = 'ELLIPSOID'
    elem.size_x = 0.9
    elem.size_y = 0.7
    elem.size_z = 0.4

    # Drip tip at bottom
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.43, 0.2, -8.2)
    elem.radius = 2.3
    elem.type = 'ELLIPSOID'
    elem.size_x = 0.7
    elem.size_y = 0.55
    elem.size_z = 0.6

    # Upper grid-bottom connection
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.47, 0, -0.2)
    elem.radius = 3.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.8
    elem.size_y = 1.0
    elem.size_z = 1.2

    # Ribbon terminus connection blob
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.45, 0, -3.2)
    elem.radius = 3.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.2
    elem.size_y = 0.9
    elem.size_z = 1.2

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
