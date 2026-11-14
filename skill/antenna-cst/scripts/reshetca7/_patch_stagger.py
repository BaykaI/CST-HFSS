# -*- coding: utf-8 -*-
"""Разнесение портов нечётных рядов по высоте (sp["stagger"], sp["rowpitch"]): в плотной треугольной сетке квадраты портов
соседних рядов иначе перекрываются. В synth — приведение ДН и S к общей плоскости zF фазой exp(-j·β·d) моды TE11."""
s = open("gen_ports.py", encoding="utf-8").read()
i0 = s.find("for i, (x, y, a, *_) in enumerate(PL, 1):")
assert i0 > 0
ins = '''STG, ROWP = sp.get("stagger", 0.0), sp.get("rowpitch", 1.0)
def zport(y):                                                                        # нечётные ряды — порт выше на STG
    return zF + (STG if STG and int(round(y / ROWP)) % 2 else 0.0)
if STG:
    s2 = ""
    for i, (x, y, a, *_) in enumerate(LAY, 1):
        if zport(y) > zF:
            s2 += cyl("pf%d" % i, "metal", "PEC", R0, 0, zF, zport(y), x, y) + 'Solid.Add "metal:plate", "metal:pf%d"\\n' % i
    H.append(("stagger", s2))
'''
if "zport" not in s:
    s = s[:i0] + ins + s[i0:]
    old2 = "x - R0, x + R0, y - R0, y + R0, zF, zF)"
    assert old2 in s
    s = s.replace(old2, "x - R0, x + R0, y - R0, y + R0, zport(y), zport(y))")
    open("gen_ports.py", "w", encoding="utf-8").write(s)

t = open("synth.py", encoding="utf-8").read()
old3 = "                self.S[:, i, j] = cols[(ii, qj)][idx]\n"
assert old3 in t
add = '''        sp = S["spec"]
        if sp.get("stagger"):                                                      # приведение портов нечётных рядов к общей плоскости
            R0 = sp["elem"]["guide"][0][0]
            dd = np.array([sp["stagger"] if int(round(y / sp["rowpitch"])) % 2 else 0.0 for x, y in self.pos])
            def beta(f):
                k = 2 * np.pi * f / 299.792458
                return np.sqrt(k ** 2 - (1.8412 / R0) ** 2)
            for f in FR:
                ph = np.exp(-1j * beta(float(f)) * dd)[:, None, None]
                Et, Ep = self.E[f]
                self.E[f] = (Et * ph, Ep * ph)
            for k, f in enumerate(self.fs):
                p = np.exp(-1j * beta(f) * dd)
                self.S[k] *= np.outer(p, p)
'''
if "stagger" not in t:
    t = t.replace(old3, old3 + add, 1)
    open("synth.py", "w", encoding="utf-8").write(t)
print("ok")
