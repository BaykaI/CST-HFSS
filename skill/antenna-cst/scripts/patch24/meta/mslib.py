# -*- coding: utf-8 -*-
"""Метаповерхность из колец над изготовленным воздушным патчем 2,45 ГГц RHCP (патч НЕ меняется).

Патч: C:\\WORK\\patch24\\thick_fr4\\final_air.json (две платы FR4 1,5 на стойках 5 мм, 55 x 55, патч 40,1 со срезами 8,9,
питание с ёмкостным диском, центральная закоротка, SMA с кабелем 150 мм). Модель строит patchlib.build как есть.
Добавляется плата метаповерхности (FR4) размером Sm x Sm толщиной tm на высоте gm над верхней стороной патча
(воздух, стойки) с N x N кольцами шага pm: квадратные (ms_shape 0, внешняя сторона am, ширина wm) или круглые
(ms_shape 1, внешний диаметр am). Кольца на верхней стороне платы (ms_side +1) или на нижней, к патчу (-1).
Расчёт во временной области на видеокарте.

  run_ms(de, P, tag, mesh, ff_freqs) -> metrics (patchlib.metrics + широкополосные метрики wide)"""
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as PL  # noqa: E402

ROOT = Path(r"C:\WORK\patch24\meta")
BASE = json.load(open(r"C:\WORK\patch24\thick_fr4\final_air.json", encoding="utf-8"))
MS_DEFAULT = dict(ms=1, Nm=4, pm=14.0, am=12.0, wm=1.5, tm=1.5, gm=3.0, Sm=60.0, ms_shape=0, ms_side=1,
                  eps_m=4.5, tand_m=0.022, gpu=1,
                  amy=0.0, pmy=0.0, cm=0.0, rot=0.0, Nmy=0)   # 0 у amy/pmy = как am/pm; cm срез углов колец; rot поворот рисунка
FF_WIDE = [2.25, 2.30, 2.35, 2.40, 2.425, 2.45, 2.475, 2.50, 2.55, 2.60, 2.65]
PATCH_KEYS = set(BASE.keys())


def _dims(P):
    """Размеры кольца и шаг по местным осям x', y' (y' = x' повёрнутая на 90°); местные оси повёрнуты на rot."""
    am = float(P["am"])
    amy = float(P.get("amy") or am)
    pm = float(P["pm"])
    pmy = float(P.get("pmy") or pm)
    return am, amy, pm, pmy


def ring_polys(P):
    """Многоугольники колец (наружный, внутренний или None) в координатах x, y платы.
    Кольцо: прямоугольник am x amy по местным осям, углы (+x',-y') и (-x',+y') срезаны катетом cm
    (как у патча при hand = 1: при rot = 0 срез по той же диагонали, что у патча). Решётка Nm x Nm с шагами pm, pmy,
    весь рисунок повёрнут на rot градусов вокруг оси z."""
    N = int(P["Nm"])
    am, amy, pm, pmy = _dims(P)
    w, cm = float(P["wm"]), float(P.get("cm") or 0.0)
    th = np.radians(float(P.get("rot") or 0.0))
    c, s = np.cos(th), np.sin(th)

    def rect(a, b, ct):
        if ct <= 1e-3:
            return [(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2)]
        return [(-a / 2, -b / 2), (a / 2 - ct, -b / 2), (a / 2, -b / 2 + ct), (a / 2, b / 2),
                (-a / 2 + ct, b / 2), (-a / 2, b / 2 - ct)]
    def ring(sc):
        a, b, ct = am * sc, amy * sc, cm * sc
        o = rect(a, b, ct)
        i_ = rect(a - 2 * w, b - 2 * w, ct - w * (2 - np.sqrt(2))) if min(a, b) - 2 * w > 0.05 else None
        return o, i_
    # срез углов всей решётки (как у патча): ячейки у углов (+x',-y') и (-x',+y') с суммой отступов от угла < ccut
    # убираются (cscale = 0) или уменьшаются в cscale раз
    ccut, cscale = int(P.get("ccut") or 0), float(P.get("cscale") or 0.0)
    Ny = int(P.get("Nmy") or N)                       # число рядов по местной y' (0 = как Nm)
    res = []
    for i in range(N):
        for j in range(Ny):
            x0, y0 = (i - (N - 1) / 2) * pm, (j - (Ny - 1) / 2) * pmy
            sc = 1.0
            if ccut > 0 and ((N - 1 - i) + j < ccut or i + (Ny - 1 - j) < ccut):
                if cscale <= 0:
                    continue
                sc = cscale
            out, inn = ring(sc)

            def tr(poly):
                return [((x0 + u) * c - (y0 + v) * s, (x0 + u) * s + (y0 + v) * c) for u, v in poly]
            o_, i_ = tr(out), (tr(inn) if inn else None)
            if int(P.get("hcut") or 0) and _ring_near_holes(o_, i_):
                continue                      # кольцо мешает стойке крепления - убрать
            res.append(("R%d_%d" % (i, j), o_, i_, (x0 * c - y0 * s, x0 * s + y0 * c)))
    return res


