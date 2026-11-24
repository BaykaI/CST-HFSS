# -*- coding: utf-8 -*-
"""
Оцифровка кривой K_стU(f) с фотографии экрана векторного анализатора цепей.

Что делает скрипт (всё воспроизводится одним запуском, время счёта несколько секунд):
  1. находит гребни (середины) линий сетки графика с субпиксельной точностью;
  2. вычисляет узлы сетки как пересечения локальных прямых;
  3. подгоняет методом наименьших квадратов отображение «пиксели фото -> (частота, K_стU)»:
     сначала чистую гомографию по узлам (для оценки остатков), затем гомографию
     с радиальной дисторсией объектива по всем точкам гребней (рабочая модель);
  4. выделяет жёлтую кривую по цвету, уточняет её середину по сечениям, перпендикулярным кривой,
     отбрасывает зоны значка маркера, окна Marker и подписи маркера;
  5. переводит середину кривой в координаты графика и строит таблицу с шагом 1 МГц;
  6. сохраняет curve.csv, overlay.png (наложение на фото), screen.png (выпрямленный экран).

Запуск:  set PYTHONIOENCODING=utf-8  и  python digitize.py
Нужны только numpy, scipy, Pillow. Исходное фото не изменяется.
"""
import os
import sys
import json
import time
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.optimize import least_squares

# ----------------------------------------------------------------------------- исходные данные
SRC = r"C:\Users\Константин\.claude\uploads\60edc6c9-0ab0-4a22-b16b-e7eb14b7022b\435556ce-image.jpg"
OUT = os.path.dirname(os.path.abspath(__file__))
DBG = os.path.join(OUT, "dbg")

F_START, F_STOP = 2.27548, 2.66518      # ГГц, подписи Start и Stop
K_BOTTOM, K_DIV = 1.00, 0.10            # нижняя линия сетки и цена деления
N_DIV = 10                              # делений по каждой оси
F_MARK, K_MARK = 2.353424, 1.578        # показание маркера 1

# Грубые (на глаз, с точностью 5-10 пикселей) углы поля графика на фото:
# (Start; 1,00), (Stop; 1,00), (Stop; 2,00), (Start; 2,00, скрыт окном Marker, экстраполяция)
CORNERS0 = [(1111, 2427), (3464, 2376), (3541, 519), (1039, 527)]

# Вертикальные линии сетки прибор рисует в целых пикселях экрана. Шаг сетки по частоте
# равен 59,7 пикселя экрана, поэтому линии смещены от идеально равномерных на величину
# до половины пикселя экрана (до 2 пикселей фото). Это видно по остаткам подгонки и учтено:
# положение линии i принимается равным round(59,7*i)/59,7 деления.
# По вертикали шаг сетки целый (46 пикселей экрана), поправка не нужна.
LCD_DIV_X = 59.7
U_LINE = np.floor(np.arange(N_DIV + 1) * LCD_DIV_X + 0.5) / LCD_DIV_X
V_LINE = np.arange(N_DIV + 1, dtype=float)
# Верхняя линия рамки (j = 10) нарисована на один пиксель экрана ниже уровня 2,00
# и к тому же почти вся закрыта окном и подписью маркера, в подгонке не участвует.
J_FIT = list(range(0, 10))

PXU, PXV = 245.0, 190.0                 # примерный размер деления на фото, пиксели (для перевода остатков)
STEP_MHZ = 1.0                          # шаг таблицы
SMOOTH_MHZ = 1.6                        # полуширина окна сглаживания по частоте, МГц


def log(*a):
    print(*a)
    sys.stdout.flush()


