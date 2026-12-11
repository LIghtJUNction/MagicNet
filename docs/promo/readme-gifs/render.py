#!/usr/bin/env python3
"""MagicNet illustrated README loops. Python 3, Pillow, and DejaVu Sans.

Usage: python render.py OUTPUT_DIR [SCENE ...]
Original conceptual illustrations. They contain no device data or measured rates.
"""

from functools import lru_cache
from math import sin, cos, pi, hypot
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont, ImageColor

W, H, SCALE, FPS, COUNT = 1200, 336, 2, 20, 120
BG = "#101115"
PAPER = "#F6F4EC"
TEAL = "#65E8D2"
PURPLE = "#AD92FF"
GOLD = "#FFCF59"
MUTED = "#878995"
TRACK = "#3E414D"
INK = "#23252D"
PALE = "#DADBD5"


def clamp(x):
    return max(0.0, min(1.0, x))


def ease(t, lo, hi):
    v = clamp((t - lo) / (hi - lo))
    return v * v * (3 - 2 * v)


def blend(a, b, p):
    return tuple(
        round(x + (y - x) * clamp(p))
        for x, y in zip(ImageColor.getrgb(a), ImageColor.getrgb(b))
    )


def xy(x, y):
    return round(x * SCALE), round(y * SCALE)


@lru_cache(None)
def font(sz, bold=True, mono=False):
    face = "DejaVuSans" + ("Mono" if mono else "") + ("-Bold" if bold else "") + ".ttf"
    return ImageFont.truetype(
        face, round(sz * SCALE), layout_engine=ImageFont.Layout.BASIC
    )


class Canvas:
    def __init__(self, bg):
        self.image = Image.new("RGB", (W * SCALE, H * SCALE), bg)
        self.d = ImageDraw.Draw(self.image)

    def box(self, x, y, w, h, r, fill, stroke=None, width=2):
        self.d.rounded_rectangle(
            [xy(x, y), xy(x + w, y + h)],
            round(r * SCALE),
            fill,
            stroke,
            round(width * SCALE),
        )

    def line(self, pts, col, w=3):
        self.d.line([xy(x, y) for x, y in pts], col, round(w * SCALE), joint="curve")

    def dot(self, x, y, r, col):
        if r > 0:
            self.d.ellipse([xy(x - r, y - r), xy(x + r, y + r)], col)

    def ring(self, x, y, r, col, w=3, start=0, end=360):
        self.d.arc(
            [xy(x - r, y - r), xy(x + r, y + r)], start, end, col, round(w * SCALE)
        )

    def poly(self, pts, col):
        self.d.polygon([xy(x, y) for x, y in pts], col)

    def text(self, x, y, s, size, col=PAPER, bold=True, anchor="mm", mono=False):
        self.d.text(xy(x, y), s, font=font(size, bold, mono), fill=col, anchor=anchor)

    def check(self, x, y, k, col):
        self.line(
            [
                (x - k * 0.48, y),
                (x - k * 0.10, y + k * 0.34),
                (x + k * 0.52, y - k * 0.36),
            ],
            col,
            max(2, k * 0.16),
        )

    def frame(self):
        return self.image.resize((W, H), Image.Resampling.LANCZOS)


def cubic(a, b, c, d, steps=100):
    return [
        (
            (1 - t) ** 3 * a[0]
            + 3 * (1 - t) ** 2 * t * b[0]
            + 3 * (1 - t) * t * t * c[0]
            + t**3 * d[0],
            (1 - t) ** 3 * a[1]
            + 3 * (1 - t) ** 2 * t * b[1]
            + 3 * (1 - t) * t * t * c[1]
            + t**3 * d[1],
        )
        for t in [i / steps for i in range(steps + 1)]
    ]


