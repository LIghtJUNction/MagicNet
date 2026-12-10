from ctypes import CDLL, c_void_p, c_int, c_double
import json
from multiprocessing import Pool
import os
from pathlib import Path
import sys
import time

import cv2
import numpy as np

engine = CDLL("./studio.so")
engine.draw.restype = None
engine.draw.argtypes = [c_void_p, c_int, c_int, c_double, c_int, c_void_p]


def draw(t, w=960, q=0):
    h = w * 9 // 16
    a = np.empty((h, w, 3), np.uint8)
    m = np.zeros((16, 2), np.float32)
    engine.draw(a.ctypes.data, w, h, t, q, m.ctypes.data)
    return a, m


plan = json.loads(Path("plan.json").read_text())
fps = plan["video"]["fps"]
ev = {e["id"]: e["at"] for e in plan["events"]}
cv2.setNumThreads(1)


def studio_time(t):
    keys = [
        "drop",
        "impact",
        "flood",
        "split",
        "switch",
        "network",
        "selector",
        "import",
        "recovery",
        "hero",
        "brand",
        "tail",
    ]
    return float(
        np.interp(
            t,
            [ev[key] for key in keys] + [plan["video"]["duration"]],
            [0, 0.55, 2, 4, 8, 12, 16, 20, 22, 24, 28, 30, 32],
        )
    )


def frame(job):
    i, w, q, out = job
    path = Path(out) / ("%04d.png" % i)
    if path.exists() and path.with_suffix(".npy").exists():
        return
    t = studio_time(i / fps)
    a, m = draw(t, w, q)
    if q:
        a = cv2.resize(a, (1920, 1080), interpolation=cv2.INTER_AREA)
    np.save(str(path.with_suffix(".npy")), m)
    tmp = str(path) + ".tmp.png"
    assert cv2.imwrite(tmp, a[:, :, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1])
    os.replace(tmp, path)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("draft", "final"):
        raise SystemExit("usage: python render.py draft|final [frame ...]")
    mode = sys.argv[1]
    out = "frames" if mode == "final" else "draft"
    Path(out).mkdir(exist_ok=True)
    t = time.time()
    q = int(mode == "final")
    w = int(os.environ.get("STUDIO_WIDTH", 2880 if q else 768))
    seq = [int(x) for x in sys.argv[2:]] or list(
        range(0, fps * plan["video"]["duration"], 1 if q else 6)
    )
    with Pool(int(os.environ.get("STUDIO_WORKERS", 6))) as pool:
        for j, _ in enumerate(pool.imap_unordered(frame, [(i, w, q, out) for i in seq])):
            if j % 20 == 0 or j == len(seq) - 1:
                print(j + 1, round(time.time() - t, 1), flush=True)
