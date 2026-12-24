#!/usr/bin/env python3
"""products/ and confirmations/ -> presets in keyhole_mount.scad -> STLs and web page

  build.py rec     print every record as one recfile, for recsel or recfix
  build.py sync    update the presets in keyhole_mount.scad
  build.py site    sync, then render everything into site/  (needs openscad)
"""
import html, math, os, re, shutil, subprocess, sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).parent
SCAD = ROOT / "keyhole_mount.scad"
SITE = ROOT / "site"
REPO = "https://github.com/mofosyne/keyhole-mounts"
THREE = "https://cdn.jsdelivr.net/npm/three@0.188.0"
OPENSCAD = os.environ.get("OPENSCAD", "openscad")
LISTS = ("link", "size_source")   # fields that can repeat
COLUMNS = ("id", "posts", "spacing", "ring_d", "screw", "hole_d", "slot_w", "slot_len", "wall_t", "standoff")   # preset table
SIZES = ("posts", "spacing", "ring_d", "hole_d", "slot_w", "slot_len", "wall_t", "standoff")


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
        if re.search(r'[,:\[\]"\\\n]', p["product"]):
            sys.exit(f'{path}: product cannot contain , : [ ] \\ or "')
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
        p["reports"] = []
        products[p["id"]] = p
    for path in files("confirmations")[1:]:
        c = read(path)
        if c.get("product") not in products:
            sys.exit(f"{path}: no product with id {c.get('product')}")
        products[c["product"]]["reports"].append(c)
    return sorted(products.values(), key=lambda p: p["product"].lower())


def all_records():
    return "\n\n".join(p.read_text(encoding="utf-8").strip() for p in files("products") + files("confirmations")) + "\n"


def sync(products):
    def scad(value):
        return "undef" if value is None else f"{value:g}" if isinstance(value, (int, float)) else f'"{value}"'

    menu = ", ".join(f"{p['id']}:{p['product']}" for p in products)
    table = "".join("    [" + ", ".join(scad(p.get(k)) for k in COLUMNS) + "],\n"
                    for p in products)
    text = SCAD.read_text(encoding="utf-8")
    text = re.sub(r'(?m)^(product = "\w+"; // ).*$', lambda m: f"{m[1]}[{menu}]", text)
    text = re.sub(r"(?s)(// BEGIN PRODUCTS\n).*(// END PRODUCTS)",
                  lambda m: f"{m[1]}products = [\n{table}];\n{m[2]}", text)
    SCAD.write_text(text, encoding="utf-8")


def render(out, make, product):
    subprocess.run([OPENSCAD, "-o", str(out), "-D", f'make="{make}"', "-D", 'size_from="product"',
                    "-D", f'product="{product}"', str(SCAD)], check=True)


def arrangement(p):
    return f"{p['posts']} on a {p['ring_d']:g} mm ring" if p["ring_d"] else f"{p['spacing']:g} mm apart"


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
    name = html.escape(p["product"])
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


def missing(p):
    return [name for k, name in (("slot_len", "slot length"), ("wall_t", "wall thickness")) if p[k] is None]


def has_mount_stl(p):
    return not missing(p) and (p["basis"] == "measured" or tested(p))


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


def page(title, body, up=""):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><link rel="stylesheet" href="{up}style.css"></head><body>
{body}</body></html>
"""


def index(products):
    rows = ""
    for p in products:
        css, label = status(p)
        what = "3D print" if p["kind"] == "print" else "Product"
        where = f": {anchors(p['link'])}" if p["link"] else ""
        rows += f"""<tr><td><a href="p/{p["id"]}.html"><b>{html.escape(p["product"])}</b></a><small>{what}{where}</small></td>
<td>{arrangement(p)}</td>
<td><span class="tag {css}">{label}</span></td>
<td><a href="p/{p["id"]}.html">3D preview and downloads</a></td></tr>
"""
    return page("keyhole-mounts", f"""<h1>keyhole-mounts</h1>
<p>Wall mounts for anything with keyhole slots. Hang it on adhesive strips, or use a drill guide for screws.
<a href="keyhole_mount.scad">Download the OpenSCAD file</a> to fit anything not listed here.</p>
<p><b>Measure your own unit first.</b> Most sizes come from manuals, and makers change the spacing between
hardware versions of the same model. Nothing here is load tested, and power boards should not hang on adhesive strips.</p>
<p><a href="contribute.html">Add a product or report a fit</a> · <a href="{REPO}">GitHub repo</a> · <a href="keyhole-mounts.rec">All data (recfile)</a></p>
<p><label>Find a product<br><input id="q" type="search" autocomplete="off"></label></p>
<div class="wrap"><table><thead><tr><th>Hangs</th><th>Keyholes</th><th>Status</th><th>Files</th></tr></thead><tbody>
{rows}</tbody></table></div>
<script>
q.oninput = () => document.querySelectorAll("tbody tr").forEach(
  tr => tr.hidden = !tr.textContent.toLowerCase().includes(q.value.toLowerCase()))
