# -*- coding: utf-8 -*-
import io
p = r"C:/WORK/lange/sheet.py"
s = io.open(p, encoding="utf-8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)


rep('''        ax.text(zoom[0] + 0.15, zoom[2] + 0.2, "область связи по средней линии %s мм\\nвнутренний диаметр изгиба %s мм\\n"
                "4 перемычки" % (ru(ns["L"]), ru(ns["gi"])), ha="left", va="bottom", fontsize=8.5,''',
    '''        ax.text(zoom[0] + 0.15, zoom[3] - 0.2, "область связи по средней линии %s мм\\nвнутренний диаметр изгиба %s мм\\n"
                "4 перемычки" % (ru(ns["L"]), ru(ns["gi"])), ha="left", va="top", fontsize=8.5,''')
rep('''        ax.text(xp, 2.75, "1 вход", **kwp)
        ax.text(xp, -2.75, "4 развязанный", **kwp)''',
    '''        kwl = dict(kwp, ha="left")
        ax.text(xp + 0.62, 2.2, "1 вход", **kwl)
        ax.text(xp + 0.62, -3.1, "4 развязанный", **kwl)''')
rep('"То же на самой мелкой сетке, дБ (±0,5)"', '"То же, самая мелкая сетка, дБ"')
rep('''    ax.set_title("Прямой мост под маской: сетка и допуски", fontsize=11)''',
    '''    ax.set_title("Прямой мост под маской: сетка и допуски", fontsize=11)
    pos = ax.get_position()
    ax.set_position([pos.x0 + 0.018, pos.y0, pos.width - 0.018, pos.height])''')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
