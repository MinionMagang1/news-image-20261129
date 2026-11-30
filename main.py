import os
import struct
import zlib
from pathlib import Path

W = 1024
H = 1024
PX = bytearray(W * H * 3)

NAVY = (8, 27, 54)
PAPER = (247, 243, 232)
INK = (18, 28, 43)
WHITE = (255, 255, 255)
YELLOW = (245, 197, 66)
RED = (190, 45, 45)
BLUE = (35, 99, 180)
TEAL = (0, 128, 128)
GREEN = (35, 139, 69)
ORANGE = (230, 126, 34)
PURPLE = (105, 70, 160)
GREY = (90, 100, 115)
LIGHT = (222, 231, 242)

FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ":": [".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."],
    ";": [".....", "..#..", "..#..", ".....", "..#..", "..#..", ".#..."],
    ",": [".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."],
    ".": [".....", ".....", ".....", ".....", ".....", "..##.", "..##."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."],
}


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PX[i : i + 3] = bytes(color)


def rect(x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(xx, yy, color)


def frame(x, y, w, h, color, t=4):
    rect(x, y, w, t, color)
    rect(x, y + h - t, w, t, color)
    rect(x, y, t, h, color)
    rect(x + w - t, y, t, h, color)


def circle(cx, cy, r, color, fill=True):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if fill and d <= r * r:
                put(xx, yy, color)
            if not fill and r * r - 2 * r <= d <= r * r:
                put(xx, yy, color)


def line(x1, y1, x2, y2, color, t=3):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1)
    for s in range(steps + 1):
        x = round(x1 + (x2 - x1) * s / steps)
        y = round(y1 + (y2 - y1) * s / steps)
        rect(x - t // 2, y - t // 2, t, t, color)


def poly(points, color):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for yy in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if y1 == y2:
                continue
            if min(y1, y2) <= yy < max(y1, y2):
                nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(round(nodes[i]), yy, round(nodes[i + 1]) - round(nodes[i]) + 1, 1, color)


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(x, y, text, scale, color):
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT["?"])
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "#":
                    rect(cx + col_i * scale, y + row_i * scale, scale, scale, color)
        cx += 6 * scale


