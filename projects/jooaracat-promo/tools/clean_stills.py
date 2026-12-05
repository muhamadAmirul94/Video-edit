#!/usr/bin/env python3
"""Make clean stills of the static website sections without the iOS AssistiveTouch button.

The button sits at a fixed screen spot while the page scrolls, so the pixels it hides are
visible, unobstructed, in another frame of the same recording. For each still we find the
vertical scroll offset between the target frame and a donor frame, then copy the real page
pixels from the donor over the button area. Nothing is painted or invented.

    python3 tools/clean_stills.py <original.mov> <out_dir>
"""
import subprocess
import sys

import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
BX0, BX1, BY0, BY1 = 0, 214, 236, 420          # button box (+margin), source px

# name, target time, donor time
STILLS = [  # name, target time, donor search window (the best valid match wins)
    ("hero", 0.30, (0.0, 3.0)),
    ("brand", 13.40, (11.6, 16.2)),
    ("grid", 19.60, (16.0, 21.0)),
    ("guide", 21.60, (20.4, 23.4)),
]


def frame(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", SRC, "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(2068, 1634, 3).copy()


def offset(a, b):
    """dy such that a[y] == b[y + dy] (page scrolled between frames)."""
    ga, gb = a.mean(2), b.mean(2)
    cols = slice(400, 1600)
    ref = ga[700:1300, cols]
    best = (1e9, 0)
    for dy in range(-700, 701, 2):
        if 700 + dy < 0 or 1300 + dy > 2068:
            continue
        d = np.abs(ref - gb[700 + dy:1300 + dy, cols]).mean()
        best = min(best, (d, dy))
    d0, dy0 = best
    for dy in range(dy0 - 2, dy0 + 3):                       # refine to 1 px
        if 700 + dy < 0 or 1300 + dy > 2068:
            continue
        d = np.abs(ref - gb[700 + dy:1300 + dy, cols]).mean()
        best = min(best, (d, dy))
    return best[1], best[0]


for name, ta, (w0, w1) in STILLS:
    a = frame(ta)
    best = None
    t = w0
    while t <= w1 + 1e-6:
        if abs(t - ta) > 0.15:
            b = frame(round(t, 2))
            dy, err = offset(a, b)
            y0, y1 = BY0 + dy, BY1 + dy
            if 0 <= y0 and y1 <= 2068 and abs(dy) > (BY1 - BY0) and err < 3.0:
                if best is None or err < best[0]:
                    best = (err, dy, round(t, 2), b)
        t += 0.1
    ok = best is not None
    if ok:
        err, dy, tb, b = best
        y0, y1 = BY0 + dy, BY1 + dy
        patch = b[y0:y1, BX0:BX1]
        # feather the patch edge 6 px so the seam is invisible
        mask = np.ones((BY1 - BY0, BX1 - BX0), np.float32)
        f = 6
        for i in range(f):
            w = (i + 1) / (f + 1)
            mask[i, :] = np.minimum(mask[i, :], w); mask[-1 - i, :] = np.minimum(mask[-1 - i, :], w)
            mask[:, -1 - i] = np.minimum(mask[:, -1 - i], w)
        region = a[BY0:BY1, BX0:BX1].astype(np.float32)
        a[BY0:BY1, BX0:BX1] = (region * (1 - mask[..., None]) + patch * mask[..., None]).astype(np.uint8)
    Image.fromarray(a).save(f"{OUT}/{name}.png")
    print(f"{name}: " + (f"donor {tb}s offset dy={dy} match_err={err:.2f}" if ok else "no clean donor found (left as is)"))
