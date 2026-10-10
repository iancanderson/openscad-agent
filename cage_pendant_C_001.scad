// Cage Pendant C_001 - Agent C: Focus on cage grid & cube accent
// Changes from v008:
//   - Reduced cage depth to 4mm (thin panel-like per reference)
//   - Widened to 25mm to match reference proportions (~25mm wide x 40mm tall)
//   - 4 cols x 7 rows to match reference grid density
//   - Removed ribbon helix and drip blob (not in reference)
//   - Repositioned cube to upper-right area with clear forward protrusion
//   - Improved hanging loop proportions
//   - Added depth connecting bars at corners and mid-verticals for structural integrity

$fn = 48;

// Bar parameters
bar_r    = 0.6;           // slightly thinner bars for finer grid look

// Cage dimensions
width    = 25;
height   = 40;
depth    = 4;             // thin panel-like depth per reference

// Grid
cols     = 4;             // 4 columns (3 cells wide)
rows     = 7;             // 7 rows (6 cells tall)

// Hanging loop
loop_R   = 3.0;           // ring major radius
loop_r   = 0.7;           // ring tube radius

// Cube accent
cube_size  = 3.5;
cube_round = 0.45;

// Bar module: hull between two spheres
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

    // Front face - vertical bars
    for (i = [0 : cols - 1])
        bar([i * dx, 0, 0], [i * dx, 0, height]);

    // Front face - horizontal bars
    for (j = [0 : rows - 1])
        bar([0, 0, j * dz], [width, 0, j * dz]);

    // Back face - vertical bars
    for (i = [0 : cols - 1])
        bar([i * dx, depth, 0], [i * dx, depth, height]);

    // Back face - horizontal bars
    for (j = [0 : rows - 1])
        bar([0, depth, j * dz], [width, depth, j * dz]);

    // Depth-connecting bars at every perimeter intersection
    for (j = [0 : rows - 1]) {
        bar([0,     0, j * dz], [0,     depth, j * dz]);
        bar([width, 0, j * dz], [width, depth, j * dz]);
    }
    // Top and bottom depth bars at interior verticals
    for (i = [1 : cols - 2]) {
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

    // Short connecting stem from cage top to ring
    hull() {
        translate([cx, cy, cz]) sphere(r = bar_r * 1.2);
        translate([cx, cy, cz + 1.5]) sphere(r = loop_r * 0.9);
    }
}

// Cube accent on upper-right front face
module accent_cube() {
    // Position at upper-right area of front face
    dx = width / (cols - 1);
    dz = height / (rows - 1);

    // Place near column 3 (0-indexed), row 5 area (upper-right)
    px = dx * 3;            // rightmost column = width
    pz = dz * 5;            // 5th row from bottom

    // Actually put it at ~73% width, ~65% height like v008 but snapped to grid
    px = width * 0.75;
    pz = height * 0.68;

    stem_len = 5.0;         // how far cube protrudes in front

    // Thin stem from front face outward
    hull() {
        translate([px, 0, pz]) sphere(r = bar_r * 0.8);
        translate([px, -stem_len + cube_size/2, pz]) sphere(r = bar_r * 0.6);
    }

    // Rounded cube
    translate([px, -stem_len, pz])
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
