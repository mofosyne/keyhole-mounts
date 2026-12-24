// keyhole-mounts: hang things that have keyhole slots
// https://github.com/mofosyne/keyhole-mounts
//
// Printed one? After rendering, the console shows a link that fills in a form
// with your settings, ready to send as a pull request.
//
// Posts in a row: hang it and let it drop. Posts in a ring: push on and twist.
// Each post has a pad the size of its strip.
// Prints flat on its back, no supports.
// Defaults fit boklu's TRMNL 7.5" case (Printables 1845014).
// Sizes come from one of three places: your own measurements, a screw size, or a product.
// Not load tested. Try the fit before sticking it to a wall.
// Do not hang power boards or anything heavy on adhesive strips.
//
// Pick size_from, fill in what it asks for, render, print.

/* [Mode] */
make = "mount"; // [mount:Adhesive strip mount, fit_test:One post on a small pad to check the fit, drill_guide:Drill guide for ordinary screws]

/* [Keyholes] */
size_from = "product"; // [custom:Custom - measure everything, screw:Screw size, product:Product preset]
// Used when size_from = screw. Typical sizes, there is no keyhole standard
screw = "M3.5"; // [M3, M3.5:M3.5 or No. 6, M4:M4 or No. 8, M5]
// Used when size_from = product
product = "trmnl_boklu"; // [vantage_vue:Davis Vantage Vue console, fake_camera_95:Fake security camera with 95 mm round base, gs305e:NETGEAR GS305E, gs308e:NETGEAR GS308E, ax1300:TP-Link Archer AX1300, ax21:TP-Link Archer AX21, axe75:TP-Link Archer AXE75 v2, be220:TP-Link Archer BE220 v1, be3600pro:TP-Link Archer BE3600 Pro v1.6, be670:TP-Link Archer BE670, sf1005p:TP-Link TL-SF1005P (39 mm version), sf1006p:TP-Link TL-SF1006P, sg105_39:TP-Link TL-SG105 (39 mm version), sg105_52:TP-Link TL-SG105 (52 mm version), sg108_110:TP-Link TL-SG108 (110 mm version), sg108_94:TP-Link TL-SG108 (94 mm version), sg116:TP-Link TL-SG116, sg1210mp:TP-Link TL-SG1210MP, trmnl_boklu:TRMNL 7.5 case by boklu, er10x:Ubiquiti EdgeRouter 10X, er4:Ubiquiti EdgeRouter 4, erlite3:Ubiquiti EdgeRouter Lite, unifi_us8:Ubiquiti UniFi US-8-60W]

/* [Measured sizes] */
// How the keyholes are arranged (custom, screw)
my_layout = "row"; // [row:In a row - hang and drop, ring:In a ring - push on and twist]
// Number of keyholes: 1 or 2 in a row, 2 or more in a ring (custom, screw)
my_posts = 2; // [1:6]
// Row: centre to centre distance between the two keyholes (custom, screw)
my_spacing = 125;
// Ring: diameter of the circle through the keyhole centres (custom, screw)
my_ring_d = 71;
// Diameter of the round opening (custom)
my_hole_d = 8;
// Width of the narrow slot (custom)
my_slot_w = 4;
// Centre of the round opening to the far end of the slot (custom, screw, and products with no known value)
my_slot_len = 10;
// Thickness of the wall the keyhole is cut in (custom, screw, and products with no known value)
my_wall_t = 4;

/* [Cable room] */
// Holds the object this far off the plate, so cables can pass behind it.
// Added to what the product needs. More room means more pull on the strips
extra_standoff = 0;

/* [Strips] */
strip_w = 19;
strip_l = 70;
// How much of the strip hangs below the plate, so you can pull the tab
tab_out = 12;
// Engrave small marks on the back showing where the strip goes
strip_guide = true;
// Preview only, never printed
show_strips = true;

/* [Fit] */
// Gap each side of the neck in the slot. Loose is fine: gravity holds it
neck_gap = 0.4;
// Gap each side of the head in the round opening
head_gap = 0.5;
// Slack between plate and head, on top of wall_t
wall_gap = 0.5;
// Longest neck to use (a taller neck is stronger)
neck_max = 6;
// Flare at the foot of each post, where it would snap. The object sits about this far off the plate
foot = 1;

