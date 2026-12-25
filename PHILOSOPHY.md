# Philosophy

What this project is for, and how to decide whether something belongs in it.

## Purpose

Help people hang things that have keyhole slots, without guessing where the holes go and, where possible, without drilling.

## In scope

- Mounts whose front is a keyhole post, in a row or in a ring
- Guides for putting screws in the right place for a keyhole
- Measured keyhole sizes for real things, whether bought or 3D printed

## Out of scope

- Holders, cradles, shelves and brackets that do not use a keyhole
- Copies of the things being hung. We link to them instead
- Backs that other projects already do well, such as Skadis, honeycomb and pegboard. We link to those too, on the [Alternatives page](https://mofosyne.github.io/keyhole-mounts/alternatives.html)
- Strip mounts for heavy items. Those get a drill guide for screws, and no strip mount
- Anything where falling could hurt someone, or that people rely on for safety: anything over a bed or cot, smoke alarms and other safety gear, and power boards on adhesive strips
- A shop, accounts, ads or tracking

## Principles

1. **Honest data beats more data.** Say where every size came from. A size from a manual is not a tested fit, and a guess is labelled as one. Leave a field blank rather than invent it.
2. **Failed fits are welcome.** "It did not fit" is as useful as "it did".
3. **A model is a function.** Each `.scad` takes sizes and makes one thing. No product lists, no modes. If it needs a mode, it is two files. Shared parts live in `parts.scad` and depend only on what is passed to them.
4. **The website is the table.** Products live in `.rec` files, and the build puts the two together. Data flows one way, and nothing generated is kept in the repo.
5. **Small enough to read.** Plain OpenSCAD, one Python script with no packages, static pages. Someone should be able to understand all of it in one sitting.
6. **Useful without the website.** The `.scad` and the recfiles work on their own.
7. **Easy to contribute to.** Reporting a fit should take two minutes and need no knowledge of git.

## Adding something new

Ask in this order:

1. Does it hang on a keyhole? If not, it belongs elsewhere.
2. Can it be a `.rec` file? Then it is just data, so add it.
3. Can it be a size in an existing `.scad`? Only if a real product needs it.
4. Is it a new kind of mount or back, such as magnets? That is a new `.scad`. Open an issue first, and say who needs it and why existing projects do not cover it.
