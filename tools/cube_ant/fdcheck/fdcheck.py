# -*- coding: utf-8 -*-
"""Проверка номинала частотным решателем: FD на тетраэдрах с адаптацией по S-параметрам.

Повод: во временной области на гекса-сетке у кольцевых зазоров 0,3 мм результат зависит от линий сетки
(цилиндры из вакуума S1_f3 поднимают K_стU B3 с 1,35 до 17). Здесь тот же проект решается независимым решателем.

  python -B fdcheck.py run <тег> [--out ИМЯ] [--sym 1] [--dS 0.01] [--checks 2] [--minp 3] [--maxp 10]
                                 [--adapt 0.88,0.92,...] [--f1 0.8] [--f2 2.0] [--cpw 6] [--cpb 10]
                                 [--threads 16] [--mesh-only] [--timeout 18000]
                                 [--ff 1] [--ff-freqs 0.88,0.92,0.96,1.71,1.795,1.88] [--ff-dth 5] [--ff-dph 10]
  python -B fdcheck.py read <имя>     перечитать результаты готового расчёта (res.npz, metrics.json)
  python -B fdcheck.py status <имя>   ход расчёта по Model.log (проходы адаптации, тетраэдры, dS, развёртка)
  python -B fdcheck.py ff <имя>       выгрузить дальнее поле готового расчёта с --ff 1 заново (свой CST, без решателя)

Ключ --ff 1 (по умолчанию 0, тогда всё как раньше): мониторы дальнего поля проекта не просто удаляются, а задаются
заново на частотах --ff-freqs (по умолчанию 0,88, 0,92, 0,96, 1,71, 1,795 и 1,88 ГГц, имена ff880... как в cubelib),
решатель добавляет частоты мониторов к своим отсчётам (AddMonitorSamples), после расчёта дальнее поле выгружается
функциями cubelib (export_ff, ff_metrics) в <имя>/ff.npz того же формата, что runs/<тег>/ff.npz (th, ph, freqs, Et,
Ep, G реализованный КУ линейно, rad, tot), а в <имя>/metrics.json добавляются ff, eff ([КПД излучения, полный] по
частотам) и ff_freqs. Сбой выгрузки не портит S-параметры (ff_err в metrics.json, повтор командой ff).

Порядок run: копия runs/<тег>/<тег>.cst и папки проекта runs/<тег>/<тег>/ в fdcheck/<имя>/ (оригинал только
читается, его размер и время записи проверяются до и после), удаление в копии папки Result (результаты временной
области), открытие копии своим экземпляром CST (тихий режим, пониженный приоритет), в конец истории: удаление
мониторов дальнего поля, полоса f1..f2, [магнитные плоскости симметрии x = 0 и y = 0], тетраэдрическая сетка,
адаптация по S-параметрам, решатель FD (General purpose, 2-й порядок, широкополосная развёртка, MaxCPUs = threads),
затем Mesh.Update (число тетраэдров начальной сетки) и FDSolver.Start. Свой экземпляр CST закрывается по своему PID.
Геометрия, материалы, порт и границы проекта не меняются.
"""
import argparse
import atexit
import ctypes
import json
import math
import os
import re
import shutil
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\cube_ant")
RUNS = ROOT / "runs"
FD = ROOT / "fdcheck"
LOGF = FD / "fdcheck.log"
BANDS = {"B8": (0.880, 0.960), "B3": (1.710, 1.880)}
FC = {"B8": 0.920, "B3": 1.795}


