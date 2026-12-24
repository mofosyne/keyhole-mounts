// Fit test: one post on a small pad. Print this before a full mount.
// https://github.com/mofosyne/keyhole-mounts (MIT licence, (c) 2026 mofosyne and contributors)
//
// It checks the post, not the distance between posts.
// Print with the same settings as the mount: 0.2 mm layers, 4 walls, no supports.

use <parts.scad>

/* [Keyhole] */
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

/* [Fit] */
// Gap each side of the neck in the slot
neck_gap = 0.4;
// Gap each side of the head in the round opening
head_gap = 0.5;
// Slack behind the head
wall_gap = 0.5;
// Longest neck to use (a longer neck is stronger)
neck_max = 6;
// Height of the spine the object rests on, and of the flare at the foot of the post
foot = 1;

/* [Hidden] */
$fn = 64;

head = head_shape(hole_d, slot_w, wall_t, neck_gap, head_gap, wall_gap, max_depth, max_head_t, min_head_w);
check_depth(post_depth(wall_t, wall_gap, head), max_depth);

linear_extrude(1) rrect(20, 20, 3);
translate([0, 0, 0.99]) for (a = [0, 90]) rotate(a) spine(3, 18, foot + 0.01);
translate([0, 0, 0.99]) post(hole_d, slot_w, wall_t, head, standoff, neck_max, neck_gap, head_gap, wall_gap, foot);
