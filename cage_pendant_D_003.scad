// Cage Pendant D_003 - Unified Composition
// Changes from D_002:
// - Ribbon bottom terminus connects directly into drip zone
// - Added bridge geometry from ribbon end to puddle
// - Drip blob slightly larger with more organic character
// - Cube accent slightly larger and repositioned for visibility
// - Adjusted ribbon wrap tightness for better cage embrace
// - Fine-tuned overall proportions for unified silhouette
// - Wavy lower ribbon has more undulation

$fn = 48;

// --- Core dimensions ---
bar_r    = 0.65;
width    = 25;
height   = 40;
depth    = 7.5;

cols     = 4;
rows     = 7;

// --- Hanging loop - compact ---
loop_R   = 2.5;
loop_r   = 0.7;

// --- Accent cube ---
cube_size = 3.2;
cube_round = 0.45;

// --- Ribbon - thick bold dominant ---
ribbon_rw = 2.4;
ribbon_rt = 1.0;
ribbon_steps = 450;
ribbon_turns = 1.5;

function smoothstep(edge0, edge1, x) =
    let(t = min(1, max(0, (x - edge0) / (edge1 - edge0))))
    t * t * (3 - 2 * t);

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

    // Side connectors
    for (j = [0 : rows - 1]) {
        bar([0,     0, j * dz], [0,     depth, j * dz]);
        bar([width, 0, j * dz], [width, depth, j * dz]);
    }
}

module hanging_loop() {
    translate([width / 2, depth / 2, height + loop_R + 1.0])
    rotate_extrude(angle = 360)
        translate([loop_R, 0, 0])
            circle(r = loop_r);

    hull() {
        translate([width / 2, depth / 2, height]) sphere(r = 0.9);
        translate([width / 2, depth / 2, height + 1.2]) sphere(r = 0.7);
    }
}

module ribbon_helix() {
    cx = width / 2;
    cy = depth / 2;
    amp_x = width / 2 + 3.0;
    amp_y = depth / 2 + 3.0;

    // Store last position for bridge to drip
    for (i = [0 : ribbon_steps - 1]) {
        t0 = i / ribbon_steps;
        t1 = (i + 1) / ribbon_steps;

        z0 = height * 0.96 * (1 - t0) + height * 0.02;
        z1 = height * 0.96 * (1 - t1) + height * 0.02;

        angle0 = t0 * ribbon_turns * 360;
        angle1 = t1 * ribbon_turns * 360;

        // Bottom 30%: progressive wavy organic transition
        wave_blend0 = smoothstep(0.65, 0.88, t0);
        wave_blend1 = smoothstep(0.65, 0.88, t1);

        // Multi-frequency undulation
        wave_x0 = wave_blend0 * (sin((t0 - 0.65) / 0.35 * 600) * 4.5
                   + sin((t0 - 0.65) / 0.35 * 300) * 2.0);
        wave_x1 = wave_blend1 * (sin((t1 - 0.65) / 0.35 * 600) * 4.5
                   + sin((t1 - 0.65) / 0.35 * 300) * 2.0);

        wave_z0 = wave_blend0 * sin((t0 - 0.65) / 0.35 * 420) * 2.0;
        wave_z1 = wave_blend1 * sin((t1 - 0.65) / 0.35 * 420) * 2.0;

        spread0 = 1 + wave_blend0 * 0.35;
        spread1 = 1 + wave_blend1 * 0.35;

        // Taper at bottom, flowing down toward drip
        taper0 = 1.0 - smoothstep(0.90, 1.0, t0) * 0.5;
        taper1 = 1.0 - smoothstep(0.90, 1.0, t1) * 0.5;

        // Droop at very end
        droop0 = smoothstep(0.92, 1.0, t0) * 3.0;
        droop1 = smoothstep(0.92, 1.0, t1) * 3.0;

        x0 = cx + amp_x * spread0 * sin(angle0) + wave_x0;
        y0 = cy + amp_y * spread0 * cos(angle0);
        x1 = cx + amp_x * spread1 * sin(angle1) + wave_x1;
        y1 = cy + amp_y * spread1 * cos(angle1);

        hull() {
            translate([x0, y0, z0 + wave_z0 - droop0])
                rotate([0, 0, angle0])
                    scale([ribbon_rt * taper0, ribbon_rw * taper0, 1])
                        sphere(r = 1);
            translate([x1, y1, z1 + wave_z1 - droop1])
                rotate([0, 0, angle1])
                    scale([ribbon_rt * taper1, ribbon_rw * taper1, 1])
                        sphere(r = 1);
        }
    }

