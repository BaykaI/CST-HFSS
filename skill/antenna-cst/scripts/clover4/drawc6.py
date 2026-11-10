"""Вид антенн с разъёмом в центре (cab=6): верхний слой, нижний слой с площадкой разъёма, вид сбоку со стаканом.
python drawc6.py out.png A1=runs/p6a1_best.json A2=runs/p6a2_best.json"""
import sys, json, re, ast, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from draw import shapes

src = open("clover.py", encoding="utf-8").read()
C6 = ast.literal_eval(re.search(r"C6_DEF = (\{.*?\})", src, re.S).group(1))
NAMES = {"A1": "А1 1150–1300 МГц", "A2": "А2 1550–1610 МГц", "A3": "А3 2300–2500 МГц", "A4": "А4 5000–5200 МГц"}
out = sys.argv[1]
items = [a.split("=", 1) for a in sys.argv[2:]]
CU, CB, BG = "#c8902a", "#2a6ec8", "#cfe3c0"


def fill(ax, g, **kw):
    for p in getattr(g, "geoms", [g]):
        x, y = p.exterior.xy
        ax.fill(x, y, **kw)
        for h in p.interiors:
            x, y = h.xy
            ax.fill(x, y, fc=BG, ec="k", lw=0.3)


fig, axs = plt.subplots(len(items), 3, figsize=(17, 5.9 * len(items)), gridspec_kw={"width_ratios": [1, 1, 0.9]})
axs = np.atleast_2d(axs)
for row, (nm, fn) in zip(axs, items):
    P = json.load(open(fn))
    for k, v in C6.items():
        P.setdefault(k, v)
    P["rot"] = 45.0          # в осях платы лепестки X± идут по диагонали ячейки
    top, bot = shapes(P)
    rnd = float(P.get("frnd", 0)) > 0
    T = unary_union([Polygon(s) for s in top] + [Point(0, 0).buffer(P["rtop"])])
    pad = Point(0, 0).buffer(P["frnd"]) if rnd else box(-P["fl"], -P["fl"], P["fl"], P["fl"])
    B = unary_union([Polygon(s) for s in bot] + [Point(0, 0).buffer(P["rpad"]), pad]).difference(Point(0, 0).buffer(P["ra"]))
    h = 50
    for ax, g, col, t in ((row[0], T, CU, "верхний слой"), (row[1], B, CB, "нижний слой (вид сверху сквозь плату)")):
        ax.add_patch(Rectangle((-h, -h), 2 * h, 2 * h, fc=BG, ec="k"))
        fill(ax, g, fc=col, ec="k", lw=0.3)
        ax.add_patch(Circle((0, 0), P["rsp"], fc="#e05030", ec="k", lw=0.4, zorder=5))
        ax.set_xlim(-h - 2, h + 2); ax.set_ylim(-h - 2, h + 2); ax.set_aspect("equal")
        ax.set_title(f"{NAMES[nm]}: {t}", fontsize=11); ax.set_xlabel("мм")
    # контур фланца/стакана на нижнем виде
    if rnd:
        row[1].add_patch(Circle((0, 0), P["frnd"], fc="none", ec="k", ls="--", lw=0.8))
    else:
        row[1].add_patch(Rectangle((-P["fl"], -P["fl"]), 2 * P["fl"], 2 * P["fl"], fc="none", ec="k", ls="--", lw=0.8))
    if P["sl"] > 0:
        row[1].add_patch(Circle((0, 0), P["srad"] + P["st"], fc="none", ec="#a03030", ls=":", lw=1.0))
    # вид сбоку (разрез по оси разъёма)
    ax = row[2]
    zs = P["sgap"] + P["sl"]
    zmax = zs + P["st"] + 25
    ax.add_patch(Rectangle((-h, 0), 2 * h, P["tsub"], fc="#9cc27a", ec="k"))
    Lx = P["rr"] + P["Lx"]
    ax.add_patch(Rectangle((0, P["tsub"]), Lx, 0.6, fc=CU, ec="k", lw=0.3))      # верхний лепесток X+
    ax.add_patch(Rectangle((-Lx, -0.6), Lx, 0.6, fc=CB, ec="k", lw=0.3))        # нижний лепесток X-
    fw = P["frnd"] if rnd else P["fl"]
    ax.add_patch(Rectangle((-fw, -P["fh"]), 2 * fw, P["fh"], fc="#b8b8b8", ec="k", label="корпус разъёма"))
    ax.add_patch(Rectangle((-P["rb"], -zmax), 2 * P["rb"], zmax - P["fh"], fc="#d0d0d0", ec="k", lw=0.5,
                           label="ответная часть и кабель"))
    if P["sl"] > 0:
        for s in (-1, 1):
            ax.add_patch(Rectangle((s * P["srad"] if s > 0 else -P["srad"] - P["st"], -zs), P["st"], P["sl"],
                                   fc="#a03030", ec="k", lw=0.4))
        ax.add_patch(Rectangle((-P["srad"] - P["st"], -zs - P["st"]), 2 * (P["srad"] + P["st"]), P["st"], fc="#a03030",
                               ec="k", lw=0.4, label=f"стакан λ/4: ⌀{2 * (P['srad'] + P['st']):.0f} × {P['sl']:.1f} мм"))
    else:
        zmax = 30
    ax.plot([0, 0], [-zmax, P["tsub"] + 0.6], color="#e05030", lw=1.5, label="штырь (жила)")
    ax.set_xlim(-h * 0.6, h * 0.6); ax.set_ylim(-zmax, 12); ax.set_aspect("equal")
    ax.set_title(f"{NAMES[nm]}: вид сбоку (разрез по X)", fontsize=11); ax.set_xlabel("мм"); ax.legend(fontsize=8, loc="lower right")
    ax.annotate("плата FR-4 1,5", (h * 0.3, 0.7), fontsize=8)
fig.tight_layout()
fig.savefig(out, dpi=110)
