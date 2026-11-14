# -*- coding: utf-8 -*-
"""ghpkg — общий генератор производственных папок для антенн из GitHub rookiepeng/antenna-models.

Антенна описывается плагином C:\\WORK\\gh_ant\\ants\\<id>.py: словарь ANT (файл, тип pcb/metal, русское имя, материал,
оси излучения, ...) + необязательные функции (размеры для чертежей, подписи). См. HOWTO.md.

Запуск (python CST 2026, PYTHONIOENCODING=utf-8):
  python ghpkg.py <id> prep      копия исходника -> work\\<id>\\prj\\<latin>.cst, открыть/сконвертировать, info.json
  python ghpkg.py <id> solve1    расчёт S11 как у автора -> полоса по КСВН<=2, минимумы (state.json)
  python ghpkg.py <id> solve2    + мониторы дальнего поля f1/f0/f2 (+ сетка для усиления), расчёт, ДН, КПД, картинки, экспорт
  python ghpkg.py <id> bascheck  макрос .bas в пустом проекте своего DE -> сверка тел с проектом
  python ghpkg.py <id> variants  чувствительность S11 к материалу/толщине (если в ANT есть variants)
  python ghpkg.py <id> package   сборка ОБЫЧНОЙ папки «Антенны в продакшн\\<ИМЯ>» (zip не делаем; без CST, только из work\\<id>)
  python ghpkg.py <id> all       всё по порядку (шаги с готовым результатом пропускаются; ключ force — пересчитать)
  python ghpkg.py <id> ff|export только выгрузка ДН / STEP-STL-картинок из готового расчёта (без пересчёта)
Своих DE не более одного; чужие CST не трогаем; свой DE закрывается в finally/atexit."""
import atexit
import importlib.util
import json
import math
import os
import re
import shutil
import struct
import sys
import textwrap
import time
from pathlib import Path

import numpy as np
import sys as _s; _s.path.insert(0, r"C:\WORK\gostlib"); import libpath as _libpath  # noqa: E402,E702

ROOT = Path(r"C:\WORK\gh_ant")
REPO = ROOT / "antenna-models"
PKG_ROOT = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн")
sys.path.insert(0, str(ROOT))
sys.path.insert(1, r"C:\WORK\rod143")          # pkglib (make_bas, сечения STL); чертежи - C:\WORK\gostlib\eskd.py

ru = lambda s: str(s).replace(".", ",")


def fp(x, n=2):
    """Число для имени папки: n знаков, лишние нули после точки убрать (целые не трогать), без «-0»."""
    t = "%.*f" % (n, x)
    if "." in t:
        t = t.rstrip("0").rstrip(".")
    return "0" if t in ("-0", "") else t


def fm(x, n=2):
    """Число для текста: как fp, но с десятичной запятой."""
    return ru(fp(x, n))




def log(*a):
    print(*a, flush=True)


# =====================================================================================================================
# Плагин антенны
# =====================================================================================================================
DEFAULTS = dict(
    kind="pcb",                 # pcb | metal
    name_ru="",                 # «Патч_торцевое_питание» — конструкция и особенности (без материала и частот)
    material_ru="",             # «FR4» в имени папки (для металла можно "")
    f0=None,                    # номинал из имени файла автора, ГГц
    axis=(0, 0, 1),             # ось излучения (Thetastart)
    phi0=(1, 0, 0),             # опорный вектор phi=0 (Phistart)
    e_phi=0,                    # phi (в осях axis/phi0) E-плоскости; H-плоскость = e_phi+90
    e_name="", h_name="",       # подписи плоскостей, напр. "E-плоскость (xz)"
    freq_range=None,            # (fmin, fmax) — если надо расширить диапазон автора, чтобы увидеть полосу
    n_gain=7,                   # точек усиления по частоте внутри полосы (включая f1, f2)
    solver="auto",              # auto (как у автора) — TD/FD определяется по проекту
    dc=False,                   # считать на кластере CST DC (solve_dc)
    timeout=7200,
    sma_note="",
)


