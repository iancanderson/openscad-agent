// Cage Pendant v009 — Combined best of all agents + user corrections
// - TWO-LAYER cage (front + back grid with depth between them)
// - Cube FLATTER and positioned near top horizontal bar
// - Best ribbon from v008 (thick tubular helix, wavy bottom)
// - Best drip from Agent B (organic puddle with tendrils)

$fn = 48;

// ── Parameters ──────────────────────────────────────────────
bar_r    = 0.65;
width    = 24;
height   = 40;
depth    = 7;             // enough depth for two visible layers

cols     = 4;             // 4 vertical bars per face
rows     = 7;             // 7 horizontal bars per face

loop_R   = 2.8;
loop_r   = 0.75;

// Cube: FLATTER (wider than tall) and near top
cube_w     = 5.0;          // wide
cube_h     = 2.5;          // short/flat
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

// TWO-LAYER cage: front grid + back grid + side connectors
module cage() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);

    // === Front face (y = 0) ===
    for (i = [0 : cols - 1])
        bar([i * dx, 0, 0], [i * dx, 0, height]);
    for (j = [0 : rows - 1])
        bar([0, 0, j * dz], [width, 0, j * dz]);

    // === Back face (y = depth) ===
    for (i = [0 : cols - 1])
        bar([i * dx, depth, 0], [i * dx, depth, height]);
    for (j = [0 : rows - 1])
        bar([0, depth, j * dz], [width, depth, j * dz]);

    // === Side connectors — left and right edges at every row ===
    for (j = [0 : rows - 1]) {
        bar([0,     0, j * dz], [0,     depth, j * dz]);
        bar([width, 0, j * dz], [width, depth, j * dz]);
    }

    // === Top and bottom edge connectors ===
    for (i = [0 : cols - 1]) {
        bar([i * dx, 0, 0],      [i * dx, depth, 0]);
        bar([i * dx, 0, height], [i * dx, depth, height]);
    }
}

module hanging_loop() {
    translate([width / 2, depth / 2, height + loop_R + 1.5])
    rotate_extrude(angle = 360)
        translate([loop_R, 0, 0])
            circle(r = loop_r);

    // Connector post
    hull() {
        translate([width / 2, depth / 2, height]) sphere(r = 0.9);
        translate([width / 2, depth / 2, height + 1.8]) sphere(r = 0.75);
    }
}

// Thick tubular helix with wavy organic lower section
module ribbon_helix() {
    cx = width / 2;
    cy = depth / 2;
    amp_x = width / 2 + 2.5;
    amp_y = depth / 2 + 2.5;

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
        y0 = cy + amp_y * spread0 * cos(angle0);
        x1 = cx + amp_x * spread1 * sin(angle1) + wave_x1;
        y1 = cy + amp_y * spread1 * cos(angle1);

        // Thicken slightly toward bottom
        r0 = ribbon_r * (1 + t0 * 0.15);
        r1 = ribbon_r * (1 + t1 * 0.15);

        hull() {
            translate([x0, y0, z0]) sphere(r = r0);
            translate([x1, y1, z1]) sphere(r = r1);
        }
    }
}

// FLAT cube on thin stem — near top horizontal bar, upper right
module accent_cube() {
    dz = height / (rows - 1);
    // Position just below the top frame bar (1st row down from top)
    px = width * 0.72;
    pz = height - dz * 1.2;    // just below top horizontal bar
    stem_len = 4.0;

    // Thin stem from front face
    hull() {
        translate([px, 0, pz]) sphere(r = bar_r * 0.8);
        translate([px, -stem_len + 1, pz]) sphere(r = bar_r * 0.6);
    }

    // Flat rounded cube (wider than tall)
    translate([px, -stem_len, pz])
        minkowski() {
            cube([cube_w - 2*cube_round,
                  cube_d - 2*cube_round,
                  cube_h - 2*cube_round], center = true);
            sphere(r = cube_round);
        }
}

// Organic drip/melt puddle at bottom
module drip_blob() {
    // Drip streams from cage bottom
    hull() {
        translate([width * 0.45, depth * 0.5, 0]) sphere(r = 1.5);
        translate([width * 0.45, depth * 0.5, -3.5]) sphere(r = 2.5);
    }
    hull() {
        translate([width * 0.62, depth * 0.42, 0]) sphere(r = 0.9);
        translate([width * 0.60, depth * 0.44, -2.5]) sphere(r = 1.5);
    }
    hull() {
        translate([width * 0.28, depth * 0.58, 0]) sphere(r = 0.7);
        translate([width * 0.26, depth * 0.60, -2.8]) sphere(r = 1.2);
    }

    // Main puddle — flat organic
    translate([width * 0.45, depth * 0.5, -4.5])
        scale([3.5, 2.2, 0.45])
            sphere(r = 3.5);

    // Front-left organic lobe
    hull() {
        translate([width * 0.3, depth * 0.35, -4.5])
            scale([1.5, 1.0, 0.4]) sphere(r = 2);
        translate([width * 0.05, depth * 0.1, -5.0])
            scale([1.5, 1.0, 0.3]) sphere(r = 2);
    }

    // Right organic lobe
    hull() {
        translate([width * 0.6, depth * 0.4, -4.5])
            scale([1.2, 0.8, 0.4]) sphere(r = 2);
        translate([width * 0.9, depth * 0.2, -5.2])
            scale([1.3, 0.8, 0.28]) sphere(r = 1.8);
    }

    // Back lobe
    hull() {
        translate([width * 0.35, depth * 0.65, -4.5])
            scale([1, 0.8, 0.35]) sphere(r = 1.5);
        translate([width * 0.18, depth * 0.9, -4.8])
            scale([1.0, 0.7, 0.25]) sphere(r = 1.5);
    }

    // Trailing edges
    hull() {
        translate([width * 0.05, depth * 0.1, -5.0]) sphere(r = 1.2);
        translate([width * -0.06, depth * 0.04, -5.3]) sphere(r = 0.4);
    }
    hull() {
        translate([width * 0.9, depth * 0.2, -5.2]) sphere(r = 1.0);
        translate([width * 1.04, depth * 0.12, -5.5]) sphere(r = 0.3);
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
