#!/usr/bin/env python3
"""Shiba Barista Latte Art Sprint -- stdlib-only procedural picture.

Draws one original picture of a focused Shiba Inu barista pouring latte
art into a ceramic cup, and writes it as a PNG (encoded by hand with zlib
and struct -- no Pillow, no numpy, no third-party code at all).

Run:  python3 -P -s main.py
Output: $MAKEFUN_OUTPUT_DIR/entry.png (or ./output/entry.png)
"""

import hashlib
import math
import os
import random
import struct
import sys
import zlib

W, H = 768, 768
random.seed(20261224)

# ---------------------------------------------------------------- palette
WALL_TOP = (246, 223, 174)
WALL_BOT = (238, 201, 143)
WOOD = (138, 90, 46)
WOOD_DARK = (111, 69, 32)
WOOD_LIGHT = (165, 112, 60)
SKY = (252, 232, 178)
SUN = (245, 190, 80)
FUR = (216, 160, 91)
FUR_LIGHT = (233, 184, 122)
FUR_DARK = (176, 120, 60)
CREAM = (250, 235, 205)
EAR_INNER = (122, 72, 42)
DARK = (40, 28, 22)
EYE = (35, 24, 18)
GREEN = (47, 93, 58)
GREEN_DARK = (35, 70, 45)
GREEN_LIGHT = (62, 112, 74)
BOARD = (44, 74, 54)
CHALK = (240, 240, 225)
CUP = (250, 246, 235)
COFFEE = (94, 58, 32)
LATTE = (245, 235, 215)
STEEL = (198, 203, 208)
STEEL_DARK = (148, 153, 160)
STEEL_LIGHT = (236, 239, 241)
MILK = (252, 250, 244)
LEAF = (74, 120, 66)
POT = (178, 92, 52)

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def fill_rect(x0, y0, x1, y1, color):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    row = bytes(color) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        px[i:i + len(row)] = row


def fill_circle(cx, cy, r, color):
    r = int(r)
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(r * r - dy * dy))
        y = cy + dy
        if 0 <= y < H:
            x0 = max(0, cx - dx)
            x1 = min(W, cx + dx + 1)
            if x1 > x0:
                row = bytes(color) * (x1 - x0)
                i = (y * W + x0) * 3
                px[i:i + len(row)] = row


def fill_ellipse(cx, cy, rx, ry, color):
    rx = int(rx)
    ry = int(ry)
    for dy in range(-ry, ry + 1):
        t = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * math.sqrt(max(0.0, t)))
        y = cy + dy
        if 0 <= y < H:
            x0 = max(0, cx - dx)
            x1 = min(W, cx + dx + 1)
            if x1 > x0:
                row = bytes(color) * (x1 - x0)
                i = (y * W + x0) * 3
                px[i:i + len(row)] = row


def fill_poly(points, color):
    # Even-odd scanline fill.
    ys = [p[1] for p in points]
    y0, y1 = max(0, min(ys)), min(H - 1, max(ys))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x0, yy0 = points[i]
            x1, yy1 = points[(i + 1) % n]
            if (yy0 <= y < yy1) or (yy1 <= y < yy0):
                t = (y - yy0) / float(yy1 - yy0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa, xb = int(math.ceil(xs[k])), int(math.floor(xs[k + 1]))
            xa = max(0, xa)
            xb = min(W - 1, xb)
            if xb >= xa:
                row = bytes(color) * (xb - xa + 1)
                i = (y * W + xa) * 3
                px[i:i + len(row)] = row


def thick_line(x0, y0, x1, y1, width, color):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 2
    r = width / 2.0
    for s in range(steps + 1):
        t = s / float(steps)
        fill_circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
                    int(math.ceil(r)), color)


def arc_line(cx, cy, r, a0, a1, width, color):
    steps = int(abs(a1 - a0) * r) + 4
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / float(steps)
        fill_circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
                    int(math.ceil(width / 2.0)), color)


