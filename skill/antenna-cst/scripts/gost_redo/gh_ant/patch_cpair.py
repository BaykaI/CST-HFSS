# -*- coding: utf-8 -*-
"""Замена drawings_metal плагина patch_1p575_cp_air на ЕСКД-версию (cpair_draw.py) + post_package: «PDF (3 листа)»;
в ghpkg — знак «поверхности не обрабатываются по данному чертежу» (gen_rough_none)."""
p = r"C:\WORK\gh_ant\ants\patch_1p575_cp_air.py"
s = open(p, encoding="utf-8").read()
i0 = s.index("def drawings_metal(G, A, P, d, logl, product):")
i1 = s.index("def passport_extra(P, st):")
new = open(r"C:\WORK\gost_redo\gh_ant\cpair_draw.py", encoding="utf-8").read()
s = s[:i0] + new + s[i1:]
old = '''    for p in (PK / "ПАСПОРТ.txt", PK / "01_STEP_STL" / "README.txt"):
        t = p.read_text(encoding="utf-8")
        p.write_text(t.replace("Vacuum — εr ?, tgδ 0", "воздух/вакуум — εr 1"), encoding="utf-8")
'''
new2 = '''    for p in (PK / "ПАСПОРТ.txt", PK / "01_STEP_STL" / "README.txt"):
        t = p.read_text(encoding="utf-8")
        p.write_text(t.replace("Vacuum — εr ?, tgδ 0", "воздух/вакуум — εr 1")
                      .replace("PDF (2 листа)", "PDF (3 листа: общий вид, пластины земли и патча)"), encoding="utf-8")
'''
assert old in s
s = s.replace(old, new2)
s = s.replace('''Металл/диэлектрик (kind=metal): STEP/STL тел; чертежи — свои (вид сверху, местные разрезы, развёртки пластин + DXF)."""''',
              '''Металл/диэлектрик (kind=metal): STEP/STL тел; чертежи — свои, по ЕСКД (общий вид с местными разрезами, чертежи
пластин земли и патча + DXF 1:1)."""''')
open(p, "w", encoding="utf-8").write(s)

q = r"C:\WORK\gh_ant\ghpkg.py"
t = open(q, encoding="utf-8").read()
anchor = "def _ellipse(S, c, a, b, n=72, lw=E.LW_THIN):"
add = '''def gen_rough_none(S):
    """Знак ГОСТ 2.309 «поверхности по данному чертежу не обрабатываются» (√ с окружностью) в правом верхнем углу —
    для деталей из листа (вырубка/лазер), у которых шероховатость не назначается."""
    x, y = S.W - 30, S.H - 17
    h = 3.5
    t = math.tan(math.radians(30))
    S.line((x, y), (x - h * t, y + h), E.LW_THIN, track=False)
    S.line((x, y), (x + 2 * h * t, y + 2 * h), E.LW_THIN, track=False)
    r = 0.9
    S.circle((x, y + 2 * r), r, E.LW_THIN, track=False)


'''
if "def gen_rough_none(" not in t:
    t = t.replace(anchor, add + anchor)
open(q, "w", encoding="utf-8").write(t)
print("ok")
