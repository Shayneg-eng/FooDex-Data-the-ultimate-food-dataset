"""FooDex Data: render the explorer charts as polished PNGs.
Reads experiments/viz/viz_data.json (made by compute_viz.py), writes images/*.png.
Usage: python make_pngs.py [viz_data.json] [out_dir]"""
import sys, json, base64, glob, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm, patheffects as pe
from matplotlib.colors import LinearSegmentedColormap
from adjustText import adjust_text

SRC = sys.argv[1] if len(sys.argv) > 1 else "viz_data.json"
OUT = sys.argv[2] if len(sys.argv) > 2 else "images"
os.makedirs(OUT, exist_ok=True)
D = json.load(open(SRC))
F = D["foods"]
for p in glob.glob("/usr/share/fonts/opentype/inter/Inter-*.otf"):
    fm.fontManager.addfont(p)

# ---- design tokens (validated default palette, light surface)
INK, MUTE, GRID, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, RED, ORANGE, AQUA, VIOLET = "#257de0", "#ec4647", "#f47230", "#00b894", "#6a4ce2"
GOOD, BAD = "#257de0", "#ec4647"
LIGHT = "#dcdcdc"
DIV = LinearSegmentedColormap.from_list("div", [RED, "#f6a3a3", "#efefef", "#9dc8f7", BLUE])      # red low, gray mid, blue high
SS = LinearSegmentedColormap.from_list("ss", [BLUE, "#9dc8f7", "#efefef", "#f6a3a3", RED])         # savory (blue) to sweet (red)
SEQ = LinearSegmentedColormap.from_list("seq", ["#ffffff", "#cce3fd", "#6aabf1", "#257de0", "#0e3d7e"])
plt.rcParams.update({"font.family": "Inter", "font.size": 11, "text.color": INK, "axes.edgecolor": BASE, "axes.labelcolor": MUTE,
                     "xtick.color": MUTE, "ytick.color": MUTE, "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white"})
REPO = "github.com/Shayneg-eng/FooDex-Data-the-ultimate-food-dataset"
nice = lambda s: s.replace("_", " ").replace("-", " ")
cap = lambda s: nice(s).capitalize()
halo = [pe.withStroke(linewidth=3.2, foreground="white")]


def frame(w, h, title, sub, top=0.88):
    fig = plt.figure(figsize=(w, h), dpi=150)
    fig.text(0.04, 0.955, title, fontsize=25, fontweight="bold", ha="left", va="top")
    fig.text(0.04, 0.955 - 0.075 * (9 / h) * 0.9, sub, fontsize=12.5, color=MUTE, ha="left", va="top", linespacing=1.45)
    fig.text(0.04, 0.022, f"FooDex Data  ·  2,501 foods, 3.1M food pairs  ·  {REPO}", fontsize=9, color="#9a9a9a", ha="left")
    return fig


