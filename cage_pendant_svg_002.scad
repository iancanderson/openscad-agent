// Cage Pendant — SVG-based v2
// Single flat grid layer + ribbon wrapping + blob + cube
// SVGs are in XY plane, rotate to stand upright (Y→Z)

$fn = 48;

grid_depth   = 1.3;    // thin flat grid
ribbon_depth = 2.5;    // ribbon thicker (wraps around)
blob_depth   = 2.0;    // blob some thickness
cube_depth   = 3.0;    // cube protrudes forward

// Rotate from SVG XY-plane to stand upright in XZ-plane
module stand_up() {
    rotate([90, 0, 0])
        children();
}

// Grid: flat single layer
module grid_layer() {
    stand_up()
        linear_extrude(height = grid_depth, center = true)
            import("grid_only.svg");
}

// Ribbon: thicker, wraps around the grid plane
module ribbon_layer() {
    stand_up()
        linear_extrude(height = ribbon_depth, center = true)
            import("ribbon_only.svg");
}

// Cube accent: protrudes forward from the grid
module cube_layer() {
    stand_up()
        translate([0, 0, -grid_depth/2 - 0.5])
            linear_extrude(height = cube_depth)
                import("cube_only.svg");
}

// Drip blob: organic puddle
module blob_layer() {
    stand_up()
        linear_extrude(height = blob_depth, center = true)
            import("blob_only.svg");
}

// Full combined pendant (all layers use pendant_v2.svg for simplicity)
// OR assemble from individual layers for depth control:
union() {
    grid_layer();
    ribbon_layer();
    cube_layer();
    blob_layer();
}
