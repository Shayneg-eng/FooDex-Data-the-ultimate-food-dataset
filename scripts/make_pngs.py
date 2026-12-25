"""FooDex Data: render the explorer charts as polished PNGs.
Reads experiments/viz/viz_data.json (made by compute_viz.py), writes images/*.png.
Usage: python make_pngs.py [viz_data.json] [out_dir]
Fonts: Inter (body) and Fraunces (titles), both free (SIL OFL). If Fraunces is
missing, titles fall back to DejaVu Serif."""
import sys, json, base64, glob, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm, patheffects as pe
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

SRC = sys.argv[1] if len(sys.argv) > 1 else "viz_data.json"
OUT = sys.argv[2] if len(sys.argv) > 2 else "images"
os.makedirs(OUT, exist_ok=True)
D = json.load(open(SRC))
F = D["foods"]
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
    fig.text(1 - 0.55 / W, 0.32 / H, "2,449 foods  ·  3.0 million pair scores", fontsize=8.8, color=MUTE, va="center", ha="right")
    return fig


def ax_in(fig, W, H, l, b, w, h, **kw):
    return fig.add_axes([l / W, b / H, w / W, h / H], **kw)


def save(fig, name):
    p = os.path.join(OUT, name)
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


# ------------------------------------------------------------------ 1 + 2: pairing maps
ss = np.array([f["ss"] for f in F]); rc = np.array([f["rc"] for f in F]); cats = np.array([f["c"] for f in F])
dot_size = lambda n: np.clip(5 + 3.2 * np.log1p(n), 5, 42)


def coords(k):
    return np.array([f[f"x{k}"] for f in F]), np.array([f[f"y{k}"] for f in F])


def reading_guide(fig, W, H, l=0.7, b=0.9):
    ov = fig.add_axes([0, 0, 1, 1]); ov.set_xlim(0, W); ov.set_ylim(0, H); ov.axis("off"); ov.patch.set_alpha(0)
    ov.text(l, b + 3.0, "Reading the map", fontproperties=title_fp(15), va="bottom")
    ov.text(l, b + 2.72, "Each dot is one food. Colour shows how\nsweet or savory it is, size how often it\nappears in recipes.", fontsize=9.5, color=MUTE, va="top", linespacing=1.5)
    gradient_bar(fig, W, H, l, b + 1.25, 3.1, 0.2, SS, "savory", "sweet")
    for x, n, lab in zip((l + 0.25, l + 0.9, l + 1.8), (2, 60, 1500), ("rare", "common", "in thousands")):
        ov.scatter([x], [b + 0.55], s=dot_size(n), color="#9a8f7a", edgecolors=PAPER, linewidths=0.4)
        ov.text(x, b + 0.2, lab, fontsize=8.8, color=MUTE, ha="center", va="top")
    ov.scatter([l + 2.75], [b + 0.55], s=60, facecolor="none", edgecolors=INK, linewidths=1.0)
    ov.text(l + 2.75, b + 0.2, "labelled", fontsize=8.8, color=MUTE, ha="center", va="top")



def terrain(ax, X, Y):
    """Soft density 'land' under the dots: where foods are crowded the ground is darker, so islands and continents read at a glance."""
    from scipy.ndimage import gaussian_filter
    sx = (X.max() - X.min()); sy = (Y.max() - Y.min())
    g = 240
    H_, xe, ye = np.histogram2d(X, Y, bins=g, range=[[X.min() - sx * .06, X.max() + sx * .06], [Y.min() - sy * .06, Y.max() + sy * .06]])
    Z = gaussian_filter(H_.T, g / 55)
    xc = (xe[:-1] + xe[1:]) / 2; yc = (ye[:-1] + ye[1:]) / 2
    lv = np.linspace(Z.max() * 0.06, Z.max(), 6)
    ax.contourf(xc, yc, Z, levels=lv, colors=["#f0e8d6", "#ebe1cb", "#e6dac0", "#e1d3b6", "#dccdae"], extend="max", zorder=0)
    ax.contour(xc, yc, Z, levels=lv[:1], colors=["#cdbf9f"], linewidths=0.8, zorder=1)

