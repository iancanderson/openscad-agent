// Cage Pendant — SVG-based approach
// Imports precise 2D SVG outlines and extrudes to 3D
// The grid is a single flat layer, ribbon wraps around it

$fn = 48;

bar_thickness = 1.3;   // depth of extruded bars
ribbon_depth  = 2.5;   // ribbon tube diameter

// ── Grid: flat single layer, extruded to bar thickness ──────
module grid_layer() {
    linear_extrude(height = bar_thickness, center = true)
        import("cage_grid.svg", center = true);
}

// ── Hanging loop: extruded ring ─────────────────────────────
module loop_layer() {
    linear_extrude(height = 1.5, center = true)
        import("loop.svg", center = true);
}

// ── Ribbon: extruded thicker (it's a tube, front view) ──────
// The ribbon wraps around the grid, so parts are in front and behind
// We extrude it deeper and offset front/back
module ribbon_layer() {
    linear_extrude(height = ribbon_depth, center = true)
        import("ribbon.svg", center = true);
}

// ── Cube accent ─────────────────────────────────────────────
module cube_layer() {
    // Extrude the cube forward (in front of grid)
    translate([0, 0, bar_thickness/2])
        linear_extrude(height = 3)
            import("cube_accent.svg", center = true);
}

// ── Drip blob: organic puddle extruded with some thickness ──
module drip_layer() {
    linear_extrude(height = 2.5, center = true)
        import("drip_blob.svg", center = true);
}

// ── Assembly ────────────────────────────────────────────────
union() {
    grid_layer();
    loop_layer();
    ribbon_layer();
    cube_layer();
    drip_layer();
}
