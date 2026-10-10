// Cage Pendant A_final - Agent A: Best ribbon/spiral version
// Based on A_005, refined combination of A_003 and A_004:
// - 1.5 turns, round tubular cross-section (r=1.2)
// - Bottom 27%: visible flowing S-curves with 1.5 undulations
// - Tangential wave 16 degrees (between A_003's 18 and A_004's 14)
// - Z undulation adds organic droop feel
// - Ribbon end flows downward into drip area
// - Smooth transition from helical to wavy using smootherstep
// - Radial breathing keeps ribbon close to cage surface

$fn = 48;

bar_r    = 0.7;
width    = 22;
height   = 40;
depth    = 7;

cols     = 4;
rows     = 7;

loop_R   = 2.8;
loop_r   = 0.8;

cube_size = 3.8;
cube_round = 0.5;

// Ribbon parameters
ribbon_r = 1.2;
ribbon_steps = 450;
ribbon_turns = 1.5;

function smoothstep(edge0, edge1, x) =
    let(t = min(1, max(0, (x - edge0) / (edge1 - edge0))))
    t * t * (3 - 2 * t);

function smootherstep(edge0, edge1, x) =
    let(t = min(1, max(0, (x - edge0) / (edge1 - edge0))))
    t * t * t * (t * (t * 6 - 15) + 10);

module bar(p1, p2) {
    hull() {
        translate(p1) sphere(r = bar_r);
        translate(p2) sphere(r = bar_r);
    }
}

module cage() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);

    for (i = [0 : cols - 1])
        bar([i * dx, 0, 0], [i * dx, 0, height]);
    for (j = [0 : rows - 1])
        bar([0, 0, j * dz], [width, 0, j * dz]);

    for (i = [0 : cols - 1])
        bar([i * dx, depth, 0], [i * dx, depth, height]);
    for (j = [0 : rows - 1])
        bar([0, depth, j * dz], [width, depth, j * dz]);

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

    hull() {
        translate([width / 2, depth / 2, height]) sphere(r = 1.0);
        translate([width / 2, depth / 2, height + 1.8]) sphere(r = 0.8);
    }
}

module ribbon_helix() {
    cx = width / 2;
    cy = depth / 2;
    amp_x = width / 2 + 3.0;
    amp_y = depth / 2 + 3.0;

    for (i = [0 : ribbon_steps - 1]) {
        t0 = i / ribbon_steps;
        t1 = (i + 1) / ribbon_steps;

        // Base Z: descend from top to bottom of cage
        base_z0 = height * 0.94 * (1 - t0) + height * 0.03;
        base_z1 = height * 0.94 * (1 - t1) + height * 0.03;

        angle0 = t0 * ribbon_turns * 360;
        angle1 = t1 * ribbon_turns * 360;

        // --- Bottom wave section (lower ~27%) ---
        wave_onset = 0.73;

        // Smooth blend-in
        wave_blend0 = smootherstep(wave_onset, wave_onset + 0.12, t0);
        wave_blend1 = smootherstep(wave_onset, wave_onset + 0.12, t1);

        // Progress through wave section [0..1]
        wp0 = max(0, min(1, (t0 - wave_onset) / (1.0 - wave_onset)));
        wp1 = max(0, min(1, (t1 - wave_onset) / (1.0 - wave_onset)));

        // Primary S-curve: tangential displacement (1.5 sine cycles = 540 deg)
        // Blending between gentle single S and more visible 1.5 S
        angle_wave0 = wave_blend0 * sin(wp0 * 450) * 16;
        angle_wave1 = wave_blend1 * sin(wp1 * 450) * 16;

        // Radial breathing: subtle in/out motion
        radial_wave0 = 1 + wave_blend0 * sin(wp0 * 360 + 60) * 0.10;
        radial_wave1 = 1 + wave_blend1 * sin(wp1 * 360 + 60) * 0.10;

        // Z undulation: gentle droop with organic flow
        // The droop increases toward the bottom for melting effect
        droop_intensity0 = wp0 * wp0;  // quadratic increase
        droop_intensity1 = wp1 * wp1;
        z_wave0 = wave_blend0 * (sin(wp0 * 450 + 60) * 1.5 - droop_intensity0 * 1.0);
        z_wave1 = wave_blend1 * (sin(wp1 * 450 + 60) * 1.5 - droop_intensity1 * 1.0);

        z0 = base_z0 + z_wave0;
        z1 = base_z1 + z_wave1;

        // Apply tangential wave
        eff_angle0 = angle0 + angle_wave0;
        eff_angle1 = angle1 + angle_wave1;

        x0 = cx + amp_x * radial_wave0 * sin(eff_angle0);
        y0 = cy + amp_y * radial_wave0 * cos(eff_angle0);
        x1 = cx + amp_x * radial_wave1 * sin(eff_angle1);
        y1 = cy + amp_y * radial_wave1 * cos(eff_angle1);

        // Slight thickening toward bottom (melting/organic)
        r0 = ribbon_r * (1 + wave_blend0 * 0.15);
        r1 = ribbon_r * (1 + wave_blend1 * 0.15);

        hull() {
            translate([x0, y0, z0])
                sphere(r = r0);
            translate([x1, y1, z1])
                sphere(r = r1);
        }
    }
}

