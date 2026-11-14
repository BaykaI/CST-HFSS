# -*- coding: utf-8 -*-
"""Строгий УБЛ широкого луча: главный лепесток — связная область выше (максимум − 3 дБ), содержащая направление луча,
плюс всё, что достигается от неё монотонным спуском (без подъёма > 0,1 дБ); любой отдельный максимум за спуском — боковой лепесток."""
from collections import deque

import numpy as np

from synth import TH


def sll_strict(D, th0=0.0, ph0=0.0):
    up = TH <= 90
    Du = D[up]
    nt, npp = Du.shape
    pk = Du.max()
    i0, j0 = int(round(th0)), int(round(ph0 / 3)) % npp
    seen = np.zeros_like(Du, bool)
    q = deque()
    # затравка: область выше pk−3 вокруг направления луча (если направление ниже — от ближайшего максимума подъёмом)
    if Du[i0, j0] < pk - 3:
        return 0.0
    seen[i0, j0] = True
    q.append((i0, j0))

    def nb(i, j):
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            a, b = i + di, (j + dj) % npp
            if a < 0:
                a, b = 0, (j + npp // 2) % npp
            if a < nt:
                yield a, b
    while q:                                     # область выше −3 дБ
        u, v = q.popleft()
        for a, b in nb(u, v):
            if not seen[a, b] and Du[a, b] >= pk - 3:
                seen[a, b] = True
                q.append((a, b))
    q = deque(zip(*np.nonzero(seen)))
    while q:                                     # монотонный спуск
        u, v = q.popleft()
        for a, b in nb(u, v):
            if not seen[a, b] and Du[a, b] <= Du[u, v] + 0.1:
                seen[a, b] = True
                q.append((a, b))
    if seen[0].any():
        seen[0, :] = seen[0].any() and seen[0, :].any()
    rest = np.where(seen, -99.0, Du)
    return float(rest.max() - pk)
