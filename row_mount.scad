// Row mount: for things with one or two keyholes side by side. Hang it and let it drop.
// https://github.com/mofosyne/keyhole-mounts (MIT licence, (c) 2026 mofosyne and contributors)
//
// Print flat on its back: 0.2 mm layers, 4 walls, no supports. Not load tested: try the fit before
// sticking it to a wall. Do not hang power boards or anything heavy on strips.

use <parts.scad>

/* [Keyholes] */
posts = 2; // [1:One, 2:Two]
// Centre to centre distance between the two keyholes
spacing = 125;
// Diameter of the round opening
hole_d = 8;
// Width of the narrow slot
slot_w = 4;
// Thickness of the wall the keyhole is cut in
wall_t = 4;
// Outside surface to the first thing a post could hit inside, such as a display. 0 if you do not know
max_depth = 0;
// Thickest screw head the maker allows, and the narrowest. 0 if you do not know
max_head_t = 0;
min_head_w = 0;
// Extra room behind the object, for cables or its rubber feet. More room means more pull on the strips
standoff = 0;

/* [Strips] */
strip_w = 19;
strip_l = 70;
// How much of the strip hangs past the plate, so you can pull the tab
tab_out = 12;

/* [Fit] */
// Gap each side of the neck in the slot. Loose is fine: gravity holds it
neck_gap = 0.4;
// Gap each side of the head in the round opening
head_gap = 0.5;
// Slack behind the head
wall_gap = 0.5;
// Longest neck to use (a longer neck is stronger)
neck_max = 6;
// Height of the spine that stiffens the plate. The object rests on it, and each post flares to the same height
foot = 1;
// Width of the top of the spine
spine_w = 3;
plate_t = 1;
// Plate showing around the strip
margin = 2;
// Height of the rail between the posts
rail_h = 10;

/* [Hidden] */
$fn = 64;

pad_w  = strip_w + 2 * margin;
pad_h  = strip_l - tab_out + margin;    // y = 0 is the bottom edge
post_x = posts == 1 ? [0] : [-spacing / 2, spacing / 2];

assert(posts == 1 || spacing >= pad_w, "Keyholes too close together for two strips");
assert(pad_h >= 25, "Plate too short: check strip_l and tab_out");
echo(str("Did it fit? Tell us: https://mofosyne.github.io/keyhole-mounts/contribute.html?made=mount&spacing=", spacing,
    "&hole_d=", hole_d, "&slot_w=", slot_w, "&wall_t=", wall_t, "&standoff=", standoff,
    "&neck_gap=", neck_gap, "&head_gap=", head_gap, "&wall_gap=", wall_gap, "&foot=", foot));
head = head_shape(hole_d, slot_w, wall_t, neck_gap, head_gap, wall_gap, max_depth, max_head_t, min_head_w);
check_depth(post_depth(wall_t, wall_gap, head), max_depth);

module outline() {
    // the offset pair rounds the inside corners where rail meets pad
    offset(-3) offset(3) {
        for (x = post_x) translate([x, pad_h / 2]) rrect(pad_w, pad_h, 2.5);
        if (posts == 2) translate([-spacing / 2, pad_h - rail_h]) square([spacing, rail_h]);
    }
}

difference() {
    linear_extrude(plate_t) outline();
    for (x = post_x) translate([x, 0]) strip_marks(strip_w, strip_l, tab_out);
}
post_y = pad_h - 7;
// spine: along the rail and down each pad, so the object rests evenly.
// Both run 6 mm past the post, so each post sits on a cross
translate([0, 0, plate_t - 0.01]) {
    for (x = post_x) translate([x, pad_h / 2, 0]) spine(spine_w, pad_h - 2, foot + 0.01);
    translate([0, post_y, 0]) rotate(90) spine(spine_w, (posts - 1) * spacing + 12, foot + 0.01);
}
for (x = post_x) translate([x, post_y, plate_t - 0.01])
    post(hole_d, slot_w, wall_t, head, standoff, neck_max, neck_gap, head_gap, wall_gap, foot);
