"""Compose type at delivery resolution and mux against the common event clock."""

from pathlib import Path
import subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageFont, ImageDraw
from functools import lru_cache
import json

plan = json.loads(Path("plan.json").read_text())
fps = plan["video"]["fps"]
times = {item["id"]: item for item in plan["text"]}
cv2.setNumThreads(1)
ink = "#16202c"
light = "#fcfaf4"
mute = "#454f5e"
coral = "#cc420f"
sea = "#067165"
ice = "#8fdfc9"


@lru_cache(None)
def font(sz, style):
    path, index = (
        ("Noto Sans CJK SC:style=" + ("Bold" if "b" in style else "Regular"), 2)
        if "z" in style
        else ("Inter:style=" + ("Bold" if "b" in style else "Regular"), 0)
    )
    filename = subprocess.check_output(["fc-match", "-f", "%{file}", path], text=True)
    return ImageFont.truetype(filename, sz, index=index if filename.endswith(".ttc") else 0)


def smooth(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def ease(t, a, b):
    return smooth((t - a) / (b - a))


def col(c, a):
    return tuple(bytes.fromhex(c[1:])) + (int(a * 255),)


@lru_cache(maxsize=50)
def icon(size):
    img = (
        Image.open(Path("icon.png") if Path("icon.png").is_file() else Path("../../../icon.png"))
        .convert("RGBA")
        .resize((size, size), Image.Resampling.LANCZOS)
    )
    mask = Image.new("L", (size * 3,) * 2, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size * 3 - 1, size * 3 - 1), radius=size * 0.71, fill=255
    )
    img.putalpha(mask.resize((size, size), Image.Resampling.LANCZOS))
    return img


def overlay(im, m, t):
    layer = Image.new("RGBA", (1920, 1080))
    d = ImageDraw.Draw(layer)

    def text(s, x, y, sz=80, c=ink, style="zb", a=1, center=False, tracking=0):
        if a < 0.003:
            return
        f = font(sz, style)
        if not tracking:
            d.text((x, y), s, font=f, fill=col(c, a), anchor="mm" if center else "lm")
        else:
            for char in s:
                d.text((x, y), char, font=f, fill=col(c, a), anchor="lm")
                x += f.getlength(char) + tracking

    def lock(k, delay=0):
        v = times[k]
        a = ease(t, v["enter"] + delay, v["readable_from"])
        b = 1 - ease(t, v["readable_until"], v["exit"]) if v["exit"] > v["readable_until"] else 1
        return a * b, (1 - a) * 46 - (1 - b) * 18

    def label(k, s, x, y, sz, c=ink, style="zb", delay=0):
        a, dy = lock(k, delay)
        text(s, x, round(y + dy), sz, c, style, a)

    def dot(x, y, r, c, a=1):
        d.ellipse((x - r, y - r, x + r, y + r), fill=col(c, a))

    def line(x, y, r, c, a=1):
        d.rounded_rectangle((x, y - 5, x + r, y + 5), radius=5, fill=col(c, a))

    if t < 4:
        return im
    if t < 6.5:
        a, dy = lock("apps")
        text("MagicNet", 133, 428 + dy, 64, coral, "b", a, tracking=-2)
        label("apps", "应用分流", 124, 574, 134, delay=0.09)
    elif t < 12:
        x = 134
        label("browser", "浏览器", x - 6, 210, 112)
        key = "proxy" if t < 8 else "direct"
        a, dy = lock(key)
        c = coral if key == "proxy" else sea
        value = "代理" if key == "proxy" else "直连"
        dot(x + 20, 852 + dy, 19, c, a)
        text(value, x + 78, 844 + dy, 98, c, "zb", a)
        text("PROXY" if key == "proxy" else "DIRECT", x + 324, 855 + dy, 39, c, "b", a, tracking=4)
    elif t < 16:
        a, dy = lock("wifi")
        text("按", 124, 363 + dy, 103, light, "zb", a)
        text("Wi-Fi", 249, 370 + dy, 108, light, "b", a, tracking=-4)
        text("切换", 552, 363 + dy, 103, light, "zb", a)
        for j, (name, mode) in enumerate([("家中网络", "直连"), ("其他网络", "按规则")]):
            a, dy = lock("policy", 0.13 * j)
            y = 550 + j * 119 + dy
            text(name, 134, y, 58, "#c9cfda", "z", a)
            line(411, y + 3, 77, "#607083", a)
            text(mode, 535, y, 60, ice, "zb", a)
    elif t < 20:
        label("select", "切换节点", 131, 436, 130, light)
        label("save", "保留上次选择", 137, 632, 63, "#c9cfda", "z")
        idx = 0 if t < 17.035 else 1 if t < 18.505 else 2
        text("ABC"[idx], m[0][0] * 1920, m[0][1] * 1080, 98, light, "b", 1, True)
        for j in range(3):
            line(143 + j * 96, 786, 66, ice if j == idx else "#455269")
    elif t < 24:
        a, dy = lock("sub")
        text("公网", 114, 314 + dy, 52, mute, "zb", a)
        text("HTTPS", 235, 317 + dy, 51, mute, "b", a)
        text("订阅", 423, 314 + dy, 52, mute, "zb", a)
        if t < 21.85:
            label("failed", "直连失败", 106, 546, 122, coral)
        else:
            label("recover", "本地代理可用时", 116, 454, 66, ink, "z")
            label("recover", "重试一次", 108, 614, 119, sea, delay=0.075)
    elif t < 28:
        label("hero", "一台手机", 181, 403, 151, light)
        label("hero", "多条路线", 181, 616, 151, ink, delay=0.16)
    else:
        a, dy = lock("brand")
        if a:
            size = round(225 * (0.81 + 0.19 * a))
            logo = icon(size).copy()
            logo.putalpha(logo.getchannel("A").point(lambda u: int(u * a)))
            layer.alpha_composite(logo, (round(456 - size / 2), round(463 + dy - size / 2)))
            text("MagicNet", 625, 450 + dy, 213, ink, "b", a, tracking=-9)
        b, off = lock("managers")
        text("Android root", 960, 675 + off, 61, ink, "b", b, True)
        text("Magisk     /     KernelSU     /     APatch", 960, 779 + off, 47, mute, "r", b, True)
    if im.size != layer.size:
        layer = layer.resize(im.size, Image.Resampling.LANCZOS)
    im.paste(layer, (0, 0), layer)
    return im