def pairing_map(k, name, title, take, sub, cat_keep, n_food, guide_l=0.7):
    W, H = 14.5, 15.6
    X, Y = coords(k)
    fig = new_fig(W, H, title, take, sub)
    ax = ax_in(fig, W, H, 0.45, 0.75, W - 0.9, H - HDR - 0.95)
    ax.axis("off")
    mx = (X.max() - X.min()) * 0.035; my = (Y.max() - Y.min()) * 0.035
    ax.set_xlim(X.min() - mx, X.max() + mx); ax.set_ylim(Y.max() + my, Y.min() - my)
    ax.set_aspect("equal", adjustable="datalim")
    terrain(ax, X, Y)
    o = np.argsort(rc)
    ax.scatter(X[o], Y[o], s=dot_size(rc[o]), c=ss[o], cmap=SS, vmin=-1, vmax=1, alpha=0.92, linewidths=0.4, edgecolors=PAPER, zorder=2)
    ax.apply_aspect()
    items = []
    ncat = 0
    # examples: the best-known few from every group first, so each region of the map has named foods, then the rest by fame
    pool = []
    for c in sorted(set(cats), key=lambda c: -(cats == c).sum()):
        pool += [i for i in np.argsort(-rc) if cats[i] == c][:3]
    pool += [i for i in np.argsort(-rc)[:160] if i not in pool]
    for i in pool:
        items.append(dict(x=X[i], y=Y[i], text=F[i]["n"], fs=9.6, fw="medium", color="#2b251d"))
    done = place_labels(fig, ax, items, cap_n=ncat + n_food)
    fx = [items[i]["x"] for i in done if i >= ncat]; fy = [items[i]["y"] for i in done if i >= ncat]
    ax.scatter(fx, fy, s=70, facecolor="none", edgecolors=INK, linewidths=1.0, zorder=8)
    reading_guide(fig, W, H, l=guide_l)
    save(fig, name)


CATS1 = ["fruit", "beverage_alcohol", "dairy_egg", "meat_poultry", "seafood", "vegetable", "herb_spice", "grain_pasta_bread"]
pairing_map(1, "01_pairing_map.png", "Foods that go well together sit close",
            "Sweet and savory foods settle into separate continents, and seafood sits on an island of its own.",
            "A map of all 2,449 foods built only from how well they pair with each other (UMAP on 3.0 million pair scores). Closer dots are better partners.\nNothing about colour or food group was given to the map. Darker ground means more foods packed together.",
            CATS1, 55, guide_l=10.4)
pairing_map(2, "02_pairing_map_habits.png", "Foods with the same pairing habits sit close",
            "Laid out by who they pair with, meat, seafood and sweet foods each pull into clusters of their own.",
            "The same 2,449 foods, placed by how similar their whole pairing profile is rather than by whether two foods pair with each other.\nFoods that behave alike land together. Charts 09 and 10 zoom in on the neighbourhoods around familiar foods.",
            ["seafood", "fruit", "meat_poultry", "grain_pasta_bread", "dairy_egg", "vegetable"], 50, guide_l=10.4)

# ------------------------------------------------------------------ 3: food groups on the map
X1, Y1 = coords(1)
order = [c for c, _ in sorted(((c, (cats == c).sum()) for c in set(cats)), key=lambda t: -t[1])]
W, H = 14.6, 12.9
fig = new_fig(W, H, "Where each food group lives",
              "Meat, seafood and fruit each hold their own ground. Herbs, spices and sauces run through the whole savory side.",
              "Each panel is the pairing map with one food group lit up. Group size is under the name.")
