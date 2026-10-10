"""
Generate pendant SVG v6 — Final polish:
- Ribbon: amplitude slightly exceeds grid (wraps around), smoother S-curve
- Blob: more dramatic with wider spread and visible drip streams
- Cube: flat, on stem, upper-right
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
    """Ribbon: ~1.5 turns. Amplitude exceeds grid width by ~2mm at peaks,
    giving the appearance of wrapping around the grid structure."""
    n = 500
    left, right = [], []

    def ribbon_x(t):
        z = t * H
        # Amplitude: ~14mm (grid half-width is 12mm), so 2mm overshoot at peaks
        amp = W / 2 + 2
        # 1.5 turns
        phase = t * 1.5 * 2 * math.pi - math.pi * 0.55
        x = W / 2 + amp * math.sin(phase)
        return x, z

    for i in range(n + 1):
        t = i / n
        x, z = ribbon_x(t)

        dt = 0.0005
        t2 = min(1, t + dt)
        x2, z2 = ribbon_x(t2)

        tdx = x2 - x; tdz = z2 - z
        tlen = math.sqrt(tdx*tdx + tdz*tdz) + 1e-9
        nx = -tdz / tlen; ny = tdx / tlen

        hw = rw / 2 * (0.85 + 0.15 * math.sin(t * math.pi))

        left.append((ox + x + nx*hw, oy + z + ny*hw))
        right.append((ox + x - nx*hw, oy + z - ny*hw))

    d = f"M {left[0][0]:.2f},{left[0][1]:.2f} "
    for p in left[1:]: d += f"L {p[0]:.2f},{p[1]:.2f} "
    for p in reversed(right): d += f"L {p[0]:.2f},{p[1]:.2f} "
    d += "Z"
    return f'  <path d="{d}" fill="black"/>\n'

def drip_blob(ox, oy):
    """Organic melting puddle — larger, asymmetric, dramatic melt effect.
    Multiple drip streams flow from grid bottom into a wide puddle."""
    gb = oy + H
    cx = ox + W / 2
    svg = ""

    # Drip streams from grid bottom
    svg += vbar(cx - 2, gb - 0.5, gb + 3.5, w=2.0)
    svg += vbar(cx + 4, gb - 0.3, gb + 2.5, w=1.4)
    svg += vbar(cx - 7, gb - 0.3, gb + 2, w=1.0)
    svg += vbar(cx + 8, gb, gb + 1.5, w=0.8)

    # Main puddle — wide, organic, asymmetric
    d = (
        f"M {cx - 5:.1f},{gb + 1:.1f} "
        # Left flow
        f"C {cx - 8:.1f},{gb + 1.5:.1f} {cx - 11:.1f},{gb + 2:.1f} {cx - 14:.1f},{gb + 3.5:.1f} "
        # Left finger
        f"C {cx - 16:.1f},{gb + 4.5:.1f} {cx - 17:.1f},{gb + 5.5:.1f} {cx - 15.5:.1f},{gb + 6.5:.1f} "
        # Bottom-left
        f"C {cx - 14:.1f},{gb + 7.5:.1f} {cx - 11:.1f},{gb + 8.5:.1f} {cx - 7:.1f},{gb + 9:.1f} "
        # Bottom center
        f"C {cx - 3:.1f},{gb + 9.5:.1f} {cx + 1:.1f},{gb + 10:.1f} {cx + 4:.1f},{gb + 10:.1f} "
        # Bottom-right
        f"C {cx + 8:.1f},{gb + 9.5:.1f} {cx + 12:.1f},{gb + 8.5:.1f} {cx + 14:.1f},{gb + 7:.1f} "
        # Right finger
        f"C {cx + 16:.1f},{gb + 5.5:.1f} {cx + 16:.1f},{gb + 4:.1f} {cx + 14:.1f},{gb + 3:.1f} "
        # Right flow back
        f"C {cx + 11:.1f},{gb + 2:.1f} {cx + 8:.1f},{gb + 1:.1f} {cx + 5:.1f},{gb + 1:.1f} "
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

    # Cube — flat rounded rect, upper-right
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

    with open(os.path.join(d, "pendant_v6.svg"), 'w') as f:
        f.write(make_all())
    print("Written: pendant_v6.svg")

    ox, oy = OX, OY

    # Grid + loop
    svg = svg_header()
    lcx = ox + W/2; lcy = oy - 5
    svg += ring(lcx, lcy, 3.0, 0.7)
    svg += vbar(lcx, lcy + 3.7, oy + 0.5, w=1.4)
    for i in range(COLS): svg += vbar(ox + i*dx, oy, oy + H)
    for j in range(ROWS): svg += hbar(ox, oy + j*dz, ox + W)
    svg += svg_footer()
    with open(os.path.join(d, "grid_v6.svg"), 'w') as f: f.write(svg)
    print("Written: grid_v6.svg")

    svg = svg_header()
    svg += ribbon_path(ox, oy)
    svg += svg_footer()
    with open(os.path.join(d, "ribbon_v6.svg"), 'w') as f: f.write(svg)
    print("Written: ribbon_v6.svg")

    svg = svg_header()
    svg += drip_blob(ox, oy)
    svg += svg_footer()
    with open(os.path.join(d, "blob_v6.svg"), 'w') as f: f.write(svg)
    print("Written: blob_v6.svg")

    svg = svg_header()
    cw = 5.5; ch = 3.0
    cx = ox + W * 0.62; cy = oy + dz * 0.5 + 0.5
    svg += filled_rect_round(cx, cy, cw, ch, rx=0.8)
    svg += vbar(cx + cw/2, cy + ch, oy + dz, w=0.7)
    svg += svg_footer()
    with open(os.path.join(d, "cube_v6.svg"), 'w') as f: f.write(svg)
    print("Written: cube_v6.svg")