def get(i, mode):
    folder = Path("frames" if mode == "final" else "draft")
    p = folder / f"{i:04d}.png"
    image = Image.open(p).convert("RGB")
    return overlay(image, np.load(p.with_suffix(".npy")), i / fps)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "board":
        nums = [
            0,
            48,
            102,
            126,
            180,
            207,
            240,
            264,
            324,
            378,
            426,
            495,
            528,
            576,
            618,
            642,
            684,
            708,
            744,
            786,
            834,
            894,
            954,
        ]
        out = Image.new("RGB", (1440, 270 * ((len(nums) + 2) // 3)))
        for j, i in enumerate(nums):
            i = 6 * round(i / 6)
            img = get(i, "draft")
            out.paste(
                img.resize((480, 270), Image.Resampling.LANCZOS), (480 * (j % 3), 270 * (j // 3))
            )
        out.save("testboard.jpg", quality=96)
    else:
        if mode != "final":
            raise SystemExit("usage: python finish.py board|final")
        media = "magicnet-switchyard.mp4"
        with subprocess.Popen(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                "1920x1080",
                "-r",
                str(fps),
                "-i",
                "-",
                "-i",
                "score.wav",
                "-i",
                "en.srt",
                "-i",
                "ru.srt",
                "-i",
                "zh.srt",
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-map",
                "2:s",
                "-map",
                "3:s",
                "-map",
                "4:s",
                "-c:s",
                "mov_text",
                "-metadata:s:s:0",
                "language=eng",
                "-metadata:s:s:1",
                "language=rus",
                "-metadata:s:s:2",
                "language=zho",
                "-disposition:s:0",
                "0",
                "-disposition:s:1",
                "0",
                "-disposition:s:2",
                "0",
                "-vf",
                "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                "-colorspace",
                "bt709",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-c:v",
                "libx264",
                "-crf",
                "16",
                "-preset",
                "medium",
                "-threads",
                "6",
                "-g",
                "60",
                "-c:a",
                "aac",
                "-b:a",
                "224k",
                "-movflags",
                "+faststart",
                "-metadata",
                "title=MagicNet • Switchyard / 各行其道",
                "-metadata",
                "artist=LIghtJUNction",
                media,
            ],
            stdin=subprocess.PIPE,
        ) as proc:
            for i in range(fps * plan["video"]["duration"]):
                proc.stdin.write(get(i, mode).tobytes())
            proc.stdin.close()
            if proc.wait() != 0:
                raise RuntimeError("encode failed")
        from tracks import manual_subtitles

        manual_subtitles(media)
