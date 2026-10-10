"""
Generate pendant SVG v4 — Major fixes:
- Ribbon amplitude reduced to stay near grid boundary
- Blob is organic puddle flowing from grid bottom (no separate connectors)
- Cube is flatter, positioned just below top bar
- 1.5-turn helix with tighter wrapping
"""

import math

W = 24; H = 40; BAR_W = 1.3; COLS = 5; ROWS = 8
dx = W / (COLS - 1); dz = H / (ROWS - 1)
OX = 16; OY = 10
TOTAL_W = W + 2 * OX; TOTAL_H = H + OY + 16

def svg_header():
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{TOTAL_W}mm" height="{TOTAL_H}mm"
     viewBox="0 0 {TOTAL_W} {TOTAL_H}">
'''

def svg_footer():
    return '</svg>\n'

def hbar(x1, y, x2, w=BAR_W):
    r = w / 2
    return f'  <rect x="{min(x1,x2):.3f}" y="{y-r:.3f}" width="{abs(x2-x1):.3f}" height="{w:.3f}" rx="{r:.3f}" fill="black"/>\n'

def vbar(x, y1, y2, w=BAR_W):
    r = w / 2
    return f'  <rect x="{x-r:.3f}" y="{min(y1,y2):.3f}" width="{w:.3f}" height="{abs(y2-y1):.3f}" rx="{r:.3f}" fill="black"/>\n'

def ring(cx, cy, R, tube):
    outer = R + tube; inner = R - tube
    d = (f"M {cx-outer:.3f},{cy:.3f} "
         f"A {outer:.3f},{outer:.3f} 0 1,0 {cx+outer:.3f},{cy:.3f} "
         f"A {outer:.3f},{outer:.3f} 0 1,0 {cx-outer:.3f},{cy:.3f} Z "
         f"M {cx-inner:.3f},{cy:.3f} "
         f"A {inner:.3f},{inner:.3f} 0 1,1 {cx+inner:.3f},{cy:.3f} "
         f"A {inner:.3f},{inner:.3f} 0 1,1 {cx-inner:.3f},{cy:.3f} Z")
    return f'  <path d="{d}" fill="black" fill-rule="evenodd"/>\n'

def filled_rect_round(x, y, w, h, rx=0.8):
    return f'  <rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{rx:.3f}" fill="black"/>\n'

def ribbon_path(ox, oy, rw=2.2):
    """Ribbon: ~1.5 turns helical wrapping, stays within grid bounds + small overshoot.
    Starts from upper-left, sweeps right at ~1/3, left at ~2/3, right at bottom."""
    n = 500
    left, right = [], []

    for i in range(n + 1):
        t = i / n
        z = t * H

        # Amplitude: just slightly beyond grid edge (W/2 = 12, so amp ~13-14)
        amp = (W / 2 + 1.5) * (1 + t * 0.08)

        # 1.5 turns: starts left, goes right, left, right
        # Phase offset so it starts at upper-left
        phase = t * 1.5 * 2 * math.pi - math.pi * 0.6
        x = W / 2 + amp * math.sin(phase)

        # Clamp x to stay within reasonable bounds (grid ± 3mm)
        x = max(-3, min(W + 3, x))

        # Tangent for ribbon width normal
        dt = 0.001
        t2 = min(1, t + dt)
        z2 = t2 * H
        amp2 = (W / 2 + 1.5) * (1 + t2 * 0.08)
        phase2 = t2 * 1.5 * 2 * math.pi - math.pi * 0.6
        x2 = W / 2 + amp2 * math.sin(phase2)
        x2 = max(-3, min(W + 3, x2))

        tdx = x2 - x; tdz = z2 - z
        tlen = math.sqrt(tdx*tdx + tdz*tdz) + 1e-9
        nx = -tdz / tlen; ny = tdx / tlen

        # Ribbon width varies slightly (thicker in middle)
        hw = rw / 2 * (0.85 + 0.15 * math.sin(t * math.pi))

        left.append((ox + x + nx*hw, oy + z + ny*hw))
        right.append((ox + x - nx*hw, oy + z - ny*hw))

    d = f"M {left[0][0]:.2f},{left[0][1]:.2f} "
    for p in left[1:]: d += f"L {p[0]:.2f},{p[1]:.2f} "
    for p in reversed(right): d += f"L {p[0]:.2f},{p[1]:.2f} "
    d += "Z"
    return f'  <path d="{d}" fill="black"/>\n'

def drip_blob(ox, oy):
    """Organic melting puddle that flows from grid bottom.
    Wider, flatter, asymmetric — like liquid metal pooling."""
    gb = oy + H  # grid bottom y
    cx = ox + W / 2  # center x of grid

    # Main puddle shape — wide, flat, organic
    # Start from center-bottom of grid, spread outward
    d = (
        # Top edge — connects to grid bottom
        f"M {cx - 3:.1f},{gb:.1f} "
        # Flow left
        f"C {cx - 5:.1f},{gb + 1:.1f} {cx - 8:.1f},{gb + 1.5:.1f} {cx - 11:.1f},{gb + 2.5:.1f} "
        # Left extension — organic finger
        f"C {cx - 14:.1f},{gb + 3.5:.1f} {cx - 16:.1f},{gb + 4:.1f} {cx - 15:.1f},{gb + 5.5:.1f} "
        # Bottom-left curve
        f"C {cx - 14:.1f},{gb + 7:.1f} {cx - 11:.1f},{gb + 8:.1f} {cx - 7:.1f},{gb + 8.5:.1f} "
        # Bottom center
        f"C {cx - 3:.1f},{gb + 9:.1f} {cx + 1:.1f},{gb + 9.5:.1f} {cx + 5:.1f},{gb + 9:.1f} "
        # Bottom-right
        f"C {cx + 9:.1f},{gb + 8.5:.1f} {cx + 13:.1f},{gb + 7.5:.1f} {cx + 15:.1f},{gb + 6:.1f} "
        # Right extension
        f"C {cx + 16:.1f},{gb + 4.5:.1f} {cx + 14:.1f},{gb + 3:.1f} {cx + 11:.1f},{gb + 2:.1f} "
        # Flow back to top-right
        f"C {cx + 8:.1f},{gb + 1:.1f} {cx + 5:.1f},{gb + 0.5:.1f} {cx + 3:.1f},{gb:.1f} "
        "Z"
    )
    svg = f'  <path d="{d}" fill="black"/>\n'
    return svg

def make_all():
    svg = svg_header()
    ox, oy = OX, OY

    # Hanging loop
    lcx = ox + W/2; lcy = oy - 5
    svg += ring(lcx, lcy, 3.0, 0.7)
    svg += vbar(lcx, lcy + 3.7, oy + 0.5, w=1.4)

    # Grid
    for i in range(COLS):
        svg += vbar(ox + i*dx, oy, oy + H)
    for j in range(ROWS):
        svg += hbar(ox, oy + j*dz, ox + W)

    # Ribbon
    svg += ribbon_path(ox, oy)

    # Cube — flatter, just below top bar, upper-right area
    cw = 5.5; ch = 3.0  # wider than tall
    cx = ox + W * 0.62; cy = oy + dz * 0.5 + 0.5
    svg += filled_rect_round(cx, cy, cw, ch, rx=0.8)
    # Thin stem connecting to bar below
    svg += vbar(cx + cw/2, cy + ch, oy + dz, w=0.7)

    # Drip blob
    svg += drip_blob(ox, oy)

    svg += svg_footer()
    return svg


if __name__ == "__main__":
    import os
    d = os.path.dirname(os.path.abspath(__file__))

    # Full combined
    with open(os.path.join(d, "pendant_v4.svg"), 'w') as f:
        f.write(make_all())
    print("Written: pendant_v4.svg")

    ox, oy = OX, OY

    # Grid + loop
    svg = svg_header()
    lcx = ox + W/2; lcy = oy - 5
    svg += ring(lcx, lcy, 3.0, 0.7)
    svg += vbar(lcx, lcy + 3.7, oy + 0.5, w=1.4)
    for i in range(COLS): svg += vbar(ox + i*dx, oy, oy + H)
    for j in range(ROWS): svg += hbar(ox, oy + j*dz, ox + W)
    svg += svg_footer()
    with open(os.path.join(d, "grid_v4.svg"), 'w') as f: f.write(svg)
    print("Written: grid_v4.svg")

    # Ribbon
    svg = svg_header()
    svg += ribbon_path(ox, oy)
    svg += svg_footer()
    with open(os.path.join(d, "ribbon_v4.svg"), 'w') as f: f.write(svg)
    print("Written: ribbon_v4.svg")

    # Blob
    svg = svg_header()
    svg += drip_blob(ox, oy)
    svg += svg_footer()
    with open(os.path.join(d, "blob_v4.svg"), 'w') as f: f.write(svg)
    print("Written: blob_v4.svg")

    # Cube
    svg = svg_header()
    cw = 5.5; ch = 3.0
    cx = ox + W * 0.62; cy = oy + dz * 0.5 + 0.5
    svg += filled_rect_round(cx, cy, cw, ch, rx=0.8)
    svg += vbar(cx + cw/2, cy + ch, oy + dz, w=0.7)
    svg += svg_footer()
    with open(os.path.join(d, "cube_v4.svg"), 'w') as f: f.write(svg)
    print("Written: cube_v4.svg")
