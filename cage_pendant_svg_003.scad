// Cage Pendant — SVG-based v3
// Uses v3 SVGs with improved ribbon, bigger blob, better cube
// Each layer extruded to different depths for 3D effect

$fn = 48;

grid_depth   = 1.2;    // thin flat grid
ribbon_depth = 2.8;    // ribbon wraps thicker
blob_depth   = 2.0;    // organic puddle
cube_depth   = 3.5;    // cube protrudes forward

// Rotate from SVG XY-plane to stand upright in XZ-plane
module stand_up() {
    rotate([90, 0, 0])
        children();
}

// Grid + hanging loop: thin flat layer
module grid_layer() {
    stand_up()
        linear_extrude(height = grid_depth, center = true)
            import("grid_v3.svg");
}

// Ribbon: thicker, wraps around/through the grid plane
module ribbon_layer() {
    stand_up()
        linear_extrude(height = ribbon_depth, center = true)
            import("ribbon_v3.svg");
}

// Cube accent: protrudes forward from grid
module cube_layer() {
    stand_up()
        translate([0, 0, -grid_depth/2])
            linear_extrude(height = cube_depth)
                import("cube_v3.svg");
}

// Drip blob: organic puddle at bottom
module blob_layer() {
    stand_up()
        linear_extrude(height = blob_depth, center = true)
            import("blob_v3.svg");
}

// Assemble all layers
union() {
    grid_layer();
    ribbon_layer();
    cube_layer();
    blob_layer();
}