# ----------------------------------------------------------------------------- модель отображения
class Mapping:
    """Пиксели фото -> координаты графика в делениях (u по частоте, v по K_стU).

    Порядок: нормировка координат, радиальная дисторсия (k1, k2, центр cx, cy), гомография.
    mode = 0: только гомография; 1: + k1; 2: + k2; 3: + центр дисторсии.
    """
    C0 = np.array([2000.0, 1500.0])
    SC = 2000.0

    def __init__(self, par, mode):
        self.par = np.asarray(par, float)
        self.mode = mode
        self.h = np.append(self.par[:8], 1.0).reshape(3, 3)
        self.hi = np.linalg.inv(self.h)
        self.k1 = self.par[8] if mode >= 1 else 0.0
        self.k2 = self.par[9] if mode >= 2 else 0.0
        self.cx, self.cy = (self.par[10], self.par[11]) if mode >= 3 else (0.0, 0.0)

    def px2uv(self, x, y):
        X = (np.asarray(x, float) - self.C0[0]) / self.SC - self.cx
        Y = (np.asarray(y, float) - self.C0[1]) / self.SC - self.cy
        r2 = X * X + Y * Y
        f = 1 + self.k1 * r2 + self.k2 * r2 * r2
        X = X * f + self.cx
        Y = Y * f + self.cy
        h = self.h
        w = h[2, 0] * X + h[2, 1] * Y + h[2, 2]
        return (h[0, 0] * X + h[0, 1] * Y + h[0, 2]) / w, (h[1, 0] * X + h[1, 1] * Y + h[1, 2]) / w

    def uv2px(self, u, v):
        u = np.asarray(u, float)
        v = np.asarray(v, float)
        g = self.hi
        w = g[2, 0] * u + g[2, 1] * v + g[2, 2]
        dx = (g[0, 0] * u + g[0, 1] * v + g[0, 2]) / w - self.cx
        dy = (g[1, 0] * u + g[1, 1] * v + g[1, 2]) / w - self.cy
        qx, qy = dx.copy(), dy.copy()
        for _ in range(12):                 # обращение радиальной дисторсии простыми итерациями
            r2 = qx * qx + qy * qy
            f = 1 + self.k1 * r2 + self.k2 * r2 * r2
            qx, qy = dx / f, dy / f
        return (qx + self.cx) * self.SC + self.C0[0], (qy + self.cy) * self.SC + self.C0[1]


def uv2fk(u, v):
    return F_START + np.asarray(u) * (F_STOP - F_START) / N_DIV, K_BOTTOM + np.asarray(v) * K_DIV


def fk2uv(f, k):
    return (np.asarray(f) - F_START) / (F_STOP - F_START) * N_DIV, (np.asarray(k) - K_BOTTOM) / K_DIV


def dlt_homography(src, dst):
    """Гомография src -> dst методом наименьших квадратов (DLT с нормировкой Хартли)."""
    src = np.asarray(src, float)
    dst = np.asarray(dst, float)

    def norm(p):
        c = p.mean(0)
        s = np.sqrt(2) / np.mean(np.linalg.norm(p - c, axis=1))
        return (p - c) * s, np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1]])

    ps, ts = norm(src)
    pd, td = norm(dst)
    rows = []
    for (x, y), (u, v) in zip(ps, pd):
        rows.append([-x, -y, -1, 0, 0, 0, u * x, u * y, u])
        rows.append([0, 0, 0, -x, -y, -1, v * x, v * y, v])
    _, _, vt = np.linalg.svd(np.array(rows))
    h = np.linalg.inv(td) @ vt[-1].reshape(3, 3) @ ts
    return h / h[2, 2]


def mapping_from_points(px, uv):
    """Чистая гомография (mode 0) по соответствиям пиксель -> деления."""
    px = np.asarray(px, float)
    pn = (px - Mapping.C0) / Mapping.SC
    h = dlt_homography(pn, uv)
    return Mapping(h.ravel()[:8], 0)


# ----------------------------------------------------------------------------- линии сетки
def ridge_centre(p, lo_lim=5):
    """Середина светлого гребня в одномерном профиле. Возвращает (положение, контраст, ширина) или None."""
    b = np.percentile(p, 30)
    k = int(np.argmax(p))
    pk = p[k] - b
    if pk < 25 or b > 70 or k < lo_lim or k > len(p) - 1 - lo_lim:
        return None
    thr = b + 0.35 * pk
    lo = k
    while lo > 0 and p[lo - 1] > thr:
        lo -= 1
    hi = k
    while hi < len(p) - 1 and p[hi + 1] > thr:
        hi += 1
    wd = hi - lo + 1
    if wd < 3 or wd > 20 or lo == 0 or hi == len(p) - 1:
        return None
    w = p[lo:hi + 1] - thr
    return (np.arange(lo, hi + 1) * w).sum() / w.sum(), pk, wd


