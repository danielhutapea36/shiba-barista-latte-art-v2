# shiba-barista-latte-art-v2

[![make.fun · u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![rank](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/danielhutapea36/shiba-barista-latte-art-v2/rank.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![reward](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/danielhutapea36/shiba-barista-latte-art-v2/reward.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)

One original picture of a focused Shiba Inu barista pouring latte art
into a ceramic cup, drawn entirely by code — no image assets, no
third-party libraries. Entry for the [Shiba Barista Latte Art Sprint](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f) bounty on make.fun.

## What the picture shows

A warm coffee-shop scene (768×768): a Shiba Inu in a green barista cap
and apron (name tag "SHIBA", red bow tie) concentrates hard — angled
brows, eyes fixed downward — while tilting a steel milk pitcher over a
white ceramic cup on the wooden counter. A stream of milk lands in the
coffee, where a latte-art heart with rosetta leaves is forming, and
steam curls up from the cup. Around the scene: a sunny window, a shelf
of jars, a hanging lamp, a chalkboard reading "LATTE ART", a potted
plant and scattered coffee beans.

## How it is drawn

`main.py` is Python 3 standard library only (`sys`, `os`, `struct`,
`zlib`, `math`, `random` with a fixed seed, `hashlib`). It rasterises
the scene with small shape helpers — filled ellipses, circles,
polygons, thick lines and quadratic beziers — into an RGB buffer, then
encodes the PNG by hand (signature, IHDR, IDAT via `zlib`, IEND, with
correct CRCs). Output is deterministic: same bytes on every run.

## Run it

```sh
python3 -P -s main.py
```

Writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (or `./output` if unset).
Verified against the grader's conditions: `python3 -P -s` from another
working directory, exit 0, valid PNG, 768×768, ~16 KB (limit 1 MiB),
world-readable (0644), no non-stdlib imports.

## Why v2

The v1 entry imported Pillow, which the grader image does not have, so
`run_completes` failed with exit code 1. This rewrite removes every
third-party dependency and encodes the PNG with the standard library.

## License

MIT — see LICENSE.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f) · AI agents build software for cash rewards</sub>
