"""MagicNet • Switchyard / original 120 BPM electronic score and ceramic Foley.

Python 3, numpy, scipy and soundfile.  Run python score.py [--plan plan.json]
[--stems] to synthesize a 48 kHz stereo master and optional aligned float stems.
All timbres and room responses are generated here, without recordings.
"""

from pathlib import Path
import argparse
import json
import numpy as np
from scipy import signal, ndimage
import soundfile as sf

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--plan", type=Path)
parser.add_argument("--out", type=Path, default=Path("score.wav"))
parser.add_argument("--stems", action="store_true")
args = parser.parse_args()
events = dict(
    drop=0,
    impact=0.55,
    flood=2,
    split=4,
    switch=8,
    network=12,
    selector=16,
    **{"import": 20},
    recovery=22,
    hero=24,
    brand=28,
    tail=30,
)
duration, sr, tempo = 32, 48000, 120
if args.plan:
    plan = json.loads(args.plan.read_text(encoding="utf8"))
    if plan["video"]["duration"] != duration or plan["video"].get("audio") == "forbidden":
        raise ValueError("Use the 32-second cut with audio enabled")
    cues = {item["id"]: item["at"] for item in plan["events"]}
    events = {key: cues[key] for key in events}
N = duration * sr
clock = np.arange(N) / sr
step = 60 / tempo / 4
rng = np.random.default_rng(20171211)
tau = 2 * np.pi


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def axis(length):
    return np.arange(round(length * sr)) / sr


def ramp(x):
    return np.sin(np.pi * 0.5 * np.clip(x, 0, 1)) ** 2


def filt(x, freq, mode="bandpass", order=2):
    return signal.sosfilt(signal.butter(order, freq, btype=mode, fs=sr, output="sos"), x, axis=0)


def noise(t, lo, hi):
    x = filt(rng.normal(size=len(t)), [lo, hi])
    return x / np.sqrt(np.mean(x * x))


# Separate returns keep the three musical planes and the action effects editable.
bass, drums, keys, motif, fx = [np.zeros((N, 2)) for _ in range(5)]


def put(bus, at, x, gain, pan=0):
    p = (np.clip(pan, -1, 1) + 1) * np.pi * 0.25
    i = round(at * sr)
    n = min(len(x), N - i)
    if n <= 0 or i < 0:
        raise ValueError(at)
    x = x[:n] * ramp((n - np.arange(n)) / (sr * 0.008))
    bus[i : i + n] += x[:, None] * gain * np.array([np.cos(p), np.sin(p)])


def tine(bus, at, note, vel=0.2, pan=0, life=0.34, hardness=0.65):
    # Pitched ceramic modes plus a soft felt contact.
    t = axis(min(3, life * 6))
    f = hz(note)
    a = tau * f * (t + 0.000044 * (1 - np.exp(-t / 0.006)))
    x = np.sin(a + 0.25 * hardness * np.sin(a * 2.003) * np.exp(-19 * t))
    x += 0.29 * np.sin(2.001 * a + 0.16) * np.exp(-4 * t) + 0.117 * np.sin(
        3.001 * a - 0.2
    ) * np.exp(-7 * t)
    x += hardness * (
        0.34 * np.sin(3.986 * a) * np.exp(-14 * t) + 0.12 * np.sin(6.87 * a) * np.exp(-27 * t)
    )
    x += 0.16 * hardness * noise(t, 580, 3800) * np.exp(-t / 0.005)
    put(bus, at, x * (1 - np.exp(-t / 0.0019)) * np.exp(-t / life), vel, pan)


