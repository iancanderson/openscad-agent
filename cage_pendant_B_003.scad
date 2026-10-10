// Cage Pendant B_003 - Agent B: Refined organic drip/melt blob
// Changes from B_002:
// - Larger, more prominent puddle that spreads wider than the cage
// - Thicker finger extensions with better taper
// - More organic lumpy central mass
// - Better drip stream visibility and natural flow
// - Added more fingers for 5-6 total (like real splat)
// - Smoother transitions throughout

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

// Helper: flat pancake blob
module flat_blob(pos, rx, ry, rz) {
    translate(pos)
        scale([rx, ry, rz])
            sphere(r = 1);
}

// Organic drip blob - molten metal pooling beneath cage
module drip_blob() {
    cx = width * 0.47;
    cy = depth * 0.48;
    pz = -3.5;  // puddle z center - slightly lower for more drop

    // ========================================
    // DRIP STREAMS from cage bottom
    // ========================================

    // Main drip - center, thickest stream
    // Starts at cage bottom bar, thickens as it descends
    hull() {
        translate([cx, cy, 0.5]) sphere(r = 0.8);
        translate([cx - 0.2, cy + 0.1, -0.3]) sphere(r = 1.1);
    }
    hull() {
        translate([cx - 0.2, cy + 0.1, -0.3]) sphere(r = 1.1);
        translate([cx - 0.4, cy + 0.3, -1.5]) sphere(r = 1.5);
    }
    hull() {
        translate([cx - 0.4, cy + 0.3, -1.5]) sphere(r = 1.5);
        translate([cx - 0.3, cy + 0.2, -2.5])
            scale([1.8, 1.4, 1.0]) sphere(r = 1.3);
    }

    // Left drip stream
    hull() {
        translate([width * 0.24, depth * 0.35, 0.4]) sphere(r = 0.45);
        translate([width * 0.22, depth * 0.40, -0.5]) sphere(r = 0.55);
    }
    hull() {
        translate([width * 0.22, depth * 0.40, -0.5]) sphere(r = 0.55);
        translate([width * 0.20, depth * 0.43, -1.8]) sphere(r = 0.8);
    }
    hull() {
        translate([width * 0.20, depth * 0.43, -1.8]) sphere(r = 0.8);
        translate([width * 0.19, depth * 0.45, pz + 0.5]) sphere(r = 1.2);
    }

    // Right drip stream
    hull() {
        translate([width * 0.7, depth * 0.55, 0.4]) sphere(r = 0.35);
        translate([width * 0.68, depth * 0.52, -0.7]) sphere(r = 0.5);
    }
    hull() {
        translate([width * 0.68, depth * 0.52, -0.7]) sphere(r = 0.5);
        translate([width * 0.65, depth * 0.48, -2.0]) sphere(r = 0.85);
    }
    hull() {
        translate([width * 0.65, depth * 0.48, -2.0]) sphere(r = 0.85);
        translate([width * 0.63, depth * 0.46, pz + 0.4]) sphere(r = 1.3);
    }

    // Far-right thin drip
    hull() {
        translate([width * 0.85, depth * 0.3, 0.3]) sphere(r = 0.25);
        translate([width * 0.82, depth * 0.34, -1.0]) sphere(r = 0.4);
    }
    hull() {
        translate([width * 0.82, depth * 0.34, -1.0]) sphere(r = 0.4);
        translate([width * 0.78, depth * 0.37, pz + 0.6]) sphere(r = 0.7);
    }

    // ========================================
    // MAIN PUDDLE BODY - thick organic pool
    // ========================================

    // Core mass - large flat ellipsoid, the main pool
    hull() {
        flat_blob([cx, cy, pz], 6.5, 3.0, 0.85);
        flat_blob([cx + 2, cy + 0.3, pz - 0.1], 4.5, 2.5, 0.75);
    }

    // Raised center dome - where drips pool
    flat_blob([cx, cy + 0.2, pz + 0.5], 3.5, 2.0, 0.9);

    // Left-center thickening
    hull() {
        flat_blob([cx - 2, cy, pz + 0.1], 3.0, 2.0, 0.8);
        flat_blob([cx - 5, cy - 0.2, pz - 0.15], 2.5, 1.8, 0.6);
    }

    // Right-center thickening
    hull() {
        flat_blob([cx + 3, cy, pz + 0.05], 3.0, 2.0, 0.75);
        flat_blob([cx + 6, cy - 0.3, pz - 0.2], 2.2, 1.6, 0.55);
    }

    // Organic lumps on surface
    flat_blob([cx - 1.5, cy + 0.8, pz + 0.5], 2.0, 1.3, 0.65);
    flat_blob([cx + 2.5, cy - 0.4, pz + 0.4], 1.8, 1.2, 0.55);
    flat_blob([cx - 0.5, cy - 0.6, pz + 0.35], 2.2, 1.0, 0.5);

    // ========================================
    // FINGER EXTENSIONS - 6 organic fingers spreading outward
    // ========================================

