#!/usr/bin/env python3
"""News poster for Sunday 29 November 2026.

Draws a one-page newspaper front page (1024x1024 PNG) with pure-stdlib
Python: no Pillow, no network, fully deterministic. The five stories are
the day's biggest reported events, researched on 29 Nov 2026:

  1. Spain votes in a snap general election (38.7m voters, 350 seats).
  2. Taiwan's opposition KMT sweeps local elections; nuclear referendum
     passes 62% to 38%.
  3. Two more tankers hit mines and burn near the Strait of Hormuz.
  4. A depot blast beside a school in Kunar, Afghanistan kills 10 and
     wounds 110, mostly children.
  5. Russian drone strikes kill at least 10 civilians in Ukraine.

Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
CREAM = (245, 241, 230)
INK = (20, 24, 34)
NAVY = (18, 33, 61)
NAVY2 = (28, 48, 88)
RED = (193, 39, 45)
GOLD = (232, 163, 61)
WHITE = (255, 255, 255)
GREY = (90, 96, 110)
LIGHT = (226, 220, 205)
SKY = (178, 205, 228)
SEA = (46, 92, 138)
SAND = (214, 186, 140)

# ------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits, written as strings, '#' = on.
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "00100", "01000", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap(s, scale, max_w):
    """Greedy word wrap; returns list of lines."""
    words = s.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                elif r * r - 2 * r <= d <= r * r:
                    self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1),
                                     (x1, y1, x2, y2),
                                     (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) // (by - ay))
            if len(xs) >= 2:
                for xx in range(min(xs), max(xs) + 1):
                    self.set(xx, yy, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s.upper():
            glyph = GLYPHS.get(ch, GLYPHS[" "])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)


# ------------------------------------------------------------- illustrations
def draw_ballot(cv, x, y, w, h):
    """Ballot box with a checked paper: voting (Spain / Taiwan)."""
    cv.fill_rect(x, y, w, h, (233, 228, 214))
    cv.fill_rect(x + 28, y + 58, 124, 62, RED)          # box
    cv.fill_rect(x + 28, y + 52, 124, 8, (150, 25, 30))  # lid
    cv.fill_rect(x + 78, y + 56, 24, 4, INK)            # slot
    cv.fill_rect(x + 52, y + 8, 76, 52, WHITE)          # paper
    cv.rect(x + 52, y + 8, 76, 52, INK, 2)
    cv.line(x + 62, y + 32, x + 76, y + 46, RED)
    cv.line(x + 76, y + 46, x + 118, y + 14, RED)
    cv.line(x + 63, y + 34, x + 77, y + 48, RED)
    cv.line(x + 77, y + 48, x + 119, y + 16, RED)
    cv.line(x + 62, y + 32, x + 76, y + 46, RED)
    cv.text(x + 62, y + 14, "X", 2, INK)


def draw_tanker(cv, x, y, w, h):
    """Tanker on the sea with a mine blast: Hormuz."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.fill_rect(x, y + 88, w, h - 88, SEA)
    for wx in range(x + 6, x + w - 6, 26):
        cv.line(wx, y + 100, wx + 12, y + 100, WHITE)
        cv.line(wx + 4, y + 112, wx + 16, y + 112, WHITE)
    cv.fill_rect(x + 22, y + 66, 118, 26, (60, 60, 66))  # hull
    cv.triangle(x + 140, y + 66, x + 166, y + 66, x + 140, y + 92, (60, 60, 66))
    cv.fill_rect(x + 40, y + 44, 34, 22, (200, 60, 40))  # bridge
    cv.fill_rect(x + 84, y + 52, 8, 14, (200, 60, 40))   # funnel
    # explosion star
    ex, ey = x + 132, y + 26
    for ang in range(0, 360, 30):
        import math
        r1 = 26 if ang % 60 == 0 else 12
        x1 = ex + int(r1 * math.cos(math.radians(ang)))
        y1 = ey + int(r1 * math.sin(math.radians(ang)))
        cv.line(ex, ey, x1, y1, GOLD)
    cv.circle(ex, ey, 12, GOLD)
    cv.circle(ex, ey, 6, RED)
    # mine
    cv.circle(x + 30, y + 40, 7, INK)
    for dx, dy in ((-8, 0), (8, 0), (0, -8), (0, 8)):
        cv.line(x + 30, y + 40, x + 30 + dx, y + 40 + dy, INK)


