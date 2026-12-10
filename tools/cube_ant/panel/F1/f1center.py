# -*- coding: utf-8 -*-
"""Доля годных и центрирование размеров по допускам (ветка F1).

Отклонения Z от номинала по факторам берутся из расчётов допусков FD опорной точки (префикс), квадратично через 0
по двум расчётам или линейно по одному. Подтрав можно считать составной моделью: ёмкость перемычки по дробно-линейной
модели (C_j(r_jr - e, зазор 0,3 + 2e) по электростатике), ёмкость ввода по последовательной модели (C_f + C_ш при
r_i - e, s_f + 2e, r_hs + e) и остаток линейно по расчёту подтрава 0,05.
Номинал другой точки p: Z_FD(p), если она посчитана, иначе суррогат f1opt с опорой на опорную точку.
  python -B f1center.py yield опора префикс [имя_или_p ...] [--se=0.0125] [--n=20000] [--comp]
  python -B f1center.py opt опора префикс [--se=0.0125] [--q=90] [--tr=1] [--comp]"""
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import captab as CT  # noqa: E402
import f1opt as O  # noqa: E402
import fdlib as F  # noqa: E402

FGM, W = O.FGM, O.W
S8, S3 = O.S8, O.S3
SIG = {"eps": 0.10, "t": 0.025, "g1": 0.06, "g2": 0.06}
_EST = {}


def have(nm):
    return (F.FD / nm / "res.npz").exists()


def zfd(nm):
    return F.zg(nm, FGM)


def quad(Z0, pts):
    if len(pts) == 1:
        d1, t1 = pts[0]
        z1 = zfd(t1) - Z0
        return lambda d: np.outer(d / d1, z1)
    (d1, t1), (d2, t2) = sorted(pts)[:2]
    z1, z2 = zfd(t1) - Z0, zfd(t2) - Z0
    det = d1 * d2 * (d2 - d1)
    a = (z1 * d2 * d2 - z2 * d1 * d1) / det
    b = (z2 * d1 - z1 * d2) / det
    return lambda d: np.outer(d, a) + np.outer(d * d, b)


def cj_etch(r_jr, e):
    """Ёмкость перемычки при подтраве e; радиус округляется до 0,05 (нужно только отношение к e = 0)."""
    import estat
    r = round(round(r_jr / 0.05) * 0.05, 3)
    key = (r, round(e, 5))
    if key not in _EST:
        _EST[key] = estat.cj(r_p=0.4, r_a=r - e, r_b=r + 0.3 + e, h=0.01)
    return _EST[key]


def cf_etch(r_i, e):
    import axcap
    r = round(round(r_i / 0.1) * 0.1, 3)
    key = ("f", r, round(e, 5))
    if key not in _EST:
        d = axcap.cf_feed(r - e, s_f=0.3 + 2 * e, r_hs=1.65 + e, h=0.03)
        _EST[key] = d["Cf"] + d["Ch"]
    return _EST[key]


