#!/usr/bin/env python3
# Required Notice: Copyright Matthew Armstrong (https://github.com/The-Dorkknight)
# Licensed under the PolyForm Noncommercial License 1.0.0. No warranty.
"""Draw the paper's figures from data/overhang_test.json (made by tools/extract_data.py) and the numbers measured
with Unslice 0.2.6-0.2.7 (written into this file, each with where it came from).
    python3 tools/make_figures.py paper/figures"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon as MPoly

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "paper", "figures")
D = json.load(open(os.path.join(ROOT, "data", "overhang_test.json")))
INK, CORAL, TEAL, SUN, SKY, VIOLET, LIME, PALE, MUTED = ("#22223B", "#FF6B6B", "#12B5A6", "#FFC23C", "#4D96FF",
                                                        "#9B5DE5", "#5BC46A", "#F4F6FB", "#5c6178")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": "#c9cfdd", "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "axes.titlesize": 13, "axes.titlecolor": INK})


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=130, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  ", name)


def fig_layer():
    """One layer of the real file: every move by what the slicer called it, and the outline Unslice draws from it."""
    lay = D["layer"]
    colours = {"WALL-OUTER": CORAL, "WALL-INNER": SKY, "SKIN": SUN, "FILL": LIME, "SKIRT": MUTED, "SUPPORT": VIOLET}
    names = {"WALL-OUTER": "outer wall (the surface)", "WALL-INNER": "inner walls", "SKIN": "skin", "FILL": "infill"}
    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    for typ, segs in lay["moves"].items():
        for x0, y0, x1, y1 in segs:
            ax.plot([x0, x1], [y0, y1], color=colours.get(typ, MUTED), lw=1.6 if typ == "WALL-OUTER" else 1.0,
                    solid_capstyle="round")
        ax.plot([], [], color=colours.get(typ, MUTED), lw=3, label=names.get(typ, typ.lower()))
    for ring in lay["outline"]:
        r = np.array(ring)
        ax.plot(r[:, 0], r[:, 1], color=INK, lw=1.2, ls=(0, (4, 2)))
    ax.plot([], [], color=INK, lw=1.2, ls=(0, (4, 2)), label="outline Unslice draws (outer wall + half a line width)")
    ax.set_aspect("equal")
    ax.set_xlabel("X (mm, on the bed)")
    ax.set_ylabel("Y (mm)")
    ax.set_title("Layer %d of the overhang test, as the printer was told to draw it" % lay["index"])
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=False, fontsize=9.5)
    save(fig, "fig-layer.png")


def fig_samples():
    """The core idea: each layer is a sample at mid-height; the stairs are only how the samples get drawn."""
    c = D["column"]
    z, y, h = np.array(c["z_mid"]), np.array(c["y"]), c["h"]
    fz, fy = np.array(c["fit_z"]), np.array(c["fit_y"])
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.4), gridspec_kw={"width_ratios": [1.15, 1]})
    ax = axs[0]
    sel = (z > 15.0) & (z < 16.6)
    zs, ys = z[sel], y[sel]
    sx, sz = [], []
    for zz, yy in zip(zs, ys):                       # the staircase a stack of prisms makes: flat tops, vertical walls
        sx += [yy, yy]
        sz += [zz - h / 2, zz + h / 2]
    ax.fill_betweenx(sz, np.min(ys) - 1, sx, color=SKY, alpha=0.22, lw=0)
    ax.plot(sx, sz, color=SKY, lw=2.2, label="how a stacked-prism STEP draws it")
    s2 = (fz > 14.9) & (fz < 16.7)
    ax.plot(fy[s2], fz[s2], color=CORAL, lw=2.4, label="smooth curve fitted through the samples")
    ax.plot(ys, zs, "o", color=INK, ms=5, label="printed outline, middle of each layer", zorder=5)
    ax.set_xlim(ys.min() - 0.12, ys.max() + 0.12)
    ax.set_ylim(zs.min() - 0.15, zs.max() + 0.15)
    ax.set_xlabel("one corner of the arm, sideways (mm)")
    ax.set_ylabel("height (mm)")
    ax.set_title("A sample per layer, not a stair")
    ax.legend(loc="upper left", fontsize=8.8, frameon=True, facecolor="white", edgecolor="#dde2ee")
    ax = axs[1]
    res = y - np.interp(z, fz, fy)
    ax.axhspan(-0.04, 0.04, color=TEAL, alpha=0.12, lw=0)
    ax.plot(z, res, color=VIOLET, lw=1.2)
    ax.plot(z, res, "o", color=VIOLET, ms=2.5)
    ax.axhline(0, color=INK, lw=0.8)
    ax.set_xlabel("height (mm)")
    ax.set_ylabel("sample minus fitted curve (mm)")
    ax.set_title("What is left over: %.3f mm rms" % c["resid_rms"])
    ax.set_ylim(-0.3, 0.3)
    save(fig, "fig-samples.png")


def fig_drift():
    d = np.array(D["drift"])
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.axhspan(0.45, 0.65, color=CORAL, alpha=0.13, lw=0)
    ax.text(1, 0.6, "an engraving edge: about 0.55 mm in one layer", color=CORAL, fontsize=10, va="center")
    ax.plot(d[:, 0], d[:, 1], color=SKY, lw=2, label="typical point on the outline (median)")
    ax.plot(d[:, 0], d[:, 2], color=VIOLET, lw=1, alpha=0.8, label="the busiest 10 % of the outline")
    ax.set_xlabel("height (mm)")
    ax.set_ylabel("outline movement to the next layer (mm)")
    ax.set_title("The slope moves the outline more every layer as the arm leans over")
    ax.set_ylim(0, 0.9)
    ax.set_xlim(0, 49)
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)
    save(fig, "fig-drift.png")


def fig_depths():
    d = np.array(D["notch_depths"])
    fig, ax = plt.subplots(figsize=(9, 3.8))
    bins = np.arange(0, 1.05, 0.05)
    n, b, patches = ax.hist(d, bins=bins, color=SKY, edgecolor="white")
    for p, left in zip(patches, b[:-1]):
        if left < 0.1:
            p.set_facecolor(MUTED)
        elif left >= 0.3:
            p.set_facecolor(CORAL)
    ax.axvspan(0.1, 0.4, color=SUN, alpha=0.18, lw=0)
    ax.axvline(0.3, color=INK, lw=1.4, ls="--")
    ax.text(0.305, n.max() * 0.92, "cut-off 0.3 mm", fontsize=10, color=INK)
    ax.text(0.12, n.max() * 0.55, "almost nothing\nin between", fontsize=10, color="#8a6200")
    ax.text(0.065, n.max() * 0.8, "fit noise", fontsize=10, color=MUTED)
    ax.text(0.5, n.max() * 0.75, "the engraved numerals", fontsize=10, color=CORAL, fontweight="bold")
    ax.set_xlabel("how deep a notch goes below the fitted surface (mm)")
    ax.set_ylabel("notches (pieces of a layer)")
    ax.set_title("Steps and engraving sort themselves, once the surface is fitted")
    save(fig, "fig-depths.png")


def fig_bands():
    """Why the numerals are cut as bands: a flat-floored cut on a curved face."""
    R, depth, half = 11.0, 0.55, 3.0
    th = np.linspace(-half / R, half / R, 200)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
    for ax, bands, title in ((axs[0], 1, "One plane for the whole numeral"), (axs[1], 4, "1.5 mm bands, a plane each")):
        sx, sy = R * np.sin(th), R * np.cos(th) - R
        ax.fill_between(sx, sy, sy - 2.2, color=PALE, lw=0)
        ax.plot(sx, sy, color=INK, lw=2, label="face")
        ax.plot(sx, sy - depth * np.cos(0), color=TEAL, lw=1.6, ls="--", label="printed floor (follows the face)")
        worst = 0
        edges = np.linspace(-half, half, bands + 1)
        for a, b in zip(edges, edges[1:]):
            ta, tb = a / R, b / R
            pa = np.array([R * np.sin(ta), R * np.cos(ta) - R])
            pb = np.array([R * np.sin(tb), R * np.cos(tb) - R])
            mid = (pa + pb) / 2
            nrm = mid - np.array([0, -R])
            nrm /= np.linalg.norm(nrm)
            # the plane through the band's mouths, its floor `depth` below it along the normal
            fa, fb = pa - nrm * depth, pb - nrm * depth
            ax.add_patch(MPoly([pa + nrm * 0.25, pb + nrm * 0.25, fb, fa], closed=True, color=CORAL, alpha=0.28, lw=0))
            ax.plot([fa[0], fb[0]], [fa[1], fb[1]], color=CORAL, lw=2)
            for t in np.linspace(ta, tb, 30):
                s = np.array([R * np.sin(t), R * np.cos(t) - R])
                fl = fa + (fb - fa) * ((t - ta) / (tb - ta))
                worst = max(worst, abs(np.linalg.norm(s - np.array([0, -R])) - depth - np.linalg.norm(fl - np.array([0, -R]))))
        ax.plot([], [], color=CORAL, lw=2, label="floor of the cut")
        ax.set_title(title)
        ax.text(0, -1.95, "floor up to %.2f mm off the printed one" % worst, ha="center", color=CORAL, fontsize=10.5,
                fontweight="bold")
        ax.set_aspect("equal")
        ax.set_xlabel("along the face (mm)")
        ax.set_xlim(-3.4, 3.4)
    axs[0].set_ylabel("into the part (mm)")
    h_, l_ = axs[0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="lower center", ncol=3, frameon=False, fontsize=9.5, bbox_to_anchor=(0.5, -0.08))
    save(fig, "fig-bands.png")


def fig_pipeline():
    steps = [("Read", "G-code, .gcode.3mf,\n.ufp, .bgcode;\nlabels, widths,\nheights", SKY),
             ("Outline", "outer wall +\nhalf a line width;\nslicer's size\ncompensation undone", TEAL),
             ("Plan", "same outline: slab\nchanging: loft\nengraving: keep,\nfill or recognise", VIOLET),
             ("Fit", "recognise: carriers\nfollowed up the layers,\nsplines, real steps\nsplit the run", CORAL),
             ("Build", "OpenCASCADE in its\nown process: extrude,\nloft, fuse, cut the\nfeatures back in", SUN),
             ("Check", "every printed layer,\nvolume both ways,\nvalid solid; else\nthe safe route", LIME)]
    fig, ax = plt.subplots(figsize=(11, 2.9))
    ax.set_xlim(0, len(steps) * 1.8)
    ax.set_ylim(0, 2.2)
    ax.axis("off")
    for k, (t, body, col) in enumerate(steps):
        x = k * 1.8 + 0.08
        ax.add_patch(FancyBboxPatch((x, 0.1), 1.5, 1.9, boxstyle="round,pad=0.02,rounding_size=0.12", color=col, alpha=0.18,
                                    lw=0))
        ax.add_patch(FancyBboxPatch((x, 1.55), 1.5, 0.45, boxstyle="round,pad=0.02,rounding_size=0.12", color=col, lw=0))
        ax.text(x + 0.75, 1.77, t, ha="center", va="center", fontsize=13, fontweight="bold", color="white")
        ax.text(x + 0.75, 0.82, body, ha="center", va="center", fontsize=8.4, color=INK, linespacing=1.35)
        if k < len(steps) - 1:
            ax.annotate("", xy=(x + 1.78, 1.05), xytext=(x + 1.6, 1.05),
                        arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4))
    save(fig, "fig-pipeline.png")


def fig_results():
    """Measured on the overhang test (Unslice 0.2.6-0.2.7, 2-core cloud Linux; the surface route from the author's
    own screenshot, toolbox 0.11.6)."""
    modes = ["surface route\n(faceted)", "keep\n(stepped)", "fill\n(smooth, no\nnumerals)", "recognise\n(smooth,\nnumerals kept)"]
    secs = [264, 70, 40, 128]
    faces = [None, 5721, 1002, 3793]                 # the surface route left 73,593 facet triangles, not faces
    mb = [None, 21.5, 13.1, 16.9]
    cols = [MUTED, SKY, TEAL, CORAL]
    fig, axs = plt.subplots(1, 3, figsize=(11.5, 4.1))
    for ax, vals, title, fmt in ((axs[0], secs, "Time to a STEP (s)", "%d"), (axs[1], faces, "Faces in the STEP", "{:,}"),
                                 (axs[2], mb, "STEP file size (MB)", "%.1f")):
        xs = np.arange(len(modes))
        v = [x if x is not None else 0 for x in vals]
        ax.bar(xs, v, color=cols, width=0.68)
        for x, val in zip(xs, vals):
            lab = "not\nmeasured" if val is None else (fmt.format(val) if "{" in fmt else fmt % val)
            if val is None and title.startswith("Faces"):
                lab = "73,593\ntriangles"
            ax.text(x, (val or 0) + 0.03 * max(v), lab, ha="center", va="bottom", fontsize=9, color=INK)
        ax.set_xticks(xs)
        ax.set_xticklabels(modes, fontsize=8.2)
        ax.set_title(title)
        ax.set_ylim(0, max(v) * 1.25)
    save(fig, "fig-results.png")


def fig_threads():
    """Thread detection on the generated M8 x 1.25 bolt: the profile turns, steadily."""
    T = json.load(open(os.path.join(ROOT, "data", "thread_test.json")))
    fig = plt.figure(figsize=(10.5, 4.3))
    ax = fig.add_subplot(1, 2, 1, projection="polar")
    th = np.linspace(-np.pi, np.pi, len(T["profiles"][0]), endpoint=False)
    for k, (z, r) in enumerate(zip(T["profiles_z"], T["profiles"])):
        rr = np.array(r)
        ax.plot(np.append(th, th[0]), np.append(rr, rr[0]), color=[SKY, TEAL, VIOLET, CORAL][k], lw=2,
                label="Z %.1f mm" % z)
        k_max = int(np.argmax(rr))
        ax.plot([th[k_max]], [rr[k_max]], "o", color=[SKY, TEAL, VIOLET, CORAL][k], ms=7)
    ax.set_rlim(2.9, 4.15)
    ax.set_rticks([3.23, 4.0])
    ax.set_yticklabels(["root", "crest"], fontsize=8, color=MUTED)
    ax.set_xticklabels([])
    ax.set_title("Four layers of an M8 bolt, seen from above:\nthe crest (dot) turns %.0f\u00b0 each layer" %
                 T["deg_per_layer"], fontsize=11.5, pad=14)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.28, 1.05), fontsize=8.5, frameon=False)
    ax = fig.add_subplot(1, 2, 2)
    z, a = np.array(T["z"]), np.array(T["angle_deg"])
    fit = np.polyfit(z, a, 1)
    ax.plot(z, a, "o", color=INK, ms=3.5, label="turn needed to line each layer up with the first")
    ax.plot(z, np.polyval(fit, z), color=CORAL, lw=2, label="straight line: %.0f\u00b0 per mm = pitch %.3f mm"
            % (fit[0], 360 / fit[0]))
    ax.set_xlabel("height (mm)")
    ax.set_ylabel("total turn (degrees)")
    ax.set_title("A steady turn: within %.2f mm at the crest" % T["drift_mm"])
    ax.legend(loc="upper left", fontsize=8.8, frameon=False)
    plt.subplots_adjust(wspace=0.35)
    save(fig, "fig-threads.png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (fig_layer, fig_samples, fig_drift, fig_depths, fig_bands, fig_pipeline, fig_results, fig_threads):
        f()