pw, ph, gx, gy = 2.5, 2.35, 0.27, 0.85
x0 = (W - (5 * pw + 4 * gx)) / 2
pad = (X1.max() - X1.min()) * 0.03
for n, c in enumerate(order):
    col, row = n % 5, n // 5
    l = x0 + col * (pw + gx); b = H - HDR - 0.95 - (row + 1) * ph - row * gy
    ax = ax_in(fig, W, H, l, b, pw, ph); ax.axis("off")
    ax.set_xlim(X1.min() - pad, X1.max() + pad); ax.set_ylim(Y1.max() + pad, Y1.min() - pad); ax.set_aspect("equal", adjustable="datalim")
    m = cats == c
    ax.scatter(X1[~m], Y1[~m], s=2.2, c=DOT_OFF, linewidths=0)
    ax.scatter(X1[m], Y1[m], s=7.5, c=INDIGO, alpha=0.92, linewidths=0)
    fig.text(l / W, (b + ph + 0.40) / H, cap(c), fontproperties=title_fp(13.5), va="bottom", ha="left")
    fig.text(l / W, (b + ph + 0.37) / H, f"{m.sum()} foods", fontsize=9, color=MUTE, va="top", ha="left")
save(fig, "03_food_groups_on_the_map.png")

# ------------------------------------------------------------------ 4: the whole matrix
S = D["ser"]; img = np.frombuffer(base64.b64decode(S["img"]), np.uint8).reshape(S["k"], S["k"]).astype(float)
val = img / 255 * 2 - 1
order_idx = np.array(S["order"]); b_ = S["b"]; K = S["k"]
blk = [order_idx[i * b_:(i + 1) * b_] for i in range(K)]
blk_ss = np.array([ss[ix].mean() for ix in blk])
blk_cat = [max(set(cats[ix]), key=list(cats[ix]).count) for ix in blk]
W, H = 14.2, 15.9
fig = new_fig(W, H, "All 3.0 million pairs in one picture",
              "Seafood against sweeteners, cocoa and fruit is the clearest clash. Nearly everything savory goes with everything savory.",
              "Foods are sorted so similar foods sit together. Blue means a good pairing, raspberry a clash. The big raspberry blocks are sweet foods against seafood and meat.\nThe strips on the top and left edge show how sweet (orange) or savory (teal) each food is.")
S_ = 11.4
AX0, AY0 = 2.15, 1.5
ax = ax_in(fig, W, H, AX0, AY0, S_, S_)
ax.imshow(val, cmap=PAIR, vmin=-0.6, vmax=0.6, interpolation="antialiased", aspect="auto"); ax.axis("off")
sl = ax_in(fig, W, H, AX0 - 0.3, AY0, 0.2, S_); sl.imshow(blk_ss[:, None], aspect="auto", cmap=SS, vmin=-1, vmax=1); sl.axis("off")
st = ax_in(fig, W, H, AX0, AY0 + S_ + 0.1, S_, 0.2); st.imshow(blk_ss[None, :], aspect="auto", cmap=SS, vmin=-1, vmax=1); st.axis("off")


def runs_of(cat):
    out, i = [], 0
    while i < K:
        if blk_cat[i] == cat:
            j = i
            while j + 1 < K and blk_cat[j + 1] == cat: j += 1
            out.append((i, j)); i = j + 1
        else:
            i += 1
    return out


best, runs, i = {}, [], 0
while i < K:
    j = i
    while j + 1 < K and blk_cat[j + 1] == blk_cat[i]: j += 1
    runs.append((j - i, i, j, blk_cat[i])); i = j + 1
for r_ in runs:
    if r_[3] not in best or r_[0] > best[r_[3]][0]: best[r_[3]] = r_
for n_, i, j, c in best.values():
    if n_ >= 14:
        y = AY0 + S_ * (1 - ((i + j + 1) / 2) / K)
        fig.text((AX0 - 0.45) / W, y / H, cap(c), fontsize=10.5, fontweight="semibold", ha="right", va="center")
        fig.add_artist(Line2D([(AX0 - 0.38) / W] * 2, [(AY0 + S_ * (1 - i / K) - 0.04) / H, (AY0 + S_ * (1 - (j + 1) / K) + 0.04) / H], color=LEAD, lw=1.2))
