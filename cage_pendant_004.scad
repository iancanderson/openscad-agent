// Cage Pendant v004 - Dramatic flowing double-curve ribbon,
// splashy organic drip, cleaner cube accent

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

cube_size = 4.0;
cube_round = 0.6;

ribbon_w = 3.0;
ribbon_t = 1.0;
ribbon_steps = 400;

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

    hull() {
        translate([width / 2, depth / 2, height]) sphere(r = 1.0);
        translate([width / 2, depth / 2, height + 2.5]) sphere(r = 0.9);
    }
}

// Dramatic flowing ribbon — wide S-curve that wraps front to back
// like the reference image's double-helix sweep
module flowing_ribbon() {
    cx = width / 2;
    cy = depth / 2;

    // Outer radii for the elliptical sweep
    amp_x = width / 2 + 2.5;    // how far ribbon extends in X
    amp_y = depth / 2 + 2.5;    // how far ribbon extends in Y

    for (i = [0 : ribbon_steps - 1]) {
        t0 = i / ribbon_steps;
        t1 = (i + 1) / ribbon_steps;

        // Z goes from top to bottom
        z0 = height * 0.94 * (1 - t0) + height * 0.03;
        z1 = height * 0.94 * (1 - t1) + height * 0.03;

        // Full helical wrap: 1.5 turns so it crosses front twice
        angle0 = t0 * 540 + 45;
        angle1 = t1 * 540 + 45;

        x0 = cx + amp_x * sin(angle0);
        y0 = cy + amp_y * cos(angle0);
        x1 = cx + amp_x * sin(angle1);
        y1 = cy + amp_y * cos(angle1);

        // Ribbon normal perpendicular to path direction
        path_angle = atan2(y1 - y0, x1 - x0);

        // Vary ribbon width — wider in the middle of each sweep
        local_w = ribbon_w * (0.7 + 0.3 * abs(sin(angle0)));

        hull() {
            translate([x0, y0, z0])
                rotate([0, 0, path_angle + 90])
                    cube([local_w, ribbon_t, 0.01], center = true);
            translate([x1, y1, z1])
                rotate([0, 0, path_angle + 90])
                    cube([local_w, ribbon_t, 0.01], center = true);
        }
    }
}

// Rounded cube accent with stem — upper right of front face
module accent_cube() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);
    px = 3 * dx;
    pz = 5.5 * dz;
    stem_len = 3.5;

    // Stem bar
    hull() {
        translate([px, 0, pz]) sphere(r = bar_r);
        translate([px, -stem_len + 1, pz]) sphere(r = bar_r * 0.8);
    }

    // Rounded cube
    translate([px, -stem_len - cube_size / 2 + 1.5, pz])
        minkowski() {
            cube(cube_size - 2 * cube_round, center = true);
            sphere(r = cube_round);
        }
}

// Organic melting drip with splashy tendrils
module drip_blob() {
    // === Main drip column ===
    hull() {
        translate([width * 0.47, depth * 0.5, 0]) sphere(r = 1.8);
        translate([width * 0.47, depth * 0.5, -6]) sphere(r = 3.0);
    }

    // === Main puddle ===
    translate([width * 0.47, depth * 0.5, -7.5])
        scale([3.0, 2.0, 0.28])
            sphere(r = 4);

    // === Finger-like tendrils spreading outward ===
    // Front-left tendril
    hull() {
        translate([width * 0.35, depth * 0.3, -7]) sphere(r = 0.8);
        translate([width * 0.15, depth * 0.1, -7.5]) sphere(r = 1.5);
    }

    // Front-right tendril
    hull() {
        translate([width * 0.6, depth * 0.35, -7]) sphere(r = 0.7);
        translate([width * 0.85, depth * 0.15, -7.8]) sphere(r = 1.3);
    }

    // Back tendril
    hull() {
        translate([width * 0.4, depth * 0.7, -7]) sphere(r = 0.6);
        translate([width * 0.3, depth * 0.9, -7.5]) sphere(r = 1.2);
    }

    // === Secondary drip from cage ===
    hull() {
        translate([width * 0.6, depth * 0.45, 0]) sphere(r = 1.0);
        translate([width * 0.6, depth * 0.45, -4]) sphere(r = 1.8);
    }

    // Left side thin drip
    hull() {
        translate([width * 0.3, depth * 0.55, 0]) sphere(r = 0.7);
        translate([width * 0.28, depth * 0.6, -5]) sphere(r = 1.3);
    }

    // === Satellite blobs ===
    translate([width * 0.1, depth * 0.1, -7.8])
        scale([1.0, 0.7, 0.2])
            sphere(r = 1.5);

    translate([width * 0.9, depth * 0.2, -8.0])
        scale([0.8, 0.6, 0.18])
            sphere(r = 1.2);

    translate([width * 0.25, depth * 0.85, -7.8])
        scale([0.9, 0.7, 0.2])
            sphere(r = 1.3);

    // Small drip beads
    translate([width * 0.5, depth * 0.5, -8.2]) sphere(r = 0.6);
    translate([width * 0.7, depth * 0.3, -7.9]) sphere(r = 0.5);
}

// ── Assembly ────────────────────────────────────────────────
union() {
    cage();
    hanging_loop();
    flowing_ribbon();
    accent_cube();
    drip_blob();
}
