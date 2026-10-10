// Cage Pendant B_002 - Agent B: Improved organic drip/melt blob
// Changes from B_001:
// - Thicker puddle center with more 3D body
// - More organic curving finger extensions (not straight)
// - Better drip streams with visible teardrop shapes
// - More intermediate lumps for organic feel
// - Smoother edge transitions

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
    cy = depth * 0.5;
    pz = -3.0;  // puddle z center

    // ========================================
    // DRIP STREAMS from cage bottom bars
    // ========================================

    // Main drip - center, widest stream with teardrop widening
    hull() {
        translate([cx, cy, 0.8]) sphere(r = 0.7);
        translate([cx - 0.3, cy, 0]) sphere(r = 1.0);
    }
    hull() {
        translate([cx - 0.3, cy, 0]) sphere(r = 1.0);
        translate([cx - 0.5, cy + 0.3, -1.5]) sphere(r = 1.6);
    }
    hull() {
        translate([cx - 0.5, cy + 0.3, -1.5]) sphere(r = 1.6);
        translate([cx - 0.3, cy + 0.2, pz + 0.5])
            scale([1.5, 1.3, 0.8]) sphere(r = 1.5);
    }

    // Left drip - thin wiggly stream
    hull() {
        translate([width * 0.22, depth * 0.35, 0.5]) sphere(r = 0.4);
        translate([width * 0.20, depth * 0.40, -0.5]) sphere(r = 0.55);
    }
    hull() {
        translate([width * 0.20, depth * 0.40, -0.5]) sphere(r = 0.55);
        translate([width * 0.18, depth * 0.43, -1.5]) sphere(r = 0.7);
    }
    hull() {
        translate([width * 0.18, depth * 0.43, -1.5]) sphere(r = 0.7);
        translate([width * 0.17, depth * 0.45, pz + 0.3]) sphere(r = 1.1);
    }

    // Right drip - very thin
    hull() {
        translate([width * 0.72, depth * 0.6, 0.5]) sphere(r = 0.35);
        translate([width * 0.70, depth * 0.55, -0.8]) sphere(r = 0.45);
    }
    hull() {
        translate([width * 0.70, depth * 0.55, -0.8]) sphere(r = 0.45);
        translate([width * 0.68, depth * 0.50, pz + 0.5]) sphere(r = 0.9);
    }

    // Far-right whisker drip
    hull() {
        translate([width * 0.85, depth * 0.3, 0.3]) sphere(r = 0.25);
        translate([width * 0.82, depth * 0.33, -1.0]) sphere(r = 0.35);
    }
    hull() {
        translate([width * 0.82, depth * 0.33, -1.0]) sphere(r = 0.35);
        translate([width * 0.78, depth * 0.35, pz + 0.4]) sphere(r = 0.65);
    }

    // ========================================
    // MAIN PUDDLE - thick organic pool
    // ========================================

    // Central mass - the thickest, most voluminous part
    // Using multiple overlapping blobs for organic lumpiness
    hull() {
        flat_blob([cx, cy, pz], 5.5, 2.5, 0.75);
        flat_blob([cx + 1.5, cy - 0.3, pz - 0.15], 4.0, 2.0, 0.65);
    }

    // Secondary center lump - slight raised area
    flat_blob([cx + 2, cy + 0.5, pz + 0.25], 3.0, 1.8, 0.8);

    // Forward-center thickening
    hull() {
        flat_blob([cx - 1, cy - 0.5, pz], 3.5, 1.8, 0.7);
        flat_blob([cx - 4, cy - 0.3, pz - 0.2], 2.5, 1.6, 0.55);
    }

    // ========================================
    // FINGER EXTENSIONS - organic irregular spread
    // ========================================

    // LEFT FINGER - curves forward-left with organic bend
    // Segment 1: from puddle body outward
    hull() {
        flat_blob([cx - 5, cy - 0.2, pz - 0.15], 2.5, 1.5, 0.5);
        flat_blob([width * 0.08, depth * 0.25, pz - 0.35], 2.0, 1.3, 0.38);
    }
    // Segment 2: curving extension
    hull() {
        flat_blob([width * 0.08, depth * 0.25, pz - 0.35], 2.0, 1.3, 0.38);
        flat_blob([width * -0.04, depth * 0.12, pz - 0.6], 1.3, 0.9, 0.25);
    }
    // Thin trailing tip
    hull() {
        translate([width * -0.04, depth * 0.12, pz - 0.6])
            scale([1.3, 0.9, 0.25]) sphere(r = 1);
        translate([width * -0.12, depth * 0.02, pz - 0.85]) sphere(r = 0.3);
    }
    // Ultra-thin whisker
    hull() {
        translate([width * -0.12, depth * 0.02, pz - 0.85]) sphere(r = 0.3);
        translate([width * -0.17, depth * -0.04, pz - 0.95]) sphere(r = 0.12);
    }

    // RIGHT FINGER - curves backward-right
    hull() {
        flat_blob([cx + 5, cy - 0.2, pz - 0.1], 2.5, 1.4, 0.5);
        flat_blob([width * 0.9, depth * 0.3, pz - 0.4], 2.0, 1.2, 0.35);
    }
    hull() {
        flat_blob([width * 0.9, depth * 0.3, pz - 0.4], 2.0, 1.2, 0.35);
        flat_blob([width * 1.02, depth * 0.22, pz - 0.65], 1.2, 0.8, 0.22);
    }
    // Trailing tip
    hull() {
        translate([width * 1.02, depth * 0.22, pz - 0.65])
            scale([1.2, 0.8, 0.22]) sphere(r = 1);
        translate([width * 1.1, depth * 0.15, pz - 0.85]) sphere(r = 0.2);
    }

    // BACK FINGER - extends backward from center
    hull() {
        flat_blob([cx - 2, cy + 1.5, pz - 0.1], 2.8, 1.3, 0.45);
        flat_blob([width * 0.22, depth * 0.92, pz - 0.4], 1.8, 1.0, 0.3);
    }
    hull() {
        flat_blob([width * 0.22, depth * 0.92, pz - 0.4], 1.8, 1.0, 0.3);
        flat_blob([width * 0.15, depth * 1.1, pz - 0.65], 1.1, 0.7, 0.2);
    }
    // Trailing tip
    hull() {
        translate([width * 0.15, depth * 1.1, pz - 0.65])
            scale([1.1, 0.7, 0.2]) sphere(r = 1);
        translate([width * 0.1, depth * 1.22, pz - 0.85]) sphere(r = 0.2);
    }

    // FRONT-RIGHT FINGER - between right and front
    hull() {
        flat_blob([cx + 4, cy + 0.8, pz - 0.15], 2.0, 1.3, 0.42);
        flat_blob([width * 0.92, depth * 0.65, pz - 0.5], 1.5, 1.0, 0.28);
    }
    hull() {
        flat_blob([width * 0.92, depth * 0.65, pz - 0.5], 1.5, 1.0, 0.28);
        flat_blob([width * 1.0, depth * 0.78, pz - 0.7], 0.9, 0.6, 0.18);
    }
    // Tip
    hull() {
        translate([width * 1.0, depth * 0.78, pz - 0.7])
            scale([0.9, 0.6, 0.18]) sphere(r = 1);
        translate([width * 1.06, depth * 0.88, pz - 0.9]) sphere(r = 0.15);
    }

    // SMALL LEFT-BACK FINGER - subtle extension
    hull() {
        flat_blob([cx - 3, cy + 1.2, pz - 0.2], 1.8, 1.1, 0.38);
        flat_blob([width * 0.02, depth * 0.75, pz - 0.55], 1.2, 0.8, 0.22);
    }
    hull() {
        translate([width * 0.02, depth * 0.75, pz - 0.55])
            scale([1.2, 0.8, 0.22]) sphere(r = 1);
        translate([width * -0.06, depth * 0.82, pz - 0.75]) sphere(r = 0.2);
    }

    // ========================================
    // ORGANIC LUMPS & BUMPS on puddle surface
    // ========================================

    // Raised bump near center-left
    flat_blob([cx - 2, cy - 0.3, pz + 0.45], 2.0, 1.3, 0.6);

    // Small bump center-right
    flat_blob([cx + 3, cy + 0.2, pz + 0.35], 1.5, 1.0, 0.5);

    // Very subtle ripple bump
    flat_blob([cx + 0.5, cy + 0.8, pz + 0.3], 1.8, 1.1, 0.4);
}

union() {
    cage();
    hanging_loop();
    ribbon_helix();
    accent_cube();
    drip_blob();
}
