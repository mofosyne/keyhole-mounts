# keyhole-mounts

Parametric OpenSCAD wall mounts for anything with keyhole slots: routers, network switches, clocks, e-paper frames.

Getting two screws in exactly the right place is annoying, and renters often can't drill at all. This is one OpenSCAD file that makes something to fit.

- **Adhesive strip mount:** a small plate with posts that hook into the keyholes. No drilling. Sized for Command medium picture hanging strips by default.
- **Twist-on mount:** the same posts in a ring, for round things that push on and turn, such as some cameras.
- **Drill guide:** holes at the right spacing, for hanging on ordinary screws. There is a paper version too.

**Status: new. Nothing here has been test printed or load tested yet.** Most sizes come from manuals. Makers change the spacing between hardware versions of the same model, so measure your own unit first. Do not hang power boards or anything heavy on adhesive strips.

**[Browse products, 3D previews and downloads](https://mofosyne.github.io/keyhole-mounts/)**

## Use it

Open `keyhole_mount.scad` in OpenSCAD and use the Customizer.

1. Choose what to `make`: the mount, a fit test, or a drill guide.
2. Choose where the sizes come from with `size_from`:
   - `custom`: you measure everything
   - `screw`: typical keyhole sizes for an M3 to M5 screw. There is no standard, so treat these as a starting point
   - `product`: a preset from [`products/`](products)
3. For a mount, print `fit_test` first. It checks one post, not the spacing, so also try the full mount on the object before sticking it to a wall.

The mount prints flat on its back without supports. In a row, both slots must sit side by side and point up when hung.

If cables have to pass behind the object, set `extra_standoff`. It adds a shoulder to each post that holds the object off the plate. Keep it small, since distance from the wall adds to the pull on the strips.

## Contribute

**Easiest:** use the [contribute page](https://mofosyne.github.io/keyhole-mounts/contribute.html). Fill in a form and it opens a pull request on GitHub with the file already written. OpenSCAD's console also prints a link that fills the form in with the settings you used.

- **Printed one?** Report it, including if it did not fit. This is what turns a guess into something people can trust.
- **Measured something new?** Add it as a product.

You can also [open an issue](https://github.com/mofosyne/keyhole-mounts/issues/new?template=measurement.yml), or add the file by hand.

See [PHILOSOPHY.md](PHILOSOPHY.md) for what belongs here and what does not.

## The data

Everything is in [recfiles](https://www.gnu.org/software/recutils/), one record per file so that pull requests never clash:

- `products/<id>.rec`: what it is, where to get it, and its keyhole sizes
- `confirmations/<product>-<date>-<anything>.rec`: someone printed one, and whether it fitted

The fields are explained in [`products/00-schema.rec`](products/00-schema.rec) and [`confirmations/00-schema.rec`](confirmations/00-schema.rec). For example:

```
id: trmnl_boklu
product: TRMNL 7.5 case by boklu
kind: print
link: https://www.printables.com/model/1845014-slim-wall-mounted-framehousing-for-the-seeed-trmnl | Printables | STEP, STL and 3MF files
spacing: 125
```

Links are written `URL | name | description`, and the last two are optional. `link` and `size_source` can repeat, for 3D prints that are on several sites or sizes that came from several places.

To query it all at once:

```
python3 build.py rec > all.rec
recsel -t Product -e 'spacing = 125' -p product all.rec
```

A product counts as tested once someone reports that a mount fits without changes.

## How it builds

`products/` and `confirmations/` → `build.py` → presets in `keyhole_mount.scad` → STLs, paper templates and web pages.

GitHub Actions checks and builds every push and pull request. On `main` it also publishes to GitHub Pages and commits the updated presets, so pull requests only need to add `.rec` files. Mount STLs are only offered as downloads for products that have been measured or tested. The rest are previews.

To build it yourself, install OpenSCAD and recutils, then run `python3 build.py site`.

## Credits

The default preset fits [boklu's TRMNL 7.5" case](https://www.printables.com/model/1845014-slim-wall-mounted-framehousing-for-the-seeed-trmnl). Command is a trademark of 3M, which has nothing to do with this project.
