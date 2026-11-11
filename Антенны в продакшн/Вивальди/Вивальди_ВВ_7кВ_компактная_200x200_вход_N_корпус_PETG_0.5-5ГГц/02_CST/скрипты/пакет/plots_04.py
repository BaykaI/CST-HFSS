# -*- coding: utf-8 -*-
"""Графики 04_Характеристики для Вивальди ВВ 7 кВ (N200P2_8ba9c5d3). Только готовые результаты расчёта:
runs/N200P2_8ba9c5d3/res.npz (S11 на 50 Ом в плоскости входа), metrics.json, p7_wave.npz (импульс), td7.json (поля),
pkg/cst/res1d.npz (КПД из CST), pkg/cst/ff_cuts.txt (разрезы ДН, постобработка готовых мониторов).
python plots_04.py  ->  pkg/out/04/*.png + pkg/out/04/data.json"""
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt          # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.unicode_minus": True, "font.size": 10})
R = Path(r"C:\WORK\viv7kv\runs\N200P2_8ba9c5d3")
G = Path(r"C:\WORK\viv7kv\parts\geom_N200P2_8ba9c5d3.json")
PK = Path(r"C:\WORK\viv7kv\pkg")
OUT = PK / "out" / "04"
OUT.mkdir(parents=True, exist_ok=True)
F1, F2 = 0.5, 5.0
COM = FuncFormatter(lambda v, p=None: ("%g" % v).replace(".", ","))


def fm(v, n=2):
    return ("%.*f" % (n, v)).replace(".", ",")


def axcom(ax):
    ax.xaxis.set_major_formatter(COM)
    ax.yaxis.set_major_formatter(COM)


def vswr_plot(D):
    z = np.load(R / "res.npz")
    f, s = z["f"], z["s50"]
    v = (1 + np.abs(s)) / (1 - np.minimum(np.abs(s), 0.9999))
    m = (f >= F1) & (f <= F2)
    i = np.argmax(np.where(m, v, 0))
    D.update(vswr_max=float(v[m].max()), f_vswr_max=float(f[i]), vswr_mean=float(v[m].mean()),
             frac15=float((v[m] <= 1.5).mean()), eta_mis_min=float((1 - np.abs(s[m]) ** 2).min()))
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.axvspan(F1, F2, color="#2e8b3a", alpha=0.08, lw=0)
    ax.plot(f, v, color="#1f5fa8", lw=1.6)
    ax.axhline(1.5, color="#888888", lw=0.8, ls="--")
    ax.axhline(2.0, color="#d62728", lw=0.8, ls="--")
    ax.text(5.42, 1.52, "1,5", ha="right", va="bottom", color="#666666", fontsize=9)
    ax.text(5.42, 2.02, "2,0", ha="right", va="bottom", color="#d62728", fontsize=9)
    ax.plot(f[i], v[i], "o", color="#d62728", ms=5)
    ax.annotate("макс. %s на %s ГГц" % (fm(v[i]), fm(f[i])), (f[i], v[i]), (1.05, 2.25), fontsize=9,
                arrowprops=dict(arrowstyle="-|>", lw=0.6, color="k"))
    ax.set_xlim(0.2, 5.5)
    ax.set_ylim(1.0, 3.0)
    ax.set_xlabel("Частота, ГГц")
    ax.set_ylabel("КСВН")
    ax.set_title("КСВН на входе (розетка N, 50 Ом). В полосе 0,5-5 ГГц: не более %s, средний %s, не более 1,5 на %d %% полосы"
                 % (fm(v[m].max()), fm(v[m].mean()), round(100 * (v[m] <= 1.5).mean())), fontsize=10)
    ax.grid(alpha=0.3)
    axcom(ax)
    fig.tight_layout()
    fig.savefig(OUT / "КСВН.png", dpi=130)
    plt.close(fig)
    return f, s