    // Bridge from ribbon terminus to drip area
    // Ribbon ends at t=1: angle = 1.5*360 = 540 degrees
    end_angle = ribbon_turns * 360;
    end_z = height * 0.02;
    end_x = cx + amp_x * 1.35 * sin(end_angle);
    end_y = cy + amp_y * 1.35 * cos(end_angle);

    hull() {
        translate([end_x, end_y, end_z - 3.0])
            scale([ribbon_rt * 0.5, ribbon_rw * 0.5, 0.8])
                sphere(r = 1);
        translate([width * 0.5, depth * 0.5, -2.5])
            sphere(r = 2.0);
    }
}

// Cube on stem - small accent on upper-right front
module accent_cube() {
    px = width * 0.76;
    pz = height * 0.66;
    stem_y = -4.0;

    // Thin stem
    hull() {
        translate([px, 0, pz]) sphere(r = bar_r * 0.7);
        translate([px, stem_y + cube_size/2 + 0.3, pz]) sphere(r = bar_r * 0.45);
    }

    // Rounded cube
    translate([px, stem_y, pz])
        minkowski() {
            cube(cube_size - 2 * cube_round, center = true);
            sphere(r = cube_round);
        }
}

// Organic melting drip puddle
module drip_blob() {
    // === Drip streams from cage bottom ===
    // Main thick drip
    hull() {
        translate([width * 0.45, depth * 0.5, 0]) sphere(r = 1.5);
        translate([width * 0.44, depth * 0.48, -3.5]) sphere(r = 2.2);
    }
    // Secondary drip
    hull() {
        translate([width * 0.62, depth * 0.35, 0]) sphere(r = 0.8);
        translate([width * 0.60, depth * 0.38, -3.0]) sphere(r = 1.4);
    }
    // Thin drip
    hull() {
        translate([width * 0.26, depth * 0.62, 0]) sphere(r = 0.5);
        translate([width * 0.25, depth * 0.60, -2.5]) sphere(r = 0.9);
    }

    // === Main puddle ===
    translate([width * 0.46, depth * 0.48, -5.0])
        scale([4.0, 2.3, 0.6])
            sphere(r = 2.8);

    // Organic lobe - front left
    translate([width * 0.12, depth * 0.18, -5.3])
        scale([1.8, 1.2, 0.38])
            sphere(r = 2.2);

    hull() {
        translate([width * 0.30, depth * 0.35, -5.0])
            scale([1.4, 1.0, 0.5]) sphere(r = 1.8);
        translate([width * 0.12, depth * 0.18, -5.3])
            scale([1.4, 1.0, 0.38]) sphere(r = 1.8);
    }

    // Organic lobe - right
    translate([width * 0.85, depth * 0.28, -5.4])
        scale([1.5, 1.0, 0.35])
            sphere(r = 1.8);

    hull() {
        translate([width * 0.64, depth * 0.42, -5.0])
            scale([1.2, 0.8, 0.5]) sphere(r = 1.5);
        translate([width * 0.85, depth * 0.28, -5.4])
            scale([1.2, 0.8, 0.35]) sphere(r = 1.3);
    }

    // Organic lobe - back
    translate([width * 0.22, depth * 0.85, -5.2])
        scale([1.3, 0.9, 0.3])
            sphere(r = 1.5);

    hull() {
        translate([width * 0.36, depth * 0.65, -5.0])
            scale([1.0, 0.7, 0.4]) sphere(r = 1.3);
        translate([width * 0.22, depth * 0.85, -5.2])
            scale([1.0, 0.7, 0.3]) sphere(r = 1.3);
    }

    // Trailing tips - organic splatter
    hull() {
        translate([width * 0.12, depth * 0.18, -5.3]) sphere(r = 1.0);
        translate([width * -0.05, depth * 0.05, -5.7]) sphere(r = 0.3);
    }
    hull() {
        translate([width * 0.85, depth * 0.28, -5.4]) sphere(r = 0.7);
        translate([width * 1.02, depth * 0.15, -5.8]) sphere(r = 0.25);
    }
    hull() {
        translate([width * 0.22, depth * 0.85, -5.2]) sphere(r = 0.6);
        translate([width * 0.12, depth * 1.02, -5.5]) sphere(r = 0.2);
    }

    // Extra small drip drops
    translate([width * 0.7, depth * 0.7, -5.3])
        scale([0.8, 0.6, 0.25]) sphere(r = 1.2);
}

union() {
    cage();
    hanging_loop();
    ribbon_helix();
    accent_cube();
    drip_blob();
}
