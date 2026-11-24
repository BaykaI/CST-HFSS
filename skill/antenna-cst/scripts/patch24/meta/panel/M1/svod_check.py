# -*- coding: utf-8 -*-
"""Сводящий: проверка партии вариантов перед постановкой в очередь (только чтение).
  svod_check.py партия.json        (формат очереди msq: [[тег, {параметры}], ...])
Для каждого варианта: полный словарь = PL.DEFAULT + BASE + MS_DEFAULT + params (как в mslib.run_ms),
check_geom (должно быть пусто), hole_clearance >= 2,3, Sm >= 53, tm из 0,8/1,0/1,5/2,0;
повтор: тег или совпадающие параметры МП уже есть в runs (metrics.json/error.txt), q3.json, optq.json, claims;
дубли внутри партии. Печать: число колец, крайняя точка меди, зазор до стоек."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib as M  # noqa: E402

ROOT = Path(r"C:\WORK\patch24\meta")
KEYS = ("Nm", "Nmy", "pm", "pmy", "am", "amy", "wm", "cm", "rot", "ccut", "cscale", "hcut", "tm", "gm", "Sm", "ms_side",
        "eps_m", "ms_shape")
TMS = (0.8, 1.0, 1.5, 2.0)


def full(P):
    d = dict(M.PL.DEFAULT)
    d.update(M.BASE)
    d.update(M.MS_DEFAULT)
    d.update(P)
    return d


def sig(P):
    """Подпись МП для поиска повторов: значащие параметры полного словаря (0 у amy/pmy = как am/pm)."""
    F = full(P)
    out = []
    for k in KEYS:
        v = F.get(k)
        if v is None:
            v = 0.0
        v = float(v)
        if k == "amy" and v == 0:
            v = float(F["am"])
        if k == "pmy" and v == 0:
            v = float(F["pm"])
        if k == "Nmy" and v == 0:
            v = float(F["Nm"])
        out.append(round(v, 3))
    return tuple(out)


def known():
    """Все посчитанные и стоящие в очередях варианты: {подпись: [где]} и множество тегов."""
    tags, sigs = {}, {}
    for d in (ROOT / "runs").iterdir():
        mf = d / "metrics.json"
        if mf.exists():
            try:
                P = json.load(open(mf, encoding="utf-8"))["params"]
                P = {k: P[k] for k in KEYS if k in P}
                sigs.setdefault(sig(P), []).append("runs/" + d.name)
            except Exception:
                pass
        if mf.exists() or (d / "error.txt").exists():
            tags[d.name] = "runs"
    for q in ("q3.json", "optq.json", "q_deferred.json"):
        p = ROOT / q
        if not p.exists():
            continue
        for t, P in json.load(open(p, encoding="utf-8")):
            tags.setdefault(t, q)
            sigs.setdefault(sig(P), []).append(q + ":" + t)
    for c in (ROOT / "claims").iterdir():
        tags.setdefault(c.name, "claims")
    return tags, sigs


def check(tag, P, tags, sigs, seen):
    F = full(P)
    err = M.check_geom(F)
    hc = M.hole_clearance(F)
    rp = M.ring_polys(F)
    pts = np.array([p for _, o, _, _ in rp for p in o]) if rp else np.zeros((1, 2))
    probs = []
    if err:
        probs.append("check_geom: " + err)
    if hc < 2.3:
        probs.append("до стоек %.2f < 2,3" % hc)
    if float(F["Sm"]) < 53:
        probs.append("Sm %.1f < 53" % F["Sm"])
    if float(F["tm"]) not in TMS:
        probs.append("tm %.3f не из 0,8/1,0/1,5/2,0" % F["tm"])
    if len(rp) == 0:
        probs.append("нет колец")
    if tag in tags:
        probs.append("тег уже есть (%s)" % tags[tag])
    s = sig(P)
    if s in sigs:
        probs.append("те же параметры уже есть: " + ", ".join(sigs[s]))
    if s in seen:
        probs.append("дубль внутри партии: " + seen[s])
    seen[s] = tag
    return dict(tag=tag, ok=not probs, problems=probs, check_geom=err, hole=hc, nrings=len(rp),
                rmax=float(np.abs(pts).max()), Sm=float(F["Sm"]), tm=float(F["tm"]), gm=float(F["gm"]))


if __name__ == "__main__":
    batch = json.load(open(sys.argv[1], encoding="utf-8"))
    tags, sigs = known()
    seen = {}
    res = []
    for tag, P in batch:
        r = check(tag, P, tags, sigs, seen)
        res.append(r)
        print("%-18s %s | check_geom '%s' | до стоек %.2f мм | колец %d | крайняя медь %.2f (край платы %.2f) | Sm %.0f tm %.1f gm %.1f%s" % (
            tag, "ГОДЕН" if r["ok"] else "НЕ ГОДЕН", r["check_geom"], r["hole"], r["nrings"], r["rmax"], r["Sm"] / 2 - 0.3,
            r["Sm"], r["tm"], r["gm"], "" if r["ok"] else " | " + "; ".join(r["problems"])))
    out = Path(sys.argv[1]).with_suffix(".check.json")
    json.dump(res, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("годных %d из %d -> %s" % (sum(r["ok"] for r in res), len(res), out))
