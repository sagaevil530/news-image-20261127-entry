# The World in One Day -- Friday 27 November 2026
# make.fun competition news-image-20261127
#
# A pure standard-library Python program. It draws a newspaper-style
# poster that sums up the world news of Friday 27 November 2026 and
# writes it to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
# No network, no randomness, no timestamps: two runs write identical bytes.

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 229)   # warm newsprint
NAVY = (22, 35, 63)       # masthead
RED = (192, 57, 43)       # accent / kickers
INK = (26, 26, 26)        # body text
MUTED = (96, 92, 82)      # secondary text
WHITE = (255, 255, 255)
BORDER = (198, 190, 168)
GOLD = (212, 160, 40)
ORANGE = (230, 126, 34)
SLATE = (70, 90, 110)
LIGHT_BLUE = (120, 150, 180)
SMOKE = (150, 150, 148)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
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
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", "..#.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "&": (".###.", "#...#", "#...#", ".#...", "#.#.#", "#..#.", ".##.#"),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..##", "#...#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": ("###..", "...#.", "...#.", "...#.", "...#.", "...#.", "###.."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "•": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
}
# Punctuation aliases that share a glyph.
for _a, _b in (("–", "-"), ("—", "-"), ("’", "'"), ("‘", "'"),
               ("“", '"'), ("”", '"')):
    FONT[_a] = FONT[_b]
BLANK = (".....", ".....", ".....", ".....", ".....", ".....", ".....")

