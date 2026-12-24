// Ring mount: for round things with keyholes in a circle. Push it on and twist.
// https://github.com/mofosyne/keyhole-mounts
//
// Prints flat on its back, no supports. Not load tested: try the fit before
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
// Room behind the object for cables. More room means more pull on the strips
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
// Flare at the foot of each post. The object sits about this far off the plate
foot = 1;
plate_t = 2;
// Plate showing around the strip
margin = 2;

/* [Hidden] */
$fn = 64;

pad_w     = strip_w + 2 * margin;
arm_l     = (ring_d + strip_w) / 2;
turns     = [for (i = [1 : posts]) i * 360 / posts];
neck_l    = min(neck_max, 2 * sqrt(ring_d / 2 * neck_gap));    // a straight neck in a curved slot
strip_max = arm_l + tab_out - strip_w / 2 / tan(180 / max(posts, 3));

if (strip_l > strip_max) echo(str("STRIPS TOO LONG: over ", floor(strip_max), " mm they overlap in the middle, so there are no strip marks"));
echo(str("Did it fit? Tell us: https://mofosyne.github.io/keyhole-mounts/contribute.html?made=mount&posts=", posts, "&ring_d=", ring_d,
    "&hole_d=", hole_d, "&slot_w=", slot_w, "&wall_t=", wall_t, "&standoff=", standoff,
    "&neck_gap=", neck_gap, "&head_gap=", head_gap, "&wall_gap=", wall_gap, "&foot=", foot));
echo(str("Heads reach ", head_reach(hole_d, slot_w, neck_gap, head_gap, wall_gap), " mm inside the object: check nothing is in the way"));

module outline() {
    // the offset pair rounds the inside corners between arms
    offset(-3) offset(3)
        for (a = turns) rotate(a) translate([0, (arm_l - pad_w / 2) / 2]) rrect(pad_w, arm_l + pad_w / 2, 2.5);
}

difference() {
    linear_extrude(plate_t) outline();
    // strips lie along the arms with their tabs outwards
    if (strip_l <= strip_max)
        for (a = turns) rotate(a) translate([0, arm_l]) rotate(180) strip_marks(strip_w, strip_l, tab_out);
}
// the slots run around the ring, so the posts are turned to match
for (a = turns) rotate(a) translate([0, ring_d / 2, plate_t - 0.01]) rotate(90)
    post(hole_d, slot_w, wall_t, standoff, neck_l, neck_gap, head_gap, wall_gap, foot);