gradient_bar(fig, W, H, AX0 + S_ / 2 - 1.6, 0.88, 3.2, 0.2, PAIR, "clash", "go well together")
save(fig, "04_whole_matrix.png")

# ------------------------------------------------------------------ 5: who pairs with whom
W, H = 17.2, 11.7
fig = new_fig(W, H, "Who pairs with whom",
              "Sweet groups like sweet groups. Seafood clashes with every one of them, worst of all with sweeteners (−0.48).",
              "Average pairing score between food groups (left) and between cooking roles (right), sorted from most to least agreeable.")


def heat(ax, d, title):
    Hm = np.array(d["H"]); k = d["k"]; o = np.argsort(-np.nanmean(Hm, 1)); Hm = Hm[np.ix_(o, o)]; lab = [cap(k[i]) for i in o]
    ax.imshow(Hm, cmap=PAIR, vmin=-0.45, vmax=0.45)
    n = len(lab)
    ax.set_xticks(range(n)); ax.set_yticks(range(n))
    ax.set_xticklabels(lab, fontsize=10); ax.set_yticklabels(lab, fontsize=10)
    plt.setp(ax.get_xticklabels(), rotation=40, ha="right", rotation_mode="anchor")
    ax.tick_params(length=0, pad=6)
    for sp_ in ax.spines.values(): sp_.set_visible(False)
    for (i, j), v in np.ndenumerate(Hm):
        txt = f"{v:.2f}".replace("0.", ".").replace("-.", "−.")
        ax.text(j, i, txt, ha="center", va="center", fontsize=8.2, color="white" if abs(v) > 0.3 else "#3a332a")
    ax.set_xticks(np.arange(-.5, n), minor=True); ax.set_yticks(np.arange(-.5, n), minor=True)
    ax.grid(which="minor", color=PAPER, lw=2.2); ax.tick_params(which="minor", length=0)
    ax.set_title(title, loc="left", fontproperties=title_fp(15), pad=14)


heat(ax_in(fig, W, H, 2.15, 2.3, 6.5, 6.5), D["cat"], "By food group")
heat(ax_in(fig, W, H, 11.4, 3.6, 5.2, 5.2), D["rol"], "By cooking role")
gradient_bar(fig, W, H, W / 2 - 1.6, 1.0, 3.2, 0.18, PAIR, "clash", "go well together")
save(fig, "05_who_pairs_with_whom.png")

# ------------------------------------------------------------------ 6: what makes a pair
fe = sorted(D["feat"], key=lambda e: e["sim"])
W, H = 16.6, 11.2
fig = new_fig(W, H, "What makes a pair work?",
              "Like goes with like: two foods that match in sweetness are far more likely to pair well (correlation +0.54).",
              "Left and middle: correlation of each flavor feature with the pairing score across all 3.0 million pairs. Middle: when both foods are strong in it,\nthe score drops for sweet, fruity and briny and rises for earthy and umami. Right: the more different two flavor profiles are, the worse the pair.")


def bars(ax, key, show_names, note):
    v = np.array([e[key] for e in fe]); y = np.arange(len(fe))
    ax.barh(y, v, color=[INDIGO if x >= 0 else RASP for x in v], height=0.58, zorder=3)
    ax.set_yticks(y); ax.set_yticklabels([cap(e["f"]) for e in fe] if show_names else [], fontsize=10.5)
    ax.axvline(0, color=INK, lw=1, zorder=4); ax.grid(axis="x", color=RULE, lw=0.7, zorder=0); ax.set_axisbelow(True)
    for s_ in ["top", "right", "left"]: ax.spines[s_].set_visible(False)
    ax.tick_params(length=0)
    for yy, x in zip(y, v):
        if abs(x) < 0.005: continue
        ax.text(x + (0.014 if x >= 0 else -0.014), yy, f"{x:+.2f}".replace("-", "−"), va="center", ha="left" if x >= 0 else "right", fontsize=9, color=MUTE, zorder=5)
    ax.text(0, 1.035, note, transform=ax.transAxes, fontsize=10, color=MUTE, va="bottom")


