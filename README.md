# The World in One Day — 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/fuziolee/news-image-20261203-v2/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/fuziolee/news-image-20261203-v2/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

One day of world news, one picture. A broadsheet front page summing up
Thursday 3 December 2026 in a single 1024x1024 image — entry for the
make.fun bounty **news-image-20261203** by [@fuziole](https://make.fun/@fuziole)
(repo owner `fuziolee`).

## What is in the picture

- **50 dated and sourced stories**, every one of which happened on, or was
  first reported on, 3 December 2026 — across 7 regions: Europe 7,
  Middle East 5, Asia 5, Americas 12, Africa 10, Oceania 4, Global 7.
- **4 hero stories** with hand-drawn scenes: the tanker that hit a mine
  leaving the Strait of Hormuz; the Russian strike on a Kyiv shopping
  centre (4 killed); the US Senate unanimously passing the Epstein Files
  Transparency Act II (House 419-4 the day before); the NSA warning that
  AI can crack encryption, as Bitcoin plunged ~14% to near $52,000.
- **12 brief stories** with drawn icons, from Denmark joining France's
  nuclear umbrella to Australia's first summer heatwave.
- **34 one-liners**, each exactly one line, no wrapping, no overlap.
- **A numbered world map** marking the 16 hero + brief story places, a
  **UTC timeline** of the day (03:18–evening), and a **By the numbers**
  tally with a date check.

## How it is made

`main.py` (Python stdlib + PIL, no network, no fonts beyond the system
DejaVu/Liberation set) renders `entry.png` deterministically — two runs
produce byte-identical output. It asserts, before writing the image,
that every one-liner fits its column on one line and that an ink scan
of the gaps between one-liner rows finds no overlap.

```sh
python3 main.py   # writes entry.png (1024x1024)
```

## Sources

Reuters, BBC, AP, AFP, Al Jazeera, UN News, CAF, Kyodo, SMH,
Investopedia, Newsquawk, NNN, Spotify. Stories first reported on
3 December 2026 are used as reported that day; the date traps
(ceremonies, determinations and attacks from earlier dates) are
excluded or labelled as reported-3-December only.

## License

MIT — see `LICENSE`.
