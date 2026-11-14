# -*- coding: utf-8 -*-
"""Единое правило ширины широкого луча по нормали: лучшее допустимое из всех способов — законы (перебор коэффициентов),
подбор фаз всех излучателей только по нормали и подбор на сектор Θ = 0. Возвращает (W, способ, фазы)."""
import json
import os

IT = os.path.join(r"C:\WORK\reshetca7", "итог")
LAB = {"квадр. r²": "квадратичное", "квадратичная": "квадратичное", "полином r²+r⁴": "полином r²+r⁴",
       "раздельный x²/y²": "раздельное", "раздельная x²/y²": "раздельное", "r² + x²y²": "сумма r² и x²y²",
       "конус r": "коническое", "пирамида |x|+|y|": "пирамидальное", "подбор фаз": "подбор фаз"}
ORDER = ["квадратичное", "раздельное", "полином r²+r⁴", "сумма r² и x²y²", "коническое", "пирамидальное", "подбор фаз"]


def cands(pp):
    out = []
    a = json.load(open(os.path.join(IT, "wphase_%s_anal.json" % pp), encoding="utf-8"))
    out += [(v["W"], LAB[k], v["ph"]) for k, v in a["fam"].items() if v["ok"]]
    f = os.path.join(IT, "wphase_%s_freem_s2.json" % pp)
    if os.path.exists(f):
        b = json.load(open(f, encoding="utf-8"))["best"]
        if b["ok"]:
            out.append((b["W"], "подбор фаз", b["ph"]))
    f = os.path.join(IT, "wscan_%s.json" % pp)
    if os.path.exists(f):
        w = json.load(open(f, encoding="utf-8")).get("0", {})
        out += [(v["W"], LAB[k], v["ph"]) for k, v in w.items() if v and v["ok"]]
    return out


def best(pp, only=None):
    c = [t for t in cands(pp) if only is None or t[1] == only]
    if not c:
        return (0.0, "—", None)
    wmax = max(t[0] for t in c)
    return min((t for t in c if t[0] > wmax - 0.05), key=lambda t: ORDER.index(t[1]))
