// Keyhole cutter: the shape to cut out of your own design, so that it hangs on our mounts or on screws.
// https://github.com/mofosyne/keyhole-mounts (MIT licence, (c) 2026 mofosyne and contributors)
//
// This is the empty space, not a part to print. Subtract it from your model, or add its STL to a slicer
// as a negative volume. z = 0 is the back of your object, and the slots point up along y.

/* [Keyholes] */
posts = 2; // [1:One, 2:Two]
// Centre to centre distance between the two keyholes
spacing = 100;
// Diameter of the round opening
hole_d = 8;
// Width of the narrow slot
slot_w = 4;
// Centre of the round opening to the far end of the slot
slot_l = 11;
// Thickness of the wall the keyhole is cut in
wall_t = 3;
// Clear space behind that wall, for the head
room = 5;
// Clear space all round the head
side_gap = 1;

/* [Hidden] */
$fn = 64;

assert(hole_d >= slot_w + 3, "Round opening too small for a head that will hold in this slot");

module keyhole() {
    translate([0, 0, -1]) linear_extrude(wall_t + 1.01) {
        circle(d = hole_d);
        hull() for (y = [0, slot_l - slot_w / 2]) translate([0, y]) circle(d = slot_w);
    }
    // pocket for the head to slide up in
    translate([0, 0, wall_t]) linear_extrude(room)
        hull() for (y = [0, slot_l - slot_w / 2]) translate([0, y]) circle(d = hole_d + 2 * side_gap);
}

for (x = posts == 1 ? [0] : [-spacing / 2, spacing / 2]) translate([x, 0, 0]) keyhole();
