"""FooDex Data: a landscape of foods that pair alike (charts 11 and 12).

Two foods "pair alike" when they get along with the same other foods, i.e. their rows of the
food-by-food pair-score table are strongly correlated. This script
  1. averages the variant-level pair scores into one 2,415 x 2,415 food table,
  2. measures how alike every two foods' pairing habits are (correlation of their rows),
  3. lets the data find its own families (Ward clustering on those habits, nothing about food groups is used),
  4. lays the foods out in 2-D (UMAP on the same habits) and draws the families on that landscape.
Run from the repo root:  python scripts/make_landscape.py [out_dir]
Needs: numpy pandas scipy scikit-learn umap-learn matplotlib. First run takes a few minutes (reads 8.2 M rows)."""
import sys, os, glob, json
import numpy as np, pandas as pd
from foodex_style import *
from scipy.ndimage import gaussian_filter

OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else "images"
CACHE = os.environ.get("FOODEX_CACHE", os.path.expanduser("~/.cache/foodex"))
os.makedirs(CACHE, exist_ok=True)
DATA = "data/"
K = 22                    # number of families

# ------------------------------------------------------------------ 1. one table of foods
foods = pd.read_csv(DATA + "foods.csv"); foods = foods[foods.status == "active"].reset_index(drop=True)
var = pd.read_csv(DATA + "variants.csv"); var = var[var.matrix_idx.notna()]
pos = {i: k for k, i in enumerate(foods.ingredient_id)}
var["fi"] = var.ingredient_id.map(pos); var = var[var.fi.notna()]
keep = np.array(sorted(var.fi.unique()), int)                   # foods that have at least one profiled variant
remap = {f: k for k, f in enumerate(keep)}
foods = foods.iloc[keep].reset_index(drop=True); n = len(foods)
m2f = np.full(int(var.matrix_idx.max()) + 1, -1)
m2f[var.matrix_idx.astype(int)] = var.fi.astype(int).map(remap)
cf = os.path.join(CACHE, "food_matrix.npy")
if os.path.exists(cf):
    S = np.load(cf)
else:
    tot = np.zeros((n, n)); cnt = np.zeros((n, n))
    for p in sorted(glob.glob(DATA + "pair_scores/*.csv.gz")):
        d = pd.read_csv(p, usecols=["idx_1", "idx_2", "final_score"])
        a = m2f[d.idx_1.values]; b = m2f[d.idx_2.values]; k = (a >= 0) & (b >= 0) & (a != b)
        a, b, s = a[k], b[k], d.final_score.values[k]
        np.add.at(tot, (a, b), s); np.add.at(cnt, (a, b), 1); np.add.at(tot, (b, a), s); np.add.at(cnt, (b, a), 1)
    S = np.where(cnt > 0, tot / np.maximum(cnt, 1), np.nan).astype(np.float32); np.fill_diagonal(S, np.nan)
    np.save(cf, S)
names = foods.name.values
cat = foods.culinary_category.fillna("other").values
pop = (foods.yummly_recipe_count.fillna(0) + foods.epicurious_recipe_count.fillna(0)).values
sw = var.groupby("fi").savory_sweet.mean().reindex(keep).values            # -1 savory ... +1 sweet
sw = pd.Series(sw).fillna(0).values
M = np.where(np.isnan(S), np.nanmean(S, axis=1, keepdims=True), S)
M = M - M.mean(1, keepdims=True)
C = np.corrcoef(M)                                                  # how alike two foods' pairing habits are

# ------------------------------------------------------------------ 2. families and layout
from sklearn.decomposition import PCA
from sklearn.cluster import AgglomerativeClustering
import umap
lab = AgglomerativeClustering(K, linkage="ward").fit_predict(PCA(30, random_state=0).fit_transform(M))
XY = umap.UMAP(n_neighbors=25, min_dist=0.35, metric="correlation", random_state=0).fit_transform(M)
X, Y = XY[:, 0], XY[:, 1]


def family_name(m, k=3):
    """The family's most typical well-known foods: central by habit, then the most cooked-with of the central dozen."""
    cen = m[np.argsort(-C[np.ix_(m, m)].mean(1))[:12]]
    pick = []
    for i in cen[np.argsort(-pop[cen])]:
        if all(names[i].lower() not in names[j].lower() and names[j].lower() not in names[i].lower() for j in pick):
            pick.append(i)
        if len(pick) == k: break
    return pick


fam = []
for c in range(K):
    m = np.where(lab == c)[0]
    fam.append(dict(c=c, m=m, pick=family_name(m), sw=sw[m].mean()))

# ------------------------------------------------------------------ chart 11: the landscape
P = np.c_[X, Y]
nn = np.argsort(np.linalg.norm(P[:, None] - P[None], axis=2), axis=1)[:, 1:11]
agree = (lab[nn] == lab[:, None]).mean()
W, H = 16.2, 15.4
fig = new_fig(W, H, "A landscape of foods that pair alike",
              "Foods that get along with the same partners gather into families, and several of them cut across the food groups.",
              f"Each dot is a food. Two foods sit close when they pair well and badly with the same other foods. The shaded families were found from pairing\nhabits alone, and are named after their best-known members. {agree:.0%} of a food's 10 nearest neighbours belong to its family. Orange is sweet, teal is savory.")
