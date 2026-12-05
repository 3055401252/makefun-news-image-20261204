#!/usr/bin/env python3
"""make.fun bounty: Sum up 4 December's world news in one image.

Deterministic, offline, standard-library-only program: draws a
1024x1024 newspaper-style infographic summarising Friday 4 December
2026 and writes it to entry.png.

No third-party packages, no network, no timestamps, no randomness:
two runs produce identical bytes. Text is rendered from an embedded
5x7 bitmap font (printable ASCII plus middle dot, em dash and n-tilde),
scaled by integer factors. The PNG is written by a minimal encoder
(zlib + struct + binascii). Runs anywhere with a plain python3:
`python3 -P -s main.py`.
"""

import binascii
import hashlib
import os
import struct
import sys
import zlib

W, H = 1024, 1024
BG = (247, 243, 234)      # newsprint
INK = (26, 26, 26)
NAVY = (18, 38, 66)
CARD = (255, 255, 255)
MUTED = (90, 90, 90)
FOOTER = (120, 110, 95)
RULE = (180, 170, 150)
BORDER = (210, 200, 180)
WHITE = (255, 255, 255)
SUBC = (200, 210, 225)

FONT = {
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '!': (12, 12, 12, 12, 12, 0, 12),
    '"': (10, 10, 10, 0, 0, 0, 0),
    '#': (5, 7, 15, 14, 15, 10, 10),
    '$': (4, 15, 14, 7, 15, 4, 0),
    '%': (26, 26, 28, 31, 7, 11, 11),
    '&': (14, 12, 12, 15, 15, 14, 15),
    "'": (12, 12, 4, 0, 0, 0, 0),
    '(': (6, 6, 6, 6, 6, 3, 0),
    ')': (6, 3, 3, 3, 7, 6, 0),
    '*': (4, 21, 14, 14, 21, 4, 0),
    '+': (0, 0, 4, 31, 4, 0, 0),
    ',': (0, 0, 0, 0, 0, 12, 4),
    '-': (0, 0, 0, 31, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0, 12),
    '/': (3, 2, 6, 4, 28, 24, 0),
    '0': (6, 15, 15, 27, 15, 15, 6),
    '1': (30, 6, 6, 6, 6, 6, 31),
    '2': (14, 3, 3, 6, 4, 12, 15),
    '3': (14, 3, 3, 6, 3, 3, 14),
    '4': (7, 7, 15, 11, 31, 3, 3),
    '5': (15, 12, 14, 3, 3, 3, 14),
    '6': (7, 12, 15, 15, 15, 15, 6),
    '7': (15, 3, 7, 6, 6, 4, 4),
    '8': (14, 17, 17, 14, 17, 17, 14),
    '9': (6, 15, 27, 15, 15, 3, 14),
    ':': (0, 0, 12, 0, 0, 12, 0),
    ';': (0, 0, 12, 0, 0, 12, 4),
    '<': (0, 1, 7, 28, 28, 7, 1),
    '=': (0, 0, 31, 0, 31, 0, 0),
    '>': (0, 24, 28, 7, 7, 28, 24),
    '?': (15, 3, 7, 6, 0, 6, 6),
    '@': (14, 10, 31, 27, 31, 10, 14),
    'A': (14, 14, 14, 10, 15, 11, 25),
    'B': (14, 13, 13, 14, 13, 13, 14),
    'C': (7, 13, 12, 28, 12, 13, 7),
    'D': (14, 11, 9, 9, 9, 11, 14),
    'E': (15, 12, 12, 15, 12, 12, 15),
    'F': (15, 12, 12, 15, 12, 12, 12),
    'G': (15, 9, 8, 27, 9, 9, 15),
    'H': (11, 11, 11, 15, 11, 11, 11),
    'I': (7, 7, 7, 7, 7, 7, 7),
    'J': (3, 3, 3, 3, 3, 3, 30),
    'K': (11, 10, 14, 14, 14, 11, 11),
    'L': (12, 12, 12, 12, 12, 12, 15),
    'M': (17, 27, 21, 21, 17, 17, 17),
    'N': (9, 13, 15, 15, 11, 11, 11),
    'O': (14, 11, 9, 25, 9, 11, 14),
    'P': (15, 13, 13, 13, 15, 12, 12),
    'Q': (14, 11, 25, 9, 15, 3, 0),
    'R': (14, 11, 11, 10, 14, 11, 11),
    'S': (15, 13, 12, 15, 3, 11, 15),
    'T': (31, 4, 4, 4, 4, 4, 4),
    'U': (11, 11, 11, 11, 11, 11, 14),
    'V': (25, 11, 11, 10, 14, 14, 14),
    'W': (17, 17, 21, 21, 21, 10, 10),
    'X': (11, 10, 14, 14, 14, 11, 27),
    'Y': (11, 14, 6, 6, 6, 6, 6),
    'Z': (31, 3, 7, 6, 12, 12, 31),
    '[': (6, 6, 6, 6, 6, 7, 0),
    '\\': (24, 28, 4, 6, 2, 3, 0),
    ']': (3, 3, 3, 3, 3, 7, 0),
    '^': (4, 14, 27, 0, 0, 0, 0),
    '_': (0, 0, 0, 0, 0, 0, 31),
    '`': (2, 0, 0, 0, 0, 0, 0),
    'a': (0, 0, 15, 1, 15, 29, 15),
    'b': (12, 12, 15, 15, 13, 15, 15),
    'c': (0, 0, 15, 12, 24, 12, 15),
    'd': (3, 3, 15, 15, 27, 15, 15),
    'e': (0, 0, 14, 15, 31, 12, 15),
    'f': (12, 12, 30, 12, 12, 12, 12),
    'g': (0, 0, 15, 27, 15, 3, 15),
    'h': (12, 12, 14, 13, 13, 13, 13),
    'i': (7, 0, 7, 7, 7, 7, 7),
    'j': (3, 0, 3, 3, 3, 3, 6),
    'k': (12, 12, 15, 14, 12, 14, 15),
    'l': (7, 7, 7, 7, 7, 7, 7),
    'm': (0, 0, 14, 21, 21, 21, 21),
    'n': (0, 0, 14, 13, 13, 13, 13),
    'o': (0, 0, 14, 15, 27, 15, 14),
    'p': (0, 0, 15, 13, 15, 12, 12),
    'q': (0, 0, 15, 27, 15, 3, 3),
    'r': (0, 0, 15, 12, 12, 12, 12),
    's': (0, 0, 15, 28, 15, 3, 31),
    't': (12, 12, 31, 12, 12, 12, 15),
    'u': (0, 0, 13, 13, 13, 13, 14),
    'v': (0, 0, 27, 15, 14, 6, 6),
    'w': (0, 0, 17, 17, 21, 21, 10),
    'x': (0, 0, 15, 14, 6, 14, 27),
    'y': (0, 0, 31, 14, 6, 4, 12),
    'z': (0, 0, 31, 3, 6, 12, 31),
    '{': (6, 6, 28, 12, 6, 7, 0),
    '|': (28, 28, 28, 28, 28, 28, 28),
    '}': (12, 4, 7, 6, 12, 28, 0),
    '~': (0, 0, 0, 12, 23, 0, 0),
    '\u00b7': (0, 0, 0, 4, 0, 0, 0),
    '\u00f1': (6, 9, 0, 13, 13, 13, 13),
    '\u2014': (0, 0, 0, 31, 0, 0, 0),
}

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


