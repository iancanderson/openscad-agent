// Cage Pendant v005 - Tubular helix ribbon (not flat),
// smooth connected puddle drip, thinner cage depth,
// lower ribbon becomes wavy and merges into drip

$fn = 48;

// ── Parameters ──────────────────────────────────────────────
bar_r    = 0.6;
width    = 22;
height   = 42;
depth    = 6;             // thinner — almost panel-like

cols     = 5;             // vertical bars per face
rows     = 8;             // horizontal bars per face

loop_R   = 3.0;
loop_r   = 0.8;

cube_size = 3.8;
cube_round = 0.5;

// Ribbon as a tube, not flat
ribbon_r = 1.0;           // tube radius
ribbon_steps = 400;
ribbon_turns = 1.5;       // 1.5 full wraps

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

    // Side connecting bars — only at edges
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
        translate([width / 2, depth / 2, height]) sphere(r = 0.9);
        translate([width / 2, depth / 2, height + 1.8]) sphere(r = 0.8);
    }
}

// Tubular helix ribbon wrapping around the cage
// Upper 70%: clean smooth helix
// Lower 30%: becomes wavy and descends into drip zone
module ribbon_helix() {
    cx = width / 2;
    cy = depth / 2;
    amp_x = width / 2 + 2.0;
    amp_y = depth / 2 + 2.0;

    for (i = [0 : ribbon_steps - 1]) {
        t0 = i / ribbon_steps;
        t1 = (i + 1) / ribbon_steps;

        // Z: top to bottom
        z0 = height * 0.95 * (1 - t0) + height * 0.02;
        z1 = height * 0.95 * (1 - t1) + height * 0.02;

        angle0 = t0 * ribbon_turns * 360;
        angle1 = t1 * ribbon_turns * 360;

        // In the lower 30%, add waviness to the path
        wave0 = (t0 > 0.7) ? sin((t0 - 0.7) / 0.3 * 720) * 3 * (t0 - 0.7) / 0.3 : 0;
        wave1 = (t1 > 0.7) ? sin((t1 - 0.7) / 0.3 * 720) * 3 * (t1 - 0.7) / 0.3 : 0;

        // Increase amplitude slightly at bottom for organic feel
        spread0 = (t0 > 0.7) ? 1 + (t0 - 0.7) * 0.8 : 1;
        spread1 = (t1 > 0.7) ? 1 + (t1 - 0.7) * 0.8 : 1;

        x0 = cx + amp_x * spread0 * sin(angle0) + wave0;
        y0 = cy + amp_y * spread0 * cos(angle0);
        x1 = cx + amp_x * spread1 * sin(angle1) + wave1;
        y1 = cy + amp_y * spread1 * cos(angle1);

        // Tube radius — thickens slightly toward bottom
        r0 = ribbon_r * (1 + t0 * 0.15);
        r1 = ribbon_r * (1 + t1 * 0.15);

        hull() {
            translate([x0, y0, z0]) sphere(r = r0);
            translate([x1, y1, z1]) sphere(r = r1);
        }
    }
}

// Rounded cube accent on thin stem
module accent_cube() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);
    px = 3 * dx;            // 4th column from left
    pz = 5 * dz;            // ~63% up
    stem_len = 4.0;

    // Thin stem
    hull() {
        translate([px, 0, pz]) sphere(r = bar_r * 0.7);
        translate([px, -stem_len + 1.5, pz]) sphere(r = bar_r * 0.6);
    }

    // Rounded cube
    translate([px, -stem_len, pz])
        minkowski() {
            cube(cube_size - 2 * cube_round, center = true);
            sphere(r = cube_round);
        }
}

// Smooth connected organic puddle/melt at bottom
module drip_blob() {
    // === Drip columns from cage bottom ===
    // Central drip
    hull() {
        translate([width * 0.47, depth * 0.5, 0]) sphere(r = 1.5);
        translate([width * 0.47, depth * 0.5, -4]) sphere(r = 2.5);
    }

    // Side drip
    hull() {
        translate([width * 0.62, depth * 0.45, 0]) sphere(r = 0.8);
        translate([width * 0.60, depth * 0.45, -3]) sphere(r = 1.5);
    }

    hull() {
        translate([width * 0.32, depth * 0.55, 0]) sphere(r = 0.7);
        translate([width * 0.30, depth * 0.58, -3.5]) sphere(r = 1.2);
    }

    // === Main puddle — smooth, connected ===
    // Large central mass
    translate([width * 0.47, depth * 0.5, -5.5])
        scale([3.2, 2.0, 0.5])
            sphere(r = 3.5);

    // Smooth organic edge extensions (using hulls between blobs)
    // Front-left extension
    hull() {
        translate([width * 0.47, depth * 0.5, -5.5])
            scale([1, 1, 0.5]) sphere(r = 3);
        translate([width * 0.1, depth * 0.15, -6.0])
            scale([1.2, 0.8, 0.3]) sphere(r = 2);
    }

    // Right extension
    hull() {
        translate([width * 0.47, depth * 0.5, -5.5])
            scale([1, 1, 0.5]) sphere(r = 2.5);
        translate([width * 0.85, depth * 0.25, -6.2])
            scale([1.0, 0.7, 0.25]) sphere(r = 1.8);
    }

    // Back extension
    hull() {
        translate([width * 0.47, depth * 0.5, -5.5])
            scale([1, 1, 0.4]) sphere(r = 2);
        translate([width * 0.3, depth * 0.85, -6.0])
            scale([1.0, 0.8, 0.25]) sphere(r = 1.5);
    }

    // Thin trailing edge — organic feel
    hull() {
        translate([width * 0.1, depth * 0.15, -6.0])
            scale([1, 0.6, 0.2]) sphere(r = 1.5);
        translate([width * -0.05, depth * 0.1, -6.3])
            sphere(r = 0.5);
    }

    hull() {
        translate([width * 0.85, depth * 0.25, -6.2])
            scale([0.8, 0.5, 0.2]) sphere(r = 1.2);
        translate([width * 1.0, depth * 0.2, -6.5])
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
