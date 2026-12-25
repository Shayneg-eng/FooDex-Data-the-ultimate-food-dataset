"""Shared look for the FooDex Data pictures: colours, fonts, header/footer, label placer.
Used by make_landscape.py. (make_pngs.py carries its own copy of the same helpers.)
Fonts: Inter (body) and Fraunces (titles), both free (SIL OFL); titles fall back to DejaVu Serif."""
import glob, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm, patheffects as pe
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

OUT = "images"
DPI = 150

for p in glob.glob("/usr/share/fonts/opentype/inter/Inter-*.otf"):
    fm.fontManager.addfont(p)
FR = next((c for c in (os.path.expanduser("~/fonts/FrauncesBold.ttf"), "FrauncesBold.ttf") if os.path.exists(c)), None)


def title_fp(size):
    return fm.FontProperties(fname=FR, size=size) if FR else fm.FontProperties(family="DejaVu Serif", weight="bold", size=size)


# ------------------------------------------------------------------ design tokens
PAPER, INK, MUTE, RULE = "#f6f0e4", "#1f1a14", "#6e6455", "#ddd2bd"
DOT_OFF, LEAD = "#d6cbb4", "#8a7f6c"
TEAL, PERSIM = "#14646e", "#d6471d"      # savory / sweet
INDIGO, RASP = "#2f55a4", "#b8325f"      # good pair / clash
MID = "#eee5d2"
SS = LinearSegmentedColormap.from_list("ss", [TEAL, "#7fb3b2", MID, "#f1b48f", PERSIM])
PAIR = LinearSegmentedColormap.from_list("pair", [RASP, "#e49bb0", MID, "#97aedb", INDIGO])
plt.rcParams.update({"font.family": "Inter", "font.size": 11, "text.color": INK, "axes.edgecolor": RULE,
                     "axes.labelcolor": MUTE, "xtick.color": MUTE, "ytick.color": MUTE, "figure.facecolor": PAPER,
                     "axes.facecolor": PAPER, "savefig.facecolor": PAPER, "axes.linewidth": 0.9})
REPO = "github.com/Shayneg-eng/FooDex-Data-the-ultimate-food-dataset"
nice = lambda s: s.replace("_", " ").replace("-", " ")
cap = lambda s: nice(s).capitalize()
HALO = [pe.withStroke(linewidth=3.4, foreground=PAPER)]
HALO_BIG = [pe.withStroke(linewidth=5.5, foreground=PAPER)]
HDR = 2.2


def new_fig(W, H, title, take, sub):
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.text(0.55 / W, 1 - 0.42 / H, title, fontproperties=title_fp(33), va="top", ha="left", color=INK)
    fig.text(0.55 / W, 1 - 1.12 / H, take, fontsize=14.2, fontweight="semibold", va="top", ha="left", color=INK)
    fig.text(0.55 / W, 1 - 1.55 / H, sub, fontsize=11.3, va="top", ha="left", color=MUTE, linespacing=1.55)
    fig.add_artist(Line2D([0.55 / W, 1 - 0.55 / W], [1 - (HDR - 0.02) / H] * 2, color=RULE, lw=1))
    fig.text(0.55 / W, 0.32 / H, "FooDex Data", fontproperties=title_fp(11), color=INK, va="center")
    fig.text(1.95 / W, 0.32 / H, f"{REPO}  ·  CC BY-NC-SA 4.0", fontsize=8.8, color=MUTE, va="center")
    fig.text(1 - 0.55 / W, 0.32 / H, "2,415 foods  ·  2.9 million pair scores", fontsize=8.8, color=MUTE, va="center", ha="right")
    return fig


def ax_in(fig, W, H, l, b, w, h, **kw):
    return fig.add_axes([l / W, b / H, w / W, h / H], **kw)


def save(fig, name, out=None):
    os.makedirs(out or OUT, exist_ok=True)
    p = os.path.join(out or OUT, name)
    fig.savefig(p, dpi=DPI)
    plt.close(fig)
    print("wrote", p, os.path.getsize(p) // 1024, "KB")


def gradient_bar(fig, W, H, l, b, w, h, cmap, left, right):
    a = ax_in(fig, W, H, l, b, w, h)
    a.imshow(np.linspace(0, 1, 256)[None, :], aspect="auto", cmap=cmap)
    a.set_xticks([]); a.set_yticks([])
    for s in a.spines.values(): s.set_visible(False)
    a.text(0, -0.55, left, transform=a.transAxes, ha="left", va="top", fontsize=9.5, color=MUTE)
    a.text(1, -0.55, right, transform=a.transAxes, ha="right", va="top", fontsize=9.5, color=MUTE)


# ------------------------------------------------------------------ collision-free label placement
def place_labels(fig, ax, items, cap_n=None, radii=(8, 18, 32, 52, 80, 115), pad=3):
    """Greedy, highest priority first: try rings of positions around each dot and keep the first that overlaps
    no earlier label, no labelled dot, and stays inside the axes. Items with no room are skipped.
    Returns the indices of the items that were placed."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    axbb = ax.get_window_extent(r)
    X0, Y0, X1, Y1 = axbb.x0 + 4, axbb.y0 + 4, axbb.x1 - 4, axbb.y1 - 4
    pts = [ax.transData.transform((it["x"], it["y"])) for it in items]
    placed = [(px - 6, py - 6, px + 6, py + 6) for px, py in pts]

    def hit(a, b):
        return not (a[2] + pad < b[0] or a[0] - pad > b[2] or a[3] + pad < b[1] or a[1] - pad > b[3])

    done = []
    for i, it in enumerate(items):
        if cap_n and len(done) >= cap_n: break
        kw = dict(fontsize=it.get("fs", 9.4), fontweight=it.get("fw", "medium"), color=it.get("color", INK))
        t = fig.text(0, 0, it["text"], **kw); bb = t.get_window_extent(r); t.remove()
        w, h = bb.width + 2, bb.height
        px, py = pts[i]
        cands = [(0, 0, "center", "center")] if it.get("center") else []
        for rad in (it.get("radii") or radii):
            for ang in (0, 180, 45, 135, 315, 225, 90, 270):
                c, s_ = np.cos(np.radians(ang)), np.sin(np.radians(ang))
                ha = "left" if c > 0.3 else "right" if c < -0.3 else "center"
                va = "bottom" if s_ > 0.3 else "top" if s_ < -0.3 else "center"
                cands.append((rad * c, rad * s_, ha, va))
        for dx, dy, ha, va in cands:
            x0 = px + dx - (0 if ha == "left" else w if ha == "right" else w / 2)
            y0 = py + dy - (0 if va == "bottom" else h if va == "top" else h / 2)
            rect = (x0, y0, x0 + w, y0 + h)
            if rect[0] < X0 or rect[2] > X1 or rect[1] < Y0 or rect[3] > Y1: continue
            if any(hit(rect, p) for j, p in enumerate(placed) if j != i): continue
            placed.append(rect)
            rel = {"left": 0.0, "right": 1.0, "center": 0.5}[ha], {"bottom": 0.0, "top": 1.0, "center": 0.5}[va]
            arrow = dict(arrowstyle="-", color=LEAD, lw=0.7, shrinkA=1, shrinkB=3, relpos=rel) if np.hypot(dx, dy) >= 16 else None
            ax.annotate(it["text"], xy=(it["x"], it["y"]), xytext=(dx, dy), textcoords="offset pixels", ha=ha, va=va,
                        arrowprops=arrow, path_effects=it.get("halo", HALO), zorder=12, annotation_clip=False, **kw)
            done.append(i)
            break
    return done


