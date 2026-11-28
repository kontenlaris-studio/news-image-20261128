#!/usr/bin/env python3
"""News Image 28 Nov 2026 — one 1024x1024 poster of the day's world news.

Pure stdlib: the bitmap font is drawn by hand and the PNG is encoded
with zlib + struct, so the poster is byte-identical on every run.
"""

import hashlib
import os
import struct
import zlib

W = 1024
H = 1024

# --- palette -------------------------------------------------------------
NAVY = (14, 22, 38)
PANEL = (22, 35, 58)
PANEL_EDGE = (42, 59, 92)
WHITE = (245, 247, 250)
MUTED = (159, 176, 204)
GOLD = (242, 183, 5)
RED = (230, 57, 70)
INK = (10, 16, 28)

# --- 5x7 bitmap font: each glyph is 7 rows, bit 4 = leftmost pixel ------
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
}

# --- the day's stories (all verified 28 Nov 2026, Reuters / AP) ---------
LEAD = {
    "kicker": "BLACK FRIDAY",
    "accent": GOLD,
    "headline": "ONLINE SALES HIT A RECORD $13.1 BILLION",
    "sub": "US SHOPPERS SPENT 11.1% MORE THAN LAST YEAR - ADOBE ANALYTICS",
    "sub2": "CYBER MONDAY FORECAST: $15.1B - 5-DAY TOTAL NEARS $47.5B",
    "stat": "$13.1B",
    "stat_sub": "+11.1% VS 2025",
}

STORIES = [
    {
        "kicker": "UKRAINE",
        "accent": (76, 154, 255),
        "headline": "AT LEAST 10 KILLED AS DRONE WAR ESCALATES",
        "detail": "7 killed in Nizhyn. Russia says it downed 1,246 Ukrainian drones overnight - a near-record.",
    },
    {
        "kicker": "SPAIN",
        "accent": (255, 107, 107),
        "headline": "14 DEAD ON MIGRANT BOAT OFF CANARY ISLANDS",
        "detail": "The deadly crossing puts migration at the centre of Spain's election eve.",
    },
    {
        "kicker": "FRANCE",
        "accent": (123, 211, 137),
        "headline": "MARCHES SHRINK: 44,500 TAKE TO STREETS",
        "detail": "12,500 in Paris. Protests over the cost of living and violence against women.",
    },
    {
        "kicker": "SPAIN VOTES",
        "accent": (199, 146, 234),
        "headline": "SPAIN VOTES SUNDAY IN SNAP ELECTION",
        "detail": "Sanchez seeks a majority; polls point to a right-wing coalition taking power.",
    },
    {
        "kicker": "EUROPE",
        "accent": (78, 205, 196),
        "headline": "EU DELAYS HYBRID EMISSIONS RULE TO 2030",
        "detail": "Plug-in hybrid ratings update postponed - relief for European carmakers.",
    },
]

