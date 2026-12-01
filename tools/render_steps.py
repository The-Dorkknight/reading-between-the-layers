#!/usr/bin/env python3
# Required Notice: Copyright Matthew Armstrong (https://github.com/The-Dorkknight)
# Licensed under the PolyForm Noncommercial License 1.0.0. No warranty.
"""Render STEP files made by Unslice side by side, same view, same slice of height (needs the Twoo STEP CAD
Toolbox and Unslice beside it for the STEP reader and mesher).
    python3 tools/render_steps.py OUT.png ZLO ZHI ELEV AZIM "title=file.step" ..."""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

sys.path[:0] = [os.environ.get("TOOLBOX", "/home/claude/src"), os.environ.get("UNSLICE", "/home/claude/unslice/plugins")]
from tostep.plugins.mesh2step import classic as core   # noqa: E402
from unslice import slabstep                          # noqa: E402

out, zlo, zhi, elev, azim = sys.argv[1], *map(float, sys.argv[2:6])
items = [a.split("=", 1) for a in sys.argv[6:]]
fig = plt.figure(figsize=(4.2 * len(items), 5.2))
light = np.array([0.35, -1.0, 0.55]); light /= np.linalg.norm(light)
span = None
for k, (title, path) in enumerate(items):
    v, f = slabstep.tessellate(core.read_step(path), 0.004)
    tri = v[f]
    c = tri.mean(1)
    tri = tri[(c[:, 2] > zlo) & (c[:, 2] < zhi)]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    shade = np.clip(n @ light, 0, 1) ** 0.8
    ax = fig.add_subplot(1, len(items), k + 1, projection="3d")
    ax.add_collection3d(Poly3DCollection(tri, facecolors=plt.cm.Blues(0.35 + 0.6 * shade), edgecolor="none"))
    lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
    m = (lo + hi) / 2
    r = span or (hi - lo).max() / 2
    span = r
    ax.set_xlim(m[0] - r, m[0] + r); ax.set_ylim(m[1] - r, m[1] + r); ax.set_zlim(m[2] - r, m[2] + r)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title, fontsize=15, fontweight="bold", color="#22223B")
plt.subplots_adjust(left=0, right=1, top=0.93, bottom=0, wspace=0)
plt.savefig(out, dpi=110, bbox_inches="tight", facecolor="white")
print("wrote", out)
