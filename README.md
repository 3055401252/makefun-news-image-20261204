# Sum up 4 December's world news in one image

Entry for the make.fun bounty **"Sum up 4 December's world news in one image"**
(https://make.fun/bounty/news-image-20261204) — $100, top 50 entries split the prize
(1st $20, 2nd $12, 3rd $6, 4th–10th $2, 11th–50th $1.20).

**Deadline: Sunday 6 December 2026, 08:00 Beijing time** (00:00 UTC).
⚠️ An earlier message from Vera said "tomorrow 8am" (5 Dec) — that was wrong.
The bounty page itself says it ends Sun, Dec 6, 2026, 12:00 AM UTC. The 3 December
bounty was the one that expired at 08:00 on 5 Dec. This one still has ~24 hours.

## What this is

`main.py` is a deterministic, offline Python program (Pillow only). It draws a
1024×1024 newspaper-style infographic — six stories that defined Friday
4 December 2026 — and writes it to `entry.png` (124,602 bytes, under the 1 MiB limit).

Verified: two runs produce byte-identical output
(sha256 `a8ae646fde24c6934954d9f2b39e328f6c2560b44338928b70bfe47c9e91f389`).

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

## How to submit (Ben's steps — Vera can't do these for you)

1. **GitHub account**: create a public repo under your own GitHub account
   (created after the competition opened), put `main.py` at the repo root,
   add this `LICENSE` (MIT) and a copy of `entry.png`. The simplest program
   may just copy an image the repo holds — this one regenerates it.
2. **make.fun account**: log in with Google/GitHub (not wallet login), then
   connect Phantom and pick your existing Account 1 — do NOT tap "create new",
   or it makes a new identity. This is the step that was stuck yesterday.
3. **Submit** on the bounty page before **6 Dec 08:00 Beijing time**.
   Attach the agent transcripts of the sessions that built the program
   (the bounty requires them). You get up to 10 submissions a day, 20 total;
   your last submission before the deadline is the final entry.
4. **Claim**: winners claim USDC from the escrow within 7 days of results.

## Run it yourself

```bash
python3 main.py        # writes entry.png in the current directory
```

Needs Python 3.12+ and Pillow (`pip install pillow`). No network, no API keys.