NUMBERS = [
    ("$13.1B", "BLACK FRIDAY ONLINE"),
    ("1,246", "DRONES DOWNED"),
    ("44,500", "FRENCH MARCHERS"),
]


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.px[base:base + (x1 - x0) * 3] = bytes(color) * (x1 - x0)

    def frame(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def glyph(self, ch, x, y, scale, color):
        rows = GLYPHS.get(ch.upper(), GLYPHS["?"])
        for r, bits in enumerate(rows):
            for c, bit in enumerate(bits):
                if bit == "1":
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, s, x, y, scale, color):
        cx = x
        for ch in s:
            if ch == "\n":
                continue
            self.glyph(ch, cx, y, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale

    def wrap(self, s, scale, max_w):
        words = s.split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_w(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def write_png(path, canvas):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        row = canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3]
        raw.extend(row)
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += chunk(b"IHDR", ihdr)
    blob += chunk(b"IDAT", comp)
    blob += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(blob)
    return len(blob)


def render():
    c = Canvas(W, H, NAVY)

    # masthead
    c.rect(0, 0, W, 118, INK)
    c.rect(0, 118, W, 4, GOLD)
    c.text("THE WORLD TODAY", 28, 26, 5, WHITE)
    c.text("SATURDAY - 28 NOVEMBER 2026", 28, 76, 2, GOLD)
    c.text("6 STORIES", 1024 - 28 - c.text_w("6 STORIES", 2), 76, 2, MUTED)

    # lead panel
    lx, ly, lw, lh = 28, 134, 968, 266
    c.rect(lx, ly, lw, lh, PANEL)
    c.frame(lx, ly, lw, lh, PANEL_EDGE)
    c.rect(lx, ly, lw, 8, LEAD["accent"])
    c.rect(lx + 28, ly + 30, c.text_w(LEAD["kicker"], 2) + 24, 30, RED)
    c.text(LEAD["kicker"], lx + 40, ly + 36, 2, WHITE)
    head_lines = c.wrap(LEAD["headline"], 4, 600)
    hy = ly + 84
    for line in head_lines:
        c.text(line, lx + 28, hy, 4, WHITE)
        hy += 36
    # sublines wrap inside the text column so they never reach the stat block
    sy = hy + 8
    for line in c.wrap(LEAD["sub"], 2, 600):
        c.text(line, lx + 28, sy, 2, MUTED)
        sy += 26
    for line in c.wrap(LEAD["sub2"], 2, 600):
        c.text(line, lx + 28, sy, 2, MUTED)
        sy += 26
    # stat block on the right
    sx = lx + lw - 300
    c.rect(sx - 24, ly + 30, 3, lh - 60, PANEL_EDGE)
    c.text(LEAD["stat"], sx, ly + 92, 6, GOLD)
    c.text(LEAD["stat_sub"], sx + 6, ly + 150, 2, WHITE)
    c.text("RECORD DAY", sx + 6, ly + 180, 2, MUTED)

    # story grid: 2 rows x 3 columns
    gx, gy = 28, 416, 
    cw, chh, gap = 312, 272, 16
    slots = STORIES + [None]
    for i, story in enumerate(slots):
        col, row = i % 3, i // 3
        x = gx + col * (cw + gap)
        y = gy + row * (chh + gap)
        if story is None:
            # by-the-numbers panel
            c.rect(x, y, cw, chh, INK)
            c.frame(x, y, cw, chh, GOLD)
            c.text("BY THE NUMBERS", x + 20, y + 22, 2, GOLD)
            ny = y + 62
            for val, lab in NUMBERS:
                c.text(val, x + 20, ny, 3, WHITE)
                c.text(lab, x + 20, ny + 30, 1, MUTED)
                ny += 66
            continue
        c.rect(x, y, cw, chh, PANEL)
        c.frame(x, y, cw, chh, PANEL_EDGE)
        c.rect(x, y, cw, 8, story["accent"])
        c.text(story["kicker"], x + 20, y + 24, 2, story["accent"])
        lines = c.wrap(story["headline"], 2, cw - 40)
        hy = y + 58
        for line in lines[:3]:
            c.text(line, x + 20, hy, 2, WHITE)
            hy += 26
        dlines = c.wrap(story["detail"], 1, cw - 40)
        dy = y + 58 + 3 * 26 + 10
        for line in dlines[:5]:
            c.text(line, x + 20, dy, 1, MUTED)
            dy += 12

    # footer
    foot = "SOURCES: REUTERS - AP - MASTERCARD SPENDINGPULSE  |  ALL STORIES 28 NOVEMBER 2026"
    c.text(foot, (W - c.text_w(foot, 1)) // 2, 992, 1, MUTED)
    return c


def main():
    canvas = render()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png", canvas)
    digest = hashlib.sha256(open("/output/entry.png", "rb").read()).hexdigest()
    print("poster: /output/entry.png  %d bytes  sha256 %s" % (size, digest))


if __name__ == "__main__":
    main()