</script>
""")


def product_page(p):
    e = html.escape
    css, label = status(p)
    gaps = missing(p)

    def size(k):
        return "Not known, measure yours" if p[k] is None else f"{p[k]:g} mm"

    facts = [("Keyholes", arrangement(p)), ("How it goes on", "Push on and twist" if p["ring_d"] else "Hang and let it drop")]
    if "screw" in p:
        facts.append(("Suits a screw about", p["screw"]))
    if p["hole_d"] and p["slot_w"]:
        facts += [("Round opening", size("hole_d")), ("Slot width", size("slot_w"))]
    facts += [("Slot length", size("slot_len")), ("Wall thickness", size("wall_t"))]
    if p["standoff"]:
        facts.append(("Held off the plate by", size("standoff")))
    if p["link"]:
        facts.append(("Get the 3D print" if p["kind"] == "print" else "Product page", anchors(p["link"], describe=True)))
    if p["size_source"]:
        facts.append(("Sizes from", anchors(p["size_source"], describe=True)))
    table = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>\n" for k, v in facts)

    if has_mount_stl(p):
        mount = f'<a href="../mount/{p["id"]}.stl" download>Strip mount STL</a>'
    else:
        why = f"The {' and '.join(gaps)} in this preview is a stand-in, not this product's." if gaps else "Nobody has checked these sizes on a real one."
        mount = f'<a href="../keyhole_mount.scad" download>OpenSCAD file for the strip mount</a><small>No ready-made STL yet. {why}</small>'

    reports = "".join(
        f"<li><b>{e(c['made'].replace('_', ' '))}: {e(c['result'].replace('_', ' '))}</b>, {e(c['date'])}"
        + "".join(f"<small>{e(k.replace('_', ' '))}: {e(c[k])}</small>"
                  for k in ("by", "hw_version", "settings", "printer", "material", "notes") if k in c) + "</li>\n"
        for c in p["reports"])
    return page(f"{p['product']} - keyhole-mounts", f"""<p><a href="../">All products</a> · <a href="{REPO}">GitHub repo</a></p>
<h1>{e(p["product"])}</h1>
<p><span class="tag {css}">{label}</span></p>
<p>{e(p.get("notes", ""))}</p>
<div class="view"><div id="view" data-src="../mount/{p["id"]}.stl"></div>
<p><button data-src="../mount/{p["id"]}.stl">Strip mount</button> <button data-src="../guide/{p["id"]}.stl">Drill guide</button>
<small>Drag to turn, scroll or pinch to zoom.</small></p></div>
<h2>Download</h2>
<ul><li>{mount}</li>
<li><a href="../guide/{p["id"]}.stl" download>Drill guide STL</a></li>
<li><a href="../paper/{p["id"]}.html">Paper drilling template</a> (A4, print at 100%)</li></ul>
<h2>Sizes</h2>
<table class="facts">{table}</table>
<h2>Reports</h2>
{f"<ul>{reports}</ul>" if reports else "<p>None yet.</p>"}
<p><a href="../contribute.html?product={p["id"]}">Report whether it fits</a></p>
<script type="importmap">{{"imports": {{"three": "{THREE}/build/three.module.js", "three/addons/": "{THREE}/examples/jsm/"}}}}</script>
<script type="module" src="../viewer.js"></script>
""", up="../")


def site(products):
    shutil.rmtree(SITE, ignore_errors=True)
    for d in ("mount", "guide", "paper", "p"):
        (SITE / d).mkdir(parents=True)
    for p in products:
        render(SITE / "guide" / f"{p['id']}.stl", "drill_guide", p["id"])
        render(SITE / "mount" / f"{p['id']}.stl", "mount", p["id"])
        (SITE / "p" / f"{p['id']}.html").write_text(product_page(p), encoding="utf-8")
        (SITE / "paper" / f"{p['id']}.html").write_text(paper_guide(p), encoding="utf-8")
    options = "".join(f'<option value="{p["id"]}">{html.escape(p["product"])}</option>' for p in products)
    contribute = (ROOT / "web" / "contribute.html").read_text(encoding="utf-8")
    (SITE / "contribute.html").write_text(contribute.replace("@REPO@", REPO).replace("@OPTIONS@", options), encoding="utf-8")
    (SITE / "index.html").write_text(index(products), encoding="utf-8")
    (SITE / "keyhole-mounts.rec").write_text(all_records(), encoding="utf-8")
    shutil.copy(ROOT / "web" / "style.css", SITE)
    shutil.copy(ROOT / "web" / "viewer.js", SITE)
    shutil.copy(SCAD, SITE)


def main():
    command = sys.argv[1] if len(sys.argv) == 2 else ""
    if command == "rec":
        print(all_records(), end="")
    elif command in ("sync", "site"):
        products = load()
        sync(products)
        if command == "site":
            site(products)
    else:
        sys.exit(__doc__)


main()
