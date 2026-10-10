// Cage Pendant v011 — Single-layer flat grid + bold ribbon + organic blob
// Combines v010 single-layer structure with D_final's bold ribbon and blob
// Key: grid is one flat plane, ribbon wraps around it in 3D, blob is dramatic

$fn = 48;

// ── Parameters ──────────────────────────────────────────────
bar_r    = 0.65;
width    = 25;
height   = 40;

cols     = 5;
rows     = 8;

loop_R   = 2.5;
loop_r   = 0.7;

// Bold ribbon — dominant decorative element
ribbon_rw = 2.3;       // cross-section width (tangential)
ribbon_rt = 1.0;       // cross-section thickness (radial)
ribbon_steps = 400;
ribbon_turns = 1.5;

// Flat cube accent
cube_w     = 4.5;
cube_h     = 2.0;       // short/flat
cube_d     = 2.5;
cube_round = 0.4;

function smoothstep(edge0, edge1, x) =
    let(t = min(1, max(0, (x - edge0) / (edge1 - edge0))))
    t * t * (3 - 2 * t);

// ── Modules ─────────────────────────────────────────────────

module bar(p1, p2) {
    hull() {
        translate(p1) sphere(r = bar_r);
        translate(p2) sphere(r = bar_r);
    }
}

// SINGLE LAYER flat grid at y=0
module cage() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);

    for (i = [0 : cols - 1])
        bar([i * dx, 0, 0], [i * dx, 0, height]);

    for (j = [0 : rows - 1])
        bar([0, 0, j * dz], [width, 0, j * dz]);
}

module hanging_loop() {
    translate([width / 2, 0, height + loop_R + 1.2])
    rotate_extrude(angle = 360)
        translate([loop_R, 0, 0])
            circle(r = loop_r);

    // Wider triangular connector
    hull() {
        translate([width / 2 - 1.0, 0, height]) sphere(r = 0.8);
        translate([width / 2 + 1.0, 0, height]) sphere(r = 0.8);
        translate([width / 2, 0, height + 1.5]) sphere(r = 0.7);
    }
}

// Bold tubular helix wrapping around the flat grid
module ribbon_helix() {
    cx = width / 2;
    cy = 0;                    // grid is at y=0
    amp_x = width / 2 + 2.5;  // extends beyond grid edges
    amp_y = 5.5;               // extends front and back of flat grid

    for (i = [0 : ribbon_steps - 1]) {
        t0 = i / ribbon_steps;
        t1 = (i + 1) / ribbon_steps;

        z0 = height * 0.95 * (1 - t0) + height * 0.02;
        z1 = height * 0.95 * (1 - t1) + height * 0.02;

        angle0 = t0 * ribbon_turns * 360;
        angle1 = t1 * ribbon_turns * 360;

        // Lower 30%: organic wavy transition
        wave_blend0 = smoothstep(0.68, 0.90, t0);
        wave_blend1 = smoothstep(0.68, 0.90, t1);

        // Multi-frequency undulation
        wave_x0 = wave_blend0 * (sin((t0 - 0.68) / 0.32 * 540) * 3.0
                   + sin((t0 - 0.68) / 0.32 * 270) * 1.5);
        wave_x1 = wave_blend1 * (sin((t1 - 0.68) / 0.32 * 540) * 3.0
                   + sin((t1 - 0.68) / 0.32 * 270) * 1.5);

        // Vertical wave
        wave_z0 = wave_blend0 * sin((t0 - 0.68) / 0.32 * 380) * 1.2;
        wave_z1 = wave_blend1 * sin((t1 - 0.68) / 0.32 * 380) * 1.2;

        // Spread in wavy zone
        spread0 = 1 + wave_blend0 * 0.2;
        spread1 = 1 + wave_blend1 * 0.2;

        // Taper at bottom
        taper0 = 1.0 - smoothstep(0.90, 1.0, t0) * 0.4;
        taper1 = 1.0 - smoothstep(0.90, 1.0, t1) * 0.4;

        // Droop at terminus
        droop0 = smoothstep(0.92, 1.0, t0) * 4.0;
        droop1 = smoothstep(0.92, 1.0, t1) * 4.0;

        x0 = cx + amp_x * spread0 * sin(angle0) + wave_x0;
        y0 = cy + amp_y * cos(angle0);
        x1 = cx + amp_x * spread1 * sin(angle1) + wave_x1;
        y1 = cy + amp_y * cos(angle1);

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

    // Flowing tendril from ribbon terminus to drip zone
    end_angle = ribbon_turns * 360;
    end_spread = 1.2;
    end_x = cx + amp_x * end_spread * sin(end_angle);
    end_y = cy + amp_y * end_spread * cos(end_angle);
    end_z = height * 0.02 - 4.0;

    hull() {
        translate([end_x, end_y, end_z])
            scale([ribbon_rt * 0.4, ribbon_rw * 0.4, 0.6])
                sphere(r = 1);
        translate([width * 0.48, 0, -2.5])
            sphere(r = 1.8);
    }
}

// Flat cube accent — just below first horizontal bar from top, upper-right
module accent_cube() {
    dz = height / (rows - 1);
    px = width * 0.72;
    pz = height - dz * 0.8;    // near top bar
    stem_len = 3.5;

