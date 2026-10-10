// Cage Pendant v003 - Flowing S-curve ribbon (not tight helix),
// more organic drip, better cube placement, thicker connector

$fn = 48;

// ── Parameters ──────────────────────────────────────────────
bar_r    = 0.7;
width    = 22;
height   = 42;
depth    = 8;

cols     = 5;
rows     = 8;

loop_R   = 3.0;
loop_r   = 0.9;

cube_size = 3.5;
cube_round = 0.5;

ribbon_w = 2.8;          // wider ribbon
ribbon_t = 0.9;
ribbon_steps = 300;

// ── Modules ─────────────────────────────────────────────────

module bar(p1, p2) {
    hull() {
        translate(p1) sphere(r = bar_r);
        translate(p2) sphere(r = bar_r);
    }
}

module cage() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);

    // Front face
    for (i = [0 : cols - 1])
        bar([i * dx, 0, 0], [i * dx, 0, height]);
    for (j = [0 : rows - 1])
        bar([0, 0, j * dz], [width, 0, j * dz]);

    // Back face
    for (i = [0 : cols - 1])
        bar([i * dx, depth, 0], [i * dx, depth, height]);
    for (j = [0 : rows - 1])
        bar([0, depth, j * dz], [width, depth, j * dz]);

    // Side connecting bars
    for (j = [0 : rows - 1]) {
        bar([0,     0, j * dz], [0,     depth, j * dz]);
        bar([width, 0, j * dz], [width, depth, j * dz]);
    }
}

module hanging_loop() {
    translate([width / 2, depth / 2, height + loop_R + 2])
    rotate_extrude(angle = 360)
        translate([loop_R, 0, 0])
            circle(r = loop_r);

    // Thicker connector post
    hull() {
        translate([width / 2, depth / 2, height]) sphere(r = 1.0);
        translate([width / 2, depth / 2, height + 2.5]) sphere(r = 0.9);
    }
}

// Flowing S-curve ribbon that wraps around the cage
// Uses a sine-wave path in X while oscillating front-to-back in Y
module flowing_ribbon() {
    cx = width / 2;
    cy = depth / 2;

    for (i = [0 : ribbon_steps - 1]) {
        t0 = i / ribbon_steps;
        t1 = (i + 1) / ribbon_steps;

        z0 = height * 0.92 * (1 - t0) + height * 0.04;
        z1 = height * 0.92 * (1 - t1) + height * 0.04;

        // S-curve in X: sine wave with 1.5 periods
        x0 = cx + (width / 2 + 1.5) * sin(t0 * 540);
        x1 = cx + (width / 2 + 1.5) * sin(t1 * 540);

        // Oscillate front to back: cosine so it weaves through
        y0 = cy + (depth / 2 + 2.0) * cos(t0 * 540);
        y1 = cy + (depth / 2 + 2.0) * cos(t1 * 540);

        // Ribbon faces along the path
        dx_dt = x1 - x0;
        dy_dt = y1 - y0;
        angle = atan2(dy_dt, dx_dt);

        hull() {
            translate([x0, y0, z0])
                rotate([0, 0, angle])
                    cube([ribbon_t, ribbon_w, 0.01], center = true);
            translate([x1, y1, z1])
                rotate([0, 0, angle])
                    cube([ribbon_t, ribbon_w, 0.01], center = true);
        }
    }
}

// Rounded cube accent — on a stem from upper-right bar intersection
module accent_cube() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);
    px = 3 * dx;           // 4th column
    pz = 5.5 * dz;         // between 6th and 7th row
    stem_len = 3;

    // Stem
    bar([px, 0, pz], [px, -stem_len, pz]);

    // Cube at end of stem
    translate([px, -stem_len - cube_size / 2 + 0.5, pz])
        minkowski() {
            cube(cube_size - 2 * cube_round, center = true);
            sphere(r = cube_round);
        }
}

// Organic drip / melt at the bottom
module drip_blob() {
    // Main drip stream from center bottom
    hull() {
        translate([width * 0.45, depth * 0.5, 0]) sphere(r = 1.5);
        translate([width * 0.48, depth * 0.5, -5]) sphere(r = 2.8);
    }

    // Main puddle — wide and flat
    translate([width * 0.48, depth * 0.5, -6.5])
        scale([2.8, 1.8, 0.3])
            sphere(r = 4);

    // Secondary drip strand
    hull() {
        translate([width * 0.6, depth * 0.45, 0]) sphere(r = 0.9);
        translate([width * 0.65, depth * 0.4, -4]) sphere(r = 1.5);
    }

    // Thin drip from left side
    hull() {
        translate([width * 0.3, depth * 0.55, 0]) sphere(r = 0.6);
        translate([width * 0.25, depth * 0.6, -5]) sphere(r = 1.2);
    }

    // Satellite puddle blobs
    translate([width * 0.25, depth * 0.6, -6.8])
        scale([1.4, 1.0, 0.25])
            sphere(r = 3);

    translate([width * 0.72, depth * 0.35, -6.5])
        scale([1.1, 0.8, 0.22])
            sphere(r = 2.5);

    // Tiny drip beads
    translate([width * 0.15, depth * 0.5, -7.0])
        sphere(r = 1.0);
    translate([width * 0.8, depth * 0.5, -6.8])
        sphere(r = 0.8);

    // Wavy tendril connecting to right puddle
    hull() {
        translate([width * 0.55, depth * 0.42, -4.5]) sphere(r = 0.7);
        translate([width * 0.68, depth * 0.38, -6.0]) sphere(r = 1.0);
    }
}

// ── Assembly ────────────────────────────────────────────────
union() {
    cage();
    hanging_loop();
    flowing_ribbon();
    accent_cube();
    drip_blob();
}