class Tol:
    def __init__(self, base, pre, comp=False, two=False):
        self.two = two
        self.M = O.Model()
        self.M.fit_q()
        self.base = base
        self.pb = np.array(self.M.pts[base], float)
        self.Z0 = zfd(base)
        self.comp = comp
        f = {}
        f["eps"] = [(d, pre + "_%s_fd" % s) for d, s in ((-0.1, "e43"), (0.3, "e47")) if have(pre + "_%s_fd" % s)]
        f["t"] = [(d, pre + "_%s_fd" % s) for d, s in ((-0.074, "t69"), (0.076, "t84")) if have(pre + "_%s_fd" % s)]
        f["g1"] = [(d, pre + "_%s_fd" % s) for d, s in ((-0.2, "g1m"), (0.2, "g1p")) if have(pre + "_%s_fd" % s)]
        f["g2"] = [(d, pre + "_%s_fd" % s) for d, s in ((-0.2, "g2m"), (0.2, "g2p")) if have(pre + "_%s_fd" % s)]
        self.dz = {k: quad(self.Z0, v) for k, v in f.items() if v}
        self.et = pre + "_et_fd" if have(pre + "_et_fd") else None
        if self.et:
            self.z_et = zfd(self.et) - self.Z0
            # остаток составной модели при e = 0,05 в опорной точке
            self.r_et = self.z_et - self.dz_etch_phys(self.pb, np.array([0.05]))[0]

    def dz_etch_phys(self, p, e):
        """Подтрав через ёмкости: перемычка (дробно-линейная) + ввод (последовательная), массив e -> (n, nf)."""
        cj0 = CT.cj(p[3])
        c0 = CT.cf(p[2]) + CT.ch(p[2])
        es = np.unique(np.round(e, 4))
        tab = {}
        M0 = F.mobius_eval(self.M.coef, 1j * W * cj0 * 1e-12)
        for x in es:
            # относительные изменения ёмкостей по электростатике (у опорной точки; от радиуса почти не зависят:
            # -9,66 и -9,69 % при r_jr 1,815 и 1,866, -7,75 и -7,72 % при r_i 5,13 и 5,37 для подтрава 0,05)
            rj = cj_etch(self.pb[3], x) / cj_etch(self.pb[3], 0.0)
            rf = cf_etch(self.pb[2], x) / cf_etch(self.pb[2], 0.0)
            zj = F.mobius_eval(self.M.coef, 1j * W * cj0 * rj * 1e-12) - M0
            zf = 1.0 / (1j * W * c0 * rf * 1e-12) - 1.0 / (1j * W * c0 * 1e-12)
            tab[x] = zj + zf
        return np.array([tab[x] for x in np.round(e, 4)])

    def sample(self, Zn, p, n, se, seed=1, only=None):
        rng = np.random.default_rng(seed)
        Z = np.tile(Zn, (n, 1)).astype(complex)
        for k, fn in self.dz.items():
            d = rng.normal(0.0, SIG[k], n)
            if only is None or k in only:
                Z += fn(d)
        if self.et:
            e = rng.normal(0.0, se, n)
            if not self.two:                   # без поправки фотошаблона подтрав только уменьшает медь
                e = np.abs(e)
            if only is None or "etch" in only:
                if self.comp:
                    e4 = np.round(e / 0.0025) * 0.0025      # таблица электростатики по шагу 0,0025
                    Z += self.dz_etch_phys(p, e4) + np.outer(e / 0.05, self.r_et)
                else:
                    Z += np.outer(e / 0.05, self.z_et)
        return Z

    def stats(self, Zn, p, n=20000, se=0.0125, seed=1, only=None, trim=0.0):
        Z = self.sample(Zn, p, n, se, seed, only)
        k = F.kv(Z)
        k8, k3 = k[:, S8].max(axis=1), k[:, S3].max(axis=1)
        kw = np.maximum(k8, k3)
        out = dict(y14=float(np.mean(kw <= 1.4)), y15=float(np.mean(kw <= 1.5)), y16=float(np.mean(kw <= 1.6)),
                   y17=float(np.mean(kw <= 1.7)), b8=float(np.mean(k8 <= 1.5)), b3=float(np.mean(k3 <= 1.5)),
                   med=(float(np.median(k8)), float(np.median(k3))),
                   p90=float(np.percentile(kw, 90)), p95=(float(np.percentile(k8, 95)), float(np.percentile(k3, 95))))
        if trim > 0:
            # подрезка кольца перемычки на собранном изделии: только уменьшение C_j шагами 0,5 % до trim,
            # годно, если хоть при одном шаге K_стU <= 1,5 в обеих полосах (дробно-линейная модель по C_j)
            cj0 = CT.cj(p[3])
            M0 = F.mobius_eval(self.M.coef, 1j * W * cj0 * 1e-12)
            ok = kw <= 1.5
            for x in np.arange(0.005, trim + 1e-9, 0.005):
                dz = F.mobius_eval(self.M.coef, 1j * W * cj0 * (1 - x) * 1e-12) - M0
                kk = F.kv(Z[~ok] + dz)
                good = np.maximum(kk[:, S8].max(axis=1), kk[:, S3].max(axis=1)) <= 1.5
                idx = np.where(~ok)[0][good]
                ok[idx] = True
                if ok.all():
                    break
            out["trim"] = float(np.mean(ok))
        return out

    def znom(self, spec):
        if isinstance(spec, str):
            return zfd(spec), np.array(self.M.pts[spec], float)
        p = np.asarray(spec, float)
        return self.M.predict(p, self.base), p


