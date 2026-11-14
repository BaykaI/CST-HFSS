# -*- coding: utf-8 -*-
"""Сводка ДН из runs/<tag>/res.json: КУ реализ. на оси, КПД, направление максимума, ширина по -3 дБ в плоскостях E/H,
кросс-поляризация на оси (Людвиг-3, основная - по y), обратное излучение. python ffsum.py <tag> [...]"""
import json
import sys

import numpy as np


def ffsum(tag):
    d = json.load(open(r"C:\WORK\valknut\runs\%s\res.json" % tag, encoding="utf-8"))
    pts = np.array(d["pts"], float)
    out = []
    for fk, v in d["ff"].items():
        Et = np.array(v["Et_re"]) + 1j * np.array(v["Et_im"])
        Ep = np.array(v["Ep_re"]) + 1j * np.array(v["Ep_im"])
        th, ph = np.radians(pts[:, 0]), np.radians(pts[:, 1])
        # Людвиг-3, основная по y: Eco = Et sin(ph) + Ep cos(ph), Ex = Et cos(ph) - Ep sin(ph)
        Eco = Et * np.sin(ph) + Ep * np.cos(ph)
        Ecr = Et * np.cos(ph) - Ep * np.sin(ph)
        P = abs(Et) ** 2 + abs(Ep) ** 2
        n = len(pts)
        i0 = int(np.argmax(P))
        Pn = 10 * np.log10(P / P.max())
        r = dict(f=float(fk), g=10 * np.log10(v["grz"]), rad=v["rad"], tot=v["tot"], tmax=pts[i0, 0], pmax=pts[i0, 1])
        on = np.where(pts[:, 0] == 0)[0][0]
        r["xpol"] = 10 * np.log10(abs(Ecr[on]) ** 2 / abs(Eco[on]) ** 2)
        mx = abs(Eco).max()
        r["x30"] = 20 * np.log10(abs(Ecr[pts[:, 0] <= 30]).max() / mx)    # кросс в конусе ±30° (к максимуму основной)
        r["x60"] = 20 * np.log10(abs(Ecr[pts[:, 0] <= 60]).max() / mx)
        # срезы: плоскости phi=0/180 и 90/270 (первые 4*181 точек)
        for nm, (pa, pb) in (("bw0", (0, 180)), ("bw90", (90, 270))):
            a = np.where(pts[:, 1] == pa)[0][:181]
            b = np.where(pts[:, 1] == pb)[0][:181]
            ang = np.concatenate([-pts[b[::-1], 0], pts[a[1:], 0]])
            val = np.concatenate([Pn[b[::-1]], Pn[a[1:]]])
            k = int(np.argmax(val))                 # -3 дБ от максимума среза, с линейной интерполяцией
            lev = val[k] - 3
            lo = k
            while lo > 0 and val[lo] > lev:
                lo -= 1
            hi = k
            while hi < len(ang) - 1 and val[hi] > lev:
                hi += 1
            xl = np.interp(lev, [val[lo], val[lo + 1]], [ang[lo], ang[lo + 1]])
            xh = np.interp(lev, [val[hi], val[hi - 1]], [ang[hi], ang[hi - 1]])
            r[nm] = round(float(xh - xl), 1)
        bk = np.where(pts[:, 0] == 180)[0][0]
        r["fb"] = 10 * np.log10(P[on] / P[bk])
        out.append(r)
    return out


if __name__ == "__main__":
    for t in sys.argv[1:]:
        for r in ffsum(t):
            print("%s %.3f ГГц: КУ на оси %.2f дБи, КПД изл %.2f полн %.2f, макс th=%g ph=%g, ДН -3дБ ph0 %g° ph90 %g°,"
                  " кросс на оси %.1f дБ, вперёд/назад %.1f дБ" % (
                      t, r["f"], r["g"], r["rad"], r["tot"], r["tmax"], r["pmax"], r["bw0"], r["bw90"], r["xpol"], r["fb"]))