def eff_plot(D, f, s):
    m = json.loads((R / "metrics.json").read_text(encoding="utf-8"))
    ff = sorted(float(k) for k in m["eff"])
    rad = np.array([m["eff"]["%g" % x][0] for x in ff])
    tot = np.array([m["eff"]["%g" % x][1] for x in ff])
    g0 = np.array([m["G0"]["%g" % x] for x in ff])
    try:
        c = np.load(PK / "cst" / "res1d.npz")
        assert np.allclose(c["rad"], rad, atol=1e-6) and np.allclose(c["tot"], tot, atol=1e-6)
        D["eff_check_cst"] = "совпадает с 1D Results CST"
    except Exception as e:                           # noqa: BLE001
        D["eff_check_cst"] = "не сверено: %s" % e
    D.update(eff_f=ff, eff_rad=rad.tolist(), eff_tot=tot.tolist(), G0=g0.tolist())
    mis = 1 - np.abs(s) ** 2
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.axvspan(F1, F2, color="#2e8b3a", alpha=0.08, lw=0)
    sel = (f >= 0.4) & (f <= 5.5)
    ax.plot(f[sel], mis[sel], color="#1f5fa8", lw=1.4, label="согласование 1 - |S11|²")
    ax.plot(ff, rad, "s-", color="#c8792e", lw=1.2, ms=5, label="КПД излучения (потери в пластике и металле)")
    ax.plot(ff, tot, "o-", color="#2e8b3a", lw=1.4, ms=5, label="полный КПД (с рассогласованием)")
    ax.set_xlim(0.4, 5.5)
    ax.set_ylim(0.8, 1.005)
    ax.set_xlabel("Частота, ГГц")
    ax.set_ylabel("КПД")
    ax.set_title("КПД. Согласование не менее %s в 0,5-5 ГГц, полный КПД %s-%s на частотах мониторов ДН"
                 % (fm(mis[(f >= F1) & (f <= F2)].min()), fm(tot.min()), fm(tot.max())), fontsize=10)
    ax.grid(alpha=0.3)
    ax.legend(loc="lower left", fontsize=9)
    axcom(ax)
    fig.tight_layout()
    fig.savefig(OUT / "КПД.png", dpi=130)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.axvspan(F1, F2, color="#2e8b3a", alpha=0.08, lw=0)
    ax.plot(ff, g0, "o-", color="#1f5fa8", lw=1.5)
    for x, y in zip(ff, g0):
        ax.text(x, y + 0.45, fm(y, 1), ha="center", fontsize=8.5)
    ax.set_xlim(0.4, 5.3)
    ax.set_ylim(-3, 9)
    ax.set_xlabel("Частота, ГГц")
    ax.set_ylabel("Реализованное усиление на оси, дБи")
    ax.set_title("Реализованное усиление по оси излучения (с учётом рассогласования)", fontsize=10)
    ax.grid(alpha=0.3)
    axcom(ax)
    fig.tight_layout()
    fig.savefig(OUT / "Усиление_на_оси.png", dpi=130)
    plt.close(fig)


def read_ff():
    fn = PK / "cst" / "ff_cuts.txt"
    if not fn.exists():
        return None
    A = {}
    for line in fn.read_text(encoding="cp1251", errors="replace").splitlines():
        a = line.replace(",", ".").split()
        if len(a) > 3 and a[0] in "ATP":
            A[(a[0], float(a[1]), int(a[2]))] = np.array([float(x) for x in a[3:]])
    return A


def width3(th, g):
    """Ширина по уровню -3 дБ вокруг максимума (нормированная кривая g, θ по возрастанию)."""
    i = int(np.argmax(g))
    lo = i
    while lo > 0 and g[lo] >= -3:
        lo -= 1
    hi = i
    while hi < len(g) - 1 and g[hi] >= -3:
        hi += 1
    if g[lo] >= -3 or g[hi] >= -3:
        return None
    a = np.interp(-3, [g[lo], g[lo + 1]], [th[lo], th[lo + 1]])
    b = np.interp(-3, [g[hi], g[hi - 1]], [th[hi], th[hi - 1]])
    return float(b - a)


def ff_plot(D):
    A = read_ff()
    if A is None:
        print("нет ff_cuts.txt - ДН пропущены")
        return
    th0 = np.arange(0, 181, 2)
    th = np.concatenate([-th0[::-1], th0[1:]])
    FR = (0.5, 1, 2, 3, 4, 5)
    cols = plt.cm.viridis(np.linspace(0, 0.9, len(FR)))
    fig, axs = plt.subplots(2, 1, figsize=(11, 9.5))
    W = {}
    for ax, (pa, pb, nm, co, cr) in zip(axs, ((0, 180, "плоскости лап (E)", "T", "P"),
                                             (90, 270, "плоскости, перпендикулярной лапам (H)", "P", "T"))):
        ax.axhline(-3, color="#d62728", lw=0.9, ls="--")
        ws = []
        for fr, c in zip(FR, cols):
            ca = np.concatenate([A[(co, fr, pb)][::-1], A[(co, fr, pa)][1:]])
            xa = np.concatenate([A[(cr, fr, pb)][::-1], A[(cr, fr, pa)][1:]])
            mx = ca.max()
            g, x = ca - mx, xa - mx
            w = width3(th, g)
            W["%g_%s" % (fr, co)] = w
            ws.append(w)
            ax.plot(th, np.maximum(g, -40), color=c, lw=1.5,
                    label="%s ГГц, %s" % (fm(fr, 1).rstrip("0").rstrip(","), "без выраженного луча" if (w is None or w > 180) else "ширина %.0f°" % w))
            ax.plot(th, np.maximum(x, -40), color=c, lw=0.8, ls=":")
        ax.text(-177, -2.6, "-3 дБ", ha="left", va="bottom", color="#d62728", fontsize=9,
                bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.9))
        if co == "T":
            ax.text(0, -39.3, "кросс-поляризация в этой плоскости ниже -100 дБ (симметрия конструкции), на графике не видна",
                    ha="center", fontsize=8.5, color="#555555")
        ax.set_xlim(-180, 180)
        ax.set_ylim(-40, 2)
        ax.set_xticks(range(-180, 181, 30))
        ax.set_ylabel("Нормированное усиление, дБ")
        ax.set_title("ДН в %s. Сплошные: основная поляризация, пунктир: кросс-поляризация (та же нормировка)" % nm,
                     fontsize=10)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8.5, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 0.075))
        axcom(ax)
    axs[1].set_xlabel("Угол от оси излучения θ, град")
    fig.tight_layout()
    fig.savefig(OUT / "ДН_нормированные.png", dpi=130)
    plt.close(fig)
    D["beamwidth3"] = W
    # контроль: максимум полного усиления на оси против metrics
    m = json.loads((R / "metrics.json").read_text(encoding="utf-8"))
    D["ff_axis_check"] = {("%g" % fr): [float(A[("A", fr, 0)][0]), m["G0"]["%g" % fr]] for fr in (0.5, 1, 2, 3, 4, 5)}


