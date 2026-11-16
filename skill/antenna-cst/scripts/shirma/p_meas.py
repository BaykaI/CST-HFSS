# -*- coding: utf-8 -*-
"""Плакат 900x1900: антенные измерения (вторая редакция)."""
import sys, math
import numpy as np
sys.path.insert(0, r'C:\WORK\shirma')
from lib import *

d = Doc(900, 1900)
d.rect(0, 0, 900, 1900, fill=WHITE)
header(d, 'АНТЕННЫЕ ИЗМЕРЕНИЯ', 'Согласование, диаграмма направленности, поляризация, условия измерений', 66)
X0, CW = 40, 820
C2 = '#F57C00'      # вторая кривая на графиках


def M_(s):
    return '$' + s + '$'


def mfit(cx, cy, tex, size, wmax, fill=NAVY, anchor='m'):
    w = tw(tex, size)
    if w > wmax:
        size *= wmax / w
    return d.text(cx, cy, tex, size, fill=fill, anchor=anchor, valign='mid')


def clip_open(x, y, w, h):
    cid = d.uid('cp')
    d.defs.append('<clipPath id="%s"><rect x="%.2f" y="%.2f" width="%.2f" height="%.2f"/></clipPath>' % (cid, x, y, w, h))
    d.add('<g clip-path="url(#%s)">' % cid)


# ================= 1. Согласование
y0 = 240
H1 = 394
yc = card(d, X0, y0, CW, H1, '1', 'Согласование антенны с линией передачи')
# три формулы в строку
fl = [('Коэффициент отражения', r'\Gamma=\dfrac{Z_2-Z_1}{Z_2+Z_1}',
       ['Z₁ – волновое сопротивление линии,', 'Z₂ – входное сопротивление антенны']),
      ('Он же в децибелах', r'|S_{11}|=20\lg|\Gamma|',
       ['модуль коэффициента отражения', 'в логарифмическом масштабе']),
      ('Коэффициент стоячей волны по напряжению', r'K_{\mathrm{ст}U}=\dfrac{1+|\Gamma|}{1-|\Gamma|}',
       ['отношение максимума напряжения', 'в линии к минимуму'])]
fw = (CW - 24 - 2 * 12) / 3
for i, (t, fx, leg) in enumerate(fl):
    fx0 = X0 + 12 + i * (fw + 12)
    tile(d, fx0, yc + 10, fw, 112, t)
    mfit(fx0 + fw / 2, yc + 10 + 56, M_(fx), 16.5 if i != 1 else 18, fw - 30)
    for j, l in enumerate(leg):
        d.text(fx0 + fw / 2, yc + 10 + 89 + j * 14, l, d.fit(l, fw - 16, 11.5), 'r', GREY, 'm')
# узкая таблица слева
ty = yc + 132
rows = []
for v in (1.0, 1.1, 1.2, 1.3, 1.5, 1.7, 2.0, 2.5, 3.0, 5.0):
    g = (v - 1) / (v + 1)
    rows.append([fnum(v, 1), fnum(g, 3), '−∞' if g == 0 else fnum(20 * math.log10(g), 1), fnum(100 * g * g, 1),
                 fnum(abs(-10 * math.log10(1 - g * g)), 2)])
tend = ptable(d, X0 + 12, ty, [62, 62, 74, 84, 84], [r'$K_{\mathrm{ст}U}$', '|Г|', '|S₁₁|, дБ', 'Отраж., %', 'Потери, дБ'], rows,
              rh=18.6, fs=12.5, hh=24)
# график КСВН справа, частота в долях f0
gx, gy, gw, gh = 478, ty + 10, 356, 146
fr = np.linspace(0.9, 1.1, 401)
eps = 0.131
xx = (fr - 1.0) / 0.05
q = (eps * (2 * xx ** 2 - 1)) ** 2 + 0.045 ** 2
G = np.sqrt(q / (1 + q))
V = (1 + G) / (1 - G)
X, Y = axes(d, gx, gy, gw, gh, (0.9, 1.1), (1, 3), [0.9, 0.95, 1.0, 1.05, 1.1], [1, 1.5, 2, 2.5, 3], fs=12, xfmt='%.2f',
            yfmt='%.1f')
