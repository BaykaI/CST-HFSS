# -*- coding: utf-8 -*-
"""Перекрёстная проверка лучшей точки другим решателем: частотный (тетраэдры, адаптация сетки) на кластере DC.
  fd_check.py <tag_источник> <tag_fd>"""
import json
import shutil
import sys
import time

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl

src, tag = sys.argv[1], sys.argv[2]
d = gl.ROOT / "runs" / tag
if d.exists():
    shutil.rmtree(d, ignore_errors=True)
d.mkdir(parents=True)
shutil.copy(gl.ROOT / "runs" / src / (src + ".cst"), d / (tag + ".cst"))
P = json.load(open(gl.ROOT / "runs" / src / "metrics.json", encoding="utf-8"))["params"]
de = gl.start_de()
prj = de.open_project(str(d / (tag + ".cst")))
H = prj.model3d.add_to_history
H("fd mesh", 'With Mesh\n.MeshType "Tetrahedral"\nEnd With\n'
             'With MeshSettings\n.SetMeshType "Tet"\n.Set "Version", 1%\n.Set "StepsPerWaveNear", "6"\n.Set "StepsPerWaveFar", "6"\nEnd With')
H("fd solver", 'ChangeSolverType "HF Frequency Domain"\n'
               'With FDSolver\n.Reset\n.SetMethod "Tetrahedral", "General purpose"\n.Stimulation "All", "All"\n'
               '.ResetExcitationList\n.AccuracyHex "1e-6"\n.AccuracyTet "1e-5"\n.AddMonitorSamples "True"\n'
               '.ResetSampleIntervals "All"\n.AddSampleInterval "fmin", "fmax", "", "Automatic", "True"\n'
               '.AddSampleInterval "0.88", "", "1", "Single", "False"\n.AddSampleInterval "0.92", "", "1", "Single", "False"\n'
               '.AddSampleInterval "0.96", "", "1", "Single", "False"\n.AddSampleInterval "1.71", "", "1", "Single", "False"\n'
               '.AddSampleInterval "1.795", "", "1", "Single", "False"\n.AddSampleInterval "1.88", "", "1", "Single", "False"\n'
               '.MeshAdaptionTet "True"\n.NormingImpedance "50"\nEnd With')
t0 = time.time()
prj.model3d.add_to_history("distributed computing", gl.DC_BLOCK)
V = lambda c, t=600: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
V('  StoreParameter "ci", "1"\n  RebuildOnParametricChange False, False')
prj.save()
V('  With ParameterSweep\n    .SetSimulationType "Frequency"\n    .UseDistributedComputing "True"\n'
  '    .DeleteAllSequences\n    .AddSequence "S"\n    .AddParameter_ArbitraryPoints "S", "ci", "1"\n  End With')
V("  ParameterSweep.Start", 5400)
prj.save()
f, s = gl.read_s11(d / (tag + ".cst"))
m = gl.metrics(f, s); m["t_min"] = (time.time() - t0) / 60; m["params"] = P
try:
    m["eff"], m["pat"], m["tilt"] = gl.sleeve_ff(prj, d)
except Exception as e:
    m["eff_err"] = repr(e)[:200]
np.savez(d / "s11.npz", f=f, s11=s)
(d / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
g = np.abs(s); v = (1 + g) / (1 - g); b8 = (f >= 0.88) & (f <= 0.96); b3 = (f >= 1.71) & (f <= 1.88)
print("FD %s: B8 %.3f B3 %.3f, %.0f мин, точек %d" % (tag, v[b8].max(), v[b3].max(), m["t_min"], len(f)), m.get("eff"), m.get("eff_err", ""))
prj.close(); de.close()