class Canvas:
    """RGB framebuffer with small drawing primitives."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def fill_rect(self, x, y, w, h, c):
        x0 = x if x > 0 else 0
        y0 = y if y > 0 else 0
        x1 = x + w if x + w < self.w else self.w
        y1 = y + h if y + h < self.h else self.h
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        n = len(row)
        stride = self.w * 3
        for yy in range(y0, y1):
            o = yy * stride + x0 * 3
            self.buf[o:o + n] = row

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = x1 - x0 if x1 >= x0 else x0 - x1
        dy = y1 - y0 if y1 >= y0 else y0 - y1
        dy = -dy
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        r = t // 2
        while True:
            self.fill_rect(x0 - r, y0 - r, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def fill_ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            dx = int(rx * (1.0 - (dy * dy) / float(ry * ry)) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ellipse_outline(self, cx, cy, rx, ry, c, t, bg):
        self.fill_ellipse(cx, cy, rx, ry, c)
        self.fill_ellipse(cx, cy, rx - t if rx - t > 0 else 1,
                          ry - t if ry - t > 0 else 1, bg)

    def polygon(self, pts, c):
        ys = [p[1] for p in pts]
        n = len(pts)
        for y in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(xs[i] + 0.5)
                xb = int(xs[i + 1] + 0.5)
                self.fill_rect(xa, y, xb - xa + 1, 1, c)

    def round_rect(self, x, y, w, h, r, c):
        self.fill_rect(x + r, y, w - 2 * r, h, c)
        self.fill_rect(x, y + r, w, h - 2 * r, c)
        for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                       (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
            self.fill_circle(cx, cy, r, c)


def draw_text(cv, x, y, s, scale, color, bold=False):
    """Render text with the embedded 5x7 font; each glyph pixel becomes
    a scale x scale filled square. Advance is 6*scale per character."""
    step = 6 * scale
    off = 1 if scale >= 3 else 1  # faux-bold second pass offset
    for i, ch in enumerate(s):
        glyph = FONT.get(ch)
        if glyph is None:
            continue
        gx = x + i * step
        for row, bits in enumerate(glyph):
            if not bits:
                continue
            yy = y + row * scale
            for col in range(5):
                if bits & (1 << (4 - col)):
                    xx = gx + col * scale
                    cv.fill_rect(xx, yy, scale, scale, color)
                    if bold:
                        cv.fill_rect(xx + off, yy, scale, scale, color)


def wrap(text, scale, max_width):
    """Greedy word wrap to a pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if len(trial) * 6 * scale <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def icon(cv, kind, cx, cy, colour):
    """Tiny geometric icon per story, drawn with canvas primitives."""
    if kind == 0:  # tanker / ship
        cv.polygon([(cx - 26, cy + 8), (cx + 26, cy + 8),
                    (cx + 16, cy + 22), (cx - 16, cy + 22)], colour)
        cv.fill_rect(cx - 8, cy - 14, 16, 22, colour)
        cv.line(cx - 30, cy + 26, cx + 30, cy + 26, colour, 3)
    elif kind == 1:  # atom
        cv.fill_circle(cx, cy, 10, colour)
        cv.ellipse_outline(cx, cy, 26, 12, colour, 3, CARD)
        cv.ellipse_outline(cx, cy, 12, 26, colour, 3, CARD)
    elif kind == 2:  # flame
        cv.polygon([(cx, cy - 26), (cx + 16, cy - 2), (cx + 8, cy + 18),
                    (cx - 8, cy + 18), (cx - 16, cy - 2)], colour)
    elif kind == 3:  # chip
        cv.fill_rect(cx - 18, cy - 18, 36, 36, colour)
        for dx in (-10, 0, 10):
            cv.line(cx + dx, cy - 26, cx + dx, cy - 18, colour, 3)
            cv.line(cx + dx, cy + 18, cx + dx, cy + 26, colour, 3)
    elif kind == 4:  # fleet
        for ox in (-22, 0, 22):
            cv.polygon([(cx + ox - 12, cy + 4), (cx + ox + 12, cy + 4),
                        (cx + ox + 7, cy + 16), (cx + ox - 7, cy + 16)],
                       colour)
        cv.line(cx - 34, cy + 22, cx + 34, cy + 22, colour, 3)
    else:  # globe
        cv.ellipse_outline(cx, cy, 24, 24, colour, 3, CARD)
        cv.ellipse_outline(cx, cy, 10, 24, colour, 2, CARD)
        cv.line(cx - 24, cy, cx + 24, cy, colour, 2)


