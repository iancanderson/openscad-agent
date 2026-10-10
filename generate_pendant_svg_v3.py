"""
Generate pendant SVG v3 — Closer to reference image
Adjusted ribbon curve, bigger blob, better cube position
"""

import math

W = 24; H = 40; BAR_W = 1.3; COLS = 5; ROWS = 8
dx = W / (COLS - 1); dz = H / (ROWS - 1)
OX = 16; OY = 10
TOTAL_W = W + 2 * OX; TOTAL_H = H + OY + 18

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
    """Ribbon: S-curve matching reference — sweeps from upper-left to right at middle,
    then left at bottom, becomes wavy/organic at bottom 30%"""
    n = 400
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        z = t * H
        # Amplitude increases slightly toward bottom
        amp = (W / 2 + 3) * (1 + t * 0.15)
        # Phase: start sweeping from upper-left
        x = W / 2 + amp * math.sin(t * 1.5 * 2 * math.pi - math.pi / 3)

        # Bottom 30%: smooth wavy organic transition
        if t > 0.70:
            bt = (t - 0.70) / 0.30
            smooth = bt * bt * (3 - 2 * bt)
            # Two smooth waves
            x += smooth * math.sin(bt * 2.5 * math.pi) * 5
            # Slight downward droop
            z += smooth * 2

        # Tangent for normal
        dt = 0.001
        t2 = min(1, t + dt)
        z2 = t2 * H
        amp2 = (W / 2 + 3) * (1 + t2 * 0.15)
        x2 = W / 2 + amp2 * math.sin(t2 * 1.5 * 2 * math.pi - math.pi / 3)
        if t2 > 0.70:
            bt2 = (t2 - 0.70) / 0.30
            sm2 = bt2 * bt2 * (3 - 2 * bt2)
            x2 += sm2 * math.sin(bt2 * 2.5 * math.pi) * 5
            z2 += sm2 * 2

        tdx = x2 - x; tdz = z2 - z
        tlen = math.sqrt(tdx*tdx + tdz*tdz) + 1e-9
        nx = -tdz / tlen; ny = tdx / tlen
        hw = rw / 2 * (0.8 + 0.2 * math.sin(t * math.pi))

        left.append((ox + x + nx*hw, oy + z + ny*hw))
        right.append((ox + x - nx*hw, oy + z - ny*hw))

    d = f"M {left[0][0]:.2f},{left[0][1]:.2f} "
    for p in left[1:]: d += f"L {p[0]:.2f},{p[1]:.2f} "
    for p in reversed(right): d += f"L {p[0]:.2f},{p[1]:.2f} "
    d += "Z"
    return f'  <path d="{d}" fill="black"/>\n'

def drip_blob(ox, oy):
    gb = oy + H; cx = ox + W * 0.45
    # Bigger, more organic blob
    d = (
        f"M {cx-1.5:.1f},{gb+0.5:.1f} "
        f"C {cx-2.5:.1f},{gb+2:.1f} {cx-7:.1f},{gb+3:.1f} {cx-10:.1f},{gb+4:.1f} "
        f"C {cx-13:.1f},{gb+4.8:.1f} {cx-15:.1f},{gb+5.5:.1f} {cx-14:.1f},{gb+7:.1f} "
        f"C {cx-13:.1f},{gb+8:.1f} {cx-10:.1f},{gb+8.5:.1f} {cx-7:.1f},{gb+9:.1f} "
        f"C {cx-4:.1f},{gb+9.5:.1f} {cx-1:.1f},{gb+10:.1f} {cx+2:.1f},{gb+10:.1f} "
        f"C {cx+5:.1f},{gb+10:.1f} {cx+9:.1f},{gb+9:.1f} {cx+12:.1f},{gb+8:.1f} "
        f"C {cx+14:.1f},{gb+7:.1f} {cx+15:.1f},{gb+5.5:.1f} {cx+13:.1f},{gb+4.5:.1f} "
        f"C {cx+11:.1f},{gb+3.5:.1f} {cx+7:.1f},{gb+2.5:.1f} {cx+4:.1f},{gb+1.5:.1f} "
        f"C {cx+3:.1f},{gb+1:.1f} {cx+2:.1f},{gb+0.5:.1f} {cx+1.5:.1f},{gb+0.5:.1f} Z"
    )
    svg = f'  <path d="{d}" fill="black"/>\n'
    svg += vbar(cx, gb-1, gb+2, w=3.0)
    svg += vbar(cx+5, gb-0.5, gb+1.5, w=1.8)
    svg += vbar(cx-4, gb-0.5, gb+1.5, w=1.4)
    return svg


