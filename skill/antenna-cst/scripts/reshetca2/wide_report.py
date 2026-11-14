# -*- coding: utf-8 -*-
"""Отчёт по расширению луча: итог\\Широкий_луч.png и итог\\Широкий_луч.csv (по итог\\wide2_*.json)."""
import csv
import glob
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from synth import Array, FR, TH, PHr, SIN, DA, beam  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
IT = os.path.join(HERE, "итог")
X = np.r_[-TH[::-1][:-1], TH]
CUTS = {"E": 30, "H": 0, "D": 15}
MODE = {"amp": "только амплитуды", "phase": "только фазы", "both": "амплитуды и фазы"}
ru = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",").replace("-", "−")


def pattern(A, a, f):
    Et, Ep = A.field(a, f)
    Eco = Et * np.sin(PHr) + Ep * np.cos(PHr)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * SIN).sum() * DA) + 1e-30)


def cut(D, ip):
    io = (ip + 60) % 120
    return np.r_[D[::-1, io][:-1], D[:, ip]]


def width(y, lev):
    c = 180
    if y[c] < lev:
        return 0.0
    j = c
    while j > 0 and y[j - 1] >= lev:
        j -= 1
    k = c
    while k < len(y) - 1 and y[k + 1] >= lev:
        k += 1
    xl = X[j] - (y[j] - lev) / max(y[j] - y[j - 1], 1e-9) if j > 0 else X[j]
    xr = X[k] + (y[k] - lev) / max(y[k] - y[k + 1], 1e-9) if k < len(y) - 1 else X[k]
    return float(xr - xl)


def summary(A, a):
    W, sll, D0, wE, wH = 1e9, -99, [], [], []
    for f in FR:
        D = pattern(A, a, f)
        pk = D[TH <= 90].max()
        w = {k: width(cut(D, ip), pk - 3) for k, ip in CUTS.items()}
        W = min(W, min(w.values()))
        sll = max(sll, beam(D)["sll"])
        D0.append(D[0, 0])
        wE.append(w["E"])
        wH.append(w["H"])
    return dict(W=W, sll=sll, D0=float(np.mean(D0)), vswr=A.vswr(a), wE=float(np.mean(wE)), wH=float(np.mean(wH)))


