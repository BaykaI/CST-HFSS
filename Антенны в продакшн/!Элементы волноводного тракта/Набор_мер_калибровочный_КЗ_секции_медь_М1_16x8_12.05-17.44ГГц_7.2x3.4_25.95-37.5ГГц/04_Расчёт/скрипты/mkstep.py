# -*- coding: utf-8 -*-
"""STEP деталей набора мер (CST 2026, по одному проекту на деталь). Оси: x ∥ a (широкая стенка), y ∥ b, z - ось канала;
рабочий торец А - z = 0. Углы окна в модели острые (на ЭЭО R ≤ 0,1 / 0,08 - см. чертёж).
python mkstep.py -> C:\\WORK\\calkit\\step\\*.stp"""
import json
import time
from pathlib import Path

import cst.interface as ci

ROOT = Path(r"C:\WORK\calkit")
OUT = ROOT / "step"
OUT.mkdir(exist_ok=True)
TMP = ROOT / "cst_tmp"
TMP.mkdir(exist_ok=True)
K = json.loads((ROOT / "kit.json").read_text(encoding="utf-8"))


def outline(W, ch):
    h = W / 2
    return [(-h + ch, -h), (h - ch, -h), (h, -h + ch), (h, h - ch), (h - ch, h), (-h + ch, h), (-h, h - ch), (-h, -h + ch),
            (-h + ch, -h)]


def extrude(name, pts, L):
    s = ['With Extrude', '.Reset', '.Name "%s"' % name, '.Component "part"', '.Material "Copper"', '.Mode "Pointlist"',
         '.Height "%.4f"' % L, '.Twist "0.0"', '.Taper "0.0"', '.Origin "0.0", "0.0", "0.0"',
         '.Uvector "1.0", "0.0", "0.0"', '.Vvector "0.0", "1.0", "0.0"', '.Point "%.4f", "%.4f"' % pts[0]]
    s += ['.LineTo "%.4f", "%.4f"' % p for p in pts[1:]]
    return "\n".join(s + ['.Create', 'End With'])


def parts():
    for key, k in K.items():
        tag = "16x8" if key == "16x8" else "7.2x3.4"
        code = {"16x8": ("МГТУ.468541.201", "МГТУ.468517.201"), "72x34": ("МГТУ.468541.202", "МГТУ.468517.202")}[key]
        for s in k["sec"]:
            yield ("%s%s_Секция_%s_%s_L%.3f" % (code[0], s["suf"], tag, s["lab"].replace("/", "-"), s["L"]), k, s["L"], True)
        yield ("%s_КЗ_%s_L%.1f" % (code[1], tag, k["Lsc"]), k, k["Lsc"], False)


def main():
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    try:
        for name, k, L, window in parts():
            prj = de.new_mws()
            prj.save(str(TMP / "p.cst"), allow_overwrite=True)
            H = prj.model3d.add_to_history
            V = lambda c: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=600)
            H("units", 'With Units\n.SetUnit "Length", "mm"\nEnd With')
            H("mat", 'With Material\n.Reset\n.Name "Copper"\n.Folder ""\n.Type "Lossy metal"\n.Mu "1"\n.Sigma "5.8e7"\n'
                     '.Colour "0.85", "0.5", "0.3"\n.Create\nEnd With')
            H("body", extrude("body", outline(k["W"], k["ch"]), L))
            cut = []
            if window:
                a2, b2 = k["a"] / 2, k["b"] / 2
                H("win", 'With Brick\n.Reset\n.Name "win"\n.Component "part"\n.Material "Copper"\n'
                         '.Xrange "%.4f", "%.4f"\n.Yrange "%.4f", "%.4f"\n.Zrange "-1", "%.4f"\n.Create\nEnd With'
                  % (-a2, a2, -b2, b2, L + 1))
                cut.append("win")
            for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                n = "h%d" % i
                H(n, 'With Cylinder\n.Reset\n.Name "%s"\n.Component "part"\n.Material "Copper"\n.OuterRadius "%.4f"\n'
                     '.InnerRadius "0"\n.Axis "z"\n.Zrange "-1", "%.4f"\n.Xcenter "%.4f"\n.Ycenter "%.4f"\n.Segments "0"\n'
                     '.Create\nEnd With' % (n, k["d"] / 2, L + 1, sx * k["A"] / 2, sy * k["A1"] / 2))
                cut.append(n)
            for n in cut:
                H("sub " + n, 'Solid.Subtract "part:body", "part:%s"' % n)
            st = OUT / (name + ".stp")
            tmp = OUT / "_tmp.stp"                       # кириллица в пути VBA ломает экспорт - пишем латиницей
            for f in (st, tmp):
                if f.exists():
                    f.unlink()
            V('With STEP\n.Reset\n.FileName "%s"\n.WriteAll\nEnd With' % tmp)
            if tmp.exists():
                tmp.rename(st)
            print("%-55s %s" % (name, "OK %.0f КБ" % (st.stat().st_size / 1024) if st.exists() else "НЕТ"), flush=True)
            prj.close()
            time.sleep(0.5)
    finally:
        de.close()


if __name__ == "__main__":
    main()