d.text(gx + gw / 2, gy + gh + 31, 'Относительная частота f/f₀', 12.5, 'sb', INK, 'm')
d.text(gx - 40, gy + gh / 2, r'$K_{\mathrm{ст}U}$', 15, 'r', INK, 'm', rot=-90, check=False)
inb = fr[V <= 2.0]
f1, f2 = inb.min(), inb.max()
d.line(gx, Y(2), gx + gw, Y(2), stroke=RED, sw=1.3, dash='7 4')
d.text(gx + 5, Y(2) + 16, r'$K_{\mathrm{ст}U}=2$', 13.5, 'r', RED)
for fv in (f1, f2):
    d.line(X(fv), gy, X(fv), gy + gh, stroke=NAVY, sw=1, dash='4 4')
clip_open(gx, gy, gw, gh)
d.path(polyline_d([(X(a), Y(b)) for a, b in zip(fr, V) if b <= 3.4]), stroke=BLUE, sw=2.8)
d.add('</g>')
d.rect(gx, gy, gw, gh, stroke=INK, sw=1)
d.arrow(X(f1), Y(2.66), X(f2), Y(2.66), stroke=NAVY, sw=1.1, both=True)
d.text((X(f1) + X(f2)) / 2, Y(2.66) - 5, 'рабочая полоса', 12, 'sb', NAVY, 'm')
d.text(X(1.0), Y(1.62), 'минимумы внутри полосы', 11.5, 'i', GREY, 'm')
d.text(gx + gw / 2, gy + gh + 52, r'Полоса по уровню $K_{\mathrm{ст}U}\leq 2$ составляет ' + fnum(100 * (f2 - f1), 1) + r' % от $f_0$',
       13, 'r', NAVY, 'm')

# ================= 2. ДН
y0 = 240 + H1 + 14
H2 = 416
yc = card(d, X0, y0, CW, H2, '2', 'Диаграмма направленности и коэффициент усиления')
th_ = np.linspace(-90, 90, 3601)
u = np.sin(np.radians(th_))


def pat(Dl):
    return 20 * np.log10(np.maximum(np.abs(np.sinc(Dl * u)), 1e-6))


def hpbw(P):
    k = np.where((P[:-1] >= -3.0) & (P[1:] < -3.0) & (th_[:-1] >= 0))[0][0]
    return 2 * (th_[k] + (th_[k + 1] - th_[k]) * (P[k] + 3.0) / (P[k] - P[k + 1]))


DN, DW = 8.0, 2.0
PN, PW = pat(DN), pat(DW)
hN, hW = hpbw(PN), hpbw(PW)
i0 = np.argmin(np.abs(u - 1.4303 / DN))
sll = PN[i0 - 40:i0 + 40].max()
print('HPBW', hN, hW, 'k', hN * DN, hW * DW, 'SLL', sll)
gx, gy, gw, gh = 118, yc + 24, 420, 262
X, Y = axes(d, gx, gy, gw, gh, (-90, 90), (-40, 0), [-90, -60, -30, 0, 30, 60, 90], [-40, -30, -20, -10, 0], fs=12)
d.text(gx + gw / 2, gy + gh + 31, 'Угол θ, градусы', 12.5, 'sb', INK, 'm')
d.text(gx - 46, gy + gh / 2, 'F(θ), дБ', 12.5, 'sb', INK, 'm', rot=-90, check=False)
d.line(gx, Y(-3), gx + gw, Y(-3), stroke=RED, sw=1.2, dash='7 4')
d.line(gx, Y(sll), gx + gw, Y(sll), stroke=GREY, sw=1, dash='3 4')
clip_open(gx, gy, gw, gh)
d.path(polyline_d([(X(a), Y(max(b, -70))) for a, b in zip(th_, PW)]), stroke=C2, sw=2.4)
d.path(polyline_d([(X(a), Y(max(b, -70))) for a, b in zip(th_, PN)]), stroke=BLUE, sw=2.6)
d.add('</g>')
d.rect(gx, gy, gw, gh, stroke=INK, sw=1)


