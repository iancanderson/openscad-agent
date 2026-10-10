// Cage Pendant D_002 - Refined Composition & Proportions
// Changes from D_001:
// - Even bolder ribbon (dominant element) - thicker cross-section
// - Ribbon lower section more wavy/organic with better flow into drip
// - Drip blob more organic, extends further, connects to ribbon terminus
// - Cube stem shorter, cube closer to cage face
// - Slightly more cage depth for better 3D look
// - Improved wavy bottom transition

$fn = 48;

// --- Core dimensions ---
bar_r    = 0.65;
width    = 25;
height   = 40;
depth    = 7.5;       // slightly deeper for better 3D presence

cols     = 4;
rows     = 7;

// --- Hanging loop - compact ---
loop_R   = 2.5;
loop_r   = 0.7;

// --- Accent cube - small ---
cube_size = 3.0;
cube_round = 0.45;

// --- Ribbon - thick bold dominant ---
ribbon_rw = 2.3;      // even wider
ribbon_rt = 1.0;      // thicker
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

    // Connector
    hull() {
        translate([width / 2, depth / 2, height]) sphere(r = 0.9);
        translate([width / 2, depth / 2, height + 1.2]) sphere(r = 0.7);
    }
}

module ribbon_helix() {
    cx = width / 2;
    cy = depth / 2;
    amp_x = width / 2 + 3.5;   // ribbon wraps outside cage
    amp_y = depth / 2 + 3.5;

    for (i = [0 : ribbon_steps - 1]) {
        t0 = i / ribbon_steps;
        t1 = (i + 1) / ribbon_steps;

        // Z position: start near top, end near bottom
        z0 = height * 0.96 * (1 - t0) + height * 0.02;
        z1 = height * 0.96 * (1 - t1) + height * 0.02;

        angle0 = t0 * ribbon_turns * 360;
        angle1 = t1 * ribbon_turns * 360;

        // Bottom 30%: progressive wavy organic transition
        wave_blend0 = smoothstep(0.68, 0.90, t0);
        wave_blend1 = smoothstep(0.68, 0.90, t1);

        // Multi-frequency wave for organic feel
        wave_x0 = wave_blend0 * (sin((t0 - 0.68) / 0.32 * 540) * 4.0
                   + sin((t0 - 0.68) / 0.32 * 270) * 1.5);
        wave_x1 = wave_blend1 * (sin((t1 - 0.68) / 0.32 * 540) * 4.0
                   + sin((t1 - 0.68) / 0.32 * 270) * 1.5);

        wave_z0 = wave_blend0 * sin((t0 - 0.68) / 0.32 * 360) * 1.5;
        wave_z1 = wave_blend1 * sin((t1 - 0.68) / 0.32 * 360) * 1.5;

        spread0 = 1 + wave_blend0 * 0.35;
        spread1 = 1 + wave_blend1 * 0.35;

        // Ribbon tapers at very bottom to flow into drip
        taper0 = 1.0 - smoothstep(0.92, 1.0, t0) * 0.4;
        taper1 = 1.0 - smoothstep(0.92, 1.0, t1) * 0.4;

        x0 = cx + amp_x * spread0 * sin(angle0) + wave_x0;
        y0 = cy + amp_y * spread0 * cos(angle0);
        x1 = cx + amp_x * spread1 * sin(angle1) + wave_x1;
        y1 = cy + amp_y * spread1 * cos(angle1);

        hull() {
            translate([x0, y0, z0 + wave_z0])
                rotate([0, 0, angle0])
                    scale([ribbon_rt * taper0, ribbon_rw * taper0, 1])
                        sphere(r = 1);
            translate([x1, y1, z1 + wave_z1])
                rotate([0, 0, angle1])
                    scale([ribbon_rt * taper1, ribbon_rw * taper1, 1])
                        sphere(r = 1);
        }
    }
}

// Cube on stem - small accent on upper-right front
module accent_cube() {
    px = width * 0.75;
    pz = height * 0.68;
    stem_y = -3.5;    // closer to cage

    // Thin stem
    hull() {
        translate([px, 0, pz]) sphere(r = bar_r * 0.7);
        translate([px, stem_y + cube_size/2, pz]) sphere(r = bar_r * 0.45);
    }

    // Rounded cube
    translate([px, stem_y, pz])
        minkowski() {
            cube(cube_size - 2 * cube_round, center = true);
            sphere(r = cube_round);
        }
}

// Organic melting drip puddle extending below cage
// ~15-20% of total height = ~7-8mm below cage bottom
module drip_blob() {
    // === Drip streams connecting cage bottom to puddle ===
    // Main central drip
    hull() {
        translate([width * 0.45, depth * 0.5, 0]) sphere(r = 1.4);
        translate([width * 0.44, depth * 0.48, -3.5]) sphere(r = 2.0);
    }
    // Secondary drip
    hull() {
        translate([width * 0.6, depth * 0.38, 0]) sphere(r = 0.7);
        translate([width * 0.57, depth * 0.40, -3.0]) sphere(r = 1.3);
    }
    // Thin drip
    hull() {
        translate([width * 0.28, depth * 0.6, 0]) sphere(r = 0.5);
        translate([width * 0.27, depth * 0.58, -2.8]) sphere(r = 0.9);
    }

    // === Main puddle mass ===
    translate([width * 0.46, depth * 0.48, -4.5])
        scale([3.8, 2.2, 0.55])
            sphere(r = 2.8);

    // Organic lobe - front left
    translate([width * 0.15, depth * 0.2, -4.8])
        scale([1.6, 1.1, 0.35])
            sphere(r = 2.2);

    hull() {
        translate([width * 0.32, depth * 0.35, -4.5])
            scale([1.3, 0.9, 0.45]) sphere(r = 1.8);
        translate([width * 0.15, depth * 0.2, -4.8])
            scale([1.3, 0.9, 0.35]) sphere(r = 1.8);
    }

    // Organic lobe - right
    translate([width * 0.82, depth * 0.3, -5.0])
        scale([1.4, 0.9, 0.32])
            sphere(r = 1.8);

    hull() {
        translate([width * 0.62, depth * 0.42, -4.5])
            scale([1.1, 0.7, 0.45]) sphere(r = 1.5);
        translate([width * 0.82, depth * 0.3, -5.0])
            scale([1.1, 0.7, 0.32]) sphere(r = 1.3);
    }

    // Organic lobe - back
    translate([width * 0.25, depth * 0.82, -4.7])
        scale([1.2, 0.8, 0.28])
            sphere(r = 1.5);

    hull() {
        translate([width * 0.36, depth * 0.6, -4.5])
            scale([0.9, 0.7, 0.35]) sphere(r = 1.3);
        translate([width * 0.25, depth * 0.82, -4.7])
            scale([0.9, 0.6, 0.28]) sphere(r = 1.3);
    }

    // Trailing tips - organic splatter edges
    hull() {
        translate([width * 0.15, depth * 0.2, -4.8]) sphere(r = 1.0);
        translate([width * 0.0, depth * 0.08, -5.2]) sphere(r = 0.3);
    }
    hull() {
        translate([width * 0.82, depth * 0.3, -5.0]) sphere(r = 0.7);
        translate([width * 0.98, depth * 0.18, -5.3]) sphere(r = 0.25);
    }
    hull() {
        translate([width * 0.25, depth * 0.82, -4.7]) sphere(r = 0.6);
        translate([width * 0.15, depth * 0.98, -5.0]) sphere(r = 0.2);
    }
}

union() {
    cage();
    hanging_loop();
    ribbon_helix();
    accent_cube();
    drip_blob();
}
