// Cage Pendant C_002 - Agent C: Iteration 2
// Changes from C_001:
//   - Reduced depth to 3mm (flatter, more panel-like)
//   - Thinner bars (0.5mm radius) for more delicate grid
//   - Removed interior depth-connecting bars (only edges connect front/back)
//   - Larger cube accent (4mm) positioned more clearly upper-right
//   - Longer stem for cube (6mm forward protrusion)
//   - Slightly larger loop ring
//   - Added corner depth bars for all 4 corners

$fn = 48;

// Bar parameters
bar_r    = 0.5;           // thinner bars for delicate look

// Cage dimensions
width    = 25;
height   = 40;
depth    = 3;             // very thin panel-like

// Grid
cols     = 4;             // 4 columns
rows     = 7;             // 7 rows

// Hanging loop
loop_R   = 3.2;           // ring major radius
loop_r   = 0.65;          // ring tube radius

// Cube accent
cube_size  = 4.0;
cube_round = 0.5;
stem_len   = 6.0;         // forward protrusion distance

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

    // Depth-connecting bars only at perimeter (left & right edges)
    for (j = [0 : rows - 1]) {
        bar([0,     0, j * dz], [0,     depth, j * dz]);
        bar([width, 0, j * dz], [width, depth, j * dz]);
    }

    // Top and bottom edge depth bars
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
    translate([cx, cy, cz + loop_R + 1.0])
        rotate_extrude(angle = 360)
            translate([loop_R, 0, 0])
                circle(r = loop_r);

    // Connecting stem from cage top to ring bottom
    hull() {
        translate([cx, cy, cz]) sphere(r = bar_r * 1.3);
        translate([cx, cy, cz + 1.2]) sphere(r = loop_r);
    }
}

// Cube accent - upper-right, protruding forward from front face
module accent_cube() {
    // Position clearly in upper-right quadrant
    px = width * 0.75;     // 3/4 across (right side)
    pz = height * 0.72;    // ~72% up (upper area)

    stem_y = -stem_len;    // protrudes forward (negative Y = in front)

    // Thin stem from front face forward
    hull() {
        translate([px, 0, pz]) sphere(r = bar_r);
        translate([px, stem_y + cube_size/2 + 0.3, pz]) sphere(r = bar_r * 0.7);
    }

    // Rounded cube at end of stem
    translate([px, stem_y, pz])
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