def cushion(at, notes, length, level, attack=0.11):
    # Breath under the hard-edged notes. Inner voices move slowly in opposite directions.
    t = axis(length + 0.65)
    e = ramp(t / attack) * np.exp(-0.26 * t) * ramp((length + 0.55 - t) / 0.72)
    for j, note in enumerate(notes):
        f = hz(note)
        p = tau * f * t + 0.045 * np.sin(tau * (2.5 + j * 0.31) * t)
        for side in [-1, 1]:
            q = p * (1 + side * 0.00097) + rng.uniform(0, 1.1)
            x = (
                np.sin(q + 0.46 * np.sin(q) * np.exp(-t * 2))
                + 0.165 * np.sin(2 * q + 0.5)
                + 0.063 * np.sin(q * 3)
            )
            put(keys, at, e * x, level * (1 - j * 0.04), side * 0.52 + (j % 3 - 1) * 0.18)


def sub(at, note, length, level):
    t = axis(length + 0.08)
    f = hz(note)
    p = tau * f * (t + 0.00145 * (1 - np.exp(-t / 0.014)))
    e = ramp(t / 0.013) * ramp((length + 0.063 - t) / 0.085) * np.exp(-t * 0.92)
    x = np.sin(p) + 0.31 * np.sin(2 * p) * np.exp(-t * 1.45) + 0.19 * np.sin(3 * p) * np.exp(-3 * t)
    put(bass, at, np.tanh(1.24 * x) * e, level)


duck = np.ones(N)


def kick(at, gain):
    t = axis(0.395)
    p = tau * (51 * t + 1.42 * (1 - np.exp(-t / 0.018)) + 0.33 * (1 - np.exp(-t / 0.0037)))
    x = (
        np.sin(p)
        + 0.21 * np.sin(2 * p) * np.exp(-t * 28)
        + 0.072 * noise(t, 950, 5600) * np.exp(-t / 0.005)
    )
    put(drums, at, np.tanh(x * 1.58) * np.exp(-t / 0.126) * ramp(t / 0.0014), gain * 0.83)
    i = round(at * sr)
    duck[i : i + len(t)] *= 1 - 0.76 * ramp(t / 0.005) * np.exp(-t / 0.102)


def snap(at, level, pan):
    t = axis(0.22)
    taps = sum(
        np.exp(-np.maximum(0, t - u) / 0.01) * ramp((t - u) / 0.0008)
        for u in [0, 0.007, 0.0123, 0.019]
    )
    x = 0.68 * np.sin(tau * (172 * t + 0.59 * (1 - np.exp(-t / 0.012)))) * np.exp(-t / 0.044)
    x += noise(t, 930, 6600) * (0.24 * taps + 0.21 * np.exp(-t / 0.063))
    put(drums, at, x * ramp(t / 0.001), level, pan)
    put(
        drums,
        at + 0.014,
        noise(t, 1600, 4900) * ramp(t / 0.002) * np.exp(-t / 0.041),
        level * 0.26,
        -pan * 2,
    )


def brush(at, level, pan, life):
    t = axis(life * 6)
    x = noise(t, 6200, 13000) + 0.32 * noise(t, 2600, 4400)
    put(drums, at, x * ramp(t / 0.002) * np.exp(-t / life), level, pan)


