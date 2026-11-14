# -*- coding: utf-8 -*-
"""Сводка расширения луча с допуском развала (wide3_*.json, критерий УБЛ по области) против прежнего критерия (wide2_*.json):
итог\\wide3_summary.json и итог\\Широкий_луч_развал.png."""
import glob
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from synth import Array, TH  # noqa: E402
from wide_lib import evaluate, pattern, cut, X  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
IT = os.path.join(HERE, "итог")
ARR = {"C3": "pp_g25_d8_S", "B4": "pp_g32_d6p8_S", "C1": "pp_p20_d8_S"}
NAME = {"C3": "5×5 (8 мм, Т)", "B4": "6×6 без углов (6,8 мм, Т)", "C1": "крест (8 мм, Т)"}
MODE = {"amp": "только амплитуды", "phase": "только фазы", "both": "амплитуды и фазы"}
ru = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",").replace("-", "−")
arrays = {k: Array(v) for k, v in ARR.items()}
ok = lambda r: r["sll"] <= -9.9 and r["vswr"] <= 1.505 and r["dip"] < 0.01


def load(prefix):
    out = {}
    for f in sorted(glob.glob(os.path.join(IT, prefix + "_*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        lab = os.path.basename(f).split("_")[1]
        if lab not in arrays:
            continue
        a = np.array(d["amp"]) * np.exp(1j * np.radians(d["ph"]))
        r = evaluate(arrays[lab], a)                  # единый (новый) критерий для обоих наборов
        r.update(mode=d["mode"], Dmin=d["Dmin"], file=os.path.basename(f), a=a)
        out.setdefault(lab, []).append(r)
    return out


old, new = load("wide2"), load("wide3")


def best(src, lab, mode):
    c = [r for r in src.get(lab, []) if r["mode"] == mode and ok(r)]
    return max(c, key=lambda r: r["W"]) if c else None


cl = lambda r: None if r is None else {k: v for k, v in r.items() if k != "a"}
summ = {}
for lab, A in arrays.items():
    e = np.zeros(A.N, complex)
    e[np.argmin(np.hypot(A.pos[:, 0], A.pos[:, 1]))] = 1
    summ[lab] = {"name": NAME[lab], "elem": evaluate(A, e), "uni": evaluate(A, np.ones(A.N, complex)),
                 "old": {m: cl(best(old, lab, m)) for m in MODE}, "new": {m: cl(best(new, lab, m)) for m in MODE}}
    b = best(new, lab, "both")
    if b is not None:
        summ[lab]["new_map"] = {"pos": A.pos.tolist(), "amp": np.abs(b["a"]).tolist(), "ph": np.degrees(np.angle(b["a"])).tolist()}
        D = pattern(A, b["a"], "34")
        summ[lab]["cuts34"] = {"x": X.tolist(), "H": (cut(D, 0) - D[TH <= 90].max()).round(2).tolist(),
                               "E": (cut(D, 30) - D[TH <= 90].max()).round(2).tolist(), "D": (cut(D, 15) - D[TH <= 90].max()).round(2).tolist()}
json.dump(summ, open(os.path.join(IT, "wide3_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})
fig, axs = plt.subplots(1, 3, figsize=(14, 4.2))
for ax, lab in zip(axs, ARR):
    A = arrays[lab]
    for src, nm, ls in ((old, "без развала", "--"), (new, "развал ≤ 3 дБ", "-")):
        b = best(src, lab, "both")
        if b is None:
            continue
        D = pattern(A, b["a"], "34")
        pk = D[TH <= 90].max()
        for ip, col, lw in ((0, "#a33a1a", 1.4), (30, "#1f4e8c", 0.9), (15, "#2a9d8f", 0.9)):
            ax.plot(X, cut(D, ip) - pk, ls, color=col, lw=lw,
                    label=("%s: W %s°, КНД %s" % (nm, ru(b["W"], 0), ru(b["D0"]))) if ip == 0 else None)
    e = np.zeros(A.N, complex)
    e[np.argmin(np.hypot(A.pos[:, 0], A.pos[:, 1]))] = 1
    D = pattern(A, e, "34")
    ax.plot(X, cut(D, 0) - D[TH <= 90].max(), ":", color="#888", lw=1.2, label="один излучатель в решётке")
    ax.axhline(-3, color="#aaa", lw=0.5)
    ax.axhline(-10, color="#aaa", lw=0.5, ls=":")
    ax.set_xlim(-90, 90)
    ax.set_ylim(-30, 1)
    ax.set_title(NAME[lab] + ", 34 ГГц (H - толстая, E, D - тонкие)", fontsize=8.5)
    ax.set_xlabel("θ, град")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7, loc="lower center")
axs[0].set_ylabel("Нормированная ДН, дБ")
fig.tight_layout()
fig.savefig(os.path.join(IT, "Широкий_луч_развал.png"), dpi=120)
for lab in ARR:
    print(NAME[lab], "| один излучатель W %s°, КНД %s" % (ru(summ[lab]["elem"]["W"], 0), ru(summ[lab]["elem"]["D0"])))
    for m in MODE:
        o, n = summ[lab]["old"][m], summ[lab]["new"][m]
        f = lambda r: "—" if r is None else "W %s° КНД %s УБЛ %s пульс. %s КСВН %s" % (ru(r["W"], 0), ru(r["D0"]), ru(r["sll"]), ru(r["ripple"]), ru(r["vswr"], 2))
        print("   %-18s без развала: %s | с развалом: %s" % (MODE[m], f(o), f(n)))