CHAR_W = 6  # advance per character, in font units (5 glyph + 1 space)


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if text_width(trial, scale) <= max_width or not line:
                line = trial
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, width, height, color):
        self.width = width
        self.height = height
        self.pixels = bytearray(color * (width * height))

    def set_pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.width + x0) * 3
            self.pixels[i:i + len(row)] = row

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = thick // 2
        while True:
            self.fill_rect(x0 - half, y0 - half, thick, thick, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def filled_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def fill_polygon(self, points, color):
        """Scanline fill, even-odd rule; works for convex and concave shapes."""
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.height, max(ys) + 1)):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(xs[j] + 0.5))
                xb = min(self.width - 1, int(xs[j + 1] + 0.5))
                if xb >= xa:
                    self.fill_rect(xa, y, xb - xa + 1, 1, color)

    def draw_char(self, x, y, ch, scale, color):
        glyph = FONT.get(ch, BLANK)
        for row_i, row in enumerate(glyph):
            for col_i, cell in enumerate(row):
                if cell == "#":
                    self.fill_rect(x + col_i * scale, y + row_i * scale,
                                   scale, scale, color)

    def draw_text(self, x, y, text, scale, color):
        cx = x
        for ch in text:
            self.draw_char(cx, y, ch, scale, color)
            cx += CHAR_W * scale
        return cx

    def draw_text_centered(self, y, text, scale, color, cx_center=WIDTH // 2):
        w = text_width(text, scale)
        self.draw_text(cx_center - w // 2, y, text, scale, color)

    def draw_wrapped(self, x, y, text, scale, color, max_width, line_gap=6):
        lines = wrap_text(text, scale, max_width)
        for i, line in enumerate(lines):
            self.draw_text(x, y + i * (7 * scale + line_gap), line, scale, color)
        return len(lines)


# ------------------------------------------------------------------- icons
def icon_explosion(cv, cx, cy, r):
    """Starburst: gold outer star, orange inner star, red core."""
    import math
    outer = []
    inner = []
    for i in range(24):
        ang = math.pi * i / 12.0
        rad = r if i % 2 == 0 else int(r * 0.45)
        outer.append((cx + int(rad * math.cos(ang)),
                      cy + int(rad * math.sin(ang))))
        rad2 = int(r * 0.62) if i % 2 == 0 else int(r * 0.28)
        inner.append((cx + int(rad2 * math.cos(ang)),
                      cy + int(rad2 * math.sin(ang))))
    cv.fill_polygon(outer, GOLD)
    cv.fill_polygon(inner, ORANGE)
    cv.filled_circle(cx, cy, int(r * 0.22), RED)


def icon_drone(cv, cx, cy, w):
    """Small quadcopter seen from above: body, four arms, ring rotors."""
    half = int(w * 0.34)
    cv.line(cx - half, cy - half, cx + half, cy + half, NAVY, 4)
    cv.line(cx + half, cy - half, cx - half, cy + half, NAVY, 4)
    body = int(w * 0.16)
    cv.fill_rect(cx - body, cy - body // 2, 2 * body, body, NAVY)
    rotor = int(w * 0.13)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        rx = cx + sx * half
        ry = cy + sy * half
        cv.filled_circle(rx, ry, rotor, NAVY)
        cv.filled_circle(rx, ry, max(2, rotor // 2), PAPER)


def icon_gaza(cv, x, y, s):
    """City skyline with a rising smoke plume."""
    cv.fill_rect(x + 2, y + 30, 13, 26, SLATE)
    cv.fill_rect(x + 18, y + 20, 13, 36, NAVY)
    cv.fill_rect(x + 34, y + 34, 13, 22, SLATE)
    cv.filled_circle(x + 12, y + 16, 6, SMOKE)
    cv.filled_circle(x + 22, y + 8, 7, SMOKE)
    cv.filled_circle(x + 33, y + 14, 5, SMOKE)


def icon_refinery(cv, x, y, s):
    """Oil refinery towers with a flame."""
    cv.fill_rect(x + 6, y + 20, 10, 36, SLATE)
    cv.fill_rect(x + 24, y + 10, 10, 46, NAVY)
    cv.fill_rect(x + 40, y + 28, 10, 28, SLATE)
    for yy in (26, 34, 42, 50):
        cv.fill_rect(x + 6, yy, 10, 2, PAPER)
    for yy in (18, 26, 34, 42, 50):
        cv.fill_rect(x + 24, yy, 10, 2, PAPER)
    cv.fill_polygon([(x + 29, y + 2), (x + 24, y + 12), (x + 29, y + 10),
                     (x + 34, y + 12)], ORANGE)


def icon_storm(cv, x, y, s):
    """Storm cloud, lightning bolt and rain."""
    cv.filled_circle(x + 14, y + 22, 10, SLATE)
    cv.filled_circle(x + 28, y + 16, 12, SLATE)
    cv.filled_circle(x + 42, y + 22, 10, SLATE)
    cv.fill_rect(x + 6, y + 22, 44, 10, SLATE)
    cv.fill_polygon([(x + 30, y + 32), (x + 20, y + 48), (x + 27, y + 48),
                     (x + 23, y + 56), (x + 36, y + 38), (x + 29, y + 38)],
                    GOLD)
    cv.line(x + 10, y + 44, x + 8, y + 52, LIGHT_BLUE, 2)
    cv.line(x + 46, y + 44, x + 44, y + 52, LIGHT_BLUE, 2)


def icon_chart(cv, x, y, s):
    """Falling bar chart with a red down arrow."""
    cv.line(x + 4, y + 4, x + 4, y + 52, INK, 2)
    cv.line(x + 4, y + 52, x + 52, y + 52, INK, 2)
    cv.fill_rect(x + 10, y + 16, 10, 36, NAVY)
    cv.fill_rect(x + 24, y + 28, 10, 24, NAVY)
    cv.fill_rect(x + 38, y + 40, 10, 12, NAVY)
    cv.line(x + 8, y + 12, x + 50, y + 44, RED, 3)
    cv.fill_polygon([(x + 50, y + 44), (x + 42, y + 42), (x + 48, y + 52)],
                    RED)


def icon_court(cv, x, y, s):
    """Courthouse: pediment, three columns, base."""
    cv.fill_polygon([(x + 4, y + 20), (x + 52, y + 20), (x + 28, y + 6)],
                    NAVY)
    for cx in (12, 25, 38):
        cv.fill_rect(x + cx, y + 24, 6, 24, NAVY)
    cv.fill_rect(x + 4, y + 48, 48, 5, NAVY)
    cv.fill_rect(x + 2, y + 20, 52, 3, NAVY)


# ------------------------------------------------------------------ poster
PANELS = [
    {
        "kicker": "GAZA",
        "headline": "ISRAEL KILLS 10 IN GAZA",
        "summary": "Hamas weighs its response after the deadly strikes.",
        "icon": icon_gaza,
    },
    {
        "kicker": "SAUDI ARABIA",
        "headline": "HOUTHI STRIKE HITS ARAMCO REFINERY",
        "summary": "One worker killed at the Jazan plant; some operations halted.",
        "icon": icon_refinery,
    },
    {
        "kicker": "UNITED STATES",
        "headline": "STORM CUTS POWER TO 500,000+ HOMES",
        "summary": "Macy's 100th Thanksgiving parade moved to Saturday.",
        "icon": icon_storm,
    },
    {
        "kicker": "UNITED KINGDOM",
        "headline": "UK NET MIGRATION AT LOWEST SINCE 1997",
        "summary": "Figures fall to their lowest in nearly 30 years.",
        "icon": icon_chart,
    },
    {
        "kicker": "FRANCE",
        "headline": "DEPARDIEU TO STAND TRIAL",
        "summary": "Actor to face trial over alleged rape of an actress in 2018.",
        "icon": icon_court,
    },
]

ALSO_TODAY = [
    "Chess: Gukesh and Sindarov draw Game 3 of the World Championship",
    "Ibiza: diesel tanker capsizes; one person killed",
    "SpaceX: Musk says every US child will get two shares",
]


def build_image():
    cv = Canvas(WIDTH, HEIGHT, PAPER)

    # --- masthead ------------------------------------------------------
    cv.fill_rect(0, 0, WIDTH, 116, NAVY)
    cv.draw_text_centered(30, "THE WORLD IN ONE DAY", 6, WHITE)
    cv.draw_text_centered(84, "THE DAY'S WORLD NEWS IN ONE IMAGE", 2,
                          (180, 190, 210))
    cv.fill_rect(0, 116, WIDTH, 6, RED)

    # --- date strip ----------------------------------------------------
    date_text = "FRIDAY - 27 NOVEMBER 2026"
    cv.draw_text_centered(134, date_text, 4, RED)
    dw = text_width(date_text, 4)
    rule_y = 146
    cv.fill_rect(28, rule_y, (WIDTH - dw) // 2 - 48, 3, NAVY)
    cv.fill_rect(WIDTH - 28 - ((WIDTH - dw) // 2 - 48), rule_y,
                 (WIDTH - dw) // 2 - 48, 3, NAVY)
    cv.fill_rect(28, 172, WIDTH - 56, 2, BORDER)

    # --- lead story: Kuwait -------------------------------------------
    lx, ly, lw, lh = 28, 184, WIDTH - 56, 208
    cv.fill_rect(lx, ly, lw, lh, WHITE)
    cv.fill_rect(lx, ly, lw, 4, RED)
    for t in range(2):
        cv.fill_rect(lx, ly + t, lw, 1, BORDER)
        cv.fill_rect(lx, ly + lh - 1 - t, lw, 1, BORDER)
        cv.fill_rect(lx + t, ly, 1, lh, BORDER)
        cv.fill_rect(lx + lw - 1 - t, ly, 1, lh, BORDER)
    cv.draw_text(lx + 20, ly + 20, "KUWAIT - MIDDLE EAST", 2, RED)
    cv.draw_text(lx + 20, ly + 48, "DRONE STRIKE KILLS TWO", 4, INK)
    cv.draw_text(lx + 20, ly + 82, "ITALIANS IN KUWAIT", 4, INK)
    cv.draw_wrapped(lx + 20, ly + 130,
                    "Kuwait and Italy blame Iran for the attack on an "
                    "air-defence site. Tehran denies any role.",
                    2, MUTED, 660)
    icon_drone(cv, 858, 234, 96)
    icon_explosion(cv, 858, 334, 50)

    # --- story grid ----------------------------------------------------
    gx = [28, 532]
    gy = [408, 592, 776]
    pw, ph = 476, 168
    for idx, panel in enumerate(PANELS):
        px = gx[idx % 2]
        py = gy[idx // 2]
        cv.fill_rect(px, py, pw, ph, WHITE)
        cv.fill_rect(px, py, pw, 4, RED)
        cv.fill_rect(px, py, pw, 1, BORDER)
        cv.fill_rect(px, py + ph - 1, pw, 1, BORDER)
        cv.fill_rect(px, py, 1, ph, BORDER)
        cv.fill_rect(px + pw - 1, py, 1, ph, BORDER)
        cv.draw_text(px + 16, py + 16, panel["kicker"], 2, RED)
        panel["icon"](cv, px + pw - 72, py + 12, 1)
        head_lines = wrap_text(panel["headline"], 3, 360)
        for i, line in enumerate(head_lines):
            cv.draw_text(px + 16, py + 44 + i * 26, line, 3, INK)
        cv.draw_wrapped(px + 16, py + 104, panel["summary"], 2, MUTED, 444)

    # --- also today box (last grid cell) -------------------------------
    bx, by = gx[1], gy[2]
    cv.fill_rect(bx, by, pw, ph, (238, 232, 214))
    cv.fill_rect(bx, by, pw, 4, NAVY)
    cv.fill_rect(bx, by, pw, 1, BORDER)
    cv.fill_rect(bx, by + ph - 1, pw, 1, BORDER)
    cv.fill_rect(bx, by, 1, ph, BORDER)
    cv.fill_rect(bx + pw - 1, by, 1, ph, BORDER)
    cv.draw_text(bx + 16, by + 16, "ALSO TODAY", 2, RED)
    row_y = by + 44
    for item in ALSO_TODAY:
        cv.draw_text(bx + 16, row_y + 4, "•", 2, RED)
        cv.draw_wrapped(bx + 36, row_y, item, 2, INK, 420)
        row_y += 40

    # --- footer --------------------------------------------------------
    cv.draw_text_centered(
        962,
        "Reported 27 November 2026 - Sources: Reuters, BBC, "
        "The New York Times, AP",
        2, MUTED)

    return cv


# --------------------------------------------------------------------- PNG
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    stride = cv.width * 3
    for y in range(cv.height):
        raw.append(0)  # filter: none
        start = y * stride
        raw += cv.pixels[start:start + stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", cv.width, cv.height,
                                       8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(build_image())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
