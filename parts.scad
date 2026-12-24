// Shared parts. Everything here depends only on what is passed in.

// Size of the head: [how far it sticks out past the neck on each side, thickness of its flat rim].
// The underside slopes at 45 degrees so it prints without supports, so a wider head is also a thicker one.
// If the full size head is too thick, the rim gets thin first, then the head gets narrower.
//   max_depth   what is in the way inside. Always obeyed, with 0.3 mm to spare
//   max_head_t  thickest head the maker allows. Obeyed as far as min_head_w lets it
//   build.py has the same sum, for the drawings
function head_shape(hole_d, slot_w, wall_t, neck_gap, head_gap, wall_gap, max_depth, max_head_t, min_head_w) =
    let (neck_w = slot_w - 2 * neck_gap,
         full   = (hole_d - 2 * head_gap - neck_w) / 2,
         room   = max_depth > 0 ? max_depth - 0.3 - wall_t - wall_gap : max_head_t > 0 ? max_head_t : 99,
         least  = max_depth > 0 ? 0 : (min_head_w - neck_w) / 2)
    full + 1 <= room ? [full, 1] : [min(full, max(room - 0.6, least)), 0.6];

// How deep a post goes into the object, from the object's outside surface to the tip of the head
function post_depth(wall_t, wall_gap, head) = wall_t + wall_gap + head[0] + head[1];

// Stops if a post would hit something inside the object, such as a display. max_depth = 0 means not known
module check_depth(depth, max_depth) {
    assert(max_depth == 0 || depth + 0.29 <= max_depth,
        str("Post goes in ", depth, " mm, too deep for max_depth. Use screws with thin heads instead"));
    echo(str("Post goes in ", depth, " mm from the outside surface",
        max_depth == 0 ? ": check nothing is in the way" : str(", out of ", max_depth, " mm")));
}

// Length of a post's neck along the slot. The post must still pass the round opening
function neck_length(hole_d, slot_w, neck_max, neck_gap, head_gap) =
    min(neck_max, 2 * sqrt(pow(hole_d / 2 - head_gap, 2) - pow(slot_w / 2 - neck_gap, 2)));

// A post that hooks into a keyhole. The slot runs along y.
//   hole_d, slot_w  the keyhole's round opening and slot
//   wall_t          thickness of the wall the keyhole is cut in
//   head            its size, from head_shape()
//   standoff        holds the object this much further off the plate, such as to clear its feet
//   neck_max        longest neck to use
//   neck_gap        gap each side of the neck, in the slot
//   head_gap        gap each side of the head, in the opening
//   wall_gap        slack behind the head
//   foot            flare where the post meets the plate, so it does not snap there
module post(hole_d, slot_w, wall_t, head, standoff, neck_max, neck_gap, head_gap, wall_gap, foot) {
    neck_w = slot_w - 2 * neck_gap;
    flare  = head[0];
    rim    = head[1];
    edge   = 0.4 * rim;   // chamfer on top
    head_d = neck_w + 2 * flare;
    neck_l = neck_length(hole_d, slot_w, neck_max, neck_gap, head_gap);
    reach  = foot + wall_t + wall_gap;

    assert(neck_w >= 2, "Neck under 2 mm: too weak to print. Check slot_w");
    assert(head_d - neck_w >= 1.5, "Head barely wider than the slot. Check hole_d, slot_w and max_depth");

    // shoulder: too wide for the keyhole, so the object rests on it
    if (standoff > 0) cylinder(d = hole_d + 3, h = standoff + foot);
    translate([0, 0, standoff]) {
        // neck: long along the slot, so it resists snapping between layers
        stretch(neck_l - neck_w) cylinder(d = neck_w, h = reach + flare + 0.5);
        if (standoff == 0) stretch(neck_l - neck_w) cylinder(d1 = neck_w + 2 * foot, d2 = neck_w, h = foot);
        // head: 45 degree underside so it prints without supports, chamfered on top
        translate([0, 0, reach]) rotate_extrude()
            polygon([[0, 0], [neck_w / 2, 0], [head_d / 2, flare], [head_d / 2, flare + rim - edge],
                     [head_d / 2 - edge, flare + rim], [0, flare + rim]]);
    }
}

// Stretches a round shape along y
module stretch(length) {
    hull() for (s = [-1, 1]) translate([0, s * length / 2]) children();
}

// Stiffening rib along y, centred. Flat on top for the object to rest on, with 45 degree sides
// so there is no sharp inside corner to crack at. w is the width on top
module spine(w, l, h) {
    hull() {
        translate([-w / 2 - h, -l / 2, 0]) cube([w + 2 * h, l, 0.01]);
        translate([-w / 2, -l / 2 + h, 0]) cube([w, l - 2 * h, h]);
    }
}

// Rectangle with rounded corners, centred
module rrect(w, h, r) {
    offset(r) square([w - 2 * r, h - 2 * r], center = true);
}

// Adhesive strip seen from above: y = 0 is the edge of the plate, the pull tab is below it
module strip(strip_w, strip_l, tab_out, grow = 0) {
    translate([-strip_w / 2 - grow, -tab_out - grow])
        square([strip_w + 2 * grow, strip_l + 2 * grow]);
}

// Small marks to cut into the plate at the strip's top corners and the edge of the plate
module strip_marks(strip_w, strip_l, tab_out) {
    translate([0, 0, -0.01]) linear_extrude(0.31) intersection() {
        difference() {
            strip(strip_w, strip_l, tab_out, grow = 1.1);
            strip(strip_w, strip_l, tab_out, grow = 0.3);
        }
        for (x = [-strip_w / 2, strip_w / 2], y = [0, strip_l - tab_out])
            translate([x, y]) square(8, center = true);
    }
}
