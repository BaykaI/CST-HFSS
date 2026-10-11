# -*- coding: utf-8 -*-
"""Паук 8x8: разная длина волноводов, компенсация фазовращателем (Фарадей, фаза ~ f^1.1).
Волновод воздушный 15.8x7.9 (fc 9.49). Веер: элемент (x, y) -> фланец (k x, k y) на высоте H, прямые волноводы.
Режимы: 'mod360' - ФВ отрабатывает только остаток по модулю 360° (диапазон занят сканированием),
'full' - ФВ отрабатывает весь набег (если хватит диапазона), 'equal' - длины выровнены.
Оценка: худший УБЛ по 13.5 / 14.25 / 15 ГГц, луч 0 и 30° E, Тейлор 25, элемент cos^1.2."""
import numpy as np
from itertools import product
C = 299.792458; F0 = 14.25; FC = 9.49
N, D = 8, 11.505
w = np.array([0.4128, 0.6108, 0.8445, 1.0, 1.0, 0.8445, 0.6108, 0.4128])  # Тейлор 25 дБ, n=4 (приближ.)
idx = np.arange(64); x = (idx % 8 - 3.5) * D; y = (idx // 8 - 3.5) * D; tw = w[idx % 8] * w[idx // 8]
def beta(f): return 2 * np.pi * f / C * np.sqrt(1 - (FC / f) ** 2)          # рад/мм
th = np.radians(np.linspace(-90, 90, 1441))
def sll(ph_err_f, f, th0):
    k = 2 * np.pi * f / C
    a = tw * np.exp(1j * (ph_err_f - k * x * np.sin(np.radians(th0))))       # ошибка + фаза луча (ЛЗ)
    AF = np.abs(np.exp(1j * k * np.outer(np.sin(th), x)) @ a) * np.cos(th) ** 1.2
    G = 20 * np.log10(AF / AF.max() + 1e-12); i = np.argmax(G)
    # главный лепесток: до первых минимумов
    l = i
    while l > 0 and G[l - 1] < G[l]: l -= 1
    r = i
    while r < len(G) - 1 and G[r + 1] < G[r]: r += 1
    return max(G[:l].max() if l else -99, G[r + 1:].max() if r < len(G) - 1 else -99)
for k_fan, H in ((2.0, 100.0), (2.2, 80.0)):
    rr = np.hypot(x, y)
    L = np.sqrt(H ** 2 + ((k_fan - 1) * rr) ** 2)
    dL = L - L.min()
    print("веер ×%.1f на высоте %.0f мм: разброс длин %.1f мм (%.0f° на 14.25)" % (k_fan, H, dL.max(), np.degrees(beta(F0) * dL.max())))
    for mode in ("equal", "mod360", "full"):
        res = []
        for th0 in (0, 30):
            for f in (13.5, 14.25, 15.0):
                wg = beta(f) * dL                               # набег волновода
                c0 = beta(F0) * dL
                if mode == "equal": err = 0 * dL
                else:
                    ps = (np.mod(c0, 2 * np.pi) if mode == "mod360" else c0) * (f / F0) ** 1.1
                    err = -(wg - ps - (c0 - (np.mod(c0, 2 * np.pi) if mode == "mod360" else c0)))  # на F0 ошибка 0 (mod 2π)
                res.append(sll(err, f, th0))
        print("   %-7s худший УБЛ по полосе и лучам %.1f дБ   (0°: %s | 30°: %s)" % (mode, max(res), " ".join("%.1f" % v for v in res[:3]), " ".join("%.1f" % v for v in res[3:])))
