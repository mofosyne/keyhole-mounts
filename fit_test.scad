// Fit test: one post on a small pad. Print this before a full mount.
// https://github.com/mofosyne/keyhole-mounts
//
// It checks the post, not the distance between posts.

use <parts.scad>

/* [Keyhole] */
// Diameter of the round opening
hole_d = 8;
// Width of the narrow slot
slot_w = 4;
// Thickness of the wall the keyhole is cut in
wall_t = 4;
// Room behind the object for cables. More room means more pull on the strips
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
// Flare at the foot of the post
foot = 1;

/* [Hidden] */
$fn = 64;

linear_extrude(1.5) rrect(20, 20, 3);
translate([0, 0, 1.49]) post(hole_d, slot_w, wall_t, standoff, neck_max, neck_gap, head_gap, wall_gap, foot);