    // Thin stem projecting forward
    hull() {
        translate([px, 0, pz]) sphere(r = bar_r * 0.7);
        translate([px, -stem_len + 1, pz]) sphere(r = bar_r * 0.5);
    }

    // Flat rounded cube
    translate([px, -stem_len, pz])
        minkowski() {
            cube([cube_w - 2*cube_round,
                  cube_d - 2*cube_round,
                  cube_h - 2*cube_round], center = true);
            sphere(r = cube_round);
        }
}

// Organic drip blob
module drip_blob() {
    // Drip streams from grid bottom
    hull() {
        translate([width * 0.45, 0, 0]) sphere(r = 1.4);
        translate([width * 0.44, 0, -3.0]) sphere(r = 2.0);
    }
    hull() {
        translate([width * 0.62, 0, 0]) sphere(r = 0.8);
        translate([width * 0.60, 0, -2.5]) sphere(r = 1.2);
    }
    hull() {
        translate([width * 0.28, 0, 0]) sphere(r = 0.6);
        translate([width * 0.27, 0, -2.2]) sphere(r = 0.9);
    }

    // Main puddle body
    translate([width * 0.46, 0, -4.2])
        scale([3.8, 2.0, 0.5])
            sphere(r = 2.8);

    // Left lobe
    hull() {
        translate([width * 0.28, -0.5, -4.3])
            scale([1.5, 1.0, 0.4]) sphere(r = 2);
        translate([width * 0.05, -1, -4.8])
            scale([1.5, 1.0, 0.3]) sphere(r = 2);
    }

    // Right lobe
    hull() {
        translate([width * 0.62, 0.5, -4.3])
            scale([1.2, 0.8, 0.4]) sphere(r = 2);
        translate([width * 0.88, 1, -4.8])
            scale([1.3, 0.8, 0.28]) sphere(r = 1.8);
    }

    // Back lobe
    hull() {
        translate([width * 0.38, 0.5, -4.2])
            scale([0.8, 0.6, 0.35]) sphere(r = 1.3);
        translate([width * 0.25, 1.5, -4.5])
            scale([1.0, 0.7, 0.28]) sphere(r = 1.3);
    }

    // Trailing tips
    hull() {
        translate([width * 0.05, -1, -4.8]) sphere(r = 1.0);
        translate([width * -0.06, -1.5, -5.1]) sphere(r = 0.3);
    }
    hull() {
        translate([width * 0.88, 1, -4.8]) sphere(r = 0.7);
        translate([width * 1.02, 1.2, -5.2]) sphere(r = 0.2);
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
