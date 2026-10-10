// Cage Pendant v006 - Larger grid cells, thicker tubular ribbon,
// dramatic wavy lower ribbon, cube clearly on outside stem,
// thicker smoother organic drip

$fn = 48;

// ── Parameters ──────────────────────────────────────────────
bar_r    = 0.7;
width    = 22;
height   = 40;
depth    = 7;

// Grid: ~4 cols x 7 rows of cells (5 vertical bars, 8 horizontal)
cols     = 4;             // fewer vertical bars = larger cells
rows     = 7;

loop_R   = 2.8;
loop_r   = 0.8;

cube_size = 4.0;
cube_round = 0.6;

ribbon_r = 1.2;           // thicker tube
ribbon_steps = 400;
ribbon_turns = 1.5;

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

    // Side connecting bars at left and right edges
    for (j = [0 : rows - 1]) {
        bar([0,     0, j * dz], [0,     depth, j * dz]);
        bar([width, 0, j * dz], [width, depth, j * dz]);
    }
}

module hanging_loop() {
    translate([width / 2, depth / 2, height + loop_R + 1.5])
    rotate_extrude(angle = 360)
        translate([loop_R, 0, 0])
            circle(r = loop_r);

    // Connector post
    hull() {
        translate([width / 2, depth / 2, height]) sphere(r = 1.0);
        translate([width / 2, depth / 2, height + 1.8]) sphere(r = 0.8);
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

        // Lower 25%: add strong waviness
        wave_amt0 = (t0 > 0.75) ? (t0 - 0.75) / 0.25 : 0;
        wave_amt1 = (t1 > 0.75) ? (t1 - 0.75) / 0.25 : 0;

        wave_x0 = wave_amt0 * sin(t0 * 1440) * 4;
        wave_x1 = wave_amt1 * sin(t1 * 1440) * 4;
        wave_y0 = wave_amt0 * cos(t0 * 1080) * 2;
        wave_y1 = wave_amt1 * cos(t1 * 1080) * 2;

        // Spread outward at bottom
        spread0 = 1 + wave_amt0 * 0.4;
        spread1 = 1 + wave_amt1 * 0.4;

        x0 = cx + amp_x * spread0 * sin(angle0) + wave_x0;
        y0 = cy + amp_y * spread0 * cos(angle0) + wave_y0;
        x1 = cx + amp_x * spread1 * sin(angle1) + wave_x1;
        y1 = cy + amp_y * spread1 * cos(angle1) + wave_y1;

        // Tube thickens toward bottom
        r0 = ribbon_r * (1 + t0 * 0.2);
        r1 = ribbon_r * (1 + t1 * 0.2);

        hull() {
            translate([x0, y0, z0]) sphere(r = r0);
            translate([x1, y1, z1]) sphere(r = r1);
        }
    }
}

// Cube accent on a stem projecting from the front face
module accent_cube() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);
    // Upper-right area: 3rd column, between 5th-6th row
    px = 2 * dx;
    pz = 4.5 * dz;
    stem_len = 5.0;

    // Thin stem projecting forward (toward viewer)
    hull() {
        translate([px, 0, pz]) sphere(r = bar_r);
        translate([px, -stem_len + cube_size/2, pz]) sphere(r = bar_r * 0.7);
    }

    // Rounded cube at end of stem
    translate([px, -stem_len, pz])
        minkowski() {
            cube(cube_size - 2 * cube_round, center = true);
            sphere(r = cube_round);
        }
}

// Thick smooth organic drip/melt puddle
module drip_blob() {
    // === Drip streams from cage bottom ===
    // Central thick drip
    hull() {
        translate([width * 0.45, depth * 0.5, 0]) sphere(r = 2.0);
        translate([width * 0.45, depth * 0.5, -5]) sphere(r = 3.0);
    }

    // Right drip
    hull() {
        translate([width * 0.65, depth * 0.4, 0]) sphere(r = 1.2);
        translate([width * 0.63, depth * 0.42, -4]) sphere(r = 2.0);
    }

    // Left drip
    hull() {
        translate([width * 0.28, depth * 0.6, -0.5]) sphere(r = 1.0);
        translate([width * 0.25, depth * 0.62, -4.5]) sphere(r = 1.8);
    }

    // === Main puddle — thick and smooth ===
    translate([width * 0.45, depth * 0.5, -6])
        scale([3.5, 2.2, 0.6])
            sphere(r = 3.5);

    // === Organic extensions — smooth hulled shapes ===
    // Front-left lobe
    hull() {
        translate([width * 0.45, depth * 0.5, -6])
            scale([1.5, 1.2, 0.5]) sphere(r = 3);
        translate([width * 0.05, depth * 0.1, -6.5])
            scale([1.5, 1.0, 0.3]) sphere(r = 2.0);
    }

    // Right lobe
    hull() {
        translate([width * 0.6, depth * 0.4, -6])
            scale([1.2, 1.0, 0.5]) sphere(r = 2.5);
        translate([width * 0.95, depth * 0.2, -6.8])
            scale([1.3, 0.8, 0.25]) sphere(r = 1.8);
    }

    // Back lobe
    hull() {
        translate([width * 0.35, depth * 0.65, -6])
            scale([1, 1, 0.4]) sphere(r = 2);
        translate([width * 0.2, depth * 0.95, -6.5])
            scale([1.2, 0.8, 0.2]) sphere(r = 1.5);
    }

    // Thin organic trailing edges
    hull() {
        translate([width * 0.05, depth * 0.1, -6.5])
            scale([1, 0.6, 0.2]) sphere(r = 1.5);
        translate([width * -0.08, depth * 0.05, -6.8])
            sphere(r = 0.6);
    }

    hull() {
        translate([width * 0.95, depth * 0.2, -6.8])
            scale([0.7, 0.5, 0.15]) sphere(r = 1.2);
        translate([width * 1.08, depth * 0.15, -7.0])
            sphere(r = 0.4);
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
