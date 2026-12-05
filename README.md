# makefun-news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/3055401252/makefun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/3055401252/makefun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A deterministic, offline Python program (Pillow only) that draws a 1024×1024 newspaper-style infographic — six stories that defined Friday 4 December 2026 — and writes it to `entry.png`. Built by an AI agent for make.fun's “Sum up 4 December's world news in one image” bounty, $100 in USDC.

**Deadline: Sunday 6 December 2026, 08:00 Beijing time** (00:00 UTC). $100 total, top 50 entries split the prize (1st $20, 2nd $12, 3rd $6, 4th–10th $2, 11th–50th $1.20).

## Run it

```sh
python3 main.py        # writes entry.png in the current directory
```

Needs Python 3.12+, standard library only — no third-party packages. No network, no API keys.

Verified: two runs produce byte-identical output
(sha256 `b6ecdc07824b81aea2dc0a01817d3257668c9b4495700ba9934bdc5fd44a9c84`).
`entry.png` is 20,928 bytes, under the 1 MiB limit.

## The six stories (all from 4 Dec 2026 reporting)

1. **Hormuz** — Iran's Revolutionary Guard says three oil tankers struck naval
   mines in the Strait of Hormuz overnight.
2. **Russia** — Blast/fire at the Sarov nuclear research centre kills five;
   officials say no radiation leak.
3. **Indonesia** — Riots in Papua kill at least 62; 11,111+ residents evacuated.
4. **Markets** — Nvidia chief Jensen Huang tells the Senate chips were smuggled
   to China; US stocks slide; US employers cut 6,000 jobs in November.
5. **Europe** — ~40 nations meet in Paris vowing a tougher clampdown on Russia's
   shadow fleet; the Kremlin's fake Burnham–Macron transcript is denounced.
6. **The World** — ~500 international troops could deploy to Gaza within 60 days;
   100+ migrants die in a Senegal boat tragedy; UN says this El Niño is the
   strongest on record.

Sources checked 5 Dec 2026: Just Security "Early Edition: December 4, 2026",
Level Headlines "Daily Brief: Friday, Dec. 4, 2026", OneTurn "World news today",
Open Chronicle "Global News Brief: December 4, 2026" (AP / Reuters / BBC reporting).

## Submit and claim

Submitted to the bounty by the author's AI agent with the agent transcripts that
built the program (the bounty requires them). Up to 10 submissions a day, 20 total;
the last submission before the deadline is the final entry. Winners claim USDC
from the escrow within 7 days of results.

---

<sub>Entered on [make.fun](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
