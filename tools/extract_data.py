#!/usr/bin/env python3
# Required Notice: Copyright Matthew Armstrong (https://github.com/The-Dorkknight)
# Licensed under the PolyForm Noncommercial License 1.0.0. No warranty.
"""Pull the numbers behind the figures out of a sliced file, with Unslice's own code, into data/*.json.
    python3 tools/extract_data.py OVERHANG.gcode UNSLICE_PLUGINS_FOLDER TOOLBOX_FOLDER
The G-code itself is not in this repository (it is the author's own print); the JSON it produced is."""
import json, os, re, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, plugins, toolbox = sys.argv[1:4]
sys.path[:0] = [toolbox, plugins]
import unslice                                       # noqa: E402
from unslice import rebuild, slabs, compensation, recognise   # noqa: E402
from shapely.geometry import Point, Polygon          # noqa: E402
from scipy.interpolate import UnivariateSpline       # noqa: E402

out = {}
# 1. one layer of the file, move by move, by what the slicer called it
lay, cur, typ, x, y, keep = {}, None, None, None, None, 6
for line in open(src, encoding="utf-8", errors="replace"):
    if line.startswith(";LAYER:"):
        cur = int(line[7:])
    elif line.startswith(";TYPE:"):
        typ = line[6:].strip()
    elif line.startswith(("G0", "G1")) and cur == keep:
        m = dict((k, float(v)) for k, v in re.findall(r"([XYE])([-\d.]+)", line))
        nx, ny = m.get("X", x), m.get("Y", y)
        if "E" in m and x is not None and (nx, ny) != (x, y):
            lay.setdefault(typ, []).append([x, y, nx, ny])
        x, y = nx, ny
    elif cur is not None and cur > keep:
        break
out["layer"] = {"index": keep, "moves": lay}

# 2. the layers as Unslice reads them
opts = unslice._opts({"recenter": True})
prep = rebuild.prepare(src, opts, log=lambda s: None, progress=lambda f: None)
comp, _ = compensation.offsets(prep.rep.settings)
L, G = [], []
for i, l in enumerate(prep.layers):
    g = slabs.layer_geometry(l)
    if g is None:
        continue
    if comp:
        g = compensation.undo(g, *comp(i == 0))
    L.append(l)
    G.append(g)
gl = slabs.layer_geometry(prep.layers[keep])
out["layer"]["outline"] = [list(map(list, p.exterior.coords)) for p in getattr(gl, "geoms", [gl])]

# 3. how far the outline moves from one layer to the next (by height)
drift = []
for i in range(1, len(G) - 1):
    g, gn = G[i], G[i + 1]
    if g.area < 1:
        continue
    rings = [g.exterior] if g.geom_type == "Polygon" else [p.exterior for p in g.geoms]
    pts = [r.interpolate(k / 200, normalized=True) for r in rings for k in range(200)]
    d = np.array([gn.boundary.distance(p) for p in pts])
    drift.append([float(L[i].z), float(np.median(d)), float(np.percentile(d, 90))])
out["drift"] = drift

# 4. one corner of the arm followed up through the layers, and the smooth curve fitted through it
Z, C = [], []
for l, g in zip(L, G):
    if not (2.2 <= l.z <= 29.6):
        continue
    c = slabs.fill_engraving(g, 1.2)[0]
    xy = np.asarray(c.exterior.coords)[:-1]
    if len(xy) != 4:
        continue
    k = int(np.argmin(xy.sum(1)))
    Z.append(l.z - l.h / 2)
    C.append(np.roll(xy, -k, 0))
Z, C = np.array(Z), np.array(C)
col = C[:, 0, 1]
sp = UnivariateSpline(Z, col, k=3, s=len(Z) * 0.04 ** 2)
h = float(L[5].h)
out["column"] = {"z_mid": Z.tolist(), "y": col.tolist(), "h": h,
                 "fit_z": np.linspace(Z[0] - h / 2, Z[-1] + h / 2, 300).tolist()}
out["column"]["fit_y"] = sp(np.array(out["column"]["fit_z"])).tolist()
out["column"]["resid_rms"] = float(np.sqrt(np.mean((col - sp(Z)) ** 2)))

# 5. what each printed layer lacks below the fitted surface: depth of every notch
deps = []
fits = [[UnivariateSpline(Z, C[:, ci, ax], k=3, s=len(Z) * 0.04 ** 2) for ax in range(2)] for ci in range(4)]
for l, g in zip(L, G):
    zm = l.z - l.h / 2
    if not (Z[0] <= zm <= Z[-1]):
        continue
    R = Polygon([(float(fits[c][0](zm)), float(fits[c][1](zm))) for c in range(4)])
    n = R.difference(g)
    for q in getattr(n, "geoms", [n]):
        if q.is_empty or q.geom_type != "Polygon" or q.area < 0.02:
            continue
        mouth = q.exterior.intersection(R.exterior.buffer(0.01))
        edge = mouth if not mouth.is_empty else R.exterior
        deps.append(max(edge.distance(Point(c)) for c in q.exterior.coords))
out["notch_depths"] = deps

json.dump(out, open(os.path.join(ROOT, "data", "overhang_test.json"), "w"), separators=(",", ":"))
print("data/overhang_test.json:", len(drift), "layers of drift,", len(Z), "column samples,", len(deps), "notches")
