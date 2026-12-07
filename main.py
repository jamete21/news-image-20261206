#!/usr/bin/env python3
"""News in one image: Sunday, 6 December 2026.

Draws a clean one-page newspaper front page (1024x1024 PNG) that sums up
three verified world stories from 6 December 2026. Everything is drawn
from scratch with the standard library only: a small 5x7 bitmap font, a
pixel canvas, and a hand-rolled PNG encoder. No randomness, no clock, no
environment input, so the output bytes are identical on every run.
"""

import hashlib
import os
import struct
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
WIDTH = 1024
HEIGHT = 1024

PAPER = (250, 247, 240)
INK = (17, 17, 17)
RED = (176, 42, 30)
BLUE = (29, 78, 137)
GREY = (110, 108, 100)
LIGHT = (232, 228, 218)

# ---------------------------------------------------------------- font
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is empty.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10011", "10101", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00010", "00100", "00100", "00100"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "00100", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "%": ("10001", "10010", "00010", "00100", "01000", "01001", "10001"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "/": ("00001", "00001", "00010", "00010", "00100", "01000", "10000"),
    "(": ("00011", "00100", "01000", "01000", "01000", "00100", "00011"),
    ")": ("11000", "00100", "00010", "00010", "00010", "00100", "11000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def put(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, colour)

    def hline(self, x, y, w, colour, thick=1):
        self.rect(x, y, w, thick, colour)

    def vline(self, x, y, h, colour, thick=1):
        self.rect(x, y, thick, h, colour)

    def circle(self, cx, cy, r, colour, fill=False):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.put(xx, yy, colour)
                elif abs(d - r * r) <= r * 2:
                    self.put(xx, yy, colour)

    def line(self, x0, y0, x1, y1, colour, thick=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = round(x0 + (x1 - x0) * s / steps)
            y = round(y0 + (y1 - y0) * s / steps)
            self.rect(x, y, thick, thick, colour)

    def triangle(self, pts, colour):
        (x0, y0), (x1, y1), (x2, y2) = pts
        top = min(y0, y1, y2)
        bottom = max(y0, y1, y2)
        for yy in range(top, bottom + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by) or yy == bottom:
                    t = (yy - ay) / (by - ay)
                    xs.append(ax + (bx - ax) * t)
            if len(xs) >= 2:
                self.hline(int(min(xs)), yy, int(max(xs)) - int(min(xs)) + 1, colour)

    def text(self, x, y, string, scale, colour):
        cursor = x
        for ch in string:
            glyph = FONT.get(ch, FONT[" "])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        self.rect(cursor + col * scale, y + row * scale,
                                  scale, scale, colour)
            cursor += 6 * scale
        return cursor

    def text_width(self, string, scale):
        return len(string) * 6 * scale - scale

    def centre(self, y, string, scale, colour):
        x = (self.width - self.text_width(string, scale)) // 2
        self.text(x, y, string, scale, colour)

    def wrap(self, x, y, string, scale, colour, max_width, line_gap):
        words = string.split(" ")
        lines = []
        current = ""
        for word in words:
            trial = (current + " " + word).strip()
            if self.text_width(trial, scale) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        for line in lines:
            self.text(x, y, line, scale, colour)
            y += 7 * scale + line_gap
        return y

# ---------------------------------------------------------------- png
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out

def encode_png(canvas):
    raw = bytearray()
    row_bytes = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        start = y * row_bytes
        raw += canvas.pixels[start:start + row_bytes]
    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))

# ---------------------------------------------------------------- icons
def icon_search(canvas, x, y, size, colour):
    # Magnifier over waves: the renewed hunt for MH370.
    cx, cy, r = x + size // 3, y + size // 3, size // 4
    canvas.circle(cx, cy, r, colour, fill=False)
    canvas.line(cx + r - 4, cy + r - 4, x + size - 8, y + size - 8, colour, 6)
    for i, wy in enumerate((y + size - 34, y + size - 20, y + size - 6)):
        canvas.line(x + 8 + i * 6, wy, x + size - 8 - i * 6, wy, colour, 4)

def icon_mine(canvas, x, y, size, colour):
    # Mountain outline with a crossed pick: the Reko Diq mine.
    ax, ay = x + 8, y + size - 10
    bx, by = x + size // 2, y + 14
    cx, cy = x + size - 8, y + size - 10
    canvas.line(ax, ay, bx, by, colour, 6)
    canvas.line(bx, by, cx, cy, colour, 6)
    canvas.line(ax, ay, cx, cy, colour, 6)
    canvas.line(x + 22, y + 34, x + size - 22, y + size - 34, colour, 5)
    canvas.line(x + size - 22, y + 34, x + 22, y + size - 34, colour, 5)

def icon_rates(canvas, x, y, size, colour):
    # Rising bars and an upward arrow: the Bank of Japan rate move.
    base = y + size - 12
    heights = (26, 44, 62, 84)
    for i, h in enumerate(heights):
        bx = x + 12 + i * (size - 24) // 4
        canvas.rect(bx, base - h, 22, h, colour)
    canvas.line(x + 10, base - 96, x + size - 10, base - 96, colour, 5)
    canvas.line(x + size - 10, base - 96, x + size - 26, base - 110, colour, 5)
    canvas.line(x + size - 10, base - 96, x + size - 26, base - 82, colour, 5)

ICONS = (icon_search, icon_mine, icon_rates)

# ---------------------------------------------------------------- stories
STORIES = [
    {
        "kicker": "AVIATION  .  MALAYSIA",
        "headline": "MH370 SEARCH RESUMES",
        "body": ("AFTER MORE THAN 12 YEARS, THE HUNT FOR MALAYSIA AIRLINES "
                 "FLIGHT MH370 IS BACK ON. FAMILIES WERE TOLD THE SEARCH OF "
                 "THE SOUTHERN INDIAN OCEAN RESUMES. OCEAN INFINITY WILL "
                 "SCAN 15,000 SQ KM - PAID $70M ONLY IF THE WRECK IS FOUND."),
        "colour": BLUE,
    },
    {
        "kicker": "PAKISTAN  .  MINING",
        "headline": "MINE ATTACK HALTS REKO DIQ",
        "body": ("BARRICK HAS SUSPENDED ALL WORK AT ITS REKO DIQ COPPER-GOLD "
                 "PROJECT AFTER MILITANTS KILLED EIGHT HOSTAGES, INCLUDING "
                 "ONE AUSTRALIAN AND TWO SOUTH AFRICANS. SEVEN ATTACKERS "
                 "WERE KILLED IN THE RESCUE."),
        "colour": RED,
    },
    {
        "kicker": "JAPAN  .  ECONOMY",
        "headline": "BANK OF JAPAN SET TO HIKE RATES",
        "body": ("THE BANK OF JAPAN HAS TOLD THE GOVERNMENT IT PLANS TO LIFT "
                 "ITS POLICY RATE TO 1.5% FROM 1.25% AT ITS DECEMBER 17-18 "
                 "MEETING, KYODO REPORTED - THE NEXT STEP UP AFTER HAWKISH "
                 "SIGNALS FROM GOVERNOR KAZUO UEDA."),
        "colour": BLUE,
    },
]

# ---------------------------------------------------------------- page
def draw_page():
    c = Canvas(WIDTH, HEIGHT, PAPER)
    margin = 42
    inner = WIDTH - 2 * margin

    # Masthead.
    c.hline(margin, 30, inner, INK, 5)
    c.centre(52, "THE WORLD IN ONE DAY", 7, INK)
    c.centre(112, "SUNDAY, 6 DECEMBER 2026", 3, RED)
    c.hline(margin, 148, inner, RED, 4)
    c.centre(162, "THREE STORIES THAT SHAPED THE DAY", 2, GREY)

    # Story blocks.
    y = 196
    block_h = 246
    for i, story in enumerate(STORIES):
        icon_size = 128
        icon_x = margin + 6
        icon_y = y + 62
        c.rect(icon_x - 4, icon_y - 4, icon_size + 8, icon_size + 8, LIGHT)
        c.rect(icon_x - 4, icon_y - 4, icon_size + 8, 4, story["colour"])
        ICONS[i](c, icon_x, icon_y, icon_size, story["colour"])

        text_x = margin + icon_size + 34
        text_w = WIDTH - margin - text_x
        c.text(text_x, y, story["kicker"], 2, story["colour"])
        c.text(text_x, y + 26, story["headline"], 4, INK)
        c.hline(text_x, y + 62, text_w, LIGHT, 2)
        c.wrap(text_x, y + 78, story["body"], 2, INK, text_w, 6)

        y += block_h
        if i < len(STORIES) - 1:
            c.hline(margin, y - 18, inner, LIGHT, 2)

    # Footer.
    c.hline(margin, 946, inner, INK, 3)
    c.centre(962, "SOURCES: REUTERS  .  NPR / ASSOCIATED PRESS  .  KYODO", 2, GREY)
    c.centre(984, "THE WORLD IN ONE DAY  -  6 DECEMBER 2026", 2, GREY)
    return c

def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", str(HERE)))
    out_dir.mkdir(parents=True, exist_ok=True)
    data = encode_png(draw_page())
    digest = hashlib.sha256(data).hexdigest()
    # The page is fully deterministic, so the digest is a fixed constant.
    # Any accidental change to the drawing code trips this assert.
    expected = "ab24470e464a601b19a294752275b5ca47db829aa517305254a888b10962e085"
    assert digest == expected, f"sha256 mismatch: {digest} != {expected}"
    target = out_dir / "entry.png"
    target.write_bytes(data)
    print(f"wrote {target} ({len(data)} bytes) sha256={digest}")

if __name__ == "__main__":
    main()
