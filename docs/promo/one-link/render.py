#!/usr/bin/env python3
"""MagicNet · One link. Original, deterministic illustrated launch film.

Render-only dependencies: skia-python, numpy, Pillow; FFmpeg for encoding.
The film is an illustration, not a recording or a latency benchmark.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont
import skia


ROOT = Path(__file__).resolve().parent
W, H = 1920, 1080
DURATION = 14.0
FPS = 30
BG = (247, 247, 242)
INK = (24, 30, 31)
MUTED = (113, 122, 118)
LINE = (206, 214, 207)
MINT = (79, 220, 177)
DEEP = (13, 79, 60)
WHITE = (255, 255, 252)
FONT_ROOT = Path('/usr/share/fonts')
FONT_LATIN = FONT_ROOT / 'truetype/artifacts/inter/Inter_500Medium.ttf'
FONT_CJK = FONT_ROOT / 'opentype/noto/NotoSansCJK-Regular.ttc'
FONT_CJK_BOLD = FONT_ROOT / 'opentype/noto/NotoSansCJK-Bold.ttc'
FONT_MONO = FONT_ROOT / 'truetype/dejavu/DejaVuSansMono.ttf'
EVENTS = {
    'field_open': 1.1,
    'field_settled': 2.05,
    'paste': 2.55,
    'url_readable': 3.2,
    'activate': 4.10,
    'prepare': 4.65,
    'ready': 6.75,
    'zero_configuration': 9.10,
    'closing_readable': 10.85,
    'end': DURATION,
}


def clamp(v: float, lo=0.0, hi=1.0) -> float:
    return max(lo, min(hi, v))


def smooth(t: float, start: float, end: float) -> float:
    x = clamp((t - start) / (end - start))
    return x * x * x * (10.0 - 15.0 * x + 6.0 * x * x)


def out(t: float, start: float, end: float) -> float:
    x = clamp((t - start) / (end - start))
    return 1.0 - (1.0 - x) ** 4


def lerp(a, b, p):
    return a + (b - a) * p


def mix(a, b, p):
    return tuple(round(lerp(x, y, p)) for x, y in zip(a, b))


def color(rgb, a=1.0):
    return skia.ColorSetARGB(round(clamp(a) * 255), *rgb)


def paint(rgb, a=1.0, stroke=0.0):
    p = skia.Paint(AntiAlias=True, Color=color(rgb, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


@functools.lru_cache(maxsize=6)
def typeface(kind: str, bold=False):
    path = FONT_MONO if kind == 'mono' else FONT_LATIN if kind == 'latin' else FONT_CJK_BOLD if bold else FONT_CJK
    if not path.exists():
        path = FONT_ROOT / 'truetype/dejavu/DejaVuSans.ttf'
    return skia.Typeface.MakeFromFile(str(path), 2 if 'CJK' in path.name else 0)


@functools.lru_cache(maxsize=256)
def font(size: int, kind: str = 'cjk', bold=False):
    f = skia.Font(typeface(kind, bold), size)
    f.setEdging(skia.Font.kAntiAlias)
    f.setSubpixel(True)
    return f


def text(c, s, x, y, size, rgb=INK, a=1, align='center', kind='cjk', bold=False):
    if a <= 0.001:
        return
    f = font(round(size), kind, bold)
    width = f.measureText(s)
    if align == 'center':
        x -= width / 2
    elif align == 'right':
        x -= width
    c.drawString(s, x, y, f, paint(rgb, a))


def rrect(c, box, radius, rgb, a=1, stroke=0):
    if a > 0.001:
        c.drawRoundRect(skia.Rect.MakeLTRB(*box), radius, radius, paint(rgb, a, stroke))


def line(c, points, rgb, a=1.0, width=3.0, progress=1.0):
    if a <= 0.001 or progress <= 0:
        return
    distances = [math.dist(a, b) for a, b in zip(points, points[1:])]
    total = sum(distances)
    remaining = clamp(progress) * total
    path = skia.Path().moveTo(*points[0])
    for pa, pb, length in zip(points, points[1:], distances):
        if remaining <= 0:
            break
        ratio = min(1.0, remaining / max(length, 1e-9))
        path.lineTo(lerp(pa[0], pb[0], ratio), lerp(pa[1], pb[1], ratio))
        remaining -= length
    c.drawPath(path, paint(rgb, a, width))


def chain(c, x, y, scale=1.0, a=1.0):
    # Two open, interlocked outlines; only the subscription input carries it.
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    c.rotate(-38)
    for dy, flip in [(-17, False), (17, True)]:
        path = skia.Path()
        path.moveTo(-17, dy + (10 if flip else -10))
        path.cubicTo(-17, dy - 30, 17, dy - 30, 17, dy - 10)
        path.lineTo(17, dy + 10)
        path.cubicTo(17, dy + 30, -17, dy + 30, -17, dy + 10)
        c.drawPath(path, paint(INK, a, 4.5))
    c.restore()


def field_state(t):
    op = smooth(t, EVENTS['field_open'], EVENTS['field_settled'])
    close = smooth(t, 4.65, 6.15)
    zero = smooth(t, 9.1, 10.5)
    width = lerp(1580, 240, close)
    height = lerp(180, 240, close)
    radius = lerp(38, 120, close)
    cx, cy = 960.0, 568.0
    width = lerp(width, 300, zero)
    height = lerp(height, 450, zero)
    radius = lerp(radius, 150, zero)
    cx = lerp(cx, 556, zero)
    cy = lerp(cy, 516, zero)
    return {'open': op, 'close': close, 'zero': zero, 'width': width,
            'height': height, 'radius': radius, 'cx': cx, 'cy': cy}


def draw_frame(t: float, width=W, height=H) -> skia.Image:
    s = skia.Surface(width, height)
    c = s.getCanvas()
    c.clear(color(BG))
    c.scale(width / W, height / H)

    # Product identity belongs to the task; there are no chapter labels/counters.
    identity_y = lerp(166, 160, smooth(t, 1.1, 2.05))
    text(c, 'MagicNet', 960, identity_y, 46, INK, kind='latin')
    pre_a = 1 - smooth(t, 3.6, 4.0)
    text(c, '模块安装之后', 960, 230, 40, MUTED, pre_a)

    fs = field_state(t)
    op, close, zero = fs['open'], fs['close'], fs['zero']
    title_y = lerp(500, 382, op)
    title_size = lerp(136, 100, op)
    title_a = 1 - smooth(t, 4.15, 4.60)
    text(c, '一个链接。', 960, title_y, title_size, INK, title_a, bold=True)

    # The underline expands directly into the single input control.
    if t < 2.05:
        seed = out(t, 0.2, 0.9)
        span = lerp(70 * seed, 1580, op)
        hh = lerp(8, 180, op)
        rad = lerp(4, 38, op)
        top = lerp(558, 478, op)
        rrect(c, (960 - span / 2, top, 960 + span / 2, top + hh), rad,
              mix(MINT, WHITE, op), max(seed, op))
        if op > 0.2:
            rrect(c, (960 - span / 2, top, 960 + span / 2, top + hh), rad, LINE, op, 2)

    if t >= 2.05:
        cx, cy, fw, fh, rad = fs['cx'], fs['cy'], fs['width'], fs['height'], fs['radius']
        ready = smooth(t, 6.50, 6.85)
        fill = mix(WHITE, MINT, ready)
        fill = mix(fill, BG, zero)
        edge = mix(LINE, MINT, ready)
        edge = mix(edge, INK, zero)
        border = lerp(2.0, 25.0, zero)
        box = (cx - fw / 2, cy - fh / 2, cx + fw / 2, cy + fh / 2)
        if close < 0.95 and zero < .01:
            # Very shallow contact shadow; kept local to the input.
            rrect(c, (box[0]+1, box[1]+8, box[2]+1, box[3]+8), rad, (221, 226, 220), (1-close)*.36)
        rrect(c, box, rad, fill)
        rrect(c, box, rad, edge, 1, border)

    inside = smooth(t, 1.78, 2.15) * (1 - smooth(t, 4.35, 4.75))
    if inside:
        chain(c, 242, 568, .9, inside)
        pasted = smooth(t, EVENTS['paste'], EVENTS['url_readable'])
        old = 1 - smooth(t, 2.45, 2.65)
        text(c, '填入订阅链接', 310, 589, 58, MUTED, inside*old, align='left')
        # A paste reveal is one input action, rather than a fake keyboard tour.
        c.save()
        reveal_right = lerp(310, 1250, pasted)
        c.clipRect(skia.Rect.MakeLTRB(310, 515, reveal_right, 620))
        text(c, 'https://example.invalid/sub', 310, 589, 58, INK, inside, align='left', kind='mono')
        c.restore()
        caret_x = lerp(310, 310+font(58,'mono').measureText('https://example.invalid/sub'), pasted)
        caret_a = inside * (1 - smooth(t, 3.45, 3.7))
        if t >= 2.45:
            line(c, [(caret_x, 538), (caret_x, 597)], DEEP, caret_a, 3)
        button_a = inside * smooth(t, 3.05, 3.36)
        pulse = 1 - .055 * math.exp(-((t-EVENTS['activate'])/.10)**2)
        c.save()
        c.translate(1545, 568)
        c.scale(pulse, pulse)
        rrect(c, (-175,-56,175,56), 24, MINT, button_a)
        text(c, '添加并启用', 0, 19, 54, DEEP, button_a)
        c.restore()
        # Touch feedback: Android action, no desktop hover/cursor fiction.
        ring_in = smooth(t, 3.80, 4.00)
        ring_out = 1 - smooth(t, 4.12, 4.42)
        if 3.8 < t < 4.42:
            radius = lerp(31, 17, ring_in)
            radius = lerp(radius, 47, smooth(t, 4.10, 4.42))
            c.drawCircle(1545, 568, radius, paint(DEEP, .58*ring_in*ring_out, 2))

    auto_a = smooth(t, 4.48, 4.87) * (1 - smooth(t, 6.52, 6.77))
    if auto_a:
        text(c, '自动准备', 960, 378, 94, INK, auto_a, bold=True)
        # Single continuous arc, attached to the contracting input.
        rot = 360 * (t-4.65) * .56
        rr = lerp(34, 63, smooth(t, 4.65, 6.15))
        c.drawArc(skia.Rect.MakeLTRB(960-rr,568-rr,960+rr,568+rr), rot, 235, False, paint(DEEP,auto_a,6))

    ready_a = smooth(t, 6.70, 7.12) * (1 - smooth(t, 8.9, 9.38))
    text(c, '已就绪。', 960, 378, 108, INK, ready_a, bold=True)
    if 6.72 <= t < 9.50:
        check_a = (1-smooth(t, 9.05, 9.38))
        cx,cy=fs['cx'],fs['cy']
        line(c, [(cx-54,cy+2),(cx-15,cy+39),(cx+56,cy-41)], DEEP, check_a, 11,
             smooth(t, 6.75, 7.20))
    text(c, '配置自动完成', 960, 810, 34, MUTED, ready_a)

    finale = smooth(t, 9.62, 10.35)
    text(c, '手工配置', 1125, 550, 104, INK, finale, bold=True)
    closing_a = smooth(t, 10.35, EVENTS['closing_readable'])
    text(c, '一个链接。就够了。', 960, 845, 65, INK, closing_a)

    # This is an honest illustration with a reserved, non-working example URL.
    text(c, '操作示意 · 示例订阅地址', 960, 1010, 40, MUTED,
         smooth(t, 1.8, 2.2) * (1-smooth(t, 10.25, 10.65)))
    text(c, '适用于已安装 MagicNet 的设备', 960, 1008, 40, MUTED,
         smooth(t, 10.45, 10.85))
    return s.makeImageSnapshot()


def save_png(image, path):
    Path(path).write_bytes(image.encodeToData().bytes())


def encode_video(out: Path, width=W, height=H, fps=FPS):
    out.parent.mkdir(parents=True, exist_ok=True)
    count = round(DURATION * fps)
    cmd = ['ffmpeg','-hide_banner','-loglevel','warning','-y',
           '-f','rawvideo','-pix_fmt','rgba','-s',f'{width}x{height}',
           '-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','medium',
           '-threads','2','-filter_threads','1','-crf','17',
           '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
           '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
           '-movflags','+faststart',str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for i in range(count):
            im = draw_frame(i/fps, width, height)
            arr = im.toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)
            proc.stdin.write(arr.tobytes())
            if i % (fps*2) == 0:
                print(f'{i}/{count}', file=sys.stderr, flush=True)
        proc.stdin.close()
        code = proc.wait()
        if code:
            raise RuntimeError(f'ffmpeg failed: {code}')
    except BaseException:
        proc.kill()
        raise


def contact_sheet(path: Path):
    ts = [.6, 2.1, 3.3, 4.1, 5.1, 6.2, 7.3, 8.4, 9.4, 10.3, 11.0, 13.5]
    tw, th = 640, 360
    result = Image.new('RGB',(tw*3,(th+35)*4),(231,234,229))
    label_font = ImageFont.truetype(str(FONT_MONO), 18)
    for i,t in enumerate(ts):
        im = draw_frame(t, tw, th)
        arr = im.toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)
        x,y=(i%3)*tw,(i//3)*(th+35)
        result.paste(Image.fromarray(arr).convert('RGB'),(x,y))
        ImageDraw.Draw(result).text((x+12,y+th+5),f'{t:.2f}s',font=label_font,fill=INK)
    result.save(path)


def encode_gif(video: Path, output: Path):
    """Two passes avoid buffering the entire animation during palette generation."""
    palette = output.parent / 'one-link-palette.png'
    common = ['ffmpeg','-hide_banner','-loglevel','warning','-y','-threads','2']
    subprocess.run(common + ['-filter_threads','1','-i',str(video),
        '-vf','fps=20,scale=1200:675:flags=lanczos,palettegen=max_colors=64:stats_mode=diff',
        '-frames:v','1','-update','1',str(palette)], check=True)
    subprocess.run(common + ['-filter_complex_threads','1','-i',str(video),
        '-i',str(palette),'-filter_complex',
        '[0:v]fps=20,scale=1200:675:flags=lanczos[v];[v][1:v]paletteuse=dither=none:diff_mode=rectangle',
        '-loop','0',str(output)], check=True)
    palette.unlink()


def manifest(directory: Path, width=W, height=H, fps=FPS):
    assets=[]
    for name in ['magicnet-one-link.mp4','magicnet-one-link-preview.gif']:
        p=directory/name
        info={'file':name,'bytes':p.stat().st_size,
              'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
        if p.suffix=='.gif':
            with Image.open(p) as im:
                durations=[]
                for frame in range(im.n_frames):
                    im.seek(frame)
                    durations.append(im.info.get('duration',0))
                info.update(width=im.width,height=im.height,frames=im.n_frames,
                            duration_ms=sum(durations),loop=im.info.get('loop'))
        else:
            info.update(width=width,height=height,fps=fps,frames=round(DURATION*fps),
                        duration_ms=round(DURATION*1000),audio=False)
        assets.append(info)
    (directory/'manifest.json').write_text(json.dumps({'schema':1,'assets':assets},indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=ROOT/'out')
    p.add_argument('--draft',action='store_true',help='Render contact sheet and decisive stills only')
    p.add_argument('--width',type=int,default=W)
    p.add_argument('--fps',type=int,default=FPS)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'events.json').write_text(json.dumps(EVENTS,indent=2)+'\n')
    contact_sheet(a.out/'contact-sheet.png')
    for t,name in [(3.35,'input'),(7.5,'ready'),(11.8,'closing')]:
        save_png(draw_frame(t),a.out/f'{name}.png')
        save_png(draw_frame(t,390,220),a.out/f'{name}-mobile.png')
    if not a.draft:
        video=a.out/'magicnet-one-link.mp4'
        encode_video(video,a.width,round(a.width*9/16),a.fps)
        encode_gif(video,a.out/'magicnet-one-link-preview.gif')
        manifest(a.out,a.width,round(a.width*9/16),a.fps)


if __name__ == '__main__':
    main()