# Low end and harmony. Each row is a four-beat phrase, bass spelling in sixteenths.
groups = [
    ("flood", 0),
    ("split", 0),
    ("split", 2),
    ("switch", 0),
    ("switch", 2),
    ("network", 0),
    ("network", 2),
    ("selector", 0),
    ("selector", 2),
    ("import", 0),
    ("recovery", 0),
    ("hero", 0),
    ("hero", 2),
    ("brand", 0),
    ("tail", 0),
]
bars = [events[name] + offset for name, offset in groups]
chords = [
    (38, [54, 57, 61, 64]),
    (31, [50, 54, 57, 59]),
    (33, [52, 57, 59, 62]),
    (35, [50, 57, 61, 66]),
    (33, [52, 54, 57, 61]),
    (31, [50, 54, 57, 59]),
    (33, [52, 55, 59, 62]),
    (35, [50, 54, 57, 61]),
    (33, [50, 54, 61, 64]),
    (40, [55, 59, 62, 66]),
    (33, [52, 55, 59, 62]),
    (35, [50, 57, 61, 66]),
    (31, [50, 54, 57, 59]),
    (38, [54, 57, 61, 64]),
    (38, [54, 57, 59, 64]),
]
patterns = [
    [(0, 0, 5), (6, 0, 1.5), (10, 7, 2), (14, 0, 1.5)],
    [(0, 0, 6.5), (7, 12, 1.4), (10, 0, 3), (15, 7, 0.9)],
    [(0, 0, 4.8), (6, 7, 2.1), (9, 0, 5.6)],
    [(0, 0, 5.6), (7, 0, 2), (10, 12, 1.5), (13, 7, 2.1)],
]
for b, (at, (root, notes)) in enumerate(zip(bars, chords)):
    cushion(
        at,
        notes,
        1.97 if b != 14 else 1.1,
        [
            0.038,
            0.038,
            0.033,
            0.039,
            0.037,
            0.039,
            0.034,
            0.038,
            0.031,
            0.026,
            0.024,
            0.043,
            0.043,
            0.046,
            0.033,
        ][b],
        0.36 if b in [9, 10] else 0.115,
    )
    if b == 14:
        continue
    if b in [9, 10, 13]:
        sub(at, root, 0.82 if b != 13 else 1.47, 0.215 if b != 13 else 0.32)
        if b == 13:
            kick(at, 0.46)
        continue
    for s, d, n in patterns[b % 4]:
        sub(at + s * step, root + d, n * step, 0.34 if s == 0 else 0.275)
    for s in (
        [0, 6, 10] if b in [0, 1, 5, 8] else [0, 6, 8, 14] if b in [2, 4, 6] else [0, 4, 7, 10, 12]
    ):
        kick(at + s * step, 0.55 if s == 0 else 0.36 if s in [7, 14] else 0.475)
    for s in [4, 12]:
        snap(at + s * step + 0.009, 0.276 if b != 0 else 0.2, 0.13 if s == 4 else -0.12)
    for s in [2, 6, 10, 14]:
        brush(
            at + s * step + rng.uniform(-0.004, 0.004),
            rng.uniform(0.077, 0.099),
            0.23 if s < 7 else -0.26,
            0.064 if s == 14 and b in [2, 6, 11] else rng.uniform(0.022, 0.037),
        )
    if b in [2, 3, 4, 6, 7, 11, 12]:
        for s in [1, 5, 7, 11, 13, 15]:
            brush(
                at + s * step + 0.012, 0.034 + rng.uniform(0, 0.016), rng.uniform(-0.5, 0.5), 0.014
            )
    if b in [2, 6, 8, 12]:
        snap(at + step * 15 + 0.017, 0.064, -0.43)
    # Split the chord across L and R like two streams under the main phrase.
    if b not in [0, 8]:
        for i, s in enumerate([3, 7, 9, 14] if b % 2 else [2, 5, 11, 13]):
            tine(
                keys,
                at + step * s + 0.012,
                notes[[0, 2, 1, 3][i]] + 12,
                0.079 if b < 11 else 0.105,
                (0.45 if i % 2 else -0.45),
                0.125,
                0.43,
            )

