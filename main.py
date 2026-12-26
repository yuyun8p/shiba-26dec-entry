#!/usr/bin/env python3
"""A focused Shiba Inu barista pouring latte art.

Stdlib-only renderer: scanline shapes on a 1024x1024 canvas,
written as PNG to /output/entry.png (fallback ./entry.png).
"""
import math, os, struct, zlib

N = 1024
img = bytearray(N * N * 3)

def run(x, y, w, c):
    lo, hi = max(0, x), min(N, x + w)
    if 0 <= y < N and hi > lo:
        i = (y * N + lo) * 3
        img[i:i + (hi - lo) * 3] = bytes(c) * (hi - lo)

def rect(x, y, w, h, c):
    for yy in range(max(0, y), min(N, y + h)):
        run(x, yy, w, c)

def disc(cx, cy, rx, ry, c):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        k = (yy - cy) / ry
        if abs(k) <= 1:
            d = int(rx * math.sqrt(1 - k * k))
            run(int(cx - d), yy, 2 * d + 1, c)

def poly(pts, c):
    for yy in range(int(min(p[1] for p in pts)), int(max(p[1] for p in pts)) + 1):
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            run(int(a), yy, int(b - a) + 1, c)

def line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(steps + 1):
        disc(x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps, w / 2, w / 2, c)

def arc(cx, cy, r, a0, a1, w, c):
    prev = None
    for i in range(41):
        a = a0 + (a1 - a0) * i / 40
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p

INK = (46, 34, 28); WALL = (246, 228, 196); WALL2 = (232, 204, 166)
WOOD = (146, 96, 58); WOOD2 = (118, 74, 42)
ORANGE = (222, 138, 62); ORANGE2 = (196, 110, 44); CREAM = (253, 240, 218)
WHITE = (255, 252, 246); TEAL = (36, 116, 118); TEAL2 = (26, 92, 96)
COFFEE = (122, 72, 38); COFFEE2 = (96, 54, 28); MILK = (252, 246, 232)
STEEL = (196, 204, 210); STEEL2 = (150, 160, 168); RED = (198, 60, 58)

# cafe wall
for y in range(N):
    t = y / N
    rect(0, y, N, 1, tuple(int(WALL[i] + (WALL2[i] - WALL[i]) * t) for i in range(3)))
# tiled backsplash band
rect(0, 470, N, 210, (196, 222, 210))
for x in range(0, N, 86):
    rect(x, 470, 4, 210, (168, 200, 188))
rect(0, 570, N, 4, (168, 200, 188))
# menu board with chalk squiggles (no words, just menu-ish lines)
rect(648, 84, 316, 232, WOOD2); rect(664, 100, 284, 200, (52, 64, 60))
disc(806, 150, 34, 24, CREAM)                      # chalk cup doodle
arc(806, 150, 40, -0.4 * math.pi, 0.4 * math.pi, 6, CREAM)
for i, w in enumerate((210, 160, 230, 140)):
    rect(692, 196 + i * 26, w, 9, (220, 228, 220))
# shelf with cups and jars, left
rect(52, 300, 330, 18, WOOD)
for i, x in enumerate((84, 156, 228, 300)):
    rect(x, 248, 52, 52, [RED, TEAL, (240, 190, 80), (120, 170, 220)][i])
    arc(x + 56, 274, 16, -0.5 * math.pi, 0.5 * math.pi, 7,
        [RED, TEAL, (240, 190, 80), (120, 170, 220)][i])
rect(52, 448, 330, 18, WOOD)
for x in (80, 170, 260):
    rect(x, 380, 64, 68, (214, 226, 228))
    rect(x, 380, 64, 16, WOOD2)
    disc(x + 32, 424, 20, 16, COFFEE)              # beans in jars
# hanging lamps
for x in (210, 520, 830):
    line(x, 0, x, 92, 6, INK)
    poly([(x - 58, 150), (x + 58, 150), (x + 30, 92), (x - 30, 92)], TEAL2)
    disc(x, 158, 26, 18, (255, 226, 150))
    disc(x, 190, 74, 30, (252, 236, 190))

# counter
rect(0, 800, N, 224, WOOD)
rect(0, 776, N, 36, WOOD2)
for x in range(40, N, 128):
    rect(x, 836, 88, 150, (132, 84, 50))
# espresso machine silhouette, far left on the counter
rect(36, 612, 190, 168, STEEL2); rect(52, 632, 158, 70, STEEL)
rect(96, 702, 70, 26, INK); disc(186, 656, 16, 16, RED)
rect(84, 742, 60, 38, WHITE)

