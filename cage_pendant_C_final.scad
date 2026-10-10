// Cage Pendant C_final - Agent C: Best version
// Rectangular cage/grid pendant with cube accent
//
// Design features:
//   - 25mm wide x 40mm tall rectangular cage (matching reference proportions)
//   - 4 columns x 7 rows grid (3 cells wide, 6 cells tall)
//   - 3mm depth: thin panel-like profile per reference
//   - Consistent 0.6mm radius cylindrical bars with rounded intersections
//   - Hanging loop/ring at top center with smooth tapered connector
//   - Rounded cube accent on upper-right, protruding forward on thin stem
//   - Depth connections at all perimeter edges for structural integrity
//   - Clean wireframe rectangular prism construction

$fn = 48;

// === Parameters ===

// Bar
bar_r    = 0.6;

// Cage dimensions
width    = 25;
height   = 40;
depth    = 3;

// Grid density
cols     = 4;       // 4 vertical lines = 3 cells wide
rows     = 7;       // 7 horizontal lines = 6 cells tall

// Hanging loop
loop_R   = 3.0;     // torus major radius
loop_r   = 0.65;    // torus tube radius

// Cube accent
cube_size  = 3.8;
cube_round = 0.45;
stem_len   = 4.5;   // distance cube center is from front face

// === Modules ===

// Rounded bar between two 3D points
module bar(p1, p2) {
    hull() {
        translate(p1) sphere(r = bar_r);
        translate(p2) sphere(r = bar_r);
    }
}

// The main cage: front face, back face, and connecting depth bars
module cage() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);

    // --- Front face ---
    // Vertical bars
    for (i = [0 : cols - 1])
        bar([i * dx, 0, 0], [i * dx, 0, height]);
    // Horizontal bars
    for (j = [0 : rows - 1])
        bar([0, 0, j * dz], [width, 0, j * dz]);

    // --- Back face ---
    // Vertical bars
    for (i = [0 : cols - 1])
        bar([i * dx, depth, 0], [i * dx, depth, height]);
    // Horizontal bars
    for (j = [0 : rows - 1])
        bar([0, depth, j * dz], [width, depth, j * dz]);

    // --- Depth connections ---
    // Left and right edges: connect at every row
    for (j = [0 : rows - 1]) {
        bar([0,     0, j * dz], [0,     depth, j * dz]);
        bar([width, 0, j * dz], [width, depth, j * dz]);
    }
    // Top and bottom edges: connect at every column
    for (i = [0 : cols - 1]) {
        bar([i * dx, 0, 0],      [i * dx, depth, 0]);
        bar([i * dx, 0, height], [i * dx, depth, height]);
    }
}

// Hanging loop at top center
module hanging_loop() {
    cx = width / 2;
    cy = depth / 2;
    cz = height;

    // Torus ring
    translate([cx, cy, cz + loop_R + 1.2])
        rotate_extrude(angle = 360)
            translate([loop_R, 0, 0])
                circle(r = loop_r);

    // Smooth tapered connector from top edge to ring
    hull() {
        translate([cx, cy, cz]) sphere(r = bar_r * 1.3);
        translate([cx, cy, cz + 1.2]) sphere(r = loop_r);
    }
}

// Rounded cube accent with stem, protruding forward from upper-right
module accent_cube() {
    // Position: upper-right area of front face
    cube_x = width * 0.78;     // ~78% across (right side)
    cube_z = height * 0.75;    // ~75% up (upper area)

    // Thin stem from front face outward (negative Y = forward)
    hull() {
        translate([cube_x, -bar_r * 0.3, cube_z])
            sphere(r = bar_r * 0.9);
        translate([cube_x, -(stem_len - cube_size/2), cube_z])
            sphere(r = bar_r * 0.7);
    }

    // Rounded cube at end of stem
    translate([cube_x, -stem_len, cube_z])
        minkowski() {
            cube(cube_size - 2 * cube_round, center = true);
            sphere(r = cube_round);
        }
}

// === Assembly ===
union() {
    cage();
    hanging_loop();
    accent_cube();
}
