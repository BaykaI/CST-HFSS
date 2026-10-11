# -*- coding: utf-8 -*-
"""Выгрузка дальнего поля из рассчитанного проекта (свой DE): КПД и 3D ДН (реализованное усиление) через ASCIIExport.
  extract.py <tag> [img]      -> runs/<tag>/ff/*.txt, runs/<tag>/ff.npz, дополняет metrics.json; признак runs/<tag>/ff_done.txt"""
import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\prod\patch22")
import p22lib as L

STEP_EFF, STEP_CUT = 3.0, 1.0


def ff_tree(prj, d):
    fn = d / "_fftree.txt"
    L.V(prj, '  Dim h As Integer, s As String\n  h = FreeFile\n  Open "%s" For Output As #h\n'
             '  s = Resulttree.GetFirstChildName("Farfields")\n  While s <> ""\n    Print #h, s\n    s = Resulttree.GetNextItemName(s)\n  Wend\n'
             '  Close #h' % fn, 300)
    return [ln.strip() for ln in fn.read_text(errors="replace").splitlines() if ln.strip()]


def export3d(prj, item, fr, step, fn):
    """3D ДН реализованного усиления на частоте fr -> текст; возвращает (КПД изл., КПД полный)."""
    ef = Path(str(fn) + ".eff")
    L.V(prj, '''  SelectTreeItem "%s"
  With FarfieldPlot
    .Reset
    .Plottype "3D"
    .Vary "angle1"
    .Step "%g"
    .Step2 "%g"
    .SetLockSteps True
    .SetPlotRangeOnly False
    .SetThetaStart "0"
    .SetThetaEnd "180"
    .SetPhiStart "0"
    .SetPhiEnd "360"
    .SetTheta360 False
    .SetFrequency "%g"
    .SetPlotMode "realized gain"
    .SetScaleLinear False
    .SetCoordinateSystemType "spherical"
    .SetAutomaticCoordinateSystem True
    .Origin "bbox"
    .Plot
  End With
  Dim h As Integer
  h = FreeFile
  Open "%s" For Output As #h
  Print #h, FarfieldPlot.GetRadiationEfficiency & " " & FarfieldPlot.GetTotalEfficiency
  Close #h
  With ASCIIExport
    .Reset
    .FileName "%s"
    .Execute
  End With''' % (item, step, step, fr, ef, fn), 1800)
    a = ef.read_text(errors="replace").split()
    return float(a[0].replace(",", ".")), float(a[1].replace(",", "."))


def parse3d(fn):
    rows = []
    for ln in open(fn, errors="replace"):
        s = ln.split()
        if len(s) >= 7:
            try:
                rows.append([float(v.replace(",", ".")) for v in s[:8]])
            except ValueError:
                pass
    return np.array(rows)


def main(tag, img=False):
    d = L.RUNS / tag
    fd = d / "ff"; fd.mkdir(exist_ok=True)
    de = L.start_de()
    prj = de.open_project(str(d / (tag + ".cst")))
    out = {}
    try:
        items = ff_tree(prj, d)
        print(tag, "дальнее поле:", items, flush=True)
        item = [i for i in items if "broadband" in i][0]
        disc = {}
        for i in items:                                  # дискретные мониторы "farfield (f=2.2) [1]" - точнее широкополосного
            if "(f=" in i:
                disc["%.3f" % float(i.split("(f=")[1].split(")")[0])] = i
        eff = {}
        t0 = time.time()
        for fr in L.EFF_FREQS:
            fn = fd / ("ff3d_%.3f.txt" % fr)
            it = disc.get("%.3f" % fr, item)
            er, et = export3d(prj, it, fr, STEP_EFF, fn)
            er, et = 10 ** (er / 10), 10 ** (et / 10)      # GetRadiation/TotalEfficiency в логарифм. режиме -> дБ
            if "%.3f" % fr in disc:
                fb = fd / ("ff3d_bb_%.3f.txt" % fr)          # для сравнения: широкополосный монитор
                eb = export3d(prj, item, fr, STEP_EFF, fb)
            else:
                eb = (er, et)
            A = parse3d(fn)                 # theta, phi, |G| dBi, |Gth| dBi, ph, |Gph| dBi, ph, AR
            ib = np.argmax(A[:, 2])
            bs = A[A[:, 0] == 0.0]
            eff["%.3f" % fr] = dict(eff_rad=er, eff_tot=et, g_max=float(A[ib, 2]), th_max=float(A[ib, 0]), ph_max=float(A[ib, 1]),
                                    g_bs=float(bs[:, 2].max()), src="discrete" if "%.3f" % fr in disc else "broadband",
                                    eff_rad_bb=float(10 ** (eb[0] / 10)) if "%.3f" % fr in disc else er,
                                    eff_tot_bb=float(10 ** (eb[1] / 10)) if "%.3f" % fr in disc else et)
        print(tag, "КПД/усиление по частоте: %.1f мин" % ((time.time() - t0) / 60), flush=True)
        for fr in L.FF_FREQS:
            fn = fd / ("ff3d_fine_%.3f.txt" % fr)
            export3d(prj, disc.get("%.3f" % fr, item), fr, STEP_CUT, fn)
            A = parse3d(fn)
            out["ff_%.3f" % fr] = A
        if img:
            print(tag, "картинки:", L.export_images(prj, d / "img"), flush=True)
            for fr in L.FF_FREQS:
                p = d / "img" / ("ff3d_%.3f.png" % fr)
                try:
                    L.V(prj, '  SelectTreeItem "%s"\n  FarfieldPlot.Reset\n  FarfieldPlot.Plottype "3D"\n  FarfieldPlot.SetFrequency "%g"\n'
                             '  FarfieldPlot.SetPlotMode "realized gain"\n  FarfieldPlot.SetScaleLinear False\n  FarfieldPlot.Plot\n'
                             '  Plot.RestoreView "Perspective"\n  Plot.Update\n  Plot.ExportImage "%s", 1400, 1100' % (item, fr, p), 600)
                except Exception as e:
                    print("3D ДН картинка", fr, repr(e)[:150], flush=True)
        prj.save()
    finally:
        prj.close(); de.close()
    np.savez(d / "ff.npz", **out)
    mp = d / "metrics.json"
    m = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else {}
    m["ff"] = eff
    mp.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print(tag, " ".join("%s:%.2f/%.2f/%.1f/%.1f" % (k, x["eff_rad"], x["eff_tot"], x["g_max"], x["g_bs"]) for k, x in eff.items()), flush=True)


if __name__ == "__main__":
    tag = sys.argv[1]
    try:
        main(tag, img=len(sys.argv) > 2 and sys.argv[2] == "img")
        (L.RUNS / tag / "ff_done.txt").write_text("ok", encoding="utf-8")
    except Exception:
        tb = traceback.format_exc(); print(tb, flush=True)
        (L.RUNS / tag / "ff_done.txt").write_text("ERR\n" + tb, encoding="utf-8")