# ---- the Shiba: upright behind the counter, apron on ----
# curled tail peeking out
arc(168, 700, 62, 0.1 * math.pi, 1.55 * math.pi, 40, ORANGE2)
disc(214, 646, 34, 34, CREAM)
# body in a teal apron over a cream shirt
disc(400, 760, 196, 210, INK)
disc(400, 752, 186, 200, ORANGE)
poly([(300, 610), (500, 610), (548, 1024), (252, 1024)], TEAL)
poly([(300, 610), (500, 610), (512, 700), (288, 700)], TEAL2)
rect(252, 852, 296, 20, TEAL2)                     # apron pocket line
rect(348, 880, 104, 84, TEAL2)
line(322, 612, 356, 520, 18, TEAL2)                # apron straps
line(478, 612, 444, 520, 18, TEAL2)
# left paw steadying on the counter
line(268, 700, 196, 800, 62, ORANGE)
disc(190, 812, 44, 30, CREAM)
# pointed Shiba ears with cream inners
poly([(268, 330), (300, 150), (398, 268)], INK)
poly([(532, 330), (500, 150), (402, 268)], INK)
poly([(282, 318), (306, 182), (382, 272)], ORANGE2)
poly([(518, 318), (494, 182), (418, 272)], ORANGE2)
poly([(300, 300), (314, 216), (356, 276)], CREAM)
poly([(500, 300), (486, 216), (444, 276)], CREAM)
# head: orange cap, cream cheeks (classic shiba urajiro)
disc(400, 420, 188, 172, INK)
disc(400, 412, 178, 162, ORANGE)
disc(400, 486, 150, 104, CREAM)
disc(400, 372, 128, 66, (236, 158, 84))
# cream brow dots, a shiba signature
disc(322, 386, 26, 16, CREAM); disc(478, 386, 26, 16, CREAM)
# muzzle, nose, tiny tongue of concentration
disc(400, 516, 88, 62, CREAM)
disc(400, 482, 34, 25, INK); disc(388, 474, 11, 8, (130, 118, 112))
arc(400, 522, 38, 0.2 * math.pi, 0.8 * math.pi, 7, INK)
disc(428, 548, 15, 12, (240, 140, 150))
# focused eyes, aimed down-right at the pour
for cx in (322, 478):
    disc(cx, 432, 34, 38, WHITE)
    disc(cx + 12, 446, 16, 19, INK)
    disc(cx + 17, 438, 6, 6, WHITE)
line(288, 398, 352, 414, 12, ORANGE2)              # determined brows
line(512, 398, 448, 414, 12, ORANGE2)
# red neckerchief
poly([(330, 566), (470, 566), (400, 656)], RED)
disc(400, 574, 26, 20, (170, 42, 42))

# right arm raised, holding the milk pitcher high over the cup
line(540, 700, 668, 560, 64, ORANGE)
disc(676, 552, 42, 38, CREAM)                      # paw gripping
# steel pitcher, tilted, spout pointing down at the cup
poly([(648, 452), (800, 500), (776, 636), (640, 596)], STEEL)
poly([(648, 452), (800, 500), (792, 540), (644, 496)], STEEL2)
poly([(800, 500), (856, 540), (788, 566)], STEEL)  # spout
arc(668, 530, 52, 0.55 * math.pi, 1.5 * math.pi, 16, STEEL2)   # handle
disc(724, 478, 66, 20, MILK)                       # milk surface
# the pour: a thin white stream arcing into the cup
prev = None
for i in range(31):
    t = i / 30
    x = 842 + 26 * t - 60 * t * t
    y = 548 + 196 * t
    if prev:
        line(prev[0], prev[1], x, y, 13 - 6 * t, MILK)
    prev = (x, y)
disc(806, 752, 30, 12, MILK)

# ---- the big ceramic cup in the foreground, latte art on top ----
disc(782, 906, 238, 52, TEAL2)                     # saucer
disc(782, 896, 238, 52, TEAL)
disc(782, 890, 170, 36, (220, 236, 232))
poly([(612, 742), (952, 742), (922, 902), (642, 902)], RED)
poly([(612, 742), (952, 742), (944, 800), (620, 800)], (214, 84, 80))
arc(956, 816, 62, -0.52 * math.pi, 0.52 * math.pi, 30, RED)    # handle
disc(782, 742, 170, 52, WHITE)                     # rim
disc(782, 742, 150, 42, COFFEE)                    # coffee surface
disc(782, 738, 132, 34, COFFEE2)
# latte-art heart in poured milk
disc(744, 728, 40, 23, MILK); disc(820, 728, 40, 23, MILK)
poly([(708, 732), (856, 732), (782, 780)], MILK)
disc(782, 724, 16, 10, COFFEE)                     # heart notch shading
# rosetta leaves either side
for dx, dy in [(-96, 8), (-70, 20), (96, 8), (70, 20)]:
    disc(782 + dx, 742 + dy, 22, 10, MILK)
# steam curls rising past the shiba's nose
for x0 in (664, 724):
    prev = None
    for i in range(25):
        t = i / 24
        x = x0 + 18 * math.sin(t * 5.2)
        y = 694 - 84 * t
        if prev:
            line(prev[0], prev[1], x, y, 7, (226, 234, 230))
        prev = (x, y)
# coffee beans scattered on the counter
for x, y in [(120, 820), (560, 830), (600, 800), (980, 820)]:
    disc(x, y, 18, 13, COFFEE2)
    arc(x, y, 12, -0.4 * math.pi, 0.4 * math.pi, 4, COFFEE)

def emit(path):
    raw = b"".join(b"\x00" + bytes(img[y * N * 3:(y + 1) * N * 3]) for y in range(N))
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    blob = (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(blob)

if __name__ == "__main__":
    try:
        emit("/output/entry.png")
    except OSError:
        emit("entry.png")