def detect_ridges(S, yel, mp, win, step=3):
    """Точки гребней всех линий сетки. V[i]: массив (x, y) для вертикальной линии i, H[j]: для горизонтальной j."""
    hh, ww = S.shape
    V, H = {}, {}
    t = np.arange(0.0, N_DIV + 1e-9, 0.002)
    for i in range(N_DIV + 1):
        lx, ly = mp.uv2px(np.full_like(t, U_LINE[i]), t)
        o = np.argsort(ly)
        ys = np.arange(int(ly.min()), int(ly.max()) + 1, step)
        xs = np.interp(ys, ly[o], lx[o])
        pts = []
        for y, xp in zip(ys, xs):
            x0 = int(round(xp)) - win
            x1 = x0 + 2 * win + 1
            if x0 < 8 or x1 > ww - 8 or y < 3 or y > hh - 4:
                continue
            if yel[y - 2:y + 3, x0 - 6:x1 + 6].any():
                continue                     # рядом жёлтая кривая или подпись
            r = ridge_centre(S[y - 1:y + 2, x0:x1].mean(0))
            if r is not None:
                pts.append((x0 + r[0], y))
        V[i] = np.array(pts).reshape(-1, 2)
    for j in range(N_DIV + 1):
        lx, ly = mp.uv2px(t, np.full_like(t, V_LINE[j]))
        o = np.argsort(lx)
        xs = np.arange(int(lx.min()), int(lx.max()) + 1, step)
        ys = np.interp(xs, lx[o], ly[o])
        pts = []
        for x, yp in zip(xs, ys):
            y0 = int(round(yp)) - win
            y1 = y0 + 2 * win + 1
            if y0 < 8 or y1 > hh - 8 or x < 3 or x > ww - 4:
                continue
            if yel[y0 - 6:y1 + 6, x - 2:x + 3].any():
                continue
            r = ridge_centre(S[y0:y1, x - 1:x + 2].mean(1))
            if r is not None:
                pts.append((x, y0 + r[0]))
        H[j] = np.array(pts).reshape(-1, 2)
    return V, H


def robust_poly(t, s, deg, n_iter=4, k=3.5):
    """Полином s(t) с итеративным отбрасыванием выбросов. Возвращает (коэффициенты, маска годных)."""
    m = np.ones(len(t), bool)
    c = np.polyfit(t, s, deg)
    for _ in range(n_iter):
        c = np.polyfit(t[m], s[m], deg)
        r = s - np.polyval(c, t)
        sd = max(1.4826 * np.median(np.abs(r[m] - np.median(r[m]))), 0.25)
        m = np.abs(r) < k * sd
    return c, m


def clean_ridges(V, H):
    """Отбросить выбросы на каждой линии (относительно параболы) и слишком короткие линии."""
    Vc, Hc = {}, {}
    for i, p in V.items():
        if len(p) >= 30:
            _, m = robust_poly(p[:, 1], p[:, 0], 2)
            Vc[i] = p[m]
    for j, p in H.items():
        if len(p) >= 30:
            _, m = robust_poly(p[:, 0], p[:, 1], 2)
            Hc[j] = p[m]
    return Vc, Hc


def local_nodes(V, H, rad=115.0):
    """Узлы сетки: пересечение прямых, проведённых по точкам гребней в окрестности узла (+-rad пикселей).

    Узел принимается, только если обе линии прослежены по обе стороны от него
    (кроме узлов на рамке, где линия кончается). Скрытые окном или кривой узлы не используются.
    """
    nodes = {}
    for i, pv in V.items():
        cv = np.polyfit(pv[:, 1], pv[:, 0], 1)
        for j, ph in H.items():
            ch = np.polyfit(ph[:, 0], ph[:, 1], 1)
            x = (cv[0] * ch[1] + cv[1]) / (1 - cv[0] * ch[0])       # грубо, по общим прямым
            y = ch[0] * x + ch[1]
            sv = np.abs(pv[:, 1] - y) < rad
            sh = np.abs(ph[:, 0] - x) < rad
            if sv.sum() < 12 or sh.sum() < 12:
                continue
            up, dn = (pv[sv, 1] < y - 8).sum(), (pv[sv, 1] > y + 8).sum()
            lf, rt = (ph[sh, 0] < x - 8).sum(), (ph[sh, 0] > x + 8).sum()
            ok_v = (up >= 6 or j == N_DIV) and (dn >= 6 or j == 0)
            ok_h = (lf >= 6 or i == 0) and (rt >= 6 or i == N_DIV)
            if not (ok_v and ok_h):
                continue
            a, b = np.polyfit(pv[sv, 1] - y, pv[sv, 0], 1)          # x = a*(Y - y) + b
            c, d = np.polyfit(ph[sh, 0] - x, ph[sh, 1], 1)          # y = c*(X - x) + d
            xn, yn = b, d
            for _ in range(6):
                yn = c * (xn - x) + d
                xn = a * (yn - y) + b
            nodes[(i, j)] = (xn, yn)
    return nodes


def fit_mapping(V, H, mp0, mode):
    """Подгонка модели по точкам гребней: для точек вертикальной линии i известно u, для горизонтальной j известно v."""
    vx = np.concatenate([V[i][:, 0] for i in V])
    vy = np.concatenate([V[i][:, 1] for i in V])
    vu = np.concatenate([np.full(len(V[i]), U_LINE[i]) for i in V])
    js = [j for j in H if j in J_FIT]
    hx = np.concatenate([H[j][:, 0] for j in js])
    hy = np.concatenate([H[j][:, 1] for j in js])
    hv = np.concatenate([np.full(len(H[j]), V_LINE[j]) for j in js])
    npar = {0: 8, 1: 9, 2: 10, 3: 12}[mode]

    def resid(par):
        m = Mapping(par, mode)
        return np.r_[(m.px2uv(vx, vy)[0] - vu) * PXU, (m.px2uv(hx, hy)[1] - hv) * PXV]

    p0 = np.zeros(npar)
    p0[:min(npar, len(mp0.par))] = mp0.par[:npar]
    sol = least_squares(resid, p0, loss="soft_l1", f_scale=1.0, x_scale="jac")
    r = resid(sol.x)
    nv = len(vx)
    return Mapping(sol.x, mode), np.sqrt((r[:nv] ** 2).mean()), np.sqrt((r[nv:] ** 2).mean())


