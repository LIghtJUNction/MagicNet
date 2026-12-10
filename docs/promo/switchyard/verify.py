"""Decode the master and check every presentation frame and sound channel."""

from pathlib import Path
import json
import subprocess as sp
import cv2
import numpy as np

cv2.setNumThreads(1)
file = "magicnet-switchyard.mp4"
plan = json.loads(Path("plan.json").read_text())
fps = plan["video"]["fps"]
expected = int(fps * plan["video"]["duration"])
data = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", file]))
v, a, *subs = data["streams"]
assert (v["codec_name"], v["pix_fmt"], v["width"], v["height"], v["avg_frame_rate"]) == (
    "h264",
    "yuv420p",
    1920,
    1080,
    "30/1",
)
assert a["codec_name"] == "aac" and a["channels"] == 2 and int(a["sample_rate"]) == 48000
assert all(abs(float(stream["duration"]) - 32) < 0.025 for stream in [v, a])
assert [s["tags"]["language"] for s in subs] == ["eng", "rus", "zho"]
for s in subs:
    assert s["disposition"]["default"] == 0
    txt = sp.check_output(
        ["ffmpeg", "-v", "error", "-i", file, "-map", f"0:{s['index']}", "-f", "srt", "-"]
    ).decode()
    assert txt.count("-->") == 9
cap = cv2.VideoCapture(file)
previous = None
scores = []
while True:
    ok, bgr = cap.read()
    if not ok:
        break
    frame = cv2.resize(bgr, (384, 216), interpolation=cv2.INTER_AREA)
    assert frame.std() > 12, "empty picture"
    if previous is not None:
        scores.append(cv2.absdiff(frame, previous).mean())
    previous = frame
assert len(scores) + 1 == expected
cut = [int(shot["start"] * fps) for shot in plan["shots"][1:]]
assert not any(s == 0 for s in scores)
print(f"{expected} frames, {len(subs)} subtitle tracks, {len(cut)} planned cuts")
print(
    "Smallest / median adjacent frame differences",
    round(min(scores), 3),
    round(np.median(scores), 3),
)
print(
    "Largest changes outside cuts",
    sorted([(round(v, 3), i + 1) for i, v in enumerate(scores) if i + 1 not in cut], reverse=True)[
        :6
    ],
)
pcm = np.frombuffer(
    sp.check_output(["ffmpeg", "-v", "error", "-i", file, "-map", "0:a", "-f", "f32le", "-"]),
    dtype="<f4",
).reshape((-1, 2))
assert np.isfinite(pcm).all() and np.abs(pcm).max() < 1
print(
    "Audio samples per channel",
    len(pcm),
    "sample peak (dBFS)",
    round(20 * np.log10(abs(pcm).max()), 2),
)
