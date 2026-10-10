// Cage Pendant v001 - Rectangular grid cage with spiral ribbon,
// hanging loop, cube accent, and organic drip at bottom.
// Target size: ~25mm W x 40mm H x 15mm D (jewelry scale)

$fn = 48;

// ── Parameters ──────────────────────────────────────────────
bar_r    = 0.8;          // bar radius
width    = 25;           // X extent
height   = 40;           // Z extent
depth    = 15;           // Y extent

cols     = 5;            // vertical bar count per face
rows     = 7;            // horizontal bar count per face

loop_R   = 3.5;          // hanging loop outer radius
loop_r   = 1.0;          // hanging loop tube radius

cube_size = 4;           // accent cube side
cube_round = 0.6;        // accent cube rounding

helix_turns  = 1.8;      // spiral turns around cage
helix_w      = 2.0;      // ribbon width
helix_t      = 0.8;      // ribbon thickness
helix_steps  = 200;

// ── Modules ─────────────────────────────────────────────────

// A single bar between two points
module bar(p1, p2) {
    hull() {
        translate(p1) sphere(r = bar_r);
        translate(p2) sphere(r = bar_r);
    }
}

// Rectangular cage frame
module cage() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);

    // Front face (y = 0)
    for (i = [0 : cols - 1])
        bar([i * dx, 0, 0], [i * dx, 0, height]);          // verticals
    for (j = [0 : rows - 1])
        bar([0, 0, j * dz], [width, 0, j * dz]);           // horizontals

    // Back face (y = depth)
    for (i = [0 : cols - 1])
        bar([i * dx, depth, 0], [i * dx, depth, height]);
    for (j = [0 : rows - 1])
        bar([0, depth, j * dz], [width, depth, j * dz]);

    // Connecting bars at corners & mid edges
    for (j = [0 : rows - 1]) {
        bar([0, 0, j * dz], [0, depth, j * dz]);
        bar([width, 0, j * dz], [width, depth, j * dz]);
    }
    // Vertical side edges
    bar([0, 0, 0], [0, 0, height]);
    bar([width, 0, 0], [width, 0, height]);
    bar([0, depth, 0], [0, depth, height]);
    bar([width, depth, 0], [width, depth, height]);
}

// Hanging loop at top center
module hanging_loop() {
    translate([width / 2, depth / 2, height + loop_R * 0.6])
    rotate([0, 0, 0])
    rotate_extrude(angle = 360)
        translate([loop_R, 0, 0])
            circle(r = loop_r);
    // Small connector bar from cage top to loop
    bar([width / 2, depth / 2, height],
        [width / 2, depth / 2, height + loop_R * 0.6 - loop_R + loop_r]);
}

// Spiral ribbon wrapping around the cage
module helix_ribbon() {
    cx = width / 2;
    cy = depth / 2;
    rx = width / 2 + 1.5;   // slightly outside the cage X
    ry = depth / 2 + 1.5;   // slightly outside the cage Y

    for (i = [0 : helix_steps - 1]) {
        t0 = i / helix_steps;
        t1 = (i + 1) / helix_steps;

        a0 = t0 * helix_turns * 360;
        a1 = t1 * helix_turns * 360;

        z0 = height * 0.92 * t0 + height * 0.04;
        z1 = height * 0.92 * t1 + height * 0.04;

        x0 = cx + rx * cos(a0);
        y0 = cy + ry * sin(a0);
        x1 = cx + rx * cos(a1);
        y1 = cy + ry * sin(a1);

        hull() {
            translate([x0, y0, z0])
                rotate([0, 0, a0])
                    cube([helix_w, helix_t, 0.01], center = true);
            translate([x1, y1, z1])
                rotate([0, 0, a1])
                    cube([helix_w, helix_t, 0.01], center = true);
        }
    }
}

// Rounded cube accent
module accent_cube() {
    translate([width * 0.75, depth * 0.05, height * 0.65])
        minkowski() {
            cube(cube_size - 2 * cube_round, center = true);
            sphere(r = cube_round);
        }
}

// Organic dripping blob at the bottom
module drip_blob() {
    // Main puddle
    translate([width / 2, depth / 2, -1.5])
        scale([1.6, 1.2, 0.4])
            sphere(r = 5);

    // Smaller satellite blobs
    translate([width / 2 - 4, depth / 2 + 2, -1.8])
        scale([1.0, 0.8, 0.35])
            sphere(r = 3);

    translate([width / 2 + 5, depth / 2 - 1, -1.6])
        scale([0.8, 1.0, 0.3])
            sphere(r = 2.5);

    // Drip tendrils connecting cage bottom to puddle
    translate([width * 0.4, depth * 0.45, 0])
        scale([1, 1, 2.5])
            sphere(r = 1.2);

    translate([width * 0.6, depth * 0.55, 0])
        scale([0.8, 0.8, 2.0])
            sphere(r = 1.0);

    // Thin drip strand
    hull() {
        translate([width * 0.5, depth * 0.5, 0]) sphere(r = 0.8);
        translate([width * 0.5, depth * 0.5, -2.5]) sphere(r = 1.8);
    }
    hull() {
        translate([width * 0.35, depth * 0.4, 0]) sphere(r = 0.6);
        translate([width * 0.3, depth * 0.35, -2.0]) sphere(r = 1.5);
    }
}

// ── Assembly ────────────────────────────────────────────────
union() {
    cage();
    hanging_loop();
    helix_ribbon();
    accent_cube();
    drip_blob();
}
