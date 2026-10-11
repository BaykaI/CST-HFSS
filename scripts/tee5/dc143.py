# -*- coding: utf-8 -*-
"""Перенос тройника на 14,3 ГГц: три коэффициента подобия, перебор на кластере.

kc - центральная секция (xV, yV, zV; xV3 = xV),
kH - элементы Н-плеча (окно xV2, zV2; штырь r1, x1, h1; ступенька пола hs, ls),
kE - элементы Е-плеча (ступенька yV3, zV3; брусок x2, z2, h2).
Размеры задаются выражениями от kc, kH, kE, высоты - от пола секции.

Перебор - параметрический CST (ParameterSweep) с раздачей вариантов на кластер
(UseDistributedComputingForParameters). Результаты по каждому варианту читаются
через cst.results (run id -> набор параметров -> S-параметры).
Свой экземпляр CST, тихий режим, чужие не трогаются."""
import json
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci
import cst.results as cr

sys.path.insert(0, r"C:\WORK\tee5")
import t5

SRC = Path(r"C:\WORK\tee5\tee5_final.cst")
PRJ = Path(r"C:\WORK\tee5\dc143\tee143.cst")
OUT = PRJ.parent
BAND = (13.9, 14.7)

KC = sys.argv[1] if len(sys.argv) > 1 else "0.972;0.979"
KH = sys.argv[2] if len(sys.argv) > 2 else "0.972;0.979"
KE = sys.argv[3] if len(sys.argv) > 3 else "0.935;0.945;0.955;0.965"
NEW = "--new" in sys.argv

# итоговые размеры для 14,0 ГГц
B = dict(xV=14.884, yV=6.527, zV=34.4, xV2=4.016, zV2=18.633, yV3=7.877, zV3=9.312,
         r1=1.524, h1=2.779, x1=13.638, x2=2.622, z2=6.933, h2=14.496, hs=0.908, ls=3.851)
y0_old = (8 - B["yV"]) / 2
EXPR = [
    ("kc", "0.979"), ("kH", "0.979"), ("kE", "0.955"),
    ("xV", "%g*kc" % B["xV"]), ("yV", "%g*kc" % B["yV"]), ("zV", "%g*kc" % B["zV"]),
    ("xV3", "xV"),
    ("xV2", "%g*kH" % B["xV2"]), ("zV2", "%g*kH" % B["zV2"]),
    ("r1", "%g*kH" % B["r1"]), ("x1", "%g*kH" % B["x1"]),
    ("h1", "(b-yV)/2+%g*kH" % round(B["h1"] - y0_old, 4)),
    ("hs", "%g*kH" % B["hs"]), ("ls", "%g*kH" % B["ls"]),
    ("yV3", "%g*kE" % B["yV3"]), ("zV3", "%g*kE" % B["zV3"]),
    ("x2", "%g*kE" % B["x2"]), ("z2", "%g*kE" % B["z2"]),
    ("h2", "(b-yV)/2+%g*kE" % round(B["h2"] - y0_old, 4)),
    ("Lg", "10"), ("f_min", "13.3"), ("f_max", "15.3"),
]
DC = '''With Solver
.UseParallelization "True"
.MaximumNumberOfThreads "1024"
.MaximumNumberOfCPUDevices "2"
.RemoteCalculation "False"
.UseDistributedComputing "True"
.MaxNumberOfDistributedComputingPorts "64"
.DistributeMatrixCalculation "True"
.MPIParallelization "False"
.AutomaticMPI "False"
.HardwareAcceleration "False"
End With
UseDistributedComputingForParameters "True"
MaxNumberOfDistributedComputingParameters "16"
UseDistributedComputingMemorySetting "False"
MinDistributedComputingMemoryLimit "0"
UseDistributedComputingSharedDirectory "False"'''


def vswr_worst(y_db, x):
    band = [(f, s) for f, s in zip(x, y_db) if BAND[0] <= f <= BAND[1]]
    w = max(band, key=lambda r: r[1])
    return t5.vswr(w[1])