def note(x, y, lines, cols, anchor='l', fs=12):
    wmax = max(tw(l, fs, 'sb') for l in lines)
    x0 = x if anchor == 'l' else x - wmax
    d.rect(x0 - 3, y - fs, wmax + 6, fs * 1.22 * len(lines) + 4, 2, fill=WHITE, op=0.94)
    for i, (l, c) in enumerate(zip(lines, cols)):
        d.text(x, y + i * fs * 1.22, l, fs, 'sb', c, anchor)


note(gx + 6, Y(-3) - 5, ['−3 дБ, половина мощности'], [RED])
note(gx + gw - 6, Y(sll) - 6, ['ξ = ' + fnum(sll, 1) + ' дБ'], [GREY], 'r')
# ширины главного лепестка, без чисел
W2 = r'$2\theta_{0{,}5\mathrm{р}}$'
d.arrow(X(hN / 2) + 22, Y(-1.6), X(hN / 2) + 1, Y(-1.6), stroke=BLUE, sw=1.1)
note(X(hN / 2) + 26, Y(-1.6) + 5, [W2], [BLUE], fs=15)
d.arrow(X(-hW / 2) - 22, Y(-3) + 14, X(-hW / 2) - 1, Y(-3) + 1.5, stroke=C2, sw=1.1)
note(X(-hW / 2) - 25, Y(-3) + 23, [W2], ['#C45F00'], 'r', fs=15)
# легенда
ly = gy + gh + 54
d.line(gx + 4, ly, gx + 40, ly, stroke=BLUE, sw=2.6)
d.text(gx + 47, ly + 4.2, 'раскрыв L = 8λ, узкий луч', 12, 'r', INK)
d.line(gx + 226, ly, gx + 262, ly, stroke=C2, sw=2.4)
d.text(gx + 269, ly + 4.2, 'раскрыв L = 2λ, широкий', 12, 'r', INK)
d.text(gx + gw / 2, ly + 25, 'Синфазный равноамплитудный раскрыв, нормировка к максимуму', 11.5, 'i', GREY, 'm')
# правая колонка
rx, rw = 562, 286
tl = [('Ширина главного лепестка',
       r'2\theta_{0{,}5\mathrm{р}}\approx 51^{\circ}\,\dfrac{\lambda}{L}',
       ['по уровню половинной мощности (−3 дБ),', 'L – размер раскрыва, λ – длина волны']),
      ('Коэффициент направленного действия',
       r'D=\dfrac{\Pi_{\max}}{\Pi_{\mathrm{изотр}}}=\dfrac{4\pi}{\oint F^{2}(\theta,\varphi)\,d\Omega}',
       ['Π – плотность потока мощности антенны и изотропного', 'излучателя, коэффициент усиления G = ηD']),
      ('Уровень боковых лепестков',
       r'\xi=20\lg\dfrac{F_{\mathrm{бок}}}{F_{\max}}',
       ['синфазный равноамплитудный раскрыв, ξ = −13,3 дБ,', 'спад амплитуды к краям снижает ξ и расширяет луч'])]
ty = yc + 10
hh = (H2 - 44 - 20 - 14) / 3
for t, fx, leg in tl:
    tile(d, rx, ty, rw, hh, t)
    mfit(rx + rw / 2, ty + 57, M_(fx), 16, rw - 22)
    d.text(rx + rw / 2, ty + hh - 22, leg[0], d.fit(leg[0], rw - 16, 11.5), 'r', GREY, 'm')
    d.text(rx + rw / 2, ty + hh - 8, leg[1], d.fit(leg[1], rw - 16, 11.5), 'r', GREY, 'm')
    ty += hh + 7

# ================= 3. Поляризация
y0 = y0 + H2 + 14
H3 = 302
yc = card(d, X0, y0, CW, H3, '3', 'Поляризация')
# --- эллипс поляризации
ex, ey = 176, yc + 102
a_, b_, tau = 96, 50, -28
ct, st = math.cos(math.radians(tau)), math.sin(math.radians(tau))


def ep(t):
    px, py = a_ * math.cos(t), b_ * math.sin(t)
    return ex + px * ct - py * st, ey + px * st + py * ct