# ----------------------------------------------------------------------------- кривая
def smooth_path(px, py, half):
    """Сглаживание ломаной скользящей параболой (окно +-half точек), возвращает точки и единичные касательные."""
    n = len(px)
    k = np.arange(-half, half + 1)
    w = (1 - (np.abs(k) / (half + 1.0)) ** 3) ** 3
    A = np.c_[np.ones_like(k), k, k * k].astype(float)
    P = np.linalg.pinv(A * w[:, None]) * w[None, :]       # коэффициенты взвешенной параболы
    pad = lambda a: np.r_[2 * a[0] - a[half:0:-1], a, 2 * a[-1] - a[-2:-half - 2:-1]]
    ax, ay = pad(px), pad(py)
    idx = np.arange(n)[:, None] + np.arange(2 * half + 1)[None, :]
    sx, sy = ax[idx] @ P[0], ay[idx] @ P[0]
    tx, ty = ax[idx] @ P[1], ay[idx] @ P[1]
    nrm = np.hypot(tx, ty)
    return sx, sy, tx / nrm, ty / nrm


def resample_arc(px, py, ds=1.0):
    s = np.r_[0, np.cumsum(np.hypot(np.diff(px), np.diff(py)))]
    sn = np.arange(0, s[-1], ds)
    return np.interp(sn, s, px), np.interp(sn, s, py)


def trace_centres(Y, px, py, tx, ty, halfwin, bg=20.0):
    """Середина жёлтой линии в сечениях по нормали (сдвиг среднего в окне +-halfwin), 5 итераций.

    Возвращает уточнённые точки, суммарный вес и итоговое смещение вдоль нормали.
    """
    nx, ny = -ty, tx
    off = np.zeros(len(px))
    hw = np.broadcast_to(np.asarray(halfwin, float), px.shape)
    s = np.arange(-hw.max(), hw.max() + 0.01, 0.5)
    wsum = np.zeros(len(px))
    for _ in range(5):
        cx = px[:, None] + (off[:, None] + s[None, :]) * nx[:, None]
        cy = py[:, None] + (off[:, None] + s[None, :]) * ny[:, None]
        val = ndi.map_coordinates(Y, [cy, cx], order=1, mode="nearest")
        w = np.clip(val - bg, 0, None) * (np.abs(s)[None, :] <= hw[:, None])
        wsum = w.sum(1)
        d = (w * s[None, :]).sum(1) / np.maximum(wsum, 1e-6)
        off = off + np.where(wsum > 0, d, 0)
    return px + off * nx, py + off * ny, wsum, off


def tricube(d, h):
    a = np.clip(np.abs(d) / h, 0, 1)
    return (1 - a ** 3) ** 3