def center_text(y, text, scale, color):
    draw_text((W - text_width(text, scale)) // 2, y, text, scale, color)


def icon_ballot(x, y, color):
    rect(x + 18, y + 58, 104, 72, color)
    rect(x + 42, y + 18, 56, 58, WHITE)
    frame(x + 42, y + 18, 56, 58, color, 4)
    line(x + 54, y + 48, x + 66, y + 60, GREEN, 6)
    line(x + 66, y + 60, x + 88, y + 32, GREEN, 6)
    rect(x + 52, y + 66, 36, 8, NAVY)


def icon_drone(x, y, color):
    circle(x + 70, y + 66, 18, color)
    for dx, dy in [(-42, -34), (42, -34), (-42, 34), (42, 34)]:
        line(x + 70, y + 66, x + 70 + dx, y + 66 + dy, color, 5)
        circle(x + 70 + dx, y + 66 + dy, 13, color, False)
    line(x + 70, y + 84, x + 70, y + 108, color, 5)
    rect(x + 58, y + 108, 24, 16, RED)


def icon_ship(x, y, color):
    poly([(x + 14, y + 92), (x + 126, y + 92), (x + 108, y + 118), (x + 34, y + 118)], color)
    rect(x + 48, y + 58, 46, 34, WHITE)
    frame(x + 48, y + 58, 46, 34, color, 4)
    rect(x + 82, y + 38, 14, 26, RED)
    for i in range(3):
        line(x + 8 + i * 42, y + 128, x + 34 + i * 42, y + 120, BLUE, 5)
        line(x + 34 + i * 42, y + 120, x + 58 + i * 42, y + 128, BLUE, 5)


def icon_jet(x, y, color):
    poly([(x + 12, y + 76), (x + 82, y + 46), (x + 128, y + 58), (x + 76, y + 76), (x + 96, y + 104), (x + 70, y + 92), (x + 42, y + 108), (x + 46, y + 82)], color)
    circle(x + 92, y + 62, 8, WHITE)
    line(x + 18, y + 96, x + 58, y + 86, GREY, 4)


def icon_rescue(x, y, color):
    circle(x + 70, y + 70, 48, RED)
    circle(x + 70, y + 70, 30, WHITE)
    circle(x + 70, y + 70, 18, BLUE)
    rect(x + 62, y + 22, 16, 20, WHITE)
    rect(x + 62, y + 98, 16, 20, WHITE)
    rect(x + 22, y + 62, 20, 16, WHITE)
    rect(x + 98, y + 62, 20, 16, WHITE)


def icon_rugby(x, y, color):
    for yy in range(y + 24, y + 118):
        for xx in range(x + 10, x + 132):
            dx = (xx - (x + 70)) / 58
            dy = (yy - (y + 70)) / 34
            if dx * dx + dy * dy <= 1:
                put(xx, yy, color)
    line(x + 34, y + 70, x + 106, y + 70, WHITE, 4)
    for dx in [-18, -6, 6, 18]:
        line(x + 70 + dx, y + 60, x + 70 + dx, y + 80, WHITE, 3)


ICONS = {
    "ballot": icon_ballot,
    "drone": icon_drone,
    "ship": icon_ship,
    "jet": icon_jet,
    "rescue": icon_rescue,
    "rugby": icon_rugby,
}

STORIES = [
    ("SPAIN", "TURNS RIGHT", "PP+VOX MAJORITY", "SANCHEZ CONCEDES", RED, "ballot"),
    ("UKRAINE", "UNDER FIRE", "KHARKIV 11 HURT", "VINNYTSIA 2 DEAD", BLUE, "drone"),
    ("RED SEA", "PORTS AT RISK", "HOUTHIS WARN PORTS", "SHIPPING ON ALERT", TEAL, "ship"),
    ("MYANMAR", "AIRSTRIKES", "49 REPORTED DEAD", "RAKHINE + KAYAH", PURPLE, "jet"),
    ("CRETE", "SEA RESCUES", "1,000+ SAVED", "SHELTERS FULL", ORANGE, "rescue"),
    ("FRANCE", "WIN RUGBY TITLE", "SOUTH AFRICA 40-34", "FIRST NATIONS TITLE", GREEN, "rugby"),
]


def draw_panel(index, story):
    title_a, title_b, body_a, body_b, color, icon = story
    col = index % 2
    row = index // 2
    x = 36 + col * 488
    y = 196 + row * 252
    rect(x, y, 464, 230, PAPER)
    rect(x, y, 464, 14, color)
    frame(x, y, 464, 230, color, 3)
    rect(x + 22, y + 34, 140, 140, LIGHT)
    ICONS[icon](x + 22, y + 34, color)
    draw_text(x + 182, y + 38, title_a, 4, INK)
    draw_text(x + 182, y + 74, title_b, 3, color)
    draw_text(x + 34, y + 176, body_a, 3, INK)
    draw_text(x + 34, y + 200, body_b, 3, GREY)


def render():
    rect(0, 0, W, H, NAVY)
    rect(0, 0, W, 18, YELLOW)
    center_text(42, "SUNDAY 29 NOVEMBER 2026", 5, WHITE)
    center_text(96, "THE WORLD IN ONE DAY", 4, YELLOW)
    line(210, 150, 814, 150, WHITE, 3)
    for i, story in enumerate(STORIES):
        draw_panel(i, story)
    center_text(966, "WORLD NEWS REPORTED ON 29 NOVEMBER 2026", 2, WHITE)


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(PX[y * stride : (y + 1) * stride])
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def main():
    render()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    write_png(out_dir / "entry.png")


if __name__ == "__main__":
    main()