def pulse_plot(D):
    z = np.load(R / "p7_wave.npz")
    t, vi = z["t"], z["vi"]
    p = json.loads((R / "p7.json").read_text(encoding="utf-8"))
    lab = {"90_90": "ось излучения", "90_75": "15° в плоскости лап", "90_60": "30° в плоскости лап",
           "75_90": "15° поперёк лап", "60_90": "30° поперёк лап"}
    fig, ax = plt.subplots(figsize=(10, 5.2))
    sel = (t > -0.6e-9) & (t < 2.5e-9)
    ax.plot(t[sel] * 1e9, vi[sel] / 1e3, "k--", lw=1.1, label="вход: импульс PPM0731, 7 кВ (форма паспорта)")
    for k, nm in lab.items():
        e = z[k]
        sh = np.argmax(np.abs(e)) - np.argmax(vi)
        e2 = np.roll(e, -sh + 40)
        ax.plot(t[sel] * 1e9, e2[sel] / 1e3, lw=1.4 if k == "90_90" else 1.0,
                label="rE, %s: пик %s кВ" % (nm, fm(np.abs(e).max() / 1e3)))
    ax.set_xlabel("Время, нс (задержка распространения убрана)")
    ax.set_ylabel("Напряжение входа и rE, кВ")
    ax.set_title("Излучённый импульс в дальней зоне: rE = %s кВ на оси при 7 кВ на входе (rE/U = %s)"
                 % (fm(p["rE_pk_90_90"] / 1e3), fm(p["rE_over_V"])), fontsize=10)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8.5, loc="upper right")
    axcom(ax)
    fig.tight_layout()
    fig.savefig(OUT / "Импульс_rE.png", dpi=130)
    plt.close(fig)
    D.update(refl=p["refl_energy"], refl_fig1=p["refl_energy_fig1"], e_low=p["E_0-0.5"], e_low_fig1=p["E_0-0.5_fig1"],
             rE_fig1_kV=p["rE_pk_90_90_fig1"] / 1e3, rE_over_V_fig1=p["rE_over_V_fig1"])
    D.update(rE_kV=p["rE_pk_90_90"] / 1e3, rE_over_V=p["rE_over_V"], rE_pp_kV=p["rE_pp_90_90"] / 1e3,
             E10m_kV_m=p["rE_pk_90_90"] / 1e3 / 10)


TD = Path(r"C:\WORK\viv7kv\runs\N200P2_E27\td7.json")   # контрольный расчёт eps 2,7 с доп. датчиками у перемычки


def hv_classify():
    j = json.loads(TD.read_text(encoding="utf-8"))
    g = json.loads(G.read_text(encoding="utf-8"))
    P = g["P"]
    ys_, xs_ = np.array(g["ys"]), np.array(g["xs"])
    rs, ysl, ytg, Lb = P["rsl"], P["ysl"], P["ytg"], P["Lb"]
    r0 = P["t"] / 2 + 0.02
    rows = []
    for nm, x, y, zz in j["pts"]:
        e = j["E"][nm]["typ"]
        if nm.startswith("U_"):
            if "полухомут" in nm:
                rows.append((nm, e, "втулка"))
            continue
        xc = float(np.interp(max(y, 0), ys_, xs_)) + r0
        inblk = abs(x) <= P["Wb"] and abs(zz) <= P["Tb"] and -P["Lbk"] <= y <= Lb
        inkant = y <= ysl and np.hypot(abs(x) - xc, zz) <= rs
        intg = Lb - 1 <= y <= ytg and abs(x) <= xc + rs - r0 + 1e-6 and abs(zz) <= rs
        k = "пластик" if (inblk or inkant or intg) else ("тройная" if ("тройная" in nm or "торец" in nm) else "воздух")
        rows.append((nm, e, k))
    return rows


