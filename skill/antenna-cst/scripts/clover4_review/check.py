# -*- coding: utf-8 -*-
"""Независимая проверка результатов final/array_fin.json и геометрии n3_A*.json (без CST)."""
import json, math, sys, os
import numpy as np

ROOT = r"C:\WORK\clover4"
B = {1: (1.15, 1.30), 2: (1.55, 1.61), 3: (2.30, 2.50), 4: (5.00, 5.20)}
POS45 = {1: (-70.7107, 0.0), 2: (70.7107, 0.0), 3: (0.0, 70.7107), 4: (0.0, -70.7107)}
POSB = {1: (-50, 50), 2: (50, -50), 3: (50, 50), 4: (-50, -50)}
ROTK = {1: 0.0, 2: 180.0, 3: -90.0, 4: 90.0}
d = json.load(open(os.path.join(ROOT, "final", "array_fin.json")))

print("=== 1. S-параметры, КСВН, минимумы, КЭ, развязки ===")
for k in (1, 2, 3, 4):
    f1, f2 = B[k]
    r = d[str(k)]
    f, s = r["S"][str(k)]
    f = np.array(f); s = np.array([complex(*z) for z in s])
    g = abs(s)
    v = (1 + g) / (1 - g)
    inb = (f >= f1) & (f <= f2)
    Z = 50 * (1 + s) / (1 - s)
    # локальные минимумы по всей расчётной полосе
    loc = [i for i in range(1, len(v) - 1) if v[i] <= v[i - 1] and v[i] <= v[i + 1] and v[i] < 2.5]
    print(f"\n--- А{k} полоса {f1*1e3:.0f}–{f2*1e3:.0f} МГц, расчёт {f[0]:.2f}–{f[-1]:.2f} ГГц, {len(f)} точек, t={r['t']:.0f} с")
    print(f"  КСВН в полосе: макс {v[inb].max():.3f} (на {f[inb][v[inb].argmax()]*1e3:.0f} МГц), мин {v[inb].min():.3f} на {f[inb][v[inb].argmin()]*1e3:.0f} МГц; на краях {v[inb][0]:.3f} / {v[inb][-1]:.3f}")
    print(f"  Z на краях полосы и в центре: {Z[inb][0]:.1f}, {Z[inb][len(Z[inb])//2]:.1f}, {Z[inb][-1]:.1f} Ом")
    print("  локальные минимумы КСВН (<2.5) во всём расчётном диапазоне:",
          ", ".join(f"{f[i]*1e3:.0f} МГц → {v[i]:.3f}{' [в полосе]' if inb[i] else ''}" for i in loc))
    ig = int(np.argmin(v)); print(f"  глобальный минимум: {v[ig]:.3f} на {f[ig]*1e3:.0f} МГц {'[в полосе]' if inb[ig] else '[ВНЕ полосы]'}")
    # чувствительность к немоделируемому отрезку жилы: последовательная индуктивность L
    for L_nH in (0.5, 1.0):
        Zs = Z + 1j * 2 * math.pi * f * 1e9 * L_nH * 1e-9
        gs = abs((Zs - 50) / (Zs + 50)); vs = (1 + gs) / (1 - gs)
        print(f"  если добавить последовательно {L_nH} нГн (жила ~{L_nH*2:.0f} мм): КСВН в полосе макс {vs[inb].max():.2f}")
    # развязки
    for j in (1, 2, 3, 4):
        if j == k:
            continue
        fj, sj = r["S"][str(j)]
        fj = np.array(fj); sj = np.array([complex(*z) for z in sj]); dbj = 20 * np.log10(abs(sj) + 1e-12)
        ib = (fj >= f1) & (fj <= f2)
        print(f"  |S{j}{k}| в полосе: макс {dbj[ib].max():.1f} дБ (на {fj[ib][dbj[ib].argmax()]*1e3:.0f} МГц)")
    # зонд
    fe, et, ep = r["probe"]
    fe = np.array(fe); et = np.array([complex(*z) for z in et]); ep = np.array([complex(*z) for z in ep])
    R = abs(et + 1j * ep); Lh = abs(et - 1j * ep)
    ke = (R - Lh) / (R + Lh)
    ib = (fe >= f1) & (fe <= f2)
    print(f"  зонд зенит: КЭ в полосе {ke[ib].min():.3f}…{ke[ib].max():.3f} (ср {ke[ib].mean():.3f}); R>L во всех точках полосы: {bool((R[ib] > Lh[ib]).all())}; "
          f"R/L на центре {R[ib][len(R[ib])//2]/Lh[ib][len(R[ib])//2]:.2f} ({20*math.log10(R[ib][len(R[ib])//2]/Lh[ib][len(R[ib])//2]):.1f} дБ)")
    ar = (R + Lh) / (R - Lh)
    print(f"  осевое отношение в полосе: {20*np.log10(ar[ib]).min():.2f}…{20*np.log10(ar[ib]).max():.2f} дБ; фаза Eφ/Eθ в центре {np.degrees(np.angle(ep[ib][len(ep[ib])//2]/et[ib][len(ep[ib])//2])):.0f}°")
    # сечения ДН на F0
    c0 = np.array(r["cuts"]["0"]); th = np.arange(-180, 181, 2); i0 = 90
    Rg, Lg = c0[i0]; a_, b_ = 10 ** (Rg / 20), 10 ** (Lg / 20)
    print(f"  ДН (CST, F0) в зените: RHCP {Rg:.2f} дБи, LHCP {Lg:.2f} дБи → КЭ {(a_-b_)/(a_+b_):.3f}; назад (θ=180): RHCP {c0[0][0]:.1f}, LHCP {c0[0][1]:.1f} дБи")
    gmax = max(np.array(c)[:, 0].max() for c in r["cuts"].values())
    for phi, c in sorted(r["cuts"].items(), key=lambda q: int(q[0])):
        c = np.array(c); rh = c[:, 0]
        above = th[rh >= rh[i0] - 3]
        print(f"    φ={phi}: макс RHCP {rh.max():.2f} дБи на θ={th[rh.argmax()]}, ширина по −3 дБ от зенита: {above.min()}…{above.max()}°")

