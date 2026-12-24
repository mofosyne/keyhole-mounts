// Ring mount: for round things with keyholes in a circle. Push it on and twist.
// One adhesive strip runs through the middle, with thin arms out to the posts.
// https://github.com/mofosyne/keyhole-mounts (MIT licence, (c) 2026 mofosyne and contributors)
//
// Print flat on its back: 0.2 mm layers, 4 walls, no supports. Not load tested: try the fit before
// sticking it to a wall. Do not hang power boards or anything heavy on strips.

use <parts.scad>

/* [Keyholes] */
posts = 3; // [2:6]
// Diameter of the circle through the keyhole centres
ring_d = 71;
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
// Width of the arms
arm_w = 14;
// Plate showing around the strip
margin = 2;

/* [Hidden] */
$fn = 64;

pad_w  = strip_w + 2 * margin;
pad_h  = strip_l - tab_out + margin;
pad_y  = tab_out - strip_l / 2;     // bottom edge: centres the whole strip, tab included
turns  = [for (i = [1 : posts]) (i + (posts % 2 == 0 ? 0.5 : 0)) * 360 / posts];    // no arm over the tab
neck_l = min(neck_max, 2 * sqrt(ring_d / 2 * neck_gap));    // a straight neck in a curved slot

echo(str("Did it fit? Tell us: https://mofosyne.github.io/keyhole-mounts/contribute.html?made=mount&posts=", posts, "&ring_d=", ring_d,
    "&hole_d=", hole_d, "&slot_w=", slot_w, "&wall_t=", wall_t, "&standoff=", standoff,
    "&neck_gap=", neck_gap, "&head_gap=", head_gap, "&wall_gap=", wall_gap, "&foot=", foot));
head = head_shape(hole_d, slot_w, wall_t, neck_gap, head_gap, wall_gap, max_depth, max_head_t, min_head_w);
check_depth(post_depth(wall_t, wall_gap, head), max_depth);

module outline() {
    // the offset pair rounds the inside corners
    offset(-3) offset(3) {
        translate([0, pad_y + pad_h / 2]) rrect(pad_w, pad_h, 2.5);
        for (a = turns) rotate(a) translate([0, ring_d / 4]) rrect(arm_w, ring_d / 2 + arm_w, 2.5);
    }
}

difference() {
    linear_extrude(plate_t) outline();
    translate([0, pad_y]) strip_marks(strip_w, strip_l, tab_out);
}
// spine: down the pad and out along each arm, so the object rests evenly
spine_l = (ring_d + arm_w) / 2 - 1;
translate([0, 0, plate_t - 0.01]) {
    translate([0, pad_y + pad_h / 2, 0]) spine(spine_w, pad_h - 2, foot + 0.01);
    for (a = turns) rotate(a) translate([0, spine_l / 2 - foot, 0]) spine(spine_w, spine_l + 2 * foot, foot + 0.01);
}
// the slots run around the ring, so the posts are turned to match
for (a = turns) rotate(a) translate([0, ring_d / 2, plate_t - 0.01]) rotate(90)
    post(hole_d, slot_w, wall_t, head, standoff, neck_l, neck_gap, head_gap, wall_gap, foot);
