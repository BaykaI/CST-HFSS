# -*- coding: utf-8 -*-
"""Доля годных финалиста по чувствительностям из расчётов допусков FD (своя реализация, независимо от f1center.py).

Модель: Z(f) = Z_ном(f) + сумма dZ_k(d_k) (суперпозиция одиночных отклонений, каждое из расчёта FD у финалиста).
  ε, толщина плат шляпы и диска, зазор шляпы g1, зазор диска g2: квадратично через 0 по паре расчётов (- и +);
  подтрав e = |N(0, σ)| (медь только меньше): три модели на выбор
    lin   секущая по расчёту 0,05 (только FD),
    cj    ось ёмкости перемычки C_j из расчётов FD (кольцо ±0,03 и кольцо +0,1 у сдвинутой точки) по доле C_j от
          подтрава (электростатика ветки F1: -2,7 % на 0,0125, -9,7 % на 0,05) + последовательная ёмкость ввода
          C_f + C_ш точной формулой (-2,2 % на 0,0125, -7,75 % на 0,05) + остаток линейно по расчёту 0,05,
    q     квадратично по двум расчётам FD подтрава (0,02 и 0,05), если 0,02 посчитан.
Годно: K_стU <= 1,5 во всех точках обеих полос (края включены). B8 880-960, B3 1710-1880 МГц, сетка FD 1 МГц.

  python -B mc.py              сводка (печать и mc_result.json)
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\cube_ant")
FD = ROOT / "fdcheck"
OUT = ROOT / "fdretune"
B8, B3 = (0.880, 0.960), (1.710, 1.880)

NOM = "F1_c2_fd"
PAIRS = {                                   # фактор: [(отклонение, расчёт FD), ...]
    "eps": [(-0.1, "F1_tc_e43_fd"), (0.3, "F1_tc_e47_fd")],
    "t": [(-0.074, "F1_tc_t69_fd"), (0.076, "F1_tc_t84_fd")],
    "g1": [(-0.2, "F1_tc_g1m_fd"), (0.2, "F1_tc_g1p_fd")],
    "g2": [(-0.2, "F1_tc_g2m_fd"), (0.2, "F1_tc_g2p_fd")],
}
SIG = {"eps": 0.10, "t": 0.025, "g1": 0.06, "g2": 0.06}
ET = (0.05, "F1_tc_et_fd")
ET2 = (0.02, "FR_et20_fd")                  # дополнительный расчёт подтрава 0,02 (если есть)
# ось ёмкости перемычки: относительное изменение C_j и расчёт; u1 - d1 переносится на финалиста разностью
CJ_PTS = [(-0.014, "F1_tc_jm_fd"), (0.014, "F1_tc_jp_fd")]
CJ_U1 = (0.047, "F1_u1_fd", "F1_d1_fd")
# доли ёмкостей при подтраве по электростатике ветки F1 (ЗАМЕТКИ.md F1, f1center.py): e -> dC/C
CJ_ETCH = [(0.0, 0.0), (0.0125, -0.027), (0.025, -0.052), (0.05, -0.097)]
CS_ETCH = [(0.0, 0.0), (0.0125, -0.022), (0.05, -0.0775)]
CS0 = 2.24e-12                              # последовательная ёмкость ввода C_f + C_ш финалиста, Ф


def load(name):
    z = np.load(FD / name / "res.npz")
    f = np.asarray(z["f"], float)
    s = np.asarray(z["s11"], complex)
    return f, 50 * (1 + s) / (1 - s)


f0, Z0full = load(NOM)
SEL = ((f0 >= B8[0] - 1e-9) & (f0 <= B8[1] + 1e-9)) | ((f0 >= B3[0] - 1e-9) & (f0 <= B3[1] + 1e-9))
if os.environ.get("MC_WIDE") == "1":         # для рисунков: вся сетка 0,8...2,0 ГГц
    SEL = np.ones_like(f0, bool)
FB = f0[SEL]
I8 = (FB >= B8[0] - 1e-9) & (FB <= B8[1] + 1e-9)
I3 = (FB >= B3[0] - 1e-9) & (FB <= B3[1] + 1e-9)
W = 2 * np.pi * FB * 1e9


def zb(name):
    f, Z = load(name)
    if len(f) != len(f0) or np.abs(f - f0).max() > 1e-6:
        Z = np.interp(f0, f, Z.real) + 1j * np.interp(f0, f, Z.imag)
    return Z[SEL]


def have(name):
    return (FD / name / "res.npz").exists()


Z0 = zb(NOM)


def kv(Z):
    g = np.abs((Z - 50) / (Z + 50))
    return (1 + g) / (1 - np.minimum(g, 0.99999))


def quad2(pts):
    """dZ(d) = a d + b d^2 через 0 по двум расчётам."""
    (d1, n1), (d2, n2) = pts
    z1, z2 = zb(n1) - Z0, zb(n2) - Z0
    det = d1 * d2 * (d2 - d1)
    a = (z1 * d2 * d2 - z2 * d1 * d1) / det
    b = (z2 * d1 - z1 * d2) / det
    return a, b


QF = {k: quad2(v) for k, v in PAIRS.items()}


def dz_factor(k, d):
    a, b = QF[k]
    d = np.asarray(d, float)
    return np.outer(d, a) + np.outer(d * d, b)


# ---------------------------------------------------------------- ось ёмкости перемычки (из расчётов FD)
def cj_axis():
    """Точки оси C_j: x = 0 (финалист), кольцо -+0,03 (x = -+0,014), кольцо +0,1 у сдвинутой точки (u1 - d1, x = 0,047).
    Многочлен 2-й степени по x через 0 (МНК по трём точкам отклонений) на каждой частоте. Дробно-линейная модель по
    этим точкам плохо обусловлена (диапазон x мал, шум сетки FD около 1...2 Ом даёт ложные полюсы у x = -0,1)."""
    xs = [x for x, _ in CJ_PTS]
    zs = [zb(n) - Z0 for _, n in CJ_PTS]
    if have(CJ_U1[1]) and have(CJ_U1[2]):
        xs.append(CJ_U1[0])
        zs.append(zb(CJ_U1[1]) - zb(CJ_U1[2]))
    xs = np.array(xs)
    zs = np.array(zs)
    A = np.stack([xs, xs * xs], axis=1)
    coef = np.linalg.lstsq(A, zs, rcond=None)[0]          # (2, nf): dz = a x + b x^2
    return coef, xs, zs


CJC, CJX, CJZ = cj_axis()


def dz_cj(x):
    """Отклонение Z при относительном изменении ёмкости перемычки x (массив) по оси C_j (квадратично через 0)."""
    x = np.asarray(x, float)
    return np.outer(x, CJC[0]) + np.outer(x * x, CJC[1])


CJ_RESID = float(np.abs(dz_cj(CJX) - CJZ).max())        # невязка МНК на точках оси, Ом


def dz_cs(r):
    """Последовательная ёмкость ввода: C -> C (1 + r), dZ = (1/(C(1+r)) - 1/C) / (j w)."""
    r = np.asarray(r, float)
    D = (1.0 / (CS0 * (1 + r)) - 1.0 / CS0)
    return np.outer(D, 1.0 / (1j * W))


def ratio(e, tab):
    xs, ys = zip(*tab)
    return np.interp(e, xs, ys)


Z_ET = zb(ET[1]) - Z0
REST = Z_ET - dz_cj(np.array([ratio(ET[0], CJ_ETCH)]))[0] - dz_cs(np.array([ratio(ET[0], CS_ETCH)]))[0]
if have(ET2[1]):
    _z2 = zb(ET2[1]) - Z0
    _d1, _d2 = ET2[0], ET[0]
    _det = _d1 * _d2 * (_d2 - _d1)
    QA = (_z2 * _d2 * _d2 - Z_ET * _d1 * _d1) / _det
    QB = (Z_ET * _d1 - _z2 * _d2) / _det
else:
    QA = QB = None


def dz_etch(e, model):
    e = np.asarray(e, float)
    if model == "lin":
        return np.outer(e / ET[0], Z_ET)
    if model == "cj":
        return dz_cj(ratio(e, CJ_ETCH)) + dz_cs(ratio(e, CS_ETCH)) + np.outer(e / ET[0], REST)
    if model == "q":
        if QA is None:
            raise RuntimeError("нет расчёта подтрава 0,02")
        return np.outer(e, QA) + np.outer(e * e, QB)
    raise ValueError(model)


# ---------------------------------------------------------------- выборка
def draw(n, se, seed, sig=None, eps_mean=0.0, two_sided=False):
    sig = dict(SIG, **(sig or {}))
    rng = np.random.default_rng(seed)
    d = {k: rng.normal(0.0, sig[k], n) for k in ("eps", "t", "g1", "g2")}
    d["eps"] = d["eps"] + eps_mean
    e = rng.normal(0.0, se, n)
    d["e"] = e if two_sided else np.abs(e)
    return d


def zsample(d, model="lin", znom=None, only=None, cjx=None):
    n = len(d["e"])
    Z = np.tile(Z0 if znom is None else znom, (n, 1)).astype(complex)
    for k in ("eps", "t", "g1", "g2"):
        if only is None or k in only:
            Z += dz_factor(k, d[k])
    xs = None if cjx is None else np.broadcast_to(np.asarray(cjx, float), (n,)).copy()
    use_e = only is None or "e" in only
    if model == "cj" and xs is not None:
        # сдвиг (подрезка) ёмкости перемычки и подтрав складываются в одну ёмкость: (1 + x_s)(1 + x_e) - 1
        e = d["e"] if use_e else np.zeros(n)
        xe = ratio(e, CJ_ETCH)
        Z += dz_cj((1 + xs) * (1 + xe) - 1) + dz_cs(ratio(e, CS_ETCH)) + np.outer(e / ET[0], REST)
        return Z
    if use_e:
        Z += dz_etch(d["e"], model)
    if xs is not None:                      # сдвиг или подстройка ёмкости перемычки (массив или число)
        Z += dz_cj(xs)
    return Z


def kmax(Z):
    k = kv(Z)
    return k[:, I8].max(axis=1), k[:, I3].max(axis=1), k


def stats(Z):
    k8, k3, k = kmax(Z)
    kw = np.maximum(k8, k3)
    f3 = FB[I3]
    k3a = k[:, I3]
    lo = k3a[:, f3 <= 1.765].max(axis=1)        # нижняя часть B3
    hi = k3a[:, f3 >= 1.825].max(axis=1)        # верхняя часть B3
    mid = k3a[:, (f3 > 1.765) & (f3 < 1.825)].max(axis=1)
    bad = kw > 1.5
    return dict(y14=float(np.mean(kw <= 1.4)), y15=float(np.mean(kw <= 1.5)), y16=float(np.mean(kw <= 1.6)),
                y17=float(np.mean(kw <= 1.7)), b8=float(np.mean(k8 <= 1.5)), b3=float(np.mean(k3 <= 1.5)),
                p50=[float(np.median(k8)), float(np.median(k3))], p90=float(np.percentile(kw, 90)),
                fail_lo=float(np.mean(bad & (lo > 1.5))), fail_hi=float(np.mean(bad & (hi > 1.5))),
                fail_mid=float(np.mean(bad & (mid > 1.5))))


def yield_of(Z):
    k8, k3, _ = kmax(Z)
    return float(np.mean(np.maximum(k8, k3) <= 1.5))


def trim_yield(d, model, znom, cj0, step=0.005, tmax=0.10):
    """Подрезка кольца перемычки: только уменьшение C_j шагами step до tmax, годно при K_стU <= 1,5 хоть на одном шаге."""
    Z = zsample(d, model, znom=znom, cjx=cj0)
    k8, k3, _ = kmax(Z)
    ok = np.maximum(k8, k3) <= 1.5
    for x in np.arange(step, tmax + 1e-9, step):
        idx = np.where(~ok)[0]
        if not len(idx):
            break
        sub = {k: v[idx] for k, v in d.items()}
        Zt = zsample(sub, model, znom=znom, cjx=cj0 - x * (1 + cj0))
        a8, a3, _ = kmax(Zt)
        ok[idx[np.maximum(a8, a3) <= 1.5]] = True
    return float(np.mean(ok))


def select_yield(d, model, ring_step=0.0233, n_rings=4, meas_sd=0.003, seed=5):
    """Отбор платы шляпы из ряда колец по подтраву партии (измерен на купоне с ошибкой meas_sd): кольцо k даёт
    C_j +k*ring_step (кольцо +0,05 мм), выбирается k, ближе всего возвращающее C_j к номиналу."""
    rng = np.random.default_rng(seed)
    em = d["e"] + rng.normal(0.0, meas_sd, len(d["e"]))
    xj = ratio(np.clip(em, 0, None), CJ_ETCH)             # ожидаемая потеря C_j
    k = np.clip(np.round(-xj / ring_step), 0, n_rings - 1)
    Z = zsample(d, model, cjx=k * ring_step)
    return yield_of(Z), np.bincount(k.astype(int), minlength=n_rings) / len(k)


def predict(dev, model="cj"):
    """K_стU B8 / B3 по суперпозиции для одного набора отклонений {eps, t, g1, g2, e}."""
    d = {k: np.array([float(dev.get(k, 0.0))]) for k in ("eps", "t", "g1", "g2", "e")}
    k8, k3, _ = kmax(zsample(d, model))
    return float(k8[0]), float(k3[0])


VALID = [("FR_et20_fd", dict(e=0.02), "подтрав 0,02"),
         ("FR_cdn_fd", dict(eps=0.1, t=0.025, g1=0.06, g2=0.06), "ε +0,1, платы +0,025, зазоры +0,06"),
         ("FR_cup_fd", dict(e=0.0125, eps=-0.1), "подтрав 0,0125 и ε -0,1")]


def validate():
    """Сверка суперпозиции с расчётами FD совместных отклонений: K_стU B8 / B3 и наибольшее |dГ| в полосах."""
    out = []
    for nm, dev, desc in VALID:
        if not have(nm):
            continue
        Zf = zb(nm)
        k8f, k3f, _ = kmax(Zf[None, :])
        row = dict(name=nm, desc=desc, fd=[float(k8f[0]), float(k3f[0])])
        for m in ("lin", "cj", "q"):
            if m == "q" and QA is None:
                continue
            d = {k: np.array([float(dev.get(k, 0.0))]) for k in ("eps", "t", "g1", "g2", "e")}
            Zp = zsample(d, m)[0]
            k8, k3, _ = kmax(Zp[None, :])
            g = lambda Z: (Z - 50) / (Z + 50)
            dg = np.abs(g(Zp) - g(Zf))
            row[m] = [float(k8[0]), float(k3[0]), float(dg[I8].max()), float(dg[I3].max())]
        out.append(row)
    return out


def corners():
    cand = {
        "вниз 1σ (ε +0,1, t +0,025, g1 +0,06, g2 +0,06)": dict(eps=0.1, t=0.025, g1=0.06, g2=0.06),
        "вниз (ε +0,1, t +0,025)": dict(eps=0.1, t=0.025),
        "вниз (ε +0,05, t +0,025, g2 +0,06)": dict(eps=0.05, t=0.025, g2=0.06),
        "вверх (подтрав 0,0125, ε -0,1)": dict(e=0.0125, eps=-0.1),
        "вверх (подтрав 0,0125, ε -0,05, t -0,025)": dict(e=0.0125, eps=-0.05, t=-0.025),
        "вверх (подтрав 0,02, t -0,025, g1 -0,06)": dict(e=0.02, t=-0.025, g1=-0.06),
        "смешанный (подтрав 0,0125, ε +0,1, t +0,025)": dict(e=0.0125, eps=0.1, t=0.025),
        "смешанный (подтрав 0,02, ε +0,1, g2 +0,06)": dict(e=0.02, eps=0.1, g2=0.06),
        "подтрав 0,0125": dict(e=0.0125),
        "подтрав 0,02": dict(e=0.02),
    }
    for nm, dev in cand.items():
        q = ("  q %.2f/%.2f" % predict(dev, "q")) if QA is not None else ""
        print("%-48s lin %.2f/%.2f  cj %.2f/%.2f%s" % ((nm,) + predict(dev, "lin") + predict(dev, "cj") + (q,)))


def cj_sort(d, model, windows, meas_sd=0.01, k_eps=0.15, seed=6):
    """Отбор плат шляпы по измеренной ёмкости перемычки (LCR): x_изм = x_подтрав(e) + k_eps * dε + N(0, meas_sd),
    плата принимается, если x_изм в окне [lo, hi]. Возвращает [(lo, hi, доля принятых, годных среди принятых)]."""
    rng = np.random.default_rng(seed)
    xm = ratio(d["e"], CJ_ETCH) + k_eps * d["eps"] + rng.normal(0.0, meas_sd, len(d["e"]))
    k8, k3, _ = kmax(zsample(d, model))
    good = np.maximum(k8, k3) <= 1.5
    out = []
    for lo, hi in windows:
        acc = (xm >= lo) & (xm <= hi)
        out.append((lo, hi, float(acc.mean()), float(good[acc].mean()) if acc.any() else None))
    return out


def main():
    N = 40000
    res = {"cj_axis_points": CJX.tolist(), "cj_mobius_resid_ohm": CJ_RESID, "have_et2": QA is not None}
    models = ["lin", "cj"] + (["q"] if QA is not None else [])
    # проверка моделей подтрава на расчётах FD
    chk = {}
    for m in models:
        z = dz_etch(np.array([0.05, 0.02, 0.0125]), m)
        chk[m] = [[float(v) for v in kmax(Z0 + z)[0]], [float(v) for v in kmax(Z0 + z)[1]]]
    res["etch_model_K"] = chk
    if QA is not None:
        k8, k3, _ = kmax((Z0 + (zb(ET2[1]) - Z0))[None, :])
        res["et2_fd_K"] = [float(k8[0]), float(k3[0])]
    # ось C_j: проверка на расчётах
    res["cj_check"] = {}
    for x, nm in CJ_PTS:
        a, b, _ = kmax((Z0 + dz_cj(np.array([x]))[0])[None, :])
        c, e, _ = kmax(zb(nm)[None, :])
        res["cj_check"][nm] = [float(a[0]), float(b[0]), float(c[0]), float(e[0])]
    res["validate"] = validate()
    print(json.dumps(res, ensure_ascii=False))
    tab = {}
    for se in (0.0125, 0.025):
        d = draw(N, se, seed=11)
        for m in models:
            s = stats(zsample(d, m))
            one = {}
            for k in ("e", "eps", "t", "g1", "g2"):
                one[k] = yield_of(zsample(d, m, only=[k]))
            wo = {}
            for k in ("e", "eps", "t", "g1", "g2"):
                wo[k] = yield_of(zsample(d, m, only=[x for x in ("e", "eps", "t", "g1", "g2") if x != k]))
            s["only"] = one
            s["without"] = wo
            tab["%s_%g" % (m, se)] = s
            print("σ подтрава %.4f, модель %-3s: K<=1,4 %.1f %%, K<=1,5 %.1f %% (B8 %.1f, B3 %.1f), K<=1,6 %.1f, K<=1,7 %.1f; "
                  "брак: низ B3 %.1f, верх B3 %.1f, середина %.1f %% | только: %s | без: %s" % (
                      se, m, 100 * s["y14"], 100 * s["y15"], 100 * s["b8"], 100 * s["b3"], 100 * s["y16"], 100 * s["y17"],
                      100 * s["fail_lo"], 100 * s["fail_hi"], 100 * s["fail_mid"],
                      ", ".join("%s %.0f" % (k, 100 * v) for k, v in one.items()),
                      ", ".join("%s %.0f" % (k, 100 * v) for k, v in wo.items())), flush=True)
    res["yield"] = tab
    mm = models[-1] if "q" in models else "cj"
    res["main_model"] = mm
    # ужесточение допусков
    tight = {}
    for se in (0.005, 0.0075, 0.01, 0.0125, 0.025):
        for se_eps in (0.05, 0.1):
            for st in (0.0125, 0.025):
                d = draw(N, se, seed=12, sig=dict(eps=se_eps, t=st))
                tight["e%g_eps%g_t%g" % (se, se_eps, st)] = yield_of(zsample(d, mm))
    res["tight"] = tight
    print("ужесточение:", json.dumps(tight, ensure_ascii=False), flush=True)
    # ε партии в среднем 4,5 (середина 4,3...4,7)
    res["eps45"] = {("%g" % se): yield_of(zsample(draw(N, se, seed=13, eps_mean=0.1), mm)) for se in (0.0125, 0.025)}
    print("ε в среднем 4,5:", res["eps45"], flush=True)
    # смещение номинала ёмкости перемычки (кольцо больше): x0 по оси C_j
    shift = {}
    for se in (0.0125, 0.025):
        d = draw(N, se, seed=14)
        row = {}
        for x0 in (-0.01, 0.0, 0.005, 0.01, 0.015, 0.02, 0.03, 0.04):
            row["%g" % x0] = yield_of(zsample(d, mm, cjx=x0))
        shift["%g" % se] = row
    res["cj_shift"] = shift
    print("сдвиг номинала C_j:", json.dumps(shift), flush=True)
    # другие посчитанные FD точки как номинал (отклонения переносятся с финалиста)
    other = {}
    for nm in ("F1_d1_fd", "F1_c1_fd", "F1_c3_fd", "F1_tc_jp_fd", "F1_w3_fd"):
        if have(nm):
            row = {}
            for se in (0.0125, 0.025):
                d = draw(N, se, seed=15)
                row["%g" % se] = yield_of(zsample(d, mm, znom=zb(nm)))
            k8, k3, _ = kmax(zb(nm)[None, :])
            row["nom"] = [float(k8[0]), float(k3[0])]
            other[nm] = row
    res["other_nominal"] = other
    print("другие номиналы:", json.dumps(other), flush=True)
    # подрезка: номинал с кольцом больше (C_j +4,7 % по оси, как кольцо +0,1), подрезка до -10 %
    trim = {}
    for se in (0.0125, 0.025):
        d = draw(N, se, seed=16)
        row = {}
        for x0 in (0.02, 0.047, 0.07):
            row["%g" % x0] = trim_yield(d, mm, Z0, x0)
        row["u1_nom"] = trim_yield(d, mm, zb("F1_u1_fd"), 0.0) if have("F1_u1_fd") else None
        trim["%g" % se] = row
    res["trim"] = trim
    print("подрезка:", json.dumps(trim), flush=True)
    # подрезка при лучшем подтраве и при ε партии σ 0,05 (номинал с кольцом +0,1, посчитан FD)
    if have("F1_u1_fd"):
        tt = {}
        for se in (0.0075, 0.0125, 0.025):
            for seps in (0.05, 0.1):
                d = draw(N, se, seed=19, sig=dict(eps=seps))
                tt["e%g_eps%g" % (se, seps)] = trim_yield(d, mm, zb("F1_u1_fd"), 0.0)
        res["trim_tight"] = tt
        print("подрезка при ужесточении:", json.dumps(tt), flush=True)
    # отбор из ряда колец по подтраву партии
    sel = {}
    for se in (0.0125, 0.025):
        d = draw(N, se, seed=17)
        y, share = select_yield(d, mm)
        sel["%g" % se] = dict(y=y, share=share.tolist())
    res["select"] = sel
    print("отбор колец:", json.dumps(sel), flush=True)
    # входной контроль ёмкости перемычки на плате шляпы
    srt = {}
    wins = [(-0.02, 0.02), (-0.03, 0.01), (-0.025, 0.005), (-0.02, 0.0), (-0.015, 0.005), (-0.01, 0.01)]
    for se in (0.0125, 0.025):
        d = draw(N, se, seed=18)
        for sd in (0.005, 0.01, 0.02):
            srt["%g_%g" % (se, sd)] = cj_sort(d, mm, wins, meas_sd=sd)
    res["cj_sort"] = srt
    print("отбор по ёмкости:", json.dumps(srt), flush=True)
    (OUT / "mc_result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "corners":
        corners()
    elif sys.argv[1:] and sys.argv[1] == "validate":
        for r in validate():
            print(json.dumps(r, ensure_ascii=False))
    else:
        main()