def hv_plot(D):
    rows = [r for r in hv_classify() if r[1] > 0.005]
    s = json.loads(Path(r"C:\WORK\viv7kv\parts\summary_N200P2_8ba9c5d3.json").read_text(encoding="utf-8"))
    mx = {}
    for nm, e, k in rows:
        mx[k] = max(mx.get(k, 0), e)
    D["hv_max"] = mx
    jj = json.loads(TD.read_text(encoding="utf-8"))
    D["node_typ"], D["node_fig1"] = jj["E"]["узел_ввода_у_перемычки"]["typ"], jj["E"]["узел_ввода_у_перемычки"]["fig1"]
    D["tabcorner"], D["tabcorner_up"] = jj["E"]["угол_перемычки_пластик"]["typ"], jj["E"]["угол_перемычки_над"]["typ"]
    D["throat"] = jj["E"]["горло_y5_у_кромки"]["typ"]
    D["bush_typ"], D["bush_fig1"] = jj["E"]["U_плёнка_полухомут"]["typ"], jj["E"]["U_плёнка_полухомут"]["fig1"]
    D["hv_summary_json"] = {k: s[k] for k in ("air", "tri", "pe", "U_bush")}
    order = {"воздух": 0, "тройная": 1, "пластик": 2, "втулка": 3}
    rows.sort(key=lambda r: (order[r[2]], -r[1]))
    col = {"воздух": "#1f77b4", "тройная": "#ff7f0e", "пластик": "#8c6d31", "втулка": "#2ca02c"}
    RENAME = {"тройная_точка_кромка_над_листом": "кромка над листом у выхода из вкладыша (в пластике канта)",
              "узел_ввода_у_перемычки": "узел ввода у перемычки левой лапы (0,4; 0; 0)",
              "угол_перемычки_пластик": "угол перемычки, в пластике (-0,3; 0,2; 0)",
              "угол_перемычки_над": "над углом перемычки (-0,3; 0,2; 1,2)",
              "U_плёнка_полухомут": "полувтулка под полухомутом"}
    nice = lambda n: RENAME.get(n, n.replace("_", " ").replace(" ПЭ", " пластик"))
    fig, ax = plt.subplots(figsize=(11, 7.5))
    yy = np.arange(len(rows))[::-1]
    ax.barh(yy, [r[1] for r in rows], color=[col[r[2]] for r in rows], height=0.7)
    for y, r in zip(yy, rows):
        ax.text(r[1] + 0.03, y, fm(r[1]), va="center", fontsize=8.5)
    ax.set_yticks(yy)
    ax.set_yticklabels([nice(r[0]) for r in rows], fontsize=8.5)
    ax.axvline(3.0, color="#1f77b4", lw=1.0, ls="--")
    ax.text(3.03, yy[0] + 0.3, "3 кВ/мм: принятая в расчёте\nнорма для воздуха (нс-импульс)", fontsize=8.5,
            color="#1f77b4", va="top")
    for k, c in col.items():
        ax.barh([np.nan], [0], color=c, label={"воздух": "воздух", "тройная": "тройная точка (металл, пластик, воздух)",
                                               "пластик": "в пластике вкладыша, языка, кантов",
                                               "втулка": "в полувтулке развязки"}[k])
    ax.legend(loc="lower right", fontsize=9)
    ax.set_xlim(0, 4.2)
    ax.set_xlabel("Пиковое |E| при импульсе 7 кВ (форма паспорта PPM0731), кВ/мм")
    ax.set_title("Поля у кромок и в изоляции (датчики расчёта)\nМаксимумы: воздух %s, тройные точки %s, пластик %s, "
                 "полувтулка %s кВ/мм" % (fm(mx.get("воздух", 0)), fm(mx.get("тройная", 0)), fm(mx.get("пластик", 0)),
                                          fm(mx.get("втулка", 0))), fontsize=9.5)
    ax.grid(alpha=0.3, axis="x")
    ax.xaxis.set_major_formatter(COM)
    fig.tight_layout()
    fig.savefig(OUT / "Поля_пробоя_7кВ.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    D = {}
    f, s = vswr_plot(D)
    eff_plot(D, f, s)
    try:
        ff_plot(D)
    except KeyError as e:
        print("ДН не полные:", e)
    pulse_plot(D)
    hv_plot(D)
    (OUT / "data.json").write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in D.items() if k not in ("eff_f", "eff_rad", "eff_tot", "G0")}, ensure_ascii=False,
                     indent=1))
