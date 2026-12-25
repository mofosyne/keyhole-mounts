# keyhole-mounts

Parametric OpenSCAD wall mounts for anything with keyhole slots: routers, network switches, doorbells, clocks, e-paper frames.

Getting two screws in exactly the right place is annoying, and renters often can't drill at all. These files make something to fit.

| File | What you get |
|---|---|
| [`row_mount.scad`](row_mount.scad) | Strip mount for one or two keyholes side by side, such as routers, frames and clocks. Hang it and let it drop. Uses one strip per keyhole |
| [`ring_mount.scad`](ring_mount.scad) | Strip mount for keyholes in a circle, such as some cameras. Push it on and twist. Uses one strip, through the middle |
| [`fit_test.scad`](fit_test.scad) | One post on a small pad, to try before printing a mount |
| [`outline.scad`](outline.scad) | Optional. Slips over a row mount's posts to show where the object will sit, so you can get it level before sticking |
| [`drill_guide.scad`](drill_guide.scad) | Holes at the right spacing, for hanging on ordinary screws instead |
| [`keyhole.scad`](keyhole.scad) | For your own designs: the shape to cut out of the back of something, so it hangs on these mounts |

The strip mounts stick to the wall with adhesive strips, sized for Command medium picture hanging strips by default. No drilling. [Single post mounts](https://mofosyne.github.io/keyhole-mounts/single.html) come ready-made for small, medium, narrow and large strips.

**Status: new. One mount has been printed and fits, the TRMNL 7.5 case. Nothing has been load tested yet.** Most sizes come from manuals. Makers change the spacing between hardware versions of the same model, so measure your own unit first. Do not hang power boards or anything heavy on adhesive strips.

**[Browse products, 3D previews and downloads](https://mofosyne.github.io/keyhole-mounts/)**

## Use it

**If your product is on [the website](https://mofosyne.github.io/keyhole-mounts/):** download its files from there. The sizes are already filled in, and there is a paper drilling template too.

**If it is not:** download the `.scad` you need from the website, open it in OpenSCAD and type in your sizes. Each file takes sizes and makes one thing. If you clone this repo instead, keep `parts.scad` beside the others.

| Size | How to measure |
|---|---|
| `spacing` or `ring_d` | Distance between the two keyhole centres, or the diameter of the circle through them |
| `hole_d` | Diameter of the round opening |
| `slot_w` | Width of the narrow slot |
| `wall_t` | Thickness of the wall the keyhole is cut in |
| `max_depth` | Outside surface to the first thing a post could hit inside, such as a display. The file refuses to make a post that would reach it |
| `standoff` | Room behind the object for cables or its rubber feet. Keep it small, since distance from the wall adds to the pull on the strips |

Only know the screw it was made for? There is no keyhole standard, but these are typical:

| Screw | `hole_d` | `slot_w` |
|---|---|---|
| M3 | 6.5 | 3.5 |
| M3.5 or No. 6 | 8 | 4 |
| M4 or No. 8 | 9 | 4.5 |
| M5 | 10.5 | 5.5 |

Print the fit test first. It checks the post, not the spacing, so also try the full mount on the object before sticking it to a wall. The mounts print flat on their backs with 0.2 mm layers, 4 walls and no supports. The 3MF files on the website have the walls set for PrusaSlicer. See [How to](https://mofosyne.github.io/keyhole-mounts/howto.html) for parts and steps. For a row, both slots must sit side by side and point up when hung.

## Contribute

**Easiest:** use the [contribute page](https://mofosyne.github.io/keyhole-mounts/contribute.html). Fill in a form and it opens a pull request on GitHub with the file already written. OpenSCAD's console also prints a link that fills the form in with the settings you used.

- **Printed one?** Report it, including if it did not fit. This is what turns a guess into something people can trust.
- **Measured something new?** Add it as a product.

You can also [open an issue](https://github.com/mofosyne/keyhole-mounts/issues/new?template=measurement.yml), or add the file by hand.

See [PHILOSOPHY.md](PHILOSOPHY.md) for what belongs here and what does not, and [Alternatives](https://mofosyne.github.io/keyhole-mounts/alternatives.html) for similar projects.

## The data

Everything is in [recfiles](https://www.gnu.org/software/recutils/), one record per file so that pull requests never clash:

- `products/<id>.rec`: what it is, where to get it, and its keyhole sizes
- `positions/<product>.rec`: where the keyholes sit on the object, and the evidence for it
- `confirmations/<product>-<date>-<anything>.rec`: someone printed one, and whether it fitted

The fields are explained in [`products/00-schema.rec`](products/00-schema.rec) and [`confirmations/00-schema.rec`](confirmations/00-schema.rec). For example:

```
id: boklu_trmnl_7_5_case
maker: boklu
product: TRMNL 7.5 case
kind: print
link: https://www.printables.com/model/1845014-slim-wall-mounted-framehousing-for-the-seeed-trmnl | Printables | STEP, STL and 3MF files
spacing: 125
```

Links are written `URL | name | description`, and the last two are optional. `link` and `size_source` can repeat, for 3D prints that are on several sites or sizes that came from several places.

To query it all at once:

```
python3 build.py rec > all.rec
recsel -t Product -e 'spacing = 125' -p maker,product all.rec
recsel -t Product -e 'maker = "TP-Link"' -p product all.rec
```

A product counts as tested once someone reports that a mount fits without changes.

## How it builds

`products/` + `*.scad` → `build.py` → a `.scad` and STL for each product → the website.

The `.scad` files know nothing about products. `build.py` fills in the sizes and copies in `parts.scad`, so every download works on its own. Nothing generated is kept in this repo.

GitHub Actions checks and builds every push and pull request, and publishes `main` to GitHub Pages. Mount STLs are only offered for products that have been measured or tested. The rest get a preview and a filled-in `.scad`.

To build it yourself, install OpenSCAD, recutils and xvfb, then run `python3 build.py site`.

## Licence

- **Code, models and generated files:** [MIT](LICENSE). Print, sell or change them, and keep the notice if you share the files.
- **Data in `products/`, `positions/` and `confirmations/`:** [CC0](LICENSE-DATA). Use it for anything, no credit needed.

Anything you contribute is shared under the same terms. The products themselves, and the 3D prints linked here, belong to their makers and have their own licences.

This project was written almost entirely with an AI assistant (Claude), so check the fit before you trust it.

## Credits

The default preset fits [boklu's TRMNL 7.5" case](https://www.printables.com/model/1845014-slim-wall-mounted-framehousing-for-the-seeed-trmnl). Command is a trademark of 3M, which has nothing to do with this project.
