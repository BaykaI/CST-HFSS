p = open('p_meas.py', encoding='utf-8').read()
a = p.index("# ================= 3. Поляризация")
b = p.index("# ================= 4. Условия измерений")
new = r'''# ================= 3. Поляризация
y0 = y0 + H2 + 14
H3 = 312
yc = card(d, X0, y0, CW, H3, '3', 'Поляризация', 'траектория конца вектора E')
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
       'Развязка ортогональных поляризаций в теории бесконечна, на практике 20…30 дБ. Круговая поляризация '
       'не требует ориентации антенн по крену.', 11.5, 'i', GREY, lead=1.3)

'''
p = p[:a] + new + p[b:]
rep = [("d.text(zx0 - 4, zc + 5, 'D', 14, 'bi', NAVY, 'm', check=False)", "d.text(zx0 - 4, zc + 5, 'L', 14, 'bi', NAVY, 'm', check=False)"),
       ("M_(r'0{,}62\sqrt{D^{3}/\lambda}')", "M_(r'0{,}62\sqrt{L^{3}/\lambda}')"),
       ("M_(r'2D^{2}/\lambda')", "M_(r'2L^{2}/\lambda')"),
       ("M_(r'R\geq\dfrac{2D^{2}}{\lambda}')", "M_(r'R\geq\dfrac{2L^{2}}{\lambda}')"),
       ("'D наибольший размер антенны, λ длина волны'", "'L – наибольший размер антенны, λ – длина волны'"),
       ("'на границе фазовая ошибка на краю раскрыва 22,5°'", "'на границе фазовая ошибка на краю раскрыва 22,5°'")]
for x, y in rep:
    assert x in p, x
    p = p.replace(x, y)
open('p_meas.py', 'w', encoding='utf-8').write(p)