def _ring_near_holes(o, i, holes=None, keep=None):
    keep = HOLE_KEEP if keep is None else keep
    for h in (holes or HOLES):
        if _pip(h, o) and not (i and _pip(h, i)):
            return True
        d = _dseg(h, i) if (i and _pip(h, i)) else _dseg(h, o)
        if d < keep:
            return True
    return False


def _extrude(name, poly, z0, dz, comp="ms"):
    s = ('With Extrude\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "Cu"\n.Mode "Pointlist"\n.Height "%g"\n'
         '.Twist "0"\n.Taper "0"\n.Origin "0", "0", "%g"\n.Uvector "1", "0", "0"\n.Vvector "0", "1", "0"\n'
         % (name, comp, dz, z0))
    s += '.Point "%.5f", "%.5f"\n' % poly[0]
    for x, y in poly[1:]:
        s += '.LineTo "%.5f", "%.5f"\n' % (x, y)
    return s + '.Create\nEnd With\n'


def low_params(P):
    """Нижняя плата двухслойной МП: словарь P["low"] поверх P (без вложенного low); None, если её нет.
    Ключи нижней платы те же (Nm, pm, am, wm, tm, gm, Sm, ccut, ...), gm отсчитывается от верха меди патча."""
    return sub_params(P, "low")


def sub_params(P, key):
    """Дополнительная плата key ("low" - нижняя, "top2" - третья, над основной): её словарь поверх P; None, если её нет."""
    lo = P.get(key)
    if not lo:
        return None
    Q = dict(P)
    Q.pop("low", None)
    Q.pop("top2", None)
    for k in ("amy", "pmy", "cm", "rot", "ccut", "cscale", "hcut", "Nmy", "ms_shape"):
        Q[k] = MS_DEFAULT.get(k, 0)
    Q.update(lo)
    return Q


def top2_params(P):
    """Третья плата (над основной), словарь P["top2"]; gm отсчитывается от верха меди патча."""
    return sub_params(P, "top2")


def ms_vba(P):
    """История CST: плата(ы) метаповерхности и кольца. Нижняя плата (P["low"]) строится тем же кодом в компоненте msl,
    третья плата (P["top2"]) в компоненте mst."""
    s = _board_vba(P, "ms", "MSB", "R", material=True)
    Q = low_params(P)
    if Q:
        s += _board_vba(Q, "msl", "MSL", "Q", material=False)
    T = top2_params(P)
    if T:
        s += _board_vba(T, "mst", "MST", "T", material=False)
    return s


def _board_vba(P, comp, bname, rpref, material=True):
    """Одна плата: z отсчитывается от земли (z = 0), патч сверху на z = h."""
    zb = P["h"] + P["tcu"] + P["gm"]               # низ платы метаповерхности
    zt = zb + P["tm"]                               # верх платы
    zr = zt if P["ms_side"] > 0 else zb - P["tcu"]  # нижняя плоскость меди колец
    s = ""
    if material:
        s += ('With Material\n.Reset\n.Name "FR4m"\n.Type "Normal"\n.Epsilon "%g"\n.Mue "1"\n.TanD "%g"\n.TanDFreq "2.45"\n'
              '.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.3","0.7","0.3"\n.Create\nEnd With\n' % (P["eps_m"], P["tand_m"]))
    s += ('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "FR4m"\n.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n'
          '.Zrange "%g", "%g"\n.Create\nEnd With\n' % (bname, comp, -P["Sm"] / 2, P["Sm"] / 2, -P["Sm"] / 2, P["Sm"] / 2, zb, zt))
    a, w = P["am"], P["wm"]
    for nm, outer, inner, (x, y) in ring_polys(P):
        nm = rpref + nm[1:]
        if int(P["ms_shape"]) == 1:
            s += ('With Cylinder\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "Cu"\n.OuterRadius "%g"\n'
                  '.InnerRadius "%g"\n.Axis "z"\n.Zrange "%g", "%g"\n.Xcenter "%g"\n.Ycenter "%g"\n.Segments "0"\n'
                  '.Create\nEnd With\n' % (nm, comp, a / 2, max(a / 2 - w, 0.0), zr, zr + P["tcu"], x, y))
        else:
            s += _extrude(nm, outer, zr, P["tcu"], comp)
            if inner:
                s += _extrude(nm + "_h", inner, zr - 0.01, P["tcu"] + 0.02, comp)
                s += 'Solid.Subtract "%s:%s", "%s:%s_h"\n' % (comp, nm, comp, nm)
    return s