def save(fig, name):
    p = os.path.join(OUT, name)
    fig.savefig(p, dpi=150)
    plt.close(fig)
    print("wrote", p, os.path.getsize(p) // 1024, "KB")


def legend_bar(fig, rect, cmap, left, right, ticks=None):
    ax = fig.add_axes(rect)
    ax.imshow(np.linspace(0, 1, 256)[None, :], aspect="auto", cmap=cmap)
    ax.set_yticks([]); ax.set_xticks([])
    for s in ax.spines.values(): s.set_visible(False)
    ax.text(-0.02, 0.5, left, transform=ax.transAxes, ha="right", va="center", fontsize=10.5, color=MUTE)
    ax.text(1.02, 0.5, right, transform=ax.transAxes, ha="left", va="center", fontsize=10.5, color=MUTE)


# ---------------------------------------------------------------- 1+2: the pairing map
ss = np.array([f["ss"] for f in F]); rc = np.array([f["rc"] for f in F]); cats = np.array([f["c"] for f in F])


def coords(k):
    return np.array([f[f"x{k}"] for f in F]), np.array([f[f"y{k}"] for f in F])


def pairing_map(k, name, title, sub, nlab=34, keep=None):
    X, Y = coords(k)
    fig = frame(16, 11.4, title, sub)
    ax = fig.add_axes([0.03, 0.10, 0.94, 0.75]); ax.axis("off"); ax.invert_yaxis(); ax.set_aspect("equal", adjustable="datalim")
    ax.margins(0.02)
    s = np.clip(7 + 3.4 * np.log1p(rc), 7, 46)
    ax.scatter(X, Y, s=s, c=ss, cmap=SS, vmin=-1, vmax=1, alpha=0.88, linewidths=0.35, edgecolors="white", zorder=2)
    texts = []
    cx, cy = [], []
    for c in sorted(set(cats)):
        m = cats == c
        if m.sum() < 100 or (keep and c not in keep): continue
        cx.append(np.median(X[m])); cy.append(np.median(Y[m]))
        texts.append(ax.text(cx[-1], cy[-1], cap(c).upper(), fontsize=12, fontweight="bold", color="#111111", ha="center", va="center", path_effects=[pe.withStroke(linewidth=5, foreground="white")], zorder=6))
    ncat = len(texts)
    idx = np.argsort(-rc)[:nlab]
    for i in idx:
        texts.append(ax.text(X[i], Y[i], F[i]["n"], fontsize=8.6, color="#303030", path_effects=halo, zorder=4))
    px = np.concatenate([cx, X[idx]]); py = np.concatenate([cy, Y[idx]])
    adjust_text(texts, x=px, y=py, ax=ax, arrowprops=dict(arrowstyle="-", color="#9a9a9a", lw=0.5), expand=(1.3, 1.6), max_move=None, ensure_inside_axes=False)
    legend_bar(fig, [0.40, 0.045, 0.2, 0.012], SS, "savory", "sweet")
    fig.text(0.5, 0.075, "dot colour: how sweet or savory the food is   ·   dot size: how often it appears in recipes", fontsize=9.5, color=MUTE, ha="center")
    save(fig, name)


pairing_map(1, "01_pairing_map.png", "Foods that go well together sit close",
            "Every dot is a food. The map is built only from how well foods pair (UMAP on 3.1 million pair scores), so neighbours are natural partners.\nSweet foods (red) and savory foods (blue) split into two continents, and seafood sits on its own island.")
pairing_map(2, "02_pairing_map_habits.png", "Foods with the same pairing habits sit close",
            "Same 2,501 foods, laid out by who they pair with rather than by whether they pair with each other, which gives cleaner clusters.", nlab=40, keep={"seafood", "fruit", "meat_poultry", "grain_pasta_bread"})

# ---------------------------------------------------------------- 3: one panel per food group
X, Y = coords(1)
order = [c for c, _ in sorted(((c, (cats == c).sum()) for c in set(cats)), key=lambda t: -t[1])]
fig = frame(16, 10.5, "Where each food group lives on the map",
            "Each panel lights up one group. Meat, seafood and vegetables each hold their own territory; herbs, spices and condiments run through the middle.")
for n, c in enumerate(order):
    ax = fig.add_axes([0.03 + (n % 5) * 0.193, 0.58 - (n // 5) * 0.255 + 0.0, 0.18, 0.21]); ax.axis("off"); ax.invert_yaxis(); ax.set_aspect("equal", adjustable="datalim")
    m = cats == c
    ax.scatter(X[~m], Y[~m], s=3, c="#e4e4e4", linewidths=0)
    ax.scatter(X[m], Y[m], s=9, c=BLUE, alpha=0.9, linewidths=0)
    ax.set_title(f"{cap(c)}", fontsize=11.5, fontweight="bold", loc="left", pad=3)
    ax.text(0, 1.0, f"{m.sum()} foods", transform=ax.transAxes, fontsize=9, color=MUTE, va="top")
save(fig, "03_food_groups_on_the_map.png")

# ---------------------------------------------------------------- 4: the whole matrix
S = D["ser"]; img = np.frombuffer(base64.b64decode(S["img"]), np.uint8).reshape(S["k"], S["k"]).astype(float)
val = img / 255 * 2 - 1
order_idx = np.array(S["order"]); b = S["b"]
blk_ss = np.array([ss[order_idx[i * b:(i + 1) * b]].mean() for i in range(S["k"])])
blk_cat = [max(set(cats[order_idx[i * b:(i + 1) * b]]), key=list(cats[order_idx[i * b:(i + 1) * b]]).count) for i in range(S["k"])]
fig = frame(13, 14.2, "All 3.1 million food pairs, in one picture",
            "Foods are sorted so that similar foods sit next to each other. Red blocks are groups that clash (sweet foods against meat and seafood, for example); blue is a good match.\nThe strips on the edges show how sweet (red) or savory (blue) each food is.")
AX0, AY0, AW = 0.16, 0.12, 0.78; AH = AW * 13 / 14.2
ax = fig.add_axes([AX0, AY0, AW, AH]); ax.imshow(val, cmap=DIV, vmin=-0.6, vmax=0.6, interpolation="antialiased", aspect="auto"); ax.axis("off")
sl = fig.add_axes([AX0 - 0.025, AY0, 0.015, AH]); sl.imshow(blk_ss[:, None], aspect="auto", cmap=SS, vmin=-1, vmax=1); sl.axis("off")
st = fig.add_axes([AX0, AY0 + AH + 0.006, AW, 0.011]); st.imshow(blk_ss[None, :], aspect="auto", cmap=SS, vmin=-1, vmax=1); st.axis("off")
runs = []
i = 0
while i < len(blk_cat):
    j = i
    while j + 1 < len(blk_cat) and blk_cat[j + 1] == blk_cat[i]: j += 1
    runs.append((j - i, i, j, blk_cat[i])); i = j + 1
best = {}
for r in runs:
    if r[3] not in best or r[0] > best[r[3]][0]: best[r[3]] = r
for n_, i, j, c in best.values():
    if n_ >= 14:
        y = AY0 + AH * (1 - ((i + j) / 2) / S["k"])
        fig.text(AX0 - 0.032, y, cap(c), fontsize=10, fontweight="semibold", ha="right", va="center", color=INK)
legend_bar(fig, [0.42, 0.065, 0.16, 0.01], DIV, "clash", "go well together")
save(fig, "04_whole_matrix.png")

# ---------------------------------------------------------------- 5: who pairs with whom (groups + roles)
fig = frame(18, 9.6, "Who pairs with whom",
            "Average pairing score between food groups (left) and between cooking roles (right). Seafood stands out: it clashes with every sweet group (sweeteners, fruit, cocoa, coffee and tea).")


def heat(ax, d, title):
    H = np.array(d["H"]); k = d["k"]; o = np.argsort(-np.nanmean(H, 1)); H = H[np.ix_(o, o)]; lab = [cap(k[i]) for i in o]
    ax.imshow(H, cmap=DIV, vmin=-0.45, vmax=0.45)
    ax.set_xticks(range(len(lab))); ax.set_yticks(range(len(lab)))
    ax.set_xticklabels(lab, rotation=40, ha="right", fontsize=10); ax.set_yticklabels(lab, fontsize=10)
    ax.xaxis.tick_top(); ax.xaxis.set_label_position("top"); ax.tick_params(length=0)
    plt.setp(ax.get_xticklabels(), rotation=-40, ha="right", rotation_mode="anchor")
    ax.xaxis.tick_bottom()
    for sp in ax.spines.values(): sp.set_visible(False)
    for (i, j), v in np.ndenumerate(H):
        ax.text(j, i, f"{v:.2f}".replace("0.", ".").replace("-.", "−."), ha="center", va="center", fontsize=8.3, color="white" if abs(v) > 0.3 else "#303030")
    ax.set_xticks(np.arange(-.5, len(lab)), minor=True); ax.set_yticks(np.arange(-.5, len(lab)), minor=True)
    ax.grid(which="minor", color="white", lw=1.6); ax.tick_params(which="minor", length=0)
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", pad=10)


heat(fig.add_axes([0.095, 0.22, 0.43, 0.62]), D["cat"], "By food group")
heat(fig.add_axes([0.62, 0.22, 0.36, 0.62]), D["rol"], "By cooking role")
legend_bar(fig, [0.42, 0.07, 0.16, 0.012], DIV, "clash", "go well together")
save(fig, "05_who_pairs_with_whom.png")

# ---------------------------------------------------------------- 6: what makes a pair
fe = sorted(D["feat"], key=lambda e: e["sim"])
fig = frame(17, 9.2, "What makes a pair work?",
            "Like goes with like, above all in sweetness. Combined strength (middle) tells a different story: too much sweet, fruity or briny in both foods hurts,\nwhile earthy and umami richness helps. Bars are correlations with the pairing score across all 3.1 million pairs.")


def bars(ax, key, title, note):
    v = [e[key] for e in fe]; y = np.arange(len(fe))
    ax.barh(y, v, color=[BLUE if x >= 0 else RED for x in v], height=0.62)
    ax.set_yticks(y); ax.set_yticklabels([cap(e["f"]) for e in fe], fontsize=10.5)
    ax.axvline(0, color=BASE, lw=1); ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
    ax.tick_params(length=0); ax.set_title(title, loc="left", fontsize=13, fontweight="bold", pad=36)
    ax.text(0, 1.03, note, transform=ax.transAxes, fontsize=9.5, color=MUTE)
    for yy, x in zip(y, v):
        ax.text(x + (0.012 if x >= 0 else -0.012), yy, f"{x:+.2f}".replace("-", "−"), va="center", ha="left" if x >= 0 else "right", fontsize=9, color=MUTE)


axa = fig.add_axes([0.10, 0.10, 0.22, 0.64]); axa.set_xlim(-0.2, 0.68); bars(axa, "sim", "Being alike helps", "alike in this feature → higher score")
axb = fig.add_axes([0.40, 0.10, 0.18, 0.64]); axb.set_xlim(-0.42, 0.34); bars(axb, "sum", "Having more of it", "both foods strong in it: score up or down")
axb.set_yticklabels([])
d = D["dist"]; dd = [p["d"] for p in d]
axc = fig.add_axes([0.67, 0.10, 0.30, 0.64])
axc.fill_between(dd, [p["q10"] for p in d], [p["q90"] for p in d], color="#cce3fd", lw=0, label="middle 80% of pairs")
axc.plot(dd, [p["m"] for p in d], color=BLUE, lw=3, label="average pair")
axc.axhline(0, color=BASE, lw=1); axc.grid(axis="y", color=GRID, lw=0.8)
for s in ["top", "right"]: axc.spines[s].set_visible(False)
axc.set_xlabel("flavor profiles very alike   →   very different"); axc.set_ylabel("pairing score")
axc.set_title("The more different, the worse the pair", loc="left", fontsize=13, fontweight="bold", pad=36)
axc.text(0, 1.03, "score against distance between flavor profiles", transform=axc.transAxes, fontsize=9.5, color=MUTE)
axc.legend(frameon=False, loc="upper right", fontsize=10)
save(fig, "06_what_makes_a_pair.png")

# ---------------------------------------------------------------- 7: friendly vs picky
sp = np.array([f["sp"] for f in F]) * 100; cl = np.array([f["cl"] for f in F]) * 100
by = lambda a, n, rev=True: list(np.argsort(-a if rev else a)[:n])
friendly = by(sp, 8); picky = by(cl, 8)
loners = [i for i in np.argsort(sp + cl) if rc[i] > 50][:6]
fig = frame(16, 10.6, "Friendly foods and picky foods",
            "Right means a food pairs strongly with many other foods. Up means it clashes with many.\nMost foods sit near the bottom left; a few are guests everything works with, and a few clash with half the pantry.")
ax = fig.add_axes([0.07, 0.09, 0.90, 0.69])
ax.scatter(sp, cl, s=14, c="#d3d3d3", linewidths=0, alpha=0.9, zorder=2)
for grp, col, nm in ((friendly, BLUE, "Friendliest"), (picky, RED, "Pickiest"), (loners[:1], ORANGE, "Wallflowers")):
    ax.scatter(sp[grp], cl[grp], s=62, c=col, edgecolors="white", linewidths=1.2, zorder=4)
texts = []
for grp, col in ((friendly, BLUE), (picky, RED)):
    for i in grp:
        texts.append(ax.text(sp[i], cl[i], F[i]["n"], fontsize=9.6, color=col if col != ORANGE else "#b84d12", fontweight="semibold", path_effects=halo, zorder=5))
adjust_text(texts, x=sp[friendly + picky], y=cl[friendly + picky], ax=ax, arrowprops=dict(arrowstyle="-", color="#9a9a9a", lw=0.5), expand=(1.3, 1.5))
ax.set_xlim(-2, 55)
nz = int(((sp == 0) & (cl == 0)).sum())
ax.annotate(f"{nz} foods pair strongly with nothing\nand clash with nothing", (0, 0), xytext=(2.5, 4.5), fontsize=10, color="#b84d12", fontweight="semibold", arrowprops=dict(arrowstyle="-", color="#b84d12", lw=0.8))
ax.set_xlabel("pairs strongly with this % of all foods"); ax.set_ylabel("clashes with this % of all foods")
ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
for s in ["top", "right"]: ax.spines[s].set_visible(False)
for (x, y, t, h) in ((0.985, 0.97, "friendly and clashy: strong opinions", "right"),):
    pass
ax.text(0.24, 0.985, "PICKY CORNER", transform=ax.transAxes, fontsize=10, color=RED, fontweight="bold", alpha=0.75, va="top")
ax.text(0.99, 0.03, "FRIENDLY CORNER", transform=ax.transAxes, fontsize=10, color=BLUE, fontweight="bold", alpha=0.75, ha="right")
h = [plt.Line2D([], [], marker="o", ls="", color=c, markersize=8, label=l) for c, l in ((BLUE, "Friendliest 8"), (RED, "Pickiest 8"), (ORANGE, "Wallflowers: pair with nothing, clash with nothing"))]
ax.legend(handles=h, frameon=False, loc="upper center", ncol=3, fontsize=10, bbox_to_anchor=(0.5, 1.045))
save(fig, "07_friendly_vs_picky.png")

# ---------------------------------------------------------------- 8: recipes vs model
sur = D["sur"]; nm = lambda i: F[i]["n"]
fig = frame(17, 10.2, "Where recipes and the model disagree",
            f"Across {sur['n_recipe_pairs']:,} food pairs that appear together in recipes, how often two foods are cooked together barely predicts their score (r = {sur['corr']:.2f}).\nPeople cook what is familiar, the model scores what works. The gaps are the interesting part.")
for k, (key, title, note, col, xlim) in enumerate((
        ("cooked_clash", "Cooked together a lot, scored as a clash", "popular combinations the model rates poorly", RED, (-1, 0)),
        ("untried", "Scored as great, never cooked together", "pairs the model loves that share no recipe", BLUE, (0, 1)))):
    ax = fig.add_axes([[0.25, 0.70][k], 0.10, 0.25 if k == 0 else 0.26, 0.64])
    rows = sur[key][:14][::-1]
    y = np.arange(len(rows)); v = [r["s"] for r in rows]
    ax.barh(y, v, color=col, height=0.6)
    ax.set_yticks(y); ax.set_yticklabels([f"{nm(r['a'])} + {nm(r['b'])}" for r in rows], fontsize=10.5)
    ax.set_xlim(*xlim if k == 0 else (0, 1.0)); ax.axvline(0, color=BASE, lw=1)
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    for yy, r in zip(y, rows):
        t = f"{r['s']:+.2f}".replace("-", "−") + (f"  ·  in {r['co']:,} recipes" if "co" in r else "")
        ax.text(r["s"] + (-0.02 if k == 0 else 0.02), yy, t, va="center", ha="right" if k == 0 else "left", fontsize=9, color=MUTE)
    if k == 0: ax.set_xlim(-1.45, 0.02)
    else: ax.set_xlim(0, 1.5)
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", pad=36)
    ax.text(0, 1.03, note, transform=ax.transAxes, fontsize=9.5, color=MUTE)
save(fig, "08_recipes_vs_model.png")
