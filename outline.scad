// Outline: shows where the object will sit, so you can line it up before anything sticks to the wall.
// https://github.com/mofosyne/keyhole-mounts (MIT licence, (c) 2026 mofosyne and contributors)
//
// Slip it over the posts of a row mount. Hold both to the wall, get the outline level and where you want it,
// press the mount on, then lift the outline off and keep it. It is thin, so any print settings will do.

use <parts.scad>

/* [Object] */
// Width, height and corner radius of the object, seen from the front
body_w = 176;
body_h = 117;
body_r = 2;
// Top edge of the object down to the top end of the keyhole slots
slot_top = 8;

/* [Keyholes] */
// Centre to centre distance between the two keyholes. They must be centred on the object
spacing = 125;
// Same as for the mount
hole_d = 8;
slot_w = 4;

/* [Outline] */
band_w = 4;
outline_t = 1.2;

/* [Fit] */
// Same as for the mount
neck_gap = 0.4;
head_gap = 0.5;
neck_max = 6;

/* [Hidden] */
$fn = 64;

// y = 0 is the middle of the posts. Hanging, the top of each neck touches the end of its slot
top    = slot_top + neck_length(hole_d, slot_w, neck_max, neck_gap, head_gap) / 2;
pad_d  = hole_d + 2 * band_w;

assert(body_w >= spacing + pad_d, "Object narrower than its keyholes: check body_w and spacing");
assert(body_h > top + hole_d, "Keyholes below the object: check body_h and slot_top");

module body() translate([0, top - body_h / 2]) rrect(body_w, body_h, body_r);

linear_extrude(outline_t) difference() {
    union() {
        difference() { body(); offset(delta = -band_w) body(); }
        intersection() {
            body();
            union() {
                square([body_w, band_w], center = true);
                for (x = [-spacing / 2, spacing / 2]) translate([x, 0]) circle(d = pad_d);
            }
        }
    }
    // the heads pass through these
    for (x = [-spacing / 2, spacing / 2]) translate([x, 0]) circle(d = hole_d);
}