HOLES = [(sx * 23.5, sy * 23.5) for sx in (-1, 1) for sy in (-1, 1)]   # стойки М2,5 платы патча (D2,7)
HOLE_KEEP = 2.3                                                           # медь колец не ближе 2,3 мм к оси стойки (нейлоновый винт М2,5)


def _pip(p, poly):
    x, y = p
    ins = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            ins = not ins
    return ins


def _dseg(p, poly):
    px, py = p
    best = 1e9
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / max(dx * dx + dy * dy, 1e-12)))
        best = min(best, np.hypot(px - x1 - t * dx, py - y1 - t * dy))
    return best


def hole_clearance(P, holes=None):
    """Наименьшее расстояние от осей стоек до меди колец, мм (0 - стойка попадает в медь); с нижней платой - по обеим."""
    Q, T = low_params(P), top2_params(P)
    if Q or T:
        P1 = dict(P)
        P1.pop("low", None)
        P1.pop("top2", None)
        return min([hole_clearance(P1, holes)] + [hole_clearance(B, holes) for B in (Q, T) if B])
    best = 1e9
    for h in (holes or HOLES):
        for _, o, i, _ in ring_polys(P):
            if _pip(h, o) and not (i and _pip(h, i)):
                return 0.0
            d = _dseg(h, o)
            if i and _pip(h, i):
                d = _dseg(h, i)
            best = min(best, d)
    return float(best)


def check_geom(P):
    """Пересечения и недопустимые сочетания; пустая строка - всё в порядке."""
    am, amy, pm, pmy = _dims(P)
    N, Ny = int(P["Nm"]), int(P.get("Nmy") or P["Nm"])
    if (N > 1 and am >= pm - 0.2) or (Ny > 1 and amy >= pmy - 0.2):
        return "кольца касаются (сторона >= шаг - 0,2)"
    pts = np.array([p for _, o, _, _ in ring_polys(P) for p in o])
    if np.abs(pts).max() > P["Sm"] / 2 - 0.3 + 1e-6:
        return "кольца не помещаются на плате (ближе 0,3 мм к краю)"
    if P["ms_side"] < 0 and P["gm"] < 0.2:
        return "кольца снизу платы требуют зазора gm >= 0,2"
    if P["wm"] <= 0.1:
        return "кольцо тоньше 0,1 мм"
    if float(P.get("cm") or 0) >= 0.5 * min(am, amy):
        return "срез угла кольца больше половины стороны"
    rp = ring_polys(P)
    for a in range(len(rp)):
        for b in range(a + 1, len(rp)):
            oa, ob = rp[a][1], rp[b][1]
            if (max(x for x, _ in oa) < min(x for x, _ in ob) - 0.3 or max(x for x, _ in ob) < min(x for x, _ in oa) - 0.3
                    or max(y for _, y in oa) < min(y for _, y in ob) - 0.3 or max(y for _, y in ob) < min(y for _, y in oa) - 0.3):
                continue
            if any(_pip(p, ob) for p in oa) or any(_pip(p, oa) for p in ob):
                return "кольца %s и %s перекрываются" % (rp[a][0], rp[b][0])
            dmin = min(min(_dseg(p, ob) for p in oa), min(_dseg(p, oa) for p in ob))
            if dmin < float(P.get("gap_min") or 0.3):
                return "зазор между кольцами %s и %s %.2f мм < 0,3" % (rp[a][0], rp[b][0], dmin)
    Q = low_params(P)
    if Q:
        e = check_geom(Q)
        if e:
            return "нижняя плата: " + e
        if Q["gm"] + Q["tm"] + P["tcu"] > P["gm"] - 1.0:
            return "нижняя плата не помещается под верхней (зазор между платами < 1 мм)"
    T = top2_params(P)
    if T:
        e = check_geom(T)
        if e:
            return "третья плата: " + e
        if P["gm"] + P["tm"] + P["tcu"] > T["gm"] - 1.0:
            return "третья плата не помещается над основной (зазор между платами < 1 мм)"
    return ""


