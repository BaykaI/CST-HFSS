# -*- coding: utf-8 -*-
"""Доля годных номинала FZ_c18 по суперпозиции одиночных отклонений из расчётов FD (как mc.py сводки, другая точка).
Z(f) = Z_ном + сумма dZ_k(d_k). eps, толщина плат: квадратично через 0 по паре расчётов FZ (- и +); зазор диска: + из
FZ, - перенесён с F1_c2 (разность F1_tc_g2m - F1_c2); зазор шляпы: обе стороны перенесены с F1_c2. Подтрав |N(0, σ)|:
lin - секущая по расчёту FZ 0,05; cj - ось ёмкости перемычки (кольцо +0,1 FZ и кольцо -+0,03, перенесённые с F1_c2)
по долям ёмкостей от подтрава (электростатика при меди 18 мкм, fz_etch.json) + последовательная ёмкость ввода точной
формулой + остаток линейно по расчёту 0,05. Воздух под нижней платой в выборку не входит (плата приклеена), его
расчёт дан отдельно. Годно: K_стU <= 1,5 во всех точках обеих полос (сетка 1 МГц, края включены).
  python -B mc_fz.py"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\cube_ant")
FD = ROOT / "fdcheck"
OUT = ROOT / "fdretune"
B8, B3 = (0.880, 0.960), (1.710, 1.880)
NOM = "FZ_c18_fd"
SIG = {"eps": 0.10, "t": 0.025, "g1": 0.06, "g2": 0.06}
N = 40000
ETCH = json.load(open(OUT / "fz_etch.json", encoding="utf-8"))
CJ_ETCH = list(zip(ETCH["e"], ETCH["cj"]))
CS_ETCH = list(zip(ETCH["e"], ETCH["cs"]))
CS0 = 2.211e-12
X_TR = ETCH["cj_tr0"]                    # кольцо +0,1: ёмкость перемычки +4,8 %


def load(name):
    z = np.load(FD / name / "res.npz")
    f = np.asarray(z["f"], float)
    s = np.asarray(z["s11"], complex)
    return f, 50 * (1 + s) / (1 - s)


def have(name):
    """Есть годный расчёт: res.npz и решатель закончил (ok=1), иначе (сбой сеточника) не годится."""
    if not (FD / name / "res.npz").exists():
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


def dz_of(name, fz=None, f1=None):
    """Отклонение Z: из расчёта FZ, иначе перенесённое с F1_c2 (разность расчёта допуска и F1_c2)."""
    if fz and have(fz):
        return zb(fz) - Z0, "FZ"
    return zb(f1) - ZF1, "F1"


SRC = {}


def pair(k, lo, hi):
    (d1, fz1, f11), (d2, fz2, f12) = lo, hi
    z1, s1 = dz_of(k, fz1, f11)
    z2, s2 = dz_of(k, fz2, f12)
    SRC[k] = (s1, s2)
    det = d1 * d2 * (d2 - d1)
    return (z1 * d2 * d2 - z2 * d1 * d1) / det, (z2 * d1 - z1 * d2) / det


QF = {
    # FZ_c18_e43_fd и FZ_c18_e43r_fd - сбой сеточника (решатель ok=0), их res.npz не годится; FZ_c18_e43c_fd тоже (cpw 7 сетку не меняет), годный повтор e43a (адаптация на 1,70 ГГц)
    "eps": pair("eps", (-0.1, "FZ_c18_e43a_fd", "F1_tc_e43_fd"), (0.3, "FZ_c18_e47_fd", "F1_tc_e47_fd")),
    "t": pair("t", (-0.074, "FZ_c18_t69_fd", "F1_tc_t69_fd"), (0.076, "FZ_c18_t84_fd", "F1_tc_t84_fd")),
    "g1": pair("g1", (-0.2, None, "F1_tc_g1m_fd"), (0.2, None, "F1_tc_g1p_fd")),
    "g2": pair("g2", (-0.2, None, "F1_tc_g2m_fd"), (0.2, "FZ_c18_g2p_fd", "F1_tc_g2p_fd")),
}


def kv(Z):
    g = np.abs((Z - 50) / (Z + 50))
    return (1 + g) / (1 - np.minimum(g, 0.99999))


def dz_factor(k, d):
    a, b = QF[k]
    d = np.asarray(d, float)
    return np.outer(d, a) + np.outer(d * d, b)


# ось ёмкости перемычки: x = 0 (номинал FZ), -+0,014 (перенос с F1_c2), X_TR (кольцо +0,1, расчёт FZ)
def cj_axis():
    xs = [-0.014, 0.014]
    zs = [zb("F1_tc_jm_fd") - ZF1, zb("F1_tc_jp_fd") - ZF1]
    if have("FZ_c18_tr_fd"):
        xs.append(X_TR)
        zs.append(zb("FZ_c18_tr_fd") - Z0)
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


ET = (0.05, "FZ_c18_et_fd")
Z_ET = zb(ET[1]) - Z0 if have(ET[1]) else (zb("F1_tc_et_fd") - ZF1)
REST = Z_ET - dz_cj(np.array([ratio(ET[0], CJ_ETCH)]))[0] - dz_cs(np.array([ratio(ET[0], CS_ETCH)]))[0]


ET2 = (0.02, "FZ_c18_et20_fd")
if have(ET2[1]):                                # квадратично через 0 по двум расчётам подтрава FZ (0,02 и 0,05)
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


def trim_yield(d, znom, cj0, step=0.005, tmax=0.10):
    Z = zsample(d, "cj", znom=znom, cjx=cj0)
    k8, k3, _ = kmax(Z)
    ok = np.maximum(k8, k3) <= 1.5
    ok0 = ok.copy()
    for x in np.arange(step, tmax + 1e-9, step):
        idx = np.where(~ok)[0]
        if not len(idx):
            break
        sub = {k: v[idx] for k, v in d.items()}
        Zt = zsample(sub, "cj", znom=znom, cjx=cj0 - x * (1 + cj0))
        a8, a3, _ = kmax(Zt)
        ok[idx[np.maximum(a8, a3) <= 1.5]] = True
    return float(np.mean(ok)), float(np.mean(ok0))


def main():
    R = dict(src=SRC, cj_axis_resid=float(np.abs(dz_cj(CJX) - CJZ).max()),
             et_src="FZ" if have(ET[1]) else "F1", tr=have("FZ_c18_tr_fd"))
    for se in (0.0125, 0.025):
        d = draw(N, se, 11)
        row = {}
        for m in ("lin", "cj") + (("q",) if QA is not None else ()):
            row[m] = stats(zsample(d, m))
        row["only"] = {k: float(np.mean(np.maximum(*kmax(zsample(d, "cj", only=[k]))[:2]) <= 1.5))
                       for k in ("e", "eps", "t", "g1", "g2")}
        row["trim_model"] = trim_yield(d, Z0, X_TR)
        if have("FZ_c18_tr_fd"):
            row["trim_fd"] = trim_yield(d, zb("FZ_c18_tr_fd"), 0.0)
        R["%g" % se] = row
        print("σ подтрава %g: lin %s | cj %s | q %s" % (se, row["lin"], row["cj"], row.get("q")))
        print("   только фактор:", row["only"])
        print("   подрезка (модель от номинала, кольцо +4,8 %%): %.3f (до подрезки %.3f)" % row["trim_model"])
        if "trim_fd" in row:
            print("   подрезка (от расчёта кольца +0,1): %.3f (до подрезки %.3f)" % row["trim_fd"])
    k8, k3, _ = kmax(zb(NOM)[None, :])
    print("номинал по модели: %.3f / %.3f; невязка оси C_j %.2f Ом; источники %s" % (k8[0], k3[0], R["cj_axis_resid"], SRC))
    (OUT / "mc_fz.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