ARR = {"C3": "pp_g25_d8_S", "B4": "pp_g32_d6p5_S", "C1": "pp_p20_d8_S"}
arrays = {k: Array(v) for k, v in ARR.items()}
res = {}
for f in sorted(glob.glob(os.path.join(IT, "wide2_*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    lab = os.path.basename(f).split("_")[1]
    if lab not in arrays:
        continue
    A = arrays[lab]
    a = np.array(d["amp"]) * np.exp(1j * np.radians(d["ph"]))
    s = summary(A, a)
    s.update(mode=d["mode"], Dmin=d["Dmin"], file=os.path.basename(f), a=a)
    res.setdefault(lab, []).append(s)
uni = {lab: summary(A, np.ones(A.N, complex)) for lab, A in arrays.items()}
ok = lambda s: s["sll"] <= -9.9 and s["vswr"] <= 1.505          # ограничения выполнены


def best(lab, mode, Dmin=None):
    c = [s for s in res.get(lab, []) if s["mode"] == mode and ok(s) and (Dmin is None or s["Dmin"] == Dmin)]
    return max(c, key=lambda s: s["W"]) if c else None


# ---------------- рисунок
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})
fig = plt.figure(figsize=(15, 5.2))
ax1 = fig.add_subplot(1, 3, 1)
for mode, col, mk in (("amp", "#1f4e8c", "o"), ("phase", "#2a9d8f", "s"), ("both", "#a33a1a", "D")):
    pts = {}
    for s in res["C3"]:
        if s["mode"] == mode and ok(s):
            key = round(s["D0"], 1)
            if key not in pts or s["W"] > pts[key][1]:
                pts[key] = (s["D0"], s["W"])
    P = sorted(pts.values())
    if P:
        ax1.plot(*zip(*P), mk + "-", color=col, ms=5, lw=1.2, label="C3: " + MODE[mode])
for lab, mk in (("B4", "^"), ("C1", "v")):
    for mode, col in (("amp", "#1f4e8c"), ("phase", "#2a9d8f"), ("both", "#a33a1a")):
        b = best(lab, mode)
        if b:
            ax1.plot(b["D0"], b["W"], mk, color=col, mfc="white", ms=7, mew=1.4)
    ax1.plot([], [], mk, color="k", mfc="white", label="%s (цвет - режим)" % lab)
ax1.plot(uni["C3"]["D0"], uni["C3"]["W"], "*", color="k", ms=11, label="C3: равномерное")
Q = json.load(open(os.path.join(IT, "wide_quad.json"), encoding="utf-8"))
for lab, col in (("C3", "#555"), ("B4", "#999")):
    P = [(r[2], r[1]) for r in Q[lab]["ped"] if r[3] <= -9.95 and r[4] <= 1.5 and r[1] > 0]
    ax1.plot(*zip(*sorted(P)), "x--", color=col, ms=4, lw=0.9, label="%s: пьедестал + квадр. фаза" % lab)
    ax1.plot(Q[lab]["elem"][1], Q[lab]["elem"][0], "P", color=col, ms=8)
ax1.plot([], [], "P", color="#555", label="один излучатель в решётке (C3 / B4)")
Dg = np.linspace(7, 25, 60)
ax1.plot(Dg, np.sqrt(41253 / 10 ** (Dg / 10)), "k:", lw=1, label="D ≈ 41253/θ²")
ax1.set_xlabel("КНД по оси, дБи (среднее 33–35 ГГц)")
ax1.set_ylabel("Ширина луча W по −3 дБ, град (мин. по E/H/D и полосе)")
ax1.grid(alpha=0.3)
ax1.legend(fontsize=7.5, loc="upper right")
ax1.set_title("Ширина луча и КНД: УБЛ ≤ −10 дБ, акт. КСВН ≤ 1,5, |a| ≥ 0,1", fontsize=9)
# сечения
ax2 = fig.add_subplot(1, 3, 2)
A = arrays["C3"]
e1 = np.zeros(A.N, complex)
e1[np.argmin(np.hypot(A.pos[:, 0], A.pos[:, 1]))] = 1
lines = [("равномерное", np.ones(A.N, complex), "k", "-"), ("один излучатель", e1, "#999", ":")]
for mode, Dmin, col, ls in (("amp", None, "#1f4e8c", "--"), ("phase", None, "#2a9d8f", "-."), ("both", None, "#a33a1a", "-")):
    b = best("C3", mode, Dmin)
    if b:
        lines.append(("%s (W %s°, КНД %s)" % (MODE[mode], ru(b["W"], 0), ru(b["D0"])), b["a"], col, ls))
for nm, a, col, ls in lines:
    D = pattern(A, a, "34")
    for ip, lw, alpha in ((0, 1.4, 1.0), (30, 0.9, 0.55)):
        y = cut(D, ip)
        ax2.plot(X, y - D[TH <= 90].max(), ls, color=col, lw=lw, alpha=alpha, label=nm if ip == 0 else None)
ax2.axhline(-3, color="#888", lw=0.6, ls=":")
ax2.set_xlim(-90, 90)
ax2.set_ylim(-30, 1)
ax2.set_xlabel("θ, град (жирно - H-плоскость, тонко - E-плоскость), 34 ГГц")
ax2.set_ylabel("Нормированная ДН, дБ")
ax2.grid(alpha=0.3)
ax2.legend(fontsize=7, loc="lower center")
ax2.set_title("C3: сечения ДН самых широких лучей", fontsize=9)
# карты амплитуд и фаз
b = best("C3", "both")
ax3 = fig.add_subplot(2, 6, 5)
ax4 = fig.add_subplot(2, 6, 6)
xs = np.unique(np.round(A.pos[:, 0], 3))
M = np.full((len(xs), len(xs)), np.nan)
P = np.full_like(M, np.nan)
for (x, y), a in zip(A.pos, b["a"]):
    i, j = np.searchsorted(xs, round(y, 3)), np.searchsorted(xs, round(x, 3))
    M[len(xs) - 1 - i, j] = abs(a)
    P[len(xs) - 1 - i, j] = np.degrees(np.angle(a))
for ax, Z, ttl, cm, vr in ((ax3, M, "амплитуда", "Greys", (0, 1)), (ax4, P, "фаза, град", "twilight", (-180, 180))):
    ax.imshow(Z, cmap=cm, vmin=vr[0], vmax=vr[1])
    for i in range(Z.shape[0]):
        for j in range(Z.shape[1]):
            ax.text(j, i, ru(Z[i, j], 2 if ttl == "амплитуда" else 0), ha="center", va="center", fontsize=6.5,
                    color="r" if ttl == "амплитуда" else "k")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("C3, самый широкий: " + ttl, fontsize=8)
ax5 = fig.add_subplot(2, 3, 6)
ax5.axis("off")
txt = ["Лучшие допустимые решения (УБЛ ≤ −10 дБ, КСВН ≤ 1,5):"]
for lab in ("C3", "B4", "C1"):
    txt.append("%s: равномерное W %s°, КНД %s; один излучатель W %s°, КНД %s" % (
        lab, ru(uni[lab]["W"], 0), ru(uni[lab]["D0"]), ru(Q[lab]["elem"][0], 0), ru(Q[lab]["elem"][1])))
    qb = max((r for r in Q[lab]["uni"] + Q[lab]["ped"] if r[3] <= -9.95 and r[4] <= 1.5), key=lambda r: r[1])
    txt.append("   квадр. фаза β %s°: W %s°, КНД %s, УБЛ %s" % (ru(qb[0], 0), ru(qb[1], 0), ru(qb[2]), ru(qb[3])))
    for mode in ("amp", "phase", "both"):
        bb = best(lab, mode)
        if bb:
            txt.append("   %s: W %s°, КНД %s, УБЛ %s, КСВН %s" % (MODE[mode], ru(bb["W"], 0), ru(bb["D0"]), ru(bb["sll"]), ru(bb["vswr"], 2)))
ax5.text(0, 1, "\n".join(txt), va="top", fontsize=7.6, family="DejaVu Sans")
fig.tight_layout()
fig.savefig(os.path.join(IT, "Широкий_луч.png"), dpi=125)
with open(os.path.join(IT, "Широкий_луч.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["решётка", "режим", "КНД_min", "W, град", "W_E средн.", "W_H средн.", "КНД по оси", "УБЛ", "акт. КСВН", "ограничения", "файл"])
    for lab in res:
        for s in sorted(res[lab], key=lambda s: (s["mode"], s["Dmin"])):
            w.writerow([lab, MODE[s["mode"]], ru(s["Dmin"], 0), ru(s["W"]), ru(s["wE"]), ru(s["wH"]), ru(s["D0"], 2), ru(s["sll"]), ru(s["vswr"], 2),
                        "да" if ok(s) else "нет", s["file"]])
    for lab, u in uni.items():
        w.writerow([lab, "равномерное", "", ru(u["W"]), ru(u["wE"]), ru(u["wH"]), ru(u["D0"], 2), ru(u["sll"]), ru(u["vswr"], 2), "да", ""])
# сводка для статьи: лучшие допустимые по режимам, фронт C3 «амплитуды и фазы», равномерное, один излучатель, квадр. фаза
cl = lambda s: {k: (v.tolist() if k == "a" else v) for k, v in s.items() if k != "a"} if s else None
front = {}
for s in res["C3"]:
    if s["mode"] == "both" and ok(s) and (s["Dmin"] not in front or s["W"] > front[s["Dmin"]]["W"]):
        front[s["Dmin"]] = cl(s)
summ = {lab: {"uni": uni[lab], "elem": Q[lab]["elem"], "best": {m: cl(best(lab, m)) for m in MODE},
              "quad": max((r for r in Q[lab]["uni"] + Q[lab]["ped"] if r[3] <= -9.95 and r[4] <= 1.5), key=lambda r: r[1]),
              "quad_ped": [r for r in Q[lab]["ped"]], "quad_uni": [r for r in Q[lab]["uni"]]} for lab in ARR}
summ["C3"]["front_both"] = [front[k] for k in sorted(front)]
for lab, Ar in arrays.items():                     # «только амплитуды»: кто упирается в КСВН и почему (по (4) статьи)
    a = best(lab, "amp")["a"]
    g = np.abs(np.einsum("fij,j->fi", Ar.S, a) / a)
    fi, i = np.unravel_index(np.argmax(g), g.shape)
    own = abs(Ar.S[fi, i, i])
    ind = abs(np.sum(Ar.S[fi, i, :] * a) - Ar.S[fi, i, i] * a[i]) / abs(a[i])
    summ[lab]["amp_vswr"] = {"amp": float(abs(a[i])), "own": float(own), "ind": float(ind), "vswr": float((1 + g.max()) / (1 - g.max())),
                             "levels": sorted(set(np.round(np.abs(a), 2).tolist()))}
bb = best("C3", "both")
summ["C3"]["both_map"] = {"pos": A.pos.tolist(), "amp": np.abs(bb["a"]).tolist(), "ph": np.degrees(np.angle(bb["a"])).tolist()}
summ["C3"]["cuts"] = {"x": X.tolist()}
for nm, a in (("uni", np.ones(A.N, complex)), ("elem", e1), ("both", bb["a"]), ("amp", best("C3", "amp")["a"])):
    D = pattern(A, a, "34")
    summ["C3"]["cuts"][nm] = {"H": (cut(D, 0) - D[TH <= 90].max()).round(2).tolist(), "E": (cut(D, 30) - D[TH <= 90].max()).round(2).tolist()}
json.dump(summ, open(os.path.join(IT, "wide_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n".join(txt))