/* [Plate] */
// 2 is plenty: the strips sit right behind the posts
plate_t = 2;
// Plate showing around the strip
margin = 2;
// Height of the rail between two posts in a row
rail_h = 10;

/* [Hidden] */
$fn = 64;
eps = 0.01;
mark_l = 4;         // length of each guide mark
groove_w = 0.8;
groove_d = 0.4;
corner = 2.5;
groove_gap = 0.3;   // strip drops inside the line, not on it

// [name, round opening, slot width]: about 1 mm over a pan head, 0.5 mm over the thread
screws = [
    ["M3",   6.5,  3.5],
    ["M3.5", 8,    4],
    ["M4",   9,    4.5],
    ["M5",   10.5, 5.5],
];

// Generated from products/*.rec by build.py. Edit those, not this.
// [id, posts, spacing, ring diameter, screw, round opening, slot width, slot length, wall thickness, standoff]
// undef = not known. A known opening or slot width is used instead of the screw's.
// BEGIN PRODUCTS
products = [
    ["vantage_vue", 2, 125, undef, "M3.5", undef, undef, undef, undef, undef],
    ["fake_camera_95", 3, undef, 71, undef, 8, 4.8, undef, 2.5, undef],
    ["gs305e", 2, 46, undef, "M3", undef, undef, undef, undef, undef],
    ["gs308e", 2, 75, undef, "M3", undef, undef, undef, undef, undef],
    ["ax1300", 2, 161.85, undef, "M3.5", undef, undef, undef, undef, undef],
    ["ax21", 2, 197.65, undef, "M3.5", undef, undef, undef, 6, undef],
    ["axe75", 2, 143.9, undef, "M3.5", undef, undef, undef, 5, undef],
    ["be220", 2, 113, undef, "M3.5", undef, undef, undef, 5.7, undef],
    ["be3600pro", 2, 157, undef, "M3.5", undef, undef, undef, undef, undef],
    ["be670", 2, 160, undef, "M3.5", undef, undef, undef, 6, undef],
    ["sf1005p", 2, 39, undef, "M3.5", undef, undef, undef, 1.5, undef],
    ["sf1006p", 2, 94, undef, "M3.5", undef, undef, undef, 1.5, undef],
    ["sg105_39", 2, 39, undef, "M3.5", undef, undef, undef, 1.5, undef],
    ["sg105_52", 2, 52, undef, "M3.5", undef, undef, undef, 1.5, undef],
    ["sg108_110", 2, 110, undef, "M3.5", undef, undef, undef, 1.5, undef],
    ["sg108_94", 2, 94, undef, "M3.5", undef, undef, undef, 1.5, undef],
    ["sg116", 2, 200, undef, "M3.5", undef, undef, undef, 1.5, undef],
    ["sg1210mp", 2, 150, undef, "M3.5", undef, undef, undef, 1.5, undef],
    ["trmnl_boklu", 2, 125, undef, "M3.5", 8, 4, 10, 4, undef],
    ["er10x", 2, 190, undef, "M3", undef, undef, undef, undef, undef],
    ["er4", 2, 100, undef, "M3", undef, undef, undef, 2.5, undef],
    ["erlite3", 2, 100, undef, "M3", undef, undef, undef, 2.5, undef],
    ["unifi_us8", 2, 73.5, undef, "M3", undef, undef, undef, 2.5, undef],
];
// END PRODUCTS

function row(table, name) = table[search([name], table)[0]];

function known(value, fallback) = is_undef(value) ? fallback : value;

// --- pick the sizes ---
is_product = size_from == "product";
is_custom  = size_from == "custom";
item       = is_product ? row(products, product) : [];
screw_row  = row(screws, known(item[4], screw));
is_ring    = is_product ? !is_undef(item[3]) : my_layout == "ring";
posts      = known(item[1], my_posts);
spacing    = known(item[2], my_spacing);
ring_r     = known(item[3], my_ring_d) / 2;
hole_d     = is_custom ? my_hole_d : known(item[5], screw_row[1]);
slot_w     = is_custom ? my_slot_w : known(item[6], screw_row[2]);
slot_len   = known(item[7], my_slot_len);
wall_t     = known(item[8], my_wall_t);
standoff   = known(item[9], 0) + extra_standoff;