def wide_metrics(f, s11, probes):
    """Полосы вокруг 2,45 ГГц: K_стU <= 1,4 и <= 2; эллиптичность (по зондам) >= 0,7 и >= 0,6 на оси и в конусе 45°."""
    g = np.abs(s11)
    k = (1 + g) / (1 - np.minimum(g, 0.999))

    def band(x, ok):
        i0 = int(np.argmin(np.abs(x - 2.45)))
        if not ok[i0]:
            return None
        lo = hi = i0
        while lo > 0 and ok[lo - 1]:
            lo -= 1
        while hi < len(x) - 1 and ok[hi + 1]:
            hi += 1
        return [float(x[lo]), float(x[hi])]
    out = dict(K14=band(f, k <= 1.4), K20=band(f, k <= 2.0))
    if probes:
        fp = None
        axis = cone = None
        for (th, ph), (x, r) in probes.items():
            if fp is None:
                fp = x
            rr = np.interp(fp, x, r)
            if abs(th) < 1e-6:
                axis = rr
            cone = rr if cone is None else np.minimum(cone, rr)
        if fp is not None:
            out["E07_axis"] = band(fp, axis >= 0.7) if axis is not None else None
            out["E07_cone"] = band(fp, cone >= 0.7)
            out["E06_cone"] = band(fp, cone >= 0.6)
            out["E_cone_at"] = {("%.3f" % q): float(np.interp(q, fp, cone)) for q in (2.40, 2.425, 2.45, 2.475, 2.50)}
            out["E_axis_at"] = {("%.3f" % q): float(np.interp(q, fp, axis)) for q in (2.40, 2.425, 2.45, 2.475, 2.50)}
    out["K_at"] = {("%.3f" % q): float(np.interp(q, f, k)) for q in (2.35, 2.40, 2.45, 2.50, 2.55)}
    # худшие значения внутри полос 2,40-2,50 и 2,35-2,55 (для целевой функции подбора)
    for nm, (b0, b1) in (("band", (2.40, 2.50)), ("band_w", (2.35, 2.55))):
        sel = (f >= b0 - 1e-9) & (f <= b1 + 1e-9)
        r = dict(Kmax=float(k[sel].max()))
        if probes and fp is not None:
            sp = (fp >= b0 - 1e-9) & (fp <= b1 + 1e-9)
            r["Eax_min"] = float(axis[sp].min()) if axis is not None else None
            r["Econe_min"] = float(cone[sp].min())
        out[nm] = r
    return out