def bezier(points, width, color, taper=1.0):
    # Quadratic bezier through sampled circles; width shrinks toward end.
    (x0, y0), (x1, y1), (x2, y2) = points
    steps = 60
    for s in range(steps + 1):
        t = s / float(steps)
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t * t * x2
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t * t * y2
        w = width * (1.0 - (1.0 - taper) * t)
        fill_circle(int(x), int(y), max(1, int(math.ceil(w / 2.0))), color)


# ------------------------------------------------------- tiny 5x7 font
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
}


def draw_text(x, y, text, scale, color):
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is None:
            cx += 6 * scale
            continue
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    fill_rect(cx + col_i * scale, y + row_i * scale,
                              cx + (col_i + 1) * scale,
                              y + (row_i + 1) * scale, color)
        cx += 6 * scale


# ---------------------------------------------------------------- scene
def draw_background():
    # Warm wall gradient, row by row.
    for y in range(0, 560):
        t = y / 560.0
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                  for i in range(3))
        row = bytes(c) * W
        i = y * W * 3
        px[i:i + len(row)] = row
    # Wooden counter.
    for y in range(560, H):
        t = (y - 560) / 208.0
        c = tuple(int(WOOD[i] + (WOOD_DARK[i] - WOOD[i]) * t)
                  for i in range(3))
        row = bytes(c) * W
        i = y * W * 3
        px[i:i + len(row)] = row
    # Counter plank seams.
    for yy in (620, 690):
        fill_rect(0, yy, W, yy + 3, WOOD_DARK)
    # Counter top edge highlight.
    fill_rect(0, 560, W, 566, WOOD_LIGHT)


def draw_window():
    fill_rect(42, 66, 256, 296, WOOD)
    fill_rect(54, 78, 244, 284, SKY)
    fill_circle(150, 140, 36, SUN)
    fill_circle(150, 140, 26, (250, 205, 105))
    # Sun rays.
    for ang in (0.3, 1.1, 1.9, 2.7, 3.8, 4.6, 5.5, 6.0):
        thick_line(int(150 + 44 * math.cos(ang)), int(140 + 44 * math.sin(ang)),
                   int(150 + 56 * math.cos(ang)), int(140 + 56 * math.sin(ang)),
                   4, SUN)
    # Hills outside, clipped to the window interior.
    fill_ellipse(130, 268, 60, 16, (168, 196, 130))
    fill_ellipse(200, 270, 40, 14, (140, 178, 110))
    # Window cross bars.
    fill_rect(146, 78, 154, 284, WOOD)
    fill_rect(54, 176, 244, 184, WOOD)


def draw_shelf_and_lamp():
    # Lamp glow first so the shelf and jars stay visible in front of it.
    fill_circle(620, 130, 66, (250, 226, 160))
    fill_circle(620, 130, 46, (252, 236, 190))
    # Shelf with jars.
    fill_rect(488, 186, 728, 204, WOOD)
    fill_rect(488, 204, 728, 210, WOOD_DARK)
    for jx, jh, jc in ((520, 46, (196, 130, 84)),
                       (578, 58, (120, 84, 52)),
                       (644, 40, (214, 164, 104))):
        fill_rect(jx, 186 - jh, jx + 44, 186, jc)
        fill_rect(jx - 3, 186 - jh - 8, jx + 47, 186 - jh, WOOD_DARK)
    # Hanging lamp cord, shade and bulb.
    thick_line(620, 0, 620, 92, 5, DARK)
    fill_poly([(584, 92), (656, 92), (676, 142), (564, 142)], (58, 58, 52))
    fill_ellipse(620, 142, 56, 10, (40, 40, 36))
    fill_circle(620, 150, 14, (250, 214, 120))


def draw_chalkboard():
    fill_rect(496, 330, 724, 474, WOOD)
    fill_rect(506, 340, 714, 464, BOARD)
    draw_text(580, 356, "LATTE", 4, CHALK)
    draw_text(604, 392, "ART", 4, CHALK)
    # Small chalk heart.
    fill_circle(612, 438, 7, CHALK)
    fill_circle(626, 438, 7, CHALK)
    fill_poly([(605, 440), (633, 440), (619, 456)], CHALK)