print("\n=== 2. Геометрия в осях ПЛАТЫ (ячейка 100×100, запас 3 мм → |x−xc|,|y−yc| ≤ 47) ===")
NS, NARC = 28, 48


def rotp(pts, ang):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return np.c_[pts[:, 0] * c - pts[:, 1] * s, pts[:, 0] * s + pts[:, 1] * c]


def leaf(P, L, W, ang):
    ss = (1 - np.cos(np.pi * np.arange(NS + 1) / NS)) / 2
    e = np.sqrt(np.clip(1 - (2 * ss - 1) ** 2, 0, None))
    hw = P["w0"] / 2 * (1 - ss) + W / 2 * e
    b = np.radians(P["kap"]) * ss ** 2
    R = P["rr"] + L * ss
    up = np.c_[R * np.cos(b) - hw * np.sin(b), R * np.sin(b) + hw * np.cos(b)]
    lo = np.c_[R * np.cos(b) + hw * np.sin(b), R * np.sin(b) - hw * np.cos(b)][:-1]
    return rotp(np.r_[up, lo[::-1]], ang)


def arc(P, a1, a2, ang):
    th = np.radians(np.linspace(a1, a2, NARC + 1))
    o = (P["rr"] + P["wr"] / 2) * np.c_[np.cos(th), np.sin(th)]
    i = (P["rr"] - P["wr"] / 2) * np.c_[np.cos(th), np.sin(th)]
    return rotp(np.r_[o, i[::-1]], ang)


def circ(r, n=180):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.c_[r * np.cos(t), r * np.sin(t)]


allcu = {}
for k in (1, 2, 3, 4):
    P = json.load(open(os.path.join(ROOT, f"n3_A{k}.json")))
    assert P["rot"] == ROTK[k], (k, P["rot"])
    r = P["rot"]
    if float(P.get("dtip", 0)) > 0:
        P["dcab"] = round(P["rr"] + P["Lx"] + P["dtip"], 4)
    top = [leaf(P, P["Lx"], P["Wx"], r), leaf(P, P["Ly"], P["Wy"], r + 90), arc(P, 90, 363, r), circ(P["rtop"])]
    bot = [leaf(P, P["Lx"], P["Wx"], r + 180), leaf(P, P["Ly"], P["Wy"], r + 270), arc(P, 270, 543, r), circ(P["rpad"])]
    cu = np.vstack(top + bot)
    cu_b = rotp(cu + np.array(POS45[k]), -45.0)          # оси платы
    xc, yc = POSB[k]
    dx = np.abs(cu_b[:, 0] - xc).max(); dy = np.abs(cu_b[:, 1] - yc).max()
    allcu[k] = cu_b
    tip = P["rr"] + P["Lx"]
    a = math.radians(r + 180)
    e = rotp(np.array([[P["dcab"] * math.cos(a), P["dcab"] * math.sin(a)]]) + np.array(POS45[k]), -45.0)[0]
    tipb = rotp(np.array([[tip * math.cos(a), tip * math.sin(a)]]) + np.array(POS45[k]), -45.0)[0]
    print(f"А{k}: центр платы ({xc},{yc}); медь |Δx| ≤ {dx:.2f}, |Δy| ≤ {dy:.2f} мм → запас до ячейки {50-max(dx,dy):.2f} мм "
          f"{'ок' if max(dx,dy) <= 47 else 'НАРУШЕНИЕ'}; медь в абс. осях платы x∈[{cu_b[:,0].min():.1f},{cu_b[:,0].max():.1f}], y∈[{cu_b[:,1].min():.1f},{cu_b[:,1].max():.1f}]")
    print(f"     лепесток X− (кабель): кончик на {tip:.2f} мм от центра → точка платы ({tipb[0]:.1f},{tipb[1]:.1f}); "
          f"кабель вниз на dcab={P['dcab']:.2f} → ({e[0]:.2f},{e[1]:.2f}); угол ячейки на 70,71 мм; за край платы на {max(abs(e[0]),abs(e[1]))-100:.2f} мм (ось), пруток ro={P['ro']}")
    print(f"     пайка оплётки от rd+0,4={P['rd']+0.4:.2f} до rr+0,9Lx={P['rr']+0.9*P['Lx']:.2f} мм; Lb={P['Lb']}, bx/by={P['bx']}/{P['by']}, epsr={P['epsr']}, tand={P['tand']}, msw={P['msw']}, Lc={P['Lc']}")

print("\nминимальные расстояния между медью разных антенн (оси платы), мм:")
for i in (1, 2, 3, 4):
    for j in (1, 2, 3, 4):
        if j <= i:
            continue
        A, Bq = allcu[i], allcu[j]
        dmin = min(np.hypot(A[:, 0] - p[0], A[:, 1] - p[1]).min() for p in Bq)
        print(f"  А{i}–А{j}: {dmin:.1f}")
