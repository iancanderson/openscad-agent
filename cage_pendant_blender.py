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
    # Clear orphan data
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
    spline.points.add(1)  # Already has 1 point, add 1 more
    spline.points[0].co = (*p1, 1)
    spline.points[1].co = (*p2, 1)

    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.collection.objects.link(obj)
    return obj


def create_grid():
    """Create the single-layer flat grid at y=0."""
    bars = []
    # Vertical bars
    for i in range(COLS):
        x = i * dx
        bars.append(create_bar((x, 0, 0), (x, 0, HEIGHT), name=f"vbar_{i}"))

    # Horizontal bars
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

    # Connector post
    post = create_bar(
        (WIDTH / 2, 0, HEIGHT),
        (WIDTH / 2, 0, HEIGHT + 1.5),
        radius=0.8,
        name="loop_post"
    )
    return [torus, post]


def create_ribbon():
    """Create the helical ribbon as a mesh tube along a helix path.
    Build vertices directly for reliable headless operation."""
    cx = WIDTH / 2
    cy = 0
    amp_x = WIDTH / 2 + 2.5
    amp_y = 5.5

    def smoothstep(edge0, edge1, x):
        t = max(0, min(1, (x - edge0) / (edge1 - edge0)))
        return t * t * (3 - 2 * t)

    # Generate helix center points and tangents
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

    # Build mesh: for each point, create a ring of vertices (tube cross-section)
    n_ring = 12  # vertices per cross-section ring
    rw = RIBBON_RADIUS * 1.2  # wider (tangential)
    rt = RIBBON_RADIUS * 0.55  # thinner (radial)

    verts = []
    faces = []

    for i, (center, taper) in enumerate(points):
        # Compute tangent
        if i < len(points) - 1:
            tangent = points[i + 1][0] - center
        else:
            tangent = center - points[i - 1][0]
        tangent.normalize()

        # Compute normal and binormal using Frenet frame
        if abs(tangent.z) < 0.99:
            up = Vector((0, 0, 1))
        else:
            up = Vector((1, 0, 0))
        normal = tangent.cross(up).normalized()
        binormal = tangent.cross(normal).normalized()

        # Create elliptical ring of vertices
        for k in range(n_ring):
            a = 2 * math.pi * k / n_ring
            # Elliptical: rw in binormal direction, rt in normal direction
            offset = normal * (rt * taper * math.cos(a)) + binormal * (rw * taper * math.sin(a))
            verts.append(center + offset)

    # Create faces connecting adjacent rings
    for i in range(len(points) - 1):
        for k in range(n_ring):
            k_next = (k + 1) % n_ring
            v0 = i * n_ring + k
            v1 = i * n_ring + k_next
            v2 = (i + 1) * n_ring + k_next
            v3 = (i + 1) * n_ring + k
            faces.append((v0, v1, v2, v3))

    # Cap the ends
    # Start cap
    center_idx = len(verts)
    verts.append(points[0][0])
    for k in range(n_ring):
        k_next = (k + 1) % n_ring
        faces.append((center_idx, k_next, k))
    # End cap
    center_idx = len(verts)
    verts.append(points[-1][0])
    last_ring = (len(points) - 1) * n_ring
    for k in range(n_ring):
        k_next = (k + 1) % n_ring
        faces.append((center_idx, last_ring + k, last_ring + k_next))

    # Create mesh object
    mesh = bpy.data.meshes.new("ribbon_mesh")
    mesh.from_pydata([(v.x, v.y, v.z) for v in verts], [], faces)
    mesh.update()

    ribbon_obj = bpy.data.objects.new("ribbon", mesh)
    bpy.context.collection.objects.link(ribbon_obj)

    # Smooth shading
    for poly in ribbon_obj.data.polygons:
        poly.use_smooth = True

    return [ribbon_obj]


def create_accent_cube():
    """Create a small rounded cube on a thin stem, upper-right area."""
    px = WIDTH * 0.72
    pz = HEIGHT - dz * 0.8
    stem_len = 3.5

    # Stem
    stem = create_bar(
        (px, 0, pz),
        (px, -stem_len + 1, pz),
        radius=0.4,
        name="cube_stem"
    )

    # Rounded cube using subdivision surface
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(px, -stem_len, pz),
        scale=(CUBE_W, CUBE_D, CUBE_H)
    )
    cube = bpy.context.active_object
    cube.name = "accent_cube"

    # Add subdivision surface for rounding
    subsurf = cube.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 2
    subsurf.render_levels = 2

    return [stem, cube]


def create_drip_blob():
    """Create organic drip blob using metaballs — they automatically merge
    into organic blobby shapes, perfect for the melting effect."""
    mball = bpy.data.metaballs.new("drip_mball")
    mball.resolution = 0.3
    mball.render_resolution = 0.15
    mball.threshold = 0.6

    # Main puddle — large flat ellipsoid
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.46, 0, -4.2)
    elem.radius = 5.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 3.5
    elem.size_y = 2.0
    elem.size_z = 0.5

    # Drip streams from grid bottom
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

    # Left lobe
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.1, -0.5, -4.6)
    elem.radius = 3.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.5
    elem.size_y = 1.0
    elem.size_z = 0.35

    # Right lobe
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.85, 0.5, -4.6)
    elem.radius = 2.8
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.3
    elem.size_y = 0.8
    elem.size_z = 0.3

    # Back lobe
    elem = mball.elements.new()
    elem.co = (WIDTH * 0.3, 1.5, -4.4)
    elem.radius = 2.0
    elem.type = 'ELLIPSOID'
    elem.size_x = 1.0
    elem.size_y = 0.7
    elem.size_z = 0.3

    # Connection blobs to merge drips into puddle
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

    # Set up camera
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = 50
    cam = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    # Position camera for 3/4 view — further back, centered on pendant
    cam.location = (70, -60, 30)
    # Point at pendant center
    direction = Vector((WIDTH/2, 0, HEIGHT/2)) - cam.location
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam.rotation_euler = rot_quat.to_euler()

    # Add light
    light_data = bpy.data.lights.new("Light", type='SUN')
    light_data.energy = 3
    light = bpy.data.objects.new("Light", light_data)
    light.location = (30, -30, 50)
    light.rotation_euler = (math.radians(30), 0, math.radians(30))
    bpy.context.collection.objects.link(light)

    # Set background to light grey
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get('Background')
    if bg_node:
        bg_node.inputs[0].default_value = (0.95, 0.93, 0.85, 1)
    scene.world = world

    # Render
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

    # Convert everything to mesh
    print("Converting to mesh...")
    convert_all_to_mesh()

    # Join into single object
    print("Joining objects...")
    pendant = join_all()
    pendant.name = "cage_pendant"

    # Export STL
    stl_path = os.path.join(base_dir, "cage_pendant_blender_001.stl")
    print(f"Exporting STL: {stl_path}")
    export_stl(stl_path)

    # Render preview
    png_path = os.path.join(base_dir, "cage_pendant_blender_001.png")
    print(f"Rendering preview: {png_path}")
    render_preview(png_path)

    # Also save .blend file
    blend_path = os.path.join(base_dir, "cage_pendant_blender_001.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"Saved: {blend_path}")

    print("Done!")
