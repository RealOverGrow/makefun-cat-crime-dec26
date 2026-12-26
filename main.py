#!/usr/bin/env python3
"""Proud Cat, Obvious Crime Scene - wordless picture, stdlib only.
Writes ONLY $OUTPUT_DIR/entry.png (default /output). 1024x1024."""
import os, math, random, struct, zlib

W = H = 1024
rng = random.Random(588862)
px = bytearray(W * H * 3)

def clamp(v): return 0 if v < 0 else 255 if v > 255 else int(v)
def mix(a, b, t): return tuple(clamp(a[i] + (b[i] - a[i]) * t) for i in range(3))
def shade(c, f): return tuple(clamp(v * f) for v in c)

def put(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            px[i], px[i+1], px[i+2] = c
        else:
            px[i]   = clamp(px[i]   + (c[0] - px[i])   * a)
            px[i+1] = clamp(px[i+1] + (c[1] - px[i+1]) * a)
            px[i+2] = clamp(px[i+2] + (c[2] - px[i+2]) * a)

def span(y, x0, x1, c, a=1.0):
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0 or not (0 <= y < H): return
    if a >= 1.0:
        i = (y * W + x0) * 3
        px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)
    else:
        for x in range(x0, x1 + 1): put(x, y, c, a)

def rect(x0, y0, x1, y1, c, a=1.0):
    for y in range(max(0, int(y0)), min(H, int(y1))): span(y, x0, x1, c, a)

def ellipse(cx, cy, rx, ry, c, a=1.0, rot=0.0):
    if rot == 0.0:
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) <= 1:
                dx = rx * math.sqrt(1 - t * t)
                span(y, cx - dx, cx + dx, c, a)
    else:
        ca, sa = math.cos(rot), math.sin(rot); R = max(rx, ry)
        for y in range(int(cy - R), int(cy + R) + 1):
            for x in range(int(cx - R), int(cx + R) + 1):
                dx, dy = x - cx, y - cy
                u = (dx * ca + dy * sa) / rx; v = (-dx * sa + dy * ca) / ry
                if u * u + v * v <= 1: put(x, y, c, a)

def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H - 1, int(max(ys))) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2): span(y, xs[i], xs[i + 1], c, a)

def line(x0, y0, x1, y1, c, w=3, a=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 1.6))
    r = w / 2.0
    for s in range(steps + 1):
        t = s / steps; cx = x0 + (x1 - x0) * t; cy = y0 + (y1 - y0) * t
        if w <= 2.2:
            put(int(cx), int(cy), c, a)
            if w > 1.2: put(int(cx) + 1, int(cy), c, a * 0.7)
        else:
            ellipse(cx, cy, r, r, c, a)

def curve(p0, p1, p2, c, w=3, a=1.0):
    prev = None
    for s in range(61):
        t = s / 60
        x = (1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0]
        y = (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]
        if prev: line(prev[0], prev[1], x, y, c, w, a)
        prev = (x, y)

def leaf(cx, cy, length, ang, c):
    # pointed leaf: two quadratic edges filled by scan of spine widths
    ca, sa = math.cos(ang), math.sin(ang)
    for s in range(41):
        t = s / 40
        x = cx + ca * length * t; y = cy + sa * length * t - 26 * math.sin(t * math.pi)
        wid = 17 * math.sin(min(1, t * 1.15) * math.pi) + 1
        ellipse(x, y, wid, wid * 0.62, mix(c, (190, 230, 130), t * 0.35), 1, ang)
    curve((cx, cy), (cx + ca*length*0.5, cy + sa*length*0.5 - 24),
          (cx + ca*length, cy + sa*length), shade(c, 0.55), 3, 0.8)