def draw_plant():
    # Potted plant, bottom left of the counter.
    fill_ellipse(96, 640, 26, 34, LEAF)
    fill_ellipse(66, 656, 20, 30, (88, 138, 78))
    fill_ellipse(126, 656, 20, 30, (88, 138, 78))
    fill_ellipse(96, 622, 18, 30, (96, 146, 84))
    fill_poly([(66, 676), (126, 676), (118, 724), (74, 724)], POT)
    fill_rect(62, 670, 130, 680, (150, 74, 40))


def draw_beans():
    for bx, by, ang in ((600, 720, 0.4), (648, 736, -0.3), (700, 716, 0.9),
                        (180, 726, -0.6)):
        fill_ellipse(bx, by, 12, 8, (96, 60, 34))
        thick_line(int(bx - 7 * math.cos(ang)), int(by - 7 * math.sin(ang)),
                   int(bx + 7 * math.cos(ang)), int(by + 7 * math.sin(ang)),
                   2, (60, 38, 20))


def draw_cup():
    # Saucer, cup body, handle, coffee, latte heart + rosetta leaves.
    # Drawn after the dog so the cup sits visibly in front of the apron.
    fill_ellipse(480, 706, 78, 15, (232, 226, 214))
    fill_ellipse(480, 702, 78, 13, CUP)
    fill_poly([(432, 626), (528, 626), (518, 700), (442, 700)], CUP)
    fill_ellipse(480, 626, 49, 11, (228, 222, 210))
    # Handle: arc on the right.
    arc_line(533, 660, 24, -1.2, 1.2, 11, CUP)
    # Coffee surface, deep enough to hold the latte art.
    fill_ellipse(480, 628, 46, 13, COFFEE)
    # Latte art heart.
    fill_circle(471, 624, 8, LATTE)
    fill_circle(489, 624, 8, LATTE)
    fill_poly([(464, 625), (496, 625), (480, 634)], LATTE)
    # Rosetta leaves fanning below the heart, on the coffee.
    for ly, lrx in ((632, 8), (636, 12), (639, 15)):
        fill_ellipse(480, ly, lrx, 3, LATTE)
    # Cup shading stripe.
    fill_poly([(432, 626), (450, 626), (444, 700), (442, 700)],
              (238, 232, 220))


def draw_stream():
    # Milk stream from the pitcher spout into the cup.
    bezier([(318, 470), (380, 540), (462, 628)], 11, MILK, taper=0.55)
    bezier([(318, 470), (380, 540), (462, 628)], 5, (255, 255, 255),
           taper=0.7)


def draw_steam():
    bezier([(463, 618), (452, 574), (466, 534)], 7, (255, 255, 255))
    bezier([(497, 618), (508, 578), (494, 540)], 6, (255, 255, 255))
    bezier([(480, 618), (474, 586), (484, 556)], 5, (250, 248, 242))
    bezier([(447, 618), (438, 590), (450, 562)], 4, (255, 255, 255))


