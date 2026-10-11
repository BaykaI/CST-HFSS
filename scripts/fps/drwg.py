# -*- coding: utf-8 -*-
"""Воздушный двухгребневый волновод a x b = 10 x 5 мм (E || x, широкая стенка по y): гребни на стенках x = ±b/2
шириной wr (по y), зазор gr (по x). Оценка по поперечному резонансу: критическая частота H10 и H20 (нечётная,
гребни почти не влияют) и волновое сопротивление (по напряжению в зазоре / мощности, условно)."""
import numpy as np
from scipy.optimize import brentq

C0 = 299.792458


def fc10(a, b, wr, gr, cstep=True):
    """Поперечный резонанс для чётной (H10) моды с учётом ёмкости ступени (Маркувиц, приближённо)."""
    def f(kc):
        # ёмкость ступени b -> gr (нормированная к 1/b): Bc ≈ (2/π)·(kc b)·ln(csc(π gr/(2 b))) - грубо
        al = gr / b
        bc = (2 * kc * b / np.pi) * np.log(1 / np.sin(np.pi * al / 2)) if cstep else 0.0
        return (1 / gr) * np.tan(kc * wr / 2) + bc / b - (1 / b) / np.tan(kc * (a - wr) / 2)
    kc = brentq(f, 1e-4, np.pi / (a - wr) * 0.999)
    return kc * C0 / (2 * np.pi)


if __name__ == "__main__":
    a, b = 10.0, 5.0
    print("воздушный прямоугольный 10x5: fc H10 = %.2f ГГц, H20 = %.2f ГГц" % (C0 / (2 * a), C0 / a))
    print(" wr, мм | gr, мм | fc H10 ≈, ГГц (без ступени / со ступенью) | H20 ≈ %.1f ГГц" % (C0 / a))
    for wr in (2.0, 3.0, 4.0):
        for gr in (1.2, 1.6, 2.0, 2.5):
            print("  %.1f   |  %.1f   |  %.2f / %.2f" % (wr, gr, fc10(a, b, wr, gr, False), fc10(a, b, wr, gr, True)))
