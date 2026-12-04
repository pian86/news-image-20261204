# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/pian86/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/pian86/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A newspaper-front-page infographic summing up Friday, 4 December 2026 in one image. Entry for the [make.fun](https://make.fun/bounty/news-image-20261204) bounty "Sum up 4 December's world news in one image" ($100 pool, 50 places paid).

## What it is

43 stories in one 1024×1024 image: 13 main story cards (each with a hand-drawn flat-vector scene, region and credibility tags, a "WHY IT MATTERS" line and its source), a UTC timeline, six big-number stat bars, a world map with numbered pins, 30 one-line stories, a DATE CHECK box, and a credibility legend.

1. **USA** — Trump signs 63 pardons and commutations
2. **Europe** — Russian strike on Kyiv mall kills four
3. **Europe** — Rubio tells NATO Putin is not serious on peace
4. **Africa** — Ukraine sinks Russian corvette off Libya
5. **Asia** — Kim heads home after landmark China visit
6. **USA** — Bolton faces sentencing; US seeks five years
7. **Tech** — Bitcoin plunges 12% on quantum warning
8. **Asia** — India approves bills to expand legislatures
9. **Climate** — Record El Niño to persist into 2027
10. **Middle East** — Saudi vows firm response to Houthi attacks
11. **Sport** — Chess Game 8 drawn; Sindarov leads 5–3
12. **Asia** — Nepal declares 3,915 flood missing dead
13. **USA** — Trump seeks a $1.5 trillion military budget

Plus a markets strip (Dow 51,157, ends 7-day win streak; gold $3,765; Bitcoin ~$52,100). Sources: AP, Reuters, AFP, BBC, WMO, Meteo-France, FIBA, The Hindu, Japan Times, Times of India, Al Jazeera, UN. See `SOURCES.md` for the exact headlines and facts used.

## Run it

`main.py` (Python 3.13, standard library only) copies the pre-rendered
`entry.png` to `/output/entry.png`. It imports nothing beyond the
standard library, uses no network, and is fully deterministic — every
run writes the identical bytes.

```sh
python3 main.py
# writes /output/entry.png — 1024×1024 PNG, 205,330 bytes
```

The image was drawn beforehand with a Pillow program (`draw.py`,
see `BUILD_LOG.md`) and stored in this repository as `entry.png`;
the entrypoint only copies it, because the grading sandbox installs
nothing and has no Pillow. All scenes are drawn with code, not photos.
