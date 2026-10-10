// Cage Pendant D_005 - Final Polish
// Changes from D_004:
// - Smoother ribbon-to-drip transition with multiple flowing tendrils
// - Ribbon wrap slightly tighter to cage for better proportions
// - Drip puddle more organic with better spread pattern
// - Improved overall unity: ribbon flows -> waves -> drip seamlessly
// - Cube accent repositioned slightly for better visibility
// - Loop connector improved

$fn = 48;

// --- Core dimensions ---
bar_r    = 0.65;
width    = 25;
height   = 40;
depth    = 7;

cols     = 4;
rows     = 7;

// --- Hanging loop - compact ---
loop_R   = 2.5;
loop_r   = 0.7;

// --- Accent cube - small ---
cube_size = 3.0;
cube_round = 0.45;

// --- Ribbon - bold, dominant ---
ribbon_rw = 2.3;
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

    // Thicker connector for solidity
    hull() {
        translate([width / 2 - 1.2, depth / 2, height]) sphere(r = 0.8);
        translate([width / 2 + 1.2, depth / 2, height]) sphere(r = 0.8);
        translate([width / 2, depth / 2, height + 1.3]) sphere(r = 0.7);
    }
}

module ribbon_helix() {
    cx = width / 2;
    cy = depth / 2;
    amp_x = width / 2 + 2.5;
    amp_y = depth / 2 + 2.5;

    for (i = [0 : ribbon_steps - 1]) {
        t0 = i / ribbon_steps;
        t1 = (i + 1) / ribbon_steps;

        z0 = height * 0.95 * (1 - t0) + height * 0.02;
        z1 = height * 0.95 * (1 - t1) + height * 0.02;

        angle0 = t0 * ribbon_turns * 360;
        angle1 = t1 * ribbon_turns * 360;

        // Bottom 32%: wavy organic transition
        wave_blend0 = smoothstep(0.65, 0.88, t0);
        wave_blend1 = smoothstep(0.65, 0.88, t1);

        // Multi-frequency undulation
        wave_x0 = wave_blend0 * (sin((t0 - 0.65) / 0.35 * 540) * 3.5
                   + sin((t0 - 0.65) / 0.35 * 270) * 1.8);
        wave_x1 = wave_blend1 * (sin((t1 - 0.65) / 0.35 * 540) * 3.5
                   + sin((t1 - 0.65) / 0.35 * 270) * 1.8);

        wave_z0 = wave_blend0 * sin((t0 - 0.65) / 0.35 * 380) * 1.5;
        wave_z1 = wave_blend1 * sin((t1 - 0.65) / 0.35 * 380) * 1.5;

        spread0 = 1 + wave_blend0 * 0.25;
        spread1 = 1 + wave_blend1 * 0.25;

        // Taper and droop at bottom
        taper0 = 1.0 - smoothstep(0.88, 1.0, t0) * 0.45;
        taper1 = 1.0 - smoothstep(0.88, 1.0, t1) * 0.45;

        droop0 = smoothstep(0.90, 1.0, t0) * 5.0;
        droop1 = smoothstep(0.90, 1.0, t1) * 5.0;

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

    // Flowing connections from ribbon terminus to drip area
    // Ribbon ends at angle 540deg = same as 180deg position
    end_angle = ribbon_turns * 360;
    end_spread = 1.25;
    end_x = cx + amp_x * end_spread * sin(end_angle);
    end_y = cy + amp_y * end_spread * cos(end_angle);
    end_z = height * 0.02 - 5.0;

    // Main flowing tendril to puddle
    hull() {
        translate([end_x, end_y, end_z])
            scale([ribbon_rt * 0.4, ribbon_rw * 0.4, 0.6])
                sphere(r = 1);
        translate([width * 0.48, depth * 0.48, -2.5])
            sphere(r = 1.8);
    }

    // Secondary tendril - thinner
    hull() {
        translate([end_x + 2, end_y - 1, end_z + 1])
            sphere(r = 0.6);
        translate([width * 0.55, depth * 0.4, -2.0])
            sphere(r = 1.0);
    }
}

// Cube on stem - upper-right front
module accent_cube() {
    px = width * 0.74;
    pz = height * 0.66;
    stem_y = -3.5;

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

// Organic drip puddle - melting/flowing below cage
module drip_blob() {
    // === Drip streams from cage bottom ===
    // Main thick drip
    hull() {
        translate([width * 0.45, depth * 0.5, 0]) sphere(r = 1.4);
        translate([width * 0.44, depth * 0.48, -3.0]) sphere(r = 2.0);
    }
    // Side drip
    hull() {
        translate([width * 0.6, depth * 0.36, 0]) sphere(r = 0.7);
        translate([width * 0.58, depth * 0.38, -2.5]) sphere(r = 1.1);
    }
    // Thin drip
    hull() {
        translate([width * 0.28, depth * 0.6, 0]) sphere(r = 0.5);
        translate([width * 0.27, depth * 0.58, -2.0]) sphere(r = 0.8);
    }