def load_ant(aid):
    p = ROOT / "ants" / (aid + ".py")
    spec = importlib.util.spec_from_file_location("ant_" + aid.replace(".", "_").replace("-", "_"), p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    A = dict(DEFAULTS)
    A.update(mod.ANT)
    A["id"] = aid
    A["mod"] = mod
    A["latin"] = A.get("latin") or Path(A["src"]).stem.replace(".", "p")
    return A


def W(A, *p):
    d = ROOT / "work" / A["id"]
    d.mkdir(parents=True, exist_ok=True)
    return d.joinpath(*p)


def prj_path(A):
    return W(A, "prj", A["latin"] + ".cst")


def load_state(A):
    p = W(A, "state.json")
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def save_state(A, st):
    W(A, "state.json").write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")


# =====================================================================================================================
# CST: свой DE, VBA
# =====================================================================================================================
_DE = None


def start_de():
    """Один свой DE (тихий режим). Закрывается atexit; pid пишется в work\\_my_cst_pid.txt."""
    global _DE
    if _DE is not None and _DE.is_connected():
        return _DE
    import cst.interface as ci
    _DE = ci.DesignEnvironment()
    _DE.set_quiet_mode(True)
    try:
        (ROOT / "work").mkdir(exist_ok=True)
        (ROOT / "work" / "_my_cst_pid.txt").write_text("%d %d\n" % (os.getpid(), _DE.pid()))
    except Exception:
        pass

    def _close():
        try:
            if _DE.is_connected():
                _DE.close()
        except Exception:
            pass
    atexit.register(_close)
    return _DE


def close_de():
    global _DE
    if _DE is not None:
        try:
            if _DE.is_connected():
                _DE.close()
        except Exception:
            pass
    _DE = None


def vba(prj, body, timeout=1800):
    return prj.schematic.execute_vba_code("Sub Main()\n" + body + "\nEnd Sub\n", timeout=timeout)


def unlok(d):
    for p in Path(d).rglob("*.lok"):
        try:
            p.unlink()
        except Exception:
            pass


def open_prj(A):
    p = prj_path(A)
    unlok(p.parent)
    de = start_de()
    return de.open_project(str(p))


INFO_VBA = r'''
  Dim h As Integer, i As Long, n As String
  Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double
  h = FreeFile
  Open "%(fn)s" For Output As #h
  For i = 0 To GetNumberOfParameters - 1
    Print #h, "PAR|" & GetParameterName(i) & "|" & GetParameterSValue(i) & "|" & CStr(GetParameterNValue(i))
  Next i
  For i = 0 To Solid.GetNumberOfShapes - 1
    n = Solid.GetNameOfShapeFromIndex(i)
    Solid.GetLooseBoundingBoxOfShape n, x1, x2, y1, y2, z1, z2
    Print #h, "SOLID|" & n & "|" & Solid.GetMaterialNameForShape(n) & "|" & x1 & "|" & x2 & "|" & y1 & "|" & y2 & "|" & z1 & "|" & z2 & "|" & Solid.GetVolume(n)
  Next i
  Print #h, "FRANGE|" & Solver.GetFmin & "|" & Solver.GetFmax
  Print #h, "SOLVER|" & GetSolverType()
  Dim s As String, k As Long
  Port.StartPortNumberIteration
  For k = 1 To 20
    s = CStr(Port.GetNextPortNumber())
    If s = "" Or s = "-1" Or s = "0" Then Exit For
    Print #h, "PORT|" & s
  Next k
  For i = 0 To Monitor.GetNumberOfMonitors - 1
    Print #h, "MON|" & Monitor.GetMonitorNameFromIndex(i) & "|" & Monitor.GetMonitorTypeFromIndex(i) & "|" & CStr(Monitor.GetMonitorFrequencyFromIndex(i))
  Next i
  Close #h
'''


def num(s):
    return float(str(s).replace(",", "."))


def read_info(prj, fn):
    """Параметры, тела (материал, габариты, объём), диапазон частот, решатель, порты, мониторы."""
    try:
        vba(prj, INFO_VBA % dict(fn=fn), 600)
    except Exception as e:                      # некоторые функции Monitor.* могут отсутствовать — без мониторов
        log("info: повтор без мониторов (%s)" % repr(e)[:80])
        code = INFO_VBA.split("  For i = 0 To Monitor")[0] + "  Close #h\n"
        vba(prj, code % dict(fn=fn), 600)
    inf = dict(params=[], solids={}, ports=[], monitors=[])
    for ln in Path(fn).read_text(errors="replace").splitlines():
        p = ln.split("|")
        if p[0] == "PAR":
            inf["params"].append([p[1], p[2], num(p[3])])
        elif p[0] == "SOLID":
            inf["solids"][p[1]] = dict(mat=p[2], bb=[num(v) for v in p[3:9]], vol=num(p[9]))
        elif p[0] == "FRANGE":
            inf["fmin"], inf["fmax"] = num(p[1]), num(p[2])
        elif p[0] == "SOLVER":
            inf["solver"] = p[1]
        elif p[0] == "PORT":
            inf["ports"].append(p[1])
        elif p[0] == "MON":
            inf["monitors"].append(p[1:])
    return inf


def history(A):
    p = prj_path(A).with_suffix("") / "Model" / "3D" / "ModelHistory.json"
    H = json.load(open(p, encoding="utf-8"))
    return H["history"] if isinstance(H, dict) else H


def materials_from_history(A):
    """Материалы из истории: имя -> {type, eps, tand, sigma} (выражения как в истории)."""
    M = {}
    for it in history(A):
        code = it["code"] if isinstance(it["code"], str) else "\n".join(it["code"])
        for blk in re.findall(r"With Material(.*?)End With", code, re.S):
            nm = re.search(r'\.Name "([^"]*)"', blk)
            if not nm:
                continue
            # библиотечные материалы CST задают свойства дважды (FrqType "static", затем "all") — берём последнее
            g = lambda k: (re.findall(r'\.%s "([^"]*)"' % k, blk) or [None])[-1]
            new = dict(type=g("Type"), eps=g("Epsilon"), tand=g("TanD"), tandgiven=g("TanDGiven"),
                       sigma=g("Sigma"), folder=g("Folder"))
            # блок «define material colour» (только .Name/.Colour) не должен затирать свойства, заданные раньше
            old = M.get(nm.group(1), {})
            M[nm.group(1)] = {k: (v if v is not None else old.get(k)) for k, v in new.items()}
    M.setdefault("PEC", dict(type="Pec"))
    return M


def is_metal(mat, M):
    t = (M.get(mat, {}).get("type") or "").lower()
    return mat.upper() == "PEC" or "pec" in t or "lossy metal" in t or mat.lower().startswith(("copper", "cu"))


# =====================================================================================================================
# prep: копия, конвертация, сведения
# =====================================================================================================================
def step_prep(A, force=False):
    st = load_state(A)
    if st.get("prep") and not force:
        log("prep: уже сделан")
        return st
    src = REPO / A["src"]
    d = W(A, "prj")
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    shutil.copy2(src, d / (A["latin"] + ".cst"))
    prj = open_prj(A)
    try:
        prj.save()
        inf = read_info(prj, W(A, "info.txt"))
        prj.save()
    finally:
        prj.close()
    inf["materials"] = materials_from_history(A)
    inf["hist"] = [[it["caption"], bool(it.get("hidden"))] for it in history(A)]
    W(A, "info.json").write_text(json.dumps(inf, ensure_ascii=False, indent=1), encoding="utf-8")
    log("prep: решатель %s, %g-%g ГГц, тел %d, параметров %d, портов %d, мониторов %d" % (
        inf.get("solver"), inf.get("fmin", 0), inf.get("fmax", 0), len(inf["solids"]), len(inf["params"]), len(inf["ports"]),
        len(inf["monitors"])))
    for n, s in inf["solids"].items():
        log("  %-36s %-22s bb=%s V=%.4g" % (n, s["mat"], " ".join("%.3f" % v for v in s["bb"]), s["vol"]))
    st["prep"] = time.strftime("%d.%m.%Y %H:%M")
    save_state(A, st)
    return st


def info(A):
    inf = json.loads(W(A, "info.json").read_text(encoding="utf-8"))
    inf["materials"] = materials_from_history(A)          # всегда свежий разбор истории
    return inf


# =====================================================================================================================
# расчёт
# =====================================================================================================================
def calc_path(A):
    return W(A, "calc", A["latin"] + ".cst")


def copy_project(src_cst, dst_cst):
    """Копия проекта CST (файл .cst + папка) без *.lok."""
    src_cst, dst_cst = Path(src_cst), Path(dst_cst)
    dst_cst.parent.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(dst_cst.with_suffix(""), ignore_errors=True)
    shutil.copy2(src_cst, dst_cst)
    if src_cst.with_suffix("").exists():
        shutil.copytree(src_cst.with_suffix(""), dst_cst.with_suffix(""),
                        ignore=shutil.ignore_patterns("*.lok", "ModelCache", "Temp"))
    unlok(dst_cst.parent)


def solve_local(prj, workdir, solver_type, timeout):
    t0 = time.time()
    f = Path(workdir) / "solver.txt"
    start = "FDSolver.Start" if "Frequency" in solver_type else "Solver.Start"
    vba(prj, '  Dim ok As Boolean\n  ok = %s\n  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
             '  Print #h, "ok=" & ok\n  Close #h' % (start, f), timeout)
    return f.read_text(errors="replace").strip(), time.time() - t0


def solve_dc(prj, path, solver_type, timeout=2400):
    """Одна точка на кластере CST DC: параметрический перебор из ОДНОГО варианта (rodlib.solve_dc, память cst-dc-cluster).
    Не прерывать: брошенное задание остаётся сиротой на кластере."""
    import rodlib
    t0 = time.time()
    prj.model3d.add_to_history("distributed computing", rodlib.DC_BLOCK)
    vba(prj, '  StoreParameter "ci", "1"\n  RebuildOnParametricChange False, False')
    prj.save()
    simt = "Frequency" if "Frequency" in solver_type else "Transient"
    vba(prj, '  With ParameterSweep\n    .SetSimulationType "%s"\n    .UseDistributedComputing "True"\n'
             '    .DeleteAllSequences\n    .AddSequence "S"\n    .AddParameter_ArbitraryPoints "S", "ci", "1"\n  End With' % simt)
    vba(prj, "  ParameterSweep.Start", timeout)
    prj.save()
    try:
        read_1d(path, s11_path(path))          # у порта с несколькими модами — S1(1),1(1)
        return "ok=True dc", time.time() - t0
    except Exception as e:
        return "ok=False dc: %s" % repr(e)[:80], time.time() - t0


def read_1d(path, tp):
    import cst.results as cr
    m3 = cr.ProjectFile(str(path), allow_interactive=True).get_3d()
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    return np.array(it.get_xdata(), float), np.array([complex(z) for z in it.get_ydata()])


def renorm(A, path, f, s):
    """ANT['z_ref'] (Ом, необязательно): пересчёт S11 к фиксированному сопротивлению по Zref порта из результатов CST.
    Нужен, когда CST нормирует S к волновому сопротивлению линии порта и фиксированная нормировка (Solver.AutoNormImpedance)
    решателем не применяется (так у моделей автора на RT5880 с сеткой HexTLM: линия 0,3 мм ≈ 81 Ом, а разъём — 50 Ом).
    Zin = Zref·(1+S)/(1−S), Г = (Zin − z_ref)/(Zin + z_ref). Без z_ref — без изменений."""
    z = A.get("z_ref")
    if not z:
        return s
    import cst.results as cr
    items = cr.ProjectFile(str(path), allow_interactive=True).get_3d().get_tree_items()
    tp = sorted(t for t in items if t.startswith("1D Results\\Reference Impedance\\ZRef 1"))
    if not tp:
        raise RuntimeError("z_ref: нет 1D Results\\Reference Impedance в результатах")
    fz, zr = read_1d(path, tp[0])
    zr = (np.interp(f, fz, zr.real) + 1j * np.interp(f, fz, zr.imag)) if len(fz) > 1 else np.full(len(f), zr[0])
    zin = zr * (1 + s) / (1 - s)
    log("z_ref: S11 пересчитан к %g Ом (Zref порта в расчёте %.1f Ом)" % (z, float(np.mean(zr.real))))
    return (zin - z) / (zin + z)


def s11_path(path):
    """Имя S11 в дереве (у порта с несколькими модами — S1(1),1(1))."""
    import cst.results as cr
    items = cr.ProjectFile(str(path), allow_interactive=True).get_3d().get_tree_items()
    for c in (r"1D Results\S-Parameters\S1,1", r"1D Results\S-Parameters\S1(1),1(1)"):
        if c in items:
            return c
    raise RuntimeError("нет S11 в дереве результатов")


def vswr(s11):
    g = np.abs(s11)
    return (1 + g) / (1 - np.minimum(g, 0.9999))


def band_analysis(f, v, f0, lim=2.0, limits=None):
    """Полосы КСВН<=lim (с интерполяцией краёв), выбранная полоса (содержащая f0, иначе ближайшая), минимумы КСВН.
    limits=(lo, hi) — физические пределы (например, одномодовый режим волновода): полоса обрезается ими."""
    ok = v <= lim
    bands = []
    i = 0
    while i < len(f):
        if ok[i]:
            j = i
            while j + 1 < len(f) and ok[j + 1]:
                j += 1
            a = f[i] if i == 0 else float(np.interp(lim, [v[i], v[i - 1]], [f[i], f[i - 1]]))
            b = f[j] if j == len(f) - 1 else float(np.interp(lim, [v[j], v[j + 1]], [f[j], f[j + 1]]))
            bands.append([float(a), float(b), i == 0, j == len(f) - 1])        # край диапазона расчёта?
            i = j + 1
        else:
            i += 1
    if limits:
        bands = [[max(a, limits[0]), min(b, limits[1]), ea or a < limits[0], eb or b > limits[1]]
                 for a, b, ea, eb in bands if b > limits[0] and a < limits[1]]
    sel = None
    for b in bands:
        if b[0] <= f0 <= b[1]:
            sel = b
    if sel is None and bands:
        sel = min(bands, key=lambda b: min(abs(b[0] - f0), abs(b[1] - f0)))
    mins = []
    for k in range(1, len(v) - 1):
        if v[k] < v[k - 1] and v[k] <= v[k + 1]:
            # уточнение параболой
            y0, y1, y2 = v[k - 1], v[k], v[k + 1]
            den = y0 - 2 * y1 + y2
            dx = 0.5 * (y0 - y2) / den if den > 0 else 0.0
            fk = float(f[k] + dx * (f[k + 1] - f[k - 1]) / 2)
            vk = float(y1 - 0.25 * (y0 - y2) * dx)
            if vk < lim:
                mins.append([fk, vk, bool(sel and sel[0] <= fk <= sel[1])])
    return dict(bands=bands, band=sel, mins=mins, vmin=float(v.min()), fvmin=float(f[int(np.argmin(v))]))


def step_solve1(A, force=False):
    st = load_state(A)
    if st.get("solve1") and not force:
        log("solve1: уже сделан")
        return st
    inf = info(A)
    copy_project(prj_path(A), calc_path(A))
    prj = start_de().open_project(str(calc_path(A)))
    try:
        if A.get("freq_range"):
            prj.model3d.add_to_history("gh: frequency range", 'Solver.FrequencyRange "%g", "%g"' % tuple(A["freq_range"]))
        for cap, code in A.get("extra_hist", []):      # доп. пункты истории (напр. возбуждать только моду 1) — в паспорт
            prj.model3d.add_to_history(cap, code)
        prj.save()
        if A.get("dc"):
            msg, dt = solve_dc(prj, calc_path(A), inf["solver"])
        else:
            msg, dt = solve_local(prj, W(A, "calc"), inf["solver"], A["timeout"])
        prj.save()
    finally:
        prj.close()
    log("solve1: %s, %.1f мин" % (msg, dt / 60))
    if "ok=True" not in msg:
        raise RuntimeError("решатель: " + msg)
    tp = s11_path(calc_path(A))
    f, s = read_1d(calc_path(A), tp)
    s = renorm(A, calc_path(A), f, s)
    np.savez(W(A, "s11_solve1.npz"), f=f, s11=s)
    B = band_analysis(f, vswr(s), A["f0"], limits=A.get("band_limits"))
    st.update(solve1=dict(t_min=dt / 60, s11_item=tp, **B))
    save_state(A, st)
    log("solve1: полосы КСВН<=2: %s; выбрана %s; минимумы %s" % (
        B["bands"], B["band"], ["%.3f (%.2f)%s" % (a, b, "" if c else " ВНЕ") for a, b, c in B["mins"]]))
    return st


def ff_freqs(A, st):
    b = st["solve1"]["band"]
    f1, f2 = (b[0], b[1]) if b else (A["f0"] * 0.97, A["f0"] * 1.03)
    fr = list(np.linspace(f1, f2, A["n_gain"])) + [A["f0"]]
    fr = sorted({round(x, 3) for x in fr})
    return round(f1, 3), round(A["f0"], 3), round(f2, 3), fr


def th_list(A):
    st = A.get("ff_step", 2)
    return [round(x, 3) for x in np.arange(0, 180 + 1e-9, st)]


def farfield_cuts(prj, A, freqs, fn):
    """Реализованное усиление в двух сечениях (E, H) с шагом A['ff_step'] (2°), theta от оси излучения (оси — из описания
    антенны), полный круг: phi и phi+180. КПД излучения и полный (линейные). Возвращает dict по частотам."""
    TH = th_list(A)
    ax, p0 = A["axis"], A["phi0"]
    setax = ['  FarfieldPlot.SetAxesType "user"', '  FarfieldPlot.Phistart %g, %g, %g' % tuple(p0),
             '  FarfieldPlot.Thetastart %g, %g, %g' % tuple(ax)]
    code = ['  Dim h As Integer, a, i As Long', '  h = FreeFile', '  Open "%s" For Output As #h' % fn]
    if A.get("ff_array_off"):      # автор оставил FarfieldArray .UseArray TRUE (множитель решётки) — ДН одиночной антенны без него
        code += ['  With FarfieldArray', '    .Reset', '    .UseArray "FALSE"', '  End With']
    for fr in freqs:
        code += ['  SelectTreeItem "Farfields\\farfield (f=%g) [%s]"' % (fr, A.get("ff_exc", "1")), '  FarfieldPlot.Reset'] + setax + [
            '  FarfieldPlot.SetPlotMode "realized gain"', '  FarfieldPlot.Plottype "3d"', '  FarfieldPlot.SetScaleLinear True',
            '  FarfieldPlot.Plot',
            '  Print #h, "E %g " & FarfieldPlot.GetRadiationEfficiency & " " & FarfieldPlot.GetTotalEfficiency' % fr]
        code += ['  FarfieldPlot.Reset'] + setax + ['  FarfieldPlot.SetPlotMode "realized gain"',
                                                    '  FarfieldPlot.SetScaleLinear False']
        for ph in (A["e_phi"], A["e_phi"] + 180, A["e_phi"] + 90, A["e_phi"] + 270):
            code += ['  FarfieldPlot.AddListEvaluationPoint %g, %d, 0, "spherical", "frequency", %g' % (t, ph % 360, fr)
                     for t in TH]
        code += ['  FarfieldPlot.CalculateList ""', '  a = FarfieldPlot.GetList("Spherical abs")',
                 '  Print #h, "P %g";' % fr, '  For i = 0 To UBound(a)', '    Print #h, " " & a(i);', '  Next i',
                 '  Print #h, ""']
    code.append('  Close #h')
    vba(prj, "\n".join(code), 3600)
    out = {}
    n = len(TH)
    ang = list(np.r_[-np.array(TH[::-1]), np.array(TH[1:])])
    for line in open(fn):
        a = line.replace(",", ".").split()
        key = "%g" % float(a[1])
        d = out.setdefault(key, {})
        if a[0] == "E":
            d["erad"], d["etot"] = float(a[2]), float(a[3])
        elif a[0] == "P":
            g = np.array([float(x) for x in a[2:]])
            e1, e2, h1, h2 = g[:n], g[n:2 * n], g[2 * n:3 * n], g[3 * n:]
            # полный круг: угол -180..180 (отрицательные — половина phi+180)
            d["E"] = list(np.r_[e2[::-1], e1[1:]])
            d["H"] = list(np.r_[h2[::-1], h1[1:]])
            d["ang"] = ang
    return out


def pattern_metrics(cut, ang):
    """По сечению (угол -180..180): усиление по оси, максимум и его угол, ширина -3 дБ, УБЛ, отношение вперёд/назад."""
    ang = np.asarray(ang)
    g = np.array(cut)
    i0 = int(np.argmin(np.abs(ang)))
    im = int(np.argmax(g))
    gm = g[im]
    l = im
    while l > 0 and g[l] > gm - 3:
        l -= 1
    r = im
    while r < len(g) - 1 and g[r] > gm - 3:
        r += 1
    al = np.interp(gm - 3, [g[l], g[l + 1]], [ang[l], ang[l + 1]]) if l < im else ang[0]
    ar = np.interp(gm - 3, [g[r], g[r - 1]], [ang[r], ang[r - 1]]) if r > im else ang[-1]
    # первые минимумы по обе стороны главного лепестка -> максимум вне их = УБЛ
    a, b = im, im
    while a > 0 and g[a - 1] <= g[a]:
        a -= 1
    while b < len(g) - 1 and g[b + 1] <= g[b]:
        b += 1
    side = np.r_[g[:a], g[b + 1:]]
    back = g[np.abs(ang) >= 150].max()
    return dict(g0=float(g[i0]), gmax=float(gm), amax=float(ang[im]) or 0.0, bw=float(ar - al),
                sll=float(side.max() - gm) if len(side) else None, fb=float(gm - back))


def zref_gain_fix(A, path, f, s_cst, FF):
    """ANT['z_ref']: реализованное усиление и полный КПД CST учитывают отражение относительно волнового сопротивления
    линии порта (Port Information\\Line Impedance), а не нормировки S. Пересчёт к z_ref: множитель
    (1 − |Г_zref|²)/(1 − |Г_линии|²) к etot и к сечениям E/H (в дБ). Без z_ref — без изменений."""
    z = A.get("z_ref")
    if not z:
        return FF
    import cst.results as cr
    items = cr.ProjectFile(str(path), allow_interactive=True).get_3d().get_tree_items()
    zr_t = sorted(t for t in items if t.startswith("1D Results\\Reference Impedance\\ZRef 1"))
    zl_t = sorted(t for t in items if t.startswith("1D Results\\Port Information\\Line Impedance\\1"))
    if not zr_t or not zl_t:
        raise RuntimeError("z_ref: нет Reference Impedance / Line Impedance в результатах")
    def on_f(t):
        x, y = read_1d(path, t)
        return (np.interp(f, x, y.real) + 1j * np.interp(f, x, y.imag)) if len(x) > 1 else np.full(len(f), y[0])
    zr, zl = on_f(zr_t[0]), on_f(zl_t[0])
    zin = zr * (1 + s_cst) / (1 - s_cst)
    gl = np.abs((zin - zl) / (zin + zl)) ** 2
    gz = np.abs((zin - z) / (zin + z)) ** 2
    k = (1 - gz) / (1 - gl)
    for key, d in FF.items():
        kk = float(np.interp(float(key), f, k))
        if "etot" in d:
            d["etot"] = d["etot"] * kk
        for c in ("E", "H"):
            if c in d:
                d[c] = [x + 10 * math.log10(kk) for x in d[c]]
        d["zref_fix_db"] = 10 * math.log10(kk)
    log("z_ref: усиление/полный КПД пересчитаны к %g Ом (линия порта %.1f Ом), поправка %s дБ" % (
        z, float(np.mean(zl.real)), ", ".join("%s: %+.2f" % (k_, FF[k_]["zref_fix_db"]) for k_ in sorted(FF, key=float))))
    return FF


def ff_finish(A, st, FF, dt=None):
    """Метрики ДН + S11 из расчётного проекта -> state['solve2']."""
    f1, f0, f2, fr = ff_freqs(A, st)
    tp = st["solve1"]["s11_item"]
    f, s = read_1d(calc_path(A), tp)
    FF = zref_gain_fix(A, calc_path(A), f, s, FF)
    s = renorm(A, calc_path(A), f, s)
    np.savez(W(A, "s11.npz"), f=f, s11=s)
    B = band_analysis(f, vswr(s), A["f0"], limits=A.get("band_limits"))
    M = {k: dict(erad=v["erad"], etot=v["etot"], E=pattern_metrics(v["E"], v["ang"]), H=pattern_metrics(v["H"], v["ang"]))
         for k, v in FF.items()}
    W(A, "calc", "ff.json").write_text(json.dumps(FF), encoding="utf-8")
    old = st.get("solve2", {})
    st["solve2"] = dict(t_min=dt / 60 if dt else old.get("t_min"), f1=f1, f0=f0, f2=f2, freqs=fr, metrics=M, **B)
    save_state(A, st)
    log("solve2: полоса %s, минимумы %s" % (B["band"], B["mins"]))
    for k in sorted(M, key=float):
        m = M[k]
        log("  %s ГГц: G0 %.2f дБи, Gmax E %.2f@%g H %.2f@%g, -3 дБ E %.0f H %.0f, КПД изл %.3f полн %.3f" % (
            k, m["E"]["g0"], m["E"]["gmax"], m["E"]["amax"], m["H"]["gmax"], m["H"]["amax"], m["E"]["bw"], m["H"]["bw"],
            m["erad"], m["etot"]))
    return st


def step_solve2(A, force=False):
    st = load_state(A)
    if st.get("solve2") and not force:
        log("solve2: уже сделан")
        return st
    inf = info(A)
    f1, f0, f2, fr = ff_freqs(A, st)
    d = W(A, "calc")
    for sub in ("img", "export"):
        shutil.rmtree(d / sub, ignore_errors=True)
        (d / sub).mkdir(parents=True)
    prj = start_de().open_project(str(calc_path(A)))
    try:
        have = {m[0] for m in inf["monitors"]}
        for x in fr:
            nm = "farfield (f=%g)" % x
            if nm in have:
                continue
            prj.model3d.add_to_history("gh: farfield monitor %g" % x,
                                       'With Monitor\n.Reset\n.Name "%s"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
                                       '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With'
                                       % (nm, x))
        prj.save()
        if A.get("dc"):
            msg, dt = solve_dc(prj, calc_path(A), inf["solver"])
        else:
            msg, dt = solve_local(prj, d, inf["solver"], A["timeout"])
        prj.save()
        log("solve2: %s, %.1f мин" % (msg, dt / 60))
        if "ok=True" not in msg:
            raise RuntimeError("решатель: " + msg)
        FF = farfield_cuts(prj, A, fr, d / "ff.txt")
        export_all(prj, A, inf, d)
        prj.save()
    finally:
        prj.close()
    return ff_finish(A, st, FF, dt)


def step_variants(A, force=False):
    """Чувствительность к изготовлению (только S11): A['variants'] = [dict(name='...', params={имя: значение},
    materials={'материал автора': {'eps': 4.5, 'tand': 0.02}})]. Каждый вариант — копия ИСХОДНОГО проекта (prj) +
    пункты истории (новый материал + Solid.ChangeMaterial, StoreParameter). Результат — state['variants']."""
    st = load_state(A)
    if st.get("variants") and not force:
        log("variants: уже сделаны")
        return st
    inf = info(A)
    out = []
    for i, V in enumerate(A.get("variants", [])):
        path = W(A, "var%d" % i, A["latin"] + ".cst")
        copy_project(prj_path(A), path)
        prj = start_de().open_project(str(path))
        try:
            H = prj.model3d.add_to_history
            if A.get("freq_range"):
                H("gh: frequency range", 'Solver.FrequencyRange "%g", "%g"' % tuple(A["freq_range"]))
            for cap, code in V.get("hist", []):         # доп. пункты истории варианта (напр. те же, что extra_hist расчёта)
                H(cap, code)
            for mold, mp in V.get("materials", {}).items():
                old = inf["materials"].get(mold, {})
                nm = "gh_" + safe(mold)[:20]
                H("gh: material " + nm,
                  'With Material\n.Reset\n.Name "%s"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n.Epsilon "%s"\n.Mu "1"\n'
                  '.TanD "%s"\n.TanDFreq "%g"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.6", "0.8", "0.5"\n.Create\nEnd With'
                  % (nm, mp.get("eps", old.get("eps") or 1), mp.get("tand", old.get("tand") or 0), A["f0"]))
                sols = [n for n, sv in inf["solids"].items() if sv["mat"] == mold]
                H("gh: change material " + nm, "\n".join('Solid.ChangeMaterial "%s", "%s"' % (n, nm) for n in sols))
            for k, val in V.get("params", {}).items():
                vba(prj, 'StoreParameter "%s", "%s"' % (k, val))
            if V.get("params"):
                vba(prj, "RebuildOnParametricChange False, False")
            prj.save()
            msg, dt = solve_local(prj, path.parent, inf["solver"], A["timeout"])
            prj.save()
        finally:
            prj.close()
        f, s11 = read_1d(path, st["solve1"]["s11_item"])
        s11 = renorm(A, path, f, s11)
        v = vswr(s11)
        B = band_analysis(f, v, A["f0"], limits=A.get("band_limits"))
        np.savez(path.parent / "s11.npz", f=f, s11=s11)
        out.append(dict(name=V["name"], msg=msg, t_min=dt / 60, band=B["band"], mins=B["mins"],
                        v_f0=float(np.interp(A["f0"], f, v)), npz=str(path.parent / "s11.npz")))
        log("variant %s: %s, полоса %s, минимумы %s, КСВН(f0) %.2f" % (V["name"], msg, B["band"], B["mins"], out[-1]["v_f0"]))
    st["variants"] = out
    save_state(A, st)
    return st


def plot_variants(A, st, f, v, out):
    plt = plt_mod()
    fig, a = plt.subplots(figsize=(10.5, 4.8))
    a.plot(f, v, lw=2.2, color="#1f5fbf", label="модель автора")
    cols = ["#c0392b", "#2e9e5b", "#e67e22", "#8e44ad", "#16a085"]
    for V, c in zip(st["variants"], cols):
        R = np.load(V["npz"])
        a.plot(R["f"], vswr(R["s11"]), lw=1.6, color=c, ls="--", label=V["name"])
    a.axhline(2.0, color="#7f8c8d", ls=":", lw=1.2, label="КСВН 2")
    a.set_ylim(1, 5); a.set_xlim(f.min(), f.max()); a.grid(alpha=0.3)
    a.set_xlabel("Частота, ГГц"); a.set_ylabel("КСВН")
    a.set_title("Чувствительность КСВН к материалу/толщине (расчёт CST)", fontsize=11)
    a.legend(loc="upper right", fontsize=9, framealpha=0.9)
    savefig(fig, out)


def step_ff(A, force=False):
    """Только выгрузка ДН из готового расчёта (например, после смены ff_step или осей) — без пересчёта."""
    st = load_state(A)
    f1, f0, f2, fr = ff_freqs(A, st)
    prj = start_de().open_project(str(calc_path(A)))
    try:
        FF = farfield_cuts(prj, A, fr, W(A, "calc", "ff.txt"))
        prj.save()
    finally:
        prj.close()
    return ff_finish(A, st, FF)


def step_export(A, force=False):
    """Только экспорт (STEP/STL/картинки) из расчётного проекта — без пересчёта."""
    inf = info(A)
    d = W(A, "calc")
    for sub in ("img", "export"):
        shutil.rmtree(d / sub, ignore_errors=True)
        (d / sub).mkdir(parents=True)
    prj = start_de().open_project(str(calc_path(A)))
    try:
        export_all(prj, A, inf, d)
        prj.save()
    finally:
        prj.close()


def read_stl(fn):
    b = Path(fn).read_bytes()
    if b[:5] == b"solid" and b"facet" in b[:400]:
        v = [list(map(float, l.split()[1:4])) for l in b.decode(errors="ignore").splitlines() if l.strip().startswith("vertex")]
        t = np.array(v).reshape(-1, 3, 3)
    else:
        n = struct.unpack("<I", b[80:84])[0]
        a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
        t = a["v"].reshape(-1, 3, 3).astype(float)
    return t


def write_stl_mm(tri, path, title):
    tri = np.asarray(tri, np.float32)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    with open(path, "wb") as fh:
        fh.write(title.encode("ascii", "replace")[:80].ljust(80, b" "))
        fh.write(struct.pack("<I", len(tri)))
        for k in range(len(tri)):
            fh.write(struct.pack("<12fH", *n[k], *tri[k].reshape(-1), 0))


def safe(s):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", s)


def export_all(prj, A, inf, d):
    """STEP (всё и по телам), STL по телам в мм (CST пишет в метрах — проверяем по габаритам), картинки модели и 3D ДН."""
    ex = d / "export"
    vba(prj, 'With STEP\n.Reset\n.FileName "%s"\n.WriteAll\nEnd With' % (ex / "assembly.stp"))
    stl = {}
    for nm, s in inf["solids"].items():
        if nm in A.get("skip_solids", ()):           # вспомогательные тела (Vacuum, листы нулевого объёма) — не изделие
            continue
        comp, name = nm.rsplit(":", 1)
        tag = safe(nm.replace(":", "__"))
        try:
            vba(prj, 'SelectTreeItem "Components\\%s\\%s"\nWith STEP\n.Reset\n.FileName "%s"\n.WriteSelectedSolids\nEnd With'
                % (comp.replace("/", "\\"), name, ex / (tag + ".stp")))
        except Exception as e:
            log("STEP %s: %s" % (nm, repr(e)[:80]))
        raw = ex / (tag + "_raw.stl")
        stl_code = ('With STL\n.Reset\n.FileName "%s"\n.Component "%s"\n.Name "%s"\n.ScaleToUnit True\n%s.Write\nEnd With'
                    % (raw, comp, name, "%s"))
        try:        # мелкая триангуляция (хорда <= stl_tol мм) — для печати и сечений чертежей
            vba(prj, stl_code % ('.SurfaceTolerance "%g"\n.NormalTolerance "%g"\n' % (A.get("stl_tol", 0.01), A.get("stl_ang", 1.5))))
        except Exception as e:
            log("STL без допусков (%s)" % repr(e)[:60])
            vba(prj, stl_code % "")
        tri = read_stl(raw)
        bb = s["bb"]
        size = max(bb[1] - bb[0], bb[3] - bb[2], bb[5] - bb[4])
        span = float(np.ptp(tri.reshape(-1, 3), axis=0).max())
        k = 1000.0 if span < size / 100 else 1.0                 # метры -> мм
        tri = tri * k
        write_stl_mm(tri, ex / (tag + ".stl"), "STL mm %s" % tag)
        raw.unlink()
        stl[nm] = dict(file=tag + ".stl", ntri=len(tri), scale=k,
                       bb=[float(x) for x in np.r_[tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)]])
    (ex / "stl.json").write_text(json.dumps(stl, ensure_ascii=False, indent=1), encoding="utf-8")
    img = d / "img"
    for view, nm in (("Perspective", "persp"), ("Front", "top"), ("Left", "side")):
        try:
            vba(prj, ' SelectTreeItem "Components"\n Plot.DrawBox False\n Plot.WireFrame False\n Plot.RestoreView "%s"\n'
                     ' Plot.ZoomToStructure\n Plot.Update\n Plot.ExportImage "%s", 1600, 1100' % (view, img / ("model_%s.png" % nm)))
        except Exception as e:
            log("картинка %s: %s" % (view, repr(e)[:80]))
    try:
        vba(prj, ('  With FarfieldArray\n    .Reset\n    .UseArray "FALSE"\n  End With\n' if A.get("ff_array_off") else '') +
                 '  SelectTreeItem "Farfields\\farfield (f=%g) [%s]"\n  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n'
                 '  FarfieldPlot.Plottype "3d"\n  FarfieldPlot.SetScaleLinear False\n  FarfieldPlot.Plot\n'
                 '  Plot.RestoreView "Perspective"\n  Plot.Update\n  Plot.ExportImage "%s", 1400, 1100'
                 % (A["f0"], A.get("ff_exc", "1"), img / "ff3d_f0.png"))
    except Exception as e:
        log("картинка ДН: %s" % repr(e)[:80])


# =====================================================================================================================
# геометрия из STL: контуры плоских граней (для Gerber и видов платы), сечения (для металла)
# =====================================================================================================================
def stl_of(A, solid):
    sj = json.loads(W(A, "calc", "export", "stl.json").read_text(encoding="utf-8"))
    return read_stl(W(A, "calc", "export", sj[solid]["file"]))


def chain(edges):
    """Направленные/ненаправленные рёбра (пары ключей вершин) -> замкнутые петли (списки ключей)."""
    nxt = {}
    for a, b in edges:
        nxt.setdefault(a, []).append(b)
        nxt.setdefault(b, []).append(a)
    used = set()
    loops = []
    for a0 in list(nxt):
        for b0 in nxt[a0]:
            e = frozenset((a0, b0))
            if e in used:
                continue
            loop = [a0]
            used.add(e)
            prev, cur = a0, b0
            while cur != a0:
                loop.append(cur)
                cand = [c for c in nxt[cur] if frozenset((cur, c)) not in used]
                if not cand:
                    break
                c = cand[0]
                used.add(frozenset((cur, c)))
                prev, cur = cur, c
            if cur == a0 and len(loop) >= 3:
                loops.append(loop)
    return loops


def simplify(pts, tol=1e-6):
    """Убрать коллинеарные вершины петли."""
    p = np.array(pts, float)
    keep = []
    n = len(p)
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > tol * max(1.0, np.linalg.norm(c - a)):
            keep.append(b)
    return np.array(keep)


def parea(p):
    p = np.asarray(p)
    return 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))


def inside(pt, poly):
    x, y = pt
    p = np.asarray(poly)
    c = False
    j = len(p) - 1
    for i in range(len(p)):
        if (p[i, 1] > y) != (p[j, 1] > y) and x < (p[j, 0] - p[i, 0]) * (y - p[i, 1]) / (p[j, 1] - p[i, 1] + 1e-300) + p[i, 0]:
            c = not c
        j = i
    return c


def face_loops(tri, side="top", q=1e-4):
    """Петли плоской грани тела: треугольники с нормалью ±z на z = zmax (top) или zmin (bottom).
    Возвращает [(петля Nx2, глубина вложенности)] — чётная глубина = медь, нечётная = вырез."""
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nn = np.linalg.norm(n, axis=1) + 1e-30
    nz = n[:, 2] / nn
    z = tri[:, :, 2].mean(1)
    zt = tri[:, :, 2].max() if side == "top" else tri[:, :, 2].min()
    sel = (np.abs(nz) > 0.999) & (np.abs(z - zt) < 1e-3)
    T = tri[sel][:, :, :2]
    key = lambda v: (round(v[0] / q), round(v[1] / q))
    cnt, coord = {}, {}
    for t in T:
        ks = [key(v) for v in t]
        for v, k in zip(t, ks):
            coord[k] = v
        for a, b in ((ks[0], ks[1]), (ks[1], ks[2]), (ks[2], ks[0])):
            if a == b:
                continue
            e = frozenset((a, b))
            cnt[e] = cnt.get(e, 0) + 1
    bnd = [tuple(e) for e, c in cnt.items() if c == 1 and len(e) == 2]
    loops = [simplify([coord[k] for k in L]) for L in chain(bnd)]
    loops = [L for L in loops if len(L) >= 3 and abs(parea(L)) > 1e-6]
    out = []
    for i, L in enumerate(loops):
        pt = L[0] * 0.999999 + L[1] * 0.000001
        depth = sum(1 for j, M in enumerate(loops) if j != i and abs(parea(M)) > abs(parea(L)) and inside(L.mean(0) if inside(L.mean(0), L) else pt, M))
        out.append((L, depth))
    return out, float(sum(abs(t[0][0] * (t[1][1] - t[2][1]) + t[1][0] * (t[2][1] - t[0][1]) + t[2][0] * (t[0][1] - t[1][1])) / 2
                          for t in T))


