// Cage Pendant v007 - Flatter ribbon cross-section, smoother wavy bottom,
// thicker 3D drip blob, cube repositioned upper-right

$fn = 48;

// ── Parameters ──────────────────────────────────────────────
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

// Ribbon: flatter cross-section (wide ellipse)
ribbon_rw = 1.6;          // width of ribbon (wide direction)
ribbon_rt = 0.7;          // thickness of ribbon (thin direction)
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

    // Side connecting bars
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

// Ribbon with flatter cross-section (scale sphere into ellipse)
// Smooth helix top 75%, gentle S-wave bottom 25%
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

        // Bottom 25%: gentle smooth S-wave (single low-frequency sine)
        wave_blend0 = (t0 > 0.75) ? smoothstep(0.75, 1.0, t0) : 0;
        wave_blend1 = (t1 > 0.75) ? smoothstep(0.75, 1.0, t1) : 0;

        // Single gentle wave, not erratic
        wave_x0 = wave_blend0 * sin((t0 - 0.75) / 0.25 * 360) * 3.5;
        wave_x1 = wave_blend1 * sin((t1 - 0.75) / 0.25 * 360) * 3.5;

        // Slight outward spread at bottom
        spread0 = 1 + wave_blend0 * 0.3;
        spread1 = 1 + wave_blend1 * 0.3;

        x0 = cx + amp_x * spread0 * sin(angle0) + wave_x0;
        y0 = cy + amp_y * spread0 * cos(angle0);
        x1 = cx + amp_x * spread1 * sin(angle1) + wave_x1;
        y1 = cy + amp_y * spread1 * cos(angle1);

        // Direction angle for orienting the flat ribbon
        dir0 = atan2(amp_y * cos(angle0), amp_x * cos(angle0));

        // Ribbon ellipse: wide along the surface, thin radially
        hull() {
            translate([x0, y0, z0])
                rotate([0, 0, angle0])
                    scale([ribbon_rt, ribbon_rw, 1])
                        sphere(r = 1);
            translate([x1, y1, z1])
                rotate([0, 0, angle1])
                    scale([ribbon_rt, ribbon_rw, 1])
                        sphere(r = 1);
        }
    }
}

// Smoothstep helper
function smoothstep(edge0, edge1, x) =
    let(t = min(1, max(0, (x - edge0) / (edge1 - edge0))))
    t * t * (3 - 2 * t);

// Cube accent — upper-right of front face, on a stem
module accent_cube() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);
    // Upper right: rightmost column area, ~70% up
    px = width * 0.72;
    pz = height * 0.62;
    stem_len = 4.5;

    hull() {
        translate([px, 0, pz]) sphere(r = bar_r);
        translate([px, -stem_len + cube_size/2, pz]) sphere(r = bar_r * 0.7);
    }

    translate([px, -stem_len, pz])
        minkowski() {
            cube(cube_size - 2 * cube_round, center = true);
            sphere(r = cube_round);
        }
}

// Thick 3D organic drip blob (not flat pancake)
module drip_blob() {
    // === Drip streams ===
    hull() {
        translate([width * 0.45, depth * 0.5, 0]) sphere(r = 1.8);
        translate([width * 0.45, depth * 0.5, -4.5]) sphere(r = 2.8);
    }

    hull() {
        translate([width * 0.65, depth * 0.42, -0.5]) sphere(r = 1.0);
        translate([width * 0.63, depth * 0.44, -3.5]) sphere(r = 1.8);
    }

    hull() {
        translate([width * 0.28, depth * 0.58, -0.5]) sphere(r = 0.8);
        translate([width * 0.26, depth * 0.60, -3.8]) sphere(r = 1.5);
    }

    // === Main blob — thick 3D mass, not flat ===
    // Central mass
    translate([width * 0.45, depth * 0.5, -5.5])
        scale([2.8, 1.8, 1.0])
            sphere(r = 3.5);

    // === Organic lobes extending outward ===
    // Front-left lobe — thick
    hull() {
        translate([width * 0.35, depth * 0.35, -5.5])
            scale([1.2, 1.0, 0.8]) sphere(r = 2.5);
        translate([width * 0.05, depth * 0.05, -6.5])
            scale([1.5, 1.0, 0.5]) sphere(r = 2.0);
    }

    // Right lobe — thick
    hull() {
        translate([width * 0.6, depth * 0.4, -5.5])
            scale([1.0, 0.8, 0.7]) sphere(r = 2.5);
        translate([width * 0.9, depth * 0.15, -6.5])
            scale([1.3, 0.8, 0.4]) sphere(r = 1.8);
    }

    // Back-left lobe
    hull() {
        translate([width * 0.35, depth * 0.65, -5.5])
            scale([0.8, 0.8, 0.6]) sphere(r = 2);
        translate([width * 0.15, depth * 0.9, -6.0])
            scale([1.0, 0.7, 0.35]) sphere(r = 1.5);
    }

    // Trailing thin edges
    hull() {
        translate([width * 0.05, depth * 0.05, -6.5])
            sphere(r = 1.5);
        translate([width * -0.08, depth * -0.02, -7.0])
            sphere(r = 0.5);
    }

    hull() {
        translate([width * 0.9, depth * 0.15, -6.5])
            sphere(r = 1.2);
        translate([width * 1.05, depth * 0.1, -7.0])
            sphere(r = 0.35);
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
