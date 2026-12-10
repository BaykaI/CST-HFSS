# -*- coding: utf-8 -*-
"""Перенастройка меди под покупные стойки (серия FS_): линейная модель входного импеданса по расчётам FD.

Z(f, p) = Z_опоры(f) + сумма_k J_k(f) * (p_k - p_опоры_k), p = [p8, r_d, r_i, r_jr, rp3] (g2 не меняется).
Z = 50 (1 + S11) / (1 - S11) из комплексного S11 в fdcheck\\<тег>_fd\\res.npz (1201 точка 0,8...2,0 ГГц).
Производные J_k по одному параметру от базы FS_n0 (полиамид обычной влажности eps 3,4, tgd 0,03):
J_k = (Z(база + шаг_k) - Z(база)) / шаг_k. После каждого кандидата модель уточняется обновлением Бройдена
в нормированных координатах u_k = (p_k - p0_k) / шаг_k: J <- J + (dZ_изм - J du) du^T / (du^T du), так что модель
проходит через все точки на пути (опора не важна: Z_опоры + J (p - p_опоры) одинаково для обеих точек шага).
Влажность полиамида: отклонения dZ_сух = Z(FS_gsd) - Z(FS_n0) и dZ_влаж = Z(FS_gsw) - Z(FS_n0) при размерах
финалиста (сухой eps 3,0 / 0,015 и влажный eps 4,0 / 0,06), они прибавляются к модели как есть.

Цель подбора (минимум): наибольший K_стU в B8 и B3 по трём состояниям полиамида (сухой, обычный, влажный) +
штраф за минимумы K_стU номинала вне полос (0,03 + 0,5 * выход / ширина полосы за каждый, 0,1 за полосу без
минимума внутри) + 0,25 * превышение номиналом 1,35 + 0,002 * |du|^2 (меньше шаг - точнее линейность).
Ограничения: f1gen.rules, (r_d - 1,28 - p8) * корень(2) >= 4,93 (стойка диска и штырь шляпы), край штыря шляпы
не ближе 1,5 к кромке диска, стойка диска не ближе 4 мм к кромке диска; доверительная область |du_k| <= tr.

  python -B fs_lin.py jac                         производные по базе (таблица), сверка шагов с вариантами
  python -B fs_lin.py opt [--tr 1.5] [--cands A,B] модель (база + кандидаты A, B по Бройдену), подбор
  python -B fs_lin.py cmp ТЕГ [--cands A,B]        сравнение FD кандидата с моделью до его учёта
  python -B fs_lin.py pred P8,RD,RI,RJ,RP3 [--cands A,B]  K_стU по модели для заданных размеров
"""
import copy
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\cube_ant")
FD = ROOT / "fdcheck"
OUT = ROOT / "fdretune"
sys.path.insert(0, str(OUT))
for _p in (ROOT, ROOT / "panel" / "F1", ROOT / "panel" / "S1"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
BANDS = {"B8": (0.880, 0.960), "B3": (1.710, 1.880)}
NAMES = ["p8", "r_d", "r_i", "r_jr", "rp3"]
G2 = 5.052
BASE = "FS_n0"
SENS = [("FS_n0_p8", 0), ("FS_n0_rd", 1), ("FS_n0_ri", 2), ("FS_n0_rj", 3), ("FS_n0_rp", 4)]
DRY, WET = "FS_gsd", "FS_gsw"
Q = math.sqrt(2.0)
PRED_F = OUT / "fs_lin_pred.json"


def fmt(v, nd=3):
    return ("%.*f" % (nd, float(v))).replace(".", ",")


def p_of(tag):
    V = json.load(open(OUT / "fs_vars.json", encoding="utf-8"))
    p = V[tag].get("p")
    if p is None:
        F = json.load(open(OUT / "fz_vars.json", encoding="utf-8"))
        p = F[V[tag]["base"]]["p"]
    return np.array([float(x) for x in p[:5]])


def load(tag):
    d = np.load(FD / (tag + "_fd") / "res.npz")
    f, s = d["f"], d["s11"]
    return f, 50.0 * (1 + s) / (1 - s)


def kvs(Z):
    g = np.abs((Z - 50.0) / (Z + 50.0))
    return (1 + g) / (1 - np.minimum(g, 0.99999))


def band_eval(f, K, a, c, win=0.12):
    """Как fdcheck.metrics: наибольший K в полосе вместе с краями и местные минимумы в окне полосы +-120 МГц (K < 2)."""
    sel = (f >= a - 1e-9) & (f <= c + 1e-9)
    ke = np.interp([a, c], f, K)
    kmax = max(float(K[sel].max()), float(ke.max()))
    w = np.where((f > a - win) & (f < c + win))[0]
    mins = [(float(f[i]), float(K[i])) for i in w[1:-1] if K[i] < K[i - 1] and K[i] <= K[i + 1] and K[i] < 2.0]
    return kmax, [float(x) for x in ke], mins


def evalZ(f, Z):
    K = kvs(Z)
    out = {}
    for b, (a, c) in BANDS.items():
        kmax, ke, mins = band_eval(f, K, a, c)
        out[b] = dict(kmax=kmax, kedge=ke, mins=mins)
    return out


def pen_min(ev):
    pen = 0.0
    for b, (a, c) in BANDS.items():
        mins = ev[b]["mins"]
        inside = [m for m in mins if a - 1e-9 <= m[0] <= c + 1e-9]
        for fm, km in mins:
            if fm < a - 1e-9 or fm > c + 1e-9:
                pen += 0.03 + 0.5 * max(a - fm, fm - c) / (c - a)
        if not inside:
            pen += 0.1
    return pen


# правило стойки диска и штыря шляпы: описанный радиус 3,175 + радиус штыря шляпы + 1 мм под галтель; 4,93 для штырей
# диаметром 1,5; для штырей диаметром 2 (исполнение под колпаком, c24/retune.py) 5,23 = 3,175 + 1,05 + 1
RULE_CP = 5.03   # 3,175 + отверстие ⌀1,7/2 + 1: gen_drw меряет от отверстия (⌀ штыря + 0,2), не от штыря
R_PIN_HAT = 0.75


def geo_bad(p):
    """Нарушения правил для p (5 размеров + g2): f1gen.rules и правила стоек (как fs.fs_rules)."""
    import f1gen
    p8, r_d = p[0], p[1]
    bad = list(f1gen.rules(list(p[:5]) + [G2]))
    c = r_d + 2.0 - 3.28
    if (c - p8) * Q < RULE_CP - 1e-9:
        bad.append("стойка диска и штырь шляпы: %.4f < %.2f" % ((c - p8) * Q, RULE_CP))
    if abs(p8 * Q - r_d) - R_PIN_HAT < 1.5 - 1e-9:
        bad.append("штырь шляпы у кромки диска")
    # шестигранник стойки диска (s 5,5): ближайшая к центру точка не ближе r_d + 4
    R = 5.5 / math.sqrt(3.0)
    hx = [(c + R * math.cos(math.pi * k / 3), c + R * math.sin(math.pi * k / 3)) for k in range(6)]
    dmin = min(_seg0(hx[i], hx[(i + 1) % 6]) for i in range(6))
    if dmin - r_d < 4.0 - 1e-9:
        bad.append("стойка диска ближе 4 мм к кромке диска")
    if c + R > r_d + 2.0 + 1e-9:
        bad.append("стойка диска за краем платы")
    return bad


def _seg0(a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    u = max(0.0, min(1.0, -(ax * dx + ay * dy) / (dx * dx + dy * dy)))
    return math.hypot(ax + u * dx, ay + u * dy)


class Model:
    def __init__(self, cands=()):
        self.f, self.Z0 = load(BASE)
        self.p0 = p_of(BASE)
        self.steps = np.zeros(5)
        J = np.zeros((5, len(self.f)), complex)
        self.sens = []
        for tag, k in SENS:
            f, Z = load(tag)
            if np.max(np.abs(f - self.f)) > 1e-9:
                raise ValueError("сетка частот %s не та" % tag)
            dp = p_of(tag) - self.p0
            nz = [i for i in range(5) if abs(dp[i]) > 1e-9]
            if nz != [k]:
                raise ValueError("%s меняет не один параметр %s: %s" % (tag, NAMES[k], dp))
            self.steps[k] = dp[k]
            J[k] = (Z - self.Z0) / dp[k]
            self.sens.append((tag, k, dp[k]))
        self.J = J                                  # в мм: dZ/dp
        f, Zd = load(DRY)
        f, Zw = load(WET)
        self.dZ = {"сухой": Zd - self.Z0, "обычный": 0.0 * self.Z0, "влажный": Zw - self.Z0}
        self.pref, self.Zref = self.p0.copy(), self.Z0.copy()
        self.hist = []
        for t in cands:
            self.update(t)

    def predict(self, p):
        return self.Zref + np.tensordot(np.asarray(p) - self.pref, self.J, axes=(0, 0))

    def update(self, tag):
        """Обновление Бройдена по расчёту FD кандидата tag (в координатах u = dp / шаг)."""
        p = p_of(tag)
        f, Z = load(tag)
        du = (p - self.pref) / np.abs(self.steps)
        Ju = self.J * np.abs(self.steps)[:, None]
        r = (Z - self.Zref) - np.tensordot(du, Ju, axes=(0, 0))
        Ju = Ju + np.outer(du, r) / float(du @ du)
        self.J = Ju / np.abs(self.steps)[:, None]
        self.hist.append(dict(tag=tag, p=p.tolist(), resid_rms=float(np.sqrt(np.mean(np.abs(r[self.mask()]) ** 2)))))
        self.pref, self.Zref = p, Z

    def mask(self):
        m = np.zeros(len(self.f), bool)
        for a, c in BANDS.values():
            m |= (self.f >= a - 1e-9) & (self.f <= c + 1e-9)
        return m

    def states(self, p):
        Zn = self.predict(p)
        return {s: Zn + d for s, d in self.dZ.items()}

    def evaluate(self, p):
        return {s: evalZ(self.f, Z) for s, Z in self.states(p).items()}


def objective(m, p):
    """Цель подбора для размеров p (5 чисел, мм); x_ref и доверительная область учитываются в optimize."""
    gb = geo_bad(p)
    if gb:
        return 20.0 + len(gb)
    ev = m.evaluate(p)
    worst = max(ev[s][b]["kmax"] for s in ev for b in BANDS)
    nom = max(ev["обычный"][b]["kmax"] for b in BANDS)
    du = (p - m.pref) / np.abs(m.steps)
    return worst + pen_min(ev["обычный"]) + 0.25 * max(0.0, nom - 1.35) + 0.002 * float(du @ du)


def optimize(m, tr=1.5, seed=1):
    """Поиск в доверительной области |u - u_опоры| <= tr (u = (p - p0) / |шаг|): дифференциальная эволюция, затем
    Нелдер-Мид; итог округляется до 0,001 мм."""
    from scipy.optimize import differential_evolution, minimize
    sc = np.abs(m.steps)
    x_ref = (m.pref - m.p0) / sc
    lo, hi = x_ref - tr, x_ref + tr

    def fun(x):
        out = float(np.sum(np.maximum(0.0, np.abs(x - x_ref) - tr)))
        if out > 1e-9:
            return 50.0 + out
        return objective(m, m.p0 + x * sc)
    best = None
    for sd in (seed, seed + 1, seed + 2):
        r = differential_evolution(fun, list(zip(lo, hi)), seed=sd, popsize=40, maxiter=400, tol=1e-8,
                                   polish=False, init="sobol")
        r2 = minimize(fun, r.x, method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-7, maxiter=4000))
        x = r2.x if r2.fun <= r.fun else r.x
        val = min(r2.fun, r.fun)
        if best is None or val < best[1]:
            best = (x, val)
    x = best[0]
    p = round_ok(m.p0 + x * sc)
    return p, objective(m, p)


def round_ok(p):
    """Округление до 0,001 мм с сохранением правил: если после округления ограничение стойки диска и штыря шляпы
    нарушено (оно обычно активно), p8 уменьшается на 0,001, пока правила не выполнятся."""
    p = np.round(np.asarray(p, float), 3)
    for _ in range(20):
        if not geo_bad(p):
            return p
        p[0] = round(p[0] - 0.001, 3)
    raise ValueError("округление не удалось: %s" % geo_bad(p))


def report(m, p, title=""):
    ev = m.evaluate(p)
    s = ["%s p = [%s] (g2 %s), нарушения правил: %s" % (title, ", ".join(fmt(v, 3) for v in p), fmt(G2, 3),
                                                       "; ".join(geo_bad(p)) or "нет")]
    for st in ("сухой", "обычный", "влажный"):
        e = ev[st]
        s.append("  %-8s B8 %s (края %s / %s, мин %s), B3 %s (края %s / %s, мин %s)" % (
            st, fmt(e["B8"]["kmax"]), fmt(e["B8"]["kedge"][0]), fmt(e["B8"]["kedge"][1]),
            ", ".join("%d %s" % (round(a * 1000), fmt(b)) for a, b in e["B8"]["mins"]) or "нет",
            fmt(e["B3"]["kmax"]), fmt(e["B3"]["kedge"][0]), fmt(e["B3"]["kedge"][1]),
            ", ".join("%d %s" % (round(a * 1000), fmt(b)) for a, b in e["B3"]["mins"]) or "нет"))
    s.append("  штраф минимумов номинала %s" % fmt(pen_min(ev["обычный"])))
    return "\n".join(s), ev


def jac_table(m):
    fr = [0.86, 0.88, 0.90, 0.92, 0.94, 0.96, 0.99, 1.69, 1.71, 1.75, 1.795, 1.84, 1.88, 1.90]
    idx = [int(np.argmin(np.abs(m.f - x))) for x in fr]
    s = ["Z базы FS_n0 и приращения Z за шаг (Ом), частоты МГц: " + " ".join("%d" % round(x * 1000) for x in fr)]
    s.append("%-22s" % "база FS_n0" + " ".join("%5.1f%+5.1fj" % (m.Z0[i].real, m.Z0[i].imag) for i in idx))
    for tag, k, st in m.sens:
        d = m.J[k] * st
        s.append("%-22s" % ("%s %+.3g" % (NAMES[k], st)) + " ".join("%+5.1f%+5.1fj" % (d[i].real, d[i].imag)
                                                                     for i in idx))
    for st in ("сухой", "влажный"):
        d = m.dZ[st]
        s.append("%-22s" % ("полиамид " + st) + " ".join("%+5.1f%+5.1fj" % (d[i].real, d[i].imag) for i in idx))
    mk = m.mask()
    s.append("среднеквадратичное |dZ| в полосах за шаг, Ом: " + ", ".join(
        "%s %s" % (NAMES[k], fmt(np.sqrt(np.mean(np.abs(m.J[k][mk] * st) ** 2)), 2)) for tag, k, st in m.sens))
    return "\n".join(s)


def save_pred(tag, p, ev, cands, note=""):
    D = json.load(open(PRED_F, encoding="utf-8")) if PRED_F.exists() else {}
    D[tag] = dict(p=[float(x) for x in p], cands=list(cands), note=note,
                  pred={st: {b: dict(kmax=e[b]["kmax"], kedge=e[b]["kedge"], mins=e[b]["mins"]) for b in BANDS}
                        for st, e in ev.items()})
    PRED_F.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")


def cmp(tag, cands):
    """FD кандидата против модели (без него): K_стU, минимумы, |dZ| в полосах."""
    m = Model(cands)
    p = p_of(tag)
    f, Z = load(tag)
    Zp = m.predict(p)
    ep, ef = evalZ(f, Zp), evalZ(f, Z)
    mk = m.mask()
    s = ["%s: модель по %s против FD" % (tag, "базе и производным" + (" + " + ", ".join(cands) if cands else ""))]
    for b in BANDS:
        s.append("  %s K_стU модель %s, FD %s; минимумы модель %s, FD %s" % (
            b, fmt(ep[b]["kmax"]), fmt(ef[b]["kmax"]),
            ", ".join("%d %s" % (round(a * 1000), fmt(c)) for a, c in ep[b]["mins"]),
            ", ".join("%d %s" % (round(a * 1000), fmt(c)) for a, c in ef[b]["mins"])))
    for b, (a, c) in BANDS.items():
        sel = (f >= a) & (f <= c)
        s.append("  %s: |Z_FD - Z_модели| среднеквадратично %s Ом, наибольшее %s Ом; |Z_FD - Z_опоры| %s Ом" % (
            b, fmt(np.sqrt(np.mean(np.abs(Z[sel] - Zp[sel]) ** 2)), 2), fmt(np.max(np.abs(Z[sel] - Zp[sel])), 2),
            fmt(np.sqrt(np.mean(np.abs(Z[sel] - m.Zref[sel]) ** 2)), 2)))
    return "\n".join(s), ep, ef


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    opts = dict(a.split("=", 1) if "=" in a else (a, "1") for a in sys.argv[2:] if a.startswith("--"))
    args = [a for a in sys.argv[2:] if not a.startswith("--")]
    cands = [x for x in opts.get("--cands", "").split(",") if x]
    if cmd == "jac":
        m = Model()
        print(jac_table(m))
        print(report(m, m.p0, "база по модели (должна совпасть с FD):")[0])
    elif cmd == "opt":
        m = Model(cands)
        tr = float(opts.get("--tr", "1.5"))
        for h in m.hist:
            print("Бройден по %s: невязка линейной модели до учёта %s Ом (среднеквадратично в полосах)" % (
                h["tag"], fmt(h["resid_rms"], 2)))
        p, val = optimize(m, tr=tr)
        txt, ev = report(m, p, "подбор (доверительная область %s шага, цель %s):" % (fmt(tr, 2), fmt(val, 4)))
        print(txt)
        print("  шаг от базы в шагах чувствительности: %s; от опоры модели: %s" % (
            ", ".join("%s %+.2f" % (n, v) for n, v in zip(NAMES, (p - m.p0) / m.steps)),
            ", ".join("%s %+.2f" % (n, v) for n, v in zip(NAMES, (p - m.pref) / np.abs(m.steps)))))
        if opts.get("--save"):
            save_pred(opts["--save"], p, ev, cands, "подбор, доверительная область %s" % tr)
            print("предсказание записано для", opts["--save"])
    elif cmd == "pred":
        m = Model(cands)
        p = np.array([float(x) for x in args[0].split(",")])
        txt, ev = report(m, p, "по модели:")
        print(txt)
        if opts.get("--save"):
            save_pred(opts["--save"], p, ev, cands, "задано вручную")
    elif cmd == "cmp":
        print(cmp(args[0], cands)[0])
    else:
        print(__doc__)