def main():
    if "--read" in sys.argv:
        return read_results()
    if NEW or not PRJ.exists():
        OUT.mkdir(exist_ok=True)
        for p in (PRJ, PRJ.with_suffix("")):
            if p.is_dir():
                shutil.rmtree(p, ignore_errors=True)
            elif p.exists():
                p.unlink()
        shutil.copy2(SRC, PRJ)
        shutil.copytree(SRC.with_suffix(""), PRJ.with_suffix(""), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    prj = de.open_project(str(PRJ))
    V = lambda code, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)

    V("\n".join('  StoreParameter "%s", "%s"' % kv for kv in EXPR) +
      "\n  On Error Resume Next\n  DeleteResults\n  On Error GoTo 0\n"
      "  RebuildOnParametricChange False, False", 1800)
    prj.model3d.add_to_history("distributed computing", DC)
    V('  With MeshSettings\n    .SetMeshType "Hex"\n'
      '    .Set "StepsPerWaveNear", "20"\n    .Set "StepsPerWaveFar", "20"\n  End With')
    prj.save()

    sweep = ('  With ParameterSweep\n    .SetSimulationType "Transient"\n'
             '    .UseDistributedComputing "True"\n'
             '    .DeleteAllSequences\n    .AddSequence "S"\n'
             '    .AddParameter_ArbitraryPoints "S", "kc", "%s"\n'
             '    .AddParameter_ArbitraryPoints "S", "kH", "%s"\n'
             '    .AddParameter_ArbitraryPoints "S", "kE", "%s"\n'
             '  End With' % (KC, KH, KE))
    V(sweep)
    n = len(KC.split(";")) * len(KH.split(";")) * len(KE.split(";"))
    print("вариантов в переборе: %d, старт %s" % (n, time.strftime("%H:%M:%S")), flush=True)
    t0 = time.time()
    V("  ParameterSweep.Start", 36000)
    print("перебор завершён за %.1f мин" % ((time.time() - t0) / 60), flush=True)
    prj.save()
    de.close()
    read_results()


def read_results():
    import math
    pf = cr.ProjectFile(str(PRJ), allow_interactive=True)
    m3 = pf.get_3d()
    rows = []
    for rid in m3.get_run_ids("1D Results\\S-Parameters\\S2,2", skip_nonparametric=True):
        par = m3.get_parameter_combination(rid)
        rec = dict(run=rid, kc=par.get("kc"), kH=par.get("kH"), kE=par.get("kE"))
        try:
            for k in (1, 2, 3, 4):
                it = m3.get_result_item("1D Results\\S-Parameters\\S%d,%d" % (k, k), run_id=rid)
                x = it.get_xdata()
                y = [20 * math.log10(max(abs(complex(v)), 1e-12)) for v in it.get_ydata()]
                rec["p%d" % k] = round(vswr_worst(y, x), 3)
                i = min(range(len(y)), key=lambda j: y[j])
                rec["f%d" % k] = round(x[i], 3)
            rec["max"] = max(rec["p%d" % k] for k in (1, 2, 3, 4))
        except Exception as e:
            rec["error"] = str(e)[:80]
        rows.append(rec)
    rows.sort(key=lambda r: r.get("max", 99))
    (OUT / "results.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print("\n  kc     kH     kE    | КСВН 1   2     3,4  | минимумы 1 / 2 / 3, ГГц")
    for r in rows:
        if "error" in r:
            print("  %s %s %s  ОШИБКА %s" % (r["kc"], r["kH"], r["kE"], r["error"]))
        else:
            print("  %.3f  %.3f  %.3f | %.3f %.3f %.3f | %.3f / %.3f / %.3f"
                  % (r["kc"], r["kH"], r["kE"], r["p1"], r["p2"], r["p3"], r["f1"], r["f2"], r["f3"]))


if __name__ == "__main__":
    main()
