p = r"C:\WORK\gh_ant\ghpkg.py"
s = open(p, encoding="utf-8").read()
old = '''def draw_check(S, pdf, png, logl, dxf=True):'''
new = '''def _fit_frame(S):
    """Надписи основной надписи и графы 26 — не шире своих граф (оценка ширины знака в eskd приблизительна: длинные
    обозначения вида GH-ARR24-2X4-R6-00 вылезали за графу 26)."""
    x0, y0, H = S.x0, S.y0, S.H
    cells = [((55, H - 12), 0.4, 64.0), ((x0 + 125, y0 + 47.5), 0.4, 114.0), ((x0 + 100, y0 + 7.5), 0.4, 64.0),
             ((x0 + 158.5, y0 + 27.5), 0.4, 15.0), ((x0 + 176, y0 + 27.5), 0.4, 16.0)]
    r = S.fig.canvas.get_renderer()
    tracked = set(map(id, S.texts))
    for t in S.ax.texts:
        if id(t) in tracked or not t.get_text().strip():
            continue
        x, y = t.get_position()
        wmax = None
        for (cx, cy), tol, wm in cells:
            if abs(x - cx) < tol and abs(y - cy) < tol:
                wmax = wm
        if wmax is None and abs(x - (x0 + 100)) < 0.4 and y0 + 15 < y < y0 + 40:          # графа 1
            wmax = 64.0
        if wmax is None:
            continue
        w = t.get_window_extent(r).width / S.fig.dpi * 25.4
        if w > wmax:
            t.set_fontsize(t.get_fontsize() * wmax / w)


def draw_check(S, pdf, png, logl, dxf=True):'''
assert old in s
s = s.replace(old, new, 1)
old2 = '''    bad = S.check()
    logl.append("%s: %s" % (Path(png).name, "наездов нет" if not bad else "НАЕЗДЫ: " + "; ".join(bad[:8])))
'''
assert old2 in s
s = s.replace(old2, '''    _fit_frame(S)
    bad = S.check()
    logl.append("%s: %s" % (Path(png).name, "наездов нет" if not bad else "НАЕЗДЫ: " + "; ".join(bad[:8])))
''')
open(p, "w", encoding="utf-8").write(s)
print("ok")
