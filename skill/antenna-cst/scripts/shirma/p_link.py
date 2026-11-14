# -*- coding: utf-8 -*-
"""Плакат 900x1900: расчёт радиолинии (вторая редакция)."""
import sys, math
sys.path.insert(0, r'C:\WORK\shirma')
from lib import *

# ---------------- расчёт примера (промежуточные значения округлены до 0,1, чтобы цепочка сходилась)
f = 12.0; R = 38000.0; Ptx_W = 100.0; Lf = 1.0; Gtx = 33.0; Ladd = 1.5
D = 0.9; eta = 0.6; T = 120.0; B = 36e6; CNreq = 8.0
lam = 299.792458 / f                      # мм
Ptx = 10 * math.log10(Ptx_W)
EIRP = Ptx - Lf + Gtx
L0 = round(92.45 + 20 * math.log10(R) + 20 * math.log10(f), 1)
Grx = round(10 * math.log10(eta * (math.pi * D / (lam / 1000)) ** 2), 1)
Prx = EIRP - L0 - Ladd + Grx
N = round(-228.6 + 10 * math.log10(T) + 10 * math.log10(B), 1)
CN = Prx - N
M = CN - CNreq
thr = N + CNreq
print('lam %.2f EIRP %.1f L0 %.2f Grx %.2f Prx %.2f N %.2f CN %.2f M %.2f' % (lam, EIRP, L0, Grx, Prx, N, CN, M))

d = Doc(900, 1900)
d.rect(0, 0, 900, 1900, fill=WHITE)
header(d, 'РАСЧЁТ РАДИОЛИНИИ', 'Энергетический бюджет от передатчика до приёмника')
X0, CW = 40, 820
GAIN = '#0277BD'
LOSS = '#C2410C'


def M_(s):
    return '$' + s + '$'


def mfit(cx, cy, tex, size, wmax, fill=NAVY):
    w = tw(tex, size)
    if w > wmax:
        size *= wmax / w
    return d.text(cx, cy, tex, size, fill=fill, anchor='m', valign='mid')


def rack(x, y, w, h, name):
    d.rect(x, y, w, h, 7, fill=WHITE, stroke=BLUE, sw=2.4)
    d.rect(x + 9, y + 9, w - 18, 17, 3, fill=BLUE)
    d.path(polyline_d([(x + 14 + i * 1.5, y + 17.5 - 5 * math.sin(i / 3.2)) for i in range(int((w - 28) / 1.5))]),
           stroke=WHITE, sw=1.4)
    d.text(x + w / 2, y + 45, name, d.fit(name, w - 12, 14, 'sb'), 'sb', NAVY, 'm')
    for i in range(4):
        d.circle(x + 16 + i * 11, y + h - 13, 3, fill=CYAN if i % 2 == 0 else '#B5D2F0')


# ================= 1. Схема
y0 = 240
yc = card(d, X0, y0, CW, 306, '1', 'Схема радиолинии', 'что входит в расчёт')
cy = yc + 118
TXD, RXD = 262, 652
# луч: расходится, приёмная антенна перехватывает малую часть
bx0, bx1, hw0, hw1 = TXD + 26, RXD + 8, 12, 74
g = d.lingrad([(0, CYAN, 0.42), (1, CYAN, 0.06)], bx0, 0, bx1, 0, 'userSpaceOnUse')
d.poly([(bx0, cy - hw0), (bx1, cy - hw1), (bx1, cy + hw1), (bx0, cy + hw0)], fill=g)
src = bx0 - 62
for i in range(8):
    r = 104 + i * 44
    hw = hw0 + (hw1 - hw0) * (src + r - bx0) / (bx1 - bx0)
    a_ = math.asin(min(hw / r, 0.99))
    d.path('M%.2f %.2f A%.2f %.2f 0 0 1 %.2f %.2f' % (src + r * math.cos(a_), cy - r * math.sin(a_), r, r,
                                                     src + r * math.cos(a_), cy + r * math.sin(a_)),
           stroke=BRIGHT, sw=2.0, op=0.95 - i * 0.09)
