# -*- coding: utf-8 -*-
"""Последовательный расчёт вариантов антенны на метаповерхности (mant.py), FD сетка fd.
python batch.py <файл.json со списком {"tag": ..., параметры}> [база.json]
База по умолчанию - параметры runs/sl_fin. Журнал logs_batch.txt (по строке на вариант)."""
import json
import sys
import time

import numpy as np

import mant
import vklib

ROOT = mant.ROOT
B1, B2 = (2.30, 2.65), (2.38, 2.52)     # полоса КСВН<=2 и полоса КСВН<=1,5 (Wi-Fi 2,4 с запасом)


def metrics(o):
    f = np.array(o["f"])
    s = np.array(o["s11_re"]) + 1j * np.array(o["s11_im"])
    v = (1 + abs(s)) / (1 - abs(s))
    r = {}
    for nm, (a, b) in (("v1", B1), ("v2", B2)):
        m = (f >= a) & (f <= b)
        r[nm] = float(v[m].max())

    def band(lim):
        m = v <= lim
        i0 = int(np.argmin(np.abs(f - 2.45)))
        if not m[i0]:
            return 0.0, 0.0
        a = b = i0
        while a > 0 and m[a - 1]:
            a -= 1
        while b < len(f) - 1 and m[b + 1]:
            b += 1
        return float(f[a]), float(f[b])
    r["b2"] = band(2.0)
    r["b15"] = band(1.5)
    mins = [i for i in range(1, len(f) - 1) if v[i] < v[i - 1] and v[i] <= v[i + 1] and v[i] < 3]
    r["mins"] = ["%.3f/%.2f" % (f[i], v[i]) for i in mins]
    r["cost"] = max(r["v1"] / 2.0, r["v2"] / 1.5) + 0.2 * (r["v1"] / 2.0 + r["v2"] / 1.5)
    return r


def ellip(o):
    """Коэффициент эллиптичности на оси (θ = 0) по частотам: E_R = (Eθ + jEφ)/√2, E_L = (Eθ - jEφ)/√2
    (θ = 0, φ = 0: θ̂ = x̂, φ̂ = ŷ); знак: R - правая при exp(+jωt) (проверить по CST). [(f, 'R'|'L', k)]"""
    pts = np.array(o["pts"], float)
    i0 = int(np.where((pts[:, 0] == 0) & (pts[:, 1] == 0))[0][0])
    out = []
    for fk in sorted(o["ff"], key=float):
        d = o["ff"][fk]
        Et = d["Et_re"][i0] + 1j * d["Et_im"][i0]
        Ep = d["Ep_re"][i0] + 1j * d["Ep_im"][i0]
        R, L = abs(Et + 1j * Ep), abs(Et - 1j * Ep)
        out.append((float(fk), "R" if R >= L else "L", abs(R - L) / (R + L)))
    return out


def ellip_cone(o, cone=30, sense="R"):
    """Наихудший коэффициент эллиптичности (со знаком: + нужное направление) в конусе θ <= cone по всем φ, по частотам."""
    pts = np.array(o["pts"], float)
    m = pts[:, 0] <= cone
    out = []
    for fk in sorted(o["ff"], key=float):
        d = o["ff"][fk]
        Et = np.array(d["Et_re"])[m] + 1j * np.array(d["Et_im"])[m]
        Ep = np.array(d["Ep_re"])[m] + 1j * np.array(d["Ep_im"])[m]
        R, L = abs(Et + 1j * Ep), abs(Et - 1j * Ep)
        k = (R - L) / (R + L + 1e-30)
        out.append(float((k if sense == "R" else -k).min()))
    return out


def line(tag, P, keys, r, t):
    fmt = ("%s %s %s | КСВН макс " + ("%.2f-%.2f" % B1) + ": %.2f, " + ("%.2f-%.2f" % B2) +
           ": %.2f | <=2 %.3f-%.3f (%.0f МГц) | <=1,5 %.3f-%.3f (%.0f МГц) | мин %s | цель %.3f | %.1f мин")
    return (fmt % (
                time.strftime("%H:%M"), tag, " ".join("%s=%s" % (k, P[k]) for k in keys), r["v1"], r["v2"],
                r["b2"][0], r["b2"][1], 1e3 * (r["b2"][1] - r["b2"][0]), r["b15"][0], r["b15"][1],
                1e3 * (r["b15"][1] - r["b15"][0]), ",".join(r["mins"]), r["cost"], t))


if __name__ == "__main__":
    VAR = json.load(open(sys.argv[1], encoding="utf-8"))
    base = json.load(open(sys.argv[2] if len(sys.argv) > 2 else ROOT / "runs/sl_fin/res.json", encoding="utf-8"))
    base = base.get("params", base)
    vklib.build = mant.build
    DE = vklib.pl.start_de()
    LOG = ROOT / "logs_batch.txt"
    for V in VAR:
        V = dict(V)
        tag = V.pop("tag")
        FF = V.pop("ff", [])
        P = dict(mant.DEFAULT)
        P.update(base)
        for kk, vv in V.items():           # "+0.1" / "-0.1" - приращение к базе
            P[kk] = round(float(P[kk]) + float(vv), 4) if isinstance(vv, str) and vv[:1] in "+-" else vv
        t0 = time.time()
        vklib.DEFAULT = P
        try:
            o = vklib.run(DE, {}, tag, ff_freqs=FF, mesh=mant.MESH[V.get("mesh", "fd")] if "mesh" in V else mant.MESH["fd"],
                          log=lambda *a: None)
            r = metrics(o)
            txt = line(tag, P, list(V.keys()), r, (time.time() - t0) / 60)
            if FF:
                txt += " | ЭЛЛ " + " ".join("%.2f:%s%.2f" % q for q in ellip(o))
                txt += " | КЭ конус 30° " + " ".join("%.2f" % q for q in ellip_cone(o, 30))
        except Exception as e:  # noqa: BLE001
            txt = "%s %s ОШИБКА %r" % (time.strftime("%H:%M"), tag, e)
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write(txt + "\n")
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write("ПАКЕТ ГОТОВ %s\n" % sys.argv[1])
