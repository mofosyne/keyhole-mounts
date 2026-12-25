#!/usr/bin/env python3
"""products/ + *.scad -> a .scad and STL for each product, and the website

  build.py rec     print every record as one recfile, for recsel or recfix
  build.py site    make everything in site/  (needs openscad)
"""
from concurrent.futures import ThreadPoolExecutor
import html, math, os, re, shutil, subprocess, sys, zipfile
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).parent
SITE = ROOT / "site"
REPO = "https://github.com/mofosyne/keyhole-mounts"
THREE = "https://cdn.jsdelivr.net/npm/three@0.188.0"
OPENSCAD = os.environ.get("OPENSCAD", "openscad")
CATEGORIES = {"camera": "Cameras", "clock": "Clocks", "display": "Displays", "doorbell": "Doorbells", "garden": "Garden", "network": "Network and smart home",
              "tool_charger": "Tool chargers", "weather": "Weather stations", "other": "Other"}
LISTS = ("link", "size_source")   # fields that can repeat
SCREWS = {   # typical round opening and slot width: about 1 mm over a pan head, 0.5 mm over the thread
    "M3": (6.5, 3.5),
    "M3.5": (8, 4),
    "M4": (9, 4.5),
    "M5": (10.5, 5.5),
}
STRIPS = {"small": (16, 54), "medium": (19, 70), "narrow": (13, 93), "large": (19, 93)}   # Command strips, width and length with the tab
SINGLE_WALL = 3   # thickest keyhole wall that the single mounts are made for
INCH = {"M3": "No. 4", "M3.5": "No. 6", "M4": "No. 8", "M5": "No. 10"}   # nearest wood screw
THIN_HEAD = 1.5     # a thin screw head. Real ones are usually thicker, so sums using it are on the safe side
STAND_IN_WALL = 4   # what the .scad files use when wall_t is not known
MOUNT_DROP = 56     # how far a row mount reaches below the top end of the slots, with medium strips
WALLS = 4   # enough to make the posts solid
MODELS = ("row_mount", "ring_mount", "fit_test", "outline", "drill_guide", "keyhole")
SIZES = ("posts", "spacing", "ring_d", "hole_d", "slot_w", "slot_len", "wall_t", "shaft_min", "shaft_max", "head_min", "head_max", "head_t", "screw_gap", "screw_out", "max_depth", "standoff",
         "body_w", "body_h", "body_r", "slot_top")


def files(folder):
    return sorted((ROOT / folder).glob("*.rec"))


def read(path):
    """The one record in a file. Field types are left to recfix."""
    record, key = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line[0] in "#%":
            continue
        if line[0] == "+":
            record[key] += "\n" + line[1:].removeprefix(" ")
            continue
        key, colon, value = line.partition(":")
        value = value.strip()
        if key in LISTS:
            record.setdefault(key, []).append(value)
            continue
        if not colon or key in record:
            sys.exit(f"{path}: expected one record of 'name: value' lines, got: {line}")
        record[key] = value
    return record


def load():
    products = {}
    for path in files("products")[1:]:
        p = read(path)
        if p.get("id") != path.stem:
            sys.exit(f"{path}: id must match the file name")
        if "\n" in p["product"] + p.get("maker", ""):
            sys.exit(f"{path}: product and maker must each be one line")
        maker = p.get("maker")
        p["name"] = (p["product"] if not maker else
                     f"{p['product']} by {maker}" if p["kind"] == "print" else f"{maker} {p['product']}")
        if "screw" not in p and not ("hole_d" in p and "slot_w" in p):
            sys.exit(f"{path}: needs screw, or both hole_d and slot_w")
        if p.get("basis") == "manual" and "size_source" not in p:
            sys.exit(f"{path}: sizes from a manual need a size_source link")
        for k in LISTS:
            p.setdefault(k, [])
        for k in SIZES:
            p[k] = float(p[k]) if k in p else None
        if (p["spacing"] is None) == (p["ring_d"] is None):
            sys.exit(f"{path}: give spacing for a row, or ring_d for a ring")
        p["posts"] = int(p["posts"] or 2)
        if p["ring_d"] and p["posts"] < 2 or p["spacing"] and p["posts"] != 2:
            sys.exit(f"{path}: a row has 2 posts, a ring has 2 or more")
        if not 20 <= (p["spacing"] or p["ring_d"]) <= (250 if p["spacing"] else 130):
            sys.exit(f"{path}: spacing must be 20 to 250 mm, ring_d 20 to 130 mm")
        p["guessed"] = [k for k in ("hole_d", "slot_w") if p[k] is None]
        if "screw" in p:
            p["hole_d"], p["slot_w"] = (p[k] or typical for k, typical in zip(("hole_d", "slot_w"), SCREWS[p["screw"]]))
        if p["wall_t"] is None and p["screw_gap"]:
            p["wall_t"] = p["screw_gap"]   # the wall has to fit behind the head of the maker's screw
            p["guessed"].append("wall_t")
        # The maker's own screw fits, so however far it reaches in is clear. Without its full length, add a thin head to the wall
        p["clear"] = p["screw_out"] and p["screw_out"] - (p["standoff"] or 0) or (p["wall_t"] + THIN_HEAD if p["wall_t"] and p["basis"] == "manual" else None)
        if p["wall_t"] is None and p["screw_out"]:
            p["wall_t"] = p["screw_out"] - THIN_HEAD   # any thicker and the maker's screw would not hook on
            p["guessed"].append("wall_t")
        p["screws_only"] = p.get("hang") == "screws"
        p["main"] = "guide" if p["screws_only"] else "mount"   # the part that pictures show first
        p["reports"], p["position"] = [], None
        products[p["id"]] = p
    for path in files("confirmations")[1:]:
        c = read(path)
        if c.get("product") not in products:
            sys.exit(f"{path}: no product with id {c.get('product')}")
        products[c["product"]]["reports"].append(c)
    for path in files("positions")[1:]:
        c = read(path)
        if c.get("product") not in products:
            sys.exit(f"{path}: no product with id {c.get('product')}")
        products[c["product"]]["position"] = c
    return sorted(products.values(), key=lambda p: p["name"].lower())


def all_records():
    return "\n\n".join(p.read_text(encoding="utf-8").strip() for p in files("products") + files("confirmations") + files("positions")) + "\n"


def folder(p):
    return SITE / p.get("folder", f"products/{p['id']}")


def standalone(model):
    """A model with parts.scad copied in, so that it works as a single download"""
    text = (ROOT / f"{model}.scad").read_text(encoding="utf-8").replace("use <parts.scad>\n\n", "")
    return text + "\n" + (ROOT / "parts.scad").read_text(encoding="utf-8")


def make(what, model, p, **sizes):
    """The model with this product's sizes filled in, and its STL"""
    text = f"// Sizes for: {p['name']}\n" + standalone(model)
    for name, value in sizes.items():
        line = f"{name} = {value:g};" if value is not None else r"\g<0> // NOT KNOWN for this product: measure yours"
        text, found = re.subn(rf"(?m)^{name} = [\d.]+;", line, text, count=1)
        if not found:
            sys.exit(f"{model}.scad has no setting called {name}")
    scad = folder(p) / f"{p['id']}-{what}.scad"
    scad.write_text(text, encoding="utf-8")
    outputs = [scad.with_suffix(".stl")] + ([scad.with_suffix(".3mf")] if what in ("mount", "test") else [])
    subprocess.run([OPENSCAD, *(arg for path in outputs for arg in ("-o", str(path))), str(scad)], check=True)
    for path in outputs[1:]:
        set_walls(path)