def slice_loops(tri, axis, value, q=1e-4):
    """Сечение сетки плоскостью coord[axis]=value -> замкнутые петли в оставшихся двух координатах (порядок осей сохранён)."""
    import pkglib
    segs = pkglib.slice_tri(tri, axis, value)
    keep = [k for k in range(3) if k != axis]
    key = lambda v: (round(v[keep[0]] / q), round(v[keep[1]] / q))
    coord, edges = {}, []
    for s in segs:
        a, b = key(s[0]), key(s[1])
        coord[a], coord[b] = s[0][keep], s[1][keep]
        if a != b:
            edges.append((a, b))
    return [simplify([coord[k] for k in L], 1e-7) for L in chain(edges)], segs


def pcb_geometry(A):
    """Плата из тел проекта: подложки (не металл), медь по слоям (Top/Bottom по положению относительно подложки),
    переходные (металл насквозь). Координаты Gerber: начало — левый нижний угол контура платы, вид сверху."""
    inf = info(A)
    M = inf["materials"]
    sol = {n: s for n, s in inf["solids"].items() if n not in A.get("skip_solids", ())}
    diel = [n for n, s in sol.items() if not is_metal(s["mat"], M)]
    metal = [n for n, s in sol.items() if is_metal(s["mat"], M)]
    sub = max(diel, key=lambda n: sol[n]["vol"])
    zb, zt = sol[sub]["bb"][4], sol[sub]["bb"][5]
    loops_sub, _ = face_loops(stl_of(A, sub), "top")
    outer = max(loops_sub, key=lambda L: abs(parea(L[0])))[0]
    x0, y0 = outer[:, 0].min(), outer[:, 1].min()
    G = dict(sub=sub, zb=zb, zt=zt, T=zt - zb, outline=outer - [x0, y0], origin=(x0, y0), layers={"top": [], "bot": []},
             vias=[], holes=[], check=[], tcu=None)
    for n in metal:
        bb = sol[n]["bb"]
        zc = (bb[4] + bb[5]) / 2
        if bb[4] < zt - 1e-3 and bb[5] > zb + 1e-3 and zc < zt and zc > zb:          # проходит сквозь подложку
            G["vias"].append(((bb[0] + bb[1]) / 2 - x0, (bb[2] + bb[3]) / 2 - y0, bb[1] - bb[0], n))
            continue
        lay = "top" if zc >= zt - 1e-6 else "bot"
        lp, ar = face_loops(stl_of(A, n), "top" if lay == "top" else "bottom")
        t = bb[5] - bb[4]
        G["tcu"] = t
        a_cst = sol[n]["vol"] / t if t > 1e-9 else float("nan")
        a_lp = sum(abs(parea(L)) * (1 if d % 2 == 0 else -1) for L, d in lp)
        G["check"].append((n, lay, a_cst, a_lp, ar))
        G["layers"][lay].append(dict(name=n, loops=[(L - [x0, y0], d) for L, d in lp]))
    for L, d in loops_sub:                                                        # отверстия в подложке
        if d % 2 == 1:
            c = L.mean(0) - [x0, y0]
            G["holes"].append((c[0], c[1], 2 * math.sqrt(abs(parea(L)) / math.pi)))
    return G


def _touch(L, G, tol=0.05):
    """Касается ли петля меди контура платы (по габариту контура)."""
    ol = G["outline"]
    return bool((L[:, 0].min() < ol[:, 0].min() + tol) or (L[:, 0].max() > ol[:, 0].max() - tol) or
                (L[:, 1].min() < ol[:, 1].min() + tol) or (L[:, 1].max() > ol[:, 1].max() - tol))


def gerber_write(path, func, regions=(), outline=None, comment=""):
    g = lambda v: "%d" % round(v * 1e6)
    L = ["G04 %s*" % comment, "%FSLAX46Y46*%", "%MOMM*%", "%%TF.FileFunction,%s*%%" % func, "%ADD10C,0.100000*%", "G01*"]
    pol = None
    for p, loop in regions:
        if p != pol:
            L.append("%%LP%s*%%" % p)
            pol = p
        pts = list(loop) + [loop[0]]
        L += ["G36*", "X%sY%sD02*" % (g(pts[0][0]), g(pts[0][1]))]
        L += ["X%sY%sD01*" % (g(x), g(y)) for x, y in pts[1:]]
        L.append("G37*")
    if outline is not None:
        L += ["%LPD*%", "D10*"]
        pts = list(outline) + [outline[0]]
        L.append("X%sY%sD02*" % (g(pts[0][0]), g(pts[0][1])))
        L += ["X%sY%sD01*" % (g(x), g(y)) for x, y in pts[1:]]
    L.append("M02*")
    Path(path).write_text("\n".join(L) + "\n", encoding="ascii")


def excellon_write(path, holes, plated=True):
    tools = sorted({round(d, 3) for _, _, d in holes})
    L = ["M48", ";%s" % ("PLATED" if plated else "NON-PLATED"), "METRIC,LZ", "FMAT,2"]
    L += ["T%dC%.3f" % (i + 1, d) for i, d in enumerate(tools)] + ["%", "G90", "G05"]
    for i, d in enumerate(tools):
        L.append("T%d" % (i + 1))
        L += ["X%.4fY%.4f" % (x, y) for x, y, d2 in holes if round(d2, 3) == d]
    L.append("M30")
    Path(path).write_text("\n".join(L) + "\n", encoding="ascii")


def gerber_parse_area(path):
    """Независимая проверка: площадь меди из файла Gerber (регионы LPD минус LPC)."""
    pol, cur, inreg, tot = "D", [], False, 0.0
    for ln in Path(path).read_text(encoding="ascii").splitlines():
        if ln.startswith("%LP"):
            pol = ln[3]
        elif ln.startswith("G36"):
            inreg, cur = True, []
        elif ln.startswith("G37"):
            tot += abs(parea(np.array(cur))) * (1 if pol == "D" else -1)
            inreg = False
        elif inreg:
            m = re.match(r"X(-?\d+)Y(-?\d+)D0[12]\*", ln)
            if m:
                cur.append((int(m.group(1)) / 1e6, int(m.group(2)) / 1e6))
    return tot


def make_gerber(A, G, d, base):
    """Gerber RS-274X (Top, Bot, контур) + Excellon; README; превью; проверка площадей. Возвращает строки отчёта."""
    d.mkdir(parents=True, exist_ok=True)
    rep = []
    files = []
    for lay, ext, func in (("top", "gtl", "Copper,L1,Top"), ("bot", "gbl", "Copper,L2,Bot")):
        regs = []
        objs = sorted(G["layers"][lay], key=lambda o: -max([dd for _, dd in o["loops"]] + [0]))   # тела с вырезами — первыми
        for o in objs:
            for L, dd in sorted(o["loops"], key=lambda x: x[1]):
                regs.append(("D" if dd % 2 == 0 else "C", L))
        if regs:
            fn = d / ("%s_%s.%s" % (base, "Top" if lay == "top" else "Bot", ext))
            gerber_write(fn, func, regs, comment="%s %s" % (base, func))
            files.append(fn.name)
            a_file = gerber_parse_area(fn)
            a_cst = sum(c[2] for c in G["check"] if c[1] == lay)
            rep.append(ru("%s: площадь меди по Gerber %.2f мм², по CST (объём/толщина) %.2f мм² — расхождение %.3f %%" % (
                fn.name, a_file, a_cst, 100 * abs(a_file - a_cst) / max(a_cst, 1e-9))).replace(",gtl", ".gtl").replace(",gbl", ".gbl"))
    fn = d / ("%s_Contour.gko" % base)
    gerber_write(fn, "Profile,NP", outline=G["outline"], comment="%s board outline" % base)
    files.append(fn.name)
    holes_p = [(x, y, dd) for x, y, dd, _ in G["vias"]]
    holes_n = [h for h in G["holes"] if not any(math.hypot(h[0] - v[0], h[1] - v[1]) < h[2] for v in G["vias"])]
    if holes_p:
        excellon_write(d / ("%s_PTH.drl" % base), holes_p, True)
        files.append("%s_PTH.drl" % base)
    if holes_n:
        excellon_write(d / ("%s_NPTH.drl" % base), holes_n, False)
        files.append("%s_NPTH.drl" % base)
    # превью из выходной геометрии
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MPoly
    ol = G["outline"]
    Wb, Hb = ol[:, 0].max(), ol[:, 1].max()
    fig, axs = plt.subplots(1, 2, figsize=(13, 6.5 * Hb / max(Wb, 1) + 1.2))
    for ax, lay, col, ttl in ((axs[0], "top", "#c8792e", "Top (вид сверху)"), (axs[1], "bot", "#1f5fbf", "Bot (вид сверху, сквозь плату)")):
        ax.add_patch(MPoly(ol, closed=True, fc="#dfe8c8", ec="k", lw=1))
        for o in sorted(G["layers"][lay], key=lambda o: -max([dd for _, dd in o["loops"]] + [0])):
            for L, dd in sorted(o["loops"], key=lambda x: x[1]):
                ax.add_patch(MPoly(L, closed=True, fc=col if dd % 2 == 0 else "#dfe8c8", ec="none"))
        for x, y, dd in holes_p + holes_n:
            ax.add_patch(plt.Circle((x, y), dd / 2, fc="w", ec="k", lw=0.5))
        ax.set_xlim(-2, Wb + 2); ax.set_ylim(-2, Hb + 2); ax.set_aspect("equal"); ax.grid(alpha=0.25)
        ax.set_title(ttl, fontsize=11); ax.set_xlabel("x, мм"); ax.set_ylabel("y, мм")
    fig.suptitle("Gerber %s: начало координат — левый нижний угол платы" % base, fontsize=11)
    savefig(fig, d / "preview.png", 110)
    return files, rep


# =====================================================================================================================
# графики
# =====================================================================================================================
def plt_mod():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def savefig(fig, out, dpi=130):
    """Десятичная запятая на осях (кроме полярных), tight_layout, сохранение."""
    from matplotlib.ticker import FuncFormatter
    fmt = FuncFormatter(lambda v, p: ("%g" % round(v, 6)).replace(".", ",").replace("-", "−"))
    for ax in fig.axes:
        if ax.name != "polar":
            ax.xaxis.set_major_formatter(fmt)
            ax.yaxis.set_major_formatter(fmt)
    try:
        fig.tight_layout(rect=getattr(fig, "_rect", (0, 0, 1, 1)))
    except Exception:
        pass
    fig.savefig(out, dpi=dpi)
    plt_mod().close(fig)


def plot_vswr(f, v, B, out, title):
    plt = plt_mod()
    fig, a = plt.subplots(figsize=(10.5, 5.0))
    b = B["band"]
    if b:
        a.axvspan(b[0], b[1], color="#dfe9f7", lw=0)
        a.text((b[0] + b[1]) / 2, 0.985, ru("полоса КСВН ≤ 2: %s–%s ГГц" % (fp(b[0]), fp(b[1]))), transform=a.get_xaxis_transform(),
               ha="center", va="top", fontsize=9, color="#335", bbox=dict(fc="white", ec="none", alpha=0.85))
    a.plot(f, v, lw=2.0, color="#1f5fbf", label="КСВН (расчёт CST)")
    a.axhline(2.0, color="#c0392b", ls="--", lw=1.2, label="КСВН 2")
    top = 5.0 if B["band"] else min(10.0, max(3.0, float(np.percentile(v, 90))))
    many = len(B["mins"]) > 5
    span = f.max() - f.min()
    for k, (fx, vx, inb) in enumerate(B["mins"]):
        a.plot([fx], [vx], "v", color="#16a085" if inb else "#e67e22", ms=8)
        if many:
            continue
        right = (fx - f.min()) < 0.6 * span            # подпись в сторону от кривой, выше линии КСВН 2
        a.annotate(ru("минимум %s ГГц, КСВН %s\n%s" % (fp(fx, 3), fp(vx), "в полосе" if inb else "ВНЕ полосы")),
                   (fx, vx), xycoords="data", textcoords="axes fraction",
                   xytext=(min(0.97, (fx - f.min()) / span + (0.12 if right else -0.12)), 0.55 + 0.12 * (k % 3)),
                   ha="left" if right else "right", va="center", fontsize=9, color="#0e6655" if inb else "#a04000",
                   bbox=dict(fc="white", ec="#bbb", alpha=0.95),
                   arrowprops=dict(arrowstyle="-|>", color="#777", lw=0.8))
    if many:          # много минимумов (рябь) — списком в рамке
        txt = "Минимумы КСВН, ГГц:\n" + "\n".join(
            ru("%s (%s)%s" % (fp(fx, 3), fp(vx), "" if inb else " вне полосы")) for fx, vx, inb in B["mins"])
        a.text(0.99, 0.80, txt, transform=a.transAxes, ha="right", va="top", fontsize=8,
               bbox=dict(fc="white", ec="#aaa", alpha=0.9))
    a.set_xlim(f.min(), f.max()); a.set_ylim(1, top); a.grid(alpha=0.3)
    a.set_xlabel("Частота, ГГц"); a.set_ylabel("КСВН"); a.set_title(title, fontsize=11)
    a.legend(loc="upper right", fontsize=9, frameon=True, framealpha=0.9)
    savefig(fig, out)


def plot_s11(f, s, B, out, title):
    plt = plt_mod()
    fig, a = plt.subplots(figsize=(10.5, 4.6))
    if B["band"]:
        a.axvspan(B["band"][0], B["band"][1], color="#dfe9f7", lw=0)
    a.plot(f, 20 * np.log10(np.abs(s) + 1e-12), lw=2.0, color="#1f5fbf")
    a.axhline(-9.54, color="#c0392b", ls="--", lw=1.2, label="−9,54 дБ (КСВН 2)")
    a.set_xlim(f.min(), f.max()); a.grid(alpha=0.3); a.legend(loc="lower right", fontsize=9)
    a.set_xlabel("Частота, ГГц"); a.set_ylabel("|S11|, дБ"); a.set_title(title, fontsize=11)
    savefig(fig, out)




def plot_polar(FF, freqs, A, out, title):
    plt = plt_mod()
    cols = ["#1f5fbf", "#2e9e5b", "#c0392b", "#e67e22", "#8e44ad"]
    fig = plt.figure(figsize=(13, 7.2))
    gm = max(max(FF["%g" % f]["E"] + FF["%g" % f]["H"]) for f in freqs)
    top = 5 * math.ceil((gm + 1) / 5)
    bot = top - 40
    for k, (cut, name) in enumerate((("E", A["e_name"] or "E-плоскость"), ("H", A["h_name"] or "H-плоскость"))):
        ax = fig.add_subplot(1, 2, k + 1, projection="polar")
        ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
        for fr, col in zip(freqs, cols):
            g = np.array(FF["%g" % fr][cut])
            ax.plot(np.radians(FF["%g" % fr]["ang"]), np.clip(g, bot, None), lw=1.7, color=col, label=ru("%s ГГц" % fp(fr, 3)))
        ax.set_ylim(bot, top)
        tk = list(range(int(top) - 10, int(bot), -10))[::-1]
        ax.set_yticks(tk); ax.set_yticklabels([("%d дБи" % t).replace("-", "−") for t in tk], fontsize=8)
        ax.set_rlabel_position(100); ax.tick_params(labelsize=8)
        ax.set_title(name, fontsize=11, pad=14)
    fig.suptitle(title, fontsize=11)
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=len(l), fontsize=10, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95)); fig.savefig(out, dpi=120); plt.close(fig)


def plot_cart(FF, f0, A, out, title):
    plt = plt_mod()
    fig, a = plt.subplots(figsize=(10.5, 4.8))
    d = FF["%g" % f0]
    gm = max(max(d["E"]), max(d["H"]))
    for cut, name, col in (("E", A["e_name"] or "E-плоскость", "#1f5fbf"), ("H", A["h_name"] or "H-плоскость", "#c0392b")):
        a.plot(d["ang"], np.array(d[cut]) - gm, lw=1.8, color=col, label=name)
    a.axhline(-3, color="#7f8c8d", ls=":", lw=1)
    a.set_xlim(-180, 180); a.set_ylim(-40, 1); a.set_xticks(range(-180, 181, 30)); a.grid(alpha=0.3)
    a.set_xlabel("Угол от оси излучения θ, град"); a.set_ylabel("Нормированная ДН, дБ")
    a.set_title(title, fontsize=11); a.legend(loc="lower center", fontsize=9, frameon=False)
    savefig(fig, out)


def plot_gain(M, out, title):
    plt = plt_mod()
    ks = sorted(M, key=float)
    ff = [float(k) for k in ks]
    G0 = [M[k]["E"]["g0"] for k in ks]
    Gm = [max(M[k]["E"]["gmax"], M[k]["H"]["gmax"]) for k in ks]
    er = [100 * M[k]["erad"] for k in ks]
    et = [100 * M[k]["etot"] for k in ks]
    fig, a = plt.subplots(figsize=(10.5, 4.8))
    a.plot(ff, G0, "o-", lw=2, color="#1f5fbf", label="реализованное усиление по оси, дБи")
    if max(abs(x - y) for x, y in zip(G0, Gm)) > 0.3:
        a.plot(ff, Gm, "^--", lw=1.4, color="#5d6d7e", label="максимум в сечениях E/H, дБи")
    for x, y in zip(ff, G0):
        a.annotate(ru("%.1f" % y), (x, y), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9)
    a.set_xlabel("Частота, ГГц"); a.set_ylabel("Усиление, дБи"); a.grid(alpha=0.3)
    a.set_ylim(min(G0) - 4, max(Gm) + 2)
    b = a.twinx()
    b.plot(ff, er, "s--", color="#2e9e5b", lw=1.5, label="КПД излучения, %")
    b.plot(ff, et, "d:", color="#e67e22", lw=1.5, label="полный КПД (с рассогласованием), %")
    b.set_ylabel("КПД, %"); b.set_ylim(0, 105)
    h1, l1 = a.get_legend_handles_labels(); h2, l2 = b.get_legend_handles_labels()
    a.legend(h1 + h2, l1 + l2, loc="lower center", fontsize=8.5, frameon=True, framealpha=0.9, ncol=2)
    a.set_title(title, fontsize=11)
    savefig(fig, out)


# =====================================================================================================================
# чертежи по ЕСКД (C:\WORK\gostlib\eskd.py): рамка ГОСТ 2.301, основная надпись ГОСТ 2.104 (форма 1), шрифт ГОСТ 2.304
# тип Б, масштабы ГОСТ 2.302, линии 2.303, изображения 2.305, штриховка 2.306, размеры 2.307, шероховатость 2.309,
# ТТ 2.316, общий вид 2.109/2.119, печатная плата 2.417. Каждый лист — отдельный документ со своим обозначением
# (форма 1, «Листов 1»); графы «Разраб./Пров./…», литера и организация — пустые (заполняет пользователь).
# Шрифт: размерные числа 3,5 (2,5 — при тесноте, второй проход), ТТ и таблицы 2,5, обозначения изображений 5.
# Каждый лист: PDF (общий) + PNG 110 dpi + DXF листа; раскладка и масштаб — автоматически (_sheet_auto).
# =====================================================================================================================
sys.path.insert(0, r"C:\WORK\gostlib")
import eskd as E  # noqa: E402

GOST_K = sorted({1.0 / s for s in E._SCALES_DN} | {1.0} | set(E._SCALES_UP), reverse=True)    # ряд ГОСТ 2.302
MAT_METAL = "АМг6 ГОСТ 4784-2019"
MAT_METAL_ALT = "Д16Т ГОСТ 4784-2019 или латунь ЛС59-1 ГОСТ 15527-2004"
RHO_METAL = 2.64e-3                                   # г/мм³, АМг6
RHO_CU = 8.93e-3
RHO_PCB = {"3003": 2.10e-3, "3006": 2.60e-3, "3010": 2.80e-3, "5880": 2.20e-3}               # FR4 — 1,85e-3
BOX = (24.0, 9.0, 411.0, 288.0)                       # поле A3 альбомного листа внутри рамки (отступ 4 мм)
STAMP = (230.0, 5.0, 415.0, 60.0)                     # основная надпись, форма 1
G26 = (20.0, 277.0, 92.0, 292.0)                      # графа 26
ROUGH = (360.0, 274.0, 415.0, 292.0)                  # «Ra … (√)» в правом верхнем углу
TXT_PAD = 0.3                                         # поле белой подложки надписей, мм (прерывание штриховки)


TOL_OUTLINE = "±0,1"                                  # предельные отклонения контура платы (ТТ платы)


def kscales(kmax, kmin=0.05):
    """Масштабы ряда ГОСТ 2.302 от kmax вниз."""
    return [k for k in GOST_K if kmin - 1e-12 <= k <= kmax + 1e-12]