def run_ms(de, P, tag, mesh=PL.MESH_COARSE, ff_freqs=FF_WIDE, log=print):
    if P.get("ff"):                                    # свои частоты дальнего поля (например, для перестроенной антенны)
        ff_freqs = [float(v) for v in P["ff"]]
    if P.get("mesh_fine"):                             # финальная проверка на мелкой сетке
        mesh = PL.MESH_FINE
    if P.get("mesh_xf"):                               # сверхмелкая сетка для проверки сходимости
        mesh = dict(nwl=50, nbox=50, ratio=40)
    full = dict(PL.DEFAULT)
    full.update(BASE)
    full.update(MS_DEFAULT)
    full.update(P)
    for k in PATCH_KEYS:                              # патч изготовлен: его параметры не меняются никогда
        full[k] = BASE[k]
    err = check_geom(full) if full["ms"] else ""
    if err:
        raise ValueError(err)
    d = ROOT / "runs" / tag
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    prj_path = d / (tag + ".cst")
    prj = de.new_mws()
    t0 = time.time()
    try:
        prj.save(str(prj_path), allow_overwrite=True)
        PL.build(prj, {k: v for k, v in full.items() if k in PL.DEFAULT or k in BASE}, mesh=mesh, probes=True, ff_freqs=ff_freqs)
        H = prj.model3d.add_to_history
        if full["ms"]:
            H("metasurface", ms_vba(full))
        if full.get("gpu"):
            H("gpu", 'With Solver\n.HardwareAcceleration "True"\n.MaximumNumberOfGPUs "1"\nEnd With')
        prj.save()
        st, dt = PL.solve(prj)
        prj.save()
        res = PL.read_1d(prj_path)
        pts, ng = PL.grid_points()
        ff = PL.export_ff(prj, d, freqs=ff_freqs, pts=pts)
        m = PL.metrics(res, ff, pts, ng)
        pc = PL.probe_curves(res)
        m["wide"] = wide_metrics(res["f"], res["s11"], pc)
        m["D_R_dbi"] = {k: float(v - 10 * np.log10(max(ff[float(k)].get("tot") or 1e-3, 1e-3))) for k, v in m["grhcp_bs_dbi"].items()}
        m.update(solver=st, t_min=dt / 60, t_total=(time.time() - t0) / 60, params=full, mesh=mesh, tag=tag)
        np.savez(d / "data.npz", f=res["f"], s11=res["s11"],
                 theta=np.array([t for t, _ in pts]), phi=np.array([p for _, p in pts]), ng=ng,
                 ff_freqs=np.array(list(ff.keys())),
                 Et=np.array([ff[k]["Et"] for k in ff]), Ep=np.array([ff[k]["Ep"] for k in ff]),
                 grz=np.array([ff[k]["grz"] for k in ff]), tot=np.array([ff[k].get("tot", np.nan) for k in ff]),
                 **{"probe_%g_%g_f" % k: v[0] for k, v in pc.items()},
                 **{"probe_%g_%g_r" % k: v[1] for k, v in pc.items()})
        (d / "metrics.json").write_text(json.dumps(m, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
        if full.get("cuts"):
            export_cuts(prj, d, ff_freqs)
        return m
    finally:
        try:
            prj.close()
        except Exception:
            pass


CUT_PHIS = (0, 45, 90, 135)


def export_cuts(prj, d, freqs):
    """Полные сечения ДН для пакета: runs/<тег>/cuts.npz.
    theta от -180 до 180 шаг 1 (theta < 0 - точка (|theta|, phi0 + 180)), phis = (0, 45, 90, 135),
    Et, Ep комплексные (nf, nphi, nt) в сферическом базисе своей точки, cal (nf,) = G_реализ(зенит) / |E(зенит)|^2."""
    pts = [(0, 0)]
    for p0 in CUT_PHIS:
        pts += [(t, p0) for t in range(0, 181)]
        pts += [(t, p0 + 180) for t in range(1, 181)]
    wd = Path(d) / "cuts"
    wd.mkdir(exist_ok=True)
    ff = PL.export_ff(prj, wd, freqs=freqs, pts=pts)
    th = np.arange(-180, 181)
    fl = list(ff.keys())
    Et = np.zeros((len(fl), len(CUT_PHIS), len(th)), complex)
    Ep = np.zeros_like(Et)
    cal = np.zeros(len(fl))
    idx = {p: i for i, p in enumerate(pts) if i > 0}
    for a, f in enumerate(fl):
        et, ep = np.asarray(ff[f]["Et"]), np.asarray(ff[f]["Ep"])
        e0 = abs(et[0]) ** 2 + abs(ep[0]) ** 2
        cal[a] = float(ff[f]["grz"]) / max(e0, 1e-30)
        for b, p0 in enumerate(CUT_PHIS):
            for c, t in enumerate(th):
                i = idx[(int(t), p0)] if t >= 0 else idx[(int(-t), p0 + 180)]
                Et[a, b, c], Ep[a, b, c] = et[i], ep[i]
    np.savez(Path(d) / "cuts.npz", freqs=np.array(fl, float), theta=th.astype(float), phis=np.array(CUT_PHIS, float),
             Et=Et, Ep=Ep, cal=cal)
    return Path(d) / "cuts.npz"


def line(m):
    w = m["wide"]
    fmt = lambda b: "-" if not b else "%.3f-%.3f (%d МГц)" % (b[0], b[1], round(1000 * (b[1] - b[0])))
    g = m["grhcp_bs_dbi"]
    return ("%s | K<=1,4 %s | КЭ>=0,7 конус %s, ось %s | КЭ>=0,6 конус %s | КЭ конус 2,40/2,45/2,50 %s | "
            "G_R 2,40/2,45/2,50 %s дБи | D_R(2,45) %.1f | %.1f мин" % (
                m["tag"], fmt(w.get("K14")), fmt(w.get("E07_cone")), fmt(w.get("E07_axis")), fmt(w.get("E06_cone")),
                "/".join("%.2f" % w["E_cone_at"][k] for k in ("2.400", "2.450", "2.500")) if "E_cone_at" in w else "-",
                "/".join("%.1f" % g[k] for k in ("2.400", "2.450", "2.500") if k in g),
                m["D_R_dbi"].get("2.450", float("nan")), m["t_total"]))
