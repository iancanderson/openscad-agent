"""
Generate pendant SVG v5 — Final refinements:
- Ribbon: smooth sinusoidal without harsh clamping, 1.5 turns
- Blob: larger, asymmetric with organic finger extensions + drip streams
- Cube: flat, well-positioned near top bar
- Grid: 5x8 bars with loop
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

def ribbon_path(ox, oy, rw=2.4):
    """Ribbon: smooth ~1.5 turns. Amplitude stays within grid width ± small margin.
    No harsh clamping — uses smooth amplitude envelope."""
    n = 500
    left, right = [], []

    def ribbon_x(t):
        """X position of ribbon center at parameter t (0..1)"""
        z = t * H
        # Base amplitude: slightly less than half-grid so ribbon just reaches edges
        amp = W / 2 * 0.95
        # 1.5 turns from top to bottom
        phase = t * 1.5 * 2 * math.pi - math.pi * 0.55
        x = W / 2 + amp * math.sin(phase)
        return x, z

    for i in range(n + 1):
        t = i / n
        x, z = ribbon_x(t)

        # Tangent for normal direction
        dt = 0.0005
        t2 = min(1, t + dt)
        x2, z2 = ribbon_x(t2)

        tdx = x2 - x; tdz = z2 - z
        tlen = math.sqrt(tdx*tdx + tdz*tdz) + 1e-9
        nx = -tdz / tlen; ny = tdx / tlen

        # Ribbon width: slightly thicker in middle
        hw = rw / 2 * (0.85 + 0.15 * math.sin(t * math.pi))

        left.append((ox + x + nx*hw, oy + z + ny*hw))
        right.append((ox + x - nx*hw, oy + z - ny*hw))

    d = f"M {left[0][0]:.2f},{left[0][1]:.2f} "
    for p in left[1:]: d += f"L {p[0]:.2f},{p[1]:.2f} "
    for p in reversed(right): d += f"L {p[0]:.2f},{p[1]:.2f} "
    d += "Z"
    return f'  <path d="{d}" fill="black"/>\n'

def drip_blob(ox, oy):
    """Organic melting puddle — larger, asymmetric, with finger extensions.
    Several drip streams flow from the grid bottom into the puddle."""
    gb = oy + H  # grid bottom y
    cx = ox + W / 2  # center x of grid

    svg = ""

    # Drip streams from grid bottom (thin lines merging into blob)
    svg += vbar(cx - 2, gb - 0.5, gb + 3, w=1.8)
    svg += vbar(cx + 4, gb - 0.5, gb + 2.5, w=1.2)
    svg += vbar(cx - 6, gb - 0.3, gb + 2, w=1.0)

    # Main puddle shape — wide, organic, asymmetric
    d = (
        # Top edge — wide connection from drip streams
        f"M {cx - 4:.1f},{gb + 1:.1f} "
        # Left side flows out
        f"C {cx - 7:.1f},{gb + 1.5:.1f} {cx - 10:.1f},{gb + 2:.1f} {cx - 13:.1f},{gb + 3:.1f} "
        # Left finger extension
        f"C {cx - 15.5:.1f},{gb + 3.8:.1f} {cx - 16.5:.1f},{gb + 4.5:.1f} {cx - 15:.1f},{gb + 6:.1f} "
        # Bottom-left, curving inward
        f"C {cx - 14:.1f},{gb + 7:.1f} {cx - 11:.1f},{gb + 8:.1f} {cx - 8:.1f},{gb + 8.5:.1f} "
        # Bottom center — lowest point
        f"C {cx - 4:.1f},{gb + 9:.1f} {cx - 1:.1f},{gb + 9.5:.1f} {cx + 2:.1f},{gb + 9.5:.1f} "
        # Bottom right
        f"C {cx + 6:.1f},{gb + 9:.1f} {cx + 10:.1f},{gb + 8:.1f} {cx + 13:.1f},{gb + 7:.1f} "
        # Right finger extension
        f"C {cx + 15:.1f},{gb + 6:.1f} {cx + 16:.1f},{gb + 4.5:.1f} {cx + 14:.1f},{gb + 3.5:.1f} "
        # Right side back up
        f"C {cx + 12:.1f},{gb + 2.5:.1f} {cx + 9:.1f},{gb + 1.5:.1f} {cx + 6:.1f},{gb + 1:.1f} "
        # Close at top
        f"C {cx + 5:.1f},{gb + 0.8:.1f} {cx + 4:.1f},{gb + 0.5:.1f} {cx + 4:.1f},{gb + 1:.1f} "
        "Z"
    )
    svg += f'  <path d="{d}" fill="black"/>\n'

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

    # Cube — flat rounded rect, upper-right, just below 1st horizontal bar
    cw = 5.5; ch = 3.0
    cx = ox + W * 0.62; cy = oy + dz * 0.5 + 0.5
    svg += filled_rect_round(cx, cy, cw, ch, rx=0.8)
    svg += vbar(cx + cw/2, cy + ch, oy + dz, w=0.7)

    # Drip blob
    svg += drip_blob(ox, oy)

    svg += svg_footer()
    return svg


if __name__ == "__main__":
    import os
    d = os.path.dirname(os.path.abspath(__file__))

    # Full combined
    with open(os.path.join(d, "pendant_v5.svg"), 'w') as f:
        f.write(make_all())
    print("Written: pendant_v5.svg")

    ox, oy = OX, OY

    # Grid + loop
    svg = svg_header()
    lcx = ox + W/2; lcy = oy - 5
    svg += ring(lcx, lcy, 3.0, 0.7)
    svg += vbar(lcx, lcy + 3.7, oy + 0.5, w=1.4)
    for i in range(COLS): svg += vbar(ox + i*dx, oy, oy + H)
    for j in range(ROWS): svg += hbar(ox, oy + j*dz, ox + W)
    svg += svg_footer()
    with open(os.path.join(d, "grid_v5.svg"), 'w') as f: f.write(svg)
    print("Written: grid_v5.svg")

    # Ribbon
    svg = svg_header()
    svg += ribbon_path(ox, oy)
    svg += svg_footer()
    with open(os.path.join(d, "ribbon_v5.svg"), 'w') as f: f.write(svg)
    print("Written: ribbon_v5.svg")

    # Blob
    svg = svg_header()
    svg += drip_blob(ox, oy)
    svg += svg_footer()
    with open(os.path.join(d, "blob_v5.svg"), 'w') as f: f.write(svg)
    print("Written: blob_v5.svg")

    # Cube
    svg = svg_header()
    cw = 5.5; ch = 3.0
    cx = ox + W * 0.62; cy = oy + dz * 0.5 + 0.5
    svg += filled_rect_round(cx, cy, cw, ch, rx=0.8)
    svg += vbar(cx + cw/2, cy + ch, oy + dz, w=0.7)
    svg += svg_footer()
    with open(os.path.join(d, "cube_v5.svg"), 'w') as f: f.write(svg)
    print("Written: cube_v5.svg")