ax = ax_in(fig, W, H, 0.45, 0.8, W - 0.9, H - HDR - 1.0); ax.axis("off")
px, py = np.ptp(X) * 0.04, np.ptp(Y) * 0.04
ax.set_xlim(X.min() - px, X.max() + px); ax.set_ylim(Y.min() - py, Y.max() + py); ax.set_aspect("equal", adjustable="datalim")
gx, gy = np.linspace(X.min() - px, X.max() + px, 260), np.linspace(Y.min() - py, Y.max() + py, 260)
for f in fam:
    m = f["m"]
    Hh, _, _ = np.histogram2d(X[m], Y[m], bins=[len(gx), len(gy)], range=[[gx[0], gx[-1]], [gy[0], gy[-1]]])
    Z = gaussian_filter(Hh.T, 5.5)
    col = SS((f["sw"] + 1) / 2)
    ax.contourf(gx, gy, Z, levels=[Z.max() * 0.16, 1e9], colors=[col], alpha=0.16, zorder=0)
    ax.contour(gx, gy, Z, levels=[Z.max() * 0.16], colors=[col], linewidths=0.7, alpha=0.55, zorder=1)
o = np.argsort(pop)
ax.scatter(X[o], Y[o], s=np.clip(6 + 2.6 * np.log1p(pop[o]), 6, 36), c=sw[o], cmap=SS, vmin=-1, vmax=1, alpha=0.93, linewidths=0.4, edgecolors=PAPER, zorder=2)
items = []
for f in fam:
    m = f["m"]; med = np.array([np.median(X[m]), np.median(Y[m])])
    near = m[np.argsort(np.linalg.norm(P[m] - med, axis=1))[:max(5, len(m) // 3)]]
    txt = " · ".join(names[i] for i in f["pick"])
    words = txt.split(" · ")
    txt = "\n".join([" · ".join(words[:2]), words[2]]) if len(words) > 2 else txt
    items.append(dict(x=np.median(X[near]), y=np.median(Y[near]), text=txt, fs=10.3, fw="bold", color=INK, center=True,
                      radii=(0, 30, 60, 100, 150), halo=HALO_BIG, prio=len(m)))
items.sort(key=lambda t: -t["prio"])
place_labels(fig, ax, items)
save(fig, "11_landscape_of_look_alikes.png", OUT_DIR)

# ------------------------------------------------------------------ chart 12: same partners
pairs = [("Beef", "Lamb"), ("Strawberry", "Raspberry"), ("Salmon", "Shrimp"), ("Strawberry", "Beef")]
ix = {nm: i for i, nm in enumerate(names)}
W, H = 16.2, 7.6
fig = new_fig(W, H, "Look-alikes get along with the same foods",
              "Each dot is one other food. The closer the dots hug a diagonal line, the more two foods share partners.",
              "Across: how well the other food pairs with the first. Up: how well it pairs with the second. r is the correlation across all other foods.\nThe last panel is a deliberate mismatch.")
pw, ph, gx0 = 3.3, 3.4, 0.6
x0 = (W - (4 * pw + 3 * gx0)) / 2
for k, (a, b) in enumerate(pairs):
    i, j = ix[a], ix[b]
    m = np.ones(n, bool); m[[i, j]] = False
    xa, ya = S[i, m], S[j, m]
    ok = ~(np.isnan(xa) | np.isnan(ya)); xa, ya = xa[ok], ya[ok]
    l = x0 + k * (pw + gx0); bt = 0.95
    axp = ax_in(fig, W, H, l, bt, pw, ph)
    axp.plot([-1, 1], [-1, 1], color=RULE, lw=1.0, zorder=0)
    axp.scatter(xa, ya, s=5, c=sw[m][ok], cmap=SS, vmin=-1, vmax=1, alpha=0.55, linewidths=0, zorder=2)
    axp.set_xlim(-0.9, 0.95); axp.set_ylim(-0.9, 0.95)
    axp.set_xticks([-0.5, 0, 0.5]); axp.set_yticks([-0.5, 0, 0.5]); axp.tick_params(labelsize=8.5, length=2)
    for sp in ("top", "right"): axp.spines[sp].set_visible(False)
    r = np.corrcoef(xa, ya)[0, 1]
    axp.set_xlabel(f"pairs with {a}", fontsize=9.5); axp.set_ylabel(f"pairs with {b}", fontsize=9.5)
    fig.text(l / W, (bt + ph + 0.52) / H, f"{a} and {b}", fontproperties=title_fp(14), va="bottom")
    fig.text(l / W, (bt + ph + 0.47) / H, f"r = {r:+.2f}", fontsize=10.5, color=INDIGO if r > 0.5 else RASP, fontweight="bold", va="top")
save(fig, "12_same_partners.png", OUT_DIR)
json.dump([dict(family=[names[i] for i in f["pick"]], size=int(len(f["m"]))) for f in fam], open(os.path.join(CACHE, "families.json"), "w"), indent=1)
