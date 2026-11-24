# -*- coding: utf-8 -*-
"""Проверка очереди сводящего (только чтение; CST не запускает, runs/ q3.json mslib.py не меняет).
  check_queue.py queue.json [rejected.json ...] [view]
Для каждого варианта полный словарь = PL.DEFAULT + BASE + MS_DEFAULT + params, параметры патча возвращаются к BASE
(ровно как в mslib.run_ms). Проверки:
  mslib.check_geom; mslib.hole_clearance (медь до осей стоек +-23,5);
  свои: перекрытие колец и наименьший зазор между кольцами с учётом cscale (check_geom его при cscale > 1 не видит),
  медь до края платы, ширина полоски и окна кольца, плата закрывает стойки (Sm/2 - 23,5 >= 3 мм),
  совпадение с посчитанными (ключ параметров МП, как в msopt_q.mskey) и с тегами/параметрами q3.json и optq.json.
С ключом view рисует раскладку ms_view.py в view/<тег>.png."""
import itertools
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib  # noqa: E402

HERE = Path(__file__).resolve().parent
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
MSKEYS = ("ms", "Nm", "pm", "pmy", "am", "amy", "wm", "cm", "rot", "ccut", "cscale", "tm", "gm", "Sm", "ms_shape",
          "ms_side", "eps_m", "tand_m")


def full_params(P):
    f = dict(mslib.PL.DEFAULT)
    f.update(mslib.BASE)
    f.update(mslib.MS_DEFAULT)
    f.update(P)
    for k in mslib.PATCH_KEYS:
        f[k] = mslib.BASE[k]
    return f


def mskey(F):
    return tuple(round(float(F.get(k) or 0.0), 3) for k in MSKEYS)


def seg_d(p, a, b):
    p, a, b = np.asarray(p, float), np.asarray(a, float), np.asarray(b, float)
    ab = b - a
    t = np.clip(np.dot(p - a, ab) / max(np.dot(ab, ab), 1e-12), 0, 1)
    return float(np.linalg.norm(p - (a + t * ab)))


def poly_d(A, B):
    """Наименьшее расстояние между контурами двух многоугольников."""
    best = 1e9
    for P, Q in ((A, B), (B, A)):
        for p in P:
            for a, b in zip(Q, Q[1:] + Q[:1]):
                best = min(best, seg_d(p, a, b))
    return best


def existing():
    idx = {}
    for mf in (mslib.ROOT / "runs").glob("*/metrics.json"):
        try:
            p = json.load(open(mf, encoding="utf-8"))["params"]
            idx.setdefault(mskey(p), mf.parent.name)
        except Exception:
            pass
    return idx


def queued():
    out = {}
    for nm in ("q3.json", "optq.json"):
        f = mslib.ROOT / nm
        if f.exists():
            for tag, P in json.load(open(f, encoding="utf-8")):
                out[tag] = (nm, mskey(full_params(P)))
    return out


def check(tag, P, ex, qd):
    F = full_params(P)
    rings = mslib.ring_polys(F)
    err = mslib.check_geom(F)
    hc = mslib.hole_clearance(F) if rings else 99.0
    outs = [o for _, o, _, _ in rings]
    ovl = any(mslib._pip(q, o2) for o1, o2 in itertools.permutations(outs, 2) for q in o1)
    gmin = min((poly_d(a, b) for a, b in itertools.combinations(outs, 2)), default=99.0)
    ext = max((np.abs(np.array(o)).max() for o in outs), default=0.0)
    edge = F["Sm"] / 2 - ext
    win = min((min(np.ptp(np.array(i)[:, 0]), np.ptp(np.array(i)[:, 1])) for _, _, i, _ in rings if i), default=0.0)
    sizes = sorted(set(round(float(np.ptp(np.array(o)[:, 0])), 2) for o in outs))
    notes = []
    if err:
        notes.append("check_geom: " + err)
    if ovl:
        notes.append("КОЛЬЦА ПЕРЕКРЫВАЮТСЯ")
    if gmin < 0.3:
        notes.append("зазор между кольцами %.2f < 0,3" % gmin)
    if edge < 0.3:
        notes.append("медь у края %.2f < 0,3" % edge)
    if F["wm"] < 0.3:
        notes.append("полоска %.2f < 0,3" % F["wm"])
    if F["Sm"] / 2 - 23.5 < 3.0:
        notes.append("плата не закрывает стойки с запасом 3 мм")
    thr = float(getattr(mslib, "HOLE_KEEP", 2.2))
    if hc < thr:
        notes.append("медь у стойки %.2f < HOLE_KEEP %.1f (для разведки допустимо, для изделия нет)" % (hc, thr))
    if F["gm"] < 1.0:
        notes.append("gm < 1")
    k = mskey(F)
    if k in ex:
        notes.append("УЖЕ ПОСЧИТАН как %s" % ex[k])
    for t, (nm, kk) in qd.items():
        if t == tag:
            notes.append("тег уже стоит в %s" % nm)
        elif kk == k:
            notes.append("те же параметры стоят в %s под тегом %s" % (nm, t))
    hm = F["h"] + F["tcu"] + F["gm"]
    print("%-18s колец %2d | размеры %s | зазор мин %.2f | медь-край %.2f | окно мин %.1f | медь-стойка %.2f | "
          "низ платы МП %.1f мм над землёй, верх %.1f | %s" % (
              tag, len(rings), "/".join("%g" % s for s in sizes), gmin, edge, win, hc, hm, hm + F["tm"],
              "; ".join(notes) if notes else "ok"))
    return F, notes


def main():
    args = [a for a in sys.argv[1:] if a != "view"]
    draw = "view" in sys.argv[1:]
    ex, qd = existing(), queued()
    seen = {}
    for fn in args:
        print("=" * 30, fn)
        for tag, P in json.load(open(HERE / fn if not Path(fn).is_absolute() else fn, encoding="utf-8")):
            F, notes = check(tag, P, ex, qd)
            k = mskey(F)
            if k in seen:
                print("   повтор параметров внутри списков:", seen[k])
            seen[k] = tag
            if draw:
                lab = "%s: %dx%d шаг %g, кольцо %g%s, w %g, t %g, gm %g, Sm %g%s%s%s" % (
                    tag, P["Nm"], P["Nm"], P["pm"], P["am"],
                    (" x %g" % P["amy"]) if P.get("amy") else "", P["wm"], P["tm"], P["gm"], P["Sm"],
                    (", ccut %d" % P["ccut"]) if P.get("ccut") else "",
                    (", cscale %g" % P["cscale"]) if P.get("cscale") else "",
                    (", rot %g" % P["rot"]) if P.get("rot") else "")
                (HERE / "view").mkdir(exist_ok=True)
                r = subprocess.run([PY, str(mslib.ROOT / "ms_view.py"), json.dumps(P), str(HERE / "view" / (tag + ".png")), lab],
                                   capture_output=True, text=True, encoding="utf-8")
                print("   ms_view:", (r.stdout or "").strip(), (r.stderr or "").strip()[-200:])


if __name__ == "__main__":
    main()