    // === Main puddle body ===
    translate([width * 0.47, depth * 0.48, -4.2])
        scale([3.8, 2.0, 0.55])
            sphere(r = 2.5);

    // Front-left organic lobe
    translate([width * 0.1, depth * 0.18, -4.5])
        scale([1.5, 1.0, 0.35])
            sphere(r = 2.0);

    hull() {
        translate([width * 0.28, depth * 0.34, -4.2])
            scale([1.2, 0.8, 0.45]) sphere(r = 1.5);
        translate([width * 0.1, depth * 0.18, -4.5])
            scale([1.2, 0.8, 0.35]) sphere(r = 1.5);
    }

    // Right lobe
    translate([width * 0.86, depth * 0.3, -4.6])
        scale([1.3, 0.9, 0.32])
            sphere(r = 1.6);

    hull() {
        translate([width * 0.64, depth * 0.42, -4.2])
            scale([1.0, 0.7, 0.42]) sphere(r = 1.3);
        translate([width * 0.86, depth * 0.3, -4.6])
            scale([1.0, 0.7, 0.32]) sphere(r = 1.1);
    }

    // Back lobe
    translate([width * 0.25, depth * 0.82, -4.4])
        scale([1.1, 0.7, 0.28])
            sphere(r = 1.3);

    hull() {
        translate([width * 0.38, depth * 0.62, -4.2])
            scale([0.8, 0.6, 0.35]) sphere(r = 1.1);
        translate([width * 0.25, depth * 0.82, -4.4])
            scale([0.8, 0.55, 0.28]) sphere(r = 1.1);
    }

    // Small extra lobe - front right
    translate([width * 0.75, depth * 0.15, -4.7])
        scale([0.9, 0.6, 0.25])
            sphere(r = 1.2);

    hull() {
        translate([width * 0.7, depth * 0.3, -4.3])
            scale([0.7, 0.5, 0.3]) sphere(r = 1.0);
        translate([width * 0.75, depth * 0.15, -4.7])
            scale([0.7, 0.5, 0.25]) sphere(r = 0.9);
    }

    // Trailing tips - organic edges
    hull() {
        translate([width * 0.1, depth * 0.18, -4.5]) sphere(r = 0.9);
        translate([width * -0.05, depth * 0.06, -4.9]) sphere(r = 0.3);
    }
    hull() {
        translate([width * 0.86, depth * 0.3, -4.6]) sphere(r = 0.6);
        translate([width * 1.0, depth * 0.18, -5.0]) sphere(r = 0.2);
    }
    hull() {
        translate([width * 0.25, depth * 0.82, -4.4]) sphere(r = 0.5);
        translate([width * 0.15, depth * 0.96, -4.7]) sphere(r = 0.2);
    }
}

union() {
    cage();
    hanging_loop();
    ribbon_helix();
    accent_cube();
    drip_blob();
}