def make_all():
    svg = svg_header()
    ox, oy = OX, OY

    # Loop
    lcx = ox + W/2; lcy = oy - 5
    svg += ring(lcx, lcy, 3.2, 0.8)
    svg += vbar(lcx, lcy + 4.0, oy, w=1.5)

    # Grid
    for i in range(COLS):
        svg += vbar(ox + i*dx, oy, oy + H)
    for j in range(ROWS):
        svg += hbar(ox, oy + j*dz, ox + W)

    # Ribbon
    svg += ribbon_path(ox, oy)

    # Cube — upper-right, between 1st and 2nd bar from top
    cw = 5.0; ch = 5.0
    cx = ox + W * 0.67; cy = oy + dz * 1.5 - ch/2
    svg += filled_rect_round(cx, cy, cw, ch, rx=1.0)
    svg += vbar(cx + cw/2, cy + ch, oy + dz*2, w=0.9)

    # Drip
    svg += drip_blob(ox, oy)

    svg += svg_footer()
    return svg


if __name__ == "__main__":
    import os
    d = os.path.dirname(os.path.abspath(__file__))

    # Individual layers
    layers = {
        "grid_v3.svg": lambda: make_layer("grid"),
        "ribbon_v3.svg": lambda: make_layer("ribbon"),
        "blob_v3.svg": lambda: make_layer("blob"),
        "cube_v3.svg": lambda: make_layer("cube"),
    }

    # Full combined
    with open(os.path.join(d, "pendant_v3.svg"), 'w') as f:
        f.write(make_all())
    print("Written: pendant_v3.svg")

    # Individual layers for OpenSCAD depth control
    ox, oy = OX, OY

    # Grid + loop
    svg = svg_header()
    lcx = ox + W/2; lcy = oy - 5
    svg += ring(lcx, lcy, 3.2, 0.8)
    svg += vbar(lcx, lcy + 4.0, oy, w=1.5)
    for i in range(COLS): svg += vbar(ox + i*dx, oy, oy + H)
    for j in range(ROWS): svg += hbar(ox, oy + j*dz, ox + W)
    svg += svg_footer()
    with open(os.path.join(d, "grid_v3.svg"), 'w') as f: f.write(svg)
    print("Written: grid_v3.svg")

    # Ribbon
    svg = svg_header()
    svg += ribbon_path(ox, oy)
    svg += svg_footer()
    with open(os.path.join(d, "ribbon_v3.svg"), 'w') as f: f.write(svg)
    print("Written: ribbon_v3.svg")

    # Blob
    svg = svg_header()
    svg += drip_blob(ox, oy)
    svg += svg_footer()
    with open(os.path.join(d, "blob_v3.svg"), 'w') as f: f.write(svg)
    print("Written: blob_v3.svg")

    # Cube
    svg = svg_header()
    cw = 5.0; ch = 5.0
    cx = ox + W * 0.67; cy = oy + dz * 1.5 - ch/2
    svg += filled_rect_round(cx, cy, cw, ch, rx=1.0)
    svg += vbar(cx + cw/2, cy + ch, oy + dz*2, w=0.9)
    svg += svg_footer()
    with open(os.path.join(d, "cube_v3.svg"), 'w') as f: f.write(svg)
    print("Written: cube_v3.svg")