def set_walls(path):
    """Tell PrusaSlicer how many walls this part needs. Leaves the rest of the user's profile alone"""
    with zipfile.ZipFile(path, "a", zipfile.ZIP_DEFLATED) as archive:
        triangles = archive.read("3D/3dmodel.model").count(b"<triangle ")
        archive.writestr("Metadata/Slic3r_PE_model.config", f"""<?xml version="1.0" encoding="UTF-8"?>
<config>
 <object id="1" instances_count="1">
  <metadata type="object" key="perimeters" value="{WALLS}"/>
  <volume firstid="0" lastid="{triangles - 1}"/>
 </object>
</config>
""")


def thumbnail(scad):
    """A small picture beside a .scad. OpenSCAD needs a display for this, so give it a virtual one"""
    subprocess.run(["xvfb-run", "-a", OPENSCAD, "-o", str(scad.with_suffix(".png")), "--render", "--imgsize=480,360",
                    "--camera=0,0,0,50,0,25,0", "--autocenter", "--viewall", "--colorscheme=Tomorrow", str(scad)], check=True)


def has_outline(p):
    return bool(p["spacing"]) and None not in (p["body_w"], p["body_h"], p["slot_top"])


def make_all(p):
    make("guide", "drill_guide", p, posts=p["posts"], ring_d=p["ring_d"] or p["spacing"])
    if p["screws_only"]:
        return
    keyhole = {k: p[k] for k in ("hole_d", "slot_w", "wall_t")} | {"max_depth": p["max_depth"] or 0, "max_head_t": p["head_t"] or 0, "min_head_w": narrowest(p), "standoff": p["standoff"] or 0}
    if p["ring_d"]:
        make("mount", "ring_mount", p, posts=p["posts"], ring_d=p["ring_d"], **keyhole)
    else:
        make("mount", "row_mount", p, posts=p["posts"], spacing=p["spacing"], **keyhole)
    make("test", "fit_test", p, **keyhole)
    if has_outline(p):
        make("outline", "outline", p, spacing=p["spacing"], hole_d=p["hole_d"], slot_w=p["slot_w"],
             body_w=p["body_w"], body_h=p["body_h"], body_r=p["body_r"] or 0, slot_top=p["slot_top"])


def recommended():
    """The keyhole we suggest to people designing their own things, as mounts to match. Sizes are the ones keyhole.scad uses"""
    sizes = {k: float(v) for k, v in re.findall(r"(?m)^(\w+) = ([\d.]+);", (ROOT / "keyhole.scad").read_text(encoding="utf-8"))}
    return [{"id": id, "name": name, "folder": "recommended", "posts": posts, "spacing": spacing, "width": width, "sizes": sizes} for id, name, posts, spacing, width in (
        ("recommended_100mm", "Two, 100 mm apart", 2, 100, 125),
        ("recommended_75mm", "Two, 75 mm apart", 2, 75, 100),
        ("recommended_single", "Single", 1, 0, 25))]


def make_recommended(p):
    s = p["sizes"]
    spacing = {"spacing": p["spacing"]} if p["posts"] == 2 else {}
    keyhole = {k: s[k] for k in ("hole_d", "slot_w", "wall_t")} | {"max_depth": s["wall_t"] + s["room"]}
    make("keyhole", "keyhole", p, posts=p["posts"], **spacing)
    make("mount", "row_mount", p, posts=p["posts"], **spacing, **keyhole)
    if p["posts"] == 2:
        make("guide", "drill_guide", p, posts=2, ring_d=p["spacing"])
    else:
        make("test", "fit_test", p, **keyhole)   # the same post in all of them


def singles():
    """Mounts with one post: every keyhole size on every strip. Strip None is the fit test for that keyhole"""
    return [{"id": f"single_{screw.lower().replace('.', '_')}" + (f"_{strip}" if strip else ""), "name": f"One {screw} keyhole" + (f", {strip} strip" if strip else ""),
             "folder": "single", "screw": screw, "strip": strip} for screw in SCREWS for strip in (None, *STRIPS)]


def make_single(p):
    hole, slot = SCREWS[p["screw"]]
    keyhole = {"hole_d": hole, "slot_w": slot, "wall_t": SINGLE_WALL}
    if p["strip"]:
        width, length = STRIPS[p["strip"]]
        make("mount", "row_mount", p, posts=1, strip_w=width, strip_l=length, **keyhole)
    else:
        make("test", "fit_test", p, **keyhole)


def single_files(p, what):
    return " | ".join(f'<a href="single/{p["id"]}-{what}.{kind}" download>{name}</a>' for kind, name in (("3mf", "3MF"), ("stl", "STL"), ("scad", "OpenSCAD")))


def single_holes():
    rows = ""
    for p in singles():
        if not p["strip"]:
            hole, slot = SCREWS[p["screw"]]
            depth = post_depth({"hole_d": hole, "slot_w": slot, "wall_t": SINGLE_WALL, "max_depth": None, "head_t": None, "head_min": None})
            rows += (f'<tr><td><b>{p["screw"]}</b></td><td>{hole:g} mm</td><td>{slot:g} mm</td><td>{p["screw"]} or {INCH[p["screw"]]}</td>'
                     f'<td>{depth:.1f} mm</td><td>{single_files(p, "test")}</td></tr>\n')
    return rows


def single_mounts():
    return "".join(f"<tr><td><b>{screw}</b></td>" + "".join(f'<td>{single_files(p, "mount")}</td>' for p in singles() if p["screw"] == screw and p["strip"]) + "</tr>\n"
                   for screw in SCREWS)


def single_strips():
    """Each mount from the front, to one scale. Same sums as row_mount.scad: 2 mm of plate round the strip, and 12 mm of strip hanging out"""
    k, out = 2.2, ""
    for name, (width, length) in STRIPS.items():
        w, h, x, y = (width + 4) * k, (length - 10) * k, 70, 40
        out += (f'<figure><svg style="width: 10rem" viewBox="0 0 185 260" role="img" aria-label="Mount for a {name} strip">'
                f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h:.1f}" rx="5"/>'
                f'<rect class="faint" x="{x + 2 * k:.1f}" y="{y + 2 * k:.1f}" width="{width * k:.1f}" height="{length * k:.1f}"/>'
                f'<circle class="post" cx="{x + w / 2:.1f}" cy="{y + 7 * k:.1f}" r="{3.5 * k:.1f}"/>'
                + across(x, x + w, 28, f"{width + 4}") + down(y, y + h, x + w + 12, f"{length - 10}")
                + f'</svg><figcaption><b>{name.capitalize()}</b></figcaption></figure>\n')
    return out


