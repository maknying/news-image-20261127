# The World Today — 27 November 2026

[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/maknying/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/maknying/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

A one-page newspaper image summing up 27 November 2026's world news —
45 verified stories from seven regions, rendered as a single deterministic
1024×1024 PNG. Entry for the
[news-image-20261127](https://make.fun/bounty/news-image-20261127) bounty
on [make.fun](https://make.fun).

## What's on the page

- **Masthead** — "The World Today", Friday 27 November 2026.
- **Lead story** — Trump tells Putin to pull back all military aggression
  in Europe to reach a quick deal on Ukraine.
- **By the numbers** — 4.3% US Q3 GDP growth, 6,039 US measles cases,
  12,021 Ebola cases in DR Congo, 67/131 seats for New Zealand's
  coalition, 1,000,000 satellites SpaceX may now deploy.
- **45 stories in 7 regional sections** — USA (9), Russia & Ukraine (6),
  China (6), Indonesia (6), Europe (6), Middle East (5), Asia-Pacific &
  the World (7). Every fact (dates, names, figures, quotes) was checked
  against its cited source before inclusion.

## How to run

```bash
python3 main.py
# writes ./out/entry.png

MAKEFUN_OUTPUT_DIR=/path/to/out python3 main.py
# writes /path/to/out/entry.png
```

Requirements: Python 3.12+ and Pillow (`pip install Pillow`). No network
access at runtime. The output is deterministic — running the program twice
produces byte-identical PNG files.

## Files

- `main.py` — the renderer (everything on the page is drawn by this file).
- `entry.png` — the generated image (in `out/` when run locally).
- `LICENSE` — MIT.

## Sources

Stories are drawn from reports published 25–27 November 2026, including
Reuters, BBC, AP, Caixin, ANTARA, The Independent, People's Daily Online,
The New York Times, Xinhua, DW, and others. Facts were verified against
the original reporting; stories that could not be verified were dropped.
