// Drill guide: holes at the right spacing, for hanging something on ordinary screws.
// https://github.com/mofosyne/keyhole-mounts (MIT licence, (c) 2026 mofosyne and contributors)
//
// Hold it to the wall, mark or drill through the holes, then take it away.

use <parts.scad>

/* [Keyholes] */
posts = 2; // [2:6]
// Two keyholes: the distance between them. More: diameter of the circle through their centres
ring_d = 125;

/* [Guide] */
// Width of a pencil tip or pilot drill
drill_d = 3;
guide_w = 16;
guide_t = 2;

/* [Hidden] */
$fn = 64;

// two holes sit level, otherwise one is at the top
turns = [for (i = [1 : posts]) (posts == 2 ? 0 : 90) + i * 360 / posts];

linear_extrude(guide_t) difference() {
    for (a = turns) rotate(a) translate([ring_d / 4, 0]) rrect(ring_d / 2 + guide_w, guide_w, 3);
    for (a = turns) rotate(a) translate([ring_d / 2, 0]) circle(d = drill_d);
}
