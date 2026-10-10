// Cage Pendant A_001 - Agent A: Ribbon/Spiral focus
// Changes from v008:
// - Round tubular cross-section (equal rw/rt) for the ribbon
// - Increased amplitude so ribbon stays clearly outside cage
// - Smoother bottom wave transition with gentle S-curves
// - ribbon_turns = 1.5 (same as base, evaluate first)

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

// Ribbon parameters - now with round cross-section
ribbon_r = 1.2;          // uniform radius for tubular cross-section
ribbon_steps = 400;
ribbon_turns = 1.5;

function smoothstep(edge0, edge1, x) =
    let(t = min(1, max(0, (x - edge0) / (edge1 - edge0))))
    t * t * (3 - 2 * t);

// Quintic smoothstep for even smoother transitions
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
    // Larger amplitudes to ensure ribbon stays clearly outside cage
    amp_x = width / 2 + 3.0;
    amp_y = depth / 2 + 3.0;

    for (i = [0 : ribbon_steps - 1]) {
        t0 = i / ribbon_steps;
        t1 = (i + 1) / ribbon_steps;

        // Z positions - ribbon spans most of cage height
        z0 = height * 0.94 * (1 - t0) + height * 0.03;
        z1 = height * 0.94 * (1 - t1) + height * 0.03;

        angle0 = t0 * ribbon_turns * 360;
        angle1 = t1 * ribbon_turns * 360;

        // Bottom 25%: smooth organic wave using smootherstep
        wave_blend0 = smootherstep(0.72, 0.92, t0);
        wave_blend1 = smootherstep(0.72, 0.92, t1);

        // Gentle S-wave: use a smooth sine with lower frequency for organic feel
        // Phase runs from 0 to ~1.5*PI giving a smooth S-shape
        wave_phase0 = (t0 - 0.72) / 0.28 * 270;  // 0 to 270 degrees
        wave_phase1 = (t1 - 0.72) / 0.28 * 270;

        wave_x0 = wave_blend0 * sin(wave_phase0) * 3.5;
        wave_x1 = wave_blend1 * sin(wave_phase1) * 3.5;

        wave_y0 = wave_blend0 * cos(wave_phase0 * 0.7) * 1.5;
        wave_y1 = wave_blend1 * cos(wave_phase1 * 0.7) * 1.5;

        // Slight spreading at bottom for organic feel
        spread0 = 1 + wave_blend0 * 0.15;
        spread1 = 1 + wave_blend1 * 0.15;

        x0 = cx + amp_x * spread0 * sin(angle0) + wave_x0;
        y0 = cy + amp_y * spread0 * cos(angle0) + wave_y0;
        x1 = cx + amp_x * spread1 * sin(angle1) + wave_x1;
        y1 = cy + amp_y * spread1 * cos(angle1) + wave_y1;

        hull() {
            translate([x0, y0, z0])
                sphere(r = ribbon_r);
            translate([x1, y1, z1])
                sphere(r = ribbon_r);
        }
    }
}

// Cube on stem projecting clearly forward from front face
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