// Cube on stem
module accent_cube() {
    px = width * 0.73;
    pz = height * 0.65;
    stem_y = -5.5;

    hull() {
        translate([px, 0, pz]) sphere(r = bar_r);
        translate([px, stem_y + cube_size/2, pz]) sphere(r = bar_r * 0.6);
    }

    translate([px, stem_y, pz])
        minkowski() {
            cube(cube_size - 2 * cube_round, center = true);
            sphere(r = cube_round);
        }
}

// Flat organic puddle
module drip_blob() {
    hull() {
        translate([width * 0.45, depth * 0.5, 0]) sphere(r = 1.5);
        translate([width * 0.45, depth * 0.5, -2.5]) sphere(r = 2.0);
    }
    hull() {
        translate([width * 0.6, depth * 0.42, 0]) sphere(r = 0.9);
        translate([width * 0.58, depth * 0.44, -2]) sphere(r = 1.4);
    }
    hull() {
        translate([width * 0.3, depth * 0.58, 0]) sphere(r = 0.7);
        translate([width * 0.28, depth * 0.6, -2]) sphere(r = 1.2);
    }

    translate([width * 0.45, depth * 0.5, -3.5])
        scale([4.0, 2.5, 0.4])
            sphere(r = 3);

    translate([width * 0.1, depth * 0.15, -3.8])
        scale([2.0, 1.2, 0.3])
            sphere(r = 2.5);

    hull() {
        translate([width * 0.3, depth * 0.35, -3.5])
            scale([1.5, 1.0, 0.35]) sphere(r = 2);
        translate([width * 0.1, depth * 0.15, -3.8])
            scale([1.5, 1.0, 0.3]) sphere(r = 2);
    }

    translate([width * 0.85, depth * 0.2, -3.9])
        scale([1.6, 1.0, 0.28])
            sphere(r = 2.0);

    hull() {
        translate([width * 0.6, depth * 0.4, -3.5])
            scale([1.2, 0.8, 0.35]) sphere(r = 2);
        translate([width * 0.85, depth * 0.2, -3.9])
            scale([1.2, 0.8, 0.28]) sphere(r = 1.5);
    }

    translate([width * 0.2, depth * 0.85, -3.8])
        scale([1.4, 0.9, 0.25])
            sphere(r = 1.8);

    hull() {
        translate([width * 0.35, depth * 0.6, -3.5])
            scale([1, 0.8, 0.3]) sphere(r = 1.5);
        translate([width * 0.2, depth * 0.85, -3.8])
            scale([1, 0.7, 0.25]) sphere(r = 1.5);
    }

    hull() {
        translate([width * 0.1, depth * 0.15, -3.8]) sphere(r = 1.2);
        translate([width * -0.05, depth * 0.05, -4.0]) sphere(r = 0.4);
    }
    hull() {
        translate([width * 0.85, depth * 0.2, -3.9]) sphere(r = 1.0);
        translate([width * 1.02, depth * 0.12, -4.1]) sphere(r = 0.3);
    }
    hull() {
        translate([width * 0.2, depth * 0.85, -3.8]) sphere(r = 0.9);
        translate([width * 0.12, depth * 1.0, -4.0]) sphere(r = 0.3);
    }
}

union() {
    cage();
    hanging_loop();
    ribbon_helix();
    accent_cube();
    drip_blob();
}