def draw_card(cv, x, y, w, h, idx):
    region, colour, headline, body = STORIES[idx]
    cv.round_rect(x, y, w, h, 10, BORDER)
    cv.round_rect(x + 1, y + 1, w - 2, h - 2, 9, CARD)
    cv.fill_rect(x + 1, y + 1, w - 2, 8, colour)
    # region chip
    chip_w = len(region) * 6 * 3 + 18
    cv.round_rect(x + 16, y + 20, chip_w, 28, 6, colour)
    draw_text(cv, x + 25, y + 24, region, 3, WHITE, bold=True)
    icon(cv, idx, x + w - 46, y + h - 42, colour)
    # headline (max 3 lines)
    lines = wrap(headline, 3, w - 32)[:3]
    ty = y + 60
    for ln in lines:
        draw_text(cv, x + 16, ty, ln, 3, INK, bold=True)
        ty += 27
    # body (max 5 lines: the bitmap font is narrower than the original
    # proportional font, so the longest bodies need the extra line)
    blines = wrap(body, 2, w - 32)[:5]
    ty += 6
    for ln in blines:
        draw_text(cv, x + 16, ty, ln, 2, MUTED)
        ty += 20


def encode_png(buf, w, h):
    """Minimal deterministic PNG encoder: RGB8, filter 0 per row."""
    raw = bytearray()
    stride = w * 3
    for yy in range(h):
        raw.append(0)
        raw += buf[yy * stride:(yy + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    cv = Canvas(W, H, BG)

    # Header
    cv.fill_rect(0, 0, W, 118, NAVY)
    draw_text(cv, 32, 16, "THE WORLD IN ONE IMAGE", 6, WHITE, bold=True)
    draw_text(cv, 32, 74, "FRIDAY  \u00b7  4 DECEMBER 2026", 3, SUBC)

    # Subhead (two lines at the same size as the date line)
    draw_text(cv, 32, 130, "Six stories that defined the day \u2014", 3, INK)
    draw_text(cv, 32, 156, "from Hormuz to Papua", 3, INK)
    cv.fill_rect(32, 186, W - 64, 2, RULE)

    # Grid: 2 columns x 3 rows
    gx, gy = 24, 202
    gw = (W - 2 * gx - 16) // 2
    gh = (H - gy - 48 - 2 * 16) // 3
    for i in range(6):
        cx = gx + (i % 2) * (gw + 16)
        cy = gy + (i // 2) * (gh + 16)
        draw_card(cv, cx, cy, gw, gh, i)

    # Footer
    fy = H - 34
    draw_text(cv, 32, fy,
              "Sources: AP \u00b7 Reuters \u00b7 BBC \u00b7 Just Security \u00b7 Level Headlines \u2014 4 Dec 2026",
              2, FOOTER)

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or (
        "/output" if os.path.isdir("/output") else ".")
    out = os.path.join(outdir, "entry.png")
    data = encode_png(cv.buf, W, H)
    with open(out, "wb") as f:
        f.write(data)
    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {out} sha256={digest} size={len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