def log(*a):
    s = time.strftime("%d.%m %H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True)
    with open(LOGF, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


# ------------------------------------------------------------------ процессы
def below_normal(pid=None):
    """Пониженный приоритет своему процессу: дочерние процессы (CST и его решатели) его наследуют."""
    k32 = ctypes.windll.kernel32
    h = k32.GetCurrentProcess() if pid is None else k32.OpenProcess(0x0200 | 0x0400, False, int(pid))
    if not h:
        return False
    ok = bool(k32.SetPriorityClass(h, 0x00004000))
    if pid is not None:
        k32.CloseHandle(h)
    return ok


def start_de():
    import cst.interface as ci
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    pid = de.pid()
    (FD / ("_my_cst_pid_%d.txt" % os.getpid())).write_text(str(pid), encoding="utf-8")
    atexit.register(lambda: de.close() if de.is_connected() else None)
    return de, pid


def vba(prj, code, timeout=1800):
    prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=int(timeout))


# ------------------------------------------------------------------ копия проекта
def stamp(p):
    st = Path(p).stat()
    return [st.st_size, st.st_mtime]


def copy_project(tag, out):
    src_cst = RUNS / tag / (tag + ".cst")
    src_dir = RUNS / tag / tag
    if not src_cst.is_file() or not src_dir.is_dir():
        raise FileNotFoundError("нет проекта %s или его папки %s" % (src_cst, src_dir))
    dst = FD / out
    if dst.resolve().parent != FD.resolve():
        raise RuntimeError("папка копии должна лежать прямо в %s" % FD)
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    shutil.copy2(src_cst, dst / src_cst.name)
    shutil.copytree(src_dir, dst / tag)
    shutil.rmtree(dst / tag / "Result", ignore_errors=True)   # результаты TD не нужны и не должны смешиваться
    for lok in dst.rglob("*.lok"):
        lok.unlink()
    return dst / src_cst.name


# ------------------------------------------------------------------ настройки FD (в конец истории)
def ff_list(a):
    """Частоты мониторов дальнего поля при --ff 1, иначе пусто (прежнее поведение)."""
    if not getattr(a, "ff", 0):
        return []
    return sorted({round(float(f), 3) for f in a.ff_freqs})


def ff_mon(f):
    return "ff%d" % int(round(float(f) * 1000))


def fd_history(meta, a):
    items = []
    mons = ["ff%d" % int(round(float(f) * 1000)) for f in (meta.get("ff_freqs") or [])]
    ffl = ff_list(a)
    if ffl:                                   # удалить и старые, и одноимённые новым, затем создать заново
        mons = sorted(set(mons) | {ff_mon(f) for f in ffl})
    if mons:
        items.append(("fdcheck: delete farfield monitors",
                      "On Error Resume Next\n" + "".join('Monitor.Delete "%s"\n' % m for m in mons) + "On Error GoTo 0"))
    if ffl:
        items.append(("fdcheck: farfield monitors", "".join(
            'With Monitor\n.Reset\n.Name "%s"\n.Domain "Frequency"\n.FieldType "Farfield"\n.MonitorValue "%.6f"\n'
            '.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With\n' % (ff_mon(f), f) for f in ffl)))
    items.append(("fdcheck: frequency range", 'Solver.FrequencyRange "%g", "%g"' % (a.f1, a.f2)))
    if a.sym:
        # возбуждение - штырь вдоль z на оси, конструкция зеркальна по x и по y: обе плоскости магнитные (Ht = 0)
        items.append(("fdcheck: symmetry planes",
                      'With Boundary\n.Xsymmetry "magnetic"\n.Ysymmetry "magnetic"\n.Zsymmetry "none"\nEnd With'))
    items.append(("fdcheck: tetrahedral mesh",
                  'With Mesh\n.MeshType "Tetrahedral"\nEnd With\n'
                  'On Error Resume Next\n'
                  'Mesh.SetParallelMesherMode "Tet", "user-defined"\n'
                  'Mesh.SetMaxParallelMesherThreads "Tet", "' + str(a.threads) + '"\n'
                  'On Error GoTo 0\n'
                  'With MeshSettings\n.SetMeshType "Tet"\n.Set "Version", 1%\n'
                  '.Set "StepsPerWaveNear", "' + str(a.cpw) + '"\n.Set "StepsPerWaveFar", "' + str(a.cpw) + '"\n'
                  '.Set "StepsPerBoxNear", "' + str(a.cpb) + '"\n.Set "StepsPerBoxFar", "1"\n'
                  '.Set "VolMeshGradation", "1.5"\n.Set "SrfMeshGradation", "1.5"\nEnd With'))
    items.append(("fdcheck: mesh adaptation",
                  'With MeshAdaption3D\n.SetType "HighFrequencyTet"\n.SetAdaptionStrategy "Energy"\n'
                  '.MinPasses "' + str(a.minp) + '"\n.MaxPasses "' + str(a.maxp) + '"\n'
                  '.MaxDeltaS "' + str(a.dS) + '"\n.NumberOfDeltaSChecks "' + str(a.checks) + '"\n'
                  '.MultiFrequencyRefinement "True"\nEnd With'))
    ad = "".join('.AddSampleInterval "%g", "%g", "1", "Single", "True"\n' % (f, f) for f in a.adapt)
    items.append(("fdcheck: FD solver",
                  'ChangeSolverType "HF Frequency Domain"\n'
                  'With FDSolver\n.SetMethod "Tetrahedral", "General purpose"\n.OrderTet "Second"\n'
                  '.MixedOrderTet "False"\n.Stimulation "All", "1"\n.MeshAdaptionTet "True"\n'
                  '.AutoNormImpedance "True"\n.NormingImpedance "50"\n.AddMonitorSamples "' +
                  ("True" if ffl else "False") + '"\n'
                  '.ExtrudeOpenBC "True"\n.TDCompatibleMaterials "True"\n.SetOpenBCTypeTet "' + a.bc + '"\n'
                  '.ResetSampleIntervals "all"\n' + ad +
                  '.AddSampleInterval "", "", "", "Automatic", "False"\n'
                  '.SetNumberOfResultDataSamples "' + str(int(round((a.f2 - a.f1) / 0.001)) + 1) + '"\n'
                  '.UseParallelization "True"\n.MaxCPUs "' + str(a.threads) + '"\n'
                  '.MaximumNumberOfCPUDevices "1"\n.UseDistributedComputing "False"\nEnd With\n'
                  'On Error Resume Next\nFDSolver.SweepMinimumSamples "15"\nOn Error GoTo 0'))
    return items


# ------------------------------------------------------------------ журнал решателя
def parse_fdlog(p):
    """Проходы адаптации (частота, тетраэдры, степени свободы, время, dS) и развёртка по Model.log."""
    p = Path(p)
    out = dict(passes=[], sweep=[], summary={}, warnings=[])
    if not p.exists():
        return out
    L = p.read_text(encoding="utf-8", errors="replace").splitlines()
    freq, cur_pass, blk = None, None, None
    for i, ln in enumerate(L):
        m = re.search(r"Calculation (\d+) of (\d+) \(Frequency: ([\d.eE+-]+) GHz\)", ln)
        if m:
            freq, kind = float(m.group(3)), "adapt"
            continue
        m = re.search(r"Calculation (\d+) \(Frequency: ([\d.eE+-]+) GHz\)", ln)
        if m:
            freq, kind = float(m.group(2)), "sweep"
            cur_pass = None
            out["sweep"].append(dict(f=freq))
            blk = out["sweep"][-1]
            continue
        m = re.search(r"Adaptive mesh refinement pass (\d+)", ln)
        if m:
            cur_pass = int(m.group(1))
            out["passes"].append(dict(pass_=cur_pass, f=freq))
            blk = out["passes"][-1]
            continue
        for key, pat in (("dof", r"Degrees of freedom\s*:\s*(\d+)"), ("cells", r"Number of mesh cells\s*:\s*(\d+)"),
                         ("t_solve", r"Solver time\s*:\s*([\d.]+) s"), ("t_setup", r"Solver setup\s*:\s*([\d.]+) s"),
                         ("t_total", r"Total time\s*:\s*([\d.]+) s"),
                         ("dS", r"All S-Parameters\s*:\s*([\d.eE+-]+)")):
            m = re.search(pat, ln)
            if m and blk is not None:
                v = float(m.group(1))
                blk[key] = int(v) if key in ("dof", "cells") else v
        m = re.search(r"Total Solver Time\s*:\s*([\d.]+) s", ln)
        if m:
            out["summary"]["solver_s"] = float(m.group(1))
        m = re.search(r"calculating (\d+) frequency samples", ln)
        if m:
            out["summary"]["sweep_samples"] = int(m.group(1))
        m = re.search(r"Solver run total\s+([\d.]+)", ln)
        if m:
            out["summary"]["peak_mem_gb"] = float(m.group(1))
        if "*** Warning ***" in ln or "*** Error ***" in ln:
            for j in range(i + 1, min(i + 5, len(L))):
                w = L[j].strip()
                if w:
                    w = re.sub(r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\s+", "", w)
                    if w not in out["warnings"]:
                        out["warnings"].append(("E: " if "Error" in ln else "") + w[:200])
                    break
        if "converged" in ln.lower() or "convergence" in ln.lower():
            s = re.sub(r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\s+", "", ln).strip()
            if s and s not in out["summary"].setdefault("conv_lines", []):
                out["summary"]["conv_lines"].append(s[:200])
    return out


# ------------------------------------------------------------------ метрики K_стU
def kvswr(s11):
    g = np.abs(s11)
    return (1 + g) / (1 - np.minimum(g, 0.99999))


def crossing(f, k, i, j, thr):
    """Частота пересечения уровня thr между отсчётами i и j (линейно)."""
    if k[j] == k[i]:
        return float(f[i])
    return float(f[i] + (thr - k[i]) / (k[j] - k[i]) * (f[j] - f[i]))


def band_thr(f, k, fc, thr, lo_lim=None, hi_lim=None):
    """Непрерывная полоса K <= thr вокруг fc (границы интерполируются); если в fc K > thr - None."""
    i0 = int(np.argmin(np.abs(f - fc)))
    if k[i0] > thr:
        return None
    lo = hi = i0
    while lo > 0 and k[lo - 1] <= thr:
        lo -= 1
    while hi < len(f) - 1 and k[hi + 1] <= thr:
        hi += 1
    a = crossing(f, k, lo - 1, lo, thr) if lo > 0 else float(f[lo])
    b = crossing(f, k, hi, hi + 1, thr) if hi < len(f) - 1 else float(f[hi])
    return [round(a, 4), round(b, 4)]


def metrics(f, k):
    out = {}
    for b, (a, c) in BANDS.items():
        sel = (f >= a - 1e-9) & (f <= c + 1e-9)
        ke = np.interp([a, c], f, k)
        cand = [(float(v), float(x)) for v, x in zip(k[sel], f[sel])] + [(float(ke[0]), a), (float(ke[1]), c)]
        kmax, fkmax = max(cand)
        w = np.where((f > a - 0.12) & (f < c + 0.12))[0]
        mins = [[round(float(f[i]), 4), round(float(k[i]), 3)] for i in w[1:-1]
                if k[i] < k[i - 1] and k[i] <= k[i + 1] and k[i] < 2.0]
        b15 = band_thr(f, k, FC[b], 1.5)
        out[b] = dict(kmax=round(kmax, 4), f_kmax=round(fkmax, 4), kedge=[round(float(v), 4) for v in ke],
                      kc=round(float(np.interp(FC[b], f, k)), 4), mins=mins, band15=b15,
                      w15=(round((b15[1] - b15[0]) * 1000, 1) if b15 else None))
    return out


# ------------------------------------------------------------------ результаты
def read_results(prj_path):
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    tp = "1D Results\\S-Parameters\\S1,1"
    ids = m3.get_run_ids(tp)
    it = m3.get_result_item(tp, run_id=max(ids))
    f = np.array(it.get_xdata(), float)
    s = np.array([complex(z) for z in it.get_ydata()])
    tree = [t for t in m3.get_tree_items() if t.startswith("1D Results")]
    passes = {}
    for t in tree:                       # S11 по проходам адаптации, если CST их сохранил
        if "Adaptive" in t and ("S1,1" in t or "S-Parameters" in t):
            try:
                j = m3.get_result_item(t, run_id=max(m3.get_run_ids(t)))
                passes[t] = [np.array(j.get_xdata(), float).tolist(),
                             [[complex(z).real, complex(z).imag] for z in j.get_ydata()]]
            except Exception:
                pass
    return f, s, tree, ids, passes


def finish(out_dir, prj_path, info):
    f, s, tree, ids, passes = read_results(prj_path)
    k = kvswr(s)
    np.savez(out_dir / "res.npz", f=f, s11=s, K=k)
    lg = parse_fdlog(prj_path.parent / prj_path.stem / "Result" / "Model.log")
    m = dict(info, f_range=[float(f.min()), float(f.max())], n_points=int(len(f)), run_ids=list(map(int, ids)),
             metrics=metrics(f, k), log=lg, tree=tree[:80], adapt_results=list(passes.keys()))
    if passes:
        (out_dir / "adapt_s11.json").write_text(json.dumps(passes), encoding="utf-8")
    (out_dir / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    mm = m["metrics"]
    log("  K_стU: B8 %.3f (мин %s, полоса <= 1,5 %s), B3 %.3f (мин %s, полоса <= 1,5 %s)" % (
        mm["B8"]["kmax"], mm["B8"]["mins"], mm["B8"]["band15"], mm["B3"]["kmax"], mm["B3"]["mins"], mm["B3"]["band15"]))
    return m


# ------------------------------------------------------------------ дальнее поле (ключ --ff 1)
def ff_export(prj, out_dir, ffl, dth=5.0, dph=10.0):
    """Выгрузка дальнего поля открытого проекта функциями cubelib: ff.npz того же формата и ff/eff в metrics.json."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import cubelib as CL
    t0 = time.time()
    mp = out_dir / "metrics.json"
    m = json.load(open(mp, encoding="utf-8")) if mp.exists() else {}
    try:
        th, ph, F = CL.export_ff(prj, out_dir, ffl, dth, dph)
        np.savez(out_dir / "ff.npz", th=th, ph=ph, freqs=np.array(ffl),
                 Et=np.array([F[fr]["Et"] for fr in ffl]), Ep=np.array([F[fr]["Ep"] for fr in ffl]),
                 G=np.array([F[fr]["G"] for fr in ffl]), rad=np.array([F[fr]["rad"] for fr in ffl]),
                 tot=np.array([F[fr]["tot"] for fr in ffl]))
        m["ff_freqs"] = list(ffl)
        m["ff"] = {"%.3f" % fr: CL.ff_metrics(th, ph, F[fr]) for fr in ffl}
        m["eff"] = {"%.3f" % fr: [F[fr]["rad"], F[fr]["tot"]] for fr in ffl}
        m.pop("ff_err", None)
        m["t_ff_min"] = (time.time() - t0) / 60
        log("  дальнее поле: %d частот за %.1f мин, КПД излучения / полный: %s" % (
            len(ffl), m["t_ff_min"], ", ".join("%.3f %.3f/%.3f" % (fr, F[fr]["rad"], F[fr]["tot"]) for fr in ffl)))
    except Exception as e:                      # S-параметры уже записаны, их не трогаем
        m["ff_err"] = repr(e)[:500]
        log("  дальнее поле не выгружено: %s" % repr(e)[:300])
    tmp = mp.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, mp)
    return m


def cmd_ff(a):
    """Повторная выгрузка дальнего поля готового расчёта (решатель не запускается)."""
    out_dir = FD / a.name
    info = json.load(open(out_dir / "info.json", encoding="utf-8"))
    ffl = info.get("ff_freqs") or []
    if not ffl:
        raise SystemExit("расчёт %s был без --ff 1, мониторов дальнего поля нет" % a.name)
    below_normal()
    de, pid = start_de()
    log("=== %s: выгрузка дальнего поля, свой CST PID %d" % (a.name, pid))
    prj = None
    try:
        prj = de.open_project(info["project"])
        ff_export(prj, out_dir, ffl, info.get("ff_dth", 5.0), info.get("ff_dph", 10.0))
    finally:
        if prj is not None:
            try:
                prj.close()
            except Exception:
                pass
        try:
            de.close()
        except Exception:
            pass
        log("  свой CST закрыт (PID %d)" % pid)


# ------------------------------------------------------------------ команды
def cmd_run(a):
    FD.mkdir(parents=True, exist_ok=True)
    out = a.out or (a.tag + "_fd")
    out_dir = FD / out
    src = RUNS / a.tag / (a.tag + ".cst")
    meta = json.load(open(RUNS / a.tag / "metrics.json", encoding="utf-8"))
    st0 = stamp(src)
    log("=== %s -> %s: sym %s, dS %g x %d, проходы %d..%d, адаптация %s ГГц, полоса %g-%g ГГц, cpw %d, cpb %d, "
        "потоков %d, граница %s%s" % (a.tag, out, a.sym, a.dS, a.checks, a.minp, a.maxp,
                                       ",".join("%g" % x for x in a.adapt), a.f1, a.f2, a.cpw, a.cpb, a.threads, a.bc,
                                       ", только сетка" if a.mesh_only else ""))
    below_normal()
    path = copy_project(a.tag, out)
    log("  копия: %s" % path)
    de, pid = start_de()
    log("  свой CST: PID %d (приоритет ниже обычного: %s)" % (pid, below_normal(pid)))
    info = dict(tag=a.tag, out=out, project=str(path), sym=bool(a.sym), dS=a.dS, checks=a.checks, minp=a.minp,
                maxp=a.maxp, adapt=a.adapt, f1=a.f1, f2=a.f2, cpw=a.cpw, cpb=a.cpb, threads=a.threads, bc=a.bc, de_pid=pid,
                started=time.strftime("%Y-%m-%d %H:%M:%S"))
    ffl = ff_list(a)
    if ffl:
        info.update(ff_freqs=ffl, ff_dth=a.ff_dth, ff_dph=a.ff_dph)
        log("  мониторы дальнего поля: %s ГГц" % ", ".join("%g" % f for f in ffl))
    prj = None
    try:
        prj = de.open_project(str(path))
        for cap, code in fd_history(meta, a):
            prj.model3d.add_to_history(cap, code)
        prj.save()
        t0 = time.time()
        mf = out_dir / "_mesh.txt"
        vba(prj, '  Mesh.Update\n  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
                 '  Print #h, "cells=" & Mesh.GetNumberOfMeshCells & " emin=" & Mesh.GetMinimumEdgeLength & '
                 '" emax=" & Mesh.GetMaximumEdgeLength & " type=" & Mesh.GetActiveMeshType\n  Close #h' % mf, 3600)
        txt = mf.read_text(errors="replace").strip()
        info["mesh0"] = txt
        info["t_mesh0_min"] = (time.time() - t0) / 60
        log("  начальная сетка: %s за %.1f мин" % (txt, info["t_mesh0_min"]))
        prj.save()
        (out_dir / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
        if a.mesh_only:
            return
        t0 = time.time()
        sf = out_dir / "_solver.txt"
        log("  FDSolver.Start ...")
        vba(prj, '  Dim ok As Integer\n  ok = FDSolver.Start\n  Dim h As Integer\n  h = FreeFile\n'
                 '  Open "%s" For Output As #h\n  Print #h, "ok=" & ok & " cells=" & Mesh.GetNumberOfMeshCells\n'
                 '  Close #h' % sf, a.timeout)
        info["solver"] = sf.read_text(errors="replace").strip()
        info["t_solve_min"] = (time.time() - t0) / 60
        log("  решатель: %s за %.1f мин" % (info["solver"], info["t_solve_min"]))
        prj.save()
        info["orig_unchanged"] = stamp(src) == st0
        finish(out_dir, path, info)
        if ffl:
            ff_export(prj, out_dir, ffl, a.ff_dth, a.ff_dph)
            prj.save()
    finally:
        if prj is not None:
            try:
                prj.close()
            except Exception:
                pass
        try:
            de.close()
        except Exception:
            pass
        log("  свой CST закрыт (PID %d); оригинал не изменён: %s" % (pid, stamp(src) == st0))


def cmd_read(a):
    out_dir = FD / a.name
    info = json.load(open(out_dir / "info.json", encoding="utf-8"))
    path = Path(info["project"])
    old = {}
    if (out_dir / "metrics.json").exists():
        old = json.load(open(out_dir / "metrics.json", encoding="utf-8"))
    for k in ("solver", "t_solve_min", "orig_unchanged"):
        info[k] = old.get(k, info.get(k))
    finish(out_dir, path, info)
    keep = {k: old[k] for k in ("ff_freqs", "ff", "eff", "t_ff_min", "ff_err") if k in old}
    if keep:                                    # выгрузка дальнего поля (--ff 1) при перечитывании сохраняется
        m = json.load(open(out_dir / "metrics.json", encoding="utf-8"))
        m.update(keep)
        (out_dir / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")


def cmd_status(a):
    out_dir = FD / a.name
    cst_ = [p for p in out_dir.glob("*.cst")]
    if not cst_:
        print("нет проекта")
        return
    lg = parse_fdlog(out_dir / cst_[0].stem / "Result" / "Model.log")
    for p in lg["passes"]:
        print("проход %(pass_)s f %(f)s: тетр %(c)s, DOF %(d)s, решение %(t)s с, dS %(ds)s" % dict(
            pass_=p.get("pass_"), f=p.get("f"), c=p.get("cells"), d=p.get("dof"), t=p.get("t_solve"), ds=p.get("dS")))
    print("развёртка: %d точек: %s" % (len(lg["sweep"]), ", ".join("%.4f" % s["f"] for s in lg["sweep"])))
    print("итог:", lg["summary"])
    print("предупреждения:", lg["warnings"][:12])


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run")
    r.add_argument("tag")
    r.add_argument("--out", default=None)
    r.add_argument("--sym", type=int, default=1)
    r.add_argument("--dS", type=float, default=0.01)
    r.add_argument("--checks", type=int, default=2)
    r.add_argument("--minp", type=int, default=3)
    r.add_argument("--maxp", type=int, default=10)
    r.add_argument("--adapt", type=lambda s: [float(x) for x in s.split(",")],
                   default=[0.88, 0.92, 0.96, 1.71, 1.795, 1.88])
    r.add_argument("--f1", type=float, default=0.8)
    r.add_argument("--f2", type=float, default=2.0)
    r.add_argument("--cpw", type=int, default=6)
    r.add_argument("--cpb", type=int, default=10)
    r.add_argument("--threads", type=int, default=16)
    r.add_argument("--bc", default="Default", choices=["Default", "PML", "SIBC"])
    r.add_argument("--mesh-only", action="store_true")
    r.add_argument("--timeout", type=int, default=18000)
    r.add_argument("--ff", type=int, default=0)
    r.add_argument("--ff-freqs", dest="ff_freqs", type=lambda s: [float(x) for x in s.split(",")],
                   default=[0.88, 0.92, 0.96, 1.71, 1.795, 1.88])
    r.add_argument("--ff-dth", dest="ff_dth", type=float, default=5.0)
    r.add_argument("--ff-dph", dest="ff_dph", type=float, default=10.0)
    q = sp.add_parser("read")
    q.add_argument("name")
    s = sp.add_parser("status")
    s.add_argument("name")
    g = sp.add_parser("ff")
    g.add_argument("name")
    a = ap.parse_args()
    if a.cmd == "run":
        if a.threads > 16:
            raise SystemExit("не больше 16 потоков")
        cmd_run(a)
    elif a.cmd == "read":
        cmd_read(a)
    elif a.cmd == "ff":
        cmd_ff(a)
    else:
        cmd_status(a)


if __name__ == "__main__":
    main()