TOP = 1.1 + 6.2 + 0.5
axa = ax_in(fig, W, H, 2.15, 1.1, 4.3, 6.2); axa.set_xlim(-0.2, 0.7); bars(axa, "sim", True, "Alike in this feature: higher score")
axb = ax_in(fig, W, H, 7.5, 1.1, 3.5, 6.2); axb.set_xlim(-0.42, 0.36); bars(axb, "sum", False, "Both strong in it: up or down")
fig.text(0.55 / W, TOP / H, "Being alike helps", fontproperties=title_fp(15), va="bottom")
fig.text(7.5 / W, TOP / H, "Having more of it", fontproperties=title_fp(15), va="bottom")
fig.text(12.35 / W, TOP / H, "Different means worse", fontproperties=title_fp(15), va="bottom")
d = D["dist"]; dd = [p["d"] for p in d]
axc = ax_in(fig, W, H, 12.35, 1.1, 3.7, 6.2)
axc.fill_between(dd, [p["q10"] for p in d], [p["q90"] for p in d], color="#c9d5ec", lw=0, zorder=2)
axc.plot(dd, [p["m"] for p in d], color=INDIGO, lw=3, zorder=4, solid_capstyle="round")
axc.axhline(0, color=INK, lw=1, zorder=3); axc.grid(axis="y", color=RULE, lw=0.7, zorder=0)
for s_ in ["top", "right"]: axc.spines[s_].set_visible(False)
axc.set_xlabel("flavor profiles:  alike  →  very different", fontsize=10); axc.set_ylabel("pairing score", fontsize=10)
axc.text(0, 1.035, "Score against flavor distance", transform=axc.transAxes, fontsize=10, color=MUTE, va="bottom")
mid = len(d) // 2
axc.annotate("average pair", (dd[mid], d[mid]["m"]), xytext=(20, 26), textcoords="offset points", fontsize=10, fontweight="semibold", color=INDIGO,
             arrowprops=dict(arrowstyle="-", color=INDIGO, lw=0.8))
axc.text(dd[1], d[1]["q90"] + 0.015, "middle 80% of pairs", fontsize=9.5, color=INDIGO, alpha=0.85, va="bottom")
save(fig, "06_what_makes_a_pair.png")

# ------------------------------------------------------------------ 7: friendly vs picky
sp = np.array([f["sp"] for f in F]) * 100; cl = np.array([f["cl"] for f in F]) * 100
friendly = list(np.argsort(-sp)[:8]); picky = list(np.argsort(-cl)[:8])
nz = int(((sp == 0) & (cl == 0)).sum())
W, H = 15.4, 11.2
fig = new_fig(W, H, "Friendly foods and picky foods",
              "Stocks, beef and lamb go with a large share of the pantry. Chocolate and cream desserts clash with half of it.",
              "Right means a food pairs strongly with many other foods. Up means it clashes with many. Most of the 2,449 foods sit in the bottom-left corner, agreeable but not special.")