def recommended_view(p):
    """The whole back of the smallest object that hides the mount, to scale"""
    s, k, above, below = p["sizes"], 2.8, 10, 70   # k is pixels per mm. above and below are from the top end of the slots
    left, top = 40, 48
    w, h = p["width"] * k, (above + below) * k
    cx, slot = left + w / 2, top + above * k
    hole = slot + s["slot_l"] * k
    xs = [cx + d * p["spacing"] * k for d in ((-0.5, 0.5) if p["posts"] == 2 else (0,))]
    out = f'<rect x="{left}" y="{top}" width="{w:.1f}" height="{h:.1f}" rx="6"/>'
    plate = slot - 4 * k   # a row mount starts 4 mm above the slots and is 60 mm tall, with strips 12 mm longer
    for x in xs:
        out += f'<rect class="faint" x="{x - 11.5 * k:.1f}" y="{plate:.1f}" width="{23 * k:.1f}" height="{60 * k:.1f}" rx="4"/>'
        out += f'<rect class="faint" x="{x - 9.5 * k:.1f}" y="{plate + 2 * k:.1f}" width="{19 * k:.1f}" height="{70 * k:.1f}"/>'
        out += keyhole(x, hole, s["hole_d"] * k, s["slot_w"] * k, s["slot_l"] * k)
        out += f'<path class="centre" d="M{x:.1f} {top - 6}V{top + h + (26 if len(xs) == 2 else 6):.1f}"/>'
    if len(xs) == 2:
        out += f'<path class="faint" d="M{xs[0] + 11.5 * k:.1f} {plate:.1f}H{xs[1] - 11.5 * k:.1f}M{xs[0] + 11.5 * k:.1f} {plate + 10 * k:.1f}H{xs[1] - 11.5 * k:.1f}"/>'
        out += across(*xs, top + h + 26, f"{p['spacing']:g} mm between centres")
    out += f'<path class="centre" d="M{left - 6} {hole:.1f}H{left + w + 6:.1f}"/>'
    out += across(left, left + w, 22, f"{p['width']:g} mm or wider")
    out += f'<path class="faint" d="M{xs[-1]:.1f} {slot:.1f}H{left + w + 22:.1f}M{left + w:.1f} {top + h:.1f}h22"/>'
    out += down(slot, top + h, left + w + 18, f"{below} mm") + f'<text x="{left + w + 27:.1f}" y="{(slot + top + h) / 2 + 22:.1f}">or more</text>'
    full = left + w + 90
    return (f'<figure><svg style="width: {full / 16:.1f}rem" viewBox="0 0 {full:.0f} {top + h + 36:.0f}" role="img" aria-label="The back of the object. {p["name"]}">{out}</svg>'
            f'<figcaption><b>{p["name"]}</b></figcaption></figure>')


