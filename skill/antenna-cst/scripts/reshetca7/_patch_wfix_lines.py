# -*- coding: utf-8 -*-
p = "wfix.py"
s = open(p, encoding="utf-8").read()
a = "def worst(aw, freqs=(\"34\",), angs=None):"
assert a in s
s = s.replace(a, '''def lines_strict(D, th0, ph0, nl=12, step=0.01):
    """строгий УБЛ вдоль nl прямых в (u, v) через направление луча (для треугольных и неупорядоченных сеток лепестки
    лежат не только в главных плоскостях): на каждой прямой — область выше −3 дБ и монотонный спуск, остальное — лепестки"""
    pk = D[TH <= 90].max()
    u0, v0 = np.sin(np.radians(th0)) * np.cos(np.radians(ph0)), np.sin(np.radians(th0)) * np.sin(np.radians(ph0))
    t = np.arange(-2.0, 2.0 + 1e-9, step)
    res = -99.0
    for k in range(nl):
        al = np.pi * k / nl
        u, v = u0 + t * np.cos(al), v0 + t * np.sin(al)
        r = np.hypot(u, v)
        ok = r < 0.995
        th = np.degrees(np.arcsin(np.minimum(r, 1)))
        ph = np.degrees(np.arctan2(v, u)) % 360
        it, ip = np.rint(th).astype(int), (np.rint(ph / 3).astype(int)) % len(PH)
        y = np.where(ok, D[np.minimum(it, 90), ip] - pk, -99.0)
        c = int(np.argmin(abs(t)))
        if y[c] < -3:
            return 0.0
        j = c
        while j > 0 and y[j - 1] >= -3:
            j -= 1
        kk = c
        while kk < len(y) - 1 and y[kk + 1] >= -3:
            kk += 1
        while j > 0 and y[j - 1] <= y[j] + 0.1:
            j -= 1
        while kk < len(y) - 1 and y[kk + 1] <= y[kk] + 0.1:
            kk += 1
        o = np.r_[y[:j], y[kk + 1:]]
        if o.size:
            res = max(res, float(o.max()))
    return res


''' + a, 1)
b = "                s = max(s, cut_strict(D, th0, ip))            # строго: плечи в сечениях через луч — боковые лепестки"
assert b in s
s = s.replace(b, "                s = max(s, cut_strict(D, th0, ip), lines_strict(D, th0, PLANES[pl][0] if th0 else 0.0))   # строго, 12 прямых через луч")
c = "for b in np.radians(np.arange(60, 721, 60)):            # квадратичная расфокусировка разной силы"
assert c in s
s = s.replace(c, "seeds.append(np.zeros(len(others)))                    # равномерное распределение (узкий луч)\n" + c)
s = s.replace('fn = os.path.join("итог", "wfixs_%s_%g_%g.json" % (pp, THS[0], W0))', 'fn = os.path.join("итог", "wfixl_%s_%g_%g.json" % (pp, THS[0], W0))')
open(p, "w", encoding="utf-8").write(s)
print("ok")
