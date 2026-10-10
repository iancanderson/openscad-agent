// Cage Pendant B_001 - Agent B: Organic drip/melt blob redesign
// Focus: More realistic molten metal puddle with asymmetric finger-like extensions,
// thin drip streams, and smooth flowing edges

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

ribbon_rw = 1.5;
ribbon_rt = 0.7;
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
    amp_x = width / 2 + 2.5;
    amp_y = depth / 2 + 2.5;

    for (i = [0 : ribbon_steps - 1]) {
        t0 = i / ribbon_steps;
        t1 = (i + 1) / ribbon_steps;

        z0 = height * 0.94 * (1 - t0) + height * 0.03;
        z1 = height * 0.94 * (1 - t1) + height * 0.03;

        angle0 = t0 * ribbon_turns * 360;
        angle1 = t1 * ribbon_turns * 360;

        wave_blend0 = smoothstep(0.75, 0.95, t0);
        wave_blend1 = smoothstep(0.75, 0.95, t1);

        wave_x0 = wave_blend0 * sin((t0 - 0.75) / 0.25 * 540) * 3;
        wave_x1 = wave_blend1 * sin((t1 - 0.75) / 0.25 * 540) * 3;

        spread0 = 1 + wave_blend0 * 0.25;
        spread1 = 1 + wave_blend1 * 0.25;

        x0 = cx + amp_x * spread0 * sin(angle0) + wave_x0;
        y0 = cy + amp_y * spread0 * cos(angle0);
        x1 = cx + amp_x * spread1 * sin(angle1) + wave_x1;
        y1 = cy + amp_y * spread1 * cos(angle1);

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

// Helper: flat blob element - a pancake-like ellipsoid
module flat_blob(pos, rx, ry, rz) {
    translate(pos)
        scale([rx, ry, rz])
            sphere(r = 1);
}

// Organic drip blob - molten metal pooling beneath cage
module drip_blob() {
    cx = width * 0.48;  // slightly off-center for asymmetry
    cy = depth * 0.5;
    pz = -3.2;          // puddle center z

    // === DRIP STREAMS from cage bottom ===
    // Main central drip - thickest
    hull() {
        translate([cx, cy, 0.5]) sphere(r = 0.9);
        translate([cx - 0.5, cy, -1.0]) sphere(r = 1.2);
        translate([cx - 0.3, cy + 0.2, -2.2]) sphere(r = 1.8);
    }

    // Secondary drip - left side, thinner
    hull() {
        translate([width * 0.25, depth * 0.4, 0.3]) sphere(r = 0.5);
        translate([width * 0.24, depth * 0.42, -0.8]) sphere(r = 0.6);
    }
    hull() {
        translate([width * 0.24, depth * 0.42, -0.8]) sphere(r = 0.6);
        translate([width * 0.22, depth * 0.45, -2.0]) sphere(r = 1.0);
    }

    // Third drip - right side, very thin
    hull() {
        translate([width * 0.68, depth * 0.55, 0.3]) sphere(r = 0.4);
        translate([width * 0.66, depth * 0.52, -1.2]) sphere(r = 0.5);
    }
    hull() {
        translate([width * 0.66, depth * 0.52, -1.2]) sphere(r = 0.5);
        translate([width * 0.62, depth * 0.48, -2.5]) sphere(r = 1.1);
    }

    // Fourth drip - far right, whisker-thin
    hull() {
        translate([width * 0.82, depth * 0.35, 0.2]) sphere(r = 0.3);
        translate([width * 0.78, depth * 0.38, -1.8]) sphere(r = 0.55);
    }

    // === MAIN PUDDLE - built from overlapping hulled flat ellipsoids ===

    // Core puddle mass - large flat central blob
    hull() {
        flat_blob([cx, cy, pz], 6.0, 2.8, 0.55);
        flat_blob([cx - 2, cy + 0.5, pz - 0.3], 3.5, 2.0, 0.45);
    }

    // Left lobe - shifted forward and left
    hull() {
        flat_blob([cx - 3, cy, pz], 3.0, 2.2, 0.5);
        flat_blob([width * 0.05, depth * 0.2, pz - 0.4], 2.5, 1.5, 0.35);
    }

    // Left-front finger extension
    hull() {
        flat_blob([width * 0.05, depth * 0.2, pz - 0.4], 2.5, 1.5, 0.35);
        flat_blob([width * -0.08, depth * 0.05, pz - 0.7], 1.2, 0.8, 0.22);
    }
    // Trailing tip
    hull() {
        translate([width * -0.08, depth * 0.05, pz - 0.7])
            scale([1.2, 0.8, 0.22]) sphere(r = 1);
        translate([width * -0.15, depth * -0.02, pz - 0.9]) sphere(r = 0.25);
    }

    // Right lobe - spreading rightward
    hull() {
        flat_blob([cx + 3, cy - 0.3, pz], 2.5, 1.8, 0.48);
        flat_blob([width * 0.88, depth * 0.25, pz - 0.5], 2.2, 1.3, 0.3);
    }

    // Right finger extension
    hull() {
        flat_blob([width * 0.88, depth * 0.25, pz - 0.5], 2.2, 1.3, 0.3);
        flat_blob([width * 1.05, depth * 0.15, pz - 0.8], 1.0, 0.7, 0.2);
    }
    // Right trailing tip
    hull() {
        translate([width * 1.05, depth * 0.15, pz - 0.8])
            scale([1.0, 0.7, 0.2]) sphere(r = 1);
        translate([width * 1.12, depth * 0.08, pz - 1.0]) sphere(r = 0.2);
    }

    // Back lobe - spreading backward
    hull() {
        flat_blob([cx - 1, cy + 1.5, pz], 3.0, 1.5, 0.45);
        flat_blob([width * 0.25, depth * 0.95, pz - 0.4], 2.0, 1.2, 0.3);
    }

    // Back finger
    hull() {
        flat_blob([width * 0.25, depth * 0.95, pz - 0.4], 2.0, 1.2, 0.3);
        flat_blob([width * 0.15, depth * 1.15, pz - 0.7], 1.0, 0.7, 0.2);
    }
    // Back trailing tip
    hull() {
        translate([width * 0.15, depth * 1.15, pz - 0.7])
            scale([1.0, 0.7, 0.2]) sphere(r = 1);
        translate([width * 0.1, depth * 1.25, pz - 0.9]) sphere(r = 0.2);
    }

    // Front-right secondary finger
    hull() {
        flat_blob([cx + 4, cy - 0.5, pz - 0.2], 2.0, 1.2, 0.38);
        flat_blob([width * 0.95, depth * 0.55, pz - 0.6], 1.5, 1.0, 0.25);
    }
    hull() {
        translate([width * 0.95, depth * 0.55, pz - 0.6])
            scale([1.5, 1.0, 0.25]) sphere(r = 1);
        translate([width * 1.05, depth * 0.65, pz - 0.85]) sphere(r = 0.22);
    }

    // Small secondary blob between main and left (fill gap)
    hull() {
        flat_blob([width * 0.2, depth * 0.35, pz - 0.1], 2.0, 1.5, 0.45);
        flat_blob([width * 0.12, depth * 0.25, pz - 0.3], 1.8, 1.2, 0.38);
    }

    // Subtle raised bump near center (thickness variation)
    translate([cx + 1, cy - 0.3, pz + 0.3])
        scale([2.5, 1.8, 0.7])
            sphere(r = 1);
}

union() {
    cage();
    hanging_loop();
    ribbon_helix();
    accent_cube();
    drip_blob();
}