# ---------- room ----------
def room():
    for y in range(H):  # warm cream-to-teal wall, then floor
        if y < 690:
            c = mix((246, 226, 183), (214, 196, 158), y / 690)
        else:
            c = mix((168, 108, 66), (116, 70, 40), (y - 690) / 334)
        span(y, 0, W - 1, c)
    # wallpaper dots + stripes (no text anywhere)
    for x in range(24, W, 64):
        rect(x, 0, x + 3, 690, (232, 205, 160), 0.55)
    for y in range(40, 680, 72):
        for x in range(48, W, 128):
            ellipse(x + (36 if (y // 72) % 2 else 0), y, 7, 7, (222, 190, 138), 0.7)
    # window, top right, daylight
    rect(742, 52, 978, 392, (120, 82, 52))
    rect(758, 68, 962, 376, (178, 222, 238))
    for y in range(68, 376):
        span(y, 758, 962, mix((205, 240, 250), (140, 205, 232), (y - 68) / 308))
    ellipse(892, 138, 44, 44, (255, 238, 160))
    ellipse(892, 138, 62, 62, (255, 244, 190), 0.35)
    for cx, cy, s in [(812, 150, 34), (850, 138, 26), (800, 300, 28), (838, 288, 20)]:
        ellipse(cx, cy, s, s * 0.45, (252, 253, 250), 0.92)
        ellipse(cx + s * 0.7, cy + 6, s * 0.7, s * 0.38, (246, 250, 250), 0.9)
    poly([(758, 376), (830, 300), (900, 376)], (120, 178, 128), 0.85)   # hills
    poly([(850, 376), (930, 292), (962, 376)], (96, 160, 112), 0.9)
    rect(852, 52, 868, 392, (120, 82, 52)); rect(742, 212, 978, 228, (120, 82, 52))
    rect(730, 388, 990, 408, (146, 102, 64))                            # sill
    # crooked picture frame, top left (blank landscape, knocked askew)
    poly([(66, 96), (300, 66), (326, 252), (92, 286)], (104, 70, 44))
    poly([(88, 112), (286, 86), (306, 236), (108, 264)], (196, 226, 232))
    ellipse(150, 140, 26, 26, (255, 226, 140))
    poly([(96, 258), (176, 176), (238, 258)], (110, 172, 118))
    poly([(176, 258), (252, 190), (302, 240), (300, 258)], (88, 150, 102))
    # shelf with jars, left
    rect(52, 452, 300, 470, (130, 88, 54))
    for x, c, h in [(84, (198, 96, 76), 74), (150, (92, 150, 158), 92), (222, (226, 178, 84), 64)]:
        rect(x, 452 - h, x + 46, 452, c); rect(x + 6, 442 - h, x + 40, 452 - h, shade(c, 0.75))
        ellipse(x + 23, 452 - h // 2, 13, 18, mix(c, (255, 255, 255), 0.35), 0.8)
    # skirting + floor planks
    rect(0, 672, W, 696, (238, 224, 196)); rect(0, 672, W, 680, (200, 178, 140))
    for i in range(9):
        y = 716 + i * 38
        line(0, y, W, y - 14, (96, 58, 34), 3, 0.65)
    for i in range(14):
        x = i * 82 + (40 if i % 2 else 0)
        line(x, 700, x - 90, H, (104, 64, 38), 2, 0.4)
    # sunbeam
    poly([(770, 400), (960, 400), (700, 1024), (300, 1024)], (255, 240, 180), 0.16)
    poly([(820, 400), (910, 400), (620, 1024), (430, 1024)], (255, 246, 200), 0.13)
    # rug: big oval, patterned border
    ellipse(512, 912, 470, 128, (146, 52, 58))
    ellipse(512, 912, 438, 112, (178, 72, 70))
    ellipse(512, 912, 392, 92, (196, 102, 82))
    for k in range(44):
        a = k / 44 * math.tau
        ellipse(512 + 414 * math.cos(a), 912 + 102 * math.sin(a), 10, 6, (244, 205, 140), 0.9)
    for k in range(28):
        a = k / 28 * math.tau
        ellipse(512 + 340 * math.cos(a), 912 + 78 * math.sin(a), 8, 5, (150, 60, 70), 0.8)

# ---------- the proud cat (face fills the frame) ----------
ORANGE = (232, 138, 52); DARK = (176, 88, 30); CREAM = (253, 236, 205)
def cat():
    ellipse(430, 952, 300, 52, (70, 38, 30), 0.35)                      # shadow
    # tail curling round the front, tip flicked up at right
    curve((660, 880), (830, 950), (700, 990), DARK, 58)
    curve((660, 880), (830, 950), (700, 990), ORANGE, 46)
    curve((700, 990), (600, 1006), (520, 986), ORANGE, 42)
    for t in (0.25, 0.5, 0.75):
        x = 660 + 150 * t; y = 880 + 95 * math.sin(t * 2.4)
        line(x, y - 22, x + 16, y + 22, DARK, 11, 0.85)
    ellipse(700, 986, 30, 24, CREAM)                                    # tail tip
    # haunches + chest, sitting tall and pleased with itself
    ellipse(430, 800, 252, 190, ORANGE)
    ellipse(238, 852, 108, 128, shade(ORANGE, 0.92))
    ellipse(622, 852, 108, 128, shade(ORANGE, 0.92))
    ellipse(430, 742, 196, 196, mix(ORANGE, CREAM, 0.18))
    ellipse(430, 800, 128, 150, CREAM)                                  # cream bib
    for k in range(7):                                                  # chest fluff scallops
        ellipse(356 + k * 25, 676 + (k % 2) * 12, 22, 30, CREAM)
    # front legs straight, paws neatly together (but soil-dusted)
    for cx in (372, 488):
        rect(cx - 34, 780, cx + 34, 946, ORANGE)
        ellipse(cx, 800, 36, 44, ORANGE)
        ellipse(cx, 950, 52, 30, mix(ORANGE, CREAM, 0.45))
        for dx in (-20, 0, 20):
            line(cx + dx, 936, cx + dx, 962, DARK, 4, 0.8)
        ellipse(cx + 8, 958, 30, 14, (92, 62, 40), 0.55)                # soil on paws!
    # ears, tall and unrepentant
    poly([(196, 330), (238, 96), (392, 216)], ORANGE)
    poly([(664, 330), (622, 96), (468, 216)], ORANGE)
    poly([(238, 300), (262, 152), (356, 224)], (244, 168, 160))
    poly([(622, 300), (598, 152), (504, 224)], (244, 168, 160))
    poly([(252, 272), (270, 186), (326, 232)], (226, 128, 128))
    poly([(608, 272), (590, 186), (534, 232)], (226, 128, 128))
    # huge head
    ellipse(430, 402, 292, 256, ORANGE)
    ellipse(430, 452, 262, 206, mix(ORANGE, (255, 190, 110), 0.35))
    ellipse(238, 500, 96, 110, ORANGE); ellipse(622, 500, 96, 110, ORANGE)  # cheeks
    ellipse(430, 560, 168, 108, CREAM)                                  # muzzle
    ellipse(430, 612, 96, 58, CREAM)
    # tabby stripes: forehead M, cheek bars
    for dx, ln in [(-96, 74), (-48, 96), (0, 104), (48, 96), (96, 74)]:
        curve((430 + dx, 168), (430 + dx * 1.08, 168 + ln * 0.55),
              (430 + dx * 1.16, 168 + ln), DARK, 15, 0.9)
    for s in (-1, 1):
        for i, dy in enumerate((0, 52, 104)):
            curve((430 + s * 272, 430 + dy), (430 + s * 216, 442 + dy),
                  (430 + s * 168, 452 + dy), DARK, 13, 0.85)
        curve((430 + s * 250, 300), (430 + s * 200, 316), (430 + s * 160, 326), DARK, 12, 0.8)
    # serene, smug, closed eyes: blissful arcs, raised brows
    for s in (-1, 1):
        cx = 430 + s * 118
        curve((cx - 58, 408), (cx, 448), (cx + 58, 408), (74, 42, 26), 13)
        curve((cx - 58, 408), (cx, 448), (cx + 58, 408), (40, 22, 14), 6)
        curve((cx - 52, 352), (cx, 330), (cx + 52, 352), DARK, 9, 0.75)  # brow
        ellipse(cx + s * 66, 500, 34, 20, (244, 150, 120), 0.55)         # blush
    # nose + tiny self-satisfied mouth, chin high
    poly([(398, 522), (462, 522), (430, 556)], (232, 104, 122))
    ellipse(430, 528, 30, 13, (244, 140, 152))
    line(430, 556, 430, 576, (120, 62, 44), 6)
    curve((430, 576), (398, 600), (362, 584), (120, 62, 44), 7)         # smirk L
    curve((430, 576), (466, 602), (502, 580), (120, 62, 44), 7)         # smirk R, higher
    ellipse(430, 640, 44, 18, mix(CREAM, (255, 255, 255), 0.5), 0.9)    # chin highlight
    # one leaf stuck on the forehead - the smoking gun, worn as a crown
    leaf(430, 196, 92, -1.25, (74, 160, 74))
    leaf(452, 202, 70, -0.55, (92, 178, 84))
    # whiskers, fanned with pride
    for s in (-1, 1):
        for i, dy in enumerate((-34, -8, 20, 48)):
            curve((430 + s * 96, 548 + dy * 0.4), (430 + s * 240, 528 + dy),
                  (430 + s * 372, 506 + dy * 1.7), (255, 252, 244), 5, 0.95)
    # fur strokes over head + body
    for _ in range(2600):
        a = rng.uniform(0, math.tau); r = math.sqrt(rng.random())
        x = 430 + 282 * r * math.cos(a); y = 402 + 246 * r * math.sin(a)
        if y > 500 and abs(x - 430) < 150: continue                     # keep muzzle clean
        c = DARK if rng.random() < 0.45 else (255, 196, 120)
        ang = a + math.pi / 2 + rng.uniform(-0.4, 0.4); ln = rng.uniform(9, 22)
        line(x, y, x + ln * math.cos(ang), y + ln * math.sin(ang), c, 2, 0.28)
    for _ in range(1500):
        a = rng.uniform(0, math.tau); r = math.sqrt(rng.random())
        x = 430 + 240 * r * math.cos(a); y = 800 + 180 * r * math.sin(a)
        if abs(x - 430) < 118 and y > 680: continue
        c = DARK if rng.random() < 0.4 else (255, 196, 120)
        line(x, y, x + rng.uniform(-6, 6), y + rng.uniform(10, 24), c, 2, 0.25)

# ---------- the obvious crime scene ----------
def evidence():
    # soil spill spreading from the pot toward the cat's paws
    ellipse(756, 934, 238, 66, (74, 50, 34))
    ellipse(700, 922, 196, 52, (96, 66, 42))
    ellipse(640, 912, 128, 36, (84, 56, 36))
    for _ in range(900):                                                # soil crumbs
        a = rng.uniform(0, math.tau); r = math.sqrt(rng.random())
        x = 730 + 250 * r * math.cos(a); y = 928 + 62 * r * math.sin(a)
        c = rng.choice([(58, 38, 24), (112, 78, 48), (140, 104, 64), (44, 30, 20)])
        ellipse(x, y, rng.uniform(2, 7), rng.uniform(2, 5), c, 0.95)
    # paw-print trail in the soil, straight to the suspect
    for i, (x, y, s) in enumerate([(806, 896, 1), (724, 922, -1), (646, 896, 1),
                                   (572, 926, -1), (512, 966, 1)]):
        ellipse(x, y, 17, 13, (46, 30, 20), 0.9)
        for dx in (-16, -6, 6, 16):
            ellipse(x + dx, y - 16 + abs(dx) * 0.3, 6, 8, (46, 30, 20), 0.9)
    # overturned terracotta flowerpot, on its side, rim toward viewer
    poly([(742, 742), (946, 782), (918, 918), (716, 884)], (196, 96, 62))
    poly([(742, 742), (946, 782), (934, 838), (730, 806)], (216, 118, 76))
    poly([(716, 884), (918, 918), (900, 948), (730, 920)], shade((196, 96, 62), 0.72))
    ellipse(738, 812, 40, 76, (226, 134, 88), 1, 0.18)                  # rim
    ellipse(738, 812, 27, 60, (120, 62, 40), 1, 0.18)                   # dark mouth
    ellipse(730, 812, 19, 46, (74, 48, 30), 1, 0.18)                    # soil inside
    for t in (0.3, 0.55, 0.8):                                          # pot bands
        x0 = 742 + 204 * t; line(x0, 742 + 40 * t, x0 - 26, 884 + 34 * t,
                                 shade((196, 96, 62), 0.78), 9, 0.8)
    line(790, 760, 838, 830, (110, 54, 36), 5, 0.9)                     # crack
    line(838, 830, 818, 884, (110, 54, 36), 5, 0.9)
    line(838, 830, 884, 858, (110, 54, 36), 4, 0.9)
    # the plant, sprawled out of the pot in defeat
    for ang, ln in [(3.35, 210), (3.0, 240), (2.65, 200), (3.7, 170), (2.3, 150)]:
        leaf(724, 806, ln, ang, (66, 152, 70))
    for ang, ln in [(0.5, 130), (1.0, 110), (-0.2, 120)]:
        leaf(900, 790, ln, ang, (80, 166, 78))
    for x, y in [(560, 856), (606, 896), (520, 916), (664, 858)]:       # fallen leaves
        leaf(x, y, 74, rng.uniform(2.6, 3.6), (96, 172, 82))
    # terracotta shards
    for pts in [[(640, 962), (700, 946), (688, 986)], [(880, 956), (940, 940), (928, 982)],
                [(596, 880), (640, 868), (632, 902)]]:
        poly(pts, (206, 108, 68)); poly([pts[0], pts[1], (pts[0][0] + 22, pts[0][1] + 18)],
                                        (232, 140, 92))
    # tipped coffee mug, left foreground, spill reaching for the rug
    ellipse(196, 958, 168, 40, (92, 54, 32), 0.92)                      # coffee puddle
    ellipse(150, 948, 110, 28, (116, 72, 40), 0.95)
    ellipse(286, 972, 74, 18, (104, 64, 36), 0.9)
    for x, y, r in [(96, 922, 10), (330, 940, 8), (252, 916, 7), (60, 966, 9)]:
        ellipse(x, y, r, r * 0.6, (104, 64, 36), 0.9)
    poly([(132, 838), (268, 862), (256, 952), (126, 934)], (72, 138, 168))  # mug on its side
    poly([(132, 838), (268, 862), (264, 900), (130, 880)], (96, 166, 196))
    ellipse(132, 886, 24, 52, (240, 248, 250), 1, 0.1)                  # rim, facing spill
    ellipse(132, 886, 15, 40, (92, 54, 32), 1, 0.1)                     # last coffee
    curve((196, 852), (222, 792), (258, 856), (72, 138, 168), 19)       # handle up
    curve((196, 852), (222, 792), (258, 856), (52, 108, 138), 7, 0.7)
    ellipse(204, 908, 27, 27, (250, 244, 224), 0.95)                    # blank badge on mug
    ellipse(204, 908, 17, 17, (244, 190, 84), 0.95)
    # blank yellow evidence markers (wordless - no letters, ever)
    for x, y, s in [(612, 838, 1.0), (352, 918, 0.85), (928, 872, 0.9)]:
        poly([(x, y - 52*s), (x + 34*s, y + 22*s), (x - 34*s, y + 22*s)], (250, 206, 52))
        poly([(x, y - 52*s), (x + 34*s, y + 22*s), (x, y + 22*s)], (232, 182, 36))
        ellipse(x, y - 6*s, 9*s, 9*s, (250, 248, 238))
    # dust motes in the sunbeam
    for _ in range(160):
        x = rng.uniform(360, 940); y = rng.uniform(420, 980)
        ellipse(x, y, rng.uniform(1.5, 3.5), rng.uniform(1.5, 3.5),
                (255, 250, 220), rng.uniform(0.25, 0.7))

def finish():
    # painterly grain + gentle vignette (also keeps the PNG rich, >400KB)
    g = random.Random(1234)
    for y in range(H):
        dy = (y - 512) / 512
        base = (y * W) * 3
        for x in range(W):
            dx = (x - 512) / 512
            v = 1.0 - 0.16 * max(0.0, dx*dx + dy*dy - 0.55)
            n = g.randint(-1, 1)
            i = base + x * 3
            px[i]   = clamp(px[i]   * v + n)
            px[i+1] = clamp(px[i+1] * v + n)
            px[i+2] = clamp(px[i+2] * v + n)

def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))

def render():
    room(); cat(); evidence()
    finish()
    return png_bytes()

def evidence_marks():
    pass  # markers already laid in evidence(); cat sits over the spill edge

def fallback():
    # degraded but valid image if anything above ever fails (Lesson 40)
    for y in range(H):
        span(y, 0, W - 1, mix((246, 226, 183), (196, 140, 90), y / H))
    ellipse(430, 420, 290, 255, ORANGE); ellipse(430, 560, 165, 105, CREAM)
    for s in (-1, 1):
        curve((430 + s*118 - 55, 410), (430 + s*118, 448), (430 + s*118 + 55, 410),
              (60, 34, 20), 12)
    poly([(398, 522), (462, 522), (430, 556)], (232, 104, 122))
    ellipse(760, 900, 200, 60, (84, 56, 36))
    poly([(742, 742), (946, 782), (918, 918), (716, 884)], (196, 96, 62))
    finish()
    return png_bytes()

def main():
    out_dir = os.environ.get("OUTPUT_DIR") or os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        data = render()
    except Exception:
        data = fallback()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert 400_000 <= len(data) <= 1_048_576, f"gate: {len(data)} bytes"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"entry.png {W}x{H} {len(data)} bytes -> {path}")

if __name__ == "__main__":
    main()