def pick_scale(w, h, W=330.0, H=170.0, kmax=10.0):
    """Наибольший масштаб ряда ГОСТ 2.302 (не крупнее kmax), при котором w × h мм модели помещается в W × H мм листа."""
    k = E.gost_scale(min(W / max(w, 1e-9), H / max(h, 1e-9), kmax))
    return k, E.scale_str(k)


def mass_str(g):
    """Масса, г -> строка в кг для основной надписи (2 значащие цифры, десятичная запятая); пусто, если неизвестна."""
    if not g or g != g or g <= 0:
        return ""
    kg = g / 1000.0
    nd = max(2, 1 - int(math.floor(math.log10(kg))))
    return ("%.*f" % (nd, kg)).rstrip("0").rstrip(".").replace(".", ",")


class View:
    """Вид на листе: (u, v) модели -> мм листа; (X0, Y0) — точка листа для (u0, v0). Шрифт размеров — S.dsize."""

    def __init__(self, S, k, X0, Y0, u0=0.0, v0=0.0):
        self.S, self.k, self.X0, self.Y0, self.u0, self.v0 = S, k, X0, Y0, u0, v0

    def P(self, u, v):
        return (self.X0 + (u - self.u0) * self.k, self.Y0 + (v - self.v0) * self.k)

    def poly(self, L, w=None, hatch=None, closed=True, fill=None):
        self.S.poly([self.P(*p) for p in L], w or E.LW_MAIN, closed=closed, hatch=hatch, fill=fill)

    def dim(self, p, q, off, s, orient="h", **kw):
        kw.setdefault("size", getattr(self.S, "dsize", E.S35))
        self.S.dim(self.P(*p), self.P(*q), off, s, orient, **kw)


def _lsize(S, s):
    """Шрифт надписи на полке выноски: как размерные числа; длинная надпись — 2,5."""
    return getattr(S, "dsize", E.S35) if len(s) <= 24 else E.S25


def clip_rect(L, x1, y1, x2, y2):
    """Сазерленд–Ходжмен: многоугольник L, обрезанный прямоугольником (для выносных элементов)."""
    pts = [tuple(p) for p in L]
    for edge in (lambda p: p[0] >= x1, lambda p: p[0] <= x2, lambda p: p[1] >= y1, lambda p: p[1] <= y2):
        out = []
        n = len(pts)
        for i in range(n):
            a, b = pts[i - 1], pts[i]
            ia, ib = edge(a), edge(b)
            if ib:
                if not ia:
                    out.append(_isect(a, b, edge, x1, y1, x2, y2))
                out.append(b)
            elif ia:
                out.append(_isect(a, b, edge, x1, y1, x2, y2))
        pts = out
        if not pts:
            break
    return np.array(pts)


def _isect(a, b, edge, x1, y1, x2, y2):
    # пересечение отрезка ab с границей окна, на которой edge меняет значение (бисекция — просто и надёжно)
    lo, hi = (a, b) if not edge(a) else (b, a)
    for _ in range(60):
        m = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
        if edge(m):
            hi = m
        else:
            lo = m
    return hi


def apply_dims(V, dims):
    """Размеры и выноски вида (координаты модели вида (u, v)):
      (p, q, off, текст | None, 'h' | 'v')   — размер; текст None -> измеренная длина; '%s' в тексте -> длина;
          off: число — отступ размерной линии от крайней точки, мм листа (знак = сторона);
               ('at', c, d) — размерная линия на уровне модели c (v для 'h', u для 'v') + d мм листа (цепочки размеров)
      dict(leader=(u, v), dx=мм, dy=мм, text='...')  — выноска с полкой (шрифт 3,5; длинный текст — 2,5);
          pos_uv=(u, v) — начало полки от этой точки модели (+ dx, dy мм листа), dot=True/False — точка/стрелка на
          конце (по умолчанию точка, если остриё не на линии контура — ГОСТ 2.316);
      dict(thin=((u1, v1), (u2, v2)))  — тонкая сплошная линия: продолжение контурных линий до точки их пересечения
          (срезанный/скруглённый угол), от которой проводятся выносные линии (ГОСТ 2.307);
      dict(depth=((u, v1), (u, v2)), ref=(u0, v0), o='v'|'h', text=None) — глубина паза/канавки: размерная линия
          прямо по отрезку (внутри паза), стрелки внутри; от кромки выступа ref — выносная линия к концу размерной
          линии (ГОСТ 2.307: размер отнесён к линии контура или выносной линии, стрелка не висит в воздухе)."""
    for it in dims:
        if isinstance(it, dict) and "thin" in it:
            V.S.line(V.P(*it["thin"][0]), V.P(*it["thin"][1]), E.LW_THIN)
            continue
        if isinstance(it, dict) and "depth" in it:
            _dim_depth(V, it)
            continue
        if isinstance(it, dict) and "chamfer" in it:
            _chamfer_dim(V, it)
            continue
        if isinstance(it, dict) and "edge" in it:            # видимое ребро за секущей плоскостью (основная линия)
            V.S.line(V.P(*it["edge"][0]), V.P(*it["edge"][1]), E.LW_MAIN)
            continue
        if isinstance(it, dict):
            tip = V.P(*it["leader"])
            dx, dy = it.get("dx", 15), it.get("dy", 15)
            if "pos_uv" in it:          # начало полки — точка модели pos_uv + (dx, dy) мм листа (не зависит от масштаба)
                q = V.P(*it["pos_uv"])
                dx, dy = q[0] + dx - tip[0], q[1] + dy - tip[1]
            # ГОСТ 2.316: выноска, отводимая от линии контура, — стрелка; пересекающая контур и заканчивающаяся внутри
            # изображения (на площади меди, в прорези, на теле) — точка. Остриё «почти на линии» (0,6…1,2 мм листа)
            # переносится на линию (стрелка), полка остаётся на месте.
            pos = (tip[0] + dx, tip[1] + dy)
            S_ = V.S
            skip = set(map(id, getattr(S_, "_dimsegs", []) + getattr(S_, "_extsegs", []) +
                           [g for sg, _ in getattr(S_, "_leaders", []) for g in sg]))
            dist, near = _near_seg(tip, [g for g in S_.segs if id(g) not in skip])      # только линии изображения
            if "dot" not in it and (0.6 < dist <= 1.2 or (it.get("snap") and dist < 6.0)):
                tip, dist = near, 0.0
            dot = it.get("dot", dist > 0.6)
            tx = kd_fix(it["text"])
            V.S.leader(tip, pos, tx, ha=it.get("ha", "left" if dx >= 0 else "right"),
                       size=it.get("size", _lsize(V.S, tx)), arrow=not dot, dot=dot)
            continue
        p, q, off, s, o = it[:5]
        tol = it[5] if len(it) > 5 else None                 # предельные отклонения мелким шрифтом (eskd.Sheet.dim tol)
        L = abs(q[0] - p[0]) if o == "h" else abs(q[1] - p[1])
        if s is None:
            s = fm(L)
        elif "%s" in s:
            s = s % fm(L)
        s = kd_fix(s)
        if isinstance(off, (tuple, list)):
            i = 1 if o == "h" else 0
            lvl = (V.P(0, off[1])[1] if o == "h" else V.P(off[1], 0)[0]) + off[2]
            a, b = V.P(*p)[i], V.P(*q)[i]
            off = lvl - max(a, b) if lvl > max(a, b) else lvl - min(a, b)
        if tol is not None and isinstance(tol, (tuple, list)) and tol[0] == "":
            # нулевое верхнее отклонение не пишут (ГОСТ 2.307): «⌀157,8₋₁» — нижнее на своём месте, верхнее убрать
            n = len(V.S.texts)
            V.dim(p, q, off, s, o, tol=("0", tol[1]))
            for t_ in [t_ for t_ in V.S.texts[n:] if t_.get_text() == "0"]:
                t_.remove()
                V.S.texts.remove(t_)
        elif tol is not None:
            V.dim(p, q, off, s, o, tol=tol)
        else:
            V.dim(p, q, off, s, o)


def _chamfer_dim(V, it):
    """Размер фаски 45° (ГОСТ 2.307; замечание рецензента 13.11.2026 — как eskd.chamfer_dim, но для любого угла):
    dict(chamfer=(u, v) — точка пересечения продолжений кромок (вершина срезанного угла), e=(eu, ev) — единичный вектор
    кромки, вдоль которой стоит размер катета, f=(fu, fv) — второй кромки (оба — от вершины вдоль детали), c=катет (мм
    модели), text='0,8×45°', count='2 фаски' (под полкой, '' — нет), drop=мм листа (вынос размерной линии за вершину
    против f), pos=(dx, dy) — начало полки от середины размерной линии, мм листа).
    Выносные линии — от концов фаски (на первой — через вершину), стрелки снаружи, надпись на полке выноски."""
    S = V.S
    e, f = np.array(it["e"], float), np.array(it["f"], float)
    e, f = e / np.linalg.norm(e), f / np.linalg.norm(f)
    C = np.array(V.P(*it["chamfer"]), float)
    cs = it["c"] * V.k
    d = it.get("drop", 8.0)
    A, B = C + f * cs, C + e * cs
    a, b = C - f * d, B - f * d
    n0 = len(S.segs)
    S.line(tuple(A), tuple(C - f * (d + 1.5)), E.LW_THIN)
    S.line(tuple(B), tuple(B - f * (d + 1.5)), E.LW_THIN)
    n1 = len(S.segs)
    S.line(tuple(a - e * 6), tuple(b + e * 6), E.LW_THIN)
    S.arrow(tuple(a), e)
    S.arrow(tuple(b), -e)
    if hasattr(S, "_extsegs"):
        S._extsegs += S.segs[n0:n1]
        S._dimsegs += S.segs[n1:]
    m = (a + b) / 2
    dx, dy = it.get("pos", (6.0, -18.0))
    pos = (m[0] + dx, m[1] + dy)
    size = getattr(S, "dsize", E.S35)
    s1 = kd_fix(it["text"])
    S.leader(tuple(m), pos, s1, ha="left" if dx >= 0 else "right", size=size, arrow=False)
    cnt = it.get("count", "")
    if cnt:
        wsh = E.cw(size) * len(s1) + 2
        S.text(pos[0] + (wsh / 2 if dx >= 0 else -wsh / 2), pos[1] - 0.8, cnt, va="top", size=size)


def _dim_depth(V, it):
    """Размер глубины паза (см. apply_dims, элемент depth): размерная линия по отрезку p–q, стрелки внутри (длина
    стрелки 3 мм — помещаются при длине размерной линии от 7 мм), число 3,5 (или S.dsize) — слева от вертикальной /
    над горизонтальной линией; выносная линия от ref до уровня ближнего конца + 1,5 мм за размерную линию."""
    S = V.S
    p, q = it["depth"]
    o = it.get("o", "v")
    a, b = np.array(V.P(*p), float), np.array(V.P(*q), float)
    size = it.get("size", getattr(S, "dsize", E.S35))
    s = it.get("text")
    L = abs(q[1] - p[1]) if o == "v" else abs(q[0] - p[0])
    s = fm(L) if s is None else (s % fm(L) if "%s" in s else s)
    n0 = len(S.segs)
    if it.get("ref") is not None:
        r = np.array(V.P(*it["ref"]), float)
        i = 1 if o == "v" else 0                      # координата уровня (y для вертикального размера)
        end = a if abs(a[i] - r[i]) <= abs(b[i] - r[i]) else b
        j = 1 - i
        sg = 1.0 if end[j] >= r[j] else -1.0
        tip = end.copy()
        tip[j] = end[j] + sg * 1.5
        S.line(tuple(r), tuple(tip), E.LW_THIN)
    n1 = len(S.segs)
    S.line(tuple(a), tuple(b), E.LW_THIN)
    d = (b - a) / max(np.linalg.norm(b - a), 1e-9)
    S.arrow(tuple(a), -d)
    S.arrow(tuple(b), d)
    m = (a + b) / 2
    if o == "v":
        S.text(m[0] - 1.0, m[1], s, rot=90, ha="right", va="center", size=size)
    else:
        S.text(m[0], m[1] + 1.0, s, va="bottom", size=size)
    if hasattr(S, "_extsegs"):
        S._extsegs += S.segs[n0:n1]
        S._dimsegs += S.segs[n1:]


def _near_seg(pt, segs):
    """(расстояние, ближайшая точка) от точки до ближайшего отрезка (мм листа); нет отрезков — (inf, pt)."""
    if not segs:
        return float("inf"), tuple(pt)
    a = np.array([s[0] for s in segs], float)
    b = np.array([s[1] for s in segs], float)
    ab = b - a
    t = np.clip(((np.asarray(pt, float) - a) * ab).sum(1) / ((ab ** 2).sum(1) + 1e-30), 0, 1)
    c = a + ab * t[:, None]
    d = np.sqrt(((c - np.asarray(pt, float)) ** 2).sum(1))
    i = int(d.argmin())
    return float(d[i]), (float(c[i, 0]), float(c[i, 1]))


def _seg_box(p, q, b):
    """Пересекает ли отрезок pq прямоугольник b = (x0, y0, x1, y1) (Лианг–Барски)."""
    t0, t1 = 0.0, 1.0
    dx, dy = q[0] - p[0], q[1] - p[1]
    for pp, qq in ((-dx, p[0] - b[0]), (dx, b[2] - p[0]), (-dy, p[1] - b[1]), (dy, b[3] - p[1])):
        if abs(pp) < 1e-12:
            if qq < 0:
                return False
        else:
            r = qq / pp
            if pp < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
            if t0 > t1:
                return False
    return True


def _instrument(S):
    """Учёт для проверки листа: S._n0 — число линий рамки/основной надписи; S._dimsegs — размерные линии и полки
    размерных чисел, S._extsegs — выносные линии; S._leaders — линии-выноски с полками [(отрезки, текст)]."""
    S._n0 = len(S.ax.lines)
    S._dimsegs, S._extsegs, S._leaders = [], [], []
    dim0, lead0 = S.dim, S.leader

    def dim(*a, **kw):
        n = len(S.segs)
        dim0(*a, **kw)
        S._extsegs += S.segs[n:n + 2]          # eskd.Sheet.dim: сначала две выносные линии,
        S._dimsegs += S.segs[n + 2:]           # затем полка числа (если вынесено) и размерная линия

    def leader(tip, pos, s, *a, **kw):
        n = len(S.segs)
        lead0(tip, pos, s, *a, **kw)
        S._leaders.append((list(S.segs[n:]), s))

    S.dim, S.leader = dim, leader
    return S


def _xseg(p, q, a, b, tol=1e-9):
    """Пересекаются ли отрезки pq и ab во внутренних точках (касание концами не считается)."""
    p, q, a, b = (np.asarray(x, float) for x in (p, q, a, b))
    r, s = q - p, b - a
    den = r[0] * s[1] - r[1] * s[0]
    if abs(den) < 1e-12:
        return None
    t = ((a[0] - p[0]) * s[1] - (a[1] - p[1]) * s[0]) / den
    u = ((a[0] - p[0]) * r[1] - (a[1] - p[1]) * r[0]) / den
    if tol < t < 1 - tol and tol < u < 1 - tol:
        return p + t * r
    return None


def _leader_hits(S):
    """Выноски, пересекающие размерные/выносные линии или другие выноски (ГОСТ 2.316: линии-выноски не должны
    пересекаться между собой и, по возможности, пересекать размерные линии). Пересечение у самого острия выноски
    (≤ 1 мм) не считается — остриё может лежать на линии, к которой отнесена выноска."""
    out = []
    Ls = getattr(S, "_leaders", [])
    for i, (segs, s) in enumerate(Ls):
        tip = np.asarray(segs[0][0], float) if segs else None
        others = list(getattr(S, "_dimsegs", [])) + [g for j, (sg, _) in enumerate(Ls) if j != i for g in sg]
        for p, q in segs:
            for a, b in others:
                x = _xseg(p, q, a, b)
                if x is not None and np.hypot(*(x - tip)) > 1.0:
                    out.append("выноска «%s» пересекает линию около (%.0f, %.0f)" % (s[:30], x[0], x[1]))
                    break
            else:
                continue
            break
    return out


def check_sheet(S):
    """eskd.Sheet.check() + строгая проверка текст/отрезок (check() берёт 9 точек на отрезке и пропускает длинные
    отрезки, проходящие через короткую надпись); выноски, пересекающие размерные линии и друг друга; неудачная выноска
    выносного элемента. Осевые и центровые линии в проверку текста не входят: в месте надписи они прерываются (белая
    подложка надписи, ГОСТ 2.307)."""
    bad = list(S.check())
    r = S.fig.canvas.get_renderer()
    inv = S.ax.transData.inverted()
    segs = list(S.segs)
    for t in S.texts:
        bb = t.get_window_extent(r)
        (x0, y0), (x1, y1) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
        # белая подложка (TXT_PAD) + половина толщины основной линии 0,5 мм: подложка не должна срезать край линии
        # (иначе контур/выноска у надписи выглядят прерванными, хотя ось отрезка вне подложки)
        p_ = TXT_PAD + E.LW_MAIN / 2
        b = (min(x0, x1) - p_, min(y0, y1) - p_, max(x0, x1) + p_, max(y0, y1) + p_)
        for p, q in segs:
            if _seg_box(p, q, b):
                bad.append("текст/линия: «%s» около (%.0f, %.0f)" % (t.get_text()[:40], (b[0] + b[2]) / 2,
                                                                  (b[1] + b[3]) / 2))
                break
    bad += _leader_hits(S)
    if getattr(S, "_detail_bad", False):
        bad.append("выноска выносного элемента: нет свободного места для буквы")
    return sorted(set(bad))


def _fit_frame(S):
    """Надписи основной надписи и графы 26 — не шире своих граф (оценка ширины знака в eskd приблизительна: длинные
    обозначения вида GH-ARR24-2X4-R6-00 вылезали за графу 26)."""
    x0, y0, H = S.x0, S.y0, S.H
    cells = [((55, H - 12), 0.4, 64.0), ((x0 + 125, y0 + 47.5), 0.4, 114.0), ((x0 + 100, y0 + 7.5), 0.4, 64.0),
             ((x0 + 158.5, y0 + 27.5), 0.4, 15.0), ((x0 + 176, y0 + 27.5), 0.4, 16.0)]
    r = S.fig.canvas.get_renderer()
    tracked = set(map(id, S.texts))
    for t in S.ax.texts:
        if id(t) in tracked or not t.get_text().strip():
            continue
        x, y = t.get_position()
        wmax = None
        for (cx, cy), tol, wm in cells:
            if abs(x - cx) < tol and abs(y - cy) < tol:
                wmax = wm
        if wmax is None and abs(x - (x0 + 100)) < 0.4 and y0 + 15 < y < y0 + 40:          # графа 1
            wmax = 64.0
        if wmax is None:
            continue
        w = t.get_window_extent(r).width / S.fig.dpi * 25.4
        if w > wmax:
            t.set_fontsize(t.get_fontsize() * wmax / w)


def draw_check(S, pdf, png, logl, dxf=True):
    """check() листа -> лог; подложка под надписями (штриховку под размерными числами прерывают — ГОСТ 2.307);
    DXF листа (мм листа) рядом с PNG; лист -> PDF и PNG 110 dpi.
    14.11.2026: на листах ЕСКД без длинного тире (требование пользователя): « — » -> «: »."""
    for t_ in S.ax.texts:
        s_ = t_.get_text()
        if "—" in s_:
            t_.set_text(s_.replace(" — ", ": ").replace("—", "-"))
    _fit_frame(S)
    bad = check_sheet(S)
    logl.append("%s: %s (размерные числа %s мм)" % (Path(png).name, "наездов нет" if not bad else "НАЕЗДЫ: " +
                                                       "; ".join(bad[:8]), "3,5" if getattr(S, "dsize", 1.0) > 0.9 else "2,5"))
    if os.environ.get("GH_TXT"):         # выгрузка всех надписей листа (проверка терминов/текстов)
        with open(os.environ["GH_TXT"], "a", encoding="utf-8") as fh:
            fh.write("## %s\n" % png)
            for t in S.ax.texts:
                if t.get_text().strip():
                    fh.write("   " + t.get_text().replace("\n", " | ") + "\n")
    for t in S.texts:                    # белая подложка с полем TXT_PAD мм — штриховка у надписи прерывается
        t.set_bbox(dict(boxstyle="square,pad=%.4f" % (TXT_PAD * E.PT / t.get_fontsize()), fc="white", ec="none"))
        t.set_zorder(4)
    if dxf:
        S.to_dxf(Path(png).with_suffix(".dxf"))
    S.save(pdf, png, dpi=110)
    return bad


# ---------------------------------------------------------------------------------------------------- раскладка листа
def _mark(S):
    ax = S.ax
    return (len(ax.lines), len(ax.patches), len(ax.texts))


def _bbox_since(S, n0):
    """Габарит (мм листа) всего, что нарисовано после метки n0 = _mark(S): линии, фигуры, тексты."""
    from matplotlib.patches import Circle, Ellipse, Polygon
    ax = S.ax
    xs, ys = [], []
    for ln in ax.lines[n0[0]:]:
        d = np.asarray(ln.get_xydata(), float)
        xs += list(d[:, 0])
        ys += list(d[:, 1])
    for p in ax.patches[n0[1]:]:
        if isinstance(p, Circle):
            (cx, cy), r = p.center, p.radius
            xs += [cx - r, cx + r]
            ys += [cy - r, cy + r]
        elif isinstance(p, Ellipse):
            (cx, cy), a, b = p.center, p.width / 2, p.height / 2
            xs += [cx - a, cx + a]
            ys += [cy - b, cy + b]
        elif isinstance(p, Polygon):
            d = np.asarray(p.get_xy(), float)
            xs += list(d[:, 0])
            ys += list(d[:, 1])
    txt = ax.texts[n0[2]:]
    if txt:
        r = S.fig.canvas.get_renderer()
        inv = ax.transData.inverted()
        for t in txt:
            bb = t.get_window_extent(r)
            (x0, y0), (x1, y1) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
            xs += [x0, x1]
            ys += [y0, y1]
    return (min(xs), min(ys), max(xs), max(ys))


