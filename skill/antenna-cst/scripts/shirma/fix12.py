def rep(p,a,b):
    assert a in p, a[:70]
    return p.replace(a,b)
# ---------- блок логотипов без подписей
p=open('lib.py',encoding='utf-8').read()
p=rep(p,"    cs = max(10.5, h * 0.105)\n    d.text(c1, y + 10 + cs, 'ГЛАВНЫЙ СПОНСОР', cs, 'sb', cap, 'm')\n    d.text(c2, y + 10 + cs, 'ЛАБОРАТОРИЯ', cs, 'sb', cap, 'm')\n    top = y + 19 + cs\n    lh = h - 21 - cs",
"    top = y + 14\n    lh = h - 16")
p=rep(p,"    d.line(W / 2, y + 14, W / 2, y + h - 2, stroke=lc, sw=1)","    d.line(W / 2, y + 18, W / 2, y + h - 6, stroke=lc, sw=1)")
p=rep(p,"    sz = lh * 0.235","    sz = lh * 0.215")
open('lib.py','w',encoding='utf-8').write(p)

# ---------- измерения
p=open('p_meas.py',encoding='utf-8').read()
a=p.index("rows = []\nfor v in (1.05,"); b=p.index("tend = ptable(")
p=p[:a]+'''rows = []
for v in (1.0, 1.1, 1.2, 1.3, 1.5, 1.7, 2.0, 2.5, 3.0, 5.0):
    g = (v - 1) / (v + 1)
    rows.append([fnum(v, 1), fnum(g, 3), '−∞' if g == 0 else fnum(20 * math.log10(g), 1), fnum(100 * g * g, 1),
                 fnum(-10 * math.log10(1 - g * g), 2)])
'''+p[b:]
p=rep(p,"note(gx + 6, Y(-3) - 5, ['−3 дБ'], [RED])","note(gx + 6, Y(-3) + 15, ['−3 дБ, половина мощности'], [RED])")
a=p.index("tl = [('Ширина луча'"); b=p.index("# ================= 3. Поляризация")
p=p[:a]+r'''tl = [('Ширина луча по половинной мощности',
       r'\dfrac{P(\theta_{0{,}5}/2)}{P_{\max}}=\dfrac{1}{2},\quad \theta_{0{,}5}\approx 51^{\circ}\,\dfrac{\lambda}{D}',
       ['угол между направлениями, где мощность', 'вдвое меньше максимума, уровень −3 дБ']),
      ('Коэффициент направленного действия',
       r'\mathrm{КНД}=\dfrac{\Pi_{\max}}{\Pi_{\mathrm{изотр}}}=\dfrac{4\pi}{\oint F^{2}(\theta,\varphi)\,d\Omega}',
       ['во сколько раз плотность потока больше, чем', 'у изотропного излучателя. Усиление G = η·КНД']),
      ('Уровень боковых лепестков',
       r'\mathrm{УБЛ}=20\lg\dfrac{F_{\mathrm{бок}}}{F_{\max}}',
       ['равномерный раскрыв даёт −13,3 дБ, спад поля', 'к краям снижает УБЛ, но расширяет луч'])]
ty = yc + 10
hh = (H2 - 44 - 20 - 14) / 3
for t, fx, leg in tl:
    tile(d, rx, ty, rw, hh, t)
    mfit(rx + rw / 2, ty + 57, M_(fx), 16, rw - 22)
    d.text(rx + rw / 2, ty + hh - 22, leg[0], d.fit(leg[0], rw - 16, 11.5), 'r', GREY, 'm')
    d.text(rx + rw / 2, ty + hh - 8, leg[1], d.fit(leg[1], rw - 16, 11.5), 'r', GREY, 'm')
    ty += hh + 7

'''+p[b:]
a=p.index("mfit(52 + 82, fy + 64,"); b=p.index("# камера")
p=p[:a]+r'''mfit(52 + 165, fy + 30 + (fh - 30 - 40) / 2, M_(r'R\geq\dfrac{2D^{2}}{\lambda}'), 26, 220)
d.text(52 + 165, fy + fh - 25, 'D наибольший размер антенны, λ длина волны', 11.5, 'r', GREY, 'm')
d.text(52 + 165, fy + fh - 10, 'на границе фазовая ошибка на краю раскрыва 22,5°', 11.5, 'r', GREY, 'm')

'''+p[b:]
open('p_meas.py','w',encoding='utf-8').write(p)

# ---------- гибридная сеть
p=open('p_hybrid.py',encoding='utf-8').read()
p=rep(p,"def beam(ax, ay, x1, x2, yg,","""def linklabel(x1, y1, x2, y2, t, pos=0.5, off=5, size=13.5):
    \"\"\"Подпись вдоль линии связи. off > 0: над строкой текста, off < 0: под ней.\"\"\"
    a = math.degrees(math.atan2(y2 - y1, x2 - x1))
    if a > 90:
        a -= 180
    elif a < -90:
        a += 180
    ar = math.radians(a)
    nx, ny = math.sin(ar), -math.cos(ar)
    px, py = x1 + (x2 - x1) * pos + nx * off, y1 + (y2 - y1) * pos + ny * off
    d.text(px, py, t, size, 'i', '#CFE8FF', 'm', rot=a)


def beam(ax, ay, x1, x2, yg,""")
p=rep(p,"link(*GEO, *MEO2, 'isl', 100, 62)","link(*GEO, *MEO2, 'isl', 100, 62)\nlink(*GEO, *L2, 'isl', 100, 62)\nlink(L3[0], L3[1], BUOY[0], BUOY[1] - 40, 'radio', 52, 4)\nlink(VIL[0] + 28, GND - 44, GW[0] - 34, GW[1] + 10, 'radio', 0, 0)")
p=rep(p,"# ---------------- шкала ярусов слева","""# ---------------- подписи линий связи
linklabel(*GEO, *MEO, 'межспутниковая линия', 0.5, 6)
linklabel(*MEO, GW[0] + 19, GW[1] - 36, 'фидерная линия', 0.42, 6)
linklabel(GEO[0] + 20, GEO[1], PLT[0] - 60, PLT[1] - 58, 'канал через ГСО', 0.25, 6)
linklabel(L3[0], L3[1], SHIP[0] - 30, SHIP[1] - 84, 'абонентская линия', 0.3, -17)
linklabel(L2[0], L2[1], PLN[0] - 8, PLN[1], 'связь в полёте', 0.5, 6)
linklabel(HAPS[0] - 30, HAPS[1] + 30, GW[0] + 19, GW[1] - 36, 'транспортный канал', 0.5, -17)
linklabel(L1[0], L1[1], VIL[0] + 22, GND - 44, 'спутниковый интернет', 0.5, -17)
linklabel(PLN[0] - 20, PLN[1] + 6, BS[0] + 14, BS[1] - 122, 'воздух-земля', 0.5, 6)
linklabel(L3[0], L3[1], BUOY[0], BUOY[1] - 40, 'телеметрия', 0.5, 6)
linklabel(VIL[0] + 28, GND - 44, GW[0] - 34, GW[1] + 10, 'РРЛ', 0.5, 6)

# ---------------- шкала ярусов слева""")
open('p_hybrid.py','w',encoding='utf-8').write(p)
