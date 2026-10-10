// Cage Pendant v002 - Flatter proportions, tighter spiral,
// visible drip blob, front-mounted cube accent
// Matching reference: tall thin rectangular cage pendant

$fn = 48;

// ── Parameters ──────────────────────────────────────────────
bar_r    = 0.7;
width    = 22;
height   = 42;
depth    = 8;            // much thinner — panel-like

cols     = 5;            // verticals per face
rows     = 8;            // horizontals per face

loop_R   = 3.0;
loop_r   = 0.9;

cube_size = 3.5;
cube_round = 0.5;

helix_turns  = 2.0;
helix_w      = 2.5;
helix_t      = 0.7;
helix_steps  = 300;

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

    // Side connecting bars (top, bottom, and a few mid)
    for (j = [0 : rows - 1]) {
        bar([0,     0, j * dz], [0,     depth, j * dz]);
        bar([width, 0, j * dz], [width, depth, j * dz]);
    }
}

module hanging_loop() {
    translate([width / 2, depth / 2, height + loop_R + 1])
    rotate_extrude(angle = 360)
        translate([loop_R, 0, 0])
            circle(r = loop_r);

    // Connector post
    bar([width / 2, depth / 2, height],
        [width / 2, depth / 2, height + 1.5]);
}

// Spiral ribbon wrapping around the cage exterior
module helix_ribbon() {
    cx = width / 2;
    cy = depth / 2;
    // Elliptical path just outside the cage
    rx = width / 2 + 2.0;
    ry = depth / 2 + 2.0;

    for (i = [0 : helix_steps - 1]) {
        t0 = i / helix_steps;
        t1 = (i + 1) / helix_steps;

        a0 = t0 * helix_turns * 360 + 90;
        a1 = t1 * helix_turns * 360 + 90;

        z0 = height * 0.90 * t0 + height * 0.05;
        z1 = height * 0.90 * t1 + height * 0.05;

        x0 = cx + rx * cos(a0);
        y0 = cy + ry * sin(a0);
        x1 = cx + rx * cos(a1);
        y1 = cy + ry * sin(a1);

        // Ribbon oriented tangent to the helix path
        tang = atan2(sin(a1) - sin(a0), cos(a1) - cos(a0));

        hull() {
            translate([x0, y0, z0])
                rotate([0, 0, a0 + 90])
                    cube([helix_t, helix_w, 0.01], center = true);
            translate([x1, y1, z1])
                rotate([0, 0, a1 + 90])
                    cube([helix_t, helix_w, 0.01], center = true);
        }
    }
}

// Rounded cube accent — front face, upper-right area
module accent_cube() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);
    // Sits at 4th column, 6th row intersection on front face
    px = 3 * dx;
    pz = 5 * dz;
    translate([px, -cube_size / 2 + bar_r, pz])
        minkowski() {
            cube(cube_size - 2 * cube_round, center = true);
            sphere(r = cube_round);
        }
    // Small connector bar
    bar([px, 0, pz], [px, -cube_size / 2 + bar_r, pz]);
}

// Organic drip blob emerging from cage bottom
module drip_blob() {
    // Central drip mass
    hull() {
        translate([width * 0.45, depth * 0.5, 0])
            sphere(r = 1.2);
        translate([width * 0.5, depth * 0.5, -4])
            scale([1.8, 1.4, 1])
                sphere(r = 2.5);
    }

    // Puddle spread
    translate([width * 0.5, depth * 0.5, -5.5])
        scale([2.2, 1.5, 0.35])
            sphere(r = 4);

    // Secondary blob
    hull() {
        translate([width * 0.6, depth * 0.4, 0])
            sphere(r = 0.8);
        translate([width * 0.65, depth * 0.35, -3.5])
            scale([1.2, 1.0, 1])
                sphere(r = 1.8);
    }

    // Small satellite puddles
    translate([width * 0.3, depth * 0.6, -5.8])
        scale([1.2, 0.9, 0.3])
            sphere(r = 2.5);

    translate([width * 0.7, depth * 0.3, -5.5])
        scale([0.9, 0.7, 0.25])
            sphere(r = 2.0);

    // Thin drip tendrils
    hull() {
        translate([width * 0.35, depth * 0.55, 0]) sphere(r = 0.5);
        translate([width * 0.32, depth * 0.58, -4]) sphere(r = 1.0);
    }

    // A wavy tendril on the right
    hull() {
        translate([width * 0.7, depth * 0.45, -0.5]) sphere(r = 0.6);
        translate([width * 0.75, depth * 0.4, -3.0]) sphere(r = 1.2);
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
