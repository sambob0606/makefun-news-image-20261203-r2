"""Sum up Thursday 3 December 2026 world news in one image.

The program draws a 1024x1024 newspaper front page with the Python
standard library only and writes it as a PNG to entry.png inside the
output directory (/output in the grader, MAKEFUN_OUTPUT_DIR locally).
Every run writes the same bytes: the drawing is fixed and the PNG
encoder emits no time or random chunks.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (20, 20, 20)
WHITE = (255, 255, 255)
RED = (193, 39, 45)
NAVY = (29, 53, 87)
TEAL = (23, 126, 112)
AMBER = (224, 159, 62)
PLUM = (106, 62, 117)
SLATE = (71, 85, 105)
GRAY = (100, 100, 100)
SKY = (168, 205, 230)
FLAME = (240, 120, 40)
GOLD = (245, 197, 66)

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#.##", "#..##"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
}


class Canvas:
    def __init__(self, width, height, color):
        self.width = width
        self.height = height
        self.px = bytearray(color * (width * height))

    def set(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def frame(self, x, y, w, h, color, t=3):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, t=4):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d <= r * r:
                    self.set(xx, yy, color)

    def line(self, x0, y0, x1, y1, color, t=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x - t // 2, y - t // 2, t, t, color)

    def tri(self, x0, y0, x1, y1, x2, y2, color):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if den == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, color)

    def text(self, x, y, s, color, scale=3, spacing=1):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == "#":
                        self.rect(cx + col * scale, y + row * scale, scale, scale, color)
            cx += (5 + spacing) * scale
        return cx - x

    def text_width(self, s, scale=3, spacing=1):
        return len(s) * (5 + spacing) * scale - spacing * scale

    def centered(self, cx, y, s, color, scale=3, spacing=1):
        w = self.text_width(s, scale, spacing)
        self.text(cx - w // 2, y, s, color, scale, spacing)

    def wrap(self, x, y, s, color, scale, max_width, line_gap=10):
        words = s.upper().split()
        lines = []
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_width(trial, scale) <= max_width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        yy = y
        for ln in lines:
            self.text(x, yy, ln, color, scale)
            yy += 7 * scale + line_gap
        return yy


def icon_building(c, x, y):
    c.rect(x + 18, y + 30, 64, 70, SLATE)
    for r in range(4):
        for col in range(3):
            c.rect(x + 28 + col * 18, y + 40 + r * 16, 10, 9, GOLD)
    c.tri(x + 62, y + 6, x + 76, y + 26, x + 50, y + 22, FLAME)
    c.circle(x + 66, y + 24, 10, RED)
    c.line(x + 66, y + 24, x + 90, y + 8, FLAME, 4)
    c.line(x + 66, y + 24, x + 94, y + 34, FLAME, 4)


def icon_chip(c, x, y):
    c.rect(x + 26, y + 26, 52, 52, NAVY)
    c.rect(x + 40, y + 40, 24, 24, SKY)
    for i in range(4):
        c.rect(x + 32 + i * 13, y + 14, 6, 12, NAVY)
        c.rect(x + 32 + i * 13, y + 78, 6, 12, NAVY)
        c.rect(x + 14, y + 32 + i * 13, 12, 6, NAVY)
        c.rect(x + 78, y + 32 + i * 13, 12, 6, NAVY)
    c.text(x + 44, y + 46, "AI", WHITE, 2)


def icon_ship(c, x, y):
    c.rect(x + 8, y + 78, 88, 10, TEAL)
    c.tri(x + 14, y + 78, x + 86, y + 78, x + 74, y + 58, NAVY)
    c.rect(x + 24, y + 58, 52, 20, NAVY)
    c.rect(x + 30, y + 42, 14, 16, RED)
    c.rect(x + 48, y + 42, 14, 16, AMBER)
    c.tri(x + 66, y + 18, x + 82, y + 44, x + 54, y + 44, FLAME)
    c.circle(x + 68, y + 42, 8, GOLD)


def icon_columns(c, x, y):
    c.tri(x + 52, y + 10, x + 94, y + 34, x + 10, y + 34, PLUM)
    c.rect(x + 8, y + 34, 88, 8, PLUM)
    for i in range(4):
        c.rect(x + 16 + i * 20, y + 46, 9, 34, PLUM)
    c.rect(x + 8, y + 82, 88, 8, PLUM)
    c.circle(x + 52, y + 24, 5, WHITE)


def icon_waves(c, x, y):
    c.tri(x + 6, y + 62, x + 44, y + 14, x + 82, y + 62, SLATE)
    c.tri(x + 34, y + 26, x + 44, y + 14, x + 54, y + 26, WHITE)
    for r in range(3):
        yy = y + 66 + r * 10
        for i in range(5):
            c.line(x + 6 + i * 18, yy + 4, x + 14 + i * 18, yy - 3, TEAL, 3)
            c.line(x + 14 + i * 18, yy - 3, x + 24 + i * 18, yy + 4, TEAL, 3)


def icon_thermo(c, x, y):
    c.circle(x + 52, y + 52, 34, SKY)
    c.ring(x + 52, y + 52, 34, NAVY, 4)
    c.line(x + 20, y + 52, x + 84, y + 52, NAVY, 3)
    c.line(x + 52, y + 20, x + 52, y + 84, NAVY, 3)
    c.rect(x + 78, y + 16, 8, 44, RED)
    c.circle(x + 82, y + 66, 9, RED)
    c.rect(x + 80, y + 24, 4, 38, GOLD)


STORIES = [
    ("KYIV, UKRAINE", RED, icon_building,
     "RUSSIAN STRIKE HITS MALL", "AT LEAST 4 KILLED", "REUTERS"),
    ("WASHINGTON, USA", NAVY, icon_chip,
     "NVIDIA CHIEF HUANG GRILLED", "SENATORS PRESS HIM ON CHINA", "REUTERS"),
    ("STRAIT OF HORMUZ", TEAL, icon_ship,
     "TANKER EXPLODES ON SEA MINE", "IRAN'S GUARDS SAY", "REUTERS"),
    ("JERUSALEM", PLUM, icon_columns,
     "EISENKOT BACK ON TRACK", "BID TO OUST NETANYAHU REVIVES", "REUTERS"),
    ("NEPAL", SLATE, icon_waves,
     "NEARLY 4,000 FLOOD-MISSING", "DECLARED LEGALLY DEAD", "AP"),
    ("THE PLANET", AMBER, icon_thermo,
     "NOVEMBER HEAT RECORD", "2.05C ABOVE PRE-INDUSTRIAL", "COPERNICUS (PRELIM.)"),
]


def draw():
    c = Canvas(W, H, PAPER)
    c.rect(0, 0, W, 10, RED)
    c.centered(W // 2, 26, "THURSDAY", RED, 4)
    c.centered(W // 2, 64, "3 DECEMBER 2026", INK, 10)
    c.centered(W // 2, 150, "THE WORLD IN ONE DAY", NAVY, 5)
    c.rect(32, 198, W - 64, 4, INK)
    margin = 32
    gap = 14
    panel_w = (W - 2 * margin - gap) // 2
    panel_h = 218
    top = 214
    for idx, (place, color, icon, head, sub, src) in enumerate(STORIES):
        col = idx % 2
        row = idx // 2
        x = margin + col * (panel_w + gap)
        y = top + row * (panel_h + gap)
        c.rect(x, y, panel_w, panel_h, WHITE)
        c.frame(x, y, panel_w, panel_h, color, 4)
        c.rect(x, y, panel_w, 42, color)
        c.text(x + 14, y + 8, place, WHITE, 4)
        icon(c, x + 12, y + 58)
        tx = x + 126
        ty = c.wrap(tx, y + 56, head, INK, 4, panel_w - 142, 8)
        c.wrap(tx, ty + 2, sub, color, 3, panel_w - 142, 6)
        c.text(tx, y + panel_h - 28, src, GRAY, 2)
    tick_y = top + 3 * panel_h + 2 * gap + 12
    c.rect(0, tick_y, W, H - tick_y, NAVY)
    c.centered(W // 2, tick_y + 16, "BITCOIN FALLS 14% TO TWO-YEAR LOW", WHITE, 4)
    c.centered(W // 2, tick_y + 54, "COGNITION RAISES $3BN AT $78BN VALUE", GOLD, 3)
    return c


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(draw())
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
