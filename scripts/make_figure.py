"""Draw figures/russian_operations_europe.{png,svg} from data/processed/operations_europe.csv."""
import json, math, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd
from matplotlib.patches import Circle, PathPatch
from matplotlib.path import Path
from pyproj import Transformer
from shapely.geometry import shape
import warnings; warnings.filterwarnings("ignore")
from shapely.ops import transform
R = pathlib.Path(__file__).resolve().parents[1]
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "svg.fonttype": "none", "svg.hashsalt": "x"})
INK, INK2, LAND, OTHER = "#191919", "#666666", "#dcdfe4", "#f1f1f1"
G = {"Sabotage, arson, vandalism & violence": "#f47230", "Drones, spying on sites & airspace disruption": "#257de0",
     "Influence & coercion": "#00b894", "Purpose unclear": "#8c8c8c"}
ORDER = list(G)
d = pd.read_csv(R / "data/processed/operations_europe.csv", keep_default_na=False)
d["o"] = d.group.map(ORDER.index); d = d.sort_values(["o", "year"])
bc = d[d.countries != ""].assign(c=d.countries.str.split(";")).explode("c")
N, NC = len(d), bc.c.nunique()

W, H = 8, 9.75
fig = plt.figure(figsize=(W, H), dpi=200, facecolor="white")
T = lambda x, y, s, size=9, **k: fig.text(x / W, y / H, s, **{"fontsize": size, "color": INK, "va": "top", **k})
T(.4, 9.45, f"{N} Russia-linked operations against Europe", 21, weight="bold")
T(.4, 9.0, f"Since 1991, {NC} countries have been hit. Each dot is one operation, including foiled plots. Excludes Ukraine and Belarus.", 9.6, color=INK2)
x = .4
for name, w in zip(ORDER, (2.28, 2.62, 1.36, 1)):
    fig.add_artist(matplotlib.lines.Line2D([(x + .06) / W], [8.55 / H], marker="o", ms=7, color=G[name], mec="none"))
    T(x + .17, 8.55, name, 7.9, va="center"); x += w

# --- map
ax = fig.add_axes([0, 1.95 / H, 1, 6.42 / H]); ax.set_axis_off(); ax.set_aspect("equal")
P = Transformer.from_crs(4326, 3035, always_xy=True).transform

eu = set("Austria Belgium Bulgaria Croatia Cyprus Czechia Denmark Estonia Finland France Germany Greece Hungary Ireland Italy Latvia Lithuania Luxembourg Malta Netherlands Poland Portugal Romania Slovakia Slovenia Spain Sweden".split())
europe = eu | {"Albania", "Andorra", "Bosnia and Herzegovina", "Iceland", "Kosovo", "Liechtenstein", "Moldova", "Monaco", "Montenegro", "North Macedonia", "Norway",
               "San Marino", "Republic of Serbia", "Switzerland", "United Kingdom", "Vatican"}
PARTS = {"Aland", "Faroe Islands", "Guernsey", "Isle of Man", "Jersey"}  # drawn like the states they belong to or depend on
seen = set()
for f in json.load(open(R / "data/raw/europe_50m.geojson"))["features"]:
    n = f["properties"]["name"]; ineur = n in europe | PARTS; seen |= {n} & europe
    g = transform(P, shape(f["geometry"]))
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon": continue
        path = Path.make_compound_path(*[Path(list(r.coords), closed=True) for r in [p.exterior, *p.interiors]])
        ax.add_patch(PathPatch(path, fc=LAND if ineur else OTHER, ec="white" if ineur else OTHER, lw=.7, zorder=2 if ineur else 1))