ax = ax_in(fig, W, H, 1.2, 1.2, W - 1.9, H - HDR - 1.45)
ax.scatter(sp, cl, s=15, c=DOT_OFF, linewidths=0, alpha=0.95, zorder=2)
ax.scatter(sp[friendly], cl[friendly], s=80, c=INDIGO, edgecolors=PAPER, linewidths=1.3, zorder=5)
ax.scatter(sp[picky], cl[picky], s=80, c=RASP, edgecolors=PAPER, linewidths=1.3, zorder=5)
ax.scatter([0], [0], s=80, c=PERSIM, edgecolors=PAPER, linewidths=1.3, zorder=6)
ax.set_xlim(-2, 56); ax.set_ylim(-2.5, 58)
ax.grid(color=RULE, lw=0.7, zorder=0); ax.set_axisbelow(True)
for s_ in ["top", "right"]: ax.spines[s_].set_visible(False)
ax.set_xlabel("pairs strongly with this % of all foods", fontsize=10.5); ax.set_ylabel("clashes with this % of all foods", fontsize=10.5)
items = [dict(x=sp[i], y=cl[i], text=F[i]["n"], fs=10.2, fw="semibold", color=INDIGO) for i in friendly]
items += [dict(x=sp[i], y=cl[i], text=F[i]["n"], fs=10.2, fw="semibold", color=RASP) for i in picky]
items += [dict(x=0, y=0, text=f"{nz} foods pair strongly with nothing and clash with nothing", fs=10.2, fw="semibold", color="#a63a15", radii=(30, 50, 80))]
place_labels(fig, ax, items)
ax.text(0.99, 0.03, "FRIENDLY CORNER", transform=ax.transAxes, ha="right", fontsize=9.5, fontweight="bold", color=INDIGO, alpha=0.8)
ax.text(0.01, 1.015, "PICKY CORNER", transform=ax.transAxes, va="top", fontsize=9.5, fontweight="bold", color=RASP, alpha=0.8)
save(fig, "07_friendly_vs_picky.png")

# ------------------------------------------------------------------ 8: recipes vs model
sur = D["sur"]; nm = lambda i: F[i]["n"]
W, H = 15.4, 11.0
fig = new_fig(W, H, "Where recipes and the score disagree",
              "Egg and vanilla turn up in over 1,700 recipes, yet the score rates the pair a clash.",
              f"Across {sur['n_recipe_pairs']:,} food pairs that share recipes, how often two foods are cooked together barely predicts their score, averaged over prepared forms (r = {sur['corr']:.2f}).\nPeople cook what is familiar. The score reads flavor. The gaps are where it gets interesting.")
panels = (("cooked_clash", "Cooked together a lot, scored as a clash", RASP, (-1.35, 0.03), 3.0, 4.7, 0.55),
          ("untried", "Scored as great, never cooked together", INDIGO, (0, 1.45), 10.65, 3.9, 8.2))
for key, ttl, col, xl, left, w, tx in panels:
    rows = sur[key][:14][::-1]
    ax = ax_in(fig, W, H, left, 1.0, w, 6.9)
    y = np.arange(len(rows)); v = np.array([r["s"] for r in rows])
    ax.hlines(y, 0, v, color=col, lw=2.4, alpha=0.55, zorder=3)
    ax.scatter(v, y, s=95, c=col, edgecolors=PAPER, linewidths=1.5, zorder=5)
    ax.set_yticks(y); ax.set_yticklabels([f"{nm(r['a'])} + {nm(r['b'])}" for r in rows], fontsize=10.6, color=INK)
    ax.set_xlim(*xl); ax.axvline(0, color=INK, lw=1, zorder=4); ax.grid(axis="x", color=RULE, lw=0.7, zorder=0); ax.set_axisbelow(True)
    ax.set_ylim(-0.7, len(rows) - 0.3)
    for s_ in ["top", "right", "left"]: ax.spines[s_].set_visible(False)
    ax.tick_params(length=0)
    for yy, r in zip(y, rows):
        t = f"{r['s']:+.2f}".replace("-", "−") + (f"   {r['co']:,} recipes" if "co" in r else "")
        big = "co" in r and r["co"] > 1000
        ax.text(r["s"] + (-0.05 if key == "cooked_clash" else 0.04), yy, t, va="center", ha="right" if key == "cooked_clash" else "left",
                fontsize=9.6, color=INK if big else MUTE, fontweight="bold" if big else "regular", zorder=6)
    fig.text(tx / W, (1.0 + 6.9 + 0.5) / H, ttl, fontproperties=title_fp(15), va="bottom")
save(fig, "08_recipes_vs_model.png")

