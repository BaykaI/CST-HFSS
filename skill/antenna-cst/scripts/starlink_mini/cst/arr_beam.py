# -*- coding: utf-8 -*-
"""Новый луч на уже построенной решётке: копия проекта (без Result), новое одновременное возбуждение и монитор ДН, TD.
  arr_beam.py src_tag new_tag '{"fref": 14.25, "pol": "L", "th0": 0, "ph0": 0, "ff": [14.25]}'
Метка возбуждения = new_tag (короткая), её же ищет arr_post.py через info.json["label"]."""
import json
import math
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import arr  # noqa: E402
import cell  # noqa: E402

src, new = sys.argv[1], sys.argv[2]
B = json.loads(sys.argv[3])
S = arr.ROOT / src
D = arr.ROOT / new
info = json.load(open(S / "info.json", encoding="utf-8"))
A = dict(info["A"])
A.update(B)
label = "b_" + new.replace("-", "_")[:20]
if D.exists():
    shutil.rmtree(D, ignore_errors=True)
D.mkdir(parents=True)
shutil.copy2(S / (src + ".cst"), D / (new + ".cst"))
if A.get("keep"):
    # вместе с Result: готовая матрица PBA (HexMatrix, Model.sam) - решатель может не пересчитывать её (18 мин, 57 ГБ ОЗУ)
    skip = lambda d, n: [x for x in n if x in ("Temp", "ModelCache") or x.endswith(".lok") or x.endswith(".ffm") or x.endswith(".fme")]
else:
    skip = lambda d, n: [x for x in n if x in ("Result", "Temp", "ModelCache") or x.endswith(".lok")]
shutil.copytree(S / src, D / new, ignore=skip)
log = lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True)
pts = arr.lattice(A["sel"])
w = arr.weights(pts, A, info["P"])
code = ('  With CombineResults\n    .Reset\n    .SetMonitorType "frequency"\n    .SetOffsetType "phase"\n'
        '    .SetReferenceFrequency "%g"\n    .EnableAutomaticLabeling "False"\n    .SetLabel "%s"\n    .SetNone\n' % (A["fref"], label))
code += "".join('    .SetExcitationValues "port", "%d", 1, "%.6g", "%.4f"\n' % (i + 1, abs(c), math.degrees(math.atan2(c.imag, c.real)))
                for i, c in enumerate(w))
code += '    .AddToExcitationList\n  End With\n'
code += ('  With Solver\n    .ResetExcitationModes\n    .SParameterPortExcitation "False"\n    .StimulationPort "Selected"\n'
         '    .SetSimultaneousExcitationOffset "Phaseshift"\n    .PhaseRefFrequency "%g"\n'
         '    .ActivateExcitation "Simultaneous", "%s", "1", "True"\n  End With\n' % (A["fref"], label))
if A.get("threads"):
    # растеризатор PBA при 32 потоках съедал 57 ГБ ОЗУ на 15,6 млн ячеек - ограничиваем число потоков
    code += '  With Solver\n    .UseParallelization "True"\n    .MaximumNumberOfThreads "%d"\n  End With\n' % int(A["threads"])
# мониторы ДН - только через историю: монитор, заданный напрямую VBA, решатель считает, но FarfieldPlot его не вычисляет
have = set(info["A"].get("ff", []))
mon = "".join('With Monitor\n.Reset\n.Name "ff%d"\n.Domain "Frequency"\n.FieldType "Farfield"\n.MonitorValue "%g"\n'
              '.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With\n' % (int(round(f * 1000)), f)
              for f in A.get("ff", []) if f not in have)
de = cell.start_de(clean=False)
prj = de.open_project(str(D / (new + ".cst")))
try:
    # в истории лучей нет: возбуждение и монитор задаются напрямую (без перестроения геометрии)
    if mon:
        prj.model3d.add_to_history("farfield monitors " + label, mon)
    prj.schematic.execute_vba_code("Sub Main()\n  On Error Resume Next\n" + code + "End Sub\n", timeout=3600)
    prj.save()
    out = dict(A=A, P=info["P"], n=info["n"], info=info.get("info"), label=label, src=src, cells=info.get("cells"))
    (D / "info.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    log("луч %s: %s-КП, θ0 %g°, φ0 %g°, fref %g ГГц; решатель..." % (new, A["pol"], A["th0"], A["ph0"], A["fref"]))
    t0 = time.time()
    st = arr.vread(prj, D, '  Dim ok As Boolean\n  ok = Solver.Start\n  Dim h As Integer\n  h = FreeFile\n'
                           '  Open "@OUT@" For Output As #h\n  Print #h, "ok=" & ok\n  Close #h', "solver", 6 * 3600)
    log("решатель:", st.strip(), "%.1f мин" % ((time.time() - t0) / 60))
    prj.save()
finally:
    prj.close()
