# -*- coding: utf-8 -*-
"""Главный лепесток у направления фазирования (для больших углов отклонения, когда дифракционный лепесток выше главного)."""
from collections import deque

import numpy as np

from synth import TH, PH


def beam_at(D, th0, ph0):
    """главный лепесток - локальный максимум, достигаемый подъёмом из направления фазирования (th0, ph0);
    бассейн заливкой по убыванию; УБЛ - максимум вне бассейна относительно главного (может быть > 0)"""
    nt, npp = D.shape

    def nb(i, j):
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            a_, b_ = i + di, (j + dj) % npp
            if a_ < 0:
                a_, b_ = 0, (j + npp // 2) % npp
            if a_ < nt:
                yield a_, b_
    i, j = int(round(th0)), int(round(ph0 / 3)) % npp
    while True:
        b = max(nb(i, j), key=lambda q: D[q])
        if D[b] <= D[i, j]:
            break
        i, j = b
    seen = np.zeros_like(D, bool)
    seen[i, j] = True
    q = deque([(i, j)])
    while q:
        u, v = q.popleft()
        for a_, b_ in nb(u, v):
            if not seen[a_, b_] and D[a_, b_] <= D[u, v] + 0.05:
                seen[a_, b_] = True
                q.append((a_, b_))
    if i == 0:
        seen[0, :] = True
    rest = np.where(seen, -99, D)
    io = np.unravel_index(np.argmax(rest), D.shape)
    return {"D": float(D[i, j]), "th": float(TH[i]), "ph": float(PH[j]), "sll": float(rest.max() - D[i, j]),
            "sll_at": (float(TH[io[0]]), float(PH[io[1]]))}
