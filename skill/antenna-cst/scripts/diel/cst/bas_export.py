# -*- coding: utf-8 -*-
"""Макросы .bas для CST 2024: строят модель с нуля (параметры + записи History List).

Перехватываем те же вызовы, которыми модель строится из Python (add_to_history / StoreParameter), и пишем их
в VBA-макрос. Запуск в CST 2024: Macros -> Run Macro -> файл .bas (в новом проекте MWS)."""
import re
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\diel\cst")


class _Fake:
    def __init__(self):
        self.hist, self.params = [], []
        me = self

        class M3:
            def add_to_history(self, name, code):
                me.hist.append((name, code))

        class Sch:
            def execute_vba_code(self, code, timeout=0):
                for m in re.finditer(r'StoreParameter "([^"]+)", "([^"]*)"', code):
                    me.params.append((m.group(1), m.group(2)))

        self.model3d, self.schematic = M3(), Sch()


def _vb(s):
    return s.replace('"', '""')


def write_bas(path, params, hist, title):
    out = ["' %s" % title, "' Макрос для CST Studio Suite 2024+: Macros -> Run Macro (в пустом проекте MWS).",
           "' Строит параметрическую модель с нуля; затем Simulation -> Start.", "Option Explicit", "", "Sub Main", ""]
    out.append("  ' --- параметры")
    for k, v in params:
        out.append('  StoreParameter "%s", "%s"' % (k, v))
    out.append("  Dim s As String")
    for name, code in hist:
        out.append("")
        out.append("  ' --- " + name)
        lines = code.split("\n")
        out.append('  s = "%s"' % _vb(lines[0]))
        for ln in lines[1:]:
            out.append('  s = s & vbCrLf & "%s"' % _vb(ln))
        out.append('  AddToHistory "%s", s' % _vb(name))
    out += ["", "  RebuildOnParametricChange False, False", "End Sub", ""]
    Path(path).write_text("\r\n".join(out), encoding="cp1251", errors="replace")


def em_bas(path, over=None):
    import celllib2 as c2
    P = dict(c2.DEFAULT)
    P.update(over or {})
    f = _Fake()
    c2.build(f, P)
    write_bas(path, f.params, f.hist, "ЭМ-модель измерительной ячейки 16x8 (пластина между портами), FD-решатель")
    return len(f.hist)


def stand_bas(path):
    import stand5 as s5
    import stand2 as s2
    f = _Fake()
    H = f.model3d.add_to_history
    f.params = [(n, str(v)) for n, v, _ in s2.PAR]
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    s2.materials(H)
    s5.build5(H)
    write_bas(path, f.params, f.hist, "Механическая модель стенда смены образца 16x8 (v5)")
    return len(f.hist)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\WORK\diel\cst\mech\stand4")
    print("ЭМ:", em_bas(out / "Ячейка_16x8_ЭМ_CST2024.bas", {"smp": 1}))
    print("стенд:", stand_bas(out / "Стенд_16x8_CST2024.bas"))