def draw_shiba():
    # Chest fur and apron (dog stands behind the counter).
    fill_ellipse(384, 500, 128, 96, CREAM)
    fill_poly([(272, 478), (496, 478), (522, 660), (246, 660)], GREEN)
    fill_poly([(272, 478), (496, 478), (500, 520), (268, 520)], GREEN_LIGHT)
    # Apron straps.
    thick_line(318, 470, 296, 556, 16, GREEN_DARK)
    thick_line(450, 470, 472, 556, 16, GREEN_DARK)
    # Apron pocket and logo.
    fill_rect(346, 576, 422, 636, GREEN_DARK)
    fill_rect(346, 576, 422, 582, GREEN_LIGHT)
    # Name tag on the pocket.
    fill_rect(352, 592, 416, 612, CREAM)
    draw_text(360, 597, "SHIBA", 1, GREEN_DARK)
    fill_circle(384, 528, 24, CREAM)
    fill_circle(376, 524, 6, GREEN)
    fill_circle(392, 524, 6, GREEN)
    fill_poly([(370, 526), (398, 526), (384, 538)], GREEN)

    # Head.
    fill_ellipse(384, 312, 176, 156, FUR)
    # Cap: flat barista cap over the crown.
    fill_ellipse(384, 196, 188, 58, GREEN)
    fill_ellipse(384, 212, 198, 26, GREEN_DARK)
    fill_circle(384, 146, 10, GREEN_DARK)
    # Ears poking up through the cap.
    fill_poly([(246, 218), (296, 112), (342, 224)], FUR)
    fill_poly([(426, 224), (472, 112), (522, 218)], FUR)
    fill_poly([(272, 206), (298, 146), (322, 210)], EAR_INNER)
    fill_poly([(446, 210), (470, 146), (496, 206)], EAR_INNER)
    # Ear edge shading.
    fill_poly([(246, 218), (296, 112), (306, 130)], FUR_DARK)
    fill_poly([(522, 218), (472, 112), (462, 130)], FUR_DARK)

    # Cream cheeks and muzzle.
    fill_ellipse(312, 384, 62, 52, CREAM)
    fill_ellipse(456, 384, 62, 52, CREAM)
    fill_ellipse(384, 392, 108, 74, CREAM)

    # Eyes: focused, looking down at the cup.
    for ex in (316, 452):
        fill_ellipse(ex, 302, 23, 27, EYE)
        fill_circle(ex - 7, 292, 8, (255, 255, 255))
        fill_circle(ex + 6, 310, 3, (255, 255, 255))
    # Concentrated brows.
    thick_line(292, 266, 338, 276, 7, FUR_DARK)
    thick_line(476, 266, 430, 276, 7, FUR_DARK)

    # Nose and mouth.
    fill_poly([(362, 352), (406, 352), (384, 384)], DARK)
    fill_ellipse(384, 356, 22, 8, DARK)
    fill_circle(374, 350, 4, (90, 70, 60))
    bezier([(384, 384), (372, 402), (356, 404)], 5, DARK)
    bezier([(384, 384), (396, 402), (412, 404)], 5, DARK)
    # Little red bow tie under the chin.
    fill_poly([(384, 452), (362, 440), (362, 464)], (178, 52, 52))
    fill_poly([(384, 452), (406, 440), (406, 464)], (178, 52, 52))
    fill_circle(384, 452, 6, (150, 40, 40))
    # Freckle dots.
    for fx, fy in ((330, 400), (348, 414), (438, 400), (420, 414)):
        fill_circle(fx, fy, 2, (150, 105, 65))


def draw_arms_pitcher_stream():
    # Left arm reaching to the pitcher.
    thick_line(292, 520, 268, 500, 36, FUR)
    fill_ellipse(268, 498, 26, 22, FUR_LIGHT)
    # Milk pitcher, tilted, held over the cup.
    fill_poly([(222, 452), (292, 430), (306, 486), (238, 508)], STEEL)
    fill_poly([(222, 452), (246, 445), (254, 492), (238, 508)],
              STEEL_LIGHT)
    fill_poly([(292, 430), (306, 486), (292, 490), (282, 438)],
              STEEL_DARK)
    # Spout pointing down-right toward the cup.
    fill_poly([(292, 430), (322, 448), (306, 486)], STEEL)
    # Pitcher handle (left side).
    arc_line(228, 478, 22, 1.6, 4.6, 9, STEEL_DARK)
    # Right arm resting on the counter by the cup.
    thick_line(486, 516, 528, 596, 36, FUR)
    fill_ellipse(532, 602, 28, 22, FUR_LIGHT)
    # Paw toes.
    thick_line(520, 618, 520, 606, 3, FUR_DARK)
    thick_line(534, 620, 534, 608, 3, FUR_DARK)
    # (Milk stream is drawn after the cup, in draw_stream().)


def draw_scene():
    draw_background()
    draw_window()
    draw_shelf_and_lamp()
    draw_chalkboard()
    draw_plant()
    draw_beans()
    draw_shiba()
    draw_arms_pitcher_stream()
    draw_cup()
    draw_stream()
    draw_steam()


# ---------------------------------------------------------------- PNG out
def png_chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += px[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += png_chunk(b"IHDR", ihdr)
    data += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    data += png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    return len(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "./output"
    os.makedirs(out_dir, exist_ok=True)
    draw_scene()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]
    print("wrote %s (%dx%d, %d bytes, sha256 %s...)" % (path, W, H, size,
                                                       digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
