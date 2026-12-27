"""Draw figures/russian_operations_eu.{png,svg} from data/processed/operations_eu.csv."""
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
INK, INK2, EUFILL, OTHER = "#191919", "#666666", "#dcdfe4", "#f1f1f1"
G = {"Sabotage, arson, vandalism & violence": "#f47230", "Drones, spying on sites & airspace disruption": "#257de0",
     "Influence & coercion": "#00b894", "Purpose unclear": "#8c8c8c"}
ORDER = list(G)
d = pd.read_csv(R / "data/processed/operations_eu.csv", keep_default_na=False)
d["o"] = d.group.map(ORDER.index); d = d.sort_values(["o", "year"])
bc = d[d.eu_countries != ""].assign(c=d.eu_countries.str.split(";")).explode("c")
N, NC = len(d), bc.c.nunique()

W, H = 8, 11.9
fig = plt.figure(figsize=(W, H), dpi=200, facecolor="white")
T = lambda x, y, s, size=9, **k: fig.text(x / W, y / H, s, **{"fontsize": size, "color": INK, "va": "top", **k})
T(.4, 11.6, f"{N} Russia-linked operations against the EU", 21, weight="bold")
T(.4, 11.18, f"Sabotage, arson, drones, assassination plots and influence campaigns have reached {NC} of 27 member states\nsince 2022. Each dot is one operation, including foiled plots, linked to Russia by officials or investigators.", 10.2, color=INK2, linespacing=1.35)
x = .4
for name, w in zip(ORDER, (2.28, 2.62, 1.36, 1)):
    fig.add_artist(matplotlib.lines.Line2D([(x + .06) / W], [10.52 / H], marker="o", ms=7, color=G[name], mec="none"))
    T(x + .17, 10.52, name, 7.9, va="center"); x += w

# --- map
ax = fig.add_axes([0, 3.95 / H, 1, 6.42 / H]); ax.set_axis_off(); ax.set_aspect("equal")
P = Transformer.from_crs(4326, 3035, always_xy=True).transform

eu = set("Austria Belgium Bulgaria Croatia Cyprus Czechia Denmark Estonia Finland France Germany Greece Hungary Ireland Italy Latvia Lithuania Luxembourg Malta Netherlands Poland Portugal Romania Slovakia Slovenia Spain Sweden".split())
seen = set()
for f in json.load(open(R / "data/raw/europe_50m.geojson"))["features"]:
    n = f["properties"]["name"]; iseu = n in eu; seen |= {n} & eu
    g = transform(P, shape(f["geometry"]))
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon": continue
        path = Path.make_compound_path(*[Path(list(r.coords), closed=True) for r in [p.exterior, *p.interiors]])
        ax.add_patch(PathPatch(path, fc=EUFILL if iseu else OTHER, ec="white" if iseu else OTHER, lw=.7, zorder=2 if iseu else 1))
assert seen == eu, eu - seen
ax.set_xlim(2.42e6, 6.62e6); ax.set_ylim(1.45e6, 1.45e6 + 4.2e6 * 6.42 / 8)
C = {"Germany": (10.3, 50.9), "Poland": (19.4, 52.2), "France": (2.4, 46.9), "Estonia": (25.7, 58.95), "Netherlands": (5.5, 52.75), "Belgium": (4.0, 50.55),
     "Lithuania": (23.7, 55.05), "Romania": (25, 45.8), "Latvia": (25.2, 56.75), "Finland": (26.2, 62.6), "Spain": (-3.8, 40.2), "Sweden": (15.2, 60.2), "Czechia": (15.3, 49.7),
     "Italy": (12.3, 43.1), "Denmark": (9.4, 56), "Bulgaria": (25.2, 42.6), "Austria": (14.2, 47.4), "Ireland": (-8, 53.1), "Cyprus": (33.1, 35), "Greece": (22, 39.4), "Slovakia": (19.4, 48.7)}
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
multi = int((d.eu_countries.str.count(";") > 0).sum())
ax.text(.05, .965, f"Where they hit\n", transform=ax.transAxes, fontsize=11, weight="bold", va="top", color=INK)
ax.text(.05, .93, f"Dots mark the country, not the exact site.\n{multi} operations hit several EU countries\nand appear once in each.", transform=ax.transAxes, fontsize=7.8, va="top", color=INK2, linespacing=1.35)

# --- years
bx = fig.add_axes([.4 / W, 1.7 / H, 7.2 / W, 2.0 / H]); bx.set_axis_off(); bx.set_xlim(0, 7.2); bx.set_ylim(0, 2.0)
T(.4, 3.72, "When they began", 11, weight="bold")
xs = [.0, 1.2, 2.45, 4.1, 5.55]; rows_n = 8; s = .152
for x0, (y, g) in zip(xs, d.groupby("year")):
    live = y < 2026
    for i, grp in enumerate(g.sort_values("o").group):
        bx.add_patch(Circle((x0 + .07 + (i // rows_n) * s, .33 + (i % rows_n) * s), .062, fc=G[grp] if live else "white", ec=G[grp], lw=0 if live else 1.5))
    bx.text(x0, .17, f"{y}", fontsize=9, va="center", weight="bold", color=INK); bx.text(x0 + .37, .17, f"{len(g)}" + ("" if live else " found so far"), fontsize=9, va="center", color=INK2)
bx.plot([5.33] * 2, [.1, 1.62], color="#c2c2c2", lw=.8)
bx.text(5.98, 1.55, "2026 is a partial count from\nother sources: only cases that\nofficials publicly linked to\nRussia. It does not show a fall.", fontsize=7.4, va="top", color=INK2, linespacing=1.3)

# --- left out + sources
fig.add_artist(matplotlib.lines.Line2D([.4 / W, 7.6 / W], [1.66 / H] * 2, color="#e7e7e7", lw=.8))
T(.4, 1.54, "What the dots leave out", 9.5, weight="bold")
for x, t in ((.4, "Cyberattacks without a physical effect.\nThe Leiden team left these out as “hundreds\nif not thousands” too many to tally."),
             (2.9, "Most drone sightings. An open database lists\n214 confirmed EU drone incidents in 2025–26;\nauthorities tied just 6 to Russia."),
             (5.4, "Anything never made public. The source\ndata calls itself “speculative” and\n“likely to be incomplete”.")):
    T(x, 1.33, t, 7.4, color=INK2, linespacing=1.35)
T(.4, .7, "Sources: B. Schuurman, Russian Operations Against Europe Dataset v4, Leiden University (CC BY 4.0), 2022–25, multi-year operations merged and non-EU cases removed;\n"
  "author’s compilation of news and official statements, 2026 (to 26 Dec); European Observatory of Drone Incidents (CC BY 4.0). Map: Natural Earth.\n"
  "Links to Russia range from court findings to official suspicion or a matching pattern. Russia denies involvement. Method and data: see repository.", 6.3, color=INK2, linespacing=1.4)
for e in ("png", "svg"): fig.savefig(R / f"figures/russian_operations_eu.{e}", facecolor="white", metadata={"Date": None} if e == "svg" else None)
