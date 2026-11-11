# -*- coding: utf-8 -*-
"""Одна сессия CST DesignEnvironment БЕЗ решателя (CST 2026 Python):
 1) копия итогового проекта N200P2_8ba9c5d3 -> pkg\\cst\\Vivaldi_7kV_N200P2.cst (без Temp и *.lok);
 2) в копии: STEP всех тел (model_all.stp), разрезы ДН (постобработка готовых мониторов ДН), число тел и объём;
 3) новый пустой проект MWS + макрос *_CST2024.bas -> число тел и объём (проверка макроса); проект проверки удаляется.
Свой DE закрывается в finally; чужие процессы CST не трогаются.
"C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" cst_session.py [copy|step|ff|bas ...]"""
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci

sys.stdout.reconfigure(encoding="utf-8")
SRC = Path(r"C:\WORK\viv7kv\runs\N200P2_8ba9c5d3")
OUT = Path(r"C:\WORK\viv7kv\pkg\cst")
NAME = "Vivaldi_7kV_N200P2"
FF = (0.5, 0.65, 0.8, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5)
TH = list(range(0, 181, 2))
LOG = OUT / "check_counts.txt"
CNT = ('Dim h As Integer\nh = FreeFile\nOpen "%s" For Append As #h\nPrint #h, "%s shapes=" & Solid.GetNumberOfShapes\n'
       'Dim i As Integer\nDim v As Double\nv = 0\nFor i = 0 To Solid.GetNumberOfShapes - 1\n'
       'v = v + Solid.GetVolume(Solid.GetNameOfShapeFromIndex(i))\nNext i\nPrint #h, "%s volume=" & CStr(v)\nClose #h')


def copy_project():
    dst = OUT / NAME
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copy2(SRC / "N200P2_8ba9c5d3.cst", OUT / (NAME + ".cst"))
    shutil.copytree(SRC / "N200P2_8ba9c5d3", dst, ignore=shutil.ignore_patterns("Temp", "*.lok"))
    big = [(str(f), f.stat().st_size) for f in dst.rglob("*") if f.is_file() and f.stat().st_size > 1e8]
    print("копия проекта:", dst, "файлов > 100 МБ:", big, flush=True)


def ff_code(fn):
    code = ['  Dim h As Integer, a, i As Long', '  h = FreeFile', '  Open "%s" For Output As #h' % fn]
    for fr in FF:
        code += ['  SelectTreeItem "Farfields\\farfield (f=%g) [1]"' % fr, '  FarfieldPlot.Reset',
                 '  FarfieldPlot.SetAxesType "user"', '  FarfieldPlot.Phistart 1, 0, 0', '  FarfieldPlot.Thetastart 0, 1, 0',
                 '  FarfieldPlot.SetPlotMode "realized gain"', '  FarfieldPlot.SetScaleLinear False', '  FarfieldPlot.Plot',
                 '  FarfieldPlot.SetScaleLinear True',
                 '  Print #h, "E %g " & FarfieldPlot.GetRadiationEfficiency & " " & FarfieldPlot.GetTotalEfficiency' % fr]
        for ph in (0, 90, 180, 270):
            code += ['  FarfieldPlot.Reset', '  FarfieldPlot.SetAxesType "user"', '  FarfieldPlot.Phistart 1, 0, 0',
                     '  FarfieldPlot.Thetastart 0, 1, 0', '  FarfieldPlot.SetPlotMode "realized gain"',
                     '  FarfieldPlot.SetScaleLinear False']
            code += ['  FarfieldPlot.AddListEvaluationPoint %d, %d, 0, "spherical", "frequency", %g' % (t, ph, fr) for t in TH]
            code += ['  FarfieldPlot.CalculateList ""']
            for lst, tag in (("Spherical abs", "A"), ("Spherical linear theta abs", "T"), ("Spherical linear phi abs", "P")):
                code += ['  a = FarfieldPlot.GetList("%s")' % lst, '  Print #h, "%s %g %d";' % (tag, fr, ph),
                         '  For i = 0 To UBound(a)', '    Print #h, " " & a(i);', '  Next i', '  Print #h, ""']
    code.append('  Close #h')
    return "Sub Main()\n" + "\n".join(code) + "\nEnd Sub\n"


def main(steps):
    OUT.mkdir(parents=True, exist_ok=True)
    if "copy" in steps:
        copy_project()
    if not ({"step", "ff", "bas", "count"} & set(steps)):
        return
    for f in OUT.rglob("*.lok"):
        f.unlink()
    de = ci.DesignEnvironment()
    print("свой DE pid:", de.pid() if hasattr(de, "pid") else "?", flush=True)
    de.set_quiet_mode(True)
    try:
        if {"step", "ff", "count"} & set(steps):
            prj = de.open_project(str(OUT / (NAME + ".cst")))
            if "count" in steps:
                prj.schematic.execute_vba_code("Sub Main()\n" + CNT % (LOG, "orig", "orig") + "\nEnd Sub\n", timeout=600)
            if "step" in steps:
                t0 = time.time()
                out = OUT / "model_all.stp"
                prj.schematic.execute_vba_code(
                    'Sub Main()\nWith STEP\n.Reset\n.FileName "%s"\n.WriteAll\nEnd With\nEnd Sub\n' % out, timeout=900)
                print("STEP: %s %s байт, %.1f мин" % (out, out.stat().st_size if out.exists() else "НЕТ",
                                                    (time.time() - t0) / 60), flush=True)
            if "ff" in steps:
                t0 = time.time()
                prj.schematic.execute_vba_code(ff_code(OUT / "ff_cuts.txt"), timeout=3600)
                print("ДН: %.1f мин" % ((time.time() - t0) / 60), flush=True)
            prj.close()
        if "bas" in steps:
            chk = OUT / "_bascheck"
            chk.mkdir(exist_ok=True)
            new = de.new_mws()
            new.save(str(chk / "bas.cst"), allow_overwrite=True)
            bas = (OUT / (NAME + "_CST2024.bas")).read_bytes().decode("cp1251")
            body = bas[bas.index("Sub Main()"):]
            t0 = time.time()
            new.schematic.execute_vba_code(body.replace("\r\n", "\n"), timeout=3600)
            new.schematic.execute_vba_code("Sub Main()\n" + CNT % (LOG, "bas", "bas") + "\nEnd Sub\n", timeout=600)
            print("макрос выполнен за %.1f мин" % ((time.time() - t0) / 60), flush=True)
            new.save()
            new.close()
    finally:
        de.close()
        print("свой DE закрыт", flush=True)
    if LOG.exists():
        print(LOG.read_text(encoding="cp1251", errors="replace"))


if __name__ == "__main__":
    main(sys.argv[1:] or ["copy", "count", "step", "ff", "bas"])
