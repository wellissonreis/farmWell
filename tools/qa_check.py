#!/usr/bin/env python3
"""QA worker: technical checks on processed sprites. Usage: qa_check.py FILE [--frame N]"""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pixelize import load_palette

pal = {tuple(int(v) for v in c) for c in load_palette()}
frame = int(sys.argv[sys.argv.index("--frame") + 1]) if "--frame" in sys.argv else None
for f in [a for a in sys.argv[1:] if a.endswith(".png") and "_x8" not in a]:
    a = np.asarray(Image.open(f).convert("RGBA"))
    alpha = set(np.unique(a[..., 3]).tolist())
    cols = {tuple(c) for c in a[a[..., 3] > 0][:, :3].tolist()}
    issues = []
    if not alpha <= {0, 255}: issues.append(f"semi-transparent alpha {sorted(alpha)[:5]}")
    off = cols - pal
    if off: issues.append(f"{len(off)} off-palette colors")
    if frame and (a.shape[0] % frame or a.shape[1] % frame): issues.append(f"size {a.shape[1]}x{a.shape[0]} not multiple of {frame}")
    print(f"{'PASS' if not issues else 'FAIL'} {f} {a.shape[1]}x{a.shape[0]} colors={len(cols)} " + "; ".join(issues))
