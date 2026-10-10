// Cage Pendant — SVG-based v4
// Tighter ribbon, organic blob, flatter cube
// Each layer extruded to different depths for 3D effect

$fn = 48;

grid_depth   = 1.2;
ribbon_depth = 2.8;
blob_depth   = 2.0;
cube_depth   = 3.5;

module stand_up() {
    rotate([90, 0, 0])
        children();
}

module grid_layer() {
    stand_up()
        linear_extrude(height = grid_depth, center = true)
            import("grid_v4.svg");
}

module ribbon_layer() {
    stand_up()
        linear_extrude(height = ribbon_depth, center = true)
            import("ribbon_v4.svg");
}

module cube_layer() {
    stand_up()
        translate([0, 0, -grid_depth/2])
            linear_extrude(height = cube_depth)
                import("cube_v4.svg");
}

module blob_layer() {
    stand_up()
        linear_extrude(height = blob_depth, center = true)
            import("blob_v4.svg");
}

union() {
    grid_layer();
    ribbon_layer();
    cube_layer();
    blob_layer();
}
