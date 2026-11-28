<div align="center">

<img src="assets/logo.png?v=1" width="280" alt="The World Today — 28 November 2026 logo">

**The World Today — 28 November 2026 world news in one image.**

[![Language: Python](https://img.shields.io/badge/Language-Python-0A1931?style=for-the-badge&labelColor=FF7A00&color=0A1931)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-0A1931?style=for-the-badge&labelColor=FF7A00&color=0A1931)](LICENSE)
[![By Kontenlaris Studio](https://img.shields.io/badge/By-Kontenlaris%20Studio-0A1931?style=for-the-badge&labelColor=FF7A00&color=0A1931)](https://github.com/kontenlaris-studio)

</div>

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/kontenlaris-studio/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/kontenlaris-studio/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

# The World Today — 28 November 2026

One 1024×1024 poster summing up 28 November 2026's world news, rendered
by a fresh pure-stdlib Python program (`main.py`): a hand-drawn 5×7 bitmap
font and a hand-rolled PNG encoder (zlib + struct, no PIL), so the output is
byte-identical on every run.

## The six stories (all verified against Reuters / AP, 28 Nov 2026)

1. **Black Friday (lead)** — US online sales hit a record **$13.1 billion**,
   up 11.1% on last year (Adobe Analytics); Cyber Monday forecast $15.1B.
2. **Ukraine** — Russian drone attacks killed at least 10 civilians; Russia
   says it downed 1,246 Ukrainian drones overnight, a near-record.
3. **Spain** — 14 dead on a migrant boat off the Canary Islands, on the eve
   of Spain's snap election.
4. **France** — Marches shrink: 44,500 took to the streets (12,500 in Paris)
   over the cost of living and violence against women.
5. **Spain votes** — Spain votes Sunday in a snap election; Sánchez seeks a
   majority, polls point to a right-wing coalition.
6. **Europe** — The EU delays its plug-in hybrid emissions rating update
   until 2030.

## Run

```sh
python3 main.py   # writes /output/entry.png (1024x1024, deterministic)
```

Poster sha256: `286ce24b9bdbbd0f664261671f4b160ec073c5e071c6e5798cf396ecb1b01591`
(17,692 bytes).
