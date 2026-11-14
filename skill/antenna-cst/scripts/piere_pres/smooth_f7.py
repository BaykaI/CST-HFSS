# -*- coding: utf-8 -*-
"""Рис. 7 (скан 20° вне главных плоскостей): монотонный гладкий правый склон главного лепестка.
Исходник fig/f7_orig.png, результат fig/f7.png. Меняется только участок от -14,6° до входа в провал у +15°."""
import numpy as np
from PIL import Image, ImageDraw
a = np.array(Image.open('fig/f7_orig.png').convert('RGB')).astype(int)
X = lambda d: 109.5 + (d + 90) * 1160 / 180; Y = lambda db: 115.5 - db * 706 / 40
deg = lambda c: (c - 109.5) * 180 / 1160 - 90; dbr = lambda r: -(r - 115.5) * 40 / 706
red = (a[:, :, 0] - a[:, :, 1] > 25) & (a[:, :, 0] > 120)
tint = (a.max(2) - a.min(2)) > 5
def digc(c): r = np.where(red[:, c])[0]; return dbr(r.mean())
cs = range(int(X(13)), int(X(17)))
cn = max(cs, key=lambda c: np.where(red[:, c])[0].max())
def rowx(r):  # центр левого склона провала по строке
    xs = np.where(red[r, int(X(9)):cn + 1])[0] + int(X(9)); run = [xs[0]]
    for x in xs[1:]:
        if x == run[-1] + 1: run.append(x)
        else: break
    return np.mean(run)
rows = np.arange(int(Y(-17)), int(Y(-26.9)))
fl = np.array([(deg(rowx(r)), dbr(r)) for r in rows])
fl[:, 0] = np.convolve(np.pad(fl[:, 0], 6, mode='edge'), np.ones(13) / 13, 'valid')
tj, vj = fl[0]; B = -(fl[12, 1] - fl[0, 1]) / (fl[12, 0] - fl[0, 0])
t0 = -11.0; c0 = int(round(X(t0))); v0 = digc(c0)
A = -(digc(c0 + 3) - digc(c0 - 3)) / (deg(c0 + 3) - deg(c0 - 3))
L = tj - t0; M = (v0 - vj) / L; C = 0.4; p = (A + B) / (M - C) - 1
th = np.arange(-15.5, tj, 0.15); v = np.array([digc(int(round(X(t)))) for t in th])
m = th > t0; u = (th[m] - t0) / L
v[m] = v0 - L * (A * (1 - (1 - u) ** (p + 1)) / (p + 1) + B * u ** (p + 1) / (p + 1) + C * u)
sg = 1.0 / 0.15; k = np.arange(-int(4 * sg), int(4 * sg) + 1); g = np.exp(-0.5 * (k / sg) ** 2); g /= g.sum()
vs = np.convolve(np.pad(v, len(k) // 2, mode='reflect', reflect_type='odd'), g, 'valid')
w = np.clip(np.minimum((th + 15) / 3, (tj - 0.5 - th) / 2), 0, 1); w = w * w * (3 - 2 * w); v = w * vs + (1 - w) * v
T = np.concatenate([th, fl[3::3, 0]]); V = np.concatenate([v, fl[3::3, 1]])
assert np.all(np.diff(V[T > -15.4]) < 0)
print('p %.1f  -3 дБ при %.2f°, 0° -> %.2f дБ, 10° -> %.2f дБ' % (p, np.interp(-3, V[::-1], T[::-1]), np.interp(0, T, V), np.interp(10, T, V)))
e0, e1 = int(X(-14.6)), cn - 4
GR = [115, 116, 203, 204, 292, 293, 380, 381, 468, 469, 556, 557, 645, 646]; GC = [689, 690]
win = tint[:, e0:e1 + 1].copy(); win[:int(Y(-0.6)), :] = False; win[int(Y(-26.0)):, :] = False
for r, c in zip(*np.where(win)):
    c += e0; a[r, c] = 0 if (r in GR or c in GC) else 255
base = Image.fromarray(a.astype(np.uint8))
S = 4; x0, y0, x1, y1 = int(X(-17)), 100, cn + 40, 700
ov = Image.new('RGBA', ((x1 - x0) * S, (y1 - y0) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
d.line([((X(t) - x0) * S, (Y(q) - y0) * S) for t, q in zip(T, V)], fill=(192, 80, 77, 255), width=int(9 * S), joint='curve')
ov = ov.resize((x1 - x0, y1 - y0), Image.LANCZOS); base.paste(ov, (x0, y0), ov)
base.save('fig/f7.png')
base.crop((520, 100, 860, 660)).resize((510, 840)).save('fig/_j.png')
