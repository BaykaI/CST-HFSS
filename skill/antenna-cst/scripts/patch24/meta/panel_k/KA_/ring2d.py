# -*- coding: utf-8 -*-
"""Двумерная линейная модель параметров кольца a x b (a вдоль d1, b вдоль d2, поворот 45) на высоте 24 мм над патчем
с решёткой 3x3: по несимметричным подгонкам K4_r45_* (a + b = 50) и квадратных колец 23, 24, 25."""
import sys, json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm
A = json.load(open(r"C:\WORK\patch24\meta\panel_k\KA_\fit_asym.json"))
PTS = {(22, 27): "K4_r45_22x27_g24", (23, 26): "K4_r45_23x26_g24", (25, 25): "K1_a25_g24", (26, 23): "K4_r45_26x23_g24",
       (27, 22): "K4_r45_27x22_g24", (24, 24): "K1_a24_g24", (23, 23): "K1_a23_g24"}
KEYS = ["K1", "K1i", "K2", "K2i", "fr1", "fr2", "Qr1", "Qr2", "Bre", "Bim", "B2re", "B2im"]
M = np.array([[1, a - 25, b - 25] for a, b in PTS])
CO = {k: np.linalg.lstsq(M, np.array([A[t][k] for t in PTS.values()]), rcond=None)[0] for k in KEYS}
BASE = A["K1_a25_g24"]


def ring(a, b, s=1.0, dx=0.0, dy=0.0):
    """Параметры модели: кольцо a x b; s - масштаб связи (высота); dx, dy - сдвиги мод патча f1 вниз, f2 вверх, МГц."""
    p = dict(BASE)
    for k in KEYS:
        p[k] = float(CO[k] @ np.array([1, a - 25, b - 25]))
    for k in ("K1", "K1i", "K2", "K2i"):
        p[k] *= s
    for k in ("Bre", "Bim", "B2re", "B2im"):
        p[k] *= np.sqrt(s)
    p["f1"] -= dx * 1e-3
    p["f2"] += dy * 1e-3
    return p


if __name__ == "__main__":
    for k in KEYS:
        print("%5s = %.3f %+.4f*(a-25) %+.4f*(b-25)   остатки %s" % (k, CO[k][0], CO[k][1], CO[k][2],
              " ".join("%+.3f" % v for v in (M @ CO[k] - np.array([A[t][k] for t in PTS.values()])))))
    import explore
    for a, b in ((25, 25), (27, 22), (28, 22), (28, 23), (28.5, 22.5), (29, 22), (29, 23), (30, 22), (30, 23), (30, 24), (31, 23), (28, 24), (29, 24)):
        explore.summ(ring(a, b), "кольцо %gx%g" % (a, b))
    for a, b, s in ((28.5, 22.5, 0.8), (29, 23, 0.8), (30, 23, 0.8), (29, 23, 0.65), (30, 22, 0.65), (30, 24, 0.65)):
        explore.summ(ring(a, b, s), "кольцо %gx%g, связь x%.2f" % (a, b, s))