def fmt(s):
    t = ("годных K<=1,4 %.1f %%, K<=1,5 %.1f %% (B8 %.1f, B3 %.1f), K<=1,6 %.1f %%, K<=1,7 %.1f %%; медиана %.2f/%.2f; "
         "90 %% хуже %.2f" % (100 * s["y14"], 100 * s["y15"], 100 * s["b8"], 100 * s["b3"], 100 * s["y16"],
                              100 * s["y17"], s["med"][0], s["med"][1], s["p90"]))
    if "trim" in s:
        t += "; после подрезки кольца K<=1,5 %.1f %%" % (100 * s["trim"])
    return t


if __name__ == "__main__":
    cmd, base, pre = sys.argv[1], sys.argv[2], sys.argv[3]
    args = [a for a in sys.argv[4:] if not a.startswith("--")]
    opts = {a.split("=")[0]: (a.split("=")[1] if "=" in a else True) for a in sys.argv[4:] if a.startswith("--")}
    se = float(opts.get("--se", 0.0125))
    n = int(opts.get("--n", 20000))
    T = Tol(base, pre, comp=bool(opts.get("--comp")), two=bool(opts.get("--two")))
    if cmd == "yield":
        for a in (args or [base]):
            spec = a if "," not in a else [float(x) for x in a.split(",")]
            Zn, p = T.znom(spec)
            print("%s: %s" % (a, fmt(T.stats(Zn, p, n, se, trim=float(opts.get("--trim", 0.0))))))
            if opts.get("--one"):
                for k in list(T.dz) + (["etch"] if T.et else []):
                    s = T.stats(Zn, p, n, se, only=[k])
                    print("    только %-6s K<=1,5 %.1f %%" % (k, 100 * s["y15"]))
    elif cmd == "opt":
        q = float(opts.get("--q", 90))
        tr = float(opts.get("--tr", 1.0))
        knom = float(opts.get("--knom", 9.0))
        nn = int(opts.get("--n", 3000))
        pb = T.pb

        def fun(x):
            if np.any(np.abs(x) > tr):
                return 1e3
            p = pb + x * O.STEP
            if O.rules_ok(p):
                return 50.0
            Zn = T.M.predict(p, base)
            Z = T.sample(Zn, p, nn, se, seed=7)
            k = F.kv(Z)
            kw = np.maximum(k[:, S8].max(axis=1), k[:, S3].max(axis=1))
            nom = O.objective(Zn)                        # номинал: K_стU <= knom и минимумы в полосах
            return float(np.percentile(kw, q)) + 0.3 * float(np.mean(kw > 1.5)) + 5.0 * max(0.0, nom - knom)
        best = None
        rng = np.random.default_rng(3)
        for s in range(int(opts.get("--starts", 6))):
            x0 = np.zeros(6) if s == 0 else rng.uniform(-0.5 * tr, 0.5 * tr, 6)
            r = minimize(fun, x0, method="Nelder-Mead", options=dict(xatol=2e-3, fatol=1e-4, maxiter=1500))
            print("  старт %d: %.4f" % (s, r.fun), flush=True)
            if best is None or r.fun < best.fun:
                best = r
        p = pb + best.x * O.STEP
        p = [round(float(v), 3) for v in p]
        Zn = T.M.predict(p, base)
        print("центр: p %s, номинал %.3f/%.3f, %s" % (p, *O.kparts(Zn), fmt(T.stats(Zn, np.array(p), 20000, se))))
