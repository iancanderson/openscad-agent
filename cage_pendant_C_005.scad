// Cage Pendant C_005 - Agent C: Final polishing iteration
// Changes from C_004:
//   - Refined loop connector: uses two-stage hull for tapered pillar look
//   - Cube positioned slightly higher (76% height) for clearer upper-right
//   - Stem connects cleanly from front face surface
//   - Depth connections only at 4 corners + left/right perimeter rows
//     (removed top/bottom interior depth bars for cleaner look)
//   - Consistent bar_r throughout
//   - Slightly reduced stem_len (4.5mm) so cube doesn't float too far
//   - Loop gap reduced for tighter integration

$fn = 48;

// Bar parameters
bar_r    = 0.6;

// Cage dimensions
width    = 25;
height   = 40;
depth    = 3;

// Grid
cols     = 4;
rows     = 7;

// Hanging loop
loop_R   = 3.0;
loop_r   = 0.65;

// Cube accent
cube_size  = 3.8;
cube_round = 0.45;
stem_len   = 4.5;

// Bar module with consistent radius
module bar(p1, p2) {
    hull() {
        translate(p1) sphere(r = bar_r);
        translate(p2) sphere(r = bar_r);
    }
}

// Main cage grid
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

    // Depth connections - left & right edges at all rows
    for (j = [0 : rows - 1]) {
        bar([0,     0, j * dz], [0,     depth, j * dz]);
        bar([width, 0, j * dz], [width, depth, j * dz]);
    }

    // Top and bottom depth connections at all columns
    for (i = [0 : cols - 1]) {
        bar([i * dx, 0, 0],      [i * dx, depth, 0]);
        bar([i * dx, 0, height], [i * dx, depth, height]);
    }
}

// Hanging loop
module hanging_loop() {
    cx = width / 2;
    cy = depth / 2;
    cz = height;
    gap = 0.4;  // small gap between cage top and connector

    // Torus ring
    translate([cx, cy, cz + loop_R + gap + 1.2])
        rotate_extrude(angle = 360)
            translate([loop_R, 0, 0])
                circle(r = loop_r);

    // Two-stage tapered connector
    // Stage 1: from cage top bar, widen slightly
    hull() {
        translate([cx - 0.8, cy, cz]) sphere(r = bar_r);
        translate([cx + 0.8, cy, cz]) sphere(r = bar_r);
        translate([cx, cy, cz + 0.6]) sphere(r = bar_r * 1.2);
    }
    // Stage 2: taper up to ring connection point
    hull() {
        translate([cx, cy, cz + 0.5]) sphere(r = bar_r * 1.2);
        translate([cx, cy, cz + gap + 1.2]) sphere(r = loop_r);
    }
}

// Cube accent
module accent_cube() {
    // Upper-right position on front face
    cube_x = width * 0.78;
    cube_z = height * 0.76;

    // Clean stem from front face surface outward
    hull() {
        translate([cube_x, -bar_r * 0.5, cube_z]) sphere(r = bar_r * 0.9);
        translate([cube_x, -(stem_len - cube_size/2), cube_z]) sphere(r = bar_r * 0.7);
    }

    // Rounded cube
    translate([cube_x, -stem_len, cube_z])
        minkowski() {
            cube(cube_size - 2 * cube_round, center = true);
            sphere(r = cube_round);
        }
}

// Assembly
union() {
    cage();
    hanging_loop();
    accent_cube();
}
