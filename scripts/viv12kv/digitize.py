# Оцифровка контура лапы с рис. 3 (fig3_arm.png) и подбор скоростей экспонент M, N
# Кривые статьи: y = E1*exp(N x) + E2 через (xe,yf)=(1,0) и (xg,yh)=(321,480)  -- кромка щели ("outer curve")
#                y = F1*exp(M x) + F2 через (xa,yb)=(10,0) и (xc,yd)=(285,324)  -- тыльная кромка ("inner curve")
# Формулы E2/F2 в статье с опечаткой (кривая не проходит через первую точку) - берём верную двухточечную.
import numpy as np
from PIL import Image
from scipy.optimize import minimize_scalar

from scipy import ndimage
im = np.asarray(Image.open(r"C:\WORK\viv12kv\pages\fig3_arm.png").convert("RGB")).astype(int)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
c0 = im[250, 400]
print("цвет заливки в (400,250):", c0)
# лапа = связная область цвета заливки (+ контурная линия), содержащая точку (400,250); подписи отсекаются
near = (abs(r - c0[0]) < 14) & (abs(g - c0[1]) < 14) & (abs(b - c0[2]) < 14)
lab, n = ndimage.label(near)
fill = lab == lab[250, 400]
# добавить контурную линию вокруг (1-2 пикс.) - расширение на 1 пикс. в пределах не-белого
nonwhite = (r < 245) | (g < 245) | (b < 245)
fill = fill | (ndimage.binary_dilation(fill, iterations=2) & nonwhite)
H, W = fill.shape
rows = {}
for yy in range(H):
    xs = np.nonzero(fill[yy])[0]
    if len(xs) < 1:
        continue
    rows[yy] = (xs.min(), xs.max())
ys = np.array(sorted(rows))
y_bot = ys.max()
y_top = ys.min()
xl_bot = rows[y_bot][0]
print("строки с заливкой:", y_top, "..", y_bot, " низ слева x =", xl_bot, " справа x =", rows[y_bot][1])
# масштаб: по высоте 480 мм между низом и верхним углом; по ширине 320 мм между xe и xg
x_tr = max(v[1] for v in rows.values())           # правый верхний угол (xg)
sy = 480.0 / (y_bot - y_top)
sx = 320.0 / (x_tr - xl_bot)
print("масштаб мм/пикс: y %.4f  x %.4f" % (sy, sx))
s = 0.5 * (sx + sy)

def to_mm(px, py):
    return 1.0 + (px - xl_bot) * s, (y_bot - py) * s

left = np.array([to_mm(rows[yy][0], yy) for yy in ys])     # кромка щели
right = np.array([to_mm(rows[yy][1], yy) for yy in ys])    # тыльная кромка + прямой торец
# угол (xc,yd): ищем излом правой границы - точку, где правая граница максимально уходит вправо снизу
# на тыльной кромке x растёт с y монотонно до угла, выше - прямой торец (тоже растёт, но линейно)
np.savetxt(r"C:\WORK\viv12kv\digit_left.txt", left, fmt="%.2f")
np.savetxt(r"C:\WORK\viv12kv\digit_right.txt", right, fmt="%.2f")

def curve(x, x0, y0, x1, y1, k):
    D = np.exp(k * x1) - np.exp(k * x0)
    A = (y1 - y0) / D
    B = (y0 * np.exp(k * x1) - y1 * np.exp(k * x0)) / D
    return A * np.exp(k * x) + B

def inv_curve(y, x0, y0, x1, y1, k):
    D = np.exp(k * x1) - np.exp(k * x0)
    A = (y1 - y0) / D
    B = (y0 * np.exp(k * x1) - y1 * np.exp(k * x0)) / D
    v = (y - B) / A
    v = np.clip(v, 1e-300, None)
    return np.log(v) / k

def fit(pts, x0, y0, x1, y1, lo, hi):
    m = (pts[:, 1] > y0 + 2) & (pts[:, 1] < y1 - 2)
    P = pts[m]
    def err(k):
        xm = inv_curve(P[:, 1], x0, y0, x1, y1, k)
        return np.sqrt(np.mean((xm - P[:, 0]) ** 2))
    res = minimize_scalar(err, bounds=(lo, hi), method="bounded")
    return res.x, res.fun

# --- форма Вивальди x = C1*exp(R*y) + C2 (экспонента по оси антенны) через те же точки ---
def xexp(y, x0, x1, y1, R):
    return x0 + (x1 - x0) * (np.exp(R * y) - 1) / (np.exp(R * y1) - 1)

def fit_xy(pts, x0, x1, y1):
    m = (pts[:, 1] > 2) & (pts[:, 1] < y1 - 2)
    P = pts[m]
    def err(R):
        return np.sqrt(np.mean((xexp(P[:, 1], x0, x1, y1, R) - P[:, 0]) ** 2))
    res = minimize_scalar(err, bounds=(1e-4, 0.1), method="bounded")
    return res.x, res.fun

R, eR = fit_xy(left, 1, 321, 480)
rr0 = right[right[:, 1] < 318]
Q, eQ = fit_xy(rr0, 10, 285, 324)
print("ФОРМА x(y): кромка щели R = %.5f 1/мм (СКО %.2f мм); тыльная кромка Q = %.5f 1/мм (СКО %.2f мм)" % (R, eR, Q, eQ))
for yq in (50, 100, 150, 200, 240, 280, 300, 320, 360, 400, 440, 470):
    i = np.argmin(abs(left[:, 1] - yq)); j = np.argmin(abs(right[:, 1] - yq))
    print("  y=%3d щель: оцифр %6.1f  x(y) %6.1f | тыл: оцифр %6.1f  x(y) %6.1f" %
          (yq, left[i, 0], xexp(yq, 1, 321, 480, R), right[j, 0], xexp(yq, 10, 285, 324, Q) if yq <= 324 else float('nan')))

kN, eN = fit(left, 1, 0, 321, 480, -0.2, -1e-4)
print("кромка щели  N = %.5f 1/мм, СКО по x = %.2f мм" % (kN, eN))
# тыльная кромка - только ниже угла yd=324
rr = right[right[:, 1] < 320]
kM, eM = fit(rr, 10, 0, 285, 324, -0.2, -1e-4)
print("тыльная кромка M = %.5f 1/мм, СКО по x = %.2f мм" % (kM, eM))
# ширина щели по высоте (оцифровка и фит)
for yq in (20, 60, 100, 150, 200, 240, 280, 320, 360, 400, 440, 470):
    i = np.argmin(abs(left[:, 1] - yq))
    xf = inv_curve(np.array([yq]), 1, 0, 321, 480, kN)[0]
    j = np.argmin(abs(right[:, 1] - yq))
    xb = inv_curve(np.array([yq]), 10, 0, 285, 324, kM)[0] if yq < 324 else float("nan")
    print("y=%3d  щель: оцифр x=%6.1f  фит x=%6.1f (зазор %6.1f) | тыл: оцифр x=%6.1f фит x=%6.1f" %
          (yq, left[i, 0], xf, 2 * xf, right[j, 0], xb))