def draw_school(cv, x, y, w, h):
    """Schoolhouse with a warning sign: Kunar, Afghanistan."""
    cv.fill_rect(x, y, w, h, (233, 228, 214))
    cv.fill_rect(x + 26, y + 62, 128, 58, (196, 164, 120))  # walls
    cv.triangle(x + 14, y + 62, x + 166, y + 62, x + 90, y + 24, RED)  # roof
    cv.fill_rect(x + 78, y + 88, 24, 32, (90, 60, 30))     # door
    cv.fill_rect(x + 38, y + 74, 18, 16, SKY)              # windows
    cv.fill_rect(x + 124, y + 74, 18, 16, SKY)
    cv.rect(x + 38, y + 74, 18, 16, INK, 1)
    cv.rect(x + 124, y + 74, 18, 16, INK, 1)
    # warning triangle
    tx, ty = x + 128, y + 8
    cv.triangle(tx, ty + 34, tx + 40, ty + 34, tx + 20, ty, GOLD)
    cv.fill_rect(tx + 18, ty + 12, 4, 12, INK)
    cv.fill_rect(tx + 18, ty + 27, 4, 4, INK)


def draw_drone(cv, x, y, w, h):
    """Quadcopter drone over a town skyline: Ukraine."""
    cv.fill_rect(x, y, w, h, (36, 44, 66))
    cv.circle(x + 90, y + 112, 2, GOLD)
    cv.circle(x + 120, y + 112, 2, GOLD)
    cv.circle(x + 150, y + 112, 2, GOLD)
    for bx, bw, bh in ((x + 8, 26, 34), (x + 42, 20, 52), (x + 70, 30, 26),
                       (x + 108, 22, 44), (x + 138, 28, 30)):
        cv.fill_rect(bx, y + h - bh, bw, bh, (24, 30, 48))
    for bx, by in ((x + 18, y + h - 40), (x + 52, y + h - 58),
                   (x + 122, y + h - 50), (x + 152, y + h - 36)):
        cv.fill_rect(bx, by, 5, 5, GOLD)
    # drone body
    cv.fill_rect(x + 62, y + 34, 56, 18, (200, 200, 205))
    cv.circle(x + 90, y + 43, 8, (120, 124, 132))
    cv.fill_rect(x + 86, y + 52, 8, 10, (120, 124, 132))
    for px, py in ((x + 48, y + 30), (x + 132, y + 30),
                   (x + 48, y + 56), (x + 132, y + 56)):
        cv.line(x + 62, y + 43, px, py, (150, 152, 158))
        cv.line(px - 14, py, px + 14, py, WHITE)
        cv.circle(px, py, 4, (90, 92, 98))
    # searchlight
    cv.triangle(x + 86, y + 62, x + 98, y + 62, x + 74, y + 96, (232, 200, 90))
    cv.triangle(x + 86, y + 62, x + 98, y + 62, x + 112, y + 96, (232, 200, 90))