    // FINGER 1: LEFT - extends far left, curving slightly forward
    hull() {
        flat_blob([cx - 6, cy - 0.3, pz - 0.15], 2.5, 1.6, 0.55);
        flat_blob([width * 0.02, depth * 0.2, pz - 0.4], 2.2, 1.4, 0.4);
    }
    hull() {
        flat_blob([width * 0.02, depth * 0.2, pz - 0.4], 2.2, 1.4, 0.4);
        flat_blob([width * -0.1, depth * 0.08, pz - 0.65], 1.4, 0.9, 0.25);
    }
    // Tapered tip
    hull() {
        translate([width * -0.1, depth * 0.08, pz - 0.65])
            scale([1.4, 0.9, 0.25]) sphere(r = 1);
        translate([width * -0.18, depth * -0.03, pz - 0.9]) sphere(r = 0.25);
    }
    hull() {
        translate([width * -0.18, depth * -0.03, pz - 0.9]) sphere(r = 0.25);
        translate([width * -0.22, depth * -0.08, pz - 1.0]) sphere(r = 0.1);
    }

    // FINGER 2: RIGHT - extends far right
    hull() {
        flat_blob([cx + 7, cy - 0.2, pz - 0.2], 2.2, 1.5, 0.5);
        flat_blob([width * 0.95, depth * 0.28, pz - 0.45], 2.0, 1.2, 0.35);
    }
    hull() {
        flat_blob([width * 0.95, depth * 0.28, pz - 0.45], 2.0, 1.2, 0.35);
        flat_blob([width * 1.08, depth * 0.18, pz - 0.7], 1.2, 0.8, 0.22);
    }
    // Tip
    hull() {
        translate([width * 1.08, depth * 0.18, pz - 0.7])
            scale([1.2, 0.8, 0.22]) sphere(r = 1);
        translate([width * 1.16, depth * 0.1, pz - 0.9]) sphere(r = 0.2);
    }
    hull() {
        translate([width * 1.16, depth * 0.1, pz - 0.9]) sphere(r = 0.2);
        translate([width * 1.2, depth * 0.06, pz - 1.0]) sphere(r = 0.08);
    }

    // FINGER 3: BACK-LEFT - extends backward-left
    hull() {
        flat_blob([cx - 3, cy + 1.8, pz - 0.15], 2.5, 1.3, 0.45);
        flat_blob([width * 0.1, depth * 0.95, pz - 0.45], 1.8, 1.0, 0.3);
    }
    hull() {
        flat_blob([width * 0.1, depth * 0.95, pz - 0.45], 1.8, 1.0, 0.3);
        flat_blob([width * 0.02, depth * 1.15, pz - 0.7], 1.1, 0.7, 0.2);
    }
    hull() {
        translate([width * 0.02, depth * 1.15, pz - 0.7])
            scale([1.1, 0.7, 0.2]) sphere(r = 1);
        translate([width * -0.04, depth * 1.28, pz - 0.9]) sphere(r = 0.18);
    }

    // FINGER 4: BACK-RIGHT - extends backward-right
    hull() {
        flat_blob([cx + 4, cy + 1.5, pz - 0.15], 2.2, 1.2, 0.42);
        flat_blob([width * 0.85, depth * 0.85, pz - 0.45], 1.6, 1.0, 0.28);
    }
    hull() {
        flat_blob([width * 0.85, depth * 0.85, pz - 0.45], 1.6, 1.0, 0.28);
        flat_blob([width * 0.95, depth * 1.0, pz - 0.7], 1.0, 0.65, 0.18);
    }
    hull() {
        translate([width * 0.95, depth * 1.0, pz - 0.7])
            scale([1.0, 0.65, 0.18]) sphere(r = 1);
        translate([width * 1.02, depth * 1.1, pz - 0.9]) sphere(r = 0.15);
    }

    // FINGER 5: FRONT-CENTER - a shorter stubby extension forward
    hull() {
        flat_blob([cx + 1, cy - 1.5, pz - 0.2], 2.5, 1.0, 0.4);
        flat_blob([width * 0.55, depth * -0.2, pz - 0.5], 1.5, 0.8, 0.25);
    }
    hull() {
        translate([width * 0.55, depth * -0.2, pz - 0.5])
            scale([1.5, 0.8, 0.25]) sphere(r = 1);
        translate([width * 0.58, depth * -0.35, pz - 0.75]) sphere(r = 0.2);
    }

    // FINGER 6: FAR-LEFT-BACK - small subtle extension
    hull() {
        flat_blob([cx - 4, cy + 1.0, pz - 0.2], 1.8, 1.2, 0.38);
        flat_blob([width * -0.05, depth * 0.7, pz - 0.55], 1.2, 0.8, 0.22);
    }
    hull() {
        translate([width * -0.05, depth * 0.7, pz - 0.55])
            scale([1.2, 0.8, 0.22]) sphere(r = 1);
        translate([width * -0.12, depth * 0.78, pz - 0.75]) sphere(r = 0.15);
    }
}

union() {
    cage();
    hanging_loop();
    ribbon_helix();
    accent_cube();
    drip_blob();
}