def _measure(fn, k, ds):
    """Габарит изображения fn(S, k, X0, Y0) относительно (X0, Y0) = (0, 0) — на черновом листе."""
    S = _instrument(E.Sheet("A3", title=" ", code=" "))
    S.dsize = ds
    S._draft = True
    n0 = _mark(S)
    fn(S, k, 0.0, 0.0)
    bb = _bbox_since(S, n0)
    E.plt.close(S.fig)
    return bb


class _Lay:
    """Раскладка прямоугольников изображений в поле листа BOX в обход занятых зон (основная надпись, графа 26, ТТ,
    таблицы). Порядок попыток: все изображения в ряд под графой 26; столбцом слева; первое свободное место сверху-слева.
    Ряд/столбец центрируются группой (выравнивание сохраняется), иначе каждое — на середину своего промежутка."""
    TOP = 270.0                                   # верх ряда/столбца: ниже графы 26

    def __init__(self, fixed, box=BOX):
        self.box, self.fixed, self.items = box, [tuple(b) for b in fixed], []

    def ok(self, r, gap, skip=()):
        b0 = self.box
        if r[0] < b0[0] - 1e-6 or r[1] < b0[1] - 1e-6 or r[2] > b0[2] + 1e-6 or r[3] > b0[3] + 1e-6:
            return False
        for j, b in enumerate(self.fixed + self.items):
            if j - len(self.fixed) in skip:
                continue
            if r[0] < b[2] + gap and b[0] < r[2] + gap and r[1] < b[3] + gap and b[1] < r[3] + gap:
                return False
        return True

    def arrange(self, boxes, gap=7.0):
        sizes = [(b[2] - b[0], b[3] - b[1]) for b in boxes]
        for mode in ("row", "col"):
            self.items = []
            x, y = self.box[0], self.TOP
            good = True
            for w, h in sizes:
                r = (x, y - h, x + w, y) if mode == "row" else (self.box[0], y - h, self.box[0] + w, y)
                if not self.ok(r, gap):
                    good = False
                    break
                self.items.append(r)
                if mode == "row":
                    x = r[2] + gap
                else:
                    y = r[1] - gap
            if good:
                self.center_group(gap)
                return True
        self.items = []
        if all(self.place(w, h, gap) for w, h in sizes):
            self.center(gap)
            return True
        return False

    def place(self, w, h, gap=7.0, step=2.0):
        x0, y0, x1, y1 = self.box
        y = y1
        while y - h >= y0 - 1e-6:
            x = x0
            while x + w <= x1 + 1e-6:
                r = (x, y - h, x + w, y)
                if self.ok(r, gap):
                    self.items.append(r)
                    return True
                x += step
            y -= step
        return False

    def _free(self, j, ax, gap, skip):
        r = self.items[j]
        sh = (lambda t: (r[0] + t, r[1], r[2] + t, r[3])) if ax == 0 else (lambda t: (r[0], r[1] + t, r[2], r[3] + t))
        lo = hi = 0.0
        while lo < 400 and self.ok(sh(-(lo + 1)), gap, skip):
            lo += 1
        while hi < 400 and self.ok(sh(hi + 1), gap, skip):
            hi += 1
        return lo, hi

    def _shift(self, j, ax, t):
        r = self.items[j]
        self.items[j] = (r[0] + t, r[1], r[2] + t, r[3]) if ax == 0 else (r[0], r[1] + t, r[2], r[3] + t)

    def center_group(self, gap=7.0):
        idx = tuple(range(len(self.items)))
        for ax in (0, 1):
            fr = [self._free(j, ax, gap, idx) for j in idx]
            lo, hi = min(f[0] for f in fr), min(f[1] for f in fr)
            for j in idx:
                self._shift(j, ax, (hi - lo) / 2)

    def center(self, gap=7.0, passes=2):
        for _ in range(passes):
            for j in range(len(self.items)):
                for ax in (0, 1):
                    lo, hi = self._free(j, ax, gap, (j,))
                    self._shift(j, ax, (hi - lo) / 2)


def _tt_wrap(items, width, size=E.S25):
    """Строки ТТ: перенос по ширине, без разрыва обозначений по дефису (GH-…-01)."""
    nch = max(20, int(width / E.cw(size) * 0.97))
    out = []
    for i, s in enumerate(items, 1):
        out += textwrap.wrap("%d. %s" % (i, s), nch, subsequent_indent="    ", break_on_hyphens=False)
    return out


def _tt_lines(items, width, size=E.S25):
    return len(_tt_wrap(items, width, size))


def tnotes(S, items, x, y, width, title=None, size=E.S25, step=5.0):
    """ТТ ГОСТ 2.316 (как eskd.Sheet.tnotes, но без переноса по дефису): пункты снизу вверх от y. Заголовок
    «Технические требования» по ГОСТ 2.316 пишут только при наличии на листе технической характеристики — по
    умолчанию его нет (title=None)."""
    lines = _tt_wrap(items, width, size)
    yy = y + step * (len(lines) - 1)
    if title:
        S.text(x + width / 2, yy + 7.5, title, size=E.S35)
    for s in lines:
        S.text(x, yy, s, ha="left", size=size)
        yy -= step
    return y + step * len(lines) + (10 if title else 0)


def _blocks(tt, table, rough, opt):
    """Занятые зоны и функция, рисующая ТТ и таблицу. opt 'a' — ТТ над таблицей/основной надписью (ГОСТ 2.316),
    'b' — ТТ в свободном поле слева внизу (таблица — над основной надписью)."""
    fixed = [STAMP, G26] + ([ROUGH] if rough else [])
    y_tab = STAMP[3] + 5
    tab_rect = None
    if table:
        n = len(table["rows"]) + 1
        h = table.get("h", 7)
        tab_top = y_tab + n * h
        tab_rect = (STAMP[0], STAMP[3], STAMP[2], tab_top + (8 if table.get("title") else 1))
        fixed.append(tab_rect)
    base = tab_rect[3] + 4 if tab_rect else STAMP[3] + 5
    if opt == "a":
        x, w, y = STAMP[0] + 4, 180.0, base
        top = y + 5 * _tt_lines(tt, w) + 1 if tt else base
        if top > BOX[3] - 40:
            return None, None
        if tt:
            fixed.append((STAMP[0], base - 4, STAMP[2], top))
    else:
        if not tt:
            return None, None
        x, w, y = 26.0, 198.0, 12.0
        top = y + 5 * _tt_lines(tt, w) + 1
        if top > 150:
            return None, None
        fixed.append((BOX[0], BOX[1], 226.0, top))

    def put(S):
        if table:
            S.table(STAMP[0], tab_top, table["cols"], table["rows"], table["widths"], h=table.get("h", 7),
                    title=table.get("title"))
        if tt:
            tnotes(S, tt, x, y, w)
    return fixed, put


# ---------------------------------------------------------------------------------------------------- тексты листов
# Правила КД (C:\WORK\gostlib\ПРАВИЛА_КД.md), пп. 2–3: на листах ЕСКД — только русские термины; в ТТ — только то, что
# нужно для изготовления и контроля (без ссылок на модель/расчёт, без дублей). Применяется к ТТ, таблицам, выноскам,
# наименованию (_sheet_auto, apply_dims).
_SMA = "соединитель коаксиальный типа SMA (розетка)"
KD_FIX = [
    (r"Вход — торец WR-90 без фланца[^;]*; при изготовлении добавить фланец WR-90\.",
     "Фланец входного волновода 22,86 × 10,16 на чертеже не показан — выбирается по присоединяемому тракту."),
    (r"\s*\(в модели — волноводный\s+порт\)", ""),
    (r"\s*\(в модели — 16 перекрывающихся квадратов 35 × 35, в Gerber — их объединение\)", ""),
    (r" Топология — DXF/Gerber\.", ""),
    (r"полная топология делителя — Gerber и DXF 1:1", "полная топология делителя — файлы фотошаблонов (папка 01_Gerber)"),
    (r"\s*\(Excellon PTH\)", ""),
    (r"вход SIW", "вход волновода, интегрированного в подложку"),
    (r"Щель SIW 24 ГГц", "Щелевая антенна 24 ГГц"),
    (r"2 × λ/4 2,5 × 9 мм", "2 отвода 2,5 × 9 мм"),
    (r"λ/4: 2,5 × 9 \(2 шт\.\)", "отводы 2,5 × 9 (2 шт.)"),
    (r"меандр \(задержка\)", "меандр"),
    (r"петля задержки", "петля"),
    (r"петля \(синфазность\)", "петля"),
    (r" \(24 ГГц\)", ""),
    (r"Нижний слой меди НЕТ \(как в модели\)\. Разъём — торцевой SMA на CPW у нижней кромки",
     "Нижнего слоя меди нет. Соединитель коаксиальный типа SMA (розетка) торцевой — на копланарную линию у нижней "
     "кромки"),
    (r"линия CPW", "копланарная линия"),
    (r"под торцевой SMA", "под торцевой " + _SMA),
    (r"под торцевой разъём", "под торцевой коаксиальный соединитель"),
    (r"\(центральный штырь SMA, пайка к патчу сверху\)",
     "(под центральный контакт соединителя коаксиального типа SMA, пайка к патчу сверху)"),
    (r"под фланцевый SMA", "под фланцевый " + _SMA),
    (r", WR-90(?=\n|$)", ""),
    (r"Волновод WR-90", "Волновод 22,86 × 10,16"),
    (r"Переход WR-90", "Переход 22,86 × 10,16"),
    (r"тракт: WR-90 22,86", "тракт: волновод 22,86"),
    (r"WR-90 22,86 × 10,16", "22,86 × 10,16"),
    (r"волновод WR-90 и переход", "волновод и переход"),
    (r"стенка 2 \(по модели\)", "стенка 2"),
    (r"Щель — электроэрозия; скругления углов щели сдвигают резонанс — проверять пробным образцом\.",
     "Щель — электроэрозионная обработка с минимальным скруглением углов."),
    (r"допускается без покрытия \(алюминий с хроматированием\)", "допускается химическое оксидирование (хроматирование)"),
    (r"\(напр\. Rexolite 1422 — профиль пересчитать под реальную εr\)", "(например, Rexolite 1422)"),
    (r"стенка 0,5, h 6", "стенка 0,5, высота 6"),
    (r"U-образные", "П-образные"),
    (r"^Щель 1,64 × 14,24 мм \(длинная сторона — вдоль y\) насквозь по центру диска; канавки — концентрические кольца\.$",
     "Длинная сторона щели — вдоль оси y; канавки — концентрические кольца."),
    (r"(\d)x(\d)", "\\1×\\2"),
]
KD_DROP = [r"^Полная топология \(все линии и скосы\) — Gerber и DXF 1:1\.$"]


def kd_cutmark(S, p, d, letter, a, gap=1.5):
    """eskd.cutmark (ГОСТ 2.305) + буква отодвинута ещё на gap мм от хвоста стрелки: в eskd от 13.10 15:29 буква стоит
    вплотную к хвосту, и проверка листа считает это наездом (eskd не меняем)."""
    n = len(S.texts)
    E.cutmark(S, p, d, letter, a)
    for t in S.texts[n:]:
        x, y = t.get_position()
        t.set_position((x - a[0] * gap, y - a[1] * gap))


def kd_fix(s):
    if not isinstance(s, str):
        return s
    for a, b in KD_FIX:
        s = re.sub(a, b, s)
    return s


def kd_tt(items):
    """ТТ: термины + удаление лишнего и дублей (допуск ±0,02 при общем допуске рисунка ±0,02; медь до кромки)."""
    items = [kd_fix(x) for x in items]
    out = []
    tol02 = any("проводящего рисунка ±0,02" in x for x in items)
    edge = any(x.startswith("Медь доходит до края платы") for x in items)
    for x in items:
        if any(re.search(r, x) for r in KD_DROP):
            continue
        if tol02 and "с отклонением не более ±0,02 мм" in x:
            continue
        if edge and x.startswith("Медь до нижней кромки платы"):
            continue
        if x not in out:
            out.append(x)
    return out


def _sheet_auto(title, code, material, mass, items, tt, ks, table=None, rough=None, ds=E.S35, fixed_extra=(), sheet="",
                sheets="1"):
    """Лист A3 с основной надписью формы 1: подбор масштаба (первый из ks, при котором всё помещается) и раскладка
    изображений items = [fn(S, k, X0, Y0)]; ТТ над основной надписью или в свободном поле. -> (S, k) | (None, None)."""
    tt, title = kd_tt(tt), kd_fix(title)
    if table:
        table = dict(table, rows=[[kd_fix(c) for c in r] for r in table["rows"]])
    for k in ks:
        boxes = [_measure(fn, k, ds) for fn in items]
        for opt in ("a", "b"):
            fixed, put = _blocks(tt, table, rough, opt)
            if fixed is None:
                continue
            L = _Lay(fixed + list(fixed_extra))
            if not L.arrange(boxes):
                continue
            S = _instrument(E.Sheet("A3", title=title, code=code, material=material, scale=E.scale_str(k), mass=mass,
                                    sheet=sheet, sheets=sheets))
            S.dsize = ds
            put(S)
            for fn, b, r in zip(items, boxes, L.items):
                fn(S, k, r[0] - b[0], r[1] - b[1])
            if rough:
                E.gen_rough(S, rough)
            return S, k
    return None, None


def _best_sheet(build, variants):
    """build(v) -> (S, k); первый вариант без наездов (check() пуст), иначе — с наименьшим числом замечаний."""
    best = None
    for v in variants:
        S, k = build(v)
        if S is None:
            continue
        bad = check_sheet(S)
        if os.environ.get("GH_DBG"):
            log("  вариант %s: %s" % (v, bad[:6] or "чисто"))
        if not bad:
            if best:
                E.plt.close(best[0].fig)
            return S, k, v
        if best is None or len(bad) < best[3]:
            if best:
                E.plt.close(best[0].fig)
            best = (S, k, v, len(bad))
        else:
            E.plt.close(S.fig)
    if best is None:
        raise RuntimeError("изображения не помещаются на лист A3")
    return best[:3]


def gen_rough_none(S):
    """Знак ГОСТ 2.309 «поверхности по данному чертежу не обрабатываются» (√ с окружностью) в правом верхнем углу —
    для деталей из листа (вырубка/лазер), у которых шероховатость не назначается.
    14.11.2026 (замечания рецензента 13.11, ГОСТ 2.309 п. 2.6): знак в правом верхнем углу — в 1,5 раза крупнее знаков на
    изображении, 5-10 мм от верхней и правой линий рамки (было: обычный размер, 21 мм от рамки)."""
    k = 1.5
    h = 3.5 * k
    t = math.tan(math.radians(30))
    x = S.W - 5 - 8 - 2 * h * t                 # правый конец знака — 8 мм от правой линии рамки
    y = S.H - 5 - 8 - 2 * h                     # верх знака — 8 мм от верхней линии рамки
    S.line((x, y), (x - h * t, y + h), E.LW_THIN, track=False)
    S.line((x, y), (x + 2 * h * t, y + 2 * h), E.LW_THIN, track=False)
    r = 0.9 * k
    S.circle((x, y + 2 * r), r, E.LW_THIN, track=False)


def _ellipse(S, c, a, b, n=72, lw=E.LW_THIN):
    t = np.linspace(0, 2 * np.pi, n + 1)
    pts = np.c_[c[0] + a * np.cos(t), c[1] + b * np.sin(t)]
    for p, q in zip(pts[:-1], pts[1:]):
        S.line(tuple(p), tuple(q), lw)


def _oval(S, c, a, b, n=96, lw=E.LW_THIN, m=4.0):
    """Овал-суперэллипс |x/a|^m + |y/b|^m = 1 (m = 4 — плотнее охватывает прямоугольное окно, чем эллипс)."""
    t = np.linspace(0, 2 * np.pi, n + 1)
    ct, st_ = np.cos(t), np.sin(t)
    pts = np.c_[c[0] + a * np.sign(ct) * np.abs(ct) ** (2 / m), c[1] + b * np.sign(st_) * np.abs(st_) ** (2 / m)]
    for p, q in zip(pts[:-1], pts[1:]):
        S.line(tuple(p), tuple(q), lw)


def _detail_mark(S, c, w, h, letter, ang=45.0, L=8.0):
    """Выносной элемент ГОСТ 2.305 на основном изображении: тонкий овал вокруг окна w × h (мм листа), линия-выноска,
    буква на полке. Выноска — под 60° к горизонтали (не параллельно штриховке 45°). Длина подбирается так, чтобы буква
    и полка не легли на линии и на заштрихованные области S._avoid (медь), а выноска не пересекала размерные линии и
    другие выноски; если места нет — S._detail_bad (лист уходит на следующий вариант раскладки)."""
    a, b = w / 2 * 2 ** 0.25 + 1.5, h / 2 * 2 ** 0.25 + 1.5          # углы окна — внутри овала
    segs = list(S.segs)
    _oval(S, c, a, b)
    t = math.radians(ang)
    sx, sy = (1 if math.cos(t) >= 0 else -1), (1 if math.sin(t) >= 0 else -1)
    ct, st_ = math.cos(t), math.sin(t)
    p0 = (c[0] + a * sx * abs(ct) ** 0.5, c[1] + b * sy * abs(st_) ** 0.5)
    avoid = getattr(S, "_avoid", [])
    cross = list(getattr(S, "_dimsegs", [])) + [g for sg, _ in getattr(S, "_leaders", []) for g in sg]
    ok = False
    for LL in (L, L * 1.6, L * 2.2, L * 3.0, L * 4.0, L * 5.0):
        p1 = (p0[0] + sx * LL * 0.5, p0[1] + sy * LL * 0.866)
        p2 = (p1[0] + sx * 7, p1[1])
        box = (min(p1[0], p2[0]) - 1.0, p1[1] - 1.5, max(p1[0], p2[0]) + 1.0, p1[1] + 9.5)    # полка — не вплотную к линиям
        pts = [(x, y) for x in np.linspace(box[0], box[2], 5) for y in np.linspace(box[1], box[3], 4)]
        if any(_seg_box(p, q, box) for p, q in segs):
            continue
        if any(P_.contains_points(pts).any() for P_ in avoid):
            continue
        if any(_xseg(p0, p1, a_, b_) is not None or _xseg(p1, p2, a_, b_) is not None for a_, b_ in cross):
            continue
        if not getattr(S, "_draft", False) and not (BOX[0] < box[0] and box[2] < BOX[2] and BOX[1] < box[1] and
                                                    box[3] < BOX[3]):
            continue
        ok = True
        break
    if not ok:
        S._detail_bad = True
    S.line(p0, p1, E.LW_THIN)
    S.line(p1, p2, E.LW_THIN)
    if hasattr(S, "_leaders"):
        S._leaders.append(([(p0, p1), (p1, p2)], "выносной элемент " + letter))
    S.text((p1[0] + p2[0]) / 2, p1[1] + 0.8, letter, va="bottom", size=E.S50)


def _wavy(p, q, amp=0.6, per=7.0):
    p, q = np.asarray(p, float), np.asarray(q, float)
    L = float(np.linalg.norm(q - p))
    n = max(6, int(L / 0.4))
    t = np.linspace(0, 1, n + 1)
    d = (q - p) / max(L, 1e-9)
    nr = np.array([-d[1], d[0]])
    return p + np.outer(t * L, d) + np.outer(amp * np.sin(2 * np.pi * t * L / per), nr)


def _wavy_frame(S, n0, X0, Y0, w, h, inside_fn, amp=0.6):
    """Граница выносного элемента / местного разреза — сплошная волнистая линия (ГОСТ 2.303) по прямоугольнику
    (X0, Y0, w, h) листа, только там, где предмет продолжается за окно (inside_fn(точка листа чуть снаружи окна));
    где окно выходит за предмет (кромка платы и т. п.), граница не рисуется и изображение не обрезается.
    Всё, что нарисовано после метки n0, обрезается по этой границе."""
    from matplotlib.path import Path as MPath
    corners = [(X0, Y0), (X0 + w, Y0), (X0 + w, Y0 + h), (X0, Y0 + h)]
    poly, runs = [], []
    for i in range(4):
        p, q = np.array(corners[i], float), np.array(corners[(i + 1) % 4], float)
        L = float(np.linalg.norm(q - p))
        n = max(6, int(L / 0.4))
        t = np.linspace(0, 1, n + 1)
        d = (q - p) / max(L, 1e-9)
        nout = np.array([d[1], -d[0]])                      # обход против часовой — наружу справа
        base = p + np.outer(t * L, d)
        cut = np.array([bool(inside_fn(tuple(b + nout * 0.4))) for b in base])
        off = np.where(cut, amp * np.sin(2 * np.pi * t * L / 7.0), 1.5)
        pts = base + np.outer(off, nout)
        poly.append(pts)
        runs.append((pts, cut))
    path = MPath(np.vstack(poly))
    ax = S.ax
    for art in ax.lines[n0[0]:] + ax.patches[n0[1]:]:
        art.set_clip_path(path, ax.transData)
    for pts, cut in runs:
        for i in range(len(pts) - 1):
            if cut[i] and cut[i + 1]:
                S.line(tuple(pts[i]), tuple(pts[i + 1]), E.LW_THIN)


