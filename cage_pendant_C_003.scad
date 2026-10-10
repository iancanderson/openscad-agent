// Cage Pendant C_003 - Agent C: Iteration 3
// Changes from C_002:
//   - Bar radius back to 0.55 for better visual weight
//   - Depth reduced to 2.5mm (even flatter panel)
//   - Cube repositioned to be clearly in upper-right cell area
//   - Cube slightly larger (4.2mm) with clear stem visible from front
//   - Stem is thicker and more visible
//   - Only corner depth connections (no interior top/bottom depth bars)
//   - Improved loop with smoother transition
//   - Cube rotated 15 degrees for visual interest

$fn = 48;

// Bar parameters
bar_r    = 0.55;

// Cage dimensions
width    = 25;
height   = 40;
depth    = 2.5;           // very flat panel

// Grid
cols     = 4;
rows     = 7;

// Hanging loop
loop_R   = 3.0;
loop_r   = 0.6;

// Cube accent
cube_size  = 4.2;
cube_round = 0.5;
stem_len   = 5.5;         // protrusion from front face

// Bar module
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

    // Depth-connecting bars at left & right edges (all rows)
    for (j = [0 : rows - 1]) {
        bar([0,     0, j * dz], [0,     depth, j * dz]);
        bar([width, 0, j * dz], [width, depth, j * dz]);
    }

    // Top and bottom edge depth bars at corners only
    bar([0, 0, 0],          [0, depth, 0]);
    bar([width, 0, 0],      [width, depth, 0]);
    bar([0, 0, height],     [0, depth, height]);
    bar([width, 0, height], [width, depth, height]);
}

// Hanging loop at top center
module hanging_loop() {
    cx = width / 2;
    cy = depth / 2;
    cz = height;

    // Torus ring
    translate([cx, cy, cz + loop_R + 0.8])
        rotate_extrude(angle = 360)
            translate([loop_R, 0, 0])
                circle(r = loop_r);

    // Smooth tapered connector from top of cage to ring
    hull() {
        translate([cx - 1.2, cy, cz]) sphere(r = bar_r);
        translate([cx + 1.2, cy, cz]) sphere(r = bar_r);
        translate([cx, cy, cz + 1.0]) sphere(r = loop_r);
    }
}

// Cube accent - upper-right, clearly protruding forward
module accent_cube() {
    dx = width / (cols - 1);
    dz = height / (rows - 1);

    // Snap to grid intersection: column 3, row 5 (upper-right area)
    px = dx * 3;                // = width (rightmost col)
    pz = dz * 5;               // = 5/6 * height

    // Actually, position between cols 2 and 3 to be inside upper-right
    px = width * 0.78;          // clearly right of center
    pz = height * 0.73;         // upper area

    stem_y = -stem_len;

    // Visible stem - slightly thicker
    hull() {
        translate([px, -0.2, pz]) sphere(r = bar_r * 1.1);
        translate([px, stem_y + cube_size/2 + 0.5, pz]) sphere(r = bar_r * 0.85);
    }

    // Rounded cube, slightly rotated for visual interest
    translate([px, stem_y, pz])
        rotate([0, 0, 15])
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
