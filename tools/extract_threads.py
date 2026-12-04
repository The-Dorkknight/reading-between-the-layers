#!/usr/bin/env python3
# Required Notice: Copyright Matthew Armstrong (https://github.com/The-Dorkknight)
# Licensed under the PolyForm Noncommercial License 1.0.0. No warranty.
"""The numbers behind the thread figure: Unslice's thread detector run on a sliced file of a threaded part
(the generated M8 x 1.25 bolt from Unslice's tools/fake_slicer.py), written to data/thread_test.json.
    python3 tools/extract_threads.py BOLT.gcode UNSLICE_PLUGINS_FOLDER TOOLBOX_FOLDER"""
import json, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, plugins, toolbox = sys.argv[1:4]
sys.path[:0] = [toolbox, plugins]
import unslice                                       # noqa: E402
from unslice import rebuild, slabs, threads          # noqa: E402

prep = rebuild.prepare(src, unslice._opts({}), log=lambda s: None, progress=lambda f: None)
L = list(prep.layers)
G = [slabs.layer_geometry(l) for l in L]
t = threads.detect(L, G)[0]
cen = np.array(t["centre"])
idx = t["layers"]
prof = [threads._profile(G[i].exterior, cen).tolist() for i in idx[10:14]]
P = np.array([threads._profile(G[i].exterior, cen) for i in idx])
d = [threads._shift(a, b, t["starts"])[0] for a, b in zip(P[:-1], P[1:])]
zs = [float(L[i].z - L[i].h / 2) for i in idx]
out = {"name": threads.short_name(t), "major": t["major"], "minor": t["minor"], "pitch": t["pitch"],
       "deg_per_layer": t["deg_per_layer"], "drift_mm": t["drift_mm"], "leftover_mm": t["leftover_mm"],
       "profiles_z": zs[10:14], "profiles": prof, "z": zs, "angle_deg": np.degrees(np.concatenate([[0], np.cumsum(d)])).tolist()}
json.dump(out, open(os.path.join(ROOT, "data", "thread_test.json"), "w"), separators=(",", ":"))
print("data/thread_test.json:", out["name"], "%.1f deg/layer" % out["deg_per_layer"])
