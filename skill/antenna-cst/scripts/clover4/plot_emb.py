"""Графики решётки, посчитанной по полосам (array_emb_run.py): python plot_emb.py <tag> -> out_emb/<tag>_*.png
КСВН в решётке, развязки в полосе каждой антенны, КЭ в зените (в разах), ДН RHCP/LHCP (декартовы, нормированные, -3 дБ)."""
import json, os, sys, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = os.environ.get("CLOVER4_ROOT", os.path.dirname(os.path.abspath(__file__)))
tag = sys.argv[1] if len(sys.argv) > 1 else "emb1"
d = json.load(open(os.path.join(R, "final", f"array_{tag}.json")))
OUT = os.path.join(R, "out_emb"); os.makedirs(OUT, exist_ok=True)
B = {1: (1.15, 1.30), 2: (1.55, 1.61), 3: (2.30, 2.50), 4: (5.00, 5.20)}
F0 = {1: 1.225, 2: 1.58, 3: 2.4, 4: 5.1}
NM = {1: "А1 1150-1300 МГц", 2: "А2 1550-1610 МГц", 3: "А3 2300-2500 МГц", 4: "А4 5000-5200 МГц"}
cm = lambda x, n=2: f"{x:.{n}f}".replace(".", ",")
summ = {}


def S(k, j):
    f, s = d[str(k)]["S"][str(j)]
    return np.array(f), np.array([complex(*z) for z in s])


# 1. КСВН
fig, axs = plt.subplots(2, 2, figsize=(13, 8))
for k, ax in zip((1, 2, 3, 4), axs.flat):
    f1, f2 = B[k]
    f, s = S(k, k)
    v = (1 + abs(s)) / (1 - abs(s))
    w = f2 - f1
    sel = (f >= f1 - 1.2 * w) & (f <= f2 + 1.2 * w)
    inb = (f >= f1) & (f <= f2)
    ax.axvspan(f1 * 1e3, f2 * 1e3, color="#cde4ff")
    ax.plot(f[sel] * 1e3, v[sel], "C0", lw=2)
    ax.axhline(1.5, color="r", ls=":", lw=1)
    # строгие локальные минимумы (края расчётного диапазона и плато не считаются)
    loc = [j for j in range(1, len(v) - 1) if v[j] < v[j - 1] and v[j] < v[j + 1]]
    inl = [j for j in loc if inb[j]]
    near = [j for j in loc if sel[j]]
    if inl:
        i = min(inl, key=lambda j: v[j]); txt = f"минимум в полосе {cm(v[i])} на {f[i] * 1e3:.0f} МГц"
    else:
        i = min(loc, key=lambda j: abs(f[j] - (f1 + f2) / 2)) if loc else None   # ближайший настоящий минимум по всей кривой
        txt = "в полосе минимума нет"
    if i is not None and sel[i]:
        ax.plot(f[i] * 1e3, v[i], "o", color="C3", ms=5)
    ib = np.where(inb)[0]
    summ[k] = {"vswr": float(v[inb].max()), "fmin": float(f[i]) if i is not None else None,
               "vmin": float(v[i]) if i is not None else None, "min_in_band": bool(inl),
               "vswr_lo": float(v[inb].min()), "v_f1": float(v[ib[0]]), "v_f2": float(v[ib[-1]])}
    ax.set_title(f"{NM[k]}: КСВН ≤ {cm(v[inb].max())}, {txt}", fontsize=10)
    ax.set_ylim(1, 2.2); ax.grid(alpha=0.3); ax.set_xlabel("Частота, МГц"); ax.set_ylabel("КСВН")
fig.suptitle("КСВН антенн в решётке на плате 200×200 (остальные нагружены на 50 Ом)")
fig.tight_layout(); fig.savefig(os.path.join(OUT, f"{tag}_КСВН.png"), dpi=120); plt.close(fig)

# 2. развязки
fig, axs = plt.subplots(2, 2, figsize=(13, 8))
for k, ax in zip((1, 2, 3, 4), axs.flat):
    f1, f2 = B[k]
    ax.axvspan(f1 * 1e3, f2 * 1e3, color="#cde4ff")
    worst = []
    for j in (1, 2, 3, 4):
        if j == k:
            continue
        f, s = S(k, j)
        db = 20 * np.log10(abs(s) + 1e-12)
        ax.plot(f * 1e3, db, lw=1.6, label=f"А{k}→А{j}")
        worst.append((float(db[(f >= f1) & (f <= f2)].max()), j))
    summ[k]["iso"] = {j: v for v, j in worst}
    wv, wj = max(worst)
    ax.set_title(f"возбуждена {NM[k]}: худшая развязка {cm(wv, 1)} дБ (с А{wj})", fontsize=10)
    ax.set_ylim(-60, 0); ax.grid(alpha=0.3); ax.legend(fontsize=9); ax.set_xlabel("Частота, МГц"); ax.set_ylabel("|S|, дБ")