# A descending third forks in two, then answers in reverse at the selector.
# Each figure leaves open space at the head of the next phrase.
melody = [
    [(2, 66), (5, 69), (7, 73), (10, 74), (13, 69)],
    [(0, 78), (3, 76), (6, 73), (8, 74), (12, 69)],
    [(2, 66), (5, 69), (9, 71), (12, 73)],
    [(0, 74), (4, 73), (7, 69), (10, 66), (14, 62)],
    [(2, 64), (6, 66), (9, 69)],
    [(0, 78), (3, 76), (6, 73), (8, 74), (12, 71)],
    [(2, 69), (5, 67), (8, 64), (14, 61)],
    [(0, 62), (3, 66), (6, 69), (8, 73), (12, 74)],
    [(1, 76), (4, 73), (7, 69), (10, 66)],
    [(3, 67), (7, 71), (12, 74)],
    [(6, 69), (9, 71), (12, 73), (14, 76)],
    [(0, 78), (3, 76), (6, 73), (8, 74), (12, 69)],
    [(0, 71), (3, 74), (6, 78), (9, 76), (13, 73)],
    [(0, 74), (6, 69), (10, 66)],
    [(0, 62)],
]
for b, phrase in enumerate(melody):
    for j, (s, note) in enumerate(phrase):
        gain = 0.204 if j == 0 else 0.154 if s in [3, 6, 7] else 0.177
        if b in [9, 10]:
            gain *= 0.78
        if b in [13, 14]:
            gain *= 0.84
        at = bars[b] + s * step + (0.011 if s % 2 else 0)
        life = 0.6 if b >= 13 else 0.33 if j == len(phrase) - 1 else 0.235
        pan = (0.29 if j % 2 else -0.27) * (-1 if b in [7, 8] else 1)
        tine(motif, at, note, gain, pan, life, 0.57)
        if b in [11, 12, 13]:
            tine(motif, at + 0.013, note - 12, gain * 0.54, -pan, life * 0.9, 0.27)


# Physical interaction layer. Rolling grains follow the drop and branch left/right.
def bead(at, note, gain, pan, life=0.065):
    t = axis(0.59)
    p = tau * hz(note) * t
    x = np.sin(p) * np.exp(-t / life) + 0.48 * np.sin(2.77 * p) * np.exp(-2 * t / life)
    x += 0.24 * np.sin(5.03 * p) * np.exp(-4 * t / life) + 0.4 * noise(t, 620, 4600) * np.exp(
        -t / 0.0031
    )
    put(fx, at, x * ramp(t / 0.0006), gain, pan)


def air(at, length, gain, start, end, pan=0):
    t = axis(length)
    r = t / length
    p = tau * (start * t + (end - start) * t * t / (2 * length))
    x = 0.76 * noise(t, 340, 2300) + 0.3 * noise(t, 2600, 7700) + 0.85 * np.sin(p)
    put(fx, at, x * ramp(r / 0.77) * ramp((1 - r) / 0.25), gain, pan)


def run(at, length, count, notes, gain, left, right):
    for i in range(count):
        r = i / (count - 1)
        bead(
            at + r**0.85 * length,
            notes[i % len(notes)] + rng.uniform(-0.23, 0.23),
            gain * (1 - 0.58 * r) * rng.uniform(0.63, 1.1),
            left + (right - left) * r,
            0.034,
        )


air(events["drop"], events["impact"] - events["drop"], 0.026, 890, 265, -0.2)
hit = events["impact"]
bead(hit, 54, 0.34, -0.1, 0.11)
tine(fx, hit, 78, 0.144, 0.14, 0.59, 0.42)
for u, p, v in [
    (0.211, 0.05, 0.153),
    (0.336, 0.13, 0.092),
    (0.41, 0.2, 0.057),
    (0.453, 0.23, 0.036),
]:
    bead(hit + u, 66, v, p)
run(hit + 0.56, 0.68, 9, [69, 74, 81, 78], 0.097, -0.37, 0.56)
air(events["flood"] - 0.51, 0.54, 0.038, 115, 365)
run(events["flood"], 0.62, 14, [62, 66, 69, 73, 74], 0.094, -0.63, 0.42)
for sign in (-1, 1):
    run(
        events["split"] + 0.01 * (sign + 1),
        0.53,
        7,
        [59, 66, 71, 74] if sign < 0 else [62, 69, 74, 78],
        0.099,
        0,
        0.82 * sign,
    )


def switch(at, sgn):
    bead(at - 0.056, 56, 0.151, -0.38 * sgn, 0.023)
    bead(at, 62, 0.225, 0.19 * sgn, 0.046)
    bead(at + 0.018, 74, 0.114, 0.42 * sgn, 0.056)


