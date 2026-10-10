// Cage Pendant v010 — SINGLE LAYER flat grid (one plane)
// Flat cube near top bar, ribbon wraps around the flat grid,
// organic drip at bottom

$fn = 48;

// ── Parameters ──────────────────────────────────────────────
bar_r    = 0.65;
width    = 24;
height   = 40;

cols     = 5;             // vertical bars
rows     = 8;             // horizontal bars

loop_R   = 2.8;
loop_r   = 0.75;

// Flat cube accent
cube_w     = 5.0;
cube_h     = 2.5;          // flat (short)
cube_d     = 2.5;
cube_round = 0.4;

// Ribbon
ribbon_r = 1.1;
ribbon_steps = 350;
ribbon_turns = 1.5;

function smoothstep(edge0, edge1, x) =
    let(t = min(1, max(0, (x - edge0) / (edge1 - edge0))))
    t * t * (3 - 2 * t);

// ── Modules ─────────────────────────────────────────────────

module bar(p1, p2) {
    hull() {
        translate(p1) sphere(r = bar_r);
        translate(p2) sphere(r = bar_r);
    }
}

// SINGLE LAYER flat grid — one plane at y=0
module cage() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);

    // Vertical bars
    for (i = [0 : cols - 1])
        bar([i * dx, 0, 0], [i * dx, 0, height]);

    // Horizontal bars
    for (j = [0 : rows - 1])
        bar([0, 0, j * dz], [width, 0, j * dz]);
}

module hanging_loop() {
    translate([width / 2, 0, height + loop_R + 1.5])
    rotate_extrude(angle = 360)
        translate([loop_R, 0, 0])
            circle(r = loop_r);

    // Connector post
    hull() {
        translate([width / 2, 0, height]) sphere(r = 0.9);
        translate([width / 2, 0, height + 1.8]) sphere(r = 0.75);
    }
}

// Thick tubular helix wrapping around the flat grid
module ribbon_helix() {
    cx = width / 2;
    cy = 0;                   // grid is at y=0
    amp_x = width / 2 + 2.5;
    amp_y = 5;                // ribbon extends in front and behind the flat grid

    for (i = [0 : ribbon_steps - 1]) {
        t0 = i / ribbon_steps;
        t1 = (i + 1) / ribbon_steps;

        z0 = height * 0.94 * (1 - t0) + height * 0.03;
        z1 = height * 0.94 * (1 - t1) + height * 0.03;

        angle0 = t0 * ribbon_turns * 360;
        angle1 = t1 * ribbon_turns * 360;

        // Bottom 25%: gentle waviness
        wave_blend0 = smoothstep(0.75, 0.95, t0);
        wave_blend1 = smoothstep(0.75, 0.95, t1);

        wave_x0 = wave_blend0 * sin((t0 - 0.75) / 0.25 * 540) * 3;
        wave_x1 = wave_blend1 * sin((t1 - 0.75) / 0.25 * 540) * 3;

        spread0 = 1 + wave_blend0 * 0.25;
        spread1 = 1 + wave_blend1 * 0.25;

        x0 = cx + amp_x * spread0 * sin(angle0) + wave_x0;
        y0 = cy + amp_y * cos(angle0);
        x1 = cx + amp_x * spread1 * sin(angle1) + wave_x1;
        y1 = cy + amp_y * cos(angle1);

        r0 = ribbon_r * (1 + t0 * 0.15);
        r1 = ribbon_r * (1 + t1 * 0.15);

        hull() {
            translate([x0, y0, z0]) sphere(r = r0);
            translate([x1, y1, z1]) sphere(r = r1);
        }
    }
}

// FLAT cube on stem — just below top horizontal bar, upper right
module accent_cube() {
    dz = height / (rows - 1);
    px = width * 0.72;
    pz = height - dz * 1.0;    // just below top bar
    stem_len = 4.0;

    // Stem projecting forward from grid
    hull() {
        translate([px, 0, pz]) sphere(r = bar_r * 0.8);
        translate([px, -stem_len + 1, pz]) sphere(r = bar_r * 0.6);
    }

    // Flat rounded cube
    translate([px, -stem_len, pz])
        minkowski() {
            cube([cube_w - 2*cube_round,
                  cube_d - 2*cube_round,
                  cube_h - 2*cube_round], center = true);
            sphere(r = cube_round);
        }
}

// Organic drip puddle at bottom
module drip_blob() {
    // Drip streams
    hull() {
        translate([width * 0.45, 0, 0]) sphere(r = 1.5);
        translate([width * 0.45, 0, -3.5]) sphere(r = 2.5);
    }
    hull() {
        translate([width * 0.62, 0, 0]) sphere(r = 0.9);
        translate([width * 0.60, 0, -2.5]) sphere(r = 1.5);
    }
    hull() {
        translate([width * 0.28, 0, 0]) sphere(r = 0.7);
        translate([width * 0.26, 0, -2.8]) sphere(r = 1.2);
    }

    // Main puddle
    translate([width * 0.45, 0, -4.5])
        scale([3.5, 2.2, 0.45])
            sphere(r = 3.5);

    // Front-left lobe
    hull() {
        translate([width * 0.3, -0.5, -4.5])
            scale([1.5, 1.0, 0.4]) sphere(r = 2);
        translate([width * 0.05, -1, -5.0])
            scale([1.5, 1.0, 0.3]) sphere(r = 2);
    }

    // Right lobe
    hull() {
        translate([width * 0.6, 0.5, -4.5])
            scale([1.2, 0.8, 0.4]) sphere(r = 2);
        translate([width * 0.9, 1, -5.2])
            scale([1.3, 0.8, 0.28]) sphere(r = 1.8);
    }

    // Trailing edges
    hull() {
        translate([width * 0.05, -1, -5.0]) sphere(r = 1.2);
        translate([width * -0.06, -1.5, -5.3]) sphere(r = 0.4);
    }
    hull() {
        translate([width * 0.9, 1, -5.2]) sphere(r = 1.0);
        translate([width * 1.04, 1.2, -5.5]) sphere(r = 0.3);
    }
}

// ── Assembly ────────────────────────────────────────────────
union() {
    cage();
    hanging_loop();
    ribbon_helix();
    accent_cube();
    drip_blob();
}