# ------------------------------------------------------------------ 9 + 10: neighbourhoods
def neighbourhoods(k, name, title, take, sub, anchors, ncol=4, nn_n=12, note=None):
    X, Y = coords(k); P = np.c_[X, Y]
    names = [f["n"] for f in F]
    nrow = (len(anchors) + ncol - 1) // ncol
    pw, ph, gx, gy = 3.75, 3.45, 0.28, 0.9
    W = ncol * pw + (ncol - 1) * gx + 1.1
    H = HDR + 1.0 + nrow * (ph + gy) + 0.55
    fig = new_fig(W, H, title, take, sub)
    x0 = (W - (ncol * pw + (ncol - 1) * gx)) / 2
    for n_, an in enumerate(anchors):
        i = names.index(an)
        d = np.linalg.norm(P - P[i], axis=1); nb = np.argsort(d)[1:nn_n + 1]
        col, row = n_ % ncol, n_ // ncol
        l = x0 + col * (pw + gx); b = H - HDR - 1.0 - (row + 1) * ph - row * gy
        ax = ax_in(fig, W, H, l, b, pw, ph); ax.axis("off")
        r = d[nb[-1]] * 1.28
        ax.set_xlim(P[i, 0] - r, P[i, 0] + r); ax.set_ylim(P[i, 1] + r, P[i, 1] - r); ax.set_aspect("equal", adjustable="datalim")
        ax.scatter(X, Y, s=8, c=DOT_OFF, linewidths=0, zorder=1)
        ax.add_patch(plt.Circle(P[i], d[nb[-1]] * 1.06, fill=True, fc="#efe6d2", ec="#cdbf9f", lw=0.9, ls=(0, (3, 3)), zorder=0))
        ax.scatter(X[nb], Y[nb], s=58, c=ss[nb], cmap=SS, vmin=-1, vmax=1, edgecolors=PAPER, linewidths=0.8, zorder=4)
        ax.scatter([P[i, 0]], [P[i, 1]], s=120, c=[ss[i]], cmap=SS, vmin=-1, vmax=1, edgecolors=INK, linewidths=1.8, zorder=6)
        items = [dict(x=P[i, 0], y=P[i, 1], text=an, fs=11.2, fw="bold", color=INK, radii=(9, 18, 30, 48, 70), halo=HALO_BIG)]
        for j in nb:
            items.append(dict(x=X[j], y=Y[j], text=names[j], fs=9.2, fw="medium", color="#2b251d", radii=(7, 14, 24, 38, 56, 80)))
        place_labels(fig, ax, items, cap_n=len(items))
        same = (cats[nb] == cats[i]).sum()
        fig.text(l / W, (b + ph + 0.52) / H, an, fontproperties=title_fp(14), va="bottom", ha="left")
        fig.text(l / W, (b + ph + 0.47) / H, (f"{same} of its {nn_n} closest are {cap(cats[i]).lower()}" if note is None else note(i, nb, same)),
                 fontsize=9, color=MUTE, va="top", ha="left")
    save(fig, name)


neighbourhoods(2, "09_look_alikes_sit_together.png", "Look-alikes sit together",
               "Zoom in on any food and its closest neighbours are the foods you would swap for it.",
               "Each panel is a close-up of the habits map around one food: its 12 closest neighbours are labelled, the dashed ring marks the neighbourhood.\nAcross all foods, 60% of a food's 15 nearest neighbours share its food group. Chance would be 9%.",
               ["Strawberry", "Salmon", "Beef", "Cheddar Cheese", "Rice", "Lemon", "Chocolate", "Soy Sauce"])
neighbourhoods(1, "10_partners_sit_together.png", "Partners sit together",
               "On the partner map, a food's neighbours are the foods that pair best with it.",
               "Same close-up idea, on the first map. Here close does not mean alike, it means a good pairing: wine lands by the roast, lamb by its spices,\nvanilla by the white chocolate. Nothing here was fed in by hand, it all falls out of the 3.0 million pair scores.",
               ["Red Wine", "Lamb", "Peanut Butter", "Honey", "Cumin", "Vanilla", "Strawberry", "Shrimp"],
               note=lambda i, nb, same: "its 12 closest foods on the map")