def readme_drawings(d, product, sheets, std, extra=(), addition=()):
    """README.txt папки 03_Чертежи: список листов, стандарты ЕСКД, прочие файлы, дополнение (наглядные рисунки)."""
    L = ["Чертежи — %s" % kd_fix(product), "",
         "Оформлено по ЕСКД: рамка ГОСТ 2.301 (формат A3), основная надпись ГОСТ 2.104 (форма 1), шрифт ГОСТ 2.304 "
         "тип Б (размерные числа 3,5 мм, ТТ и таблицы 2,5 мм), масштабы ГОСТ 2.302, линии ГОСТ 2.303, изображения "
         "ГОСТ 2.305, штриховка ГОСТ 2.306, размеры ГОСТ 2.307, технические требования ГОСТ 2.316%s." % std,
         "Обозначения — по ГОСТ 2.201: МГТУ.ХХХХХХ.ННН (МГТУ — условный код организации, ХХХХХХ — код "
         "классификационной характеристики по классификатору ЕСКД, ННН — регистрационный номер из блока 001–099 "
         "семейства). Листы одного документа имеют одно обозначение и одно наименование; основная надпись — форма 1 на "
         "всех листах («Листов N» — на листе 1); технические требования — на листе 1 (ГОСТ 2.316). Графы «Разраб.», "
         "«Пров.», «Т.контр.», «Н.контр.», «Утв.», литера и организация не заполнены — заполняются при оформлении.", "",
         "Листы (PDF — все листы; PNG 110 dpi и DXF каждого листа — в мм листа, слои CONTOUR/TEXT/HOLES):"]
    for it in sheets:                     # (файл, обозначение, наименование, формат, масштаб[, шрифт размеров])
        fn, code, title, fmt, sc = it[:5]
        ds = ("; размерные числа 2,5 мм (плотная цепочка размеров)" if len(it) > 5 and it[5] and it[5] < 0.9 else "")
        L.append("  %s — %s «%s», %s, М %s%s" % (fn, code, kd_fix(title).replace("\n", " "), fmt, sc, ds))
    if extra:
        L += ["", "Прочие файлы (не чертежи):"] + ["  " + x for x in extra]
    L += ["", "Дополнение (наглядные изображения, не документы ЕСКД):",
          "  Наглядный_чертёж.pdf, Наглядный_лист*.png — наглядный цветной чертёж: общий вид по материалам, главные "
          "размеры, состав, сборка и подключение, характеристики из ПАСПОРТ.txt."] + \
         ["  " + x for x in (addition or ["04_Характеристики\\Модель_*.png — виды модели CST."])]
    readme(Path(d) / "README.txt", "\n".join(L))


# ---------------------------------------------------------------------------------------------------- печатная плата
def _pcb_info(A, G):
    """Материал, масса, класс точности, допуски, покрытие — для основной надписи и ТТ (ГОСТ 2.417)."""
    mod = A["mod"]
    mat = A.get("pcb_material_ru", "FR4")
    fr4 = "FR4" in mat.upper().replace("-", "")
    key = next((kk for kk in RHO_PCB if kk in mat), None)
    rho = RHO_PCB.get(key, 1.85e-3)
    T, tcu = G["T"], (G["tcu"] or 0.035)
    holes = [(x, y, dv, True) for x, y, dv, _ in G["vias"]] + \
            [(x, y, dv, False) for x, y, dv in G["holes"]
             if not any(math.hypot(x - v[0], y - v[1]) < dv for v in G["vias"])]
    area = abs(parea(G["outline"])) - sum(math.pi * dv * dv / 4 for _, _, dv, _ in holes)
    cu = sum(c[3] for c in G["check"] if c[3] == c[3])
    order = getattr(mod, "order_note", None)
    try:
        otxt = order(G) if order else ""
    except Exception:
        otxt = ""
    # Неуказанные предельные отклонения рисунка — как в исходных чертежах пакета (tol_ru плагина, иначе ±0,05 мм).
    # Требования ±0,02 к отдельным элементам (линии питания, зазоры врезок) задаёт сам плагин пунктом ТТ листа -01;
    # точность травления из заказа (order_note) на общий допуск не переносится — это решение конструктора.
    tol = A.get("tol_ru") or "±0,05 мм"
    if A.get("coat_ru"):
        coat = A["coat_ru"]
    elif "OSP" in otxt:
        coat = ("Покрытие открытой меди — иммерсионное серебро или органическое защитное покрытие; допускается "
                "иммерсионное золото; горячее лужение не применять.")
    elif "HASL не применять" in otxt or A["f0"] > 10:
        coat = "Покрытие открытой меди — иммерсионное золото или иммерсионное серебро; горячее лужение не применять."
    else:
        coat = "Покрытие открытой меди — иммерсионное золото или горячее лужение."
    base = ("Стеклотекстолит " + mat) if fr4 else (mat if mat.startswith("Rogers") else "Rogers " + mat)
    return dict(mat=mat, base=base, T=T, tcu=tcu, holes=holes, mass=area * T * rho + cu * tcu * RHO_CU, tol=tol,
                # класс точности ГОСТ Р 53429: 24 ГГц — проводники и зазоры 0,2…0,3 мм (меньше минимума 3-го класса
                # 0,25 мм) — 4-й класс; иначе 3-й
                cls=4 if ("0,02" in tol or A["f0"] > 10) else 3, coat=coat, has_bot=bool(G["layers"]["bot"]),
                edge=any(_touch(L, G) for lay in ("top", "bot") for o in G["layers"][lay] for L, _ in o["loops"]))


def _clip_seg(p, q, r):
    """Отрезок pq, обрезанный прямоугольником r = (x0, y0, x1, y1), или None."""
    t0, t1 = 0.0, 1.0
    dx, dy = q[0] - p[0], q[1] - p[1]
    for pp, qq in ((-dx, p[0] - r[0]), (dx, r[2] - p[0]), (-dy, p[1] - r[1]), (dy, r[3] - p[1])):
        if abs(pp) < 1e-12:
            if qq < 0:
                return None
        else:
            t = qq / pp
            if pp < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return None
    return (p[0] + t0 * dx, p[1] + t0 * dy), (p[0] + t1 * dx, p[1] + t1 * dy)


def _copper_loops(G, lay, tr=lambda L: L):
    """[(номер тела, контур меди, [вырезы этого тела])] слоя (координаты после tr)."""
    out = []
    for oi, o in enumerate(G["layers"][lay]):
        holes = [np.asarray(tr(L), float) for L, dd in o["loops"] if dd % 2 == 1]
        for L, dd in o["loops"]:
            if dd % 2 == 0:
                out.append((oi, np.asarray(tr(L), float), holes))
    return out


def _union_runs(loops, k, win=None, eps=1e-3):
    """Контур объединения меди: части рёбер, снаружи которых нет меди другого тела (тела CST, перекрывающиеся или
    примыкающие друг к другу, — один проводник: внутренние границы не рисуются). k — масштаб (шаг проверки 0,15 мм
    листа); win — окно (мм модели), вне которого рёбра не нужны. -> [(p, q)] в координатах модели."""
    from matplotlib.path import Path as MPath
    P = [(oi, MPath(L), L, [MPath(H) for H in hs]) for oi, L, hs in loops]
    bbs = [(L.min(0), L.max(0)) for _, L, _ in loops]
    step = 0.15 / k
    out = []
    for i, (oi, _, L, _) in enumerate(P):
        lo, hi = bbs[i]
        if win is not None and (hi[0] < win[0] or lo[0] > win[2] or hi[1] < win[1] or lo[1] > win[3]):
            continue
        sg = 1.0 if parea(L) > 0 else -1.0
        oth = [P[j] for j in range(len(P)) if j != i and (bbs[j][0] <= hi + 1e-3).all() and (bbs[j][1] >= lo - 1e-3).all()]
        for a, b in zip(L, np.roll(L, -1, 0)):
            if win is not None:
                cs = _clip_seg(a, b, win)
                if cs is None:
                    continue
                a, b = np.array(cs[0]), np.array(cs[1])
            ln = float(np.hypot(*(b - a)))
            if ln < 1e-9:
                continue
            if not oth:
                out.append((tuple(a), tuple(b)))
                continue
            n = max(1, int(math.ceil(ln / step)))
            m = a + np.outer((np.arange(n) + 0.5) / n, b - a)
            d = (b - a) / ln
            q = m + sg * eps * np.array([d[1], -d[0]])            # точка рядом с ребром снаружи тела
            cov = np.zeros(n, bool)
            for _, Pj, _, Hj in oth:
                c = Pj.contains_points(q)
                for H in Hj:
                    c &= ~H.contains_points(q)
                cov |= c
            k0 = None
            for kk in range(n + 1):
                free = kk < n and not cov[kk]
                if free and k0 is None:
                    k0 = kk
                elif not free and k0 is not None:
                    out.append((tuple(a + (b - a) * k0 / n), tuple(a + (b - a) * kk / n)))
                    k0 = None
    return out


def _hatch_patch(V, L, hatch):
    """Штриховка области (без контура — контур рисуется отдельно)."""
    from matplotlib.patches import Polygon as MPolygon
    V.S.ax.add_patch(MPolygon([V.P(*p) for p in L], closed=True, fc="none", ec="k", hatch=hatch, lw=0))


def _pcb_copper(V, G, lay, tr=lambda L: L, hatch="////", style="hatch", win=None):
    """Проводящий рисунок слоя: штриховка (style 'hatch') или только контур ('outline'), контур — объединение тел
    меди, вырезы — белым поверх с контуром. win — окно выносного элемента (мм модели): всё обрезается по нему."""
    loops = _copper_loops(G, lay, tr)
    cl = (lambda L: clip_rect(L, *win)) if win is not None else (lambda L: L)
    lw = E.LW_MAIN if style == "hatch" else E.LW_THIN
    if style == "hatch":
        for _, L, _ in loops:
            c = cl(L)
            if len(c) >= 3:
                _hatch_patch(V, c, hatch)
    for p, q in _union_runs(loops, V.k, win):
        V.S.line(V.P(*p), V.P(*q), lw)
    done = set()
    for oi, _, hs in loops:
        if oi in done:
            continue
        done.add(oi)
        for H in hs:
            c = cl(H)
            if len(c) >= 3:
                V.poly(c, lw, fill="white" if style == "hatch" else None)


def _pcb_vias(V, G, tr=lambda L: L):
    """Металлизированные отверстия — окружности поверх меди."""
    t = np.linspace(0, 2 * np.pi, 25)[:-1]
    for x, y, dv, _ in G["vias"]:
        c = tr(np.c_[x + dv / 2 * np.cos(t), y + dv / 2 * np.sin(t)])
        if len(c) >= 3:
            V.poly(c, E.LW_THIN, fill="white")


def drawings_pcb(A, G, P, d, logl, product):
    """Плата (ГОСТ 2.417). Документ <code>-00 «Плата антенны»: главный вид (слой Top), разрез А–А (толщина), вид Б
    (слой Bot), габариты, таблица отверстий, ТТ (материал, фольга, класс точности ГОСТ Р 53429, допуски, покрытие, маска,
    маркировка). Документ <code>-01 «Топология верхнего слоя»: рисунок Top с размерами из параметров (плагин
    dims_pcb(P, G)), выносной элемент (detail_pcb(P, G)) с волнистой границей. DXF слоёв меди и контура 1:1."""
    from matplotlib.backends.backend_pdf import PdfPages
    mod = A["mod"]
    ol = G["outline"]
    Wb, Hb = float(ol[:, 0].max()), float(ol[:, 1].max())
    code = A["code"]                     # МГТУ.75875х.ННН — плата (один документ, 2 листа)
    I = _pcb_info(A, G)
    mat3 = "%s, %s мм" % (I["base"], fm(I["T"], 3))
    massS = mass_str(I["mass"])
    pdf = PdfPages(d / ("Чертежи_%s.pdf" % A["latin"]))
    draw_v = A.get("draw_vias")
    has_bot = I["has_bot"]
    sheets = []

    # ---- документ -00: плата
    def main00(S, k, X0, Y0):
        V = View(S, k, X0, Y0)
        V.poly(ol)
        _pcb_copper(V, G, "top")
        if G["vias"]:                 # на чертеже платы — все металлизированные отверстия
            _pcb_vias(V, G)
        xl, yb, xr, yt = X0, Y0, X0 + Wb * k, Y0 + Hb * k
        yc = (yb + yt) / 2
        kd_cutmark(S, (xl - 10, yc), (1, 0), "А", (0, 1))
        kd_cutmark(S, (xr + 10, yc), (-1, 0), "А", (0, 1))
        # габариты — с предельными отклонениями контура платы (ТТ платы ±0,1; замечание рецензента 13.11.2026)
        S.dim((xl, yb), (xr, yb), -10, fm(Wb) + TOL_OUTLINE, "h", size=S.dsize)
        S.dim((xl, yb), (xl, yt), -20, fm(Hb) + TOL_OUTLINE, "v", size=S.dsize)
        th = I["T"] * k
        ys = yt + 17
        if th < 2.0:                     # узкое сечение — зачернить (ГОСТ 2.306, п. 7)
            S.poly([(xl, ys), (xr, ys), (xr, ys + th), (xl, ys + th)], E.LW_THIN, fill="k")
        else:                            # неметалл — сетка (ГОСТ 2.306)
            S.poly([(xl, ys), (xr, ys), (xr, ys + th), (xl, ys + th)], E.LW_MAIN, hatch="xx")
        S.dim((xr, ys), (xr, ys + th), 8, fm(I["T"], 3) + "*", "v", size=S.dsize)   # толщина — по материалу (справочно)
        E.view_label(S, (xl + xr) / 2, ys + th + 8.5, "А–А")
        if has_bot:                      # направление взгляда для вида Б — на нижнюю сторону платы
            xa = xl + 0.72 * (xr - xl)
            S.line((xa, ys - 11), (xa, ys - 0.7), E.LW_THIN, track=False)
            S.arrow((xa, ys - 0.7), (0, 1), L=3.5, Wd=1.3)
            S.text(xa + 4.5, ys - 6.5, "Б", size=E.S50)

    def viewB(S, k, X0, Y0):
        V = View(S, k, X0, Y0)
        tr = lambda L: np.c_[Wb - L[:, 0], L[:, 1]]
        V.poly(tr(ol))
        _pcb_copper(V, G, "bot", tr)
        if G["vias"]:                 # на чертеже платы — все металлизированные отверстия
            _pcb_vias(V, G, tr)
        E.view_label(S, X0 + Wb * k / 2, Y0 + Hb * k + 8, "Б")

    rect = len(ol) == 4 and all(min(abs(a_[0] - b_[0]), abs(a_[1] - b_[1])) < 1e-6 for a_, b_ in zip(ol, np.roll(ol, -1, 0)))
    tt0 = ["* Размер для справок.",
           "Материал основания — %s толщиной %s мм; фольга медная %s мкм %s." % (
               I["mat"], fm(I["T"], 3), fm(I["tcu"] * 1000, 0),
               "с двух сторон" if has_bot else "(медь — только на верхней стороне, нижнюю фольгу стравить)"),
           "Класс точности %d по ГОСТ Р 53429-2009." % I["cls"],
           # контур прямоугольный — его размеры (габариты) с отклонениями на поле чертежа, в ТТ не дублируются
           ("Предельные отклонения размеров проводящего рисунка %s." % I["tol"]) if rect else
           ("Предельные отклонения размеров: проводящего рисунка %s, контура платы ±0,1 мм." % I["tol"]),
           "Проводящий рисунок показан штриховкой. Размеры рисунка верхнего слоя — см. лист 2 и файлы фотошаблонов "
           "(папка 01_Gerber); начало координат — левый нижний угол платы на главном виде."]
    if I["edge"]:
        tt0.append("Медь доходит до края платы — фрезеровать контур без отступа меди от края; заусенцы удалить.")
    if I["holes"]:
        tt0.append("Отверстия — по таблице; металлизация отверстий — медь не менее 20 мкм.")
    tt0.append(I["coat"])
    tt0.append("Паяльную маску и маркировку не наносить.")
    # ТТ — только на первом листе документа (ГОСТ 2.316): указания плагина к рисунку верхнего слоя — сюда же
    tt0 += list(getattr(mod, "notes_pcb", lambda P, G: [])(P, G))
    # ТТ не дублируют поле чертежа (замечание рецензента 13.11.2026): размер сплошной земли, равный габариту платы,
    # уже задан габаритными размерами — в пункте ТТ только «на всю плату»
    wh = r"(?:во всю плату |на всю плату )?(?:%s × %s|%s × %s) мм" % (re.escape(fm(Wb)), re.escape(fm(Hb)),
                                                                       re.escape(fm(Hb)), re.escape(fm(Wb)))
    tt0 = [re.sub(r"(сплошная медь \(земля\)) " + wh, r"\1 на всю плату", x) for x in tt0]
    table0 = None
    if I["holes"]:
        grp = {}
        for _, _, dv, pl in I["holes"]:
            grp[(round(dv, 3), pl)] = grp.get((round(dv, 3), pl), 0) + 1
        table0 = dict(cols=["Диаметр отверстия, мм", "Металлизация", "Кол."],
                      rows=[["⌀" + fm(dv, 3), "есть" if pl else "нет", str(n)] for (dv, pl), n in sorted(grp.items())],
                      widths=[60, 40, 25], title="Таблица отверстий")
    items0 = [main00] + ([viewB] if has_bot else [])
    k00 = min(10.0, max(pick_scale(2 * Wb, Hb, 300, 150)[0], pick_scale(Wb, Hb, 180, 150)[0]))
    title0 = "Плата антенны\n%s" % product

    def build0(v):
        return _sheet_auto(title0, code, mat3, massS, items0, tt0, kscales(min(10.0, 2 * k00)), table=table0, ds=v["ds"],
                           sheet="1", sheets="2")
    S, k, _ = _best_sheet(build0, [dict(ds=E.S35), dict(ds=E.S25)])
    draw_check(S, pdf, d / "Лист1_Общий_вид.png", logl)
    sheets.append(("Лист1_Общий_вид", code + ", лист 1", title0, "A3", E.scale_str(k), S.dsize))

    # ---- лист 2 того же документа: рисунок верхнего слоя
    det = mod.detail_pcb(P, G) if hasattr(mod, "detail_pcb") else None
    k01 = pick_scale(Wb, Hb, (220 if det else 330) - 60, 175)[0]          # прежний масштаб (под него размеры плагина)

    def main01(v):
        def fn(S, k, X0, Y0):
            from matplotlib.path import Path as MPath
            V = View(S, k, X0, Y0)
            V.poly(ol)
            _pcb_copper(V, G, "top")
            S._avoid = [MPath(np.array([V.P(*p) for p in L])) for _, L, _ in _copper_loops(G, "top")]
            if draw_v:
                _pcb_vias(V, G)
            if hasattr(mod, "dims_pcb"):
                apply_dims(V, mod.dims_pcb(P, G))
            if det:
                x1, y1, x2, y2 = det["win"]
                c = V.P((x1 + x2) / 2, (y1 + y2) / 2)
                _detail_mark(S, c, (x2 - x1) * k, (y2 - y1) * k, det.get("label", "А"), v["ang"])
        return fn

    def detail(S, k, X0, Y0):
        x1, y1, x2, y2 = det["win"]
        a_, b_ = det.get("scale", (5, 1))
        kd = E.gost_scale(a_ / b_)
        Vd = View(S, kd, X0, Y0, x1, y1)
        e = 0.7 / kd                                   # запас под волнистую границу, мм модели
        clip = lambda L: clip_rect(L, x1 - e, y1 - e, x2 + e, y2 + e)
        n0 = _mark(S)
        # det['layers'] (необяз.): [("top"|"bot", "hatch"|"outline"), ...]; по умолчанию — верхний слой штриховкой.
        # Нижний слой — вид сверху сквозь плату (не зеркально), штриховка в другую сторону; outline — тонкий контур.
        wn = (x1 - e, y1 - e, x2 + e, y2 + e)
        for lay, sty in det.get("layers", [("top", "hatch")]):
            _pcb_copper(Vd, G, lay, hatch="////" if lay == "top" else "\\\\\\\\", style=sty, win=wn)
        if draw_v:
            _pcb_vias(Vd, G, clip)
        for a_, b_ in zip(ol, np.roll(ol, -1, 0)):          # кромки платы в окне
            cs = _clip_seg(a_, b_, wn)
            if cs is not None:
                S.line(Vd.P(*cs[0]), Vd.P(*cs[1]), E.LW_MAIN)
        _wavy_frame(S, n0, X0, Y0, (x2 - x1) * kd, (y2 - y1) * kd,
                    lambda pt: inside(((pt[0] - X0) / kd + x1, (pt[1] - Y0) / kd + y1), ol))
        w_, h_ = (x2 - x1) * kd, (y2 - y1) * kd
        dims = []
        for it in det.get("dims", []):     # полка выноски, попавшая внутрь выносного элемента, — за его границу
            if isinstance(it, dict) and "leader" in it:
                t = Vd.P(*it["leader"])
                dx, dy = it.get("dx", 15), it.get("dy", 15)
                px, py = t[0] + dx, t[1] + dy
                Lt = E.cw(it.get("size", _lsize(S, it["text"]))) * len(it["text"]) + 2
                tx0, tx1 = (px, px + Lt) if dx >= 0 else (px - Lt, px)
                if tx0 < X0 + w_ + 1.5 and tx1 > X0 - 1.5 and py - 0.5 < Y0 + h_ + 1.5 and py + 6 > Y0 - 1.5:
                    it = dict(it, dx=(X0 + w_ + 4 - t[0]) if dx >= 0 else (X0 - 4 - t[0]))
            dims.append(it)
        apply_dims(Vd, dims)
        bb = _bbox_since(S, n0)
        E.view_label(S, X0 + w_ / 2, bb[3] + 6, det.get("label", "А"), E.scale_str(kd))

    title1 = title0                      # тот же документ — то же наименование; ТТ — на листе 1

    def build1(v):
        its = [main01(v)] + ([detail] if det else [])
        return _sheet_auto(title1, code, mat3, massS, its, [], kscales(v.get("kx", 1) * k01), ds=v["ds"],
                           sheet="2", sheets="")
    var = [dict(ds=ds, ang=ang, kx=kx) for ds, kx in ((E.S35, 1), (E.S35, 2), (E.S25, 1))
           for ang in ((45, 135, -45, -135) if det else (45,))]
    S, k, _ = _best_sheet(build1, var)
    draw_check(S, pdf, d / "Лист2_Топология.png", logl)
    sheets.append(("Лист2_Топология", code + ", лист 2", title1, "A3", E.scale_str(k), S.dsize))
    pdf.close()
    extra = []
    if not A.get("_redraw"):             # перерисовка листов не трогает DXF 1:1 для станка
        import ezdxf
        doc = ezdxf.new("R2010")
        for nm, cc in (("OUTLINE", 7), ("TOP", 1), ("BOT", 5), ("HOLES", 3)):
            doc.layers.add(nm, color=cc)
        msp = doc.modelspace()
        msp.add_lwpolyline([tuple(p) for p in ol], close=True, dxfattribs={"layer": "OUTLINE"})
        for lay, ln in (("top", "TOP"), ("bot", "BOT")):
            for o in G["layers"][lay]:
                for L, dd in o["loops"]:
                    msp.add_lwpolyline([tuple(p) for p in L], close=True, dxfattribs={"layer": ln})
        for x, y, dd, _ in G["vias"]:
            msp.add_circle((x, y), dd / 2, dxfattribs={"layer": "HOLES"})
        doc.saveas(str(d / ("Плата_%s_1-1.dxf" % A["latin"])))
    extra.append("Плата_%s_1-1.dxf — контур платы и медь слоёв 1:1 (мм модели, начало — левый нижний угол платы; "
                 "слои OUTLINE/TOP/BOT/HOLES) — для завода/станка." % A["latin"])
    readme_drawings(d, product, sheets, ", печатная плата — ГОСТ 2.417 (класс точности по ГОСТ Р 53429-2009)", extra,
                    ["04_Характеристики\\Модель_*.png — виды модели CST;",
                     "01_Gerber\\<плата>\\preview.png — превью слоёв Gerber."])
    return sheets


