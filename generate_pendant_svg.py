"""
Generate precise SVG paths for the cage pendant, matching the reference image.
Creates separate SVG files for each layer:
  - cage_grid.svg:  The rectangular bar grid
  - ribbon.svg:     The flowing helical ribbon (front view projection)
  - cube_accent.svg: The rounded cube on a stem
  - drip_blob.svg:  The organic melting puddle
  - pendant_full.svg: All elements combined (for preview)

Each SVG is sized in mm for direct OpenSCAD import.
"""

import math

# ── Pendant dimensions (mm) ──────────────────────────────────
W = 24       # width
H = 40       # height
BAR = 1.3    # bar diameter (stroke width)
COLS = 5     # vertical bars
ROWS = 8     # horizontal bars

# Grid spacing
dx = W / (COLS - 1)
dz = H / (ROWS - 1)

# ── SVG helpers ──────────────────────────────────────────────

def svg_header(w, h, name="pendant"):
    # viewBox in mm, SVG uses mm units
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{w}mm" height="{h}mm"
     viewBox="0 0 {w} {h}">
'''

def svg_footer():
    return '</svg>\n'

def line(x1, y1, x2, y2, sw=BAR):
    return f'  <line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="black" stroke-width="{sw:.2f}" stroke-linecap="round"/>\n'

def circle(cx, cy, r):
    return f'  <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="black"/>\n'

def rect_round(x, y, w, h, rx=0.5):
    return f'  <rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" fill="black"/>\n'

def path(d, fill="black", stroke="none", sw=0):
    s = f'  <path d="{d}" fill="{fill}"'
    if stroke != "none":
        s += f' stroke="{stroke}" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round"'
    s += '/>\n'
    return s

# ── 1. Cage Grid ─────────────────────────────────────────────

def make_grid_svg():
    # Extra margins for loop and drip
    margin_top = 10     # space for loop above
    margin_bot = 12     # space for drip below
    total_h = H + margin_top + margin_bot
    total_w = W + 6     # side margins
    ox = 3              # x offset
    oy = margin_top     # y offset (grid starts here)

    svg = svg_header(total_w, total_h, "grid")

    # Vertical bars
    for i in range(COLS):
        x = ox + i * dx
        svg += line(x, oy, x, oy + H)

    # Horizontal bars
    for j in range(ROWS):
        y = oy + j * dz
        svg += line(ox, y, ox + W, y)

    svg += svg_footer()
    return svg

# ── 2. Ribbon (front-view S-curve) ───────────────────────────

def make_ribbon_svg():
    margin_top = 10
    margin_bot = 12
    total_h = H + margin_top + margin_bot
    total_w = W + 6
    ox = 3
    oy = margin_top

    svg = svg_header(total_w, total_h, "ribbon")

    # The ribbon from the front view looks like an S-curve / sine wave
    # that goes from top-right area, sweeps left, then right, then left at bottom
    # It's a thick tubular curve - we draw it as a thick stroked path

    ribbon_w = 2.5  # ribbon tube diameter

    # Generate smooth S-curve using cubic bezier
    # Looking at the reference: ribbon starts upper-right, curves left across middle,
    # curves right at bottom, becomes wavy

    # Points along the ribbon path (front view projection of helix)
    # The helix wraps 1.5 turns, so from front view: sine wave with 1.5 periods
    points = []
    n = 200
    for i in range(n + 1):
        t = i / n
        # Z goes from top to bottom
        z = t * H
        # X: sine wave with 1.5 periods, amplitude = half the cage width + some overflow
        amp = W / 2 + 2
        x = W / 2 + amp * math.sin(t * 1.5 * 2 * math.pi + math.pi / 4)

        # At the bottom 25%, add waviness (organic melt transition)
        if t > 0.75:
            wave_t = (t - 0.75) / 0.25
            wave_t_smooth = wave_t * wave_t * (3 - 2 * wave_t)  # smoothstep
            x += wave_t_smooth * math.sin(wave_t * 3 * math.pi) * 4

        points.append((ox + x, oy + z))

    # Build SVG path from points (polyline with thick stroke)
    d = f"M {points[0][0]:.2f},{points[0][1]:.2f}"
    for p in points[1:]:
        d += f" L {p[0]:.2f},{p[1]:.2f}"

    svg += path(d, fill="none", stroke="black", sw=ribbon_w)
    svg += svg_footer()
    return svg

# ── 3. Cube Accent ───────────────────────────────────────────

def make_cube_svg():
    margin_top = 10
    margin_bot = 12
    total_h = H + margin_top + margin_bot
    total_w = W + 6
    ox = 3
    oy = margin_top

    svg = svg_header(total_w, total_h, "cube")

    # Cube position: upper-right, just below top bar
    cube_w = 4.5
    cube_h = 4.5  # from front view it appears roughly square
    cube_x = ox + W * 0.68
    cube_y = oy + dz * 1.5 - cube_h / 2  # between 1st and 2nd row from top

    # Stem from grid to cube
    stem_x = cube_x + cube_w / 2
    stem_y1 = cube_y + cube_h  # bottom of cube
    stem_y2 = oy + dz * 2     # connects to 3rd horizontal bar
    svg += line(stem_x, stem_y1, stem_x, stem_y2, sw=0.8)

    # Rounded square
    svg += rect_round(cube_x, cube_y, cube_w, cube_h, rx=0.8)

    svg += svg_footer()
    return svg

# ── 4. Drip Blob ─────────────────────────────────────────────

def make_drip_svg():
    margin_top = 10
    margin_bot = 12
    total_h = H + margin_top + margin_bot
    total_w = W + 6
    ox = 3
    oy = margin_top

    svg = svg_header(total_w, total_h, "drip")

    # Organic puddle below the grid
    # From the reference: it's an asymmetric blob with finger-like extensions
    grid_bottom = oy + H
    blob_cy = grid_bottom + 5

    # Main organic puddle shape using a bezier path
    # Centered roughly under the grid, extends asymmetrically
    cx = ox + W * 0.45

    # Organic blob outline
    d = (
        f"M {cx - 2:.1f},{grid_bottom:.1f} "          # drip start left
        f"C {cx - 3:.1f},{grid_bottom + 2:.1f} "      # curve down
        f"  {cx - 10:.1f},{grid_bottom + 4:.1f} "     # extend left
        f"  {cx - 12:.1f},{grid_bottom + 5:.1f} "     # left tip
        f"C {cx - 13:.1f},{grid_bottom + 5.5:.1f} "   # round left edge
        f"  {cx - 11:.1f},{grid_bottom + 7:.1f} "
        f"  {cx - 8:.1f},{grid_bottom + 6.5:.1f} "    # curve back
        f"C {cx - 5:.1f},{grid_bottom + 6:.1f} "
        f"  {cx - 3:.1f},{grid_bottom + 7.5:.1f} "
        f"  {cx:.1f},{grid_bottom + 8:.1f} "          # bottom center
        f"C {cx + 4:.1f},{grid_bottom + 8.5:.1f} "
        f"  {cx + 8:.1f},{grid_bottom + 7:.1f} "
        f"  {cx + 10:.1f},{grid_bottom + 6:.1f} "     # right side
        f"C {cx + 12:.1f},{grid_bottom + 5:.1f} "
        f"  {cx + 13:.1f},{grid_bottom + 4:.1f} "
        f"  {cx + 11:.1f},{grid_bottom + 3.5:.1f} "   # right tip
        f"C {cx + 9:.1f},{grid_bottom + 3:.1f} "
        f"  {cx + 5:.1f},{grid_bottom + 2:.1f} "
        f"  {cx + 3:.1f},{grid_bottom:.1f} "          # back to top right
        f"Z"
    )
    svg += path(d, fill="black")

    # Drip streams from grid bottom to blob
    svg += line(cx, grid_bottom - 0.5, cx, grid_bottom + 2, sw=2.5)
    svg += line(cx + 4, grid_bottom - 0.5, cx + 3.5, grid_bottom + 1.5, sw=1.5)
    svg += line(cx - 3, grid_bottom - 0.5, cx - 2.5, grid_bottom + 1.5, sw=1.2)

    svg += svg_footer()
    return svg

# ── 5. Loop ──────────────────────────────────────────────────

def make_loop_svg():
    margin_top = 10
    margin_bot = 12
    total_h = H + margin_top + margin_bot
    total_w = W + 6
    ox = 3
    oy = margin_top

    svg = svg_header(total_w, total_h, "loop")

    # Hanging loop centered above grid
    loop_cx = ox + W / 2
    loop_cy = oy - 4
    loop_r = 3.0
    loop_tube = 1.5  # tube diameter

    # Ring (circle with thick stroke, no fill)
    svg += f'  <circle cx="{loop_cx:.2f}" cy="{loop_cy:.2f}" r="{loop_r:.2f}" fill="none" stroke="black" stroke-width="{loop_tube:.2f}"/>\n'

    # Connector from loop bottom to grid top
    svg += line(loop_cx, loop_cy + loop_r + loop_tube/2, loop_cx, oy, sw=1.5)

    svg += svg_footer()
    return svg

# ── 6. Full Combined ─────────────────────────────────────────

def make_full_svg():
    margin_top = 10
    margin_bot = 12
    total_h = H + margin_top + margin_bot
    total_w = W + 6
    ox = 3
    oy = margin_top

    svg = svg_header(total_w, total_h, "full")
    svg += '  <g fill="none" stroke="black">\n'

    # Grid
    for i in range(COLS):
        x = ox + i * dx
        svg += f'    <line x1="{x:.2f}" y1="{oy:.2f}" x2="{x:.2f}" y2="{oy + H:.2f}" stroke-width="{BAR:.2f}" stroke-linecap="round"/>\n'
    for j in range(ROWS):
        y = oy + j * dz
        svg += f'    <line x1="{ox:.2f}" y1="{y:.2f}" x2="{ox + W:.2f}" y2="{y:.2f}" stroke-width="{BAR:.2f}" stroke-linecap="round"/>\n'

    svg += '  </g>\n'

    # Loop
    loop_cx = ox + W / 2
    loop_cy = oy - 4
    svg += f'  <circle cx="{loop_cx:.2f}" cy="{loop_cy:.2f}" r="3" fill="none" stroke="black" stroke-width="1.5"/>\n'
    svg += line(loop_cx, loop_cy + 3 + 0.75, loop_cx, oy, sw=1.5)

    # Ribbon (thick S-curve)
    points = []
    n = 200
    for i in range(n + 1):
        t = i / n
        z = t * H
        amp = W / 2 + 2
        x = W / 2 + amp * math.sin(t * 1.5 * 2 * math.pi + math.pi / 4)
        if t > 0.75:
            wave_t = (t - 0.75) / 0.25
            wave_t_smooth = wave_t * wave_t * (3 - 2 * wave_t)
            x += wave_t_smooth * math.sin(wave_t * 3 * math.pi) * 4
        points.append((ox + x, oy + z))

    d = f"M {points[0][0]:.2f},{points[0][1]:.2f}"
    for p in points[1:]:
        d += f" L {p[0]:.2f},{p[1]:.2f}"
    svg += path(d, fill="none", stroke="black", sw=2.5)

    # Cube
    cube_w, cube_h = 4.5, 4.5
    cube_x = ox + W * 0.68
    cube_y = oy + dz * 1.5 - cube_h / 2
    svg += rect_round(cube_x, cube_y, cube_w, cube_h, rx=0.8)
    svg += line(cube_x + cube_w/2, cube_y + cube_h, cube_x + cube_w/2, oy + dz * 2, sw=0.8)

    # Drip blob
    grid_bottom = oy + H
    cx = ox + W * 0.45
    d = (
        f"M {cx - 2:.1f},{grid_bottom:.1f} "
        f"C {cx - 3:.1f},{grid_bottom + 2:.1f} "
        f"  {cx - 10:.1f},{grid_bottom + 4:.1f} "
        f"  {cx - 12:.1f},{grid_bottom + 5:.1f} "
        f"C {cx - 13:.1f},{grid_bottom + 5.5:.1f} "
        f"  {cx - 11:.1f},{grid_bottom + 7:.1f} "
        f"  {cx - 8:.1f},{grid_bottom + 6.5:.1f} "
        f"C {cx - 5:.1f},{grid_bottom + 6:.1f} "
        f"  {cx - 3:.1f},{grid_bottom + 7.5:.1f} "
        f"  {cx:.1f},{grid_bottom + 8:.1f} "
        f"C {cx + 4:.1f},{grid_bottom + 8.5:.1f} "
        f"  {cx + 8:.1f},{grid_bottom + 7:.1f} "
        f"  {cx + 10:.1f},{grid_bottom + 6:.1f} "
        f"C {cx + 12:.1f},{grid_bottom + 5:.1f} "
        f"  {cx + 13:.1f},{grid_bottom + 4:.1f} "
        f"  {cx + 11:.1f},{grid_bottom + 3.5:.1f} "
        f"C {cx + 9:.1f},{grid_bottom + 3:.1f} "
        f"  {cx + 5:.1f},{grid_bottom + 2:.1f} "
        f"  {cx + 3:.1f},{grid_bottom:.1f} "
        f"Z"
    )
    svg += path(d, fill="black")
    svg += line(cx, grid_bottom - 0.5, cx, grid_bottom + 2, sw=2.5)
    svg += line(cx + 4, grid_bottom - 0.5, cx + 3.5, grid_bottom + 1.5, sw=1.5)
    svg += line(cx - 3, grid_bottom - 0.5, cx - 2.5, grid_bottom + 1.5, sw=1.2)

    svg += svg_footer()
    return svg


# ── Generate all SVGs ────────────────────────────────────────

if __name__ == "__main__":
    import os
    outdir = os.path.dirname(os.path.abspath(__file__))

    files = {
        "cage_grid.svg": make_grid_svg(),
        "ribbon.svg": make_ribbon_svg(),
        "cube_accent.svg": make_cube_svg(),
        "drip_blob.svg": make_drip_svg(),
        "loop.svg": make_loop_svg(),
        "pendant_full.svg": make_full_svg(),
    }

    for name, content in files.items():
        fpath = os.path.join(outdir, name)
        with open(fpath, 'w') as f:
            f.write(content)
        print(f"Written: {fpath}")

    print("\nDone! Import into OpenSCAD with:")
    print('  import("pendant_full.svg");')
    print('  linear_extrude(height=2) import("cage_grid.svg");')
