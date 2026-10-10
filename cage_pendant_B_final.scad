// Cage Pendant B_005 - Agent B: Final polished organic drip/melt blob
// Final refinements:
// - Rounded finger tip endings (no ultra-thin whiskers)
// - Better blending between all sections
// - More pronounced central dome
// - Added secondary small organic lobes along edges
// - All transitions smooth and natural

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
    pz = -3.5;

    // =============================================
    // DRIP STREAMS from cage bottom
    // =============================================

    // Main drip - center, thickest stream with natural widening
    hull() {
        translate([cx, cy, 0.5]) sphere(r = 0.85);
        translate([cx - 0.15, cy + 0.1, -0.2]) sphere(r = 1.05);
    }
    hull() {
        translate([cx - 0.15, cy + 0.1, -0.2]) sphere(r = 1.05);
        translate([cx - 0.35, cy + 0.25, -1.3]) sphere(r = 1.45);
    }
    hull() {
        translate([cx - 0.35, cy + 0.25, -1.3]) sphere(r = 1.45);
        translate([cx - 0.3, cy + 0.2, -2.4])
            scale([1.6, 1.3, 1.0]) sphere(r = 1.3);
    }

    // Left drip stream
    hull() {
        translate([width * 0.24, depth * 0.38, 0.4]) sphere(r = 0.42);
        translate([width * 0.22, depth * 0.40, -0.4]) sphere(r = 0.52);
    }
    hull() {
        translate([width * 0.22, depth * 0.40, -0.4]) sphere(r = 0.52);
        translate([width * 0.20, depth * 0.42, -1.6]) sphere(r = 0.78);
    }
    hull() {
        translate([width * 0.20, depth * 0.42, -1.6]) sphere(r = 0.78);
        translate([width * 0.19, depth * 0.44, pz + 0.5]) sphere(r = 1.15);
    }

    // Right drip stream
    hull() {
        translate([width * 0.7, depth * 0.55, 0.4]) sphere(r = 0.38);
        translate([width * 0.68, depth * 0.52, -0.6]) sphere(r = 0.5);
    }
    hull() {
        translate([width * 0.68, depth * 0.52, -0.6]) sphere(r = 0.5);
        translate([width * 0.65, depth * 0.49, -1.8]) sphere(r = 0.82);
    }
    hull() {
        translate([width * 0.65, depth * 0.49, -1.8]) sphere(r = 0.82);
        translate([width * 0.63, depth * 0.47, pz + 0.4]) sphere(r = 1.25);
    }

    // Far-right thin drip
    hull() {
        translate([width * 0.84, depth * 0.32, 0.3]) sphere(r = 0.28);
        translate([width * 0.81, depth * 0.35, -0.8]) sphere(r = 0.4);
    }
    hull() {
        translate([width * 0.81, depth * 0.35, -0.8]) sphere(r = 0.4);
        translate([width * 0.78, depth * 0.37, pz + 0.6]) sphere(r = 0.7);
    }

    // =============================================
    // MAIN PUDDLE BODY - thick wide organic pool
    // =============================================

    // Core mass - wide flat ellipsoid
    hull() {
        flat_blob([cx, cy, pz], 7.2, 3.3, 0.88);
        flat_blob([cx + 1.5, cy + 0.2, pz - 0.05], 5.2, 2.8, 0.8);
    }

    // Raised center dome - prominent pool center
    flat_blob([cx + 0.3, cy + 0.1, pz + 0.55], 4.0, 2.3, 1.0);

    // Second raised area - slightly off center for organic asymmetry
    flat_blob([cx - 2.5, cy + 0.4, pz + 0.4], 2.5, 1.5, 0.75);

    // Left puddle body
    hull() {
        flat_blob([cx - 1.5, cy - 0.1, pz + 0.1], 3.5, 2.2, 0.82);
        flat_blob([cx - 5.5, cy - 0.2, pz - 0.1], 3.0, 2.0, 0.62);
    }

    // Right puddle body
    hull() {
        flat_blob([cx + 2.5, cy + 0.1, pz + 0.05], 3.2, 2.2, 0.78);
        flat_blob([cx + 6.5, cy - 0.2, pz - 0.15], 2.5, 1.8, 0.58);
    }

    // Back body extension
    hull() {
        flat_blob([cx - 0.5, cy + 1.5, pz], 3.5, 1.5, 0.65);
        flat_blob([cx + 1, cy + 2.2, pz - 0.15], 2.5, 1.0, 0.52);
    }

    // Front body extension
    hull() {
        flat_blob([cx + 0.5, cy - 1.2, pz - 0.05], 3.5, 1.2, 0.6);
        flat_blob([cx - 1, cy - 1.8, pz - 0.2], 2.8, 0.9, 0.48);
    }

    // Surface lumps for organic irregularity
    flat_blob([cx - 2.0, cy + 0.6, pz + 0.55], 2.0, 1.3, 0.62);
    flat_blob([cx + 3.0, cy - 0.3, pz + 0.42], 1.7, 1.1, 0.55);
    flat_blob([cx - 0.3, cy - 0.5, pz + 0.38], 2.0, 1.0, 0.52);
    flat_blob([cx + 1.0, cy + 1.0, pz + 0.45], 1.5, 0.9, 0.5);

    // =============================================
    // FINGER EXTENSIONS - 5 organic fingers with smooth endings
    // =============================================

    // FINGER 1: LEFT - extends far left-forward
    hull() {
        flat_blob([cx - 6, cy - 0.3, pz - 0.1], 3.0, 1.8, 0.55);
        flat_blob([width * 0.05, depth * 0.22, pz - 0.32], 2.5, 1.5, 0.42);
    }
    hull() {
        flat_blob([width * 0.05, depth * 0.22, pz - 0.32], 2.5, 1.5, 0.42);
        flat_blob([width * -0.06, depth * 0.12, pz - 0.55], 1.8, 1.1, 0.3);
    }
    hull() {
        flat_blob([width * -0.06, depth * 0.12, pz - 0.55], 1.8, 1.1, 0.3);
        flat_blob([width * -0.14, depth * 0.03, pz - 0.72], 1.0, 0.65, 0.18);
    }
    // Rounded ending (no ultra-thin whisker)
    hull() {
        flat_blob([width * -0.14, depth * 0.03, pz - 0.72], 1.0, 0.65, 0.18);
        translate([width * -0.19, depth * -0.02, pz - 0.82])
            scale([0.5, 0.35, 0.12]) sphere(r = 1);
    }

    // FINGER 2: RIGHT - extends far right, curving slightly forward
    hull() {
        flat_blob([cx + 7, cy - 0.3, pz - 0.15], 2.8, 1.6, 0.52);
        flat_blob([width * 0.95, depth * 0.25, pz - 0.38], 2.2, 1.3, 0.4);
    }
    hull() {
        flat_blob([width * 0.95, depth * 0.25, pz - 0.38], 2.2, 1.3, 0.4);
        flat_blob([width * 1.06, depth * 0.17, pz - 0.6], 1.5, 0.95, 0.26);
    }
    hull() {
        flat_blob([width * 1.06, depth * 0.17, pz - 0.6], 1.5, 0.95, 0.26);
        flat_blob([width * 1.14, depth * 0.1, pz - 0.76], 0.8, 0.55, 0.16);
    }
    // Rounded ending
    hull() {
        flat_blob([width * 1.14, depth * 0.1, pz - 0.76], 0.8, 0.55, 0.16);
        translate([width * 1.19, depth * 0.06, pz - 0.85])
            scale([0.4, 0.3, 0.1]) sphere(r = 1);
    }

    // FINGER 3: BACK-LEFT - extends backward, curving left
    hull() {
        flat_blob([cx - 2.5, cy + 2.2, pz - 0.15], 2.5, 1.3, 0.48);
        flat_blob([width * 0.12, depth * 0.95, pz - 0.38], 2.0, 1.1, 0.34);
    }
    hull() {
        flat_blob([width * 0.12, depth * 0.95, pz - 0.38], 2.0, 1.1, 0.34);
        flat_blob([width * 0.04, depth * 1.1, pz - 0.58], 1.3, 0.8, 0.22);
    }
    hull() {
        flat_blob([width * 0.04, depth * 1.1, pz - 0.58], 1.3, 0.8, 0.22);
        flat_blob([width * -0.02, depth * 1.22, pz - 0.72], 0.7, 0.45, 0.14);
    }
    // Rounded ending
    hull() {
        flat_blob([width * -0.02, depth * 1.22, pz - 0.72], 0.7, 0.45, 0.14);
        translate([width * -0.05, depth * 1.28, pz - 0.8])
            scale([0.35, 0.25, 0.1]) sphere(r = 1);
    }

    // FINGER 4: BACK-RIGHT - extends backward-right
    hull() {
        flat_blob([cx + 4.5, cy + 1.8, pz - 0.15], 2.3, 1.2, 0.44);
        flat_blob([width * 0.88, depth * 0.82, pz - 0.38], 1.8, 1.0, 0.32);
    }
    hull() {
        flat_blob([width * 0.88, depth * 0.82, pz - 0.38], 1.8, 1.0, 0.32);
        flat_blob([width * 0.96, depth * 0.96, pz - 0.58], 1.2, 0.75, 0.22);
    }
    hull() {
        flat_blob([width * 0.96, depth * 0.96, pz - 0.58], 1.2, 0.75, 0.22);
        flat_blob([width * 1.02, depth * 1.06, pz - 0.72], 0.65, 0.42, 0.14);
    }
    // Rounded ending
    hull() {
        flat_blob([width * 1.02, depth * 1.06, pz - 0.72], 0.65, 0.42, 0.14);
        translate([width * 1.05, depth * 1.12, pz - 0.8])
            scale([0.35, 0.25, 0.1]) sphere(r = 1);
    }

    // FINGER 5: FRONT-LEFT - shorter stubby finger
    hull() {
        flat_blob([cx - 3, cy - 1.5, pz - 0.15], 2.2, 1.0, 0.44);
        flat_blob([width * 0.15, depth * -0.12, pz - 0.4], 1.6, 0.85, 0.3);
    }
    hull() {
        flat_blob([width * 0.15, depth * -0.12, pz - 0.4], 1.6, 0.85, 0.3);
        flat_blob([width * 0.08, depth * -0.25, pz - 0.58], 0.9, 0.55, 0.18);
    }
    // Rounded ending
    hull() {
        flat_blob([width * 0.08, depth * -0.25, pz - 0.58], 0.9, 0.55, 0.18);
        translate([width * 0.05, depth * -0.32, pz - 0.68])
            scale([0.45, 0.3, 0.12]) sphere(r = 1);
    }

    // =============================================
    // SMALL SECONDARY LOBES along puddle edges
    // =============================================

    // Left edge secondary lobe
    hull() {
        flat_blob([cx - 7, cy + 0.5, pz - 0.2], 1.6, 1.1, 0.38);
        flat_blob([cx - 8.8, cy + 0.3, pz - 0.38], 0.9, 0.65, 0.22);
    }

    // Right edge secondary lobe
    hull() {
        flat_blob([cx + 7.5, cy + 0.4, pz - 0.2], 1.4, 1.0, 0.35);
        flat_blob([cx + 9.2, cy + 0.15, pz - 0.38], 0.8, 0.55, 0.2);
    }

    // Front secondary lobe
    hull() {
        flat_blob([cx + 2, cy - 2.0, pz - 0.25], 1.4, 0.75, 0.3);
        flat_blob([cx + 2.5, cy - 2.7, pz - 0.42], 0.8, 0.45, 0.16);
    }

    // Between left finger and back-left finger - subtle connector/lobe
    hull() {
        flat_blob([width * -0.02, depth * 0.4, pz - 0.4], 1.3, 0.8, 0.25);
        flat_blob([width * -0.06, depth * 0.55, pz - 0.55], 0.8, 0.55, 0.18);
    }

    // Small nub between right and back-right fingers
    hull() {
        flat_blob([width * 0.98, depth * 0.55, pz - 0.35], 1.1, 0.75, 0.25);
        flat_blob([width * 1.04, depth * 0.65, pz - 0.5], 0.65, 0.45, 0.16);
    }
}

union() {
    cage();
    hanging_loop();
    ribbon_helix();
    accent_cube();
    drip_blob();
}
