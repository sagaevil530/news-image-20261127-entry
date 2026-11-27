# The World in One Day — Friday 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/sagaevil530/news-image-20261127-entry/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/sagaevil530/news-image-20261127-entry/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Entry for the make.fun competition
[`news-image-20261127`](https://make.fun/c/news-image-20261127)
— "Sum up 27 November's world news in one image".

## What it is

A pure standard-library Python 3 program (`main.py`) that draws a
newspaper-style poster summing up the world news of
**Friday 27 November 2026** and writes it to `entry.png` (1024×1024,
under 1 MiB). No network, no randomness, no timestamps: two runs write
byte-identical output.

The poster leads with the drone strike in Kuwait that killed two Italian
technicians, then covers Gaza, the Houthi strike on the Aramco refinery
at Jazan, the Thanksgiving storm that cut power to 500,000+ homes in the
US, UK net migration falling to its lowest since 1997, and Gérard
Depardieu being ordered to stand trial — plus an "Also today" box with
the World Chess Championship, the Ibiza tanker capsizing, and the
SpaceX-shares story. Every story was reported on 27 November 2026
(sources: Reuters, BBC, The New York Times, AP).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The image is written to `out/entry.png`. Running it twice produces
identical bytes.

## Files

- `main.py` — the entry program: a 5×7 bitmap font, a small raster
  canvas (rectangles, lines, circles, polygons, text), six hand-drawn
  story icons, and a pure-Python PNG encoder (zlib, standard library
  only).
- `LICENSE` — MIT.
- `.makefun/owner.json` — wallet claim for the make.fun account.