d.arrow(ex - 114, ey, ex + 120, ey, stroke=GREY, sw=1, head=6)
d.arrow(ex, ey + 88, ex, ey - 90, stroke=GREY, sw=1, head=6)
d.text(ex + 118, ey + 16, 'x', 13, 'i', GREY, 'r', check=False)
d.text(ex + 8, ey - 82, 'y', 13, 'i', GREY, check=False)
d.ellipse(ex, ey, a_, b_, tau, stroke=BLUE, sw=3)
d.line(ex - a_ * ct, ey - a_ * st, ex + a_ * ct, ey + a_ * st, stroke=NAVY, sw=1.3, dash='6 4')
d.line(ex + b_ * st, ey - b_ * ct, ex - b_ * st, ey + b_ * ct, stroke=NAVY, sw=1.3, dash='6 4')
d.line(ex, ey, ex + a_ * ct, ey + a_ * st, stroke=NAVY, sw=2.6)
d.line(ex, ey, ex + b_ * st, ey - b_ * ct, stroke=C2, sw=2.6)
d.text(ex + a_ * 0.8 * ct - 14, ey + a_ * 0.8 * st - 9, 'a', 18, 'bi', NAVY, check=False)
d.text(ex + b_ * 0.55 * st - 17, ey - b_ * 0.55 * ct + 4, 'b', 18, 'bi', '#C45F00', check=False)
d.path('M%.2f %.2f A62 62 0 0 0 %.2f %.2f' % (ex + 62, ey, ex + 62 * ct, ey + 62 * st), stroke=GREY, sw=1)
d.text(ex + 68, ey - 11, 'τ', 15, 'i', GREY, check=False)
t0 = math.radians(205)
vx, vy = ep(t0)
d.arrow(ex, ey, vx, vy, stroke=RED, sw=2.4, head=9)
d.text(vx - 20, vy + 4, 'E', 17, 'bi', RED, check=False)
t1, t2 = math.radians(238), math.radians(262)
pts = [ep(t1 + (t2 - t1) * i / 12) for i in range(13)]
off = [(x + (x - ex) * 0.13, y + (y - ey) * 0.13) for x, y in pts]
d.path(polyline_d(off[:-1]), stroke=RED, sw=1.8)
d.arrow(off[-3][0], off[-3][1], off[-1][0], off[-1][1], stroke=RED, sw=1.8, head=8)
for j, l in enumerate(['E – вектор напряжённости электрического поля,',
                       'за период его конец обходит эллипс,',
                       'a – большая полуось, b – малая полуось,',
                       'τ – угол наклона эллипса']):
    d.text(ex, yc + 206 + j * 15, l, d.fit(l, 262, 11.5, 'r'), 'r', GREY, 'm')
# --- коэффициент эллиптичности и виды поляризации
mx, mw = 316, 228
tile(d, mx, yc + 10, mw, 84, 'Коэффициент эллиптичности')
mfit(mx + mw / 2, yc + 10 + 55, M_(r'K_{\mathrm{э}}=\dfrac{b}{a},\quad 0\leq K_{\mathrm{э}}\leq 1'), 16, mw - 24)
ks = [0.0, 0.3, 0.6, 0.8, 1.0]
ry0 = yc + 104
px0 = mx + 46
pitch = (mw - 46 - 22) / 4.0
d.text(mx + 4, ry0 + 28, 'вид', 11.5, 'r', GREY)
d.text(mx + 4, ry0 + 64, 'Kэ', 12.5, 'sb', NAVY)
for i, k in enumerate(ks):
    cx_ = px0 + i * pitch
    if k == 0:
        d.line(cx_ - 16, ry0 + 24, cx_ + 16, ry0 + 24, stroke=BLUE, sw=2.6)
    else:
        d.ellipse(cx_, ry0 + 24, 16, 16 * k, stroke=BLUE, sw=2.4)
    d.text(cx_, ry0 + 64, fnum(k, 1) if 0 < k < 1 else ('0' if k == 0 else '1'), 12.5, 'sb', NAVY, 'm')