// --- derived, top to bottom ---
neck_w  = slot_w - 2 * neck_gap;
head_d  = hole_d - 2 * head_gap;
neck_h  = min(neck_max,
              2 * sqrt(pow(head_d / 2, 2) - pow(neck_w / 2, 2)),    // must pass the round opening
              is_ring ? 2 * sqrt(ring_r * neck_gap) : neck_max);    // must follow a curved slot
flare   = (head_d - neck_w) / 2;         // 45 degree underside
reach   = foot + wall_t + wall_gap;
travel  = slot_len - neck_h / 2;
inside  = wall_gap + flare + 1;          // how far the head reaches inside
pad_w   = strip_w + 2 * margin;

// row: y = 0 is the bottom edge of the plate
post_x  = posts == 1 ? [0] : [-spacing / 2, spacing / 2];
plate_h = strip_l - tab_out + margin;
post_y  = plate_h - 7;

// ring: arms from the centre, strips along them with the tabs outwards
turns      = [for (i = [0 : posts - 1]) i * 360 / posts];
arm_l      = ring_r + strip_w / 2;
strip_max  = arm_l + tab_out - strip_w / 2 / tan(180 / max(posts, 3));   // longer ones overlap in the middle
strips_fit = !is_ring || strip_l <= strip_max;

assert(head_d - neck_w >= 1.5, "Head barely wider than the slot: check the keyhole sizes");
assert(neck_w >= 2, "Neck under 2 mm: too weak to print");
assert(travel > 0, "my_slot_len is too short for this neck");
assert(is_ring ? posts >= 2 : posts <= 2, "Use 1 or 2 posts in a row, or 2 or more in a ring");
assert(make != "mount" || is_ring || posts == 1 || spacing >= pad_w, "Keyholes too close together for two strips");
assert(plate_t >= 1.2, "Plate too thin once the strip guide is engraved");
assert(is_ring || plate_h >= 25, "Plate too short: check strip_l and tab_out");

if (is_product && is_undef(item[7])) echo("NOT KNOWN for this product: slot length. Using my_slot_len, so measure yours");
if (is_product && is_undef(item[8])) echo("NOT KNOWN for this product: wall thickness. Using my_wall_t, so measure yours");
echo(str(posts, is_ring ? str(" keyholes on a ", 2 * ring_r, " mm ring") : posts == 1 ? " keyhole" : str(" keyholes ", spacing, " mm apart"),
    ": opening ", hole_d, " mm, slot ", slot_w, " mm, wall ", wall_t, " mm"));
echo(str("Neck ", neck_w, " x ", neck_h, " mm, head ", head_d, " mm"));
echo(is_ring ? str("Object turns ", round(travel / ring_r * 180 / PI), " degrees to lock") : str("Object drops ", travel, " mm onto the posts"));
if (standoff > 0) echo(str("Object sits ", standoff, " mm off the plate"));
if (make == "mount" && !strips_fit) echo(str("STRIPS TOO LONG: over ", floor(strip_max), " mm they overlap in the middle. Left out the strip guide"));
echo(str("Heads reach ", inside, " mm inside the object: check nothing is in the way"));
if (!is_ring && posts == 1) echo("One post will not stop the object swinging sideways");

// Link to the contribute form, with the settings used
echo(str("Did it fit? Tell us: https://mofosyne.github.io/keyhole-mounts/contribute.html?made=", make == "drill_guide" ? "drill_guide" : "mount",
    is_product ? str("&product=", product) : "",
    is_ring ? str("&posts=", posts, "&ring_d=", 2 * ring_r) : str("&spacing=", spacing), "&hole_d=", hole_d, "&slot_w=", slot_w, "&slot_len=", slot_len, "&wall_t=", wall_t, "&standoff=", standoff,
    "&neck_gap=", neck_gap, "&head_gap=", head_gap, "&wall_gap=", wall_gap, "&foot=", foot));