# ---------------------------------------------------------------- stories
STORIES = [
    {
        "kicker": "SPAIN  -  ELECTION",
        "color": RED,
        "headline": "SPAIN VOTES IN SNAP ELECTION",
        "body": "38.7 MILLION VOTERS CHOOSE 350 MPS; POLLS PUT THE "
                "CONSERVATIVE PEOPLE'S PARTY AHEAD AS COUNTING BEGINS.",
        "draw": draw_ballot,
    },
    {
        "kicker": "TAIWAN  -  ELECTIONS",
        "color": (0, 110, 90),
        "headline": "TAIWAN'S OPPOSITION SWEEPS LOCAL VOTE",
        "body": "KMT TAKES 11 OF 22 MAYOR AND COUNTY POSTS; VOTERS BACK "
                "RESTARTING NUCLEAR POWER, 62% TO 38%.",
        "draw": draw_ballot,
    },
    {
        "kicker": "STRAIT OF HORMUZ  -  MINES",
        "color": SEA,
        "headline": "TWO MORE TANKERS HIT MINES",
        "body": "SHIPS EXPLODE AND BURN NEAR KHASAB AFTER STRIKING MINES; "
                "IRAN'S NAVY REPORTS THE BLASTS AMID GULF TENSION.",
        "draw": draw_tanker,
    },
    {
        "kicker": "AFGHANISTAN  -  KUNAR",
        "color": (150, 90, 20),
        "headline": "SCHOOL BLAST KILLS 10, WOUNDS 110",
        "body": "A MINING-EXPLOSIVES DEPOT BESIDE A SCHOOL IN ASADABAD "
                "EXPLODES; MOST OF THE VICTIMS ARE CHILDREN.",
        "draw": draw_school,
    },
    {
        "kicker": "UKRAINE  -  WAR",
        "color": (40, 60, 120),
        "headline": "DRONE STRIKES KILL 10 CIVILIANS",
        "body": "RUSSIAN DRONES HIT TOWNS OVERNIGHT, SEVEN DEAD IN NIZHYN; "
                "KYIV SAYS ITS SEA DRONES SANK A RUSSIAN CORVETTE.",
        "draw": draw_drone,
    },
]

FOOTER = ("ALSO: LOS ANGELES SHAKEN BY 5.0 QUAKE  -  SPAIN REACH DAVIS CUP "
          "FINAL  -  100TH MACY'S PARADE STEPS OFF A DAY LATE")


def build():
    cv = Canvas(W, H, CREAM)

    # ---- masthead
    cv.fill_rect(0, 0, W, 158, NAVY)
    cv.fill_rect(0, 158, W, 4, GOLD)
    cv.text_center(W // 2, 22, "THE WORLD IN ONE DAY", 5, WHITE)
    cv.text_center(W // 2, 76, "SUNDAY, 29 NOVEMBER 2026", 3, GOLD)
    cv.text_center(W // 2, 118, "FIVE STORIES THAT DEFINED THE DAY", 2, (200, 208, 224))

    # ---- story rows
    y = 180
    row_h, gap = 138, 8
    for i, st in enumerate(STORIES):
        cv.fill_rect(28, y, W - 56, row_h, WHITE)
        cv.rect(28, y, W - 56, row_h, LIGHT, 1)
        cv.fill_rect(28, y, 6, row_h, st["color"])
        st["draw"](cv, 44, y + 8, 168, row_h - 16)
        tx = 232
        cv.text(tx, y + 16, st["kicker"], 2, st["color"])
        cv.text(tx, y + 40, st["headline"], 3, INK)
        lines = wrap(st["body"], 2, W - 56 - (tx - 28) - 24)
        ly = y + 74
        for line in lines[:3]:
            cv.text(tx, ly, line, 2, (52, 56, 66))
            ly += 20
        y += row_h + gap

    # ---- footer strip
    fy = y + 4
    cv.fill_rect(28, fy, W - 56, 62, NAVY2)
    flines = wrap(FOOTER, 2, W - 56 - 48)
    ly = fy + 10
    for line in flines[:2]:
        cv.text_center(W // 2, ly, line, 2, WHITE)
        ly += 20
    cv.text_center(W // 2, H - 26, "THE WORLD IN ONE DAY  -  29 NOVEMBER 2026",
                   2, GREY)
    return cv


# ------------------------------------------------------------------- png
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * stride:(yy + 1) * stride]

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
