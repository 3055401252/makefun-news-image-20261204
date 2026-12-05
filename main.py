#!/usr/bin/env python3
"""make.fun bounty: Sum up 4 December's world news in one image.

Deterministic, offline program: draws a 1024x1024 newspaper-style
infographic summarising Friday 4 December 2026 and writes it to
/output/entry.png (or ./entry.png when run locally).

No network access, no timestamps, no randomness: two runs produce
identical bytes. Requires Pillow only; uses DejaVu fonts bundled
with most Linux systems (falls back to Pillow's built-in bitmap font).
"""

import hashlib
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BG = (247, 243, 234)      # newsprint
INK = (26, 26, 26)
NAVY = (18, 38, 66)
CARD = (255, 255, 255)
MUTED = (90, 90, 90)
FOOTER = (120, 110, 95)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


TITLE = font("DejaVuSerif-Bold.ttf", 44)
SUB = font("DejaVuSans.ttf", 21)
CHIP = font("DejaVuSans-Bold.ttf", 19)
HEAD = font("DejaVuSans-Bold.ttf", 25)
BODY = font("DejaVuSans.ttf", 20)
FOOT = font("DejaVuSans.ttf", 16)

# (region, colour, headline, body) — verified against AP / Reuters / BBC
# reporting of 4 December 2026 (see README.md for sources).
STORIES = [
    ("HORMUZ", (178, 34, 34),
     "Three tankers hit mines in the Strait of Hormuz",
     "Iran's Revolutionary Guard says three oil tankers struck naval mines overnight; Washington warns further strikes \"would make sense\"."),
    ("RUSSIA", (120, 60, 10),
     "Blast kills five at Sarov nuclear centre",
     "A fire at Russia's main nuclear-weapons research centre kills five staff. Officials say radiation levels are normal."),
    ("INDONESIA", (150, 90, 0),
     "Papua riots kill at least 62",
     "Days of rioting leave 62 dead and 69 injured; more than 11,000 residents are evacuated from the region."),
    ("MARKETS", (20, 90, 70),
     "Nvidia chief admits chip smuggling; US sheds jobs",
     "Jensen Huang tells the Senate that Nvidia chips were smuggled to China. US stocks slide; employers cut 6,000 jobs in November."),
    ("EUROPE", (40, 70, 140),
     "40 nations target Russia's shadow fleet",
     "Diplomats in Paris vow a tougher clampdown on sanction-busting tankers, as the Kremlin's fake Burnham-Macron transcript is denounced."),
    ("THE WORLD", (90, 60, 130),
     "Gaza force outlined; Senegal boat tragedy",
     "Some 500 international troops could deploy to Gaza within 60 days; 100+ migrants die off Senegal; the UN calls this El Ni\u00f1o the strongest on record."),
]


def wrap(draw, text, fnt, width):
    """Greedy word wrap to a pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def icon(draw, kind, cx, cy, colour):
    """Tiny geometric icon per story, drawn with PIL primitives."""
    if kind == 0:  # tanker / ship
        draw.polygon([(cx - 26, cy + 8), (cx + 26, cy + 8),
                      (cx + 16, cy + 22), (cx - 16, cy + 22)], fill=colour)
        draw.rectangle([cx - 8, cy - 14, cx + 8, cy + 8], fill=colour)
        draw.line([(cx - 30, cy + 26), (cx + 30, cy + 26)], fill=colour, width=3)
    elif kind == 1:  # atom
        draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=colour)
        draw.ellipse([cx - 26, cy - 12, cx + 26, cy + 12], outline=colour, width=3)
        draw.ellipse([cx - 12, cy - 26, cx + 12, cy + 26], outline=colour, width=3)
    elif kind == 2:  # flame
        draw.polygon([(cx, cy - 26), (cx + 16, cy - 2), (cx + 8, cy + 18),
                      (cx - 8, cy + 18), (cx - 16, cy - 2)], fill=colour)
    elif kind == 3:  # chip
        draw.rectangle([cx - 18, cy - 18, cx + 18, cy + 18], fill=colour)
        for dx in (-10, 0, 10):
            draw.line([(cx + dx, cy - 26), (cx + dx, cy - 18)], fill=colour, width=3)
            draw.line([(cx + dx, cy + 18), (cx + dx, cy + 26)], fill=colour, width=3)
    elif kind == 4:  # fleet
        for ox in (-22, 0, 22):
            draw.polygon([(cx + ox - 12, cy + 4), (cx + ox + 12, cy + 4),
                          (cx + ox + 7, cy + 16), (cx + ox - 7, cy + 16)], fill=colour)
        draw.line([(cx - 34, cy + 22), (cx + 34, cy + 22)], fill=colour, width=3)
    else:  # globe
        draw.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], outline=colour, width=3)
        draw.ellipse([cx - 10, cy - 24, cx + 10, cy + 24], outline=colour, width=2)
        draw.line([(cx - 24, cy), (cx + 24, cy)], fill=colour, width=2)


def draw_card(draw, x, y, w, h, idx):
    region, colour, headline, body = STORIES[idx]
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=CARD,
                           outline=(210, 200, 180), width=1)
    draw.rounded_rectangle([x, y, x + w, y + 8], radius=4, fill=colour)
    # region chip
    chip_w = draw.textlength(region, font=CHIP) + 18
    draw.rounded_rectangle([x + 16, y + 20, x + 16 + chip_w, y + 48],
                           radius=6, fill=colour)
    draw.text((x + 25, y + 24), region, font=CHIP, fill=(255, 255, 255))
    icon(draw, idx, x + w - 46, y + h - 42, colour)
    # headline (max 3 lines)
    lines = wrap(draw, headline, HEAD, w - 32)[:3]
    ty = y + 60
    for ln in lines:
        draw.text((x + 16, ty), ln, font=HEAD, fill=INK)
        ty += 30
    # body (max 4 lines)
    blines = wrap(draw, body, BODY, w - 32)[:4]
    ty += 6
    for ln in blines:
        draw.text((x + 16, ty), ln, font=BODY, fill=MUTED)
        ty += 25


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # Header
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.text((32, 16), "THE WORLD IN ONE IMAGE", font=TITLE, fill=(255, 255, 255))
    d.text((32, 74), "FRIDAY  \u00b7  4 DECEMBER 2026", font=SUB, fill=(200, 210, 225))

    # Subhead
    d.text((32, 132), "Six stories that defined the day \u2014 from Hormuz to Papua",
           font=SUB, fill=INK)
    d.line([(32, 168), (W - 32, 168)], fill=(180, 170, 150), width=2)

    # Grid: 2 columns x 3 rows
    gx, gy = 24, 184
    gw = (W - 2 * gx - 16) // 2
    gh = (H - gy - 48 - 2 * 16) // 3
    for i in range(6):
        cx = gx + (i % 2) * (gw + 16)
        cy = gy + (i // 2) * (gh + 16)
        draw_card(d, cx, cy, gw, gh, i)

    # Footer
    fy = H - 34
    d.text((32, fy), "Sources: AP \u00b7 Reuters \u00b7 BBC \u00b7 Just Security \u00b7 Level Headlines \u2014 4 Dec 2026",
           font=FOOT, fill=FOOTER)

    outdir = "/output" if os.path.isdir("/output") else "."
    out = os.path.join(outdir, "entry.png")
    img.save(out, format="PNG", optimize=True)
    with open(out, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    print(f"wrote {out} sha256={digest} size={os.path.getsize(out)} bytes")


if __name__ == "__main__":
    sys.exit(main())