module rrect(w, h, r) {
    offset(r) square([w - 2 * r, h - 2 * r], center = true);
}

// Stretches a round shape along y, the way the slot runs
module neck_shape() {
    hull() for (s = [-1, 1]) translate([0, s * (neck_h - neck_w) / 2]) children();
}

module post() {
    // shoulder: too wide for the keyhole, so the object rests on it
    if (standoff > 0) cylinder(d = hole_d + 3, h = standoff);
    translate([0, 0, standoff]) {
        // neck: a tall slot shape with a flared foot, so it resists snapping between layers
        neck_shape() cylinder(d = neck_w, h = reach + flare + 0.5);
        neck_shape() cylinder(d1 = neck_w + 2 * foot, d2 = neck_w, h = foot);
        // head: 45 degree underside, small chamfer on top
        translate([0, 0, reach]) {
            cylinder(d1 = neck_w, d2 = head_d, h = flare);
            translate([0, 0, flare - eps]) cylinder(d = head_d, h = 0.6 + eps);
            translate([0, 0, flare + 0.6 - eps]) cylinder(d1 = head_d, d2 = head_d - 0.8, h = 0.4 + eps);
        }
    }
}

// --- where things go: the only parts that know about rows and rings ---
module at_posts() {
    if (is_ring) for (a = turns) rotate(a) translate([0, ring_r]) rotate(90) children();
    else for (x = post_x) translate([x, post_y]) children();
}

module at_strips() {
    if (is_ring) for (a = turns) rotate(a) translate([0, arm_l]) rotate(180) children();
    else for (x = post_x) translate([x, 0]) children();
}

module outline() {
    // the offset pair rounds the inside corners
    offset(-3) offset(3) {
        if (is_ring) for (a = turns) rotate(a) translate([0, (arm_l - pad_w / 2) / 2]) rrect(pad_w, arm_l + pad_w / 2, corner);
        else {
            for (x = post_x) translate([x, plate_h / 2]) rrect(pad_w, plate_h, corner);
            if (posts == 2) translate([-spacing / 2, plate_h - rail_h]) square([spacing, rail_h]);
        }
    }
}

// --- strip guide ---
// Strip footprint: y = 0 is the edge of the pad, the pull tab is below it
module strip_2d(grow = 0) {
    translate([-strip_w / 2 - grow, -tab_out - grow])
        square([strip_w + 2 * grow, strip_l + 2 * grow]);
}

// Strip outline, kept only near its top corners and the edge of the pad
module guide() {
    translate([0, 0, -eps]) linear_extrude(groove_d + eps) intersection() {
        difference() {
            strip_2d(groove_gap + groove_w);
            strip_2d(groove_gap);
        }
        for (x = [-strip_w / 2, strip_w / 2], y = [0, strip_l - tab_out])
            translate([x, y]) square(2 * mark_l, center = true);
    }
}

// --- things to make ---
module mount() {
    difference() {
        linear_extrude(plate_t) outline();
        if (strip_guide && strips_fit) at_strips() guide();
    }
    translate([0, 0, plate_t - eps]) at_posts() post();
}

module test_piece() {
    linear_extrude(plate_t) rrect(20, 20, 3);
    translate([0, 0, plate_t - eps]) post();
}

// Hold it level, mark or drill through the holes, then hang on screws
module drill_guide() {
    linear_extrude(2) difference() {
        if (is_ring) for (a = turns) rotate(a) translate([0, ring_r / 2]) rrect(16, ring_r + 16, 3);
        else rrect((posts - 1) * spacing + 20, 16, 3);
        if (is_ring) at_posts() circle(d = 3);
        else {
            for (x = post_x) translate([x, 0]) circle(d = 3);
            // notches mark the middle
            for (y = [-8, 8]) translate([0, y]) circle(d = 3, $fn = 4);
        }
    }
}

if (make == "drill_guide") drill_guide();
else if (make == "fit_test") test_piece();
else {
    mount();
    if (show_strips && strips_fit)
        %translate([0, 0, -5]) linear_extrude(5) at_strips() strip_2d();
}
