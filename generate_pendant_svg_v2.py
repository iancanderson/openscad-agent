"""
Generate precise SVG for cage pendant — v2
Uses FILLED SHAPES (not strokes) for OpenSCAD compatibility.
All bars are rectangles with rounded ends, ribbon is a filled path.
"""

import math

# ── Pendant dimensions (mm) ──────────────────────────────────
W = 24       # width
H = 40       # height
BAR_W = 1.3  # bar width/diameter
COLS = 5     # vertical bars
ROWS = 8     # horizontal bars

dx = W / (COLS - 1)
dz = H / (ROWS - 1)

# Offsets so everything is in positive coordinates
OX = 15      # x offset (room for ribbon overhang + blob)
OY = 8       # y offset (room for loop)

TOTAL_W = W + 2 * OX
TOTAL_H = H + OY + 15  # room for loop top + drip bottom

def svg_header():
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{TOTAL_W}mm" height="{TOTAL_H}mm"
     viewBox="0 0 {TOTAL_W} {TOTAL_H}">
'''

def svg_footer():
    return '</svg>\n'

# Rounded rectangle (a bar)
def hbar(x1, y, x2, w=BAR_W):
    """Horizontal bar from (x1,y) to (x2,y) with width w"""
    r = w / 2
    return f'  <rect x="{min(x1,x2):.3f}" y="{y - r:.3f}" width="{abs(x2-x1):.3f}" height="{w:.3f}" rx="{r:.3f}" fill="black"/>\n'

def vbar(x, y1, y2, w=BAR_W):
    """Vertical bar from (x,y1) to (x,y2) with width w"""
    r = w / 2
    return f'  <rect x="{x - r:.3f}" y="{min(y1,y2):.3f}" width="{w:.3f}" height="{abs(y2-y1):.3f}" rx="{r:.3f}" fill="black"/>\n'

def filled_circle(cx, cy, r):
    return f'  <circle cx="{cx:.3f}" cy="{cy:.3f}" r="{r:.3f}" fill="black"/>\n'

def filled_rect_round(x, y, w, h, rx=0.8):
    return f'  <rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{rx:.3f}" fill="black"/>\n'

def ring(cx, cy, outer_r, tube_r):
    """Filled ring (torus cross-section) — circle with hole"""
    inner_r = outer_r - tube_r
    outer_r2 = outer_r + tube_r
    # SVG donut using two circles and even-odd fill rule
    d = (
        f"M {cx - outer_r2:.3f},{cy:.3f} "
        f"A {outer_r2:.3f},{outer_r2:.3f} 0 1,0 {cx + outer_r2:.3f},{cy:.3f} "
        f"A {outer_r2:.3f},{outer_r2:.3f} 0 1,0 {cx - outer_r2:.3f},{cy:.3f} Z "
        f"M {cx - inner_r:.3f},{cy:.3f} "
        f"A {inner_r:.3f},{inner_r:.3f} 0 1,1 {cx + inner_r:.3f},{cy:.3f} "
        f"A {inner_r:.3f},{inner_r:.3f} 0 1,1 {cx - inner_r:.3f},{cy:.3f} Z"
    )
    return f'  <path d="{d}" fill="black" fill-rule="evenodd"/>\n'

def ribbon_path_outline(ox, oy, ribbon_w=2.2):
    """Generate filled ribbon path — thick S-curve as an outlined shape"""
    n = 300
    left_pts = []
    right_pts = []

    for i in range(n + 1):
        t = i / n
        z = t * H
        amp = W / 2 + 3
        # S-curve: sine wave 1.5 periods
        x = W / 2 + amp * math.sin(t * 1.5 * 2 * math.pi + math.pi / 4)

        # Bottom 25%: wavy organic
        if t > 0.75:
            wave_t = (t - 0.75) / 0.25
            smooth = wave_t * wave_t * (3 - 2 * wave_t)
            x += smooth * math.sin(wave_t * 3 * math.pi) * 4

        # Compute tangent for normal offset
        dt = 0.002
        t2 = min(1, t + dt)
        z2 = t2 * H
        x2_base = W / 2 + amp * math.sin(t2 * 1.5 * 2 * math.pi + math.pi / 4)
        if t2 > 0.75:
            wave_t2 = (t2 - 0.75) / 0.25
            smooth2 = wave_t2 * wave_t2 * (3 - 2 * wave_t2)
            x2_base += smooth2 * math.sin(wave_t2 * 3 * math.pi) * 4

        tdx = x2_base - x
        tdz = z2 - z
        tlen = math.sqrt(tdx*tdx + tdz*tdz) + 1e-6

        # Normal perpendicular to tangent (rotated 90°)
        nx = -tdz / tlen
        ny = tdx / tlen

        # Vary ribbon width — slightly wider in mid-section
        rw = ribbon_w / 2 * (0.85 + 0.15 * math.sin(t * math.pi))

        left_pts.append((ox + x + nx * rw, oy + z + ny * rw))
        right_pts.append((ox + x - nx * rw, oy + z - ny * rw))

    # Build closed path: left side forward, right side backward
    d = f"M {left_pts[0][0]:.2f},{left_pts[0][1]:.2f} "
    for p in left_pts[1:]:
        d += f"L {p[0]:.2f},{p[1]:.2f} "
    for p in reversed(right_pts):
        d += f"L {p[0]:.2f},{p[1]:.2f} "
    d += "Z"

    return f'  <path d="{d}" fill="black"/>\n'

def drip_blob_path(ox, oy):
    """Organic blob as bezier path"""
    grid_bottom = oy + H
    cx = ox + W * 0.45

    d = (
        # Start at top-center of blob
        f"M {cx - 1.5:.1f},{grid_bottom + 0.5:.1f} "
        # Left drip stream merging into puddle
        f"C {cx - 2:.1f},{grid_bottom + 2:.1f} "
        f"  {cx - 6:.1f},{grid_bottom + 3:.1f} "
        f"  {cx - 9:.1f},{grid_bottom + 4:.1f} "
        # Left tip extending out
        f"C {cx - 12:.1f},{grid_bottom + 4.5:.1f} "
        f"  {cx - 14:.1f},{grid_bottom + 5:.1f} "
        f"  {cx - 13:.1f},{grid_bottom + 6:.1f} "
        # Left bottom curve
        f"C {cx - 12:.1f},{grid_bottom + 7:.1f} "
        f"  {cx - 8:.1f},{grid_bottom + 7:.1f} "
        f"  {cx - 5:.1f},{grid_bottom + 7.5:.1f} "
        # Bottom center
        f"C {cx - 2:.1f},{grid_bottom + 8:.1f} "
        f"  {cx + 2:.1f},{grid_bottom + 9:.1f} "
        f"  {cx + 5:.1f},{grid_bottom + 8:.1f} "
        # Right bottom
        f"C {cx + 8:.1f},{grid_bottom + 7:.1f} "
        f"  {cx + 11:.1f},{grid_bottom + 6.5:.1f} "
        f"  {cx + 13:.1f},{grid_bottom + 6:.1f} "
        # Right tip
        f"C {cx + 14:.1f},{grid_bottom + 5:.1f} "
        f"  {cx + 12:.1f},{grid_bottom + 4:.1f} "
        f"  {cx + 9:.1f},{grid_bottom + 3.5:.1f} "
        # Right drip stream back up
        f"C {cx + 6:.1f},{grid_bottom + 3:.1f} "
        f"  {cx + 3:.1f},{grid_bottom + 1.5:.1f} "
        f"  {cx + 2:.1f},{grid_bottom + 0.5:.1f} "
        f"Z"
    )

    svg = f'  <path d="{d}" fill="black"/>\n'

    # Drip streams connecting cage to blob
    svg += vbar(cx, grid_bottom - 1, grid_bottom + 2, w=2.5)
    svg += vbar(cx + 4, grid_bottom - 1, grid_bottom + 1.5, w=1.5)
    svg += vbar(cx - 3.5, grid_bottom - 1, grid_bottom + 1.5, w=1.2)

    return svg


def make_full_svg():
    svg = svg_header()

    ox = OX
    oy = OY

    # ── Loop ──
    loop_cx = ox + W / 2
    loop_cy = oy - 4
    loop_R = 3.0
    loop_tube = 0.75
    svg += ring(loop_cx, loop_cy, loop_R, loop_tube)
    # Connector post
    svg += vbar(loop_cx, loop_cy + loop_R + loop_tube, oy, w=1.4)

    # ── Grid bars ──
    # Vertical bars
    for i in range(COLS):
        x = ox + i * dx
        svg += vbar(x, oy, oy + H)

    # Horizontal bars
    for j in range(ROWS):
        y = oy + j * dz
        svg += hbar(ox, y, ox + W)

    # ── Ribbon ──
    svg += ribbon_path_outline(ox, oy)

    # ── Cube accent ──
    # Position: upper-right, just below 2nd horizontal bar
    cube_w = 4.5
    cube_h = 4.5
    cube_x = ox + W * 0.65
    cube_y = oy + dz * 1.3 - cube_h / 2
    svg += filled_rect_round(cube_x, cube_y, cube_w, cube_h, rx=0.8)
    # Stem connecting cube to nearest bar
    svg += vbar(cube_x + cube_w/2, cube_y + cube_h, oy + dz * 2, w=0.8)

    # ── Drip blob ──
    svg += drip_blob_path(ox, oy)

    svg += svg_footer()
    return svg


if __name__ == "__main__":
    import os
    outdir = os.path.dirname(os.path.abspath(__file__))

    # Full combined SVG
    fpath = os.path.join(outdir, "pendant_v2.svg")
    with open(fpath, 'w') as f:
        f.write(make_full_svg())
    print(f"Written: {fpath}")

    # Grid-only SVG (for separate layer)
    svg = svg_header()
    ox, oy = OX, OY
    for i in range(COLS):
        x = ox + i * dx
        svg += vbar(x, oy, oy + H)
    for j in range(ROWS):
        y = oy + j * dz
        svg += hbar(ox, y, ox + W)
    # Loop
    loop_cx = ox + W / 2
    loop_cy = oy - 4
    svg += ring(loop_cx, loop_cy, 3.0, 0.75)
    svg += vbar(loop_cx, loop_cy + 3.75, oy, w=1.4)
    svg += svg_footer()
    with open(os.path.join(outdir, "grid_only.svg"), 'w') as f:
        f.write(svg)
    print("Written: grid_only.svg")

    # Ribbon-only SVG
    svg = svg_header()
    svg += ribbon_path_outline(OX, OY)
    svg += svg_footer()
    with open(os.path.join(outdir, "ribbon_only.svg"), 'w') as f:
        f.write(svg)
    print("Written: ribbon_only.svg")

    # Blob-only SVG
    svg = svg_header()
    svg += drip_blob_path(OX, OY)
    svg += svg_footer()
    with open(os.path.join(outdir, "blob_only.svg"), 'w') as f:
        f.write(svg)
    print("Written: blob_only.svg")

    # Cube-only SVG
    svg = svg_header()
    cube_x = OX + W * 0.65
    cube_y = OY + dz * 1.3 - 4.5 / 2
    svg += filled_rect_round(cube_x, cube_y, 4.5, 4.5, rx=0.8)
    svg += vbar(cube_x + 4.5/2, cube_y + 4.5, OY + dz * 2, w=0.8)
    svg += svg_footer()
    with open(os.path.join(outdir, "cube_only.svg"), 'w') as f:
        f.write(svg)
    print("Written: cube_only.svg")

    print("\nAll SVGs generated!")