def arrangement(p):
    """The type of keyhole layout, and the distance that goes with it"""
    if p["ring_d"]:
        count = {2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six"}[p["posts"]]
        return f"{count} in a twist-lock ring, {p['ring_d']:g} mm across"
    return f"Two side by side, {p['spacing']:g} mm apart"


def across(x1, x2, y, label):
    """A dimension line for a drawing, with its label above"""
    return (f'<path d="M{x1:.1f} {y:.1f}H{x2:.1f}M{x1:.1f} {y - 5:.1f}v10M{x2:.1f} {y - 5:.1f}v10"/>'
            f'<text x="{(x1 + x2) / 2:.1f}" y="{y - 9:.1f}" text-anchor="middle">{label}</text>')


def down(y1, y2, x, label):
    """The same, going down the page, with its label to the right, or below if there is no room"""
    return (f'<path d="M{x:.1f} {y1:.1f}V{y2:.1f}M{x - 5:.1f} {y1:.1f}h10M{x - 5:.1f} {y2:.1f}h10"/>'
            f'<text x="{x + 9:.1f}" y="{(y1 + y2) / 2 + 5 if y2 - y1 > 20 else y2 + 14:.1f}">{label}</text>')


def keyhole(x, y, hole, slot, length):
    """Outline of a keyhole, slot up. x, y is the middle of the round opening"""
    r, s = hole / 2, slot / 2
    neck = math.sqrt(r * r - s * s)
    return (f'<path class="hole" d="M{x - s:.1f} {y - neck:.1f}V{y - length + s:.1f}a{s:.1f} {s:.1f} 0 0 1 {slot:.1f} 0'
            f'V{y - neck:.1f}A{r:.1f} {r:.1f} 0 1 1 {x - s:.1f} {y - neck:.1f}Z"/>')


def narrowest(p):
    """The narrowest screw head the maker allows. A single size is the screw it supplies, not a limit"""
    return p["head_min"] if p["head_min"] and p["head_min"] < p["head_max"] else 0


def head_shape(p):
    """How far our post's head sticks out past its neck, and its rim. Same sum as parts.scad, with its default gaps"""
    neck = p["slot_w"] - 0.8
    full = (p["hole_d"] - 1 - neck) / 2
    room = p["max_depth"] - 0.8 - (p["wall_t"] or STAND_IN_WALL) if p["max_depth"] else p["head_t"] or 99
    least = 0 if p["max_depth"] else (narrowest(p) - neck) / 2
    return (full, 1) if full + 1 <= room else (min(full, max(room - 0.6, least)), 0.6)


def post_depth(p):
    """How deep a post goes in from the outside surface"""
    return (p["wall_t"] or STAND_IN_WALL) + 0.5 + sum(head_shape(p))


def wide(lo, hi):
    """A size range in words"""
    return "-" if hi is None else f"under {hi:g} mm" if lo is None else f"{hi:g} mm" if lo == hi else f"{lo:g} to {hi:g} mm"


def maker_screw(p):
    """What the manual says about the screw, to compare with our post"""
    lo, hi, thick = p["head_min"], p["head_max"], p["head_t"]
    head = ""
    if lo:
        head = f"Head {lo:g} mm wide" if lo == hi else f"Head {lo:g} to {hi:g} mm wide"
        head += f", {'' if lo == hi else 'up to '}{thick:g} mm thick" if thick else ""
    shaft = f"Shaft {wide(p['shaft_min'], p['shaft_max'])} wide" if p["shaft_max"] else ""
    return "<br>".join(html.escape(x) for x in (p.get("maker_screw"), shaft, head) if x)


def side_view(p):
    """Cut through one keyhole from the side of the post: the wall, the post, and the first thing it could hit"""
    wall, depth, limit = p["wall_t"] or STAND_IN_WALL, post_depth(p), p["max_depth"]
    k = 170 / max(depth + 3, limit or 0)
    slot, neck, head = p["slot_w"] / 2 * k, (p["slot_w"] / 2 - 0.4) * k, (p["slot_w"] / 2 - 0.4 + head_shape(p)[0]) * k
    half = max(head, 40) + 12
    x, y = 45, half + 35                         # x is the outside surface, y the middle of the post
    tip, shoulder, w = x + depth * k, x + (depth - head_shape(p)[1]) * k, wall * k
    under = shoulder - (head - neck)
    far = y + half
    out = "".join(f'<rect class="hole" x="{x}" y="{top:.1f}" width="{w:.1f}" height="{h:.1f}"/>'
                  for top, h in ((y - half, half - slot), (y + slot, half - slot)))
    out += f'<rect class="post" x="{x - 12}" y="{y - half:.1f}" width="8" height="{2 * half:.1f}"/>'
    out += (f'<path class="post" d="M{x - 4} {y - neck:.1f}H{under:.1f}L{shoulder:.1f} {y - head:.1f}H{tip:.1f}V{y + head:.1f}'
            f'H{shoulder:.1f}L{under:.1f} {y + neck:.1f}H{x - 4}Z"/>')
    about = "about " if not p["wall_t"] or "wall_t" in p["guessed"] else ""
    out += across(x, x + w, y - half - 12, f"wall {about}{wall:g}" if p["wall_t"] else "wall ?")
    out += across(x, tip, far + 30, f"our post, {about}{depth:.1f} deep")
    if limit:
        out += f'<path class="limit" d="M{x + limit * k:.1f} {y - half:.1f}V{far:.1f}"/>' + across(x, x + limit * k, far + 60, f"space inside, {limit:g} deep")
    elif p["clear"]:
        out += f'<path class="clear" d="M{x + p["clear"] * k:.1f} {y - half:.1f}V{far:.1f}"/>' + across(x, x + p["clear"] * k, far + 60, f"clear to {p['clear']:g}")
    return f'<svg class="side" viewBox="0 0 240 {far + (72 if limit or p["clear"] else 42):.0f}" role="img" aria-label="A post in the keyhole, from the side">{out}</svg>'


def drawings(p):
    """Two pictures of the sizes: where the keyholes are, and one keyhole close up. Each is to scale"""
    hole, slot, length = p["hole_d"], p["slot_w"], p["slot_len"] or 1.25 * p["hole_d"]
    label = {k: ("about " if k in p["guessed"] else "") + f"{p[k]:g}" for k in ("hole_d", "slot_w")}

    if p["ring_d"]:
        cx, cy, beside = 160, 125, False
        body = p["body_w"] is not None
        k = 115 / ((p["body_w"] or 1.35 * p["ring_d"]) / 2)
        r = p["ring_d"] / 2 * k
        spots = [(cx - r * math.sin(t), cy - r * math.cos(t)) for t in (2 * math.pi * i / p["posts"] for i in range(p["posts"]))]
        where = (f'<circle class="{"" if body else "guess"}" cx="{cx}" cy="{cy}" r="115"/><circle class="faint" cx="{cx}" cy="{cy}" r="{r:.1f}"/>' + "".join(f'<circle class="hole" cx="{x:.1f}" cy="{y:.1f}" r="{hole / 2 * k:.1f}"/>' for x, y in spots)
                 + across(cx - r, cx + r, cy + 5, f"{p['ring_d']:g}, through centres")
                 + (across(cx - 115, cx + 115, cy + 147, f"{p['body_w']:g}") if body else ""))
        height = 285 if body else 250
    else:
        body = has_outline(p)
        beside = not body and p["position"] and "placed" in p["position"]
        width, tall, above = ((p["body_w"], p["body_h"], p["slot_top"]) if body else
                              (1.35 * p["spacing"] + 2 * hole, max(0.6 * p["spacing"], 5 * hole), 1.5 * hole))
        k = min(270 / width, 190 / tall)
        cx, top, half = 160, 50, p["spacing"] / 2 * k
        y = top + (above + length) * k
        left, right, bottom = cx - width / 2 * k, cx + width / 2 * k, top + tall * k
        where = (f'<rect class="{"" if body else "guess"}" x="{left:.1f}" y="{top}" width="{right - left:.1f}" height="{bottom - top:.1f}" rx="{(p["body_r"] or 0 if body else hole) * k:.1f}"/>'
                 + "".join(keyhole(x, y, hole * k, slot * k, length * k) for x in (cx - half, cx + half))
                 + f'<path class="centre" d="M{cx - half:.1f} 30V{y + hole * k:.1f}M{cx + half:.1f} 30V{y + hole * k:.1f}M{cx - half - hole * k:.1f} {y:.1f}h{2 * hole * k:.1f}M{cx + half - hole * k:.1f} {y:.1f}h{2 * hole * k:.1f}"/>'
                 + across(cx - half, cx + half, 25, f"{p['spacing']:g} between centres"))
        height = bottom + 12
        if beside:
            where = where[where.index("/>") + 2:]
            height = y + hole * k + 15
        if body:
            side = f"{round((width - p['spacing']) / 2, 1):g}"
            where += (across(left, right, bottom + 32, f"{width:g}") + down(top, bottom, right + 14, f"{tall:g}")
                      + across(left, cx - half, 25, side) + across(cx + half, right, 25, side)
                      + f'<path class="faint" d="M{left:.1f} 30V{top}M{right:.1f} 30V{top}M{cx - half:.1f} {top + above * k:.1f}h45"/>'
                      + down(top, top + above * k, cx - half + 38, f"{above:g}" + (", edge to slot" if half > 100 else "")))
            height = bottom + 45

    k = min(80 / hole, 150 / (hole / 2 + length))
    x, y = 95, 45 + length * k
    # the post, with the default gaps: the head goes in at the opening, then the neck slides to the end of the slot
    neck = (slot / 2 - 0.4) * k
    head = neck + head_shape(p)[0] * k
    neck_l = min(6 * k, 2 * math.sqrt(((hole / 2 - 0.5) * k) ** 2 - neck * neck))
    end = y - length * k
    close = (keyhole(x, y, hole * k, slot * k, length * k)
             + ("" if p["screws_only"] else f'<circle class="faint" cx="{x}" cy="{y:.1f}" r="{head:.1f}"/>'
                f'<rect class="post" x="{x - neck:.1f}" y="{end:.1f}" width="{2 * neck:.1f}" height="{neck_l:.1f}" rx="{neck:.1f}"/>')
             + across(x - slot / 2 * k, x + slot / 2 * k, 32, f"slot {label['slot_w']} wide")
             + across(x - hole / 2 * k, x + hole / 2 * k, y + hole / 2 * k + 32, f"opening {label['hole_d']}"))
    edge = x + hole / 2 * k
    close += f'<path class="centre" d="M{x - hole / 2 * k - 8:.1f} {y:.1f}H{edge + 8:.1f}M{x} {y - 12:.1f}V{y + hole / 2 * k + 8:.1f}"/>'
    if p["slot_len"]:
        # opening + slot = the whole keyhole, all of which can be measured from the outside
        lip = y - hole / 2 * k
        close += (f'<path class="faint" d="M{x + slot / 2 * k:.1f} {end:.1f}H{edge + 110:.1f}M{x} {lip:.1f}H{edge + 14:.1f}'
                  f'M{x} {y + hole / 2 * k:.1f}H{edge + 110:.1f}"/>')
        back = x - hole / 2 * k - 16
        close += (f'<path class="faint" d="M{x - slot / 2 * k:.1f} {end:.1f}H{back:.1f}"/>'
                  f'<path d="M{back:.1f} {end:.1f}V{y:.1f}M{back - 5:.1f} {end:.1f}h10M{back - 5:.1f} {y:.1f}h10"/>'
                  f'<text x="{back - 9:.1f}" y="{(end + y) / 2 + 5:.1f}" text-anchor="end">{length:g}</text>')
        close += down(end, lip, edge + 14, f"slot {round(length - hole / 2, 1):g} long")
        close += down(end, y + hole / 2 * k, edge + 110, f"{round(length + hole / 2, 1):g} total")
    tall = y + hole / 2 * k + 45
    notes = ["Sizes in mm, seen from the back as it hangs. Close up, our printed post goes in at the dashed circle and ends up at the teal part."
             if p["spacing"] else "Sizes in mm, seen from the back. Close up, our printed post goes in at the dashed circle and slides to the teal part."]
    notes.insert(1, "Thin red lines mark the middle of each round opening.")
    if beside:
        notes.append("The object is not drawn. We know these keyholes are along one side of it, but not its sizes.")
    elif not body:
        notes.append("The dashed outline is only a sketch, not the real size or position. See “Where the keyholes sit” below for what we know.")
    if p["max_depth"]:
        notes.append("The thick red line is the first thing inside that our post could hit, so the post must be shorter than that.")
    if p["guessed"]:
        notes.append("“About” sizes are worked out from the screw, not measured.")
    elif p["clear"] and not p["screws_only"]:
        notes.append("The orange line is how far the maker's own screw reaches, so it is clear up to there.")
    if not p["slot_len"]:
        notes.append("Slot length is not known, so it is only a sketch.")
    side = "" if p["screws_only"] else f"<figure>{side_view(p)}<figcaption>Our post (teal), from the side</figcaption></figure>"
    if p["screws_only"]:
        notes[0] = "Sizes in mm, seen from the back as it hangs."
    return f"""<div class="drawings">
<figure><svg viewBox="0 0 350 {height:.0f}" role="img" aria-label="Where the keyholes are">{where}</svg><figcaption>Where the keyholes are</figcaption></figure>
<figure><svg class="close" viewBox="0 0 295 {tall:.0f}" role="img" aria-label="One keyhole close up">{close}</svg><figcaption>One keyhole, close up</figcaption></figure>
{side}
</div>
<p><small>{" ".join(notes)}</small></p>"""


def paper_guide(p):
    """A4 landscape page, true size, with a line to check the printer did not rescale it."""
    cx, cy = 148.5, 100
    if p["ring_d"]:
        r = p["ring_d"] / 2
        turns = [2 * math.pi * i / p["posts"] for i in range(p["posts"])]
        points = [(cx - r * math.sin(t), cy - r * math.cos(t)) for t in turns]
        guide = f'<circle cx="{cx}" cy="{cy}" r="{r:g}" stroke-dasharray="3 2"/>'
        keep = "Keep the top cross above the centre."
    else:
        points = [(cx - p["spacing"] / 2, cy), (cx + p["spacing"] / 2, cy)]
        guide = f'<path d="M{points[0][0]:g} {cy}H{points[1][0]:g}" stroke-dasharray="3 2"/>'
        keep = "Keep the dashed line level."
    cross = "".join(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="4"/><path d="M{x - 9:.3f} {y:.3f}h18M{x:.3f} {y - 9:.3f}v18"/>'
                    for x, y in points)
    name = html.escape(p["name"])
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><title>{name} drilling template</title>
<style>@page{{size:A4 landscape;margin:0}}body{{margin:0}}svg{{display:block}}</style>
<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="209mm" viewBox="0 0 297 209"
 fill="none" stroke="#000" stroke-width=".3">
{guide}{cross}
<path d="M98.5 186h100M98.5 182v8M198.5 182v8"/>
<g fill="#000" stroke="none" font-family="sans-serif" text-anchor="middle">
<text x="148.5" y="15" font-size="7">{name}</text>
<text x="148.5" y="22" font-size="4.5">Screws: {arrangement(p)}. Measure your own unit first: makers change this between versions.</text>
<text x="148.5" y="180" font-size="4.5">This line must measure exactly 100 mm. If not, print at 100% scale.</text>
<text x="148.5" y="197" font-size="4">{keep} Put a screw at each cross. {REPO}</text>
</g></svg></html>
"""


def tested(p):
    return any(c["made"] == "mount" and c["result"] == "fits" for c in p["reports"])


def ready(p):
    """Whether the mount is good enough to offer as an STL"""
    return p["wall_t"] is not None and (p["basis"] == "measured" or tested(p))


def status(p):
    return (("tested", "Printed and fits") if tested(p) else
            ("measured", "Measured, not printed") if p["basis"] == "measured" else
            ("manual", "From the manual, not tried"))


def parse_link(text):
    """URL | name | description, where the last two are optional"""
    url, name, about = (*[part.strip() for part in text.split("|")], "", "")[:3]
    return url, name or urlparse(url).netloc.removeprefix("www."), about


def anchors(links, describe=False):
    out = []
    for url, name, about in map(parse_link, links):
        note = f"<small>{html.escape(about)}</small>" if describe and about else ""
        out.append(f'<a href="{html.escape(url)}">{html.escape(name)}</a>{note}')
    return ("<br>" if describe else ", ").join(out)


MENU = (("./", "Browse"), ("custom.html", "Make your own"), ("howto.html", "How to"), ("contribute.html", "Contribute"))


def page(title, body, here, up=""):
    menu = "".join(f'<a href="{up}{href}"{" aria-current=page" if href == here else ""}>{name}</a>' for href, name in MENU)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><link rel="stylesheet" href="{up}style.css"></head><body>
<nav><b>keyhole-mounts</b>{menu}<a href="{REPO}">GitHub</a></nav>
{body}<footer><a href="{up}about.html">About this project, and how AI was used</a> | <a href="{up}alternatives.html">Alternatives</a> | <a href="{up}positions.html">Where keyholes sit</a> | <a href="{up}screws.html">Screws makers ask for</a> | <a href="{up}spacings.html">Common spacings</a> | <a href="{up}recommended.html">Recommended keyhole</a> | <a href="{up}single.html">Single keyhole mounts</a></footer></body></html>
"""


def layout_icon(p):
    """A small picture of how the keyholes are arranged. Distances are to scale between products.
    The keyholes are all drawn the same, larger than life, as few of their sizes are known"""
    k, r, slot = 0.5, 4.5, 4.5   # k is pixels per mm
    if p["ring_d"]:
        ring = p["ring_d"] / 2 * k
        c = ring + r + 1
        out = f'<circle class="faint" cx="{c:g}" cy="{c:g}" r="{ring:g}"/>'
        for i in range(p["posts"]):
            def at(radius, turn):
                a = math.radians(90 + i * 360 / p["posts"] + turn)
                return f"{c + radius * math.cos(a):.1f} {c + radius * math.sin(a):.1f}"
            out += f'<path d="M{at(ring, 0)}A{ring:g} {ring:g} 0 0 1 {at(ring, 40)}" stroke-width="{slot}"/><circle class="dot" cx="{at(ring, 0).split()[0]}" cy="{at(ring, 0).split()[1]}" r="{r}"/>'
        w = h = 2 * c
    else:
        w, h = p["spacing"] * k + 2 * r + 2, 19
        out = "".join(f'<path d="M{x:g} 13.5V3.5" stroke-width="{slot}"/><circle class="dot" cx="{x:g}" cy="13.5" r="{r}"/>' for x in (r + 1, w - r - 1))
    return f'<svg class="layout" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" aria-hidden="true">{out}</svg>'


def index(products):
    rows = ""
    for p in products:
        css, label = status(p)
        what = "3D print" if p["kind"] == "print" else "Product"
        where = f": {anchors(p['link'])}" if p["link"] else ""
        rows += f"""<tr data-maker="{html.escape(p.get("maker", ""))}" data-category="{p["category"]}"><td><a href="products/{p["id"]}/"><img class="thumb" loading="lazy" alt="" src="products/{p["id"]}/{p["id"]}-{p["main"]}.png"></a></td>
<td><a href="products/{p["id"]}/"><b>{html.escape(p["name"])}</b></a><small>{what}{where}</small></td>
<td>{layout_icon(p)}{arrangement(p)}</td>
<td><span class="tag {css}">{label}</span>{"<small>Screws only</small>" if p["screws_only"] else ""}</td>
<td><a href="products/{p["id"]}/">3D preview and downloads</a></td></tr>
"""
    names = sorted({p["maker"] for p in products if "maker" in p}, key=str.lower)
    makers = "".join(f"<option>{html.escape(m)}</option>" for m in names)
    used = {p["category"] for p in products}
    categories = "".join(f'<option value="{k}">{v}</option>' for k, v in CATEGORIES.items() if k in used)
    return page("keyhole-mounts", f"""<h1>Ready-made mounts</h1>
<p>Wall mounts for things with keyhole slots. Hang them on adhesive strips, or use a drill guide for screws.
<b>Only one keyhole?</b> Get a <a href="single.html">single mount</a>, which does not depend on the product.
Not listed? <a href="custom.html">Make your own</a>, or see <a href="alternatives.html">alternatives</a> such as Skadis hangers.</p>
<p><b>Measure your own unit first.</b> Most sizes come from manuals, and makers change the spacing between
hardware versions of the same model. Nothing here is load tested, and power boards should not hang on adhesive strips.</p>
<p class="find"><label>Find a product<br><input id="q" type="search" autocomplete="off"></label>
<label>Type of thing<br><select id="category" autocomplete="off"><option value="">Everything</option>{categories}</select></label>
<label>Maker<br><select id="maker" autocomplete="off"><option value="">All makers</option>{makers}</select></label></p>
<div class="wrap"><table><thead><tr><th>Mount</th><th>Hangs</th><th>Keyholes</th><th>Status</th><th>Files</th></tr></thead><tbody>
{rows}</tbody></table></div>
<script>
const search = document.querySelector("#q"), maker = document.querySelector("#maker"), category = document.querySelector("#category")
search.oninput = maker.oninput = category.oninput = () => document.querySelectorAll("tbody tr").forEach(tr => tr.hidden =
  !tr.textContent.toLowerCase().includes(search.value.trim().toLowerCase()) || (maker.value && tr.dataset.maker !== maker.value) || (category.value && tr.dataset.category !== category.value))
</script>
<p><a href="screws.html">Compare the screws makers ask for</a> | <a href="spacings.html">Common spacings</a> | <a href="keyhole-mounts.rec">All data as a recfile</a></p>
""", here="./")




def sits(position, key, first, last):
    """In words, where a percentage puts the keyholes. Within 2% of the middle is centred, as pictures are no better than that"""
    if key not in position:
        return position["placed"] if key == "across" and "placed" in position else "Not known"
    percent = float(position[key])
    off = abs(percent - 50)
    where = "Centred" if off <= 2 else "Partly centred" if off <= 15 else first if percent < 50 else last
    return f"{where} ({percent:.0f}%)"


METHOD = {"cad": "Its CAD file", "drawing": "Scaled from a drawing", "photo": "From a photo"}


def evidence(p):
    """How we know where the keyholes sit, in enough detail to repeat it"""
    c, e = p["position"], html.escape
    if not c:
        return "<p>Not known. If you have one, <a href=\"../../contribute.html\">measure it for us</a>.</p>"
    link = anchors([c["source"]], describe=True) + (f"<small>Page {e(c['page'])}</small>" if "page" in c else "")
    rows = [("Across", sits(c, "across", "To the left", "To the right")), ("Down", sits(c, "down", "Near the top", "Near the bottom")), ("How we know", METHOD[c["method"]]), ("Source", link),
            ("Measured", e(c["measured"])), ("Check", e(c["check"]))] + ([("Limits", e(c["limits"]))] if "limits" in c else [])
    return '<table class="facts">' + "".join(f"<tr><th>{k}</th><td>{v}</td></tr>\n" for k, v in rows) + "</table>"


def positions(products):
    """Every product whose keyhole position we have evidence for"""
    rows = "".join(f'<tr><td><a href="products/{p["id"]}/">{html.escape(p["name"])}</a></td><td>{sits(p["position"], "across", "To the left", "To the right")}</td>'
                   f'<td>{sits(p["position"], "down", "Near the top", "Near the bottom")}</td><td>{METHOD[p["position"]["method"]]}</td></tr>\n' for p in products if p["position"])
    return f"<tr><th>Product</th><th>Across</th><th>Down</th><th>How we know</th></tr>\n{rows}"


def same_spacing(products):
    """Products grouped by the distance between their keyholes, nearest first. Up to 0.2 mm apart counts as the same"""
    groups = []
    for p in sorted((p for p in products if p["spacing"]), key=lambda p: p["spacing"]):
        if groups and p["spacing"] - groups[-1][0]["spacing"] <= 0.2:
            groups[-1].append(p)
        else:
            groups.append([p])
    return groups


def spacings(products):
    """The spacings that more than one product uses, smallest first. Each kind of keyhole gets its own line"""
    rows = ""
    for group in same_spacing(products):
        if len(group) < 2:
            continue
        lines = {}
        for p in group:
            known = "hole_d" not in p["guessed"]
            hole = f"{p['hole_d']:g} mm, slot {p['slot_w']:g} mm"
            depth = f"{p['max_depth']:g} mm" if p["max_depth"] else f"At least {p['clear']:.2g} mm" if p["clear"] else "Not known"
            lines.setdefault((p.get("maker", ""), hole if known else f"<i>{hole}</i>", depth), []).append(p)
        makers = len({maker for maker, _, _ in lines})
        first = "".join(f'<td rowspan="{len(lines)}">{x}</td>' for x in (wide(group[0]["spacing"], group[-1]["spacing"]), f"<b>{makers}</b>" if makers > 1 else makers, len(group)))
        for (maker, hole, depth), ps in lines.items():
            names = ", ".join(f'<a href="products/{p["id"]}/">{html.escape(p["product"])}</a>' for p in ps)
            rows += f"<tr>{first}<td><b>{html.escape(maker)}</b> {names}</td><td>{hole}</td><td>{depth}</td></tr>\n"
            first = ""
    return f"<tr><th>Spacing</th><th>Makers</th><th>Products</th><th>Which</th><th>Round hole and slot</th><th>Depth</th></tr>\n{rows}"


# Metric screws: thread, then head width, width across the corners and thickness, at most.
# Pan heads are ISO 7045, with DIN 7985 for the thickness of M3.5. Hex heads are ISO 4017. Countersunk heads are ISO 7046
PAN = ((2, 4, 4, 1.6), (2.5, 5, 5, 2.1), (3, 5.6, 5.6, 2.4), (3.5, 7, 7, 2.7), (4, 8, 8, 3.1), (5, 9.5, 9.5, 3.7), (6, 12, 12, 4.6))
HEX = ((2, 4, 4.32, 1.4), (2.5, 5, 5.45, 1.7), (3, 5.5, 6.01, 2), (3.5, 6, 6.58, 2.4), (4, 7, 7.66, 2.8), (5, 8, 8.79, 3.5), (6, 10, 11.05, 4))
CSK = ((2, 3.8, 3.8, 1.2), (2.5, 4.7, 4.7, 1.5), (3, 5.5, 5.5, 1.65), (3.5, 7.3, 7.3, 2.35), (4, 8.4, 8.4, 2.7), (5, 9.3, 9.3, 2.7), (6, 11.3, 11.3, 3.3))


def likely_shaft(p):
    """Our estimate of the screw's shaft width, for a manual that does not give one: thinnest, widest and how we got it"""
    reading = float(p["screw"][1:])
    if "slot_w" not in p["guessed"]:
        return None, round(max(p["slot_w"] - 0.5, reading), 1), "from the slot"   # TP-Link leaves 0.5 mm on the AX21
    if p["head_min"]:
        return p["head_min"] / 2, p["head_max"] / 2, "from the head"   # as on the GS1200
    return reading, reading, "from similar screws"


def iso_screws(p):
    """The metric screws that fit, by shaft and, where we know its limits, by head"""
    if p["shaft_max"]:
        thin, fat = p["shaft_min"], p["shaft_max"]
        fat += 0.2 if thin else -0.1   # M3 is as good as a 2.9 mm screw, and M5 as a No. 10. But "under 4 mm" rules out M4
    else:
        thin, fat, _ = likely_shaft(p)
    real = "hole_d" not in p["guessed"]
    lo, hi = p["head_min"] or (p["slot_w"] if real else None), p["head_max"] or (p["hole_d"] if real else None)
    if lo and lo == hi:
        lo -= 0.5   # one size is the screw in the box, not a limit
    shafts = [f"M{s[0]:g}" for s in PAN if (thin or 0) - 0.2 <= s[0] <= fat]
    thickest, why = p["head_t"] or 99, ""
    if not lo:
        # Heads of one type are the same size on a metric screw as on a tapping screw of that shaft.
        # So the head of the biggest screw the maker allows goes in, and anything no bigger does too
        theirs = CSK if "countersunk" in p.get("maker_screw", "") else PAN
        _, lo, hi, thickest = next(s for s in theirs if f"M{s[0]:g}" == shafts[-1])
        lo, why = 0, "Likely, from the maker's shaft width" if p["shaft_max"] else "Maybe, as the shaft is our estimate too"
    fits = {}
    for name, sizes in (("Pan", PAN), ("Hex", HEX), ("Countersunk", CSK)):
        fits[name] = [f"M{d:g}" for d, flats, corners, thick in sizes if f"M{d:g}" in shafts and flats >= lo and corners <= hi and thick <= thickest]
    if not any(fits.values()):
        return f"None<small>{' or '.join(shafts)} by shaft, but the heads are the wrong size</small>"
    if why:
        return "<br>".join(f"{k}: " + (f"<i>{', '.join(v)}</i>" if v else "not sure") for k, v in fits.items()) + f"<small>{why}</small>"
    return "<br>".join(f"{k}: {', '.join(v) or 'none'}" for k, v in fits.items())


def screws(products):
    """What the makers' manuals say about screws. Products with the same instructions share a row"""
    groups = {}
    for p in products:
        if p["basis"] == "manual":
            says = tuple(p.get(k) for k in ("maker_screw", "shaft_min", "shaft_max", "head_min", "head_max", "head_t", "screw_gap", "screw_out"))
            guess = None if p["shaft_max"] else likely_shaft(p)
            groups.setdefault((p.get("maker", ""), says, guess, iso_screws(p)), []).append(p)

    def mm(x):
        return "-" if x is None else f"{x:g} mm"

    rows = ""
    for (maker, says, guess, iso), group in groups.items():
        names = ", ".join(f'<a href="products/{p["id"]}/">{html.escape(p["product"])}</a>' for p in group)
        screw, thin, fat, lo, hi, thick, gap, out = says
        shaft = f"<i>{'Up to' if guess[0] is None else 'About'} {wide(guess[0] or guess[1], guess[1])}</i><small>Our estimate, {guess[2]}</small>" if guess else wide(thin, fat).capitalize()
        rows += (f"<tr><td><b>{html.escape(maker)}</b><small>{names}</small></td><td>{html.escape(screw or '-')}</td>"
                 f"<td>{iso}</td><td>{shaft}</td><td>{wide(lo, hi)}</td><td>{mm(thick)}</td><td>{mm(gap)}</td><td>{mm(out)}</td></tr>\n")
    return "<tr><th>Product</th><th>What the maker says</th><th>ISO screws that fit</th><th>Shaft width</th><th>Head width</th><th>Head thickness, at most</th><th>Wall to back of head</th><th>Wall to front of head</th></tr>\n" + rows


def button(p, what, name):
    return (f'<p><a class="button" href="{p["id"]}-{what}.3mf" download>Download the {name} (3MF)</a>'
            f'<small>For PrusaSlicer, with {WALLS} walls already set. In another slicer, set {WALLS} walls yourself.</small></p>')


def others(p, what, *kinds):
    """Links to the other formats of a part"""
    return ", ".join(f'<a href="{p["id"]}-{what}.{kind}" download>{".scad" if kind == "scad" else kind.upper()}</a>'
                       for kind in kinds)


def product_page(p):
    e = html.escape
    css, label = status(p)

    def size(k):
        return "Not known, measure yours" if p[k] is None else f"{p[k]:g} mm"

    facts = [("Keyholes", arrangement(p)), ("How it goes on", "Push on and twist" if p["ring_d"] else "Hang and let it drop")]
    if "screw" in p:
        facts.append(("Suits a screw about", f"{p['screw']}<small>Our reading</small>"))
    facts.append(("Screw the maker asks for", maker_screw(p) or "Not recorded"))
    for k, name in (("screw_gap", "Wall to back of its head"), ("screw_out", "Wall to front of its head")):
        if p[k]:
            feet = f"<small>Includes the object's {p['standoff']:g} mm feet</small>" if k == "screw_out" and p["standoff"] else ""
            facts.append((name, f"{p[k]:g} mm, from the manual{feet}"))
    if not p["screws_only"]:
        facts.append(("Our printed post's head", f"{p['slot_w'] - 0.8 + 2 * head_shape(p)[0]:.1f} mm wide, {sum(head_shape(p)):.1f} mm thick"))
    if has_outline(p):
        corners = f", {p['body_r']:g} mm corners" if p["body_r"] else ""
        facts += [("Object, width x height", f"{p['body_w']:g} x {p['body_h']:g} mm{corners}"), ("Top edge to the slots", size("slot_top"))]
    if p["ring_d"] and p["body_w"]:
        facts.append(("Object", f"{p['body_w']:g} mm across"))
    facts += [("Round opening", size("hole_d")), ("Slot width", size("slot_w")), ("Wall thickness at the keyhole", "About " * ("wall_t" in p["guessed"]) + size("wall_t")),
              *([] if p["screws_only"] else [("Our printed post reaches", f"{post_depth(p):.1f} mm in from the outside" + ("" if p["wall_t"] else f", if the wall is {STAND_IN_WALL} mm"))]),
              ("Space inside the object", f"{p['max_depth']:g} mm from the outside before anything is hit" if p["max_depth"] else f"At least {p['clear']:g} mm, from the screw the manual asks for. Check yours" if p["clear"] else "Not known, check yours")]
    if p["slot_len"]:
        facts += [("Slot length", f"{round(p['slot_len'] - p['hole_d'] / 2, 1):g} mm past the opening, {p['slot_len']:g} mm from its middle"),
                  ("Whole keyhole", f"{round(p['slot_len'] + p['hole_d'] / 2, 1):g} mm long")]
    if p["standoff"]:
        facts.append(("Held off the plate by", size("standoff")))
    if p["link"]:
        facts.append(("Get the 3D print" if p["kind"] == "print" else "Product page", anchors(p["link"], describe=True)))
    if p["size_source"]:
        read = f"<small>Last read {html.escape(p['checked'])}</small>" if "checked" in p else ""
        facts.append(("Sizes from", anchors(p["size_source"], describe=True) + read))
    table = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>\n" for k, v in facts)

    if p["screws_only"]:
        main = (f'<p><a class="button" href="{p["id"]}-guide.stl" download>Download the drill guide (STL)</a></p>\n'
                '<p class="warn"><b>Screws only.</b> This is too heavy, or pulls too hard, for adhesive strips, so we do not offer a strip mount for it.</p>')
        rest = ""
    elif ready(p):
        main = button(p, "mount", "mount") + "\n<p>Print the fit test below first, to check the post slides in.</p>"
        rest = (f'<li>Fit test: {others(p, "test", "3mf", "stl", "scad")}</li>\n'
                f'<li>Mount: {others(p, "mount", "stl", "scad")}</li>')
    else:
        why = ("The wall thickness is not known, so these files use a stand-in. Measure yours and set <code>wall_t</code> in the mount .scad."
               if p["wall_t"] is None else "Nobody has checked these sizes on a real one. If it fits, make the mount from its .scad.")
        main = button(p, "test", "fit test") + f"\n<p>Start with this one. {why}</p>"
        rest = (f'<li>Mount, with sizes filled in: {others(p, "mount", "scad")}</li>\n'
                f'<li>Fit test: {others(p, "test", "stl", "scad")}</li>')

    if not p["max_depth"] and not p["screws_only"]:
        known = ""
        if p["clear"]:
            known = f"The maker's own screw reaches about {p['clear']:g} mm in, so that much is clear. "
        main += (f"\n<p><b>Check the depth first.</b> {known}Our printed post goes about {post_depth(p):.1f} mm in from the outside. Make sure there is no display, "
                 "battery or circuit board that close behind the keyhole.</p>")
        thick = sum(head_shape(p))
        clear = any(c.get("touched") == "no" for c in p["reports"])
        if p["head_t"] and thick > p["head_t"] + 0.1 and not clear:   # less than half a layer over does not matter
            main += (f"\n<p class=\"warn\"><b>Our post's head is a little thicker than the maker recommends:</b> {thick:.1f} mm, where the manual says "
                     f"{p['head_t']:g} mm. It may still fit, as that is a recommendation and not the space inside, but nobody has checked. "
                     f"Push the fit test in gently and stop if it touches anything. Then <a href=\"../../contribute.html?product={p['id']}\">tell us what happened</a>.</p>")
    outline = outline_view = ""
    if has_outline(p) and not p["screws_only"]:
        below = MOUNT_DROP - (p["body_h"] - p["slot_top"])
        if below > 0:
            main += f"\n<p><b>The mount is taller than this object.</b> It would show about {below:.0f} mm below it, and the strip tabs a little more.</p>"
    if has_outline(p) and not p["screws_only"]:
        wide = f" It is {p['body_w']:g} mm wide, so check that it fits your printer." if p["body_w"] > 200 else ""
        outline = f'<li>Outline: {others(p, "outline", "stl", "scad")}<small>Optional. Slips over the posts to show where it will hang, so you can get it level. Lift it off after.{wide}</small></li>\n'
        outline_view = f' <button data-src="{p["id"]}-outline.stl">Outline</button>'
    pairs = 1 if p["ring_d"] else p["posts"]
    strips = f"{pairs} pair{'s' if pairs > 1 else ''} ({2 * pairs} strips)"
    small = "" if p["ring_d"] else "<small>Hanging something light? The same number of small pairs (16 x 54 mm) fits too. 3M rates those at up to 450 g a pair.</small>"
    screw = f", about {p['screw']} or {INCH[p['screw']]}" if "screw" in p else ""
    feet = ", feet included" if p["standoff"] else ""
    behind = (f" The manual leaves {p['screw_gap']:g} mm behind the head." if p["screw_gap"] else
              f" The manual leaves {p['screw_out']:g} mm sticking out, with the head{feet}." if p["screw_out"] else
              f" Leave about {p['wall_t'] + 0.5:g} mm behind the head." if p["wall_t"] else "")
    screws_need = f"""{p["posts"]} pan head screws{screw}, {"into wood, or with" if p["screws_only"] else "with"} wall plugs to suit your wall.
<small>To fit this keyhole, the head must be under {p["hole_d"]:g} mm wide and the thread under {p["slot_w"]:g} mm.{behind}</small>"""
    if p["screws_only"]:
        views = f'<button data-src="{p["id"]}-guide.stl">Drill guide</button>'
        needs = f"<ul><li>The drill guide or paper template</li>\n<li>{screws_need}</li></ul>"
    else:
        views = (f'<button data-src="{p["id"]}-mount.stl">Strip mount</button> <button data-src="{p["id"]}-test.stl">Fit test</button>{outline_view} '
                 f'<button data-src="{p["id"]}-guide.stl">Drill guide</button>')
        needs = f"""<p>Either strips <b>or</b> screws:</p>
<ul><li><b>Strips:</b> the mount, and {strips} of Command medium picture hanging strips (19 x 70 mm).{small}</li>
<li><b>Screws:</b> the drill guide or paper template, and {screws_need}</li></ul>"""
    reports = "".join(
        f"<li><b>{e(c['made'].replace('_', ' '))}: {e(c['result'].replace('_', ' '))}</b>, {e(c['date'])}"
        + "".join(f"<small>{'post touched something inside' if k == 'touched' else e(k.replace('_', ' '))}: {e(c[k])}</small>"
                  for k in ("by", "hw_version", "touched", "settings", "printer", "material", "notes") if k in c) + "</li>\n"
        for c in p["reports"])
    return page(f"{p['name']} - keyhole-mounts", f"""<h1>{e(p["name"])}</h1>
<p><span class="tag {css}">{label}</span></p>
<p>{e(p.get("notes", ""))}</p>
{main}
<div class="view"><div id="view" data-src="{p["id"]}-{p["main"]}.stl"></div>
<p>{views}
<small>Drag to turn, scroll or pinch to zoom.</small></p></div>
<h2>Other files</h2>
<ul>{rest}
{outline}<li>Drill guide, for screws: {others(p, "guide", "stl", "scad")}</li>
<li><a href="{p["id"]}-paper.html">Paper drilling template</a>, for screws (A4, print at 100%)</li></ul>
<p>Print with 0.2 mm layers, <b>{WALLS} walls</b> and no supports. Use the STL in any slicer, or the .scad to change sizes.</p>
<h2>What you need</h2>
{needs}
<p><a href="../../howto.html">How to print and hang it</a></p>
<h2>Sizes</h2>
{drawings(p)}
<table class="facts">{table}</table>
<h2>Where the keyholes sit</h2>
{evidence(p)}
<h2>Reports</h2>
{f"<ul>{reports}</ul>" if reports else "<p>None yet.</p>"}
<p><a href="../../contribute.html?product={p["id"]}">Report whether it fits</a></p>
<script type="importmap">{{"imports": {{"three": "{THREE}/build/three.module.js", "three/addons/": "{THREE}/examples/jsm/"}}}}</script>
<script type="module" src="../../viewer.js"></script>
""", here="", up="../../")


def site(products):
    shutil.rmtree(SITE, ignore_errors=True)
    for p in products + recommended() + singles():
        folder(p).mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(os.cpu_count()) as pool:   # OpenSCAD is the slow part, so run a few at once
        list(pool.map(make_all, products))
        list(pool.map(make_recommended, recommended()))
        list(pool.map(make_single, singles()))
    for p in products:
        thumbnail(folder(p) / f"{p['id']}-{p['main']}.scad")
        (folder(p) / "index.html").write_text(product_page(p), encoding="utf-8")
        (folder(p) / f"{p['id']}-paper.html").write_text(paper_guide(p), encoding="utf-8")
    options = "".join(f'<option value="{p["id"]}">{html.escape(p["name"])}</option>' for p in products)
    screw_rows = screws(products)
    iso_heads = "".join(f"<tr><td>M{a[0]:g}</td><td>{a[1]:g} mm</td><td>{a[3]:g} mm</td><td>{b[1]:g} mm, {b[2]:g} across the corners</td><td>{b[3]:g} mm</td><td>{c[1]:g} mm</td><td>{c[3]:g} mm</td></tr>\n" for a, b, c in zip(PAN, HEX, CSK))
    presets = "".join(f"<tr><td>{name}</td><td>{hole:g}</td><td>{slot:g}</td></tr>\n" for name, (hole, slot) in SCREWS.items())
    for name, title in (("custom", "Make your own"), ("howto", "How to"), ("about", "About"), ("alternatives", "Alternatives"), ("positions", "Where keyholes sit"), ("screws", "Screws makers ask for"), ("spacings", "Common spacings"), ("recommended", "Recommended keyhole"), ("single", "Single keyhole mounts"), ("contribute", "Contribute")):
        body = (ROOT / "web" / f"{name}.html").read_text(encoding="utf-8")
        for mark, value in (("@REPO@", REPO), ("@OPTIONS@", options), ("@SCREWS@", presets), ("@CATEGORIES@", "".join(f'<option value="{k}">{v}</option>' for k, v in CATEGORIES.items())), ("@POSITIONS@", positions(products)),
                            ("@MAKER_SCREWS@", screw_rows), ("@ISO_HEADS@", iso_heads), ("@SINGLE_HOLES@", single_holes()), ("@SINGLE_STRIPS@", single_strips()), ("@SINGLE_MOUNTS@", single_mounts()), ("@SPACINGS@", spacings(products)), ("@RECOMMENDED@", "\n".join(recommended_view(p) for p in recommended()))):
            body = body.replace(mark, value)
        (SITE / f"{name}.html").write_text(page(f"{title} - keyhole-mounts", body, here=f"{name}.html"), encoding="utf-8")
    (SITE / "index.html").write_text(index(products), encoding="utf-8")
    (SITE / "keyhole-mounts.rec").write_text(all_records(), encoding="utf-8")
    shutil.copy(ROOT / "web" / "style.css", SITE)
    shutil.copy(ROOT / "web" / "viewer.js", SITE)
    for model in MODELS:
        (SITE / f"{model}.scad").write_text(standalone(model), encoding="utf-8")
        thumbnail(SITE / f"{model}.scad")


def main():
    command = sys.argv[1] if len(sys.argv) == 2 else ""
    if command == "rec":
        print(all_records(), end="")
    elif command == "site":
        site(load())
    else:
        sys.exit(__doc__)


main()
