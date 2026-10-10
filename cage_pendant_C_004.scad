// Cage Pendant C_004 - Agent C: Iteration 4
// Changes from C_003:
//   - Fixed loop connector to be smooth cylindrical (not pyramid)
//   - Cube positioned more clearly upper-right (80% across, 75% up)
//   - Stem is a clean cylinder shape
//   - Cleaned up variable warnings
//   - Slightly increased bar_r to 0.6 for better structural feel
//   - Depth at 3mm (slightly increased from 2.5 for durability)
//   - Added all perimeter depth connections (top/bottom edges too)
//   - Cube not rotated (cleaner look, matching reference)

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
cube_size  = 4.0;
cube_round = 0.5;
stem_len   = 5.0;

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

    // Front face - verticals and horizontals
    for (i = [0 : cols - 1])
        bar([i * dx, 0, 0], [i * dx, 0, height]);
    for (j = [0 : rows - 1])
        bar([0, 0, j * dz], [width, 0, j * dz]);

    // Back face - verticals and horizontals
    for (i = [0 : cols - 1])
        bar([i * dx, depth, 0], [i * dx, depth, height]);
    for (j = [0 : rows - 1])
        bar([0, depth, j * dz], [width, depth, j * dz]);

    // Side depth connections - left & right edges at every row
    for (j = [0 : rows - 1]) {
        bar([0,     0, j * dz], [0,     depth, j * dz]);
        bar([width, 0, j * dz], [width, depth, j * dz]);
    }

    // Top and bottom perimeter depth connections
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
    translate([cx, cy, cz + loop_R + 0.6])
        rotate_extrude(angle = 360)
            translate([loop_R, 0, 0])
                circle(r = loop_r);

    // Smooth cylindrical connector from cage top to ring
    // Use a hull of two spheres for a clean tapered cylinder
    hull() {
        translate([cx, cy, cz]) sphere(r = bar_r * 1.5);
        translate([cx, cy, cz + 0.9]) sphere(r = loop_r * 1.0);
    }
}

// Cube accent - clearly upper-right, protruding forward
module accent_cube() {
    // Position in upper-right area of the front face
    cube_x = width * 0.78;
    cube_z = height * 0.73;

    // Stem: from front face forward (negative Y direction)
    // The stem connects from the front face grid to the cube
    hull() {
        translate([cube_x, 0, cube_z]) sphere(r = bar_r);
        translate([cube_x, -(stem_len - cube_size/2 - 0.2), cube_z]) sphere(r = bar_r * 0.75);
    }

    // Rounded cube at the end of stem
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