rack(54, cy - 40, 100, 80, 'Передатчик')
d.line(154, cy, TXD - 26, cy, stroke=NAVY, sw=4)
dish(d, TXD, cy, 46, 0, mh=74)
rack(746, cy - 40, 100, 80, 'Приёмник')
d.line(RXD + 26, cy, 746, cy, stroke=NAVY, sw=4)
dish(d, RXD, cy, 46, 180, mh=74)
# размер R
ry = yc + 18
d.arrow(TXD + 6, ry, RXD - 6, ry, stroke=GREY, sw=1.1, both=True)
wR = tw('расстояние R', 13, 'i')
d.rect((TXD + RXD) / 2 - wR / 2 - 6, ry - 9, wR + 12, 18, fill=WHITE)
d.text((TXD + RXD) / 2, ry + 4.5, 'расстояние R', 13, 'i', GREY, 'm')
d.text(452, cy + 70, 'плотность потока падает как 1/R²', 12.5, 'i', NAVY, 'm')
# скобка ЭИИМ
d.path('M54 %.2f v-9 h254 v9' % (cy - 58), stroke=AMBER, sw=1.8)
d.text(181, cy - 73, 'ЭИИМ', 14.5, 'b', '#B36B00', 'm')
# подписи параметров
cols = [(104, r'P_{\mathrm{пер}}', 'мощность', 'передатчика'),
        (192, r'L_{\mathrm{ф}}', 'потери', 'в фидере'),
        (278, r'G_{\mathrm{пер}}', 'усиление', 'антенны'),
        (462, r'L_0,\ L_{\mathrm{доп}}', 'потери в свободном пространстве', 'и дополнительные'),
        (640, r'G_{\mathrm{пр}}', 'усиление', 'антенны'),
        (790, r'T,\ B', 'шумовая температура', 'и полоса')]
yb = cy + 100
for x, sym, a, b in cols:
    d.text(x, yb, M_(sym), 21, fill=NAVY, anchor='m')
    d.text(x, yb + 19, a, 11.5, 'r', GREY, 'm')
    d.text(x, yb + 33, b, 11.5, 'r', GREY, 'm')