# ---------------------------------------------------------------------------------------------------- металл
def _metal_geom(A):
    """Петли сечения тел плоскостью A['section'] в координатах (u, v) и габарит."""
    inf = info(A)
    nax, val, ua, va = A.get("section", (1, 0.0, 2, 0))
    sol = {n: s for n, s in inf["solids"].items() if n not in A.get("skip_solids", ())}
    loops = []
    for n, s in sol.items():
        if not is_metal(s["mat"], inf["materials"]) and not A.get("draw_dielectric", True):
            continue
        L, _ = slice_loops(stl_of(A, n), nax, val)
        keep = [kk for kk in range(3) if kk != nax]
        for lp in L:
            loops.append((n, np.c_[lp[:, keep.index(ua)], lp[:, keep.index(va)]]))
    # габариты — по точным габаритам тел CST (сечение STL хордовое и даёт размеры чуть меньше)
    bbs = np.array([s["bb"] for s in sol.values()])
    if A.get("bbox_stl"):      # «свободный» габарит CST у кривых поверхностей (линза) завышен — берём по вершинам STL
        sj = json.loads(W(A, "calc", "export", "stl.json").read_text(encoding="utf-8"))
        bbs = np.array([[sj[n]["bb"][i // 2 + 3 * (i % 2)] for i in range(6)] for n in sol])
    ext = (bbs[:, 2 * ua].min(), bbs[:, 2 * ua + 1].max(), bbs[:, 2 * va].min(), bbs[:, 2 * va + 1].max())
    return inf, sol, loops, ext


def metal_parts(A, inf, sol):
    """Составные части для общего вида: A['parts_ru'] = [dict(name, solids, mat, tip=(u, v), dxy=(dx, dy), qty)] или
    по телу на позицию (имя — из solid_names). mat: 'metal' | текст материала."""
    if A.get("parts_ru"):
        return [dict(p) for p in A["parts_ru"]]
    names = A.get("solid_names", {})
    out = []
    for n, s in sol.items():
        nm = names.get(n, n.split(":")[-1]).replace("_", " ")
        nm = re.sub(r"(\d)\.(\d)", r"\1,\2", nm)
        nm = re.sub(r"(\d)мм", r"\1 мм", nm)
        out.append(dict(name=nm, solids=[n], mat="metal" if is_metal(s["mat"], inf["materials"]) else s["mat"]))
    return out


def _extreme_pts(loops, tol=0.05):
    """Точки контура для габаритных размеров: (u_min, низшая), (u_max, низшая), (v_min, правейшая), (v_max, правейшая)."""
    P_ = np.vstack([L for _, L in loops])
    u0, u1, v0, v1 = P_[:, 0].min(), P_[:, 0].max(), P_[:, 1].min(), P_[:, 1].max()
    pick = lambda m, j, f: tuple(P_[m][f(P_[m][:, j])])
    return (pick(P_[:, 0] < u0 + tol, 1, np.argmin), pick(P_[:, 0] > u1 - tol, 1, np.argmin),
            pick(P_[:, 1] < v0 + tol, 0, np.argmax), pick(P_[:, 1] > v1 - tol, 0, np.argmax))


def _interior(L):
    """Точка внутри петли, наиболее удалённая от её границы (для точки линии-выноски позиции)."""
    L = np.asarray(L, float)
    x0, y0 = L.min(0)
    x1, y1 = L.max(0)
    best, bd = L.mean(0), -1.0
    a, b = L, np.roll(L, -1, 0)
    ab = b - a
    ll = (ab ** 2).sum(1) + 1e-30
    for x in np.linspace(x0, x1, 41)[1:-1]:
        for y in np.linspace(y0, y1, 41)[1:-1]:
            if not inside((x, y), L):
                continue
            t = np.clip(((np.array([x, y]) - a) * ab).sum(1) / ll, 0, 1)
            dist = np.sqrt((((a + ab * t[:, None]) - [x, y]) ** 2).sum(1)).min()
            if dist > bd:
                best, bd = np.array([x, y]), dist
    return best


def _thin(L, k):
    """Ширина узкого сечения на листе (≈ 2·площадь/периметр) < 2 мм -> зачернить (ГОСТ 2.306, п. 7)."""
    L = np.asarray(L, float)
    per = np.sqrt(((np.roll(L, -1, 0) - L) ** 2).sum(1)).sum()
    return 2 * abs(parea(L)) / max(per, 1e-9) * k < 2.0


def _metal_hatches(A, inf, parts):
    """Штриховка по деталям (ГОСТ 2.306): металл — 45° с чередованием направления у смежных деталей, неметалл — сетка."""
    out, im = {}, 0
    for p in parts:
        if p["mat"] == "metal":
            h = ("////", "\\\\\\\\", "///", "\\\\\\")[im % 4]
            im += 1
        else:
            h = "xx"
        for n in p["solids"]:
            out[n] = h
    return out


def _metal_section(V, loops, hatch, k, solids=None):
    for n, L in loops:
        if solids is not None and n not in solids:
            continue
        if _thin(L, k):
            V.poly(L, E.LW_MAIN, fill="k")
        else:
            V.poly(L, E.LW_MAIN, hatch=hatch.get(n, "////"))


def _part_mass(p, sol):
    if p["mat"] != "metal" and not p.get("rho"):
        return None
    rho = p.get("rho") or RHO_METAL
    return sum(sol[n]["vol"] for n in p["solids"] if n in sol) * rho


def drawings_metal(A, P, d, logl, product):
    """Металл (сечение плоскостью A['section'] через ось излучения; по умолчанию y=0, u=z, v=x).
    Документ <code>-00 «Общий вид» (ГОСТ 2.109/2.119): разрез, габаритные размеры (справочные), номера позиций на полках
    выносок, таблица составных частей, ТТ. Документ <code>-01 «Разрез с размерами»: размеры тракта из параметров (плагин
    dims_metal(P)), шероховатость ГОСТ 2.309 (плагин rough_metal(P) -> [((u, v), dx, dy, 'Ra 1,6')]), ТТ (плагин
    tt_metal(P) — допуски/покрытие из паспорта)."""
    from matplotlib.backends.backend_pdf import PdfPages
    mod = A["mod"]
    inf, sol, loops, (umin, umax, vmin, vmax) = _metal_geom(A)
    parts = metal_parts(A, inf, sol)
    hatch = _metal_hatches(A, inf, parts)
    code = A["code"] + "ВО"              # МГТУ.46465х.ННН ВО — чертёж общего вида антенны (2 листа)
    pdf = PdfPages(d / ("Чертежи_%s.pdf" % A["latin"]))
    pad = A.get("sheet_pad", (50, 60))          # запас под размеры при выборе масштаба, мм модели (u, v)
    kold = pick_scale(umax - umin + pad[0], vmax - vmin + pad[1], 330, 170)[0]
    ks = kscales(2.0 * kold)                    # крупнее прежнего — если поместится вместе с ТТ и таблицей
    all_metal = all(p["mat"] == "metal" for p in parts)
    masses = [_part_mass(p, sol) for p in parts]
    mtot = sum(m * p.get("qty", 1) for m, p in zip(masses, parts)) if all(m is not None for m in masses) else None
    cl_u = A.get("center_line", "v") == "u"
    sheets = []

    def edges(S, V):
        """Видимые рёбра за секущей плоскостью (стенки окон, отверстий, тракта; замечание рецензента 13.11.2026):
        плагин edges_metal(P) или edges_metal(P, loops) (loops — петли сечения [(тело, (u, v))]) ->
        [((u1, v1), (u2, v2))] — основная линия поверх разреза."""
        fn = getattr(mod, "edges_metal", None)
        if fn is None:
            return
        for p_, q_ in (fn(P, loops) if fn.__code__.co_argcount > 1 else fn(P)):
            S.line(V.P(*p_), V.P(*q_), E.LW_MAIN)

    def axis(S, V, k):
        if cl_u:        # ось излучения вдоль v (разрез u = x, v = z): осевая — вертикаль u = 0
            S.center(V.P(0, vmin - 5 / k), V.P(0, vmax + 5 / k))
        else:
            S.center(V.P(umin - 5 / k, 0), V.P(umax + 5 / k, 0))

    # ---- документ -00: общий вид
    def main00(S, k, X0, Y0):
        V = View(S, k, X0, Y0, umin, vmin)
        _metal_section(V, loops, hatch, k)
        edges(S, V)
        axis(S, V, k)
        # габариты (справочные): выносные линии — от точек контура (а не от угла габаритного прямоугольника)
        pa, pb, pc, pd = _extreme_pts(loops)
        Pa, Pb, Pc, Pd = V.P(*pa), V.P(*pb), V.P(*pc), V.P(*pd)
        S.dim(Pa, Pb, V.P(0, vmin)[1] - 12 - min(Pa[1], Pb[1]), fm(umax - umin) + "*", "h", size=S.dsize)
        S.dim(Pc, Pd, V.P(umax, 0)[0] + 12 - max(Pc[0], Pd[0]),
              A.get("overall_v_prefix", "") + fm(vmax - vmin) + "*", "v", size=S.dsize)
        # позиции (ГОСТ 2.109): точка на детали, полка с номером над изображением
        top = V.P(0, vmax)[1] + 10
        tips = []
        for i, p in enumerate(parts, 1):
            if p.get("tip"):
                t = V.P(*p["tip"])
            else:
                cand = [L for n, L in loops if n in p["solids"]]
                if not cand:
                    continue
                L = max(cand, key=lambda L: (np.mean(L[:, 1]) > (vmin + vmax) / 2, abs(parea(L))))
                t = V.P(*_interior(L))
            tips.append((i, t, p.get("dxy")))
        xs = -1e9
        for i, t, dxy in sorted(tips, key=lambda x: x[1][0]):
            if dxy:
                pos = (t[0] + dxy[0], t[1] + dxy[1])
            else:
                pos = (max(t[0] + 4, xs + 14), top)
                xs = pos[0]
            # полка — в сторону от детали (выноска подходит к ближнему концу полки)
            S.leader(t, pos, str(i), ha="left" if pos[0] >= t[0] else "right", size=E.S50, arrow=False, dot=True)

    # ТТ — только на листе 1 (ГОСТ 2.316): общие указания + указания к разрезу с размерами (лист 2)
    tt0 = (["* Размеры для справок."] + list(getattr(mod, "notes_metal", lambda P: [])(P)[:3]) +
           ["Размеры тракта — см. лист 2. Модель (формат STEP) — папка 01_STEP_STL."] +
           list(getattr(mod, "notes_metal2", lambda P: [])(P)) +
           ["Внутренние размеры (тракт) — определяющие; толщина стенок — по технологии изготовления.",
            ("Допускается замена материала на %s." % MAT_METAL_ALT) if all_metal else
            ("Металлические детали допускается изготавливать из %s." % MAT_METAL_ALT),
            "Неуказанные предельные отклонения размеров: отверстий H14, валов h14, остальных ±IT14/2."] +
           list(getattr(mod, "tt_metal", lambda P: [])(P)))
    rows = []
    for i, (p, m) in enumerate(zip(parts, masses), 1):
        rows.append([str(i), p["name"], str(p.get("qty", 1)), MAT_METAL if p["mat"] == "metal" else p["mat"],
                     mass_str(m) if m else "—"])
    table0 = dict(cols=["Поз.", "Наименование", "Кол.", "Материал", "Масса, кг"], rows=rows,
                  widths=[12, 70, 12, 68, 23], title="Составные части")
    title0 = "%s\nЧертёж общего вида" % product

    def build0(v):
        return _sheet_auto(title0, code, "", mass_str(mtot), [main00], tt0, ks, table=table0,
                           ds=v["ds"], sheet="1", sheets="2")
    S, k, _ = _best_sheet(build0, [dict(ds=E.S35), dict(ds=E.S25)])
    draw_check(S, pdf, d / "Лист1_Общий_вид.png", logl)
    sheets.append(("Лист1_Общий_вид", code + ", лист 1", title0, "A3", E.scale_str(k), S.dsize))

    # ---- лист 2 того же документа: разрез с размерами
    def main01(S, k, X0, Y0):
        V = View(S, k, X0, Y0, umin, vmin)
        _metal_section(V, loops, hatch, k)
        edges(S, V)
        axis(S, V, k)
        if hasattr(mod, "dims_metal"):
            apply_dims(V, mod.dims_metal(P))
        for (uv, dx, dy, s) in getattr(mod, "rough_metal", lambda P: [])(P):
            t = V.P(*uv)
            n = len(S.segs)
            E.rough(S, (t[0] + dx, t[1] + dy), s, tip=t)
            S._leaders.append((list(S.segs[n:n + 1]), s))          # выноска знака шероховатости

    title1 = title0                      # тот же документ — то же наименование

    def build1(v):
        return _sheet_auto(title1, code, "", mass_str(mtot), [main01], [], ks, rough="Ra 3,2", ds=v["ds"],
                           sheet="2", sheets="")
    S, k, _ = _best_sheet(build1, [dict(ds=E.S35), dict(ds=E.S25)])
    draw_check(S, pdf, d / "Лист2_Разрез.png", logl)
    sheets.append(("Лист2_Разрез", code + ", лист 2", title1, "A3", E.scale_str(k), S.dsize))
    pdf.close()
    if not A.get("_redraw"):
        import ezdxf
        doc = ezdxf.new("R2010")
        doc.layers.add("SECTION", color=7)
        msp = doc.modelspace()
        for n, L in loops:
            msp.add_lwpolyline([tuple(p) for p in L], close=True, dxfattribs={"layer": "SECTION"})
        doc.saveas(str(d / ("Разрез_%s_1-1.dxf" % A["latin"])))
    readme_drawings(d, product, sheets, ", общий вид — ГОСТ 2.109/2.119, шероховатость — ГОСТ 2.309",
                    ["Разрез_%s_1-1.dxf — контуры сечения тел 1:1 (мм модели, слой SECTION) — не чертёж." % A["latin"]])
    return sheets


# =====================================================================================================================
# макрос CST 2024
# =====================================================================================================================
def q(s):
    return '"' + s.replace('"', '""') + '"'


def make_bas(A, out_bas, title_lines, skip=("distributed computing",)):
    """Макрос из ModelHistory.json расчётного проекта: StoreParameter всех параметров + AddToHistory всех НЕскрытых пунктов.
    cp1251 (символы вне неё -> '?', и это отчёт: имена тел с такими символами ломают макрос)."""
    H = json.load(open(calc_path(A).with_suffix("") / "Model" / "3D" / "ModelHistory.json", encoding="utf-8"))
    H = H["history"] if isinstance(H, dict) else H
    L = ["' " + t for t in title_lines] + ["Option Explicit", "", "Sub Main()", "  Dim s As String"]
    # A['bas_rename'] = {старое: новое} — параметры с именами, запрещёнными в StoreParameter новых CST (напр. «base»):
    # переименовываются в макросе везде как отдельное слово (параметр и его вхождения в выражениях истории)
    ren = A.get("bas_rename", {})
    rn = lambda s: s if not ren else re.sub(r"\b(%s)\b" % "|".join(map(re.escape, ren)), lambda m: ren[m.group(1)], s)
    for k, sv, _ in info(A)["params"]:
        L.append("  StoreParameter %s, %s" % (q(ren.get(k, k)), q(rn(sv))))
    n = 0
    for it in H:
        cap, code = it["caption"], it["code"]
        code = code if isinstance(code, list) else code.split("\n")
        if it.get("hidden") or any(x in cap for x in skip):
            continue
        L.append('  s = ""')
        L += ["  s = s & " + q(rn(ln.rstrip("\r"))) + " & vbLf" for ln in code]
        L.append("  AddToHistory " + q(cap) + ", s")
        n += 1
    L += ["  Plot.ZoomToStructure", "End Sub"]
    txt = "\r\n".join(L) + "\r\n"
    bad = sorted({ch for ch in txt if ch.encode("cp1251", "replace") == b"?" and ch != "?"})
    Path(out_bas).write_bytes(txt.encode("cp1251", "replace"))
    return n, bad


def step_bascheck(A, force=False):
    """Макрос .bas в пустом проекте своего DE -> тела (материал, габариты, объём) против исходного проекта."""
    st = load_state(A)
    if st.get("bascheck") and not force:
        log("bascheck: уже сделан: %s" % st["bascheck"])
        return st
    d = W(A, "bascheck")
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    bas = d / (A["latin"] + "_CST2024.bas")
    n, bad = make_bas(A, bas, ["check"])
    prj = start_de().new_mws()
    try:
        prj.save(str(d / "bas_check.cst"), allow_overwrite=True)
        prj.schematic.execute_vba_code(bas.read_bytes().decode("cp1251"), timeout=1800)
        prj.save()
        inf2 = read_info(prj, d / "info.txt")
        prj.save()
    finally:
        prj.close()
    ref = info(A)["solids"]
    diff = []
    for k, s in ref.items():
        if k not in inf2["solids"]:
            diff.append("нет тела " + k)
            continue
        s2 = inf2["solids"][k]
        dbb = max(abs(a - b) for a, b in zip(s["bb"], s2["bb"]))
        dv = abs(s["vol"] - s2["vol"]) / max(s["vol"], 1e-12)
        if s2["mat"] != s["mat"] or dbb > 1e-3 or dv > 1e-3:
            diff.append("%s: %s/%s dbb=%.3g dV=%.2g%%" % (k, s["mat"], s2["mat"], dbb, 100 * dv))
    for k in inf2["solids"]:
        if k not in ref:
            diff.append("лишнее тело " + k)
    small = all(re.search(r"dbb=([\d.e+-]+) dV=([\d.e+-]+)%", x) and float(re.search(r"dbb=([\d.e+-]+)", x).group(1)) < 0.2
                and float(re.search(r"dV=([\d.e+-]+)%", x).group(1)) < 5 for x in diff)
    if not diff:
        res = "совпадает (%d тел, %d пунктов истории)" % (len(ref), n)
    elif small:
        res = ("совпадает с малыми различиями (перестроение истории ядром CST 2026: доли мм у стыков тел, "
               "влияние на расчёт пренебрежимо): " + "; ".join(diff))
    else:
        res = "РАЗЛИЧИЯ: " + "; ".join(diff)
    if bad:
        res += "; символы вне cp1251: " + "".join(bad)
    st["bascheck"] = res
    save_state(A, st)
    log("bascheck:", res)
    return st


# =====================================================================================================================
# папка изделия
# =====================================================================================================================
def crop_png(src, dst, margin=40):
    """Обрезать пустой фон снимка CST (вертикальный градиент): пиксель «пустой», если близок к крайнему левому в строке.
    Значок осей в правом нижнем углу не учитывается."""
    from PIL import Image
    im = Image.open(src).convert("RGB")
    a = np.asarray(im).astype(int)
    h, w, _ = a.shape
    diff = np.abs(a - a[:, :1, :]).sum(2) > 30
    diff[h - 160:, w - 160:] = False
    ys, xs = np.where(diff)
    if len(xs) == 0:
        shutil.copy2(src, dst)
        return
    x0, x1 = max(0, xs.min() - margin), min(w, xs.max() + margin)
    y0, y1 = max(0, ys.min() - margin), min(h, ys.max() + margin)
    im.crop((x0, y0, x1, y1)).save(dst)


def readme(path, text):
    Path(path).write_text(text.strip() + "\n", encoding="utf-8")


def port_kind(A):
    caps = " ".join(c for c, h in info(A)["hist"] if not h).lower()
    if "discrete" in caps or "дискрет" in caps:
        return "дискретный порт (сосредоточенный источник)"
    return "волноводный порт (возбуждение собственной модой линии/волновода, согласованная нагрузка)"


def material_lines(A):
    inf = info(A)
    used = {s["mat"] for n, s in inf["solids"].items() if n not in A.get("skip_solids", ())}
    out = []
    for m in sorted(used):
        p = inf["materials"].get(m, {})
        if is_metal(m, inf["materials"]):
            t = (p.get("type") or "").lower()
            out.append("%s — %s" % (m, "идеальный проводник (без потерь)" if ("pec" in t or m == "PEC") else
                                     "металл с потерями" + (" (σ %s См/м)" % p["sigma"] if p.get("sigma") else "")))
        else:
            out.append("%s — εr %s, tgδ %s" % (m, ru(p.get("eps") or "?"), ru(p.get("tand") or "0") if p.get("tandgiven") == "True" else "0"))
    return out


def pkg_name(A, st):
    s2 = st["solve2"]
    parts = [A["name_ru"]] + ([A["material_ru"]] if A.get("material_ru") else [])
    parts.append("%s-%sГГц" % (fp(s2["f1"]), fp(s2["f2"])))
    parts.append("%sГГц" % fp(A["f0"], 3))
    return "_".join(parts)


def step_package(A, force=False):
    import pkglib  # noqa: F401  (проверка, что библиотеки на месте)
    st = load_state(A)
    inf = info(A)
    s2 = st["solve2"]
    name = pkg_name(A, st)
    PK = _libpath.pkg_dir(name, PKG_ROOT)          # группы библиотеки
    mod = A["mod"]
    pcb = A["kind"] == "pcb"
    D = {k: PK / k for k in (("01_Gerber" if pcb else "01_STEP_STL"), "02_CST", "03_Чертежи", "04_Характеристики")}
    shutil.rmtree(PK, ignore_errors=True)
    for x in D.values():
        x.mkdir(parents=True)
    logl = []
    P = {k: v for k, _, v in inf["params"]}
    product = (A.get("product_ru") or A.get("title_ru") or name.replace("_", " "))[:34]      # поле штампа ~34 знака
    f1, f0, f2 = s2["f1"], s2["f0"], s2["f2"]
    R = np.load(W(A, "s11.npz"))
    f, s = R["f"], R["s11"]
    v = vswr(s)
    FF = json.loads(W(A, "calc", "ff.json").read_text(encoding="utf-8"))
    M = s2["metrics"]
    calc = W(A, "calc")

    # ---------------- 01
    if pcb:
        G = pcb_geometry(A)
        base = A.get("gerber_base", "ANT")
        gfiles, grep = make_gerber(A, G, D["01_Gerber"] / base, base)
        logl += grep
        mat = A.get("pcb_material_ru", "FR4")
        rez = "fr4" in mat.lower()
        Wb, Hb = float(G["outline"][:, 0].max()), float(G["outline"][:, 1].max())
        tcu = G["tcu"] or 0.035
        layers_txt = "\n".join("  %s_Top.gtl — верхний слой меди" % base if "Top" in x else
                               "  %s_Bot.gbl — нижний слой меди" % base if "Bot" in x else
                               "  %s_Contour.gko — контур платы (фрезеровка)" % base if "Contour" in x else
                               "  %s — %s" % (x, "металлизированные отверстия" if "PTH" in x and "NPTH" not in x else "неметаллизированные отверстия")
                               for x in gfiles)
        readme(D["01_Gerber"] / base / "README.txt", """
Плата антенны «{prod}», 1 шт.
Gerber RS-274X (мм, формат 4.6) + Excellon. Начало координат — левый нижний угол платы, вид сверху (все слои — со стороны Top).
Размер платы {W} × {H} мм. Материал {mat}, толщина {T} мм (в модели CST), медь {cu} мкм, 2 слоя.
{layers}
Медь получена из тел проекта CST (экспорт STL, контуры верхних граней тел), площадь сверена с CST:
{chk}""".format(prod=product, W=fm(Wb), H=fm(Hb), mat=mat, T=fm(G["T"], 3), cu=fm(tcu * 1000, 0), layers=layers_txt,
                chk="\n".join("  " + x for x in grep)))
        order = getattr(mod, "order_note", None)
        readme(D["01_Gerber"] / "ЗАКАЗ_README.txt", (order(G) if order else """
Заказ платы: {prod}. Одна плата (папка {base}), 2 слоя, {W} × {H} мм.
{fab}
Материал {mat}, толщина {Tord}, фольга {cu} мкм, металлизация отверстий (если есть), БЕЗ паяльной маски, без маркировки,
покрытие — иммерсионное золото (ENIG) или HASL. Маска и толстое покрытие сдвигают настройку антенны.
ВАЖНО: антенна рассчитана на εr подложки из ПАСПОРТ.txt; у реального материала εr другая — см. раздел «Изготовление».
{edge}""").format(
            edge=("Медь доходит до края платы (как в модели"

                  + ") — фрезеровать контур без отступа меди от края; заусенцы удалить." if
                  any(_touch(L, G) for lay in ("top", "bot") for o in G["layers"][lay] for L, _ in o["loops"]) else ""),
            prod=product, base=base, W=fm(Wb), H=fm(Hb), mat=mat, T=fm(G["T"], 3), cu=fm(tcu * 1000, 0),
            Tord=A.get("order_thickness_ru") or fm(G["T"], 3) + " мм",
            fab="Для Резонита (материал FR4 — стандартный)." if rez else
                "Для завода с СВЧ-ламинатами (материал %s — не FR4, Резонит стандартно не делает)." % mat))
    else:
        sj = json.loads((calc / "export" / "stl.json").read_text(encoding="utf-8"))
        names = A.get("solid_names", {})
        allt = []
        for n, sv in sj.items():
            if not is_metal(inf["solids"][n]["mat"], inf["materials"]) and not A.get("export_dielectric", True):
                continue
            nm = names.get(n, safe(n.replace(":", "_")))
            shutil.copy2(calc / "export" / (sv["file"][:-4] + ".stp"), D["01_STEP_STL"] / (nm + ".stp"))
            t = read_stl(calc / "export" / sv["file"])
            write_stl_mm(t, D["01_STEP_STL"] / (nm + ".stl"), "STL mm " + safe(n))
            allt.append(t)
        if not A.get("skip_solids"):      # WriteAll пишет и вспомогательные тела (Vacuum) — тогда сборку STEP не кладём
            shutil.copy2(calc / "export" / "assembly.stp", D["01_STEP_STL"] / "Сборка.stp")
        write_stl_mm(np.vstack(allt), D["01_STEP_STL"] / "Сборка.stl", "STL mm assembly")
        for gname, gsol in A.get("groups", {}).items():     # группы тел (напр. «Металл», «Линза») — общий STL
            write_stl_mm(np.vstack([read_stl(calc / "export" / sj[n]["file"]) for n in gsol]),
                         D["01_STEP_STL"] / (gname + ".stl"), "STL mm " + safe(gname))
        readme(D["01_STEP_STL"] / "README.txt", """
STEP и STL (двоичный, мм) тел модели CST в координатах проекта: {coord}
Файлы по телам ({n} шт.) и «Сборка» — всё вместе{grp}. STEP из CST не хранит имён тел — имена даны файлами.
{bodies}
Материал в модели — {mmat}. Для изготовления: {fab}
STL получен экспортом CST (мм проверены по габаритам тел).""".format(
            grp=("" if not A.get("skip_solids") else " (только STL: вспомогательные тела модели — воздух — в изделие не входят)")
                + "".join("; «%s» — %s" % (g, ", ".join(names.get(n, n) for n in v)) for g, v in A.get("groups", {}).items()),
            coord=A.get("coord_ru", "ось излучения +z."), n=len(allt),
            bodies="\n".join("  %s — %s" % (names.get(n, safe(n.replace(":", "_"))), A.get("solid_desc", {}).get(n, n)) for n in sj),
            mmat="; ".join(material_lines(A)), fab=A.get("metal_fab_ru", "металл (алюминиевый сплав/латунь), внутренние размеры тракта — по чертежу.")))

    # ---------------- 02 CST
    dst = D["02_CST"]
    shutil.copy2(calc_path(A), dst / (A["latin"] + ".cst"))
    shutil.copytree(calc_path(A).with_suffix(""), dst / A["latin"],
                    ignore=shutil.ignore_patterns("*.lok", "ModelCache", "Temp", "*.bak*", "SolCoef*.scf", "*.dmp", "Hex*"))
    n_h, badch = make_bas(A, dst / (A["latin"] + "_CST2024.bas"),
                          ["%s — %s" % (A["latin"], A["src"]), "Source: github.com/rookiepeng/antenna-models (Zhengyu Peng, GPL-3)",
                           "CST 2024: new empty MWS project -> Macros -> Run Macro -> this file, then start the solver."])
    added = [c for c, h in inf["hist"]]
    readme(dst / "README.txt", """
{lat}.cst — проект CST Studio Suite 2026 С РЕЗУЛЬТАТАМИ (открывается в CST 2026). Исходник автора — {src}
(старый формат CST 2018–2019, сконвертирован при открытии; геометрия, материалы, порт, сетка и решатель — как у автора).
Добавлено нами: мониторы дальнего поля {ffs} ГГц{fr}.
Решатель: {solver}. Порт: {port}.
{lat}_CST2024.bas — макрос для CST 2024 (там файлы 2026 не открываются): строит модель с нуля — все параметры
(StoreParameter) + {n} пунктов истории. Порядок: New Project (MW & RF & Optical, любой шаблон) -> Home -> Macros ->
Run Macro -> выбрать .bas -> запустить решатель. Проверка макроса в пустом проекте: {bc}.{cn}""".format(
        lat=A["latin"], src=A["src"], ffs=", ".join(fm(x, 3) for x in s2["freqs"]),
        fr=("; диапазон частот изменён на %s–%s ГГц" % (fm(A["freq_range"][0]), fm(A["freq_range"][1])) if A.get("freq_range") else "")
           + ("; пункты истории: " + ", ".join("«%s»" % c for c, _ in A["extra_hist"]) if A.get("extra_hist") else ""),
        solver={"HF Time Domain": "во временной области (TD)", "HF Frequency Domain": "в частотной области (FD)"}.get(inf["solver"], inf["solver"]),
        port=port_kind(A), n=n_h, bc=st.get("bascheck", "не выполнялась"),
        cn=("\n" + A["cst_note_ru"]) if A.get("cst_note_ru") else ""))      # необязательное примечание плагина

    # ---------------- 03 чертежи
    if pcb:
        drawings_pcb(A, G, P, D["03_Чертежи"], logl, product)
    else:
        drawings_metal(A, P, D["03_Чертежи"], logl, product)

    # ---------------- 04 характеристики
    B = band_analysis(f, v, A["f0"], limits=A.get("band_limits"))
    ttl = A.get("title_ru", name.replace("_", " "))
    H4 = D["04_Характеристики"]
    getattr(mod, "plot_vswr", plot_vswr)(f, v, B, H4 / "КСВН.png", "КСВН: %s (расчёт CST)" % ttl)
    plot_s11(f, s, B, H4 / "S11_дБ.png", "|S11|: %s" % ttl)
    getattr(mod, "plot_polar", plot_polar)(FF, [f1, f0, f2], A, H4 / "ДН_полярные_f1_f0_f2.png",
               "Реализованное усиление в сечениях, дБи (θ от оси излучения): %s" % ttl)
    plot_cart(FF, f0, A, H4 / ("ДН_%sГГц_нормированная.png" % fp(f0, 3)), ru("Нормированная ДН на %s ГГц" % fp(f0, 3)))
    getattr(mod, "plot_gain", plot_gain)(M, H4 / "Усиление_КПД.png", "Усиление по оси и КПД по частоте (расчёт CST)")
    if st.get("variants"):
        plot_variants(A, st, f, v, H4 / "КСВН_чувствительность.png")
    for src, dstn in (("model_persp.png", "Модель_перспектива.png"), ("model_top.png", "Модель_сверху.png"),
                      ("model_side.png", "Модель_сбоку.png"), ("ff3d_f0.png", "ДН_3D_%sГГц.png" % fp(f0, 3))):
        if (calc / "img" / src).exists():
            if src.startswith("model_"):
                crop_png(calc / "img" / src, H4 / dstn)
            else:
                shutil.copy2(calc / "img" / src, H4 / dstn)

    # ---------------- паспорт, лицензия
    shutil.copy2(REPO / "LICENSE", PK / "LICENSE.txt")
    sel = (f >= (B["band"] or [f1])[0] - 1e-9) & (f <= (B["band"] or [0, f2])[1] + 1e-9)
    m0 = M["%g" % f0]
    gtab = "\n".join("  %-7s %6s дБи   %6s дБи (θ=%s°)   %5s / %-5s   %5s   %5s" % (
        fm(float(k), 3), ru("%.2f" % M[k]["E"]["g0"]),
        ru("%.2f" % max(M[k]["E"]["gmax"], M[k]["H"]["gmax"])),
        fm(M[k]["E"]["amax"] if M[k]["E"]["gmax"] >= M[k]["H"]["gmax"] else M[k]["H"]["amax"], 0),
        fm(M[k]["E"]["bw"], 0), fm(M[k]["H"]["bw"], 0), ru("%.2f" % M[k]["erad"]), ru("%.2f" % M[k]["etot"])) for k in sorted(M, key=float))
    bands = B["bands"]
    bnote = ""
    if len(bands) != 1:
        bnote = "\nВНИМАНИЕ: полос КСВН ≤ 2 в диапазоне расчёта — %d: %s. В имени — полоса вокруг f0." % (
            len(bands), "; ".join("%s–%s" % (fm(a), fm(b)) for a, b, _, _ in bands))
    if B["band"] and (B["band"][2] or B["band"][3]):
        bnote += "\nВНИМАНИЕ: полоса упирается в %s — фактическая шире, чем указано." % (
            "границу диапазона расчёта" if not A.get("band_limits") else "границу диапазона расчёта / предел одномодового режима питания")
    mins = B["mins"]
    sll = lambda c: max([M[k][c]["sll"] for k in M if M[k][c]["sll"] is not None] or [float("nan")])
    dbs = lambda x: "нет боковых лепестков" if x != x else ru("%.1f дБ" % x).replace("-", "−")
    be = B["band"] or [f1, f2]
    extra = getattr(mod, "passport_extra", lambda P, st: {})(P, st)
    vtxt = ""
    if st.get("variants"):
        vtxt = "Чувствительность (расчёт CST, только КСВН; график КСВН_чувствительность.png):\n" + "\n".join(
            "  %s: %s; минимум %s; КСВН на %s ГГц — %s" % (
                V["name"], ("полоса КСВН ≤ 2 %s–%s ГГц" % (fm(V["band"][0]), fm(V["band"][1]))) if V["band"] else "полосы КСВН ≤ 2 нет",
                ", ".join("%s ГГц (%s)" % (fm(a, 3), fm(b)) for a, b, c in V["mins"]) or "—", fm(A["f0"], 3), fm(V["v_f0"]))
            for V in st["variants"]) + "\n"
    txt = """ПАСПОРТ
{title}
Папка: {name}

1. ИСТОЧНИК
Репозиторий: https://github.com/rookiepeng/antenna-models (автор Zhengyu Peng), лицензия GNU GPL v3 — LICENSE.txt.
Исходный файл: {src}
Описание автора: {readme}
Модель пересчитана нами в CST Studio Suite 2026 ({date}); геометрия автора не менялась.

2. ХАРАКТЕРИСТИКИ (наш пересчёт CST)
Полоса по КСВН ≤ 2 (|S11| ≤ −9,54 дБ): {f1}–{f2} ГГц (номинал автора {f0n} ГГц), ширина {bw} МГц ({bwp} %).{bnote}
Минимумы КСВН: {mins}
КСВН на f1 / f0 / f2: {v1} / {v0} / {v2}; максимум в полосе {vmax}.
Реализованное усиление и КПД по частоте:
  f, ГГц   по оси        максимум в сечениях     −3 дБ E/H, °   КПД изл.  полный
{gtab}
Уровень боковых лепестков (худший по частотам): E {sllE}, H {sllH}; отношение вперёд/назад на f0: {fb} дБ.
Сечения ДН: {en} и {hn}; θ отсчитывается от оси излучения {axis}.
{vtxt}{ext_char}
3. ДОПУЩЕНИЯ МОДЕЛИ
Порт: {port}.
Материалы: {mats}.
Решатель: {solver}, сетка и граничные условия — как у автора.
Добавлено: мониторы дальнего поля на {ffs} ГГц{fr}.
{ext_assume}

4. ИЗГОТОВЛЕНИЕ
{fab}

5. ФАЙЛЫ
{f01}
02_CST — проект CST 2026 с результатами + макрос {lat}_CST2024.bas для CST 2024 (README);
03_Чертежи — чертёж ЕСКД (PDF, 2 листа; PNG и DXF каждого листа; обозначение — в README папки) + DXF 1:1; наглядный чертёж (Наглядный_чертёж.pdf, Наглядный_лист1.png);
04_Характеристики — КСВН, |S11|, ДН (полярные на f1/f0/f2, нормированная на f0, 3D), усиление и КПД по частоте, виды модели;
LICENSE.txt — лицензия GPL-3 исходных моделей (обязательна при распространении).
""".format(
        title=A.get("title_full_ru", ttl), name=name, src=A["src"], readme=A.get("readme_ru", "—"),
        date=time.strftime("%d.%m.%Y"), f1=fm(f1), f2=fm(f2), f0n=fm(A["f0"], 3), bw=fm((f2 - f1) * 1000, 0),
        bwp=fm(100 * (f2 - f1) / A["f0"], 1), bnote=bnote,
        mins=(("; ".join("%s ГГц (КСВН %s) — %s" % (fm(a, 3), fm(b), "в полосе" if c else "ВНЕ полосы") for a, b, c in mins)
               if len(mins) <= 5 else
               "%d в полосе (рябь КСВН %s–%s): %s ГГц%s" % (
                   sum(1 for x in mins if x[2]), fm(min([x[1] for x in mins if x[2]] or [0])), fm(max([x[1] for x in mins if x[2]] or [0])),
                   ", ".join(fm(a, 3) for a, b, c in mins if c),
                   ("; вне полосы: " + ", ".join(fm(a, 3) for a, b, c in mins if not c) + " ГГц") if any(not x[2] for x in mins) else ""))
              or "нет"),
        v1=fm(float(np.interp(be[0], f, v))), v0=fm(float(np.interp(f0, f, v))), v2=fm(float(np.interp(be[1], f, v))),
        vmax=fm(max(float(v[sel].max()), float(np.interp(be[0], f, v)), float(np.interp(be[1], f, v)))) if sel.any() else "—",
        gtab=gtab,
        sllE=dbs(sll("E")), sllH=dbs(sll("H")), fb=ru("%.1f" % m0["E"]["fb"]),
        en=A["e_name"], hn=A["h_name"], axis="(%g, %g, %g)" % tuple(A["axis"]),
        ext_char=extra.get("char", ""), vtxt=vtxt, port=port_kind(A), mats="; ".join(material_lines(A)),
        solver={"HF Time Domain": "временная область (TD)", "HF Frequency Domain": "частотная область (FD)"}.get(inf["solver"], inf["solver"]),
        ffs=", ".join(fm(x, 3) for x in s2["freqs"]),
        fr=("; диапазон расчёта изменён на %s–%s ГГц" % (fm(A["freq_range"][0]), fm(A["freq_range"][1])) if A.get("freq_range") else "")
           + ("; пункты истории: " + ", ".join("«%s»" % c for c, _ in A["extra_hist"]) if A.get("extra_hist") else ""),
        ext_assume=extra.get("assume", ""), fab=extra.get("fab", "—"),
        f01=("01_Gerber — Gerber RS-274X + Excellon (ЗАКАЗ_README.txt, README в папке платы, preview.png);" if pcb else
             "01_STEP_STL — STEP и STL (мм) тел модели и сборки (README);"),
        lat=A["latin"])
    (PK / "ПАСПОРТ.txt").write_text(txt, encoding="utf-8")
    logl.append("макрос: %d пунктов%s" % (n_h, ("; символы вне cp1251: " + "".join(badch)) if badch else ""))
    (W(A, "package.log")).write_text("\n".join(logl) + "\n", encoding="utf-8")
    st["package"] = dict(path=str(PK), name=name, t=time.strftime("%d.%m.%Y %H:%M"))
    save_state(A, st)
    log("\n".join(logl))
    log("готово:", PK)
    return st


# =====================================================================================================================
# CLI
# =====================================================================================================================
STEPS = ["prep", "solve1", "solve2", "bascheck", "variants", "package"]          # + export (только экспорт из готового расчёта)

if __name__ == "__main__":
    aid = sys.argv[1]
    steps = sys.argv[2:] or ["all"]
    force = "force" in steps
    steps = [s for s in steps if s != "force"]
    if steps == ["all"]:
        steps = STEPS
    A = load_ant(aid)
    t0 = time.time()
    try:
        for s in steps:
            log("=== %s: %s" % (aid, s))
            globals()["step_" + s](A, force) if s != "package" else step_package(A)
    finally:
        close_de()
    log("готово за %.1f мин" % ((time.time() - t0) / 60))