d.line(mx, ry0 + 46, mx + mw, ry0 + 46, stroke='#D5E3F3', sw=0.8)
d.line(mx, ry0 + 72, mx + mw, ry0 + 72, stroke='#D5E3F3', sw=0.8)
# подписи видов поляризации
yl_ = ry0 + 90
d.text(px0, yl_, 'линейная', 11.5, 'sb', BLUE, 'm')
d.path('M%.2f %.2f v5 h%.2f v-5' % (px0 + pitch - 14, ry0 + 76, 2 * pitch + 28), stroke=BLUE, sw=1)
d.text(px0 + 2 * pitch, yl_ + 15, 'эллиптическая', 11.5, 'sb', BLUE, 'm')
d.text(px0 + 4 * pitch, yl_, 'круговая', 11.5, 'sb', BLUE, 'm')
for j, l in enumerate(['по направлению вращения вектора E', 'поляризация правая или левая']):
    d.text(mx + mw / 2, yc + 236 + j * 15, l, d.fit(l, mw, 11.5, 'r'), 'r', GREY, 'm')
# --- таблица потерь
px_ = 558
pw_ = 290
d.text(px_ + 8, yc + 28, 'Поляризационные потери', 14, 'sb', NAVY)
prow = [['Обе линейные, угол между ними ψ', '$-20\lg\cos\psi$'],
        ['Обе линейные, ψ = 45°', '3 дБ'],
        ['Обе линейные, ψ = 90°', 'развязка'],
        ['Линейная и круговая', '3 дБ'],
        ['Круговые, вращение в одну сторону', '0 дБ'],
        ['Круговые, вращение в разные стороны', 'развязка']]
pe = ptable(d, px_, yc + 32, [pw_ - 86, 86], ['Поляризации двух антенн', 'Потери'], prow, rh=23, fs=12, hh=22,
            align=['l', 'r'], bold=(1,))
d.para(px_ + 6, pe + 20, pw_ - 10,
       'Развязка ортогональных поляризаций в теории бесконечна, на практике 20…30 дБ.', 11.5, 'i', GREY, lead=1.3)

# ================= 4. Условия измерений
y0 = y0 + H3 + 14
H4 = 1754 - y0
yc = card(d, X0, y0, CW, H4, '4', 'Условия измерений')
zx0, zx1, zy0, zh_ = 64, 372, yc + 12, 116
b1, b2 = 168, 258
zc = zy0 + zh_ / 2 + 8
d.rect(zx0 + 14, zc - 34, 8, 68, 2, fill=NAVY)
d.arrow(zx0 + 4, zc - 34, zx0 + 4, zc + 34, stroke=GREY, sw=0.9, both=True, head=5)
d.text(zx0 - 4, zc + 5, 'L', 14, 'bi', NAVY, 'm', check=False)
clip_open(zx0 + 22, zy0 + 34, zx1 - zx0 - 22, zh_ - 36)
for i, xr_ in enumerate(np.linspace(zx0 + 34, zx1 - 12, 15)):
    t_ = i / 14.0
    sg = 15 * (1 - t_) ** 2.2 + 0.2
    hh_ = 34 + 10 * t_
    d.path('M%.2f %.2f Q%.2f %.2f %.2f %.2f' % (xr_ - sg, zc - hh_, xr_ + sg, zc, xr_ - sg, zc + hh_), stroke=BLUE, sw=1.4, op=0.85)
d.add('</g>')
d.line(b1, zy0, b1, zy0 + zh_ + 6, stroke=NAVY, sw=1, dash='4 3')
d.line(b2, zy0, b2, zy0 + zh_ + 6, stroke=NAVY, sw=1, dash='4 3')
for xc_, l1, l2 in (((zx0 + 22 + b1) / 2, 'ближняя зона', 'Френеля'), ((b1 + b2) / 2, 'промежуточная', 'зона'),
                    ((b2 + zx1) / 2, 'дальняя зона', 'Фраунгофера')):
    d.text(xc_, zy0 + 12, l1, 11, 'sb', NAVY, 'm')
    d.text(xc_, zy0 + 26, l2, 11, 'sb', NAVY, 'm')