# ================= 2. Формулы
y0 = 560
yc = card(d, X0, y0, CW, 428, '2', 'Основные соотношения', 'уровни в дБВт, потери и усиления в дБ')
cw_, ch_ = 257, 178
cells = [
    ('Уравнение передачи (Фрииса)',
     [r'P_{\mathrm{пр}}=P_{\mathrm{пер}}G_{\mathrm{пер}}G_{\mathrm{пр}}\left(\dfrac{\lambda}{4\pi R}\right)^{2}',
      r'P_{\mathrm{пр}}=\mathrm{ЭИИМ}-L_0-L_{\mathrm{доп}}+G_{\mathrm{пр}}'],
     ['сверху в разах, снизу то же', 'самое в децибелах']),
    ('Потери в свободном пространстве',
     [r'L_0=\left(\dfrac{4\pi R}{\lambda}\right)^{2}',
      r'L_0=92{,}45+20\lg R_{\mathrm{км}}+20\lg f_{\mathrm{ГГц}}'],
     ['вдвое дальше или вдвое выше', 'частота, плюс 6 дБ потерь']),
    ('Излучаемая мощность, ЭИИМ',
     [r'\mathrm{ЭИИМ}=P_{\mathrm{пер}}-L_{\mathrm{ф}}+G_{\mathrm{пер}}',
      r'P\,[\mathrm{дБВт}]=10\lg P\,[\mathrm{Вт}]'],
     ['эквивалентная изотропно', 'излучаемая мощность, дБВт']),
    ('Усиление зеркальной антенны',
     [r'G=\eta\left(\dfrac{\pi D}{\lambda}\right)^{2}',
      r'G\,[\mathrm{дБи}]=10\lg G'],
     ['D диаметр зеркала, η коэффициент', 'использования, обычно 0,55…0,70']),
    ('Мощность шума',
     [r'N=kTB',
      r'N=-228{,}6+10\lg T+10\lg B'],
     ['k = 1,38·10⁻²³ Дж/К, T шумовая', 'температура, К; B полоса, Гц']),
    ('Несущая/шум и запас',
     [r'C/N=P_{\mathrm{пр}}-N',
      r'M=C/N-(C/N)_{\mathrm{треб}}'],
     ['M > 0, связь есть. Запас тратится', 'на дождь и замирания']),
]
for i, (title, fs, leg) in enumerate(cells):
    cx0 = X0 + 12 + (i % 3) * (cw_ + 12.5)
    cy0 = yc + 10 + (i // 3) * (ch_ + 10)
    tile(d, cx0, cy0, cw_, ch_, title)
    big = r'\dfrac' in fs[0]
    mfit(cx0 + cw_ / 2, cy0 + (66 if big else 60), M_(fs[0]), 19, cw_ - 22)
    mfit(cx0 + cw_ / 2, cy0 + (114 if big else 100), M_(fs[1]), 17, cw_ - 22, fill=DEEP)
    d.text(cx0 + cw_ / 2, cy0 + ch_ - 25, leg[0], d.fit(leg[0], cw_ - 20, 11.5), 'r', GREY, 'm')
    d.text(cx0 + cw_ / 2, cy0 + ch_ - 11, leg[1], d.fit(leg[1], cw_ - 20, 11.5), 'r', GREY, 'm')

# ================= 3. Диаграмма уровней
y0 = 1002
yc = card(d, X0, y0, CW, 456, '3', 'Диаграмма уровней', 'спутник на ГСО, линия вниз, 12 ГГц')
gx, gy, gw, gh = 128, yc + 68, 444, 274
X, Y = axes(d, gx, gy, gw, gh, (0, 6), (-180, 80), [], [-160, -120, -80, -40, 0, 40, 80], fs=12)
d.text(gx - 58, gy + gh / 2, 'Уровень сигнала, дБВт', 13, 'sb', INK, 'm', rot=-90, check=False)
for i in range(1, 6):
    d.line(X(i), gy, X(i), gy + gh, stroke='#D5E3F3', sw=0.6, dash='3 4')
levels = [Ptx, Ptx - Lf, EIRP, EIRP - L0, EIRP - L0 - Ladd, Prx]
caps = [('выход', 'передатчика'), ('после', 'фидера'), ('излучено,', 'ЭИИМ'), ('после', 'трассы'),
        ('после', 'атмосферы'), ('вход', 'приёмника')]
chg = [(r'-L_{\mathrm{ф}}', -Lf), (r'+G_{\mathrm{пер}}', Gtx), (r'-L_0', -L0), (r'-L_{\mathrm{доп}}', -Ladd),
       (r'+G_{\mathrm{пр}}', Grx)]
# шум и порог
d.line(gx, Y(thr), gx + gw, Y(thr), stroke=AMBER, sw=1.4, dash='7 4')
d.line(gx, Y(N), gx + gw, Y(N), stroke=RED, sw=1.4, dash='7 4')
d.text(gx + 8, Y(thr) - 5, 'порог приёма ' + fnum(thr, 1), 12, 'sb', '#B36B00')
d.text(gx + 8, Y(N) + 15, 'шум приёмника N = ' + fnum(N, 1), 12, 'sb', RED)
# изменения на границах
for i, (sym, dv) in enumerate(chg):
    xb = X(i + 1)
    col = GAIN if dv > 0 else LOSS
    ya, yb_ = Y(levels[i]), Y(levels[i + 1])
    if abs(yb_ - ya) > 12:
        d.arrow(xb, ya, xb, yb_, stroke=col, sw=2.6, head=9)
    else:
        d.line(xb, ya, xb, yb_, stroke=col, sw=2.6)
    d.text(xb, gy - 30, M_(sym), 15.5, fill=col, anchor='m')
    nd = 0 if abs(dv) == round(abs(dv)) else 1
    d.text(xb, gy - 9, ('+' if dv > 0 else '−') + fnum(abs(dv), nd) + ' дБ', 12.5, 'b', col, 'm')
    d.line(xb, gy - 4, xb, gy, stroke=col, sw=1.2)
# полки уровней
below = {1, 4}
for i, lv in enumerate(levels):
    xa, xb = X(i), X(i + 1)
    d.line(xa, Y(lv), xb, Y(lv), stroke=NAVY, sw=3.4)
    lab = fnum(lv, 0 if lv == round(lv) else 1)
    d.text((xa + xb) / 2 + (8 if i == 3 else 0), Y(lv) + (16 if i in below else -7), lab, 13, 'b', NAVY, 'm')
    d.text((xa + xb) / 2, gy + gh + 16, caps[i][0], 11.5, 'r', INK, 'm')
    d.text((xa + xb) / 2, gy + gh + 30, caps[i][1], 11.5, 'r', INK, 'm')
d.rect(gx, gy, gw, gh, stroke=INK, sw=1)
# легенда
lgx = gx + 12
d.arrow(lgx, Y(-40), lgx, Y(-18), stroke=GAIN, sw=2.6, head=8)
d.text(lgx + 9, Y(-29) + 4, 'усиление', 12, 'sb', GAIN)
d.arrow(lgx, Y(-58), lgx, Y(-80), stroke=LOSS, sw=2.6, head=8)
d.text(lgx + 9, Y(-69) + 4, 'потери', 12, 'sb', LOSS)

# крупно: вход приёмника
zx, zy, zw, zh = 676, gy, 84, gh
d.text(zx + zw / 2 + 22, gy - 30, 'Вход приёмника', 13, 'sb', NAVY, 'm')
d.text(zx + zw / 2 + 22, gy - 13, 'крупно, дБВт', 12, 'r', GREY, 'm')
ZY = lambda v: zy + zh - (v - (-140)) / 30.0 * zh
for v in (-140, -135, -130, -125, -120, -115, -110):
    d.line(zx, ZY(v), zx + zw, ZY(v), stroke='#D5E3F3', sw=0.6)
    d.text(zx - 6, ZY(v), fnum(v, 0), 12, 'r', INK, 'r', 'mid')
d.rect(zx, zy, zw, zh, stroke=INK, sw=1)
d.line(zx, ZY(N), zx + zw, ZY(N), stroke=RED, sw=2.2)
d.line(zx, ZY(thr), zx + zw, ZY(thr), stroke=AMBER, sw=2.2, dash='7 4')
d.line(zx, ZY(Prx), zx + zw, ZY(Prx), stroke=NAVY, sw=3.4)
d.text(zx + zw / 2, ZY(Prx) - 7, 'сигнал', 12, 'b', NAVY, 'm')
d.text(zx + zw / 2, ZY(thr) + 15, 'порог', 12, 'b', '#B36B00', 'm')
d.text(zx + zw / 2, ZY(N) + 15, 'шум', 12, 'b', RED, 'm')
ax = zx + zw + 10
d.arrow(ax, ZY(thr), ax, ZY(Prx), stroke=GREEN, sw=1.6, both=True)
d.text(ax + 6, (ZY(thr) + ZY(Prx)) / 2 - 3, 'запас M', 12, 'sb', GREEN)
d.text(ax + 6, (ZY(thr) + ZY(Prx)) / 2 + 12, fnum(M, 1) + ' дБ', 13, 'b', GREEN)
d.arrow(ax, ZY(N), ax, ZY(thr), stroke=RED, sw=1.6, both=True)
d.text(ax + 6, (ZY(thr) + ZY(N)) / 2 - 3, 'нужно', 12, 'sb', RED)
d.text(ax + 6, (ZY(thr) + ZY(N)) / 2 + 12, fnum(CNreq, 0) + ' дБ', 13, 'b', RED)
d.path('M%.2f %.2f L%.2f %.2f M%.2f %.2f L%.2f %.2f' % (gx + gw, Y(-110), zx - 38, zy, gx + gw, Y(-140), zx - 38, zy + zh),
       stroke='#9DB7D6', sw=0.9, dash='4 4')
d.text(X0 + CW / 2, yc + 456 - 44 - 12,
       'Читать слева направо. Трасса отнимает больше 200 дБ, антенны возвращают лишь часть. Решает запас над порогом.',
       12, 'i', GREY, 'm')

# ================= 4. Пример
y0 = 1472
yc = card(d, X0, y0, CW, 272, '4', 'Пример расчёта', 'телевизионный ствол Ku-диапазона')
al = ['l', 'm', 'r']
tw1 = 400
d.text(X0 + 20, yc + 22, 'Исходные данные', 14, 'sb', NAVY)
ptable(d, X0 + 12, yc + 26, [228, 72, 100], ['Параметр', 'Обозн.', 'Значение'], [
    ['Частота', '$f$', '12 ГГц'],
    ['Наклонная дальность', '$R$', '38 000 км'],
    ['Мощность передатчика', r'$P_{\mathrm{пер}}$', '100 Вт'],
    ['Потери в фидере', r'$L_{\mathrm{ф}}$', '1 дБ'],
    ['КУ антенны спутника', r'$G_{\mathrm{пер}}$', '33 дБи'],
    ['Дополнительные потери', r'$L_{\mathrm{доп}}$', '1,5 дБ'],
    ['Зеркало терминала, η = 0,6', '$D$', '0,9 м'],
    ['Шумовая температура', '$T$', '120 К'],
    ['Полоса', '$B$', '36 МГц'],
    ['Требуемое несущая/шум', r'$(C/N)_{\mathrm{треб}}$', '8 дБ'],
], rh=17.2, fs=12, hh=20, align=al, bold=(2,))
x2 = X0 + 12 + tw1 + 16
w2 = CW - 24 - tw1 - 16
d.text(x2 + 8, yc + 22, 'Результат', 14, 'sb', NAVY)
ye = ptable(d, x2, yc + 26, [w2 - 72 - 110, 72, 110], ['Параметр', 'Обозн.', 'Значение'], [
    ['ЭИИМ', r'$\mathrm{ЭИИМ}$', fnum(EIRP, 0) + ' дБВт'],
    ['Потери в пространстве', '$L_0$', fnum(L0, 1) + ' дБ'],
    ['КУ антенны терминала', r'$G_{\mathrm{пр}}$', fnum(Grx, 1) + ' дБи'],
    ['Мощность на входе', r'$P_{\mathrm{пр}}$', fnum(Prx, 1) + ' дБВт'],
    ['Мощность шума', '$N$', fnum(N, 1) + ' дБВт'],
    ['Отношение несущая/шум', '$C/N$', fnum(CN, 1) + ' дБ'],
], rh=17.2, fs=12, hh=20, align=al, bold=(2,))
vb = yc + 26 + 20 + 10 * 17.2
d.rect(x2, ye + 12, w2, vb - ye - 12, 6, stroke=GREEN, sw=1.6)
vy = (ye + 12 + vb) / 2
d.circle(x2 + 30, vy, 14, fill=GREEN)
d.path('M%.2f %.2f l5.5 5.5 l10 -12' % (x2 + 22.5, vy + 0.5), stroke=WHITE, sw=3.2)
d.text(x2 + 56, vy - 3, 'Связь есть', 18, 'b', '#1B7A43')
d.text(x2 + 56, vy + 16, 'запас ' + fnum(M, 1) + ' дБ над порогом', 13.5, 'sb', '#1B7A43')

footer(d, 1766, 100)
for b in d.check():
    print(b)
fn = d.save(r'C:\WORK\shirma\out\Плакат_2_Расчёт_радиолинии_900x1900.svg')
render(fn, r'C:\WORK\shirma\out\prev_link.png', 900, 1900, 1.0)
render(fn, r'C:\WORK\shirma\out\prev_link_a.png', 900, 1900, 2.0, (0, 220, 900, 790))
render(fn, r'C:\WORK\shirma\out\prev_link_b.png', 900, 1900, 2.0, (0, 990, 900, 910))