assert seen == europe, europe - seen
ax.set_xlim(2.42e6, 6.62e6); ax.set_ylim(1.45e6, 1.45e6 + 4.2e6 * 6.42 / 8)
C = {"Germany": (10.3, 50.9), "Poland": (19.4, 52.2), "France": (2.4, 46.9), "Estonia": (25.7, 58.95), "Netherlands": (5.5, 52.75), "Belgium": (4.0, 50.55),
     "Lithuania": (23.7, 55.05), "Romania": (25, 45.8), "Latvia": (25.2, 56.75), "Finland": (26.2, 62.6), "Spain": (-3.8, 40.2), "Sweden": (15.2, 60.2), "Czechia": (15.3, 49.7),
     "Italy": (12.3, 43.1), "Denmark": (9.4, 56), "Bulgaria": (25.2, 42.6), "Austria": (14.2, 47.4), "Ireland": (-8, 53.1), "Cyprus": (33.1, 35), "Greece": (22, 39.4), "Slovakia": (19.4, 48.7), "Hungary": (19.3, 46.9),
     "United Kingdom": (-1.4, 52.6), "Norway": (9.3, 61.0), "Switzerland": (8.1, 46.75), "Moldova": (28.6, 47.1), "Montenegro": (19.2, 42.8), "North Macedonia": (21.7, 41.5)}
assert set(bc.c) <= set(C), set(bc.c) - set(C)
SP = 47e3
def pack(n):
    pts = [(SP * (i + (j % 2) / 2), SP * j * .87) for i in range(-6, 7) for j in range(-6, 7)]
    best = None
    for ox, oy in ((0, 0), (SP / 2, 0), (0, SP * .43), (SP / 4, SP * .43)):
        q = sorted(((a - ox, b - oy) for a, b in pts), key=lambda p: math.hypot(*p))[:n]
        s = sum(a * a + b * b for a, b in q)
        if best is None or s < best[0] - 1: best = (s, q)
    q = best[1]; mx, my = sum(p[0] for p in q) / n, sum(p[1] for p in q) / n
    return sorted(((a - mx, b - my) for a, b in q), key=lambda p: (-round(p[1]), p[0]))
def cluster(cx, cy, rows, label):
    q = pack(len(rows))
    for (dx, dy), (grp, yr) in zip(q, rows):
        ax.add_patch(Circle((cx + dx, cy + dy), 20e3, fc=G[grp], ec="white", lw=.5, zorder=5))
    top = max(p[1] for p in q)
    ax.text(cx, cy + top + 27e3, label, ha="center", va="bottom", fontsize=7.6, color=INK, zorder=6, weight="bold",
            path_effects=[matplotlib.patheffects.withStroke(linewidth=2, foreground="white", alpha=.85)])
import matplotlib.patheffects
for c, g in bc.groupby("c"):
    cluster(*P(*C[c]), list(zip(g.group, g.year)), f"{c} {len(g)}")
sea = d[d.at_sea_only == "True"] if d.at_sea_only.dtype == object else d[d.at_sea_only]
cluster(*P(19.0, 57.3), list(zip(sea.group, sea.year)), f"At sea {len(sea)}")

# --- growth: running total per type, one small panel each, shared scale
T(.4, 1.85, "Running total since 1991", 11, weight="bold")
cum = d.groupby(["year", "o"]).size().unstack(fill_value=0).reindex(range(1991, 2027), fill_value=0).cumsum()
assert cum.iloc[-1].sum() == N
PW, GAP = 1.6, .2
for o, name in enumerate(ORDER):
    bx = fig.add_axes([(.65 + o * (PW + GAP) - o * .083) / W, .62 / H, PW / W, .9 / H]); bx.set_axis_off()
    bx.set_xlim(1991, 2026); bx.set_ylim(0, 108)
    for v in (0, 50, 100):
        bx.plot([1991, 2026], [v, v], color="#c2c2c2" if v == 0 else "#e6e6e6", lw=.8, zorder=1)
        if o == 0: bx.text(1989.8, v, f"{v}", ha="right", va="center", fontsize=7.5, color=INK2)
    bx.fill_between(cum.index, cum[o], color=G[name], alpha=.15, lw=0, zorder=2)
    bx.plot(cum.index, cum[o], color=G[name], lw=2, solid_capstyle="round", clip_on=False, zorder=3)
    for y, ha in ((1991, "left"), (2026, "right")): bx.text(y, -7, f"{y}", ha=ha, va="top", fontsize=7.5, color=INK2)
T(.4, .3, "Sources: B. Schuurman, Leiden University (CC BY 4.0, adapted); A. Casey & L. Way, University of Toronto; author’s compilation. Map: Natural Earth. Data to 26 Dec 2026.", 6.6, color=INK2)
for e in ("png", "svg"): fig.savefig(R / f"figures/russian_operations_europe.{e}", facecolor="white", metadata={"Date": None} if e == "svg" else None)