fig.suptitle("Развязки между антеннами решётки (в полосе возбуждённой антенны)")
fig.tight_layout(); fig.savefig(os.path.join(OUT, f"{tag}_Развязки.png"), dpi=120); plt.close(fig)

# 3. КЭ в зените (в разах)
fig, axs = plt.subplots(2, 2, figsize=(13, 8))
for k, ax in zip((1, 2, 3, 4), axs.flat):
    f1, f2 = B[k]
    fe, et, ep = d[str(k)]["probe"]
    fe = np.array(fe); et = np.array([complex(*z) for z in et]); ep = np.array([complex(*z) for z in ep])
    Rr, Ll = abs(et + 1j * ep), abs(et - 1j * ep)
    ke = (Rr - Ll) / (Rr + Ll)
    w = f2 - f1
    sel = (fe >= f1 - 1.2 * w) & (fe <= f2 + 1.2 * w)
    inb = (fe >= f1) & (fe <= f2)
    ax.axvspan(f1 * 1e3, f2 * 1e3, color="#cde4ff")
    ax.plot(fe[sel] * 1e3, ke[sel], "C2", lw=2)
    summ[k]["ke_min"] = float(ke[inb].min()); summ[k]["ke_mean"] = float(ke[inb].mean()); summ[k]["ke_max"] = float(ke[inb].max())
    ax.set_title(f"{NM[k]}: КЭ в зените {cm(ke[inb].min())}…{cm(ke[inb].max())} (правая)", fontsize=10)
    ax.set_ylim(0, 1); ax.grid(alpha=0.3); ax.set_xlabel("Частота, МГц"); ax.set_ylabel("КЭ, разы (1 это круговая)")
fig.suptitle("Коэффициент эллиптичности в зените антенн в составе решётки")
fig.tight_layout(); fig.savefig(os.path.join(OUT, f"{tag}_КЭ.png"), dpi=120); plt.close(fig)

# 4. ДН RHCP/LHCP в сечениях phi 0/45/90/135, нормированные к максимуму RHCP, декартовы
fig, axs = plt.subplots(2, 2, figsize=(13, 8))
for k, ax in zip((1, 2, 3, 4), axs.flat):
    cuts = d[str(k)].get("cuts", {})
    if not cuts:
        continue
    th = np.arange(-180, 181, 2)
    gmax = max(max(r for r, l in c) for c in cuts.values())
    for n, (phi, c) in enumerate(sorted(cuts.items(), key=lambda q: int(q[0]))):
        c = np.array(c)
        ax.plot(th, c[:, 0] - gmax, color=f"C{n}", lw=1.8, label=f"RHCP φ={phi}°")
        ax.plot(th, c[:, 1] - gmax, color=f"C{n}", lw=1, ls="--", label=f"LHCP φ={phi}°")
    i0 = len(th) // 2
    g0 = np.array(cuts["0"])[i0, 0]
    summ[k]["g_zen"] = float(g0); summ[k]["g_max"] = float(gmax)
    kc = []   # КЭ по модулям R/L в конусе θ ≤ 30° (все 4 сечения)
    for c in cuts.values():
        c = np.array(c)
        for t_, (r_, l_) in zip(th, c):
            if abs(t_) <= 30:
                a_, b_ = 10 ** (r_ / 20), 10 ** (l_ / 20)
                kc.append((a_ - b_) / (a_ + b_))
    summ[k]["ke_cone30_min"] = float(min(kc)); summ[k]["ke_cone30_mean"] = float(np.mean(kc))
    ax.axhline(-3, color="k", ls=":", lw=1)
    ax.set_xlim(-180, 180); ax.set_ylim(-40, 2); ax.grid(alpha=0.3)
    ax.set_title(f"{NM[k]}, {F0[k] * 1e3:.0f} МГц: RHCP в зените {cm(g0, 1)} дБи (макс. {cm(gmax, 1)})", fontsize=10)
    ax.set_xlabel("θ, град"); ax.set_ylabel("дБ от максимума RHCP")
    if k == 1:
        ax.legend(fontsize=7, ncol=2)
fig.suptitle("ДН антенн в составе решётки: правая (сплошные) и левая (пунктир) поляризации, нормировано, линия −3 дБ")
fig.tight_layout(); fig.savefig(os.path.join(OUT, f"{tag}_ДН.png"), dpi=120); plt.close(fig)
json.dump(summ, open(os.path.join(OUT, f"{tag}_итог.json"), "w"), ensure_ascii=False, indent=1)
for k, v in summ.items():
    print(f"А{k}: КСВН ≤{v['vswr']:.2f} ({('мин %.2f на %.0f МГц' % (v['vmin'], v['fmin']*1e3)) if v['min_in_band'] else 'в полосе минимума нет'}), КЭ ≥{v['ke_min']:.2f}, "
          f"конус 30° КЭ ≥{v.get('ke_cone30_min', float('nan')):.2f} ср {v.get('ke_cone30_mean', float('nan')):.2f}, RHCP зенит {v.get('g_zen', float('nan')):.1f} дБи, развязки " + ", ".join(f"А{j} {x:.1f}" for j, x in v['iso'].items()))