def main():
    t0 = time.time()
    os.makedirs(DBG, exist_ok=True)
    img = Image.open(SRC).convert("RGB")
    A = np.asarray(img).astype(np.float32)
    R, G, B = A[..., 0], A[..., 1], A[..., 2]
    Hh, Ww = R.shape
    Yl = (R + G) / 2 - B                           # «жёлтость»: кривая до +100, фон около +5, сетка отрицательная
    S = 0.3 * R + 0.4 * G + 0.3 * B                # яркость для поиска линий сетки
    yel = (Yl > 45) & (R > 110) & (G > 100)

    # ---------------------------------------------------------------- 1. сетка и отображение
    mp = mapping_from_points(CORNERS0, [(0, 0), (N_DIV, 0), (N_DIV, N_DIV), (0, N_DIV)])
    for win, mode in ((24, 0), (14, 3), (11, 3)):
        V, H = clean_ridges(*detect_ridges(S, yel, mp, win))
        if mode == 0:                              # первый проход: гомография по пересечениям общих прямых
            px, uv = [], []
            for i, pv in V.items():
                cv = np.polyfit(pv[:, 1], pv[:, 0], 1)
                for j, ph in H.items():
                    if j not in J_FIT:
                        continue
                    ch = np.polyfit(ph[:, 0], ph[:, 1], 1)
                    x = (cv[0] * ch[1] + cv[1]) / (1 - cv[0] * ch[0])
                    px.append((x, ch[0] * x + ch[1]))
                    uv.append((U_LINE[i], V_LINE[j]))
            mp = mapping_from_points(px, uv)
        else:
            mp1 = mp
            for md in range(mp.mode, mode + 1):    # наращиваем модель постепенно
                mp1, rms_v, rms_h = fit_mapping(V, H, mp1, md)
            mp = mp1
    n_ridge = sum(len(p) for p in V.values()) + sum(len(H[j]) for j in H if j in J_FIT)
    log("Точек на линиях сетки: %d; остаток рабочей модели: по вертикальным линиям %.2f пикс, по горизонтальным %.2f пикс (скз)"
        % (n_ridge, rms_v, rms_h))
    log("Параметры дисторсии: k1 = %.5f, k2 = %.5f, центр (%.0f; %.0f) пикс"
        % (mp.k1, mp.k2, mp.C0[0] + mp.cx * mp.SC, mp.C0[1] + mp.cy * mp.SC))

    # остатки по отдельным линиям (в пикселях фото)
    line_res = {}
    for i in V:
        line_res["V%d" % i] = float(((mp.px2uv(V[i][:, 0], V[i][:, 1])[0] - U_LINE[i]) * PXU).mean())
    for j in H:
        line_res["H%d" % j] = float(((mp.px2uv(H[j][:, 0], H[j][:, 1])[1] - V_LINE[j]) * PXV).mean())
    log("Средний остаток по линиям, пикс: " + ", ".join("%s %+.2f" % kv for kv in line_res.items()))

    # узлы
    nodes = local_nodes(V, H)
    nodes = {k: v for k, v in nodes.items() if k[1] in J_FIT}
    keys = sorted(nodes)
    npx = np.array([nodes[k] for k in keys])
    # (а) чистая гомография по узлам, равномерная сетка
    uv_ideal = np.array([(k[0], k[1]) for k in keys], float)
    mp_h = mapping_from_points(npx, uv_ideal)
    sol = least_squares(lambda p: np.r_[np.array(Mapping(p, 0).uv2px(uv_ideal[:, 0], uv_ideal[:, 1])).T.ravel() - npx.ravel()],
                        mp_h.par)
    mp_h = Mapping(sol.x, 0)
    d_h = np.array(mp_h.uv2px(uv_ideal[:, 0], uv_ideal[:, 1])).T - npx
    # (б) рабочая модель
    uv_fit = np.array([(U_LINE[k[0]], V_LINE[k[1]]) for k in keys])
    d_m = np.array(mp.uv2px(uv_fit[:, 0], uv_fit[:, 1])).T - npx
    e_h = np.hypot(d_h[:, 0], d_h[:, 1])
    e_m = np.hypot(d_m[:, 0], d_m[:, 1])
    log("Узлов сетки: %d" % len(keys))
    log("  чистая гомография, равномерная сетка: скз %.2f пикс, максимум %.2f пикс (dx скз %.2f, dy скз %.2f)"
        % (np.sqrt((e_h ** 2).mean()), e_h.max(), d_h[:, 0].std(), d_h[:, 1].std()))
    log("  гомография + дисторсия + округление линий: скз %.2f пикс, максимум %.2f пикс (dx скз %.2f, dy скз %.2f)"
        % (np.sqrt((e_m ** 2).mean()), e_m.max(), np.sqrt((d_m[:, 0] ** 2).mean()), np.sqrt((d_m[:, 1] ** 2).mean())))

    # ---------------------------------------------------------------- 2. кривая
    # область поиска: внутри поля графика
    x0b, x1b = int(min(c[0] for c in CORNERS0)) - 20, int(max(c[0] for c in CORNERS0)) + 20
    y0b, y1b = int(min(c[1] for c in CORNERS0)) - 20, int(max(c[1] for c in CORNERS0)) + 20
    gx, gy = np.meshgrid(np.arange(x0b, x1b), np.arange(y0b, y1b))
    uu, vv = mp.px2uv(gx, gy)
    inside = (uu > -0.03) & (uu < N_DIV + 0.03) & (vv > 0.05) & (vv < N_DIV)
    mask = np.zeros_like(yel)
    mask[y0b:y1b, x0b:x1b] = (Yl[y0b:y1b, x0b:x1b] > 45) & inside
    lab, n = ndi.label(mask, structure=np.ones((3, 3)))
    sizes = ndi.sum(mask, lab, np.arange(1, n + 1))
    comp = lab == (1 + int(np.argmax(sizes)))       # самая большая связная жёлтая область это кривая (с маркером)
    log("Жёлтых областей в поле графика: %d, кривая: %d пикс, остальные (подписи, значки, блики) отброшены: %d пикс"
        % (n, int(sizes.max()), int(sizes.sum() - sizes.max())))

    # опорные положения на фото
    xm, ym = (float(a) for a in mp.uv2px(*fk2uv(F_MARK, K_MARK)))     # точка маркера по показанию прибора
    log("Точка маркера по показанию (%.6f ГГц; %.3f) на фото: (%.1f; %.1f) пикс" % (F_MARK, K_MARK, xm, ym))
    # окно Marker закрывает левый верх поля: его нижний край y ~ 720, правый край x ~ 2576
    x_win, y_win = 2600.0, 727.0
    # зоны значка маркера по высоте (значок стоит над точкой маркера: треугольник, выше цифра «1»)
    tri = (ym - 36.0, ym + 13.0)       # треугольник: середину кривой измерить нельзя
    dig = (ym - 94.0, ym - 36.0)       # цифра «1» справа от кривой: узкое окно сечения
    # правый верхний угол: подпись «1.578» вплотную к кривой, выше этой строки узкое окно
    y_txt = 600.0
    y_top = float(mp.uv2px(N_DIV, N_DIV - 0.03)[1])      # верхняя линия рамки у правого края

    # начальная осевая линия: медиана по толщине в каждом столбце (ниже строки подписи маркера)
    comp0 = comp.copy()
    comp0[:int(y_txt), :] = False
    cols = np.where(comp0.any(0))[0]
    ys_all = np.arange(Hh)
    med = np.array([np.median(ys_all[comp0[:, c]]) for c in cols])
    med = ndi.median_filter(med, size=9, mode="nearest")
    px, py = resample_arc(cols.astype(float), med)
    px, py, tx, ty = smooth_path(px, py, 20)
    # продолжение вверх до рамки по прямой (кривая там почти прямая), дальше её уточнят сечения
    cl = np.polyfit(py[-90:-10], px[-90:-10], 1)
    ye = np.arange(py[-11], y_top, -1.0)
    px = np.r_[px[:-10], np.polyval(cl, ye)]
    py = np.r_[py[:-10], ye]
    px, py = resample_arc(px, py)
    px, py, tx, ty = smooth_path(px, py, 20)

    for it in range(3):
        hw = np.full(len(px), 9.0)
        hw[(py > dig[0]) & (py < dig[1])] = 5.0
        hw[py < y_txt] = 6.0
        cx, cy, wsum, off = trace_centres(Yl, px, py, tx, ty, hw)
        bad = (wsum < 150) | (np.abs(off) > 12)
        bad |= (cy > tri[0]) & (cy < tri[1]) & (np.abs(cx - xm) < 60)
        # сечения, задевающие окно Marker: все точки сечения должны быть ниже края окна
        bad |= (cx < x_win) & ((cy < y_win) | (py - np.abs(tx) * 10 < y_win - 2))
        bad |= ~np.isfinite(cx)
        if it < 2:                                  # новая опорная линия: годные точки сдвигаются, остальные остаются
            px, py = resample_arc(np.where(bad, px, cx), np.where(bad, py, cy))
            px, py, tx, ty = smooth_path(px, py, 12)
    good = ~bad
    log("Сечений вдоль кривой: %d, годных: %d" % (len(px), int(good.sum())))

    # ---------------------------------------------------------------- 3. координаты графика и таблица
    cu, cv = mp.px2uv(cx, cy)
    cf, ck = uv2fk(cu, cv)
    s_arc = np.arange(len(px), dtype=float)            # шаг по дуге 1 пиксель
    # метрика, близкая к пиксельной: X = u*PXU, Y = v*PXV
    X, Yv = cu * PXU, cv * PXV
    Xs, Ys = mp.px2uv(px, py)                           # опорная (сглаженная) линия для поиска положения частоты
    f_ref = uv2fk(Xs, Ys)[0]
    # частота вдоль опорной линии должна расти монотонно
    f_mono = np.maximum.accumulate(f_ref)

    f_good_lo, f_good_hi = f_mono[good].min(), f_mono[good].max()

    def k_at(f_target):
        """K на частоте f_target: локальная прямая (полные наименьшие квадраты) по годным серединам сечений.

        Окно задано по частоте (трикубические веса, полуширина SMOOTH_MHZ). На крутых участках оно
        накрывает 2-3 ступеньки растра экрана, на пологих около 20 пикселей фото. Если часть окна
        пустая (значок маркера), окно на этой стороне расширяется до ближайших годных точек.
        """
        if not (f_good_lo <= f_target <= f_good_hi):
            return np.nan, np.nan, 0.0
        df = (f_mono - f_target) * 1000.0
        side = df < 0
        h_side = []
        for sd_mask in (side, ~side):
            nominal = int((sd_mask & (np.abs(df) < SMOOTH_MHZ)).sum())
            have = np.where(sd_mask & good & (np.abs(df) < SMOOTH_MHZ))[0]
            h = SMOOTH_MHZ
            need = max(8, int(0.6 * nominal))
            if len(have) < 0.6 * nominal:               # пропуск: расширяем окно до need годных точек
                cand = np.sort(np.abs(df[sd_mask & good]))
                if len(cand) >= need:
                    h = max(h, cand[need - 1] * 1.25)
                elif len(cand) > 0:
                    h = max(h, cand[-1] * 1.25)
            h_side.append(h)
        w = np.where(side, tricube(df, h_side[0]), tricube(df, h_side[1])) * good
        sel = w > 0
        if sel.sum() < 8:
            return np.nan, np.nan, 0.0
        ww_ = w[sel]
        mx, my = np.average(X[sel], weights=ww_), np.average(Yv[sel], weights=ww_)
        dx, dy = X[sel] - mx, Yv[sel] - my
        cxx, cxy, cyy = (ww_ * dx * dx).sum(), (ww_ * dx * dy).sum(), (ww_ * dy * dy).sum()
        ang = 0.5 * np.arctan2(2 * cxy, cxx - cyy)       # направление главной оси
        dirx, diry = np.cos(ang), np.sin(ang)
        xt = fk2uv(f_target, 0)[0] * PXU
        yt = my + (xt - mx) * diry / dirx
        sd = np.sqrt((ww_ * (-dx * diry + dy * dirx) ** 2).sum() / ww_.sum())   # разброс поперёк прямой, пикс
        return K_BOTTOM + yt / PXV * K_DIV, sd, max(h_side)

    f_lo = cf[good].min()
    f_hi = cf[good].max()
    fm0 = int(np.ceil(f_lo * 1000 / STEP_MHZ + 1e-9))
    fm1 = int(np.floor(f_hi * 1000 / STEP_MHZ - 1e-9))
    rows = []
    for m in range(fm0, fm1 + 1):
        f = m * STEP_MHZ / 1000.0
        k, sd, gap = k_at(f)
        if np.isfinite(k):
            rows.append((f, k, sd, gap))
    tab = np.array(rows)
    log("Таблица: %d точек, %.3f ... %.3f ГГц" % (len(tab), tab[0, 0], tab[-1, 0]))
    with open(os.path.join(OUT, "curve.csv"), "w", encoding="utf-8", newline="") as fh:
        fh.write("f_GHz,K\n")
        for f, k, _, _ in tab:
            fh.write("%.3f,%.4f\n" % (f, k))

    # ---------------------------------------------------------------- 4. проверки и характерные значения
    k_mark, sd_mark, gap_mark = k_at(F_MARK)
    log("Проверка по маркеру: K(%.6f ГГц) = %.4f при показании %.3f, расхождение %+.4f" % (F_MARK, k_mark, K_MARK, k_mark - K_MARK))

    fine_f = np.arange(tab[0, 0], tab[-1, 0] + 1e-9, 0.0001)
    fine_k = np.array([k_at(f)[0] for f in fine_f])

    def crossings(level):
        out = []
        d = fine_k - level
        for q in np.where(d[:-1] * d[1:] < 0)[0]:
            out.append(float(fine_f[q] - d[q] * (fine_f[q + 1] - fine_f[q]) / (d[q + 1] - d[q])))
        return out

    def local_min(fa, fb):
        s = (fine_f >= fa) & (fine_f <= fb)
        q = np.argmin(fine_k[s])
        return float(fine_f[s][q]), float(fine_k[s][q])

    def local_max(fa, fb):
        s = (fine_f >= fa) & (fine_f <= fb)
        q = np.argmax(fine_k[s])
        return float(fine_f[s][q]), float(fine_k[s][q])

    res = {
        "n_points": int(len(tab)), "f_first": float(tab[0, 0]), "f_last": float(tab[-1, 0]),
        "k_first": float(tab[0, 1]), "k_last": float(tab[-1, 1]),
        "marker_f": F_MARK, "marker_k_display": K_MARK, "marker_k_digitized": float(k_mark),
        "min1": local_min(2.38, 2.42), "max_between": local_max(2.42, 2.50), "min2": local_min(2.49, 2.55),
        "cross_1.2": crossings(1.2), "cross_1.4": crossings(1.4), "cross_1.5": crossings(1.5),
        "cross_2.0_none": crossings(2.0),
        "k_2.40": float(k_at(2.40)[0]), "k_2.45": float(k_at(2.45)[0]), "k_2.50": float(k_at(2.50)[0]),
        "nodes": int(len(keys)),
        "node_rms_homography_px": float(np.sqrt((e_h ** 2).mean())), "node_max_homography_px": float(e_h.max()),
        "node_rms_model_px": float(np.sqrt((e_m ** 2).mean())), "node_max_model_px": float(e_m.max()),
        "ridge_points": int(n_ridge), "ridge_rms_v_px": float(rms_v), "ridge_rms_h_px": float(rms_h),
        "scatter_px_median": float(np.median(tab[:, 2])), "scatter_px_max": float(tab[:, 2].max()),
    }
    for kname in ("min1", "max_between", "min2"):
        log("%s: f = %.4f ГГц, K = %.4f" % (kname, res[kname][0], res[kname][1]))
    for lv in ("1.2", "1.4", "1.5"):
        log("Уровень %s: " % lv + ", ".join("%.4f ГГц" % f for f in res["cross_" + lv]))
    log("K(2,40) = %.4f, K(2,45) = %.4f, K(2,50) = %.4f" % (res["k_2.40"], res["k_2.45"], res["k_2.50"]))
    with open(os.path.join(DBG, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    np.savez(os.path.join(DBG, "state.npz"), par=mp.par, mode=mp.mode, cx=cx, cy=cy, good=good, px=px, py=py,
             tab=tab, fine_f=fine_f, fine_k=fine_k, nodes_px=npx, nodes_ij=np.array(keys), d_m=d_m, d_h=d_h,
             zones=np.array([tri[0], tri[1], dig[0], dig[1], y_win, y_txt, xm, ym, x_win]))

    # ---------------------------------------------------------------- 5. наложение на фото
    ox0, oy0, ox1, oy1 = 930, 440, 3660, 2560
    ov = img.crop((ox0, oy0, ox1, oy1))
    dr = ImageDraw.Draw(ov)
    lx, ly = mp.uv2px(*fk2uv(fine_f, fine_k))
    dr.line([(float(a) - ox0, float(b) - oy0) for a, b in zip(lx, ly)], fill=(255, 0, 0), width=1)
    for (x, y) in npx:                                   # найденные узлы сетки
        dr.line([(x - ox0 - 7, y - oy0), (x - ox0 + 7, y - oy0)], fill=(0, 255, 0), width=1)
        dr.line([(x - ox0, y - oy0 - 7), (x - ox0, y - oy0 + 7)], fill=(0, 255, 0), width=1)
    dr.ellipse([xm - ox0 - 9, ym - oy0 - 9, xm - ox0 + 9, ym - oy0 + 9], outline=(0, 255, 255), width=1)
    ov.save(os.path.join(OUT, "overlay.png"))

    # ---------------------------------------------------------------- 6. выпрямленный экран
    u0, u1, v0, v1 = -0.60, 10.065, -0.43, 10.05
    wout = 2400
    # отношение сторон деления берём с фото в центре поля (перспективное сжатие там меньше 0,5 %)
    cxp, cyp = mp.uv2px(np.array([4.5, 5.5, 5.0, 5.0]), np.array([5.0, 5.0, 4.5, 5.5]))
    asp = float(np.hypot(cxp[1] - cxp[0], cyp[1] - cyp[0]) / np.hypot(cxp[3] - cxp[2], cyp[3] - cyp[2]))
    sx = wout / (u1 - u0)
    sy = sx / asp
    hout = int(round((v1 - v0) * sy))
    uo = u0 + (np.arange(wout) + 0.5) / sx
    vo = v1 - (np.arange(hout) + 0.5) / sy
    ug, vg = np.meshgrid(uo, vo)
    sxp, syp = mp.uv2px(ug, vg)
    rx0, ry0 = int(sxp.min()) - 3, int(syp.min()) - 3
    rx1, ry1 = int(sxp.max()) + 4, int(syp.max()) + 4
    out = np.zeros((hout, wout, 3), np.float32)
    for c in range(3):
        out[..., c] = ndi.map_coordinates(A[ry0:ry1, rx0:rx1, c], [syp - ry0, sxp - rx0], order=3, mode="nearest")
    # умеренное повышение контраста: чёрная точка чуть ниже фона, белая точка по ярким деталям, лёгкая гамма
    lum = out.mean(2)
    bp = float(np.percentile(lum, 20)) * 0.55
    wp = float(np.percentile(lum, 99.7))
    o2 = np.clip((out - bp) / (wp - bp), 0, 1) ** 0.92
    scr = Image.fromarray((o2 * 255 + 0.5).astype(np.uint8))
    scr.save(os.path.join(OUT, "screen.png"))
    log("screen.png: %d x %d, отношение сторон деления %.4f, чёрная точка %.1f, белая точка %.1f" % (wout, hout, asp, bp, wp))
    log("Время счёта: %.1f с" % (time.time() - t0))
    return res


if __name__ == "__main__":
    main()
