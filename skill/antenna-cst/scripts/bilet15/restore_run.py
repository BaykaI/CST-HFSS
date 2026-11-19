# -*- coding: utf-8 -*-
"""Прогон восстановленного итогового варианта билета 15 (eps 25) в CST 2024, Python 3.9 без numpy.
  restore_run.py params.json tag mesh ff_list
Пишет runs/<tag>/: проект .cst, s11.json (f, re, im), zline.json, ff_<f>.txt (rad, tot, dBi по сечениям), log.txt"""
import json
import sys
import time
from pathlib import Path

sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries")
sys.path.insert(0, str(Path(__file__).parent))
import dplib as dl

PFILE, TAG, MESH = sys.argv[1], sys.argv[2], sys.argv[3]
FFS = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 and sys.argv[4] else []
d = dl.ROOT / "runs" / TAG
d.mkdir(parents=True, exist_ok=True)
LOG = d / "log.txt"


def log(msg):
    line = "%s %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


P = dict(dl.DEFAULT)
P.update(json.load(open(PFILE, encoding="utf-8"))["P"])
log("старт %s, сетка %s, ДН на %s" % (TAG, MESH, FFS))
de = dl.start_de()
log("DE pid %s" % de.pid())
prj_path = d / (TAG + ".cst")
prj = de.new_mws()
try:
    prj.save(str(prj_path), allow_overwrite=True)
    dl.build(prj, P, FFS, dl.MESH[MESH])
    prj.save()
    log("модель собрана, расчёт пошёл")
    st, dt = dl.solve(prj, d, timeout=6 * 3600, td=bool(dl.MESH[MESH].get("td")))
    prj.save()
    log("решатель: %s за %.1f мин" % (st, dt / 60))
    # S11 и сопротивление линии в порту
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    tp = "1D Results\\S-Parameters\\S1,1"
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    f = list(it.get_xdata())
    s = [complex(z) for z in it.get_ydata()]
    json.dump(dict(f=f, re=[z.real for z in s], im=[z.imag for z in s]), open(d / "s11.json", "w"))
    zl = {}
    for t in m3.get_tree_items():
        if "Line Impedance" in t or "Port Impedance" in t:
            try:
                j = m3.get_result_item(t, run_id=max(m3.get_run_ids(t)))
                y = [complex(z) for z in j.get_ydata()]
                zl[t] = [y[0].real, y[len(y) // 2].real, y[-1].real]
            except Exception as e:
                zl[t] = str(e)
    json.dump(zl, open(d / "zline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("S11 выгружен, Z линии в порту: %s" % zl)
    # ДН: реализованное усиление в сечениях phi=0 и 90, КПД (VBA из dplib.export_ff, без numpy)
    th = list(range(-180, 181, 2))
    for fq in FFS:
        fn = d / ("ff_%s.txt" % dl.ff_name(fq))
        pts = []
        for ph in (0, 90):
            for t in th:
                pts.append((t, ph) if t >= 0 else (-t, ph + 180))
        add = "\n".join('  FarfieldPlot.AddListEvaluationPoint %g, %g, 0, "spherical", "frequency", %g' % (a, b, fq)
                        for a, b in pts)
        code = ('  SelectTreeItem "Farfields\\%s [1]"\n'
                '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n  FarfieldPlot.SetScaleLinear True\n'
                '  FarfieldPlot.Plottype "3d"\n  FarfieldPlot.Plot\n%s\n  FarfieldPlot.CalculateList ""\n'
                '  Dim a, i As Long, h As Integer\n  a = FarfieldPlot.GetList("Spherical abs")\n'
                '  h = FreeFile\n  Open "%s" For Output As #h\n'
                '  Print #h, "rad=" & FarfieldPlot.GetRadiationEfficiency\n'
                '  Print #h, "tot=" & FarfieldPlot.GetTotalEfficiency\n'
                '  For i = 0 To UBound(a)\n    Print #h, a(i)\n  Next i\n  Close #h' % (dl.ff_name(fq), add, fn))
        prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=1800)
        log("ДН %.3f ГГц выгружена" % fq)
    prj.save()
    log("ГОТОВО")
except Exception as e:
    log("ОШИБКА %r" % e)
    raise
finally:
    try:
        prj.close()
    except Exception:
        pass
