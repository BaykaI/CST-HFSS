from pathlib import Path
p = Path("drawings50.py"); s = p.read_text(encoding="utf-8")
def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (old[:60], s.count(old))
    s = s.replace(old, new)
# ---- лист 2: главный вид
rep('''        vdim(ax, 0, -BY / 2, 0, 0, 6.0, "%s (до центра штыря)" % mm(BY / 2, 2), tpos=0.62)
        ax.add_patch(Rectangle((-6.5, -BY / 2 - 0.8), 13.0, BY / 2 + 2.6, fc="none", ec=RED, lw=0.9, ls="--", zorder=7))
        ax.text(-6.5, 2.0, "узел А", color=RED, fontsize=8, ha="left", va="bottom")
        lead(ax, (-0.95, -9.0), (-12.0, -9.0), "линия 50 Ом", ha="right")
        lead(ax, (0.0, 0.0), (-11.0, 7.0), "металлиз. отверстие D%s\nпод штырь, площадка D%s" % (mm(1.6, 1), mm(P["d_T"], 1)), ha="right")
''', '''        ax.add_patch(Rectangle((-5.8, -BY / 2 - 0.8), 11.6, BY / 2 + 2.6, fc="none", ec=RED, lw=0.9, ls="--", zorder=7))
        ax.text(-5.8, 2.0, "узел А", color=RED, fontsize=8, ha="left", va="bottom")
''')
# ---- лист 2: узел
rep('''        hdim(az, -w0 / 2, -10.0, w0 / 2, -10.0, -10.0, "w0=%s" % mm(w0), ext=False, **kk)
''', '''        hdim(az, -w0 / 2, -6.0, w0 / 2, -6.0, -6.0, "", ext=False, **kk)
        az.text(-w0 / 2 - 0.25, -6.0, "w0=%s" % mm(w0), fontsize=7, ha="right", va="center")
''')
rep('''        vdim(az, wT / 2, -LT, wT / 2, 0, 1.6, "LT=%s" % mm(LT), **kk)
        vdim(az, w0 / 2, -BY / 2 + 0.25, w0 / 2, -LT, 1.6, mm(BY / 2 - 0.25 - LT), **kk)
''', '''        vdim(az, wT / 2, -LT, wT / 2, 0, 1.45, "LT=%s" % mm(LT), **kk)
        vdim(az, w0 / 2, -BY / 2 + 0.25, w0 / 2, -LT, 1.45, mm(BY / 2 - 0.25 - LT), **kk)
''')
rep('''        hdim(az, w0 / 2, y2, g0, y2, y2 + 0.9, "", ext=True, **kk)
        az.text(g0 + 0.15, y2 + 0.9, "зазор %s" % mm(g0 - w0 / 2), fontsize=7, ha="left", va="center")
''', '''        hdim(az, -g0, y2, -w0 / 2, y2, y2 + 0.9, "", ext=True, **kk)
        az.text(-g0 - 0.15, y2 + 0.9, "зазор %s" % mm(g0 - w0 / 2), fontsize=7, ha="right", va="center")
''')
rep('''        vdim(az, g1, -BY / 2, g1, y1, g1 + 0.6, mm(y1 + BY / 2), tpos=0.5, **kk)
''', '')
rep('''        fig.text(0.60, 0.29, ("Верхний слой (Top): микрополоска 50 Ом w0 = %s от торца (отступ 0,25)\n"''',
    '''        fig.text(0.60, 0.29, ("Верхний слой (Top): микрополоска 50 Ом w0 = %s от торца (медь линии\nи площадок SMA отступает от торца на 0,25)"''')
rep('''                              "до y = -%s, трансформатор wT = %s длиной %s до центра\n"''',
    '''                              " до y = -%s, трансформатор wT = %s длиной %s до центра\n"''')
rep('''                              "Плата А - нижняя; медь земли - снизу (лист 3).")''',
    '''                              "Штырь - в центре платы. Плата А - нижняя; земля - снизу (лист 3).")''')
# ---- лист 3
rep('''        vdim(ax, BX / 2, -BY / 2, BX / 2, BY / 2, BX / 2 + 3.5, mm(BY, 0))
        lead(ax, (P["d4"] / 2 * 0.7, P["d4"] / 2 * 0.7), (9.0, 9.0), "вырез меди D%s, в нём\nплощадка D%s отверстия штыря" % (mm(P["d4"]), mm(P["d_T"], 1)), fs=7.5)
''', '''        vdim(ax, -BX / 2, -BY / 2, -BX / 2, BY / 2, -BX / 2 - 3.5, mm(BY, 0))
        lead(ax, (P["d4"] / 2 * 0.7, P["d4"] / 2 * 0.7), (19.0, 5.0), "вырез меди D%s,\nв нём площадка D%s\nотверстия штыря" % (mm(P["d4"]), mm(P["d_T"], 1)), fs=7.5, va="bottom")
        lead(ax, (sma["vias"][0][0], sma["vias"][0][1]), (19.0, -14.0), "4 перехода D%s\n(ножки SMA)" % mm(X["sma_v"], 1), fs=7.5, va="center")
''')
# ---- лист 4
rep('''        vdim(ax, px1, b / 2, px1, BY / 2, -BX / 2 + 1.6, mm(BY / 2 - b / 2), ext=False)
        lead(ax, (0, 0), (-12.5, -14.5), "металлиз. отверстие D1,6 под штырь\n(центр платы; центр патча\nсмещён на a0 = %s по x)" % mm(a0), fs=7.5, ha="center", va="top")
''', '''        vdim(ax, px2, b / 2, px2, BY / 2, px2 + 2.0, mm(BY / 2 - b / 2))
''')
rep('''        az.plot([0], [0], "k+", ms=6)
        hdim(az, 0, -0.9, a0, -0.9, -1.25, "a0=%s" % mm(a0), ext=True, fs=6.5, pad=0.1, tpos=0.5)
        az.plot([a0, a0], [-6.0, 6.0], "k-.", lw=0.35)
        az.text(a0 + 0.1, 5.85, "ось патча", fontsize=6.5, ha="left", va="top")
''', '')
rep('''                              "Нижний слой платы Б: только площадка D%s отверстия штыря.\n"''',
    '''                              "Металлиз. отверстие D1,6 под штырь - в центре платы. Нижний слой платы Б:\nтолько площадка D%s отверстия штыря.\n"''')
p.write_text(s, encoding="utf-8"); print("ok")