def walk(path, u):
    dist = [0]
    for a, b in zip(path, path[1:]):
        dist.append(dist[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    target = clamp(u) * dist[-1]
    for i in range(1, len(path)):
        if dist[i] >= target:
            p = (target - dist[i - 1]) / (dist[i] - dist[i - 1] or 1)
            return (
                path[i - 1][0] * (1 - p) + path[i][0] * p,
                path[i - 1][1] * (1 - p) + path[i][1] * p,
            )
    return path[-1]


def stream(c, path, t, col, cycles=2, phase=0, n=3, r=6):
    for i in range(n):
        p = (cycles * t + i / n + phase) % 1
        x, y = walk(path, p)
        c.dot(x, y, r * clamp(min(p, 1 - p) * 12), col)


def pointer(c, x, y, press=0, col=PAPER, bg=BG):
    if press:
        c.ring(x, y, 11 + 17 * press, col, 2)
    c.poly([(x, y), (x + 8, y + 34), (x + 16, y + 23), (x + 27, y + 23)], col)
    c.line([(x, y), (x + 8, y + 34), (x + 16, y + 23), (x + 27, y + 23), (x, y)], bg, 2)


def phone(c, x, y, w, h, col=PAPER, screen=BG):
    c.box(x, y, w, h, 25, screen, col, 5)
    c.line([(x + w * 0.36, y + 14), (x + w * 0.64, y + 14)], col, 4)
    c.line([(x + w * 0.36, y + h - 12), (x + w * 0.64, y + h - 12)], col, 4)


def app(c, x, y, kind, col, s=1, bg=BG):
    r = 25 * s
    c.box(x - r - 8 * s, y - r - 8 * s, 66 * s, 66 * s, 16 * s, bg, col, 3)
    if kind == "browser":
        c.ring(x, y, 19 * s, col, 2.6)
        c.line([(x - 18 * s, y), (x + 18 * s, y)], col, 2.6)
        c.ring(x - 13 * s, y, 20 * s, col, 2, -69, 69)
        c.ring(x + 13 * s, y, 20 * s, col, 2, 111, 249)
    elif kind == "video":
        c.poly([(x - 8 * s, y - 16 * s), (x + 15 * s, y), (x - 8 * s, y + 16 * s)], col)
    else:
        c.box(x - 20 * s, y - 15 * s, 40 * s, 29 * s, 8 * s, col)
        c.poly(
            [
                (x - 10 * s, y + 10 * s),
                (x - 16 * s, y + 23 * s),
                (x + 3 * s, y + 12 * s),
            ],
            col,
        )
        for j in (-1, 0, 1):
            c.dot(x + j * 10 * s, y, 2.4 * s, bg)


def package(c, x, y, k=1, col=INK, fill=PAPER):
    c.box(x - 65 * k, y - 75 * k, 130 * k, 150 * k, 15 * k, fill, col, 4 * k)
    c.line([(x + 16 * k, y - 72 * k), (x + 16 * k, y + 33 * k)], col, 5 * k)
    for i in range(7):
        off = 7 if i % 2 else -7
        c.box(x + (12 + off) * k, y - (62 - i * 12) * k, 8 * k, 6 * k, 1 * k, col)
    c.box(x + 4 * k, y + 24 * k, 24 * k, 28 * k, 4 * k, fill, col, 3 * k)
    c.dot(x + 16 * k, y + 36 * k, 4 * k, col)
    c.text(x - 23 * k, y + 20 * k, ".zip", max(1, round(28 * k)), col, mono=True)


def install(t):
    c = Canvas(PAPER)
    # Root readiness exists before the module travels into its manager.
    c.line([(148, 253), (1018, 253)], PALE, 2)
    c.box(860, 24, 176, 288, 27, INK)
    phone(c, 866, 30, 164, 276, PALE, INK)
    c.box(895, 59, 103, 33, 16, TEAL)
    c.text(947, 75, "ROOT", 20, INK)
    c.box(884, 118, 128, 95, 12, "#33363E")
    c.line([(900, 141), (975, 141)], PALE, 5)
    c.line([(900, 155), (958, 155)], MUTED, 4)
    glow = ease(t, 0.57, 0.66) - ease(t, 0.90, 0.99)
    c.box(921, 179, 69, 28, 14, blend(TRACK, TEAL, glow))
    c.dot(936 + 39 * glow, 193, 10, PAPER if glow < 0.4 else INK)
    if glow > 0:
        c.ring(948, 258, 17, TEAL, 3)
        c.check(948, 258, 17 * glow, TEAL)
    package(c, 300, 151)
    travel = ease(t, 0.10, 0.33)
    fade = 1 - ease(t, 0.35, 0.43)
    reset = ease(t, 0.85, 0.99)
    vis = fade * ease(t, 0.07, 0.11) if t < 0.45 else 0
    if vis > 0.001:
        q = travel * (1 - reset)
        x = 300 + 648 * q
        y = 151 + 7 * q - 35 * sin(pi * q)
        k = 1 - 0.73 * q
        shade = blend(PAPER, INK, vis)
        package(c, x, y, k, shade, PAPER if q < 0.97 else INK)
    c.text(300, 270, "MagicNet.zip", 35, INK, mono=True)
    # The restart cue moves only after insertion and before enablement.
    p = ease(t, 0.41, 0.57)
    alpha = ease(t, 0.36, 0.40) * (1 - ease(t, 0.67, 0.76))
    col = blend(PAPER, INK, alpha)
    c.ring(654, 153, 51, col, 6, -45 + p * 360, 245 + p * 360)
    a = (245 + p * 360) * pi / 180
    x, y = 654 + 51 * cos(a), 153 + 51 * sin(a)
    c.poly(
        [
            (x, y),
            (x + 16 * sin(a) - 7 * cos(a), y - 16 * cos(a) - 7 * sin(a)),
            (x + 11 * sin(a) + 8 * cos(a), y - 11 * cos(a) + 8 * sin(a)),
        ],
        col,
    )
    # Three quiet points show install -> restart -> ready without fabricated times.
    for i, at in enumerate((0.34, 0.58, 0.66)):
        v = ease(t, at, at + 0.055) * (1 - ease(t, 0.9, 0.99))
        c.dot(590 + i * 64, 273, 7, blend(PALE, INK, v))
    return c.frame()


def chain(c, x, y, col, k=1):
    c.box(x - 29 * k, y - 10 * k, 39 * k, 23 * k, 11 * k, None, col, 4 * k)
    c.box(x - 5 * k, y - 10 * k, 39 * k, 23 * k, 11 * k, None, col, 4 * k)
    c.line([(x - 4 * k, y + 1 * k), (x + 10 * k, y + 1 * k)], col, 4 * k)


def subscription(t):
    c = Canvas(BG)
    # One subscription imports a reusable list, rather than inventing nodes.
    c.box(62, 111, 411, 114, 24, INK)
    chain(c, 119, 168, TEAL, 0.87)
    c.text(181, 169, "Subscription", 31, PAPER, anchor="lm")
    c.line([(474, 168), (620, 168)], TRACK, 5)
    for y in (70, 168, 266):
        path = cubic((620, 168), (737, 168), (726, y), (830, y))
        c.line(path, TRACK, 4)
    pulse = ease(t, 0.13, 0.31) * (1 - ease(t, 0.78, 0.98))
    c.dot(621, 168, 16, TEAL)
    c.dot(621, 168, 6, BG)
    c.ring(621, 168, 32, TEAL, 3, 0, 360 * pulse)
    push = ease(t, 0.10, 0.35)
    if 0.1 < t < 0.36:
        c.dot(485 + 133 * push, 168, 8, TEAL)
    for i, (letter, y, col) in enumerate(
        [("A", 70, TEAL), ("B", 168, PURPLE), ("C", 266, GOLD)]
    ):
        v = ease(t, 0.27 + i * 0.065, 0.39 + i * 0.065) * (
            1 - ease(t, 0.80 + i * 0.04, 0.90 + i * 0.04)
        )
        x = 852 + 24 * (1 - v)
        c.box(x, y - 38, 254, 76, 20, INK)
        c.dot(x + 44, y, 24, blend(TRACK, col, v))
        c.text(x + 44, y, letter, 26, blend(MUTED, BG, v))
        c.line([(x + 85, y - 9), (x + 208, y - 9)], blend(TRACK, PAPER, v), 5)
        c.line([(x + 85, y + 10), (x + 169, y + 10)], blend(TRACK, MUTED, v), 4)
        path = cubic((620, 168), (737, 168), (726, y), (x, y))
        if v > 0:
            n = max(1, round(len(path) * v))
            c.line(path[:n], col, 3)
            c.dot(*path[n - 1], 5, col)
    return c.frame()


def routing(t):
    c = Canvas(BG)
    chosen = ease(t, 0.29, 0.35) - ease(t, 0.79, 0.85)
    # All routes pass through the same MagicNet core, including direct outbound.
    for i, (y, kind, col) in enumerate(
        [(70, "browser", TEAL), (168, "video", PURPLE), (266, "chat", GOLD)]
    ):
        app(c, 106, y, kind, col)
        path = cubic((144, y), (269, y), (290, y), (418, y))
        c.line(path, TRACK, 4)
        stream(c, path, t, col, cycles=3, phase=i * 0.17, n=2)
    c.box(418, 35, 270, 266, 31, INK)
    c.text(553, 102, "MagicNet", 34, PAPER)
    c.line([(447, 137), (659, 137)], TRACK, 2)
    app(c, 479, 182, "browser", TEAL, 0.5, INK)
    c.box(516, 160, 112, 44, 22, TRACK)
    c.dot(538 + 68 * chosen, 182, 16, TEAL)
    c.text(553, 247, "APP RULE", 18, MUTED, mono=True)
    # Browser selection is explicit. Its packets are assigned at the split.
    p1 = cubic((688, 168), (793, 168), (769, 83), (937, 83))
    p2 = cubic((688, 168), (793, 168), (769, 253), (937, 253))
    for p in (p1, p2):
        c.line(p, TRACK, 5)
    c.box(938, 44, 208, 78, 20, INK)
    c.box(938, 214, 208, 78, 20, INK)
    c.text(1042, 83, "Proxy", 34, PURPLE)
    c.text(1042, 253, "Direct", 34, GOLD)
    for j in range(6):
        phase = (6 * t + j / 6) % 1
        emitted = ((6 * t + j / 6) // 1 - j / 6) / 6
        state = ease(emitted % 1, 0.29, 0.35) - ease(emitted % 1, 0.79, 0.85)
        col = [TEAL, PURPLE, GOLD][j % 3]
        # Three paths remain visually distinct by color and event ordering.
        sel = state > 0.5 if j % 3 == 0 else j % 3 == 2
        path = p2 if sel else p1
        x, y = walk(path, phase)
        alpha = clamp(min(phase, 0.99 - phase) * 14)
        c.dot(x, y, 6 * alpha, col)
    # Tap has a hold before and after each selection.
    tap = ease(t, 0.17, 0.23) * (1 - ease(t, 0.39, 0.45))
    if tap > 0:
        x = 605 + 70 * (1 - tap)
        y = 183 + 43 * (1 - tap)
        pointer(c, x, y, 0.65 if 0.27 < t < 0.32 else 0, blend(BG, PAPER, tap), BG)
    if 0.71 < t < 0.89:
        q = ease(t, 0.71, 0.76) * (1 - ease(t, 0.85, 0.89))
        pointer(
            c,
            539 + 70 * (1 - q),
            182 + 43 * (1 - q),
            0.65 if 0.78 < t < 0.81 else 0,
            blend(BG, PAPER, q),
            BG,
        )
    return c.frame()


def nodes(t):
    c = Canvas(PAPER)
    phone(c, 95, 85, 106, 171, INK, PAPER)
    c.ring(148, 169, 26, INK, 3)
    c.line([(122, 169), (174, 169)], INK, 2)
    c.ring(132, 169, 27, INK, 2, -65, 65)
    c.ring(164, 169, 27, INK, 2, 115, 245)
    c.line([(203, 170), (459, 170)], PALE, 5)
    stream(c, [(207, 170), (454, 170)], t, INK, cycles=3, n=3)
    c.dot(548, 168, 89, INK)
    c.ring(548, 168, 106, PALE, 2, 0, 360)
    c.text(548, 295, "SELECT", 23, INK, mono=True)
    endpoints = [(888, 66), (1050, 168), (888, 270)]
    cols = [PURPLE, TEAL, GOLD]
    p = ease(t, 0.29, 0.40) - ease(t, 0.80, 0.91)
    rot = (-27) * (1 - p) * pi / 180
    tip = (548 + 65 * cos(rot), 168 + 65 * sin(rot))
    for i, ((x, y), col) in enumerate(zip(endpoints, cols)):
        a = -27 + i * 27
        start = (548 + 89 * cos(a * pi / 180), 168 + 89 * sin(a * pi / 180))
        path = cubic(start, (720, start[1]), (x - 140, y), (x - 48, y))
        c.line(path, PALE, 5)
        active = 1 - p if i == 0 else p if i == 1 else 0
        if active > 0.01:
            c.line(path, blend(PALE, col, active), 5)
            stream(c, path, t, blend(PALE, INK, active), cycles=3, n=2, r=5)
        c.dot(x, y, 43, INK)
        c.text(x, y, chr(65 + i), 40, PAPER)
        c.ring(x, y, 50, blend(PALE, col, active), 5)
    c.line([(504, 168), (548, 168)], PAPER, 5)
    c.line([(548, 168), tip], blend(PURPLE, TEAL, p), 10)
    c.dot(548, 168, 12, PAPER)
    c.dot(*tip, 8, blend(PURPLE, TEAL, p))
    # A visible click selects B, followed later by A to make the loop repeat.
    q = ease(t, 0.14, 0.22) * (1 - ease(t, 0.44, 0.50))
    if q > 0:
        pointer(
            c,
            1067 + 55 * (1 - q),
            174 + 54 * (1 - q),
            0.7 if 0.26 < t < 0.32 else 0,
            blend(PAPER, INK, q),
            PAPER,
        )
    q = ease(t, 0.67, 0.74) * (1 - ease(t, 0.92, 0.99))
    if q > 0:
        pointer(
            c,
            904 + 55 * (1 - q),
            75 + 54 * (1 - q),
            0.7 if 0.77 < t < 0.83 else 0,
            blend(PAPER, INK, q),
            PAPER,
        )
    return c.frame()


SCENES = {
    "magicnet-install": install,
    "magicnet-subscription": subscription,
    "magicnet-routing": routing,
    "magicnet-nodes": nodes,
}


def render(name, directory):
    fn = SCENES[name]
    # A shared palette prevents stationary edges from changing colors over time.
    samples = [fn(i / 16) for i in range(16)]
    sheet = Image.new("RGB", (W, H * len(samples)))
    for i, im in enumerate(samples):
        sheet.paste(im, (0, i * H))
    palette = sheet.quantize(colors=96, method=Image.Quantize.MEDIANCUT)
    frames = [
        fn(i / COUNT).quantize(palette=palette, dither=Image.Dither.NONE)
        for i in range(COUNT)
    ]
    path = directory / (name + ".gif")
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=1000 // FPS,
        loop=0,
        optimize=True,
        disposal=1,
    )
    print(name, path.stat().st_size, flush=True)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for n in sys.argv[2:] or SCENES:
        if n not in SCENES:
            raise ValueError(n)
        render(n, out)
