# -*- coding: utf-8 -*-
"""Луч решётки N x N: одновременное возбуждение портов с фазовым сдвигом.

  run_beam.py <проект.cst> <N> <theta0> <phi0> <f_мон> <метка> [f_расч=14.25]

Фазы портов как у фазовращателей: рассчитаны на f_расч и постоянны.
Во временном решателе фазовый сдвиг реализуется задержкой, точной на опорной
частоте, поэтому опорная частота = частоте монитора дальнего поля f_мон:
на ней фазы на портах в точности равны заданным. Для каждой частоты - свой прогон.

Выход: out/<метка>_cut.txt - сечения реализованного усиления, дБи:
плоскость сканирования (phi0) и ортогональная, theta от -90 до 90.
Свой экземпляр CST, тихий режим, счёт локальный."""
import math
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci

W = Path(r"C:\WORK\viv")
src, N = Path(sys.argv[1]), int(sys.argv[2])
th0, ph0, fmon, tag = float(sys.argv[3]), float(sys.argv[4]), sys.argv[5], sys.argv[6]
opts = dict(a.split("=", 1) for a in sys.argv[7:] if "=" in a)
fdes = float(opts.get("fdes", 14.25))
d = float(opts.get("d", 12.0))           # шаг решётки, мм
# амплитудное распределение: taper=<УБЛ дБ>,<n> - разделимое Тейлора, иначе равномерное
if "taper" in opts:
    sys.path.insert(0, r"C:\WORK\viv")
    from taylor import taylor
    sl, nb = opts["taper"].split(",")
    wt = taylor(N, float(sl), int(nb))
else:
    wt = [1.0] * N

dst = W / "work" / (tag + ".cst")
dst.parent.mkdir(exist_ok=True)
for p in (dst, dst.with_suffix("")):
    if p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
    elif p.exists():
        p.unlink()
shutil.copy2(src, dst)
shutil.copytree(src.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))

k0 = 2 * math.pi * fdes * 1e9 / 299792458.0 * 1e-3
u = math.sin(math.radians(th0)) * math.cos(math.radians(ph0))
v = math.sin(math.radians(th0)) * math.sin(math.radians(ph0))
exc = []
for n in range(N * N):
    x = (n % N - (N - 1) / 2) * d
    y = (n // N - (N - 1) / 2) * d
    ph = -math.degrees(k0 * (x * u + y * v))
    amp = wt[n % N] * wt[n // N]
    exc.append('  .SetExcitationValues "port", "%d", 1, %.5f, %.4f' % (n + 1, amp, ph))

de = ci.DesignEnvironment()
de.set_quiet_mode(True)
prj = de.open_project(str(dst))
V = lambda code, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
V('  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "StepsPerWaveNear", "20"\n'
  '    .Set "StepsPerWaveFar", "20"\n  End With\n  On Error Resume Next\n' +
  "\n".join('  Monitor.Delete "farfield (f=%s)"' % f for f in ("13.5", "14.25", "15") if f != fmon))
V('  With CombineResults\n  .Reset\n  .SetOffsetType "phase"\n  .SetReferenceFrequency %s\n'
  '  .EnableAutomaticLabeling False\n  .SetLabel "beam"\n  .SetNone\n%s\n  .AddToExcitationList\n'
  '  End With\n'
  '  With Solver\n  .StimulationPort "Selected"\n  .ResetExcitationModes\n'
  '  .ActivateExcitation "Simultaneous", "beam", "1", "True"\n  End With' % (fmon, "\n".join(exc)))
prj.save()
t0 = time.time()
V("  Dim ok As Boolean\n  ok = Solver.Start", 36000)
dt = (time.time() - t0) / 60
prj.save()

# сечения реализованного усиления
out = W / "out" / (tag + "_cut.txt")
cuts = [ph0, ph0 + 90]
code = ['  Dim items As Variant, i As Long, nm As String, h As Integer, th As Double, k As Integer',
        '  nm = ""',
        '  Dim t As String',
        '  t = Resulttree.GetFirstChildName("Farfields")',
        '  Do While t <> ""',
        '    If InStr(t, "beam") > 0 Then nm = t',
        '    t = Resulttree.GetNextItemName(t)',
        '  Loop',
        '  SelectTreeItem nm',
        '  h = FreeFile',
        '  Open "%s" For Output As #h' % out,
        '  Print #h, "# " & nm']
for c in cuts:
    code += ['  FarfieldPlot.Reset', '  FarfieldPlot.SetPlotMode "realized gain"',
             '  FarfieldPlot.SetScaleLinear False',
             '  For th = -90 To 90 Step 1',
             '    If th < 0 Then',
             '      FarfieldPlot.AddListEvaluationPoint -th, %s, 0, "spherical", "frequency", %s' % (c + 180, fmon),
             '    Else',
             '      FarfieldPlot.AddListEvaluationPoint th, %s, 0, "spherical", "frequency", %s' % (c, fmon),
             '    End If',
             '  Next th',
             '  FarfieldPlot.CalculateList ""',
             '  items = FarfieldPlot.GetList("Spherical abs")',
             '  k = 0',
             '  For th = -90 To 90 Step 1',
             '    Print #h, "%g " & th & " " & items(k)' % c,
             '    k = k + 1',
             '  Next th']
code += ['  Close #h']
V("\n".join(code), 1800)
de.close()
print("%s: луч (%g, %g) на %s ГГц, решатель %.1f мин -> %s" % (tag, th0, ph0, fmon, dt, out), flush=True)
