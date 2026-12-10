# -*- coding: utf-8 -*-
"""Доля годных итога на покупных стойках (FS_c3_fd) по суперпозиции одиночных отклонений из расчётов FD. Копия
mc_fz.py (исходник не меняется), другая точка и свои расчёты допусков.
Z(f) = Z_ном + сумма dZ_k(d_k).
  ε FR4 и толщина плат шляпы и диска: квадратично через 0 по паре расчётов FS (ε 4,3 и 4,7, платы 0,69 и 0,84);
  длина стоек (зазор над медью земли g1 и над медью шляпы g2): + из расчёта FS (стойка длиннее на 0,15), − перенесён с
    F1_c2 (разность F1_tc_g1m или F1_tc_g2m и F1_c2, зазор −0,2), квадратично через 0 по этим двум точкам;
  подтрав |N(0, σ)|: lin - секущая по расчёту FS 0,05; q - квадратично через 0 по FS 0,02 и 0,05; cj - ось ёмкости
    перемычки (кольцо −+0,03 перенесено с F1_c2, кольцо +0,1 расчётом FS) по долям ёмкостей от подтрава
    (электростатика итога, fs_etch.json) + последовательная ёмкость ввода точной формулой + остаток линейно по 0,05;
  подрезка (кольцо перемычки больше на 0,1, затем снятие ёмкости перемычки шагами 0,5 % до 10 % по K_стU): от номинала
    по оси ёмкости (кольцо +4,83 % по электростатике, trim_model) и от расчёта FS платы под подрезку приращениями по оси
    от его точки (trim_fd); прежняя форма mc_fz (ось от нуля прямо в точке платы под подрезку) для сравнения под ключом
    trim_fd_old, у этой точки она хуже совпадает с расчётом платы после подрезки (notch_fd.forms).
Воздух под нижней платой в выборку не входит (плата приклеена), его расчёт дан отдельно. Разбросы как у прежнего
финалиста: ε N(0; 0,1), толщина N(0; 0,025), длина стоек N(0; 0,06) каждого уровня, подтрав |N(0; σ)|, σ 0,0125 и
0,025. Годно: K_стU ≤ 1,5 во всех точках обеих полос (сетка 1 МГц, края включены). 40 тыс. образцов.
Дополнительно (в json под своими ключами, trimdata их не читает): действие выемок подрезки по расчёту платы после
подрезки, проверка модели оси ёмкости на нём, подрезка шагом 1 % ёмкости.
  python -B mc_fs.py          -> mc_fs.json
  python -B mc_fs.py fig      -> mc_fs.json (с кривой от σ подтрава) и рисунок FS_доля_годных.png
  python -B mc_fs.py figonly  -> только рисунок по готовому mc_fs.json"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\cube_ant")
FD = ROOT / "fdcheck"
OUT = ROOT / "fdretune"
B8, B3 = (0.880, 0.960), (1.710, 1.880)
NOM = "FS_c3_fd"
PRE = "FS_c3"
OWN = "FS"                                # метка своих расчётов (pkg\trimdata.yield_info: перенесённые - не OWN)
SIG = {"eps": 0.10, "t": 0.025, "g1": 0.06, "g2": 0.06}
N = 40000
ETCH = json.load(open(OUT / "fs_etch.json", encoding="utf-8"))
CJ_ETCH = list(zip(ETCH["e"], ETCH["cj"]))
CS_ETCH = list(zip(ETCH["e"], ETCH["cs"]))
CS0 = float(ETCH["CS0_pF"]) * 1e-12       # C_f + C_ш итога по электростатике, Ф
X_TR = float(ETCH["cj_tr0"])              # кольцо +0,1: ёмкость перемычки +4,83 %
TRN = PRE + "_trn_fd"                     # плата под подрезку после трёх выемок 1 x 0,2 на каждом кольце
N_NOTCH = 3


def load(name):
    z = np.load(FD / name / "res.npz")
    f = np.asarray(z["f"], float)
    s = np.asarray(z["s11"], complex)
    return f, 50 * (1 + s) / (1 - s)


def have(name):
    """Есть годный расчёт: res.npz и решатель закончил (ok=1), иначе (сбой сеточника) не годится."""
    if not name or not (FD / name / "res.npz").exists():
        return False
    try:
        m = json.load(open(FD / name / "metrics.json", encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return False
    return str(m.get("solver", "")).startswith("ok=1")


f0, _Z = load(NOM)
SEL = ((f0 >= B8[0] - 1e-9) & (f0 <= B8[1] + 1e-9)) | ((f0 >= B3[0] - 1e-9) & (f0 <= B3[1] + 1e-9))
FB = f0[SEL]
I8 = (FB >= B8[0] - 1e-9) & (FB <= B8[1] + 1e-9)
I3 = (FB >= B3[0] - 1e-9) & (FB <= B3[1] + 1e-9)
W = 2 * np.pi * FB * 1e9


def zb(name):
    f, Z = load(name)
    if len(f) != len(f0) or np.abs(f - f0).max() > 1e-6:
        Z = np.interp(f0, f, Z.real) + 1j * np.interp(f0, f, Z.imag)
    return Z[SEL]


Z0 = zb(NOM)
ZF1 = zb("F1_c2_fd")
SRC = {}
USED = {}


def side(k, own, f1):
    """Отклонение Z одной стороны: из своего расчёта FS (own = (d, имя)), иначе перенесённое с F1_c2 (f1 = (d, имя)):
    (d, dZ, источник)."""
    if own and have(own[1]):
        USED.setdefault(k, []).append(own[1])
        return own[0], zb(own[1]) - Z0, OWN
    if not f1 or not have(f1[1]):
        raise FileNotFoundError("%s: нет ни своего расчёта %s, ни переноса %s" % (k, own, f1))
    USED.setdefault(k, []).append(f1[1] + " - F1_c2_fd")
    return f1[0], zb(f1[1]) - ZF1, "F1"


def pair(k, lo, hi):
    d1, z1, s1 = side(k, *lo)
    d2, z2, s2 = side(k, *hi)
    SRC[k] = (s1, s2)
    det = d1 * d2 * (d2 - d1)
    return (z1 * d2 * d2 - z2 * d1 * d1) / det, (z2 * d1 - z1 * d2) / det


QF = {
    "eps": pair("eps", ((-0.1, PRE + "_e43_fd"), (-0.1, "F1_tc_e43_fd")), ((0.3, PRE + "_e47_fd"), (0.3, "F1_tc_e47_fd"))),
    "t": pair("t", ((-0.074, PRE + "_t69_fd"), (-0.074, "F1_tc_t69_fd")), ((0.076, PRE + "_t84_fd"), (0.076, "F1_tc_t84_fd"))),
    "g1": pair("g1", (None, (-0.2, "F1_tc_g1m_fd")), ((0.15, PRE + "_s1p_fd"), (0.2, "F1_tc_g1p_fd"))),
    "g2": pair("g2", (None, (-0.2, "F1_tc_g2m_fd")), ((0.15, PRE + "_s2p_fd"), (0.2, "F1_tc_g2p_fd"))),
}


def kv(Z):
    g = np.abs((Z - 50) / (Z + 50))
    return (1 + g) / (1 - np.minimum(g, 0.99999))


def dz_factor(k, d):
    a, b = QF[k]
    d = np.asarray(d, float)
    return np.outer(d, a) + np.outer(d * d, b)


# ось ёмкости перемычки: x = 0 (номинал FS), -+0,014 (перенос с F1_c2), X_TR (кольцо +0,1, расчёт FS)
def cj_axis():
    xs = [-0.014, 0.014]
    zs = [zb("F1_tc_jm_fd") - ZF1, zb("F1_tc_jp_fd") - ZF1]
    if have(PRE + "_tr_fd"):
        xs.append(X_TR)
        zs.append(zb(PRE + "_tr_fd") - Z0)
    xs, zs = np.array(xs), np.array(zs)
    A = np.stack([xs, xs * xs], axis=1)
    return np.linalg.lstsq(A, zs, rcond=None)[0], xs, zs


CJC, CJX, CJZ = cj_axis()


def dz_cj(x):
    x = np.asarray(x, float)
    return np.outer(x, CJC[0]) + np.outer(x * x, CJC[1])


def dz_cs(r):
    r = np.asarray(r, float)
    return np.outer(1.0 / (CS0 * (1 + r)) - 1.0 / CS0, 1.0 / (1j * W))


def ratio(e, tab):
    xs, ys = zip(*tab)
    return np.interp(e, xs, ys)


ET = (0.05, PRE + "_et_fd")
Z_ET = zb(ET[1]) - Z0 if have(ET[1]) else (zb("F1_tc_et_fd") - ZF1)
REST = Z_ET - dz_cj(np.array([ratio(ET[0], CJ_ETCH)]))[0] - dz_cs(np.array([ratio(ET[0], CS_ETCH)]))[0]


ET2 = (0.02, PRE + "_et20_fd")
if have(ET2[1]):                                # квадратично через 0 по двум расчётам подтрава FS (0,02 и 0,05)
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
    if model == "q":
        return np.outer(e, QA) + np.outer(e * e, QB)
    return dz_cj(ratio(e, CJ_ETCH)) + dz_cs(ratio(e, CS_ETCH)) + np.outer(e / ET[0], REST)


def draw(n, se, seed, sig=None):
    sig = dict(SIG, **(sig or {}))
    rng = np.random.default_rng(seed)
    d = {k: rng.normal(0.0, sig[k], n) for k in ("eps", "t", "g1", "g2")}
    d["e"] = np.abs(rng.normal(0.0, se, n))
    return d


def zsample(d, model, znom=None, only=None, cjx=None):
    n = len(d["e"])
    Z = np.tile(Z0 if znom is None else znom, (n, 1)).astype(complex)
    for k in ("eps", "t", "g1", "g2"):
        if only is None or k in only:
            Z += dz_factor(k, d[k])
    use_e = only is None or "e" in only
    e = d["e"] if use_e else np.zeros(n)
    if cjx is not None:                      # сдвиг ёмкости перемычки (кольцо, подрезка) вместе с подтравом
        xs = np.broadcast_to(np.asarray(cjx, float), (n,))
        xe = ratio(e, CJ_ETCH)
        Z += dz_cj((1 + xs) * (1 + xe) - 1) + dz_cs(ratio(e, CS_ETCH)) + np.outer(e / ET[0], REST)
        return Z
    if use_e:
        Z += dz_etch(e, model)
    return Z


def kmax(Z):
    k = kv(Z)
    return k[:, I8].max(axis=1), k[:, I3].max(axis=1), k


def stats(Z):
    k8, k3, k = kmax(Z)
    kw = np.maximum(k8, k3)
    f3 = FB[I3]
    k3a = k[:, I3]
    lo = k3a[:, f3 <= 1.765].max(axis=1)
    hi = k3a[:, f3 >= 1.825].max(axis=1)
    bad = kw > 1.5
    return dict(y14=float(np.mean(kw <= 1.4)), y15=float(np.mean(kw <= 1.5)), y16=float(np.mean(kw <= 1.6)),
                b8=float(np.mean(k8 <= 1.5)), fail_lo=float(np.mean(bad & (lo > 1.5))),
                fail_hi=float(np.mean(bad & (hi > 1.5))))


def ztr_base():
    """Опора подрезки от расчёта FS платы под подрезку: Z_tr - dz_cj(X_TR), чтобы zsample с cjx = X_TR - x (1 + X_TR)
    давал Z_tr + [dz_cj(c) - dz_cj(X_TR)], то есть приращения по оси ёмкости от точки платы под подрезку. В mc_fz.py
    (trim_fd) ось бралась от нуля прямо в точке платы под подрезку; у этой точки ось заметно нелинейна (|2 b X_TR| около
    трети |a| в B3), и прежняя форма хуже совпадает с расчётом после подрезки (mc_fs.json, notch_fd.forms), она
    оставлена под ключом trim_fd_old."""
    return zb(PRE + "_tr_fd") - dz_cj([X_TR])[0]


def trim_yield(d, znom, cj0, step=0.005, tmax=0.10, detail=False):
    Z = zsample(d, "cj", znom=znom, cjx=cj0)
    k8, k3, _ = kmax(Z)
    ok = np.maximum(k8, k3) <= 1.5
    ok0 = ok.copy()
    used = np.zeros(len(ok))
    for x in np.arange(step, tmax + 1e-9, step):
        idx = np.where(~ok)[0]
        if not len(idx):
            break
        sub = {k: v[idx] for k, v in d.items()}
        Zt = zsample(sub, "cj", znom=znom, cjx=cj0 - x * (1 + cj0))
        a8, a3, _ = kmax(Zt)
        good = idx[np.maximum(a8, a3) <= 1.5]
        ok[good] = True
        used[good] = x
    if detail:
        return float(np.mean(ok)), float(np.mean(ok0)), used[ok & ~ok0]
    return float(np.mean(ok)), float(np.mean(ok0))


def notch_fd():
    """Действие трёх выемок по расчётам FS платы под подрезку до и после: сдвиг нижнего минимума K_стU в B3 и
    ёмкость перемычки после подрезки по оси ёмкости (наилучшее совпадение Z в B3 с расчётом после подрезки)."""
    tr, trn = PRE + "_tr_fd", TRN
    if not (have(tr) and have(trn)):
        return None
    out = {}
    f, Ztr = load(tr)
    _, Ztn = load(trn)
    _, Zn = load(NOM)

    def lowmin(Z):
        k = kv(Z)
        s = np.where((f >= B3[0] - 0.03) & (f <= B3[1] + 0.03))[0]
        mins = [i for i in s[1:-1] if k[i] < k[i - 1] and k[i] <= k[i + 1]]
        return (float(f[mins[0]]), float(k[mins[0]])) if mins else (None, None)
    out["min_nom"], out["min_tr"], out["min_trn"] = lowmin(Zn), lowmin(Ztr), lowmin(Ztn)
    if out["min_tr"][0] and out["min_trn"][0]:
        out["df_per_notch_mhz"] = (out["min_trn"][0] - out["min_tr"][0]) * 1000 / N_NOTCH
    z_trn = zb(trn)
    xs = np.linspace(-0.08, 0.10, 3601)
    err = [float(np.sqrt(np.mean(np.abs((Z0 + dz_cj([x])[0] - z_trn)[I3]) ** 2))) for x in xs]
    i = int(np.argmin(err))
    out["x_trn_axis"] = float(xs[i])
    out["fit_rms_ohm"] = err[i]
    out["per_notch_axis"] = float(((1 + xs[i]) / (1 + X_TR)) ** (1.0 / N_NOTCH) - 1)
    out["per_notch_estat_1x0,2"] = float(ETCH["cut"]["0.2"]["per_notch"])
    out["per_notch_estat_1x0,1"] = float(ETCH["cut"]["0.1"]["per_notch"])
    # модель подрезки от расчёта платы под подрезку: три выемки по электростатике против расчёта после подрезки
    xe = (1 + ETCH["cut"]["0.2"]["per_notch"]) ** N_NOTCH - 1
    zp = zb(tr) + dz_cj([(1 + X_TR) * (1 + xe) - 1])[0] - dz_cj([X_TR])[0]
    k8p, k3p, _ = kmax(zp[None, :])
    k8f, k3f, _ = kmax(z_trn[None, :])
    out["model_from_tr_k"] = [float(k8p[0]), float(k3p[0])]
    out["fd_trn_k"] = [float(k8f[0]), float(k3f[0])]
    out["model_from_tr_err_ohm"] = float(np.sqrt(np.mean(np.abs((zp - z_trn)[I3]) ** 2)))
    # три формы модели подрезки против расчёта после подрезки (ошибка Z в B3, Ом): снятая выемками ёмкость по
    # электростатике (3 x 1 x 0,2) и по оси (x_trn_axis)
    ztr = zb(tr)
    forms = {}
    for nm, xn in (("estat", xe), ("axis", (1 + out["x_trn_axis"]) / (1 + X_TR) - 1)):
        c = (1 + X_TR) * (1 + xn) - 1
        cand = {"model": Z0 + dz_cj([c])[0], "fd_old": ztr + dz_cj([xn])[0],
                "fd": ztr + dz_cj([c])[0] - dz_cj([X_TR])[0]}
        forms[nm] = {k: dict(err_b3_ohm=float(np.sqrt(np.mean(np.abs((z - z_trn)[I3]) ** 2))),
                             k=[float(v[0]) for v in kmax(z[None, :])[:2]]) for k, z in cand.items()}
    out["forms"] = forms
    return out


def run(fig=False):
    R = dict(nom=NOM, src=SRC, used=USED, sig=SIG, n=N, cj_axis_resid=float(np.abs(dz_cj(CJX) - CJZ).max()),
             cj_axis_x=[float(x) for x in CJX], et_src=OWN if have(ET[1]) else "F1", et2=have(ET2[1]),
             tr=have(PRE + "_tr_fd"), x_tr=X_TR)
    for se in (0.0125, 0.025):
        d = draw(N, se, 11)
        row = {}
        for m in ("lin", "cj") + (("q",) if QA is not None else ()):
            row[m] = stats(zsample(d, m))
        row["only"] = {k: float(np.mean(np.maximum(*kmax(zsample(d, "cj", only=[k]))[:2]) <= 1.5))
                       for k in ("e", "eps", "t", "g1", "g2")}
        row["trim_model"] = trim_yield(d, Z0, X_TR)
        if have(PRE + "_tr_fd"):
            zf = ztr_base()
            y, y0, used = trim_yield(d, zf, X_TR, detail=True)
            row["trim_fd"] = [y, y0]
            row["trim_fd_cut_pct"] = dict(mean=float(100 * used.mean()) if len(used) else 0.0,
                                          p90=float(100 * np.percentile(used, 90)) if len(used) else 0.0,
                                          max=float(100 * used.max()) if len(used) else 0.0)
            row["trim_fd_step1pct"] = trim_yield(d, zf, X_TR, step=0.01)
            row["trim_fd_old"] = trim_yield(d, zb(PRE + "_tr_fd"), 0.0)      # прежняя форма mc_fz (для сравнения)
        R["%g" % se] = row
        print("σ подтрава %g: lin %s | cj %s | q %s" % (se, row["lin"], row["cj"], row.get("q")))
        print("   только фактор:", row["only"])
        print("   подрезка (модель от номинала, кольцо %+.2f %%): %.3f (до подрезки %.3f)" % ((100 * X_TR,) +
                                                                                     tuple(row["trim_model"])))
        if "trim_fd" in row:
            print("   подрезка (от расчёта кольца +0,1): %.3f (до подрезки %.3f), снято ёмкости %s, шагом 1 %%: %.3f; "
                  "прежняя форма mc_fz %.3f (до подрезки %.3f)" % (
                      row["trim_fd"][0], row["trim_fd"][1], row["trim_fd_cut_pct"], row["trim_fd_step1pct"][0],
                      row["trim_fd_old"][0], row["trim_fd_old"][1]))
    k8, k3, _ = kmax(zb(NOM)[None, :])
    R["nom_k"] = [float(k8[0]), float(k3[0])]
    R["notch_fd"] = notch_fd()
    print("номинал по модели: %.3f / %.3f; невязка оси C_j %.2f Ом; источники %s" % (k8[0], k3[0], R["cj_axis_resid"],
                                                                                SRC))
    print("выемки по расчёту:", R["notch_fd"])
    if fig:
        R["curve"] = curve()
    (OUT / "mc_fs.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
    return R


SE_CURVE = [0.005, 0.0075, 0.01, 0.0125, 0.0175, 0.025, 0.03]


def curve(n=20000):
    """Доля годных от разброса подтрава: без подстройки (три модели подтрава), с подрезкой (две оценки)."""
    cur = {k: [] for k in ("lin", "cj", "q", "trim_model", "trim_fd")}
    for se in SE_CURVE:
        d = draw(n, se, 31)
        for m in ("lin", "cj", "q"):
            if m == "q" and QA is None:
                cur[m].append(None)
                continue
            cur[m].append(stats(zsample(d, m))["y15"])
        cur["trim_model"].append(trim_yield(d, Z0, X_TR)[0])
        cur["trim_fd"].append(trim_yield(d, ztr_base(), X_TR)[0] if have(PRE + "_tr_fd") else None)
        print("кривая σ %g: %s" % (se, {k: v[-1] for k, v in cur.items()}), flush=True)
    return dict(se=SE_CURVE, n=n, seed=31, y15=cur)


C_NO, C_TR = "#2a78d6", "#eb6834"         # категориальные слоты 1 и 2 эталонной палитры (dataviz, светлый фон)
C_BAR, C_INK, C_INK2 = "#5598e7", "#0b0b0b", "#52514e"
FIG = OUT / "FS_доля_годных.png"


def figure(R, path=FIG):
    """Рисунок доли годных: от разброса подтрава без подстройки и с подрезкой (полосы - разброс моделей и оценок,
    линия - наименьшая из них), справа годных при одном отклонении. Числа только из R (mc_fs.json)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.formatter.use_locale": False})
    kst = r"$K_{\mathrm{стU}}$"
    com = FuncFormatter(lambda x, pos=None: ("%g" % x).replace(".", ","))
    cv = R["curve"]
    x = 1000 * np.array(cv["se"])
    ms = [m for m in ("lin", "cj", "q") if all(v is not None for v in cv["y15"][m])]
    no = 100 * np.array([cv["y15"][m] for m in ms])
    trs = [m for m in ("trim_model", "trim_fd") if all(v is not None for v in cv["y15"][m])]
    tr = 100 * np.array([cv["y15"][m] for m in trs])
    fig = plt.figure(figsize=(13.2, 6.3))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.55, 1.0], wspace=0.36, left=0.06, right=0.985, top=0.86, bottom=0.25)
    ax, bx = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
    fig.suptitle("Доля годных антенны на покупных стойках по допускам изготовления (суперпозиция расчётов частотным "
                 "решателем)", fontsize=12, y=0.975)
    for Y, c, lab in ((no, C_NO, "без подстройки"), (tr, C_TR, "плата шляпы под подрезку и подрезка по %s" % kst)):
        lo, hi = Y.min(axis=0), Y.max(axis=0)
        ax.fill_between(x, lo, hi, color=c, alpha=0.18, lw=0)
        ax.plot(x, lo, "-o", color=c, lw=2.0, ms=6.5, mec="white", mew=1.2, label=lab)
    ax.axhline(90, color="0.55", lw=0.8, ls=":")
    ax.text(x.max(), 91, "90 %", ha="right", va="bottom", fontsize=8.5, color=C_INK2)
    for se in (0.0125, 0.025):
        row = R.get("%g" % se)
        if not row:
            continue
        yn = 100 * min(row[m]["y15"] for m in ("lin", "cj", "q") if m in row)
        yt = 100 * min(row[q][0] for q in ("trim_model", "trim_fd") if q in row)
        xs = 1000 * se
        ax.axvline(xs, color="0.80", lw=0.8, zorder=0)
        ax.annotate("%d %%" % round(yn), (xs, yn), (8, -14), textcoords="offset points", fontsize=9.5, color=C_INK,
                    ha="left", va="center")
        ax.annotate("%d %%" % round(yt), (xs, yt), (8, 10), textcoords="offset points", fontsize=9.5, color=C_INK,
                    ha="left", va="center")
    ax.set_xlim(x.min() - 1.5, x.max() + 1.5)
    ax.set_ylim(0, 100)
    ax.xaxis.set_major_formatter(com)
    ax.set_xlabel("разброс подтрава по кромке меди σ, мкм (подтрав только в минус, |N(0; σ)|)")
    ax.set_ylabel("годных, %% (%s ≤ 1,5 во всех точках B8 и B3)" % kst)
    ax.grid(True, lw=0.4, alpha=0.35)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="lower left", fontsize=9, frameon=False)
    ax.set_title("Наименьшая из оценок (линия) и их разброс (полоса)", fontsize=10, loc="left")
    # годных при одном отклонении
    r1, r2 = R["0.0125"]["only"], R["0.025"]["only"]
    items = [("подтрав, σ 12,5 мкм", r1["e"]), ("подтрав, σ 25 мкм", r2["e"]), ("ε FR4, σ 0,1", r1["eps"]),
             ("толщина плат шляпы\nи диска, σ 0,025 мм", r1["t"]), ("длина стоек под платой\nшляпы, σ 0,06 мм", r1["g1"]),
             ("длина стоек под платой\nдиска, σ 0,06 мм", r1["g2"])]
    yy = np.arange(len(items))[::-1]
    vals = [100 * v for _, v in items]
    bx.barh(yy, vals, height=0.62, color=C_BAR, edgecolor="white", linewidth=2)
    for y_, v in zip(yy, vals):
        bx.text(min(v, 100) + 1.2 if v < 88 else v - 1.2, y_, "%d %%" % round(v), va="center",
                ha="left" if v < 88 else "right", fontsize=9.5, color=C_INK if v < 88 else "white")
    bx.set_yticks(yy)
    bx.set_yticklabels([n for n, _ in items], fontsize=9)
    bx.set_xlim(0, 100)
    bx.set_xlabel("годных, %% (%s ≤ 1,5), остальное как в номинале" % kst)
    bx.grid(True, axis="x", lw=0.4, alpha=0.35)
    for s in ("top", "right"):
        bx.spines[s].set_visible(False)
    bx.set_title("Годных при одном отклонении", fontsize=10, loc="left")
    src = R.get("src") or {}
    moved = [w for k, w in (("g1", "стоек шляпы"), ("g2", "стоек диска")) if (src.get(k) or ["", ""])[0] != OWN]
    note = "\n".join([
        "Разбросы: ε FR4 N(0; 0,1), толщина плат N(0; 0,025) мм, длина стоек каждого уровня N(0; 0,06) мм, подтрав "
        "|N(0; σ)|. Образцов %d тыс. в точках 12,5 и 25 мкм, %d тыс. на кривых." % (R["n"] // 1000, cv["n"] // 1000),
        "Подрезка: ёмкость перемычки снимается шагами 0,5 %% до 10 %%, пока %s не станет ≤ 1,5. Воздух под нижней платой "
        "в выборку не входит (плата приклеена), он посчитан отдельно." % kst,
        "Укорочение %s (зазор −0,2 мм) взято из расчёта прежнего варианта антенны, удлинение на 0,15 мм посчитано для "
        "этого варианта." % (" и ".join(moved) if moved else "стоек")])
    fig.text(0.06, 0.025, note, fontsize=8.5, color=C_INK2, ha="left", va="bottom", linespacing=1.5)
    fig.savefig(path, dpi=125)
    plt.close(fig)
    print("рисунок:", path)


if __name__ == "__main__":
    if "figonly" in sys.argv[1:]:
        figure(json.load(open(OUT / "mc_fs.json", encoding="utf-8")))
    else:
        R_ = run(fig="fig" in sys.argv[1:])
        if "fig" in sys.argv[1:]:
            figure(R_)
