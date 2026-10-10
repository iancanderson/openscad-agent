// Cage Pendant D_001 - Composition & Proportions Focus
// Changes from v008:
// - Adjusted width-to-height ratio closer to reference (~25mm wide x 40mm tall)
// - Made ribbon thicker/bolder (dominant decorative element)
// - Reduced puddle spread, made drip extend ~15-20% below cage
// - Reduced cube size slightly (small accent)
// - Tightened loop proportions
// - Ribbon connects visually to wavy bottom
// - Camera angle set for 3/4 view

$fn = 48;

// --- Core dimensions ---
bar_r    = 0.7;
width    = 25;         // widened to match reference ~25mm
height   = 40;
depth    = 7;

cols     = 4;
rows     = 7;

// --- Hanging loop - compact ---
loop_R   = 2.5;
loop_r   = 0.7;

// --- Accent cube - small ---
cube_size = 3.2;
cube_round = 0.5;

// --- Ribbon - thick and bold ---
ribbon_rw = 2.0;      // wider ribbon cross-section
ribbon_rt = 0.9;      // thicker ribbon
ribbon_steps = 400;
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
    translate([width / 2, depth / 2, height + loop_R + 1.2])
    rotate_extrude(angle = 360)
        translate([loop_R, 0, 0])
            circle(r = loop_r);

    // Short connector from cage top to loop
    hull() {
        translate([width / 2, depth / 2, height]) sphere(r = 0.9);
        translate([width / 2, depth / 2, height + 1.5]) sphere(r = 0.7);
    }
}

module ribbon_helix() {
    cx = width / 2;
    cy = depth / 2;
    amp_x = width / 2 + 3.0;    // ribbon stands off from cage
    amp_y = depth / 2 + 3.0;

    for (i = [0 : ribbon_steps - 1]) {
        t0 = i / ribbon_steps;
        t1 = (i + 1) / ribbon_steps;

        z0 = height * 0.94 * (1 - t0) + height * 0.03;
        z1 = height * 0.94 * (1 - t1) + height * 0.03;

        angle0 = t0 * ribbon_turns * 360;
        angle1 = t1 * ribbon_turns * 360;

        // Bottom 25%: wavy/organic transition
        wave_blend0 = smoothstep(0.72, 0.92, t0);
        wave_blend1 = smoothstep(0.72, 0.92, t1);

        wave_x0 = wave_blend0 * sin((t0 - 0.72) / 0.28 * 540) * 3.5;
        wave_x1 = wave_blend1 * sin((t1 - 0.72) / 0.28 * 540) * 3.5;

        spread0 = 1 + wave_blend0 * 0.3;
        spread1 = 1 + wave_blend1 * 0.3;

        // Ribbon thins slightly at very bottom
        taper0 = 1.0 - smoothstep(0.9, 1.0, t0) * 0.3;
        taper1 = 1.0 - smoothstep(0.9, 1.0, t1) * 0.3;

        x0 = cx + amp_x * spread0 * sin(angle0) + wave_x0;
        y0 = cy + amp_y * spread0 * cos(angle0);
        x1 = cx + amp_x * spread1 * sin(angle1) + wave_x1;
        y1 = cy + amp_y * spread1 * cos(angle1);

        hull() {
            translate([x0, y0, z0])
                rotate([0, 0, angle0])
                    scale([ribbon_rt * taper0, ribbon_rw * taper0, 1])
                        sphere(r = 1);
            translate([x1, y1, z1])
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
    stem_y = -4.5;

    // Thin stem
    hull() {
        translate([px, 0, pz]) sphere(r = bar_r * 0.8);
        translate([px, stem_y + cube_size/2, pz]) sphere(r = bar_r * 0.5);
    }

    // Rounded cube
    translate([px, stem_y, pz])
        minkowski() {
            cube(cube_size - 2 * cube_round, center = true);
            sphere(r = cube_round);
        }
}

// Organic drip/puddle extending below cage
// Target: 15-20% of total height below cage bottom
// Total height ~48mm (40 cage + 8 drip), so drip ~6-8mm below
module drip_blob() {
    // Drip streams from cage bottom
    hull() {
        translate([width * 0.45, depth * 0.5, 0]) sphere(r = 1.2);
        translate([width * 0.44, depth * 0.5, -3.0]) sphere(r = 1.8);
    }
    hull() {
        translate([width * 0.6, depth * 0.4, 0]) sphere(r = 0.8);
        translate([width * 0.58, depth * 0.42, -2.5]) sphere(r = 1.2);
    }
    hull() {
        translate([width * 0.3, depth * 0.6, 0]) sphere(r = 0.6);
        translate([width * 0.28, depth * 0.62, -2.5]) sphere(r = 1.0);
    }

    // Main puddle - flatter, more contained
    translate([width * 0.47, depth * 0.5, -4.0])
        scale([3.5, 2.0, 0.5])
            sphere(r = 2.5);

    // Organic extensions
    translate([width * 0.2, depth * 0.3, -4.2])
        scale([1.5, 1.0, 0.35])
            sphere(r = 2.0);

    // Connection from center to extension
    hull() {
        translate([width * 0.35, depth * 0.4, -4.0])
            scale([1.2, 0.8, 0.4]) sphere(r = 1.5);
        translate([width * 0.2, depth * 0.3, -4.2])
            scale([1.2, 0.8, 0.35]) sphere(r = 1.5);
    }

    // Right extension
    translate([width * 0.78, depth * 0.35, -4.3])
        scale([1.3, 0.8, 0.3])
            sphere(r = 1.5);

    hull() {
        translate([width * 0.6, depth * 0.45, -4.0])
            scale([1.0, 0.7, 0.4]) sphere(r = 1.5);
        translate([width * 0.78, depth * 0.35, -4.3])
            scale([1.0, 0.7, 0.3]) sphere(r = 1.2);
    }

    // Small trailing tips
    hull() {
        translate([width * 0.2, depth * 0.3, -4.2]) sphere(r = 1.0);
        translate([width * 0.05, depth * 0.15, -4.5]) sphere(r = 0.3);
    }
    hull() {
        translate([width * 0.78, depth * 0.35, -4.3]) sphere(r = 0.8);
        translate([width * 0.95, depth * 0.25, -4.6]) sphere(r = 0.3);
    }
}

union() {
    cage();
    hanging_loop();
    ribbon_helix();
    accent_cube();
    drip_blob();
}