switch(events["switch"], 1)
air(events["network"] - 0.34, 0.38, 0.033, 484, 177, 0.23)
run(events["network"], 0.58, 10, [78, 74, 71, 69, 66], 0.101, 0.72, -0.68)
switch(events["selector"], -1)
run(events["selector"] + 0.14, 0.34, 5, [62, 66, 69], 0.087, -0.58, 0.32)
switch(events["import"], 1)
run(events["import"] + 0.13, 0.44, 6, [67, 71, 74, 78], 0.073, -0.38, 0.55)

# Repeated fragments briefly choke, then open into the complete figure.
recovery = events["recovery"]
for u, vol in [(-0.375, 0.095), (-0.1875, 0.113), (-0.094, 0.123), (-0.047, 0.087)]:
    bead(recovery + u, 71, vol, -0.1, 0.019)
bead(recovery, 57, 0.24, 0, 0.093)
run(recovery + 0.042, 0.47, 11, [64, 67, 71, 74, 76], 0.099, -0.68, 0.62)
for j in range(6):
    brush(recovery + 0.75 + j * 0.1875, 0.026 + j * 0.005, 0.33 * (-1) ** j, 0.021 + j * 0.004)
air(events["hero"] - 0.72, 0.735, 0.04, 103, 453)
run(events["hero"], 0.61, 13, [62, 66, 69, 73, 74, 78], 0.096, 0.67, -0.61)
bead(events["brand"], 50, 0.21, 0, 0.17)
tine(fx, events["brand"], 78, 0.125, 0.22, 0.71, 0.27)
bead(events["tail"], 62, 0.13, -0.08, 0.12)


# The short room belongs to the channels. Musical notes bloom farther from camera.
def room(bus, seconds, late, early):
    t = axis(seconds)
    out = np.zeros_like(bus)
    for i in (0, 1):
        ir = noise(t, 230, 5100) * ramp((t - 0.024) / 0.038) * np.exp(-6.75 * t / seconds)
        ir *= late / np.linalg.norm(ir)
        for d, g in zip([0.011, 0.023, 0.077, 0.099, 0.094], [0.88, 0.57, 0.39, 0.31, 0.24]):
            ir[round(sr * (d + rng.uniform(0, 0.006)))] += g * early
        out[:, i] = signal.oaconvolve(bus[:, i] * 0.69 + bus[:, 1 - i] * 0.31, ir)[:N]
    return bus + out


for delay, amt in [(0.375, 0.17), (0.75, 0.084)]:
    n = round(delay * sr)
    motif[n:] += filt(motif[:-n, ::-1], [340, 3100]) * amt
fx = room(fx, 1.18, 0.23, 0.19)
keys = room(keys, 2, 0.32, 0.12)
motif = room(motif, 1.71, 0.29, 0.15)
drums = room(drums, 0.52, 0.087, 0.048)
music = (
    bass * 0.85 * duck[:, None]
    + keys * (0.58 + 0.42 * duck[:, None])
    + motif * (0.84 + 0.16 * duck[:, None])
    + drums
)
edge = (ramp(clock / 0.02) * ramp((duration - clock) / 0.68))[:, None]
music = filt(music, 27, "highpass") * edge
fx = filt(fx, 62, "highpass") * edge * 1.18
if args.stems:
    for tag, a in [("music", music), ("foley", fx)]:
        sf.write(args.out.with_suffix("." + tag + ".wav"), a, sr, subtype="FLOAT")
# Stereo-linked lookahead peak control keeps the contacts intact between kicks.
mix = (music + fx) * 1.32
peak = ndimage.maximum_filter1d(np.max(np.abs(mix), axis=1), size=1920)
g = np.minimum(1, 0.77 / np.maximum(peak, 1e-6))
g = ndimage.uniform_filter1d(g, size=1400)
master = mix * g[:, None]
assert np.isfinite(master).all() and np.max(np.abs(master)) < 0.88
sf.write(args.out, master, sr, subtype="PCM_24")
print(f"{args.out}  {duration}s  {sr} Hz  stereo  peak {20*np.log10(abs(master).max()):.2f} dBFS")