d.text(b1, zy0 + zh_ + 26, M_(r'0{,}62\sqrt{L^{3}/\lambda}'), 13.5, fill=NAVY, anchor='m')
d.text(b2, zy0 + zh_ + 26, M_(r'2L^{2}/\lambda'), 13.5, fill=NAVY, anchor='m')
d.arrow(zx0 + 22, zy0 + zh_ + 6, zx1, zy0 + zh_ + 6, stroke=GREY, sw=0.9, head=5)
d.text(zx1 - 2, zy0 + zh_ + 24, 'R', 13, 'i', GREY, 'r')
fy = zy0 + zh_ + 38
fh = yc + H4 - 44 - 10 - fy
tile(d, 52, fy, 330, fh, 'Дальняя зона и преобразование Фурье')
fyc = fy + 30 + (fh - 30 - 46) / 2
mfit(52 + 52, fyc, M_(r'R\geq\dfrac{2L^{2}}{\lambda}'), 18, 84)
d.line(52 + 102, fyc - 22, 52 + 102, fyc + 22, stroke='#D5E3F3', sw=1)
# f(θ) = ∫ от −L/2 до L/2 E(x)·exp(jkx·sinθ) dx, пределы над и под знаком интеграла
FS = 16
parts_l = M_(r'f(\theta)=')
parts_r = M_(r'E(x)\,e^{\,jkx\,\sin\theta}\,dx')
w_l, w_i, w_r = tw(parts_l, FS), 10.0, tw(parts_r, FS)
fx_ = 52 + 218 - (w_l + 4 + w_i + 4 + w_r) / 2
bb = d.text(fx_, fyc, parts_l, FS, fill=NAVY, valign='mid')
xi = bb[2] + 4
bi = d.text(xi, fyc, M_(r'\int'), 30, fill=NAVY, valign='mid', check=False)
d.text((bi[0] + bi[2]) / 2 + 3, bi[1] - 2, M_(r'L/2'), 10.5, fill=NAVY, anchor='m', check=False)
d.text((bi[0] + bi[2]) / 2 - 3, bi[3] + 9, M_(r'-L/2'), 10.5, fill=NAVY, anchor='m', check=False)
d.text(bi[2] + 4, fyc, parts_r, FS, fill=NAVY, valign='mid')
for j, l in enumerate(['L – наибольший размер антенны, λ – длина волны, k = 2π/λ,',
                       'f(θ) – ДН в дальней зоне, преобразование Фурье поля E(x)',
                       'в раскрыве. По полю в ближней зоне ДН находят так же']):
    yy = fy + fh - 38 + j * 14
    d.text(52 + 165, yy, l, d.fit(l, 312, 11.5), 'r', GREY, 'm')

