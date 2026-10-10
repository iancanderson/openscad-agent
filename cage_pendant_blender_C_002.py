"""
Cage Pendant — Blender Python script  (Agent C, iteration 002)
Focus: grid, hanging loop, accent cube improvements.

Changes from C_001:
- Hanging loop connector: true triangular/wedge taper shape, more visible
- Accent cube: flatter, less subdivision (keeps cube shape), smaller overall
- Accent cube stem: thinner, shorter projection
- Grid: unchanged (looks good)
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
    """Create the single-layer flat grid at y=0.
    5 vertical bars x 8 horizontal bars, all cylindrical."""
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


def create_wedge_connector(center_x, center_y, bottom_z, top_z,
                           base_width, top_width, depth, name="connector"):
    """Create a tapered wedge connector — wider at bottom, narrower at top.
    Uses a proper triangular profile for a clean taper look."""
    verts = []
    faces = []

    hw_b = base_width / 2
    hw_t = top_width / 2
    hd = depth / 2

    # Bottom face - wide
    verts.append((center_x - hw_b, center_y - hd, bottom_z))  # 0 - left front bottom
    verts.append((center_x + hw_b, center_y - hd, bottom_z))  # 1 - right front bottom
    verts.append((center_x + hw_b, center_y + hd, bottom_z))  # 2 - right back bottom
    verts.append((center_x - hw_b, center_y + hd, bottom_z))  # 3 - left back bottom

    # Top face - narrow
    verts.append((center_x - hw_t, center_y - hd, top_z))     # 4 - left front top
    verts.append((center_x + hw_t, center_y - hd, top_z))     # 5 - right front top
    verts.append((center_x + hw_t, center_y + hd, top_z))     # 6 - right back top
    verts.append((center_x - hw_t, center_y + hd, top_z))     # 7 - left back top

    # 6 faces
    faces.append((3, 2, 1, 0))  # bottom
    faces.append((4, 5, 6, 7))  # top
    faces.append((0, 1, 5, 4))  # front
    faces.append((2, 3, 7, 6))  # back
    faces.append((3, 0, 4, 7))  # left
    faces.append((1, 2, 6, 5))  # right

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    # Add a slight bevel modifier for smooth edges
    bevel = obj.modifiers.new(name="Bevel", type='BEVEL')
    bevel.width = 0.3
    bevel.segments = 2

    return obj


def create_hanging_loop():
    """Create a torus loop at the top with a tapered connector post.
    The connector is wider at the base where it meets the grid (triangular/tapered)."""
    center_x = WIDTH / 2
    post_bottom_z = HEIGHT
    connector_top_z = HEIGHT + 1.8  # Where the taper ends and the cylindrical post begins
    post_top_z = connector_top_z + 1.0  # Short cylindrical section
    torus_z = post_top_z + LOOP_MAJOR_R - LOOP_MINOR_R * 0.5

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

    # Tapered wedge connector at base (wider where it meets the grid)
    connector = create_wedge_connector(
        center_x=center_x,
        center_y=0,
        bottom_z=post_bottom_z,
        top_z=connector_top_z,
        base_width=5.0,   # wide at the grid
        top_width=1.6,    # narrow at the post
        depth=2.0,
        name="loop_connector"
    )

    # Cylindrical post from connector top to torus
    post = create_bar(
        (center_x, 0, connector_top_z - 0.2),
        (center_x, 0, torus_z - LOOP_MAJOR_R + LOOP_MINOR_R * 0.3),
        radius=0.8,
        name="loop_post"
    )

    return [torus, post, connector]


def create_ribbon():
    """Create the helical ribbon as a mesh tube along a helix path."""
    cx = WIDTH / 2
    cy = 0
    amp_x = WIDTH / 2 + 2.5
    amp_y = 5.5

    def smoothstep(edge0, edge1, x):
        t = max(0, min(1, (x - edge0) / (edge1 - edge0)))
        return t * t * (3 - 2 * t)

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
    """Create a small FLAT rounded cube on a thin stem projecting forward from the grid.
    The cube is wider than tall — a small, subtle accent element."""
    # Position: upper-right area, just below the first horizontal bar from top
    px = WIDTH * 0.72
    pz = HEIGHT - dz * 0.8  # Just below first hbar from top
    stem_len = 2.5  # Forward projection distance (shorter than C_001)

    # Thin stem projecting forward (in -y direction) from the grid plane
    stem = create_bar(
        (px, 0, pz),
        (px, -stem_len, pz),
        radius=0.3,
        name="cube_stem"
    )

    # Flat rounded cube — explicitly wider than tall
    # Scale: x=width, y=depth, z=height
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(px, -stem_len - CUBE_D * 0.3, pz),
        scale=(CUBE_W, CUBE_D, CUBE_H)
    )
    cube = bpy.context.active_object
    cube.name = "accent_cube"

    # Use subdivision level 1 to keep it more cube-shaped while still rounded
    subsurf = cube.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 1
    subsurf.render_levels = 1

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

    stl_path = os.path.join(base_dir, "cage_pendant_blender_C_002.stl")
    print(f"Exporting STL: {stl_path}")
    export_stl(stl_path)

    print("Done!")
