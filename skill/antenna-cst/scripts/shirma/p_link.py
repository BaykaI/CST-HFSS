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
GT = round(Grx - 10 * math.log10(T), 1)
CN0 = EIRP - L0 - Ladd + GT + 228.6
print('G/T', GT, 'C/N0', CN0, 'C/N через C/N0', CN0 - 10 * math.log10(B))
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


def rack(x, y, w, h, name, tag):
    d.rect(x, y, w, h, 7, fill=WHITE, stroke=BLUE, sw=2.4)
    d.rect(x + 9, y + 9, w - 18, 17, 3, fill=BLUE)
    d.path(polyline_d([(x + 14 + i * 1.5, y + 17.5 - 5 * math.sin(i / 3.2)) for i in range(int((w - 28) / 1.5))]),
           stroke=WHITE, sw=1.4)
    d.text(x + w / 2, y + 45, name, d.fit(name, w - 12, 14, 'sb'), 'sb', NAVY, 'm')
    for i in range(4):
        d.circle(x + 16 + i * 11, y + h - 13, 3, fill=CYAN if i % 2 == 0 else '#B5D2F0')
    d.text(x + w - 10, y + h - 8, tag, 14, 'b', BLUE, 'r')


def tiles(yc, cells, ch_):
    cw_ = 257
    for i, (title, fs, leg) in enumerate(cells):
        cx0 = X0 + 12 + (i % 3) * (cw_ + 12.5)
        cy0 = yc + 10 + (i // 3) * (ch_ + 10)
        tile(d, cx0, cy0, cw_, ch_, title)
        big = r'\dfrac' in fs[0]
        big2 = r'\dfrac' in fs[1]
        y1 = 56 if big2 else (60 if big else 56)
        y2 = 106 if big2 else (98 if big else 90)
        mfit(cx0 + cw_ / 2, cy0 + y1, M_(fs[0]), 19, cw_ - 22)
        mfit(cx0 + cw_ / 2, cy0 + y2, M_(fs[1]), 17, cw_ - 22, fill=DEEP)
        for j, l in enumerate(leg):
            yy = cy0 + ch_ - 24 + j * 14
            if not l:
                continue
            if '$' in l:
                pure = l.startswith('$') and l.endswith('$') and l.count('$') == 2
                mfit(cx0 + cw_ / 2, yy - 4, l, 14 if pure else 11.5, cw_ - 20, fill=GREY)
            else:
                d.text(cx0 + cw_ / 2, yy, l, d.fit(l, cw_ - 20, 11.5), 'r', GREY, 'm')


# ================= 1. Схема
y0 = 232
H1 = 290
yc = card(d, X0, y0, CW, H1, '1', 'Схема радиолинии')
cy = yc + 102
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
rack(54, cy - 40, 100, 80, 'Передатчик', 'Tx')
d.line(154, cy, TXD - 26, cy, stroke=NAVY, sw=4)
dish(d, TXD, cy, 46, 0, mh=74)
rack(746, cy - 40, 100, 80, 'Приёмник', 'Rx')
d.line(RXD + 26, cy, 746, cy, stroke=NAVY, sw=4)
dish(d, RXD, cy, 46, 180, mh=74)
# размер R
ry = yc + 16
d.arrow(TXD + 6, ry, RXD - 6, ry, stroke=GREY, sw=1.1, both=True)
wR = tw('расстояние R', 13, 'i')
d.rect((TXD + RXD) / 2 - wR / 2 - 6, ry - 9, wR + 12, 18, fill=WHITE)
d.text((TXD + RXD) / 2, ry + 4.5, 'расстояние R', 13, 'i', GREY, 'm')
t_ = 'плотность потока падает с ростом расстояния как 1/R²'
d.text(452, cy + 68, t_, d.fit(t_, 300, 12.5, 'i'), 'i', NAVY, 'm')
# скобка ЭИИМ
d.path('M54 %.2f v-9 h254 v9' % (cy - 56), stroke=AMBER, sw=1.8)
d.text(181, cy - 70, 'ЭИИМ', 14.5, 'b', '#B36B00', 'm')
# подписи параметров
cols = [(104, r'P_{\mathrm{пер}}', 'мощность', 'передатчика'),
        (192, r'L_{\mathrm{ф}}', 'потери', 'в фидере'),
        (278, r'G_{\mathrm{пер}}', 'коэффициент', 'усиления'),
        (462, r'L_0,\ L_{\mathrm{доп}}', 'потери в свободном пространстве', 'и дополнительные (атм., поляриз.)'),
        (640, r'G_{\mathrm{пр}}', 'коэффициент', 'усиления'),
        (790, r'T,\ B', 'шумовая температура', 'и полоса')]
yb = cy + 98
for x, sym, a, b in cols:
    d.text(x, yb, M_(sym), 21, fill=NAVY, anchor='m')
    d.text(x, yb + 19, a, 11.5, 'r', GREY, 'm')
    d.text(x, yb + 33, b, 11.5, 'r', GREY, 'm')

# ================= 2. Основные соотношения
y0 = y0 + H1 + 12
CH = 146
H2 = 44 + 10 + CH + 10 + CH + 10
yc = card(d, X0, y0, CW, H2, '2', 'Основные соотношения')
tiles(yc, [
    ('Уравнение передачи (Фрииса)',
     [r'P_{\mathrm{пр}}=P_{\mathrm{пер}}G_{\mathrm{пер}}G_{\mathrm{пр}}\left(\dfrac{\lambda}{4\pi R}\right)^{2}\ [\mathrm{Вт}]',
      r'P_{\mathrm{пр}}=\mathrm{ЭИИМ}-L_0-L_{\mathrm{доп}}+G_{\mathrm{пр}}\ [\mathrm{дБВт}]'],
     [r'$L_{\mathrm{доп}}=L_{\mathrm{атм}}+L_{\mathrm{пол}}+\ldots$', 'атмосферные, поляризационные и другие потери']),
    ('Потери в свободном пространстве',
     [r'L_0=\left(\dfrac{4\pi R}{\lambda}\right)^{2}',
      r'L_0\,[\mathrm{дБ}]=20\lg\dfrac{4\pi R}{\lambda}'],
     ['', 'R – расстояние, λ – длина волны']),
    ('Излучаемая мощность, ЭИИМ',
     [r'\mathrm{ЭИИМ}=P_{\mathrm{пер}}-L_{\mathrm{ф}}+G_{\mathrm{пер}}',
      r'P\,[\mathrm{дБВт}]=10\lg P\,[\mathrm{Вт}]'],
     [r'$L_{\mathrm{ф}}$ – потери в фидере между передатчиком', 'и антенной, ЭИИМ в дБВт']),
    ('КУ зеркальной антенны диаметром D',
     [r'G=\eta\left(\dfrac{\pi D}{\lambda}\right)^{2}',
      r'G\,[\mathrm{дБи}]=10\lg G'],
     ['η – КИП, 0,55…0,70 для зеркальных антенн', 'или по справочнику в зависимости от АФР']),
    ('Мощность шума',
     [r'N=kTB',
      r'N=-228{,}6+10\lg T+10\lg B'],
     ['k = 1,38·10⁻²³ Дж/К, T – шумовая', 'температура [К], B – полоса [Гц]']),
    ('ОСШ по несущей частоте и запас',
     [r'C/N=P_{\mathrm{пр}}-N',
      r'M=C/N-(C/N)_{\mathrm{треб}}'],
     ['M > 0, связь есть, запас тратится', 'на дождь и замирания']),
], CH)

# ================= 3. Шумовой расчёт
y0 = y0 + H2 + 12
CH3 = 160
H3 = 44 + 10 + CH3 + 10
yc = card(d, X0, y0, CW, H3, '3', 'Шумовой расчёт')
tiles(yc, [
    ('Шумовая температура системы',
     [r'T=T_{\mathrm{А}}+T_{\mathrm{пр}}',
      r'T_{\mathrm{пр}}=(K_{\mathrm{ш}}-1)\,T_0'],
     [r'$T_{\mathrm{А}}$ – шумовая температура антенны,', r'$K_{\mathrm{ш}}$ – коэффициент шума приёмника, $T_0$ = 290 К']),
    ('Коэффициент шума каскада',
     [r'K_{\mathrm{ш}}=K_{\mathrm{ш}1}+\dfrac{K_{\mathrm{ш}2}-1}{K_{\mathrm{р}1}}+\dfrac{K_{\mathrm{ш}3}-1}{K_{\mathrm{р}1}K_{\mathrm{р}2}}+\ldots',
      r'K_{\mathrm{ш}}\,[\mathrm{дБ}]=10\lg K_{\mathrm{ш}}'],
     [r'$K_{\mathrm{р}}$ – коэффициент передачи по мощности,', r'первым ставят МШУ с малым $K_{\mathrm{ш}}$ и большим $K_{\mathrm{р}}$']),
    ('Добротность станции и C/N₀',
     [r'G/T=G_{\mathrm{пр}}-10\lg T\ [\mathrm{дБ/К}]',
      r'C/N_0=\mathrm{ЭИИМ}-L_0-L_{\mathrm{доп}}+G/T+228{,}6'],
     [r'$C/N=C/N_0-10\lg B,\quad E_{\mathrm{б}}/N_0=C/N_0-10\lg R_{\mathrm{б}}$',
      r'$C/N_0$ в дБГц, $R_{\mathrm{б}}$ – скорость передачи, бит/с']),
], CH3)

# ================= 4. Диаграмма уровней
y0 = y0 + H3 + 12
H4 = 336
yc = card(d, X0, y0, CW, H4, '4', 'Диаграмма уровней')
gx, gy, gw, gh = 128, yc + 58, 444, 196
X, Y = axes(d, gx, gy, gw, gh, (0, 6), (-180, 80), [], [-160, -120, -80, -40, 0, 40, 80], fs=12)
d.text(gx - 58, gy + gh / 2, 'Уровень сигнала, дБВт', 13, 'sb', INK, 'm', rot=-90, check=False)
for i in range(1, 6):
    d.line(X(i), gy, X(i), gy + gh, stroke='#D5E3F3', sw=0.6, dash='3 4')
levels = [Ptx, Ptx - Lf, EIRP, EIRP - L0, EIRP - L0 - Ladd, Prx]
caps = [('выход', 'передатчика'), ('после', 'фидера'), ('излучено,', 'ЭИИМ'), ('после', 'трассы'),
        ('после доп.', 'потерь'), ('вход', 'приёмника')]
chg = [(r'-L_{\mathrm{ф}}', -Lf), (r'+G_{\mathrm{пер}}', Gtx), (r'-L_0', -L0), (r'-L_{\mathrm{доп}}', -Ladd),
       (r'+G_{\mathrm{пр}}', Grx)]
d.line(gx, Y(thr), gx + gw, Y(thr), stroke=AMBER, sw=1.4, dash='7 4')
d.line(gx, Y(N), gx + gw, Y(N), stroke=RED, sw=1.4, dash='7 4')
d.text(gx + 8, Y(thr) - 5, 'порог приёма ' + fnum(thr, 1), 12, 'sb', '#B36B00')
d.text(gx + 8, Y(N) + 15, 'шум приёмника N = ' + fnum(N, 1), 12, 'sb', RED)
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
below = {1, 4}
for i, lv in enumerate(levels):
    xa, xb = X(i), X(i + 1)
    d.line(xa, Y(lv), xb, Y(lv), stroke=NAVY, sw=3.4)
    lab = fnum(lv, 0 if lv == round(lv) else 1)
    d.text((xa + xb) / 2 + (8 if i == 3 else 0), Y(lv) + (16 if i in below else -7), lab, 13, 'b', NAVY, 'm')
    d.text((xa + xb) / 2, gy + gh + 16, caps[i][0], 11.5, 'r', INK, 'm')
    d.text((xa + xb) / 2, gy + gh + 30, caps[i][1], 11.5, 'r', INK, 'm')
d.rect(gx, gy, gw, gh, stroke=INK, sw=1)
lgx = gx + 12
d.arrow(lgx, Y(-40), lgx, Y(-14), stroke=GAIN, sw=2.6, head=8)
d.text(lgx + 9, Y(-27) + 4, 'КУ антенн', 12, 'sb', GAIN)
d.arrow(lgx, Y(-62), lgx, Y(-88), stroke=LOSS, sw=2.6, head=8)
d.text(lgx + 9, Y(-75) + 4, 'потери', 12, 'sb', LOSS)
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

# ================= 5. Пример
y0 = y0 + H4 + 12
RH = 16.6
H5 = 44 + 26 + 20 + 10 * RH + 8
yc = card(d, X0, y0, CW, H5, '5', 'Пример расчёта')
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
    ['Шумовая температура системы', '$T$', '120 К'],
    ['Полоса', '$B$', '36 МГц'],
    ['Требуемое ОСШ', r'$(C/N)_{\mathrm{треб}}$', '8 дБ'],
], rh=RH, fs=12, hh=20, align=al, bold=(2,))
x2 = X0 + 12 + tw1 + 16
w2 = CW - 24 - tw1 - 16
d.text(x2 + 8, yc + 22, 'Результат', 14, 'sb', NAVY)
ye = ptable(d, x2, yc + 26, [w2 - 72 - 110, 72, 110], ['Параметр', 'Обозн.', 'Значение'], [
    ['ЭИИМ', r'$\mathrm{ЭИИМ}$', fnum(EIRP, 0) + ' дБВт'],
    ['Потери в пространстве', '$L_0$', fnum(L0, 1) + ' дБ'],
    ['КУ антенны терминала', r'$G_{\mathrm{пр}}$', fnum(Grx, 1) + ' дБи'],
    ['Добротность терминала', '$G/T$', fnum(GT, 1) + ' дБ/К'],
    ['Мощность на входе', r'$P_{\mathrm{пр}}$', fnum(Prx, 1) + ' дБВт'],
    ['Мощность шума', '$N$', fnum(N, 1) + ' дБВт'],
    ['ОСШ по плотности', '$C/N_0$', fnum(CN0, 1) + ' дБГц'],
    ['ОСШ по несущей частоте', '$C/N$', fnum(CN, 1) + ' дБ'],
], rh=RH, fs=12, hh=20, align=al, bold=(2,))
vb = yc + 26 + 20 + 10 * RH
d.rect(x2, ye + 5, w2, vb - ye - 5, 5, stroke=GREEN, sw=1.6)
vy = (ye + 5 + vb) / 2
d.circle(x2 + 18, vy, 9.5, fill=GREEN)
d.path('M%.2f %.2f l3.6 3.6 l7 -8' % (x2 + 12.6, vy + 0.4), stroke=WHITE, sw=2.4)
d.text(x2 + 36, vy, 'Связь есть, запас ' + fnum(M, 1) + ' дБ над порогом', 14, 'b', '#1B7A43', 'l', 'mid')

print('конец карточек', y0 + H5)
footer(d, 1780, 88)
for b in d.check():
    print(b)
fn = d.save(r'C:\WORK\shirma\out\Плакат_2_Расчёт_радиолинии_900x1900.svg')
render(fn, r'C:\WORK\shirma\out\prev_link.png', 900, 1900, 1.0)
render(fn, r'C:\WORK\shirma\out\prev_link_a.png', 900, 1900, 2.0, (0, 220, 900, 790))
render(fn, r'C:\WORK\shirma\out\prev_link_b.png', 900, 1900, 2.0, (0, 900, 900, 1000))