# камера
kx, ky, kw, kh = 404, yc + 14, 444, 176
d.rect(kx, ky, kw, kh, 3, fill=WHITE, stroke=NAVY, sw=3)
ps = 13
pyr = '#5C9BD8'
nx = int((kw - 6) // ps)
for i in range(nx):
    xa = kx + 3 + (kw - 6 - nx * ps) / 2 + i * ps
    d.poly([(xa, ky + 2), (xa + ps, ky + 2), (xa + ps / 2, ky + 2 + ps * 1.25)], fill=pyr)
    d.poly([(xa, ky + kh - 2), (xa + ps, ky + kh - 2), (xa + ps / 2, ky + kh - 2 - ps * 1.25)], fill=pyr)
ny = int((kh - 6 - 2 * ps * 1.25) // ps)
for i in range(ny):
    ya = ky + 3 + ps * 1.25 + (kh - 6 - 2 * ps * 1.25 - ny * ps) / 2 + i * ps
    d.poly([(kx + 2, ya), (kx + 2, ya + ps), (kx + 2 + ps * 1.25, ya + ps / 2)], fill=pyr)
    d.poly([(kx + kw - 2, ya), (kx + kw - 2, ya + ps), (kx + kw - 2 - ps * 1.25, ya + ps / 2)], fill=pyr)
my = ky + kh / 2 - 8
flo = ky + kh - 2 - ps * 1.25
hx = kx + 78
d.rect(hx - 2.5, my, 5, flo - my, fill=NAVY)
d.poly([(hx - 14, my - 6), (hx + 2, my - 6), (hx + 26, my - 19), (hx + 26, my + 19), (hx + 2, my + 6), (hx - 14, my + 6)], fill=BLUE)
d.poly([(hx - 15, flo), (hx + 15, flo), (hx + 5, flo - 9), (hx - 5, flo - 9)], fill=NAVY)
waves(d, hx + 26, my, 14, 4, 11, 0, 30, CYAN, 1.8)
axx = kx + kw - 96
d.rect(axx - 3, my + 10, 6, flo - my - 22, fill=NAVY)
d.rect(axx - 30, flo - 12, 60, 12, 3, fill=NAVY)
d.rect(axx - 6, my - 28, 9, 56, 2, fill=BLUE)
d.rect(axx + 3, my - 5, 14, 10, 1, fill=NAVY)
d.path('M%.2f %.2f A26 7 0 1 0 %.2f %.2f' % (axx + 22, flo - 22, axx + 26, flo - 16), stroke=AMBER, sw=1.8)
d.poly([(axx + 30, flo - 21), (axx + 20, flo - 19), (axx + 26, flo - 12)], fill=AMBER)
d.arrow(hx + 76, my, axx - 12, my, stroke=GREY, sw=1, both=True, dash='5 4')
d.text((hx + 76 + axx - 12) / 2, my - 7, 'R, дальняя зона', 12, 'i', GREY, 'm')
d.text(hx + 22, my - 36, 'вспомогательная антенна', 11.5, 'sb', NAVY, 'm')
d.text(axx, my - 36, 'исследуемая антенна', 11.5, 'sb', NAVY, 'm')
d.text(axx - 44, flo - 20, 'опорно-поворотное', 11, 'r', '#B36B00', 'r')
d.text(axx - 44, flo - 7, 'устройство', 11, 'r', '#B36B00', 'r')
d.text(kx + kw / 2 - 92, flo - 5, 'поглотитель', 11, 'r', GREY, 'm')
vx_, vy_, vw_, vh_ = kx + kw / 2 - 62, ky + kh + 16, 124, 56
d.path('M%.2f %.2f V%.2f H%.2f' % (hx, flo + 14, vy_ + vh_ / 2, vx_), stroke=NAVY, sw=2)
d.path('M%.2f %.2f V%.2f H%.2f' % (axx, flo + 14, vy_ + vh_ / 2, vx_ + vw_), stroke=NAVY, sw=2)
d.rect(vx_, vy_, vw_, vh_, 5, fill=NAVY)
d.rect(vx_ + 8, vy_ + 8, 66, vh_ - 16, 2, fill='#0A2A55', stroke=CYAN, sw=0.8)
tr = [(vx_ + 10 + i * 2.0, vy_ + 22 + 14 * (1 - math.exp(-((i - 16) / 5.0) ** 2)) - 6) for i in range(32)]
d.path(polyline_d(tr), stroke=CYAN, sw=1.4)
for i in range(2):
    for j in range(3):
        d.circle(vx_ + 86 + j * 13, vy_ + 18 + i * 22, 3.6, fill=CYAN if (i + j) % 2 else '#8FB8E8')
d.text(vx_ + vw_ / 2, vy_ + vh_ + 16, 'векторный анализатор цепей', 12, 'sb', NAVY, 'm')
d.text(vx_ - 10, vy_ + vh_ / 2 - 7, 'порт 1', 11, 'r', GREY, 'r')
d.text(vx_ + vw_ + 10, vy_ + vh_ / 2 - 7, 'порт 2', 11, 'r', GREY)
d.text(kx + kw / 2, yc + H4 - 44 - 10, 'Поглотитель убирает отражения от стен, остаётся прямая волна',
       11.5, 'i', GREY, 'm')

footer(d, 1766, 100)
for b in d.check():
    print(b)
fn = d.save(r'C:\WORK\shirma\out\Плакат_3_Антенные_измерения_900x1900.svg')
render(fn, r'C:\WORK\shirma\out\prev_meas.png', 900, 1900, 1.0)
render(fn, r'C:\WORK\shirma\out\prev_meas_a.png', 900, 1900, 2.0, (0, 220, 900, 850))
render(fn, r'C:\WORK\shirma\out\prev_meas_b.png', 900, 1900, 2.0, (0, 1050, 900, 850))
