# -*- coding: utf-8 -*-
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from gerb import *
import numpy as np
OUT = os.path.dirname(__file__)
# параметры напрямую из params.txt
P = {}
for l in open(r"C:\WORK\prod\patch22\info\params.txt", encoding='utf-8'):
    k, _, v = l.partition('=')
    P[k.strip()] = float(l.rsplit('=', 1)[1])
dX = P['d_X']; c = dX / 2
res = {}
for board, layers in (('A_FEED', ['Top.gtl', 'Bot.gbl']), ('B_PATCH', ['Top.gtl'])):
    for L in layers:
        ops = parse_gerber(os.path.join(ROOT, board, f'{board}_{L}'))
        img = render(ops, dX)
        a = np.array(img) > 127
        area = a.sum() / S**2
        res[(board, L)] = (img, area)
        print(board, L, 'площадь меди мм2 = %.2f' % area)
        img.save(os.path.join(OUT, f'{board}_{L}.png'))
    for f in ('PTH', 'NPTH'):
        print(board, f, parse_drl(os.path.join(ROOT, board, f'{board}_{f}.drl')))
# ожидаемые величины из параметров
a, b, a0 = P['a'], P['b'], P['a0']
def U(w, alen, yb):  # площадь U-щели прямыми углами без продления концов
    return 2 * alen * w + (2 * yb - w) * w + 0  # плечи 2*alen*w (вкл. углы), основание между плечами
# точнее: плечи от xo до xe: длина alen + w/2
def U2(w, alen, yb):
    return 2 * (alen + w / 2) * w + (2 * yb - w) * w
pa = a * b - U2(P['w1'], P['a1'], P['b1'] / 2) - U2(P['w2'], P['a2'], P['b2'] / 2)
print('ожидаемая площадь патча (концы срезаны на конце кривой) = %.2f' % pa)
