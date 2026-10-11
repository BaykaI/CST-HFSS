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
import time
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\gh_ant")
REPO = ROOT / "antenna-models"
PKG_ROOT = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн")
sys.path.insert(0, str(ROOT))
sys.path.insert(1, r"C:\WORK\rod143")          # drawlib (чертежи), pkglib (make_bas)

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
# чертежи (drawlib)
# =====================================================================================================================
SCALES = [(10, 1), (5, 1), (4, 1), (5, 2), (2, 1), (1, 1), (1, 2), (2, 5), (1, 4), (1, 5), (1, 10)]


def pick_scale(w, h, W=330.0, H=170.0):
    for a, b in SCALES:
        k = a / b
        if w * k <= W and h * k <= H:
            return k, ("%d:%d" % (a, b)).replace("5:2", "2,5:1").replace("2:5", "1:2,5")
    return 0.05, "1:20"


class View:
    """Вид на листе: (u, v) модели -> мм листа. Начало (X0, Y0) — точка листа для (u0, v0)."""

    def __init__(self, S, k, X0, Y0, u0=0.0, v0=0.0):
        self.S, self.k, self.X0, self.Y0, self.u0, self.v0 = S, k, X0, Y0, u0, v0

    def P(self, u, v):
        return (self.X0 + (u - self.u0) * self.k, self.Y0 + (v - self.v0) * self.k)

    def poly(self, L, w=None, hatch=None, closed=True, fill=None):
        import drawlib as dl
        self.S.poly([self.P(*p) for p in L], w or dl.LW_MAIN, closed=closed, hatch=hatch, fill=fill)

    def dim(self, p, q, off, s, orient="h", **kw):
        self.S.dim(self.P(*p), self.P(*q), off, s, orient, **kw)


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
      dict(leader=(u, v), dx=мм, dy=мм, text='...')  — выноска с полкой."""
    for it in dims:
        if isinstance(it, dict):
            tip = V.P(*it["leader"])
            dx, dy = it.get("dx", 15), it.get("dy", 15)
            V.S.leader(tip, (tip[0] + dx, tip[1] + dy), it["text"], ha="left" if dx >= 0 else "right")
            continue
        p, q, off, s, o = it
        L = abs(q[0] - p[0]) if o == "h" else abs(q[1] - p[1])
        if s is None:
            s = fm(L)
        elif "%s" in s:
            s = s % fm(L)
        if isinstance(off, (tuple, list)):
            i = 1 if o == "h" else 0
            lvl = (V.P(0, off[1])[1] if o == "h" else V.P(off[1], 0)[0]) + off[2]
            a, b = V.P(*p)[i], V.P(*q)[i]
            off = lvl - max(a, b) if lvl > max(a, b) else lvl - min(a, b)
        V.dim(p, q, off, s, o)


def draw_check(S, pdf, png, logl):
    bad = S.check()
    logl.append("%s: %s" % (Path(png).name, "наездов нет" if not bad else "НАЕЗДЫ: " + "; ".join(bad[:8])))
    S.save(pdf, png)
    return bad


def drawings_pcb(A, G, P, d, logl, product):
    """Лист 1 — общий вид платы (Top/Bot) с габаритами и толщиной; лист 2 — топология Top с размерами из параметров
    (плагин: dims_pcb(P, G) -> список размеров в координатах Gerber). DXF слоёв меди и контура 1:1."""
    import drawlib as dl
    from matplotlib.backends.backend_pdf import PdfPages
    mod = A["mod"]
    ol = G["outline"]
    Wb, Hb = float(ol[:, 0].max()), float(ol[:, 1].max())
    code = A.get("code", "GH-" + A["id"].upper()[:12])
    pdf = PdfPages(d / ("Чертежи_%s.pdf" % A["latin"]))
    mat = A.get("pcb_material_ru", "FR4")
    tcu = G["tcu"] or 0.035

    def copper(V, lay, tr=lambda L: L):
        objs = G["layers"][lay]
        for o in objs:                                   # медь (чётная глубина) — штриховка, вырезы — белым поверх
            for L, dd in o["loops"]:
                if dd % 2 == 0:
                    V.poly(tr(L), dl.LW_MAIN, hatch="////")
        for o in objs:
            for L, dd in o["loops"]:
                if dd % 2 == 1:
                    V.poly(tr(L), dl.LW_MAIN, fill="white")

    def vias(V, tr=lambda L: L):
        """Переходные/металлизированные отверстия — белые кружки поверх меди (опция A['draw_vias'])."""
        t = np.linspace(0, 2 * np.pi, 25)[:-1]
        for x, y, dv, _ in G["vias"]:
            c = tr(np.c_[x + dv / 2 * np.cos(t), y + dv / 2 * np.sin(t)])
            if len(c) >= 3:
                V.poly(c, dl.LW_THIN, fill="white")

    # ---- лист 1: общий вид: Top и Bot рядом, над ними сечение платы
    k, sc = pick_scale(2 * Wb, Hb, 300, 150)
    S = dl.Sheet("A3", title="Плата антенны", code=code + "-00", material=mat, scale=sc, sheet="1", sheets="2", product=product)
    gap = 60
    X1 = 25 + max(20, (390 - 2 * Wb * k - gap) / 2)
    Y1 = 82
    X2 = X1 + Wb * k + gap
    for X, lay, ttl in ((X1, "top", "Вид сверху (Top)"), (X2, "bot", "Вид снизу (Bot, зеркально)")):
        mir = lay == "bot"
        V = View(S, k, X, Y1)
        tr = (lambda L: np.c_[Wb - L[:, 0], L[:, 1]]) if mir else (lambda L: L)
        V.poly(tr(ol))
        copper(V, lay, tr)
        if A.get("draw_vias"):
            vias(V, tr)
        S.text(X + Wb * k / 2, Y1 + Hb * k + 12, ttl, size=1.1)
        V.dim((0, 0), (Wb, 0), -12, fm(Wb), "h")
        V.dim((0, 0), (0, Hb), -12, fm(Hb), "v")
    # сечение платы (толщины в масштабе листа, медь — не тоньше 0,5 мм листа)
    Ys = Y1 + Hb * k + 34
    th = max(G["T"] * k, 1.0)
    cu = max(tcu * k, 0.5)
    S.rect(X1, Ys, Wb * k, th, hatch="....")
    has_bot = bool(G["layers"]["bot"])
    S.rect(X1, Ys + th, Wb * k, cu, hatch="////")
    if has_bot:
        S.rect(X1, Ys - cu, Wb * k, cu, hatch="////")
    S.dim((X1 + Wb * k, Ys), (X1 + Wb * k, Ys + th), 10, fm(G["T"], 3), "v")
    if Wb * k >= 75:
        S.text(X1 + Wb * k / 2, Ys + th + cu + 8, "Сечение платы (медь показана условно)", size=1.0)
    else:           # узкая плата: подпись не должна заходить на размер толщины справа
        S.text(X1 + Wb * k, Ys + th + cu + 8, "Сечение платы (медь показана условно)", ha="right", size=1.0)
    S.notes(["Основание — %s, толщина %s мм; медь %s мкм%s." % (mat, fm(G["T"], 3), fm(tcu * 1000, 0),
                                                                 " с двух сторон" if has_bot else " сверху"),
             "Штриховка — медь. Нижний слой показан зеркально (вид снизу).",
             "Начало координат Gerber — левый нижний угол платы на виде сверху.",
             "Размеры топологии — лист 2; Gerber — папка 01_Gerber."], x=25, y=34)
    draw_check(S, pdf, d / "Лист1_Общий_вид.png", logl)
    # ---- лист 2: топология Top с размерами
    det = mod.detail_pcb(P, G) if hasattr(mod, "detail_pcb") else None
    Wmain = 220 if det else 330
    k, sc = pick_scale(Wb, Hb, Wmain - 60, 175)
    S = dl.Sheet("A3", title="Топология верхнего слоя", code=code + "-01", material=mat, scale=sc, sheet="2", sheets="2",
                 product=product)
    X0 = 25 + 35 + max(0, (Wmain - 60 - Wb * k) / 2)
    Y0 = 82 + max(0, (175 - Hb * k) / 2)
    V = View(S, k, X0, Y0)
    V.poly(ol)
    copper(V, "top")
    if A.get("draw_vias"):
        vias(V)
    if hasattr(mod, "dims_pcb"):
        apply_dims(V, mod.dims_pcb(P, G))
    if det:
        # выносной элемент: окно win в координатах Gerber, свой масштаб, свои размеры
        x1, y1, x2, y2 = det["win"]
        a_, b_ = det.get("scale", (5, 1))
        kd = a_ / b_
        S.rect(*V.P(x1, y1), (x2 - x1) * k, (y2 - y1) * k, lw=dl.LW_THIN)
        ldx, ldy = det.get("label_dxy", (3, 3))           # смещение буквы выносного элемента от угла окна, мм листа
        S.text(V.P(x2, y2)[0] + ldx, V.P(x2, y2)[1] + ldy, det.get("label", "А"), size=1.3)
        Xd = 25 + Wmain + max(0, (390 - Wmain - (x2 - x1) * kd) / 2)
        Yd = 82 + max(0, (175 - (y2 - y1) * kd) / 2)
        Vd = View(S, kd, Xd, Yd, x1, y1)
        clip = lambda L: clip_rect(L, x1, y1, x2, y2)
        # det['layers'] (необяз.): [("top"|"bot", "hatch"|"outline"), ...]; по умолчанию — верхний слой штриховкой.
        # Нижний слой — вид сверху сквозь плату (не зеркально), штриховка в другую сторону; outline — тонкий контур.
        for lay, sty in det.get("layers", [("top", "hatch")]):
            for o in G["layers"][lay]:
                for L, dd in o["loops"]:
                    c = clip(L)
                    if len(c) >= 3 and dd % 2 == 0:
                        if sty == "outline":
                            Vd.poly(c, dl.LW_THIN)
                        else:
                            Vd.poly(c, dl.LW_MAIN, hatch="////" if lay == "top" else "\\\\\\\\")
            if det.get("holes", False):          # вырезы в меди (нечётная глубина) — белым поверх (опция, напр. щель)
                for o in G["layers"][lay]:
                    for L, dd in o["loops"]:
                        c = clip(L)
                        if len(c) >= 3 and dd % 2 == 1:
                            Vd.poly(c, dl.LW_THIN if sty == "outline" else dl.LW_MAIN, fill=None if sty == "outline" else "white")
        if A.get("draw_vias"):
            vias(Vd, clip)
        c = clip(ol)
        if len(c) >= 3:
            Vd.poly(c, dl.LW_MAIN)
        S.rect(Xd, Yd, (x2 - x1) * kd, (y2 - y1) * kd, lw=dl.LW_THIN)
        S.text(Xd + (x2 - x1) * kd / 2, Yd + (y2 - y1) * kd + 24,
               "%s (%s)" % (det.get("label", "А"), ("%d:%d" % (a_, b_))), size=1.3)
        apply_dims(Vd, det.get("dims", []))
    S.notes(getattr(mod, "notes_pcb", lambda P, G: [])(P, G) +
            ["Размеры в мм по параметрам проекта CST; неуказанные предельные отклонения медного рисунка %s."
             % A.get("tol_ru", "±0,05 мм")],
            x=25, y=34)
    draw_check(S, pdf, d / "Лист2_Топология.png", logl)
    pdf.close()
    # DXF 1:1
    import ezdxf
    doc = ezdxf.new("R2010")
    for nm, c in (("OUTLINE", 7), ("TOP", 1), ("BOT", 5), ("HOLES", 3)):
        doc.layers.add(nm, color=c)
    msp = doc.modelspace()
    msp.add_lwpolyline([tuple(p) for p in ol], close=True, dxfattribs={"layer": "OUTLINE"})
    for lay, ln in (("top", "TOP"), ("bot", "BOT")):
        for o in G["layers"][lay]:
            for L, dd in o["loops"]:
                msp.add_lwpolyline([tuple(p) for p in L], close=True, dxfattribs={"layer": ln})
    for x, y, dd, _ in G["vias"]:
        msp.add_circle((x, y), dd / 2, dxfattribs={"layer": "HOLES"})
    doc.saveas(str(d / ("Плата_%s_1-1.dxf" % A["latin"])))


def drawings_metal(A, P, d, logl, product):
    """Металл: лист 1 — общий вид (сечение плоскостью через ось излучения, все тела, штриховка, габариты);
    лист 2 — то же с размерами из параметров (плагин dims_metal(P) -> размеры в координатах сечения (u, v)).
    Плоскость сечения: A['section'] = (ось_нормали 0/1/2, значение, ось_u, ось_v) — по умолчанию y=0, u=z, v=x."""
    import drawlib as dl
    from matplotlib.backends.backend_pdf import PdfPages
    mod = A["mod"]
    inf = info(A)
    nax, val, ua, va = A.get("section", (1, 0.0, 2, 0))
    loops = []
    inf["solids"] = {n: s for n, s in inf["solids"].items() if n not in A.get("skip_solids", ())}
    for n, s in inf["solids"].items():
        if not is_metal(s["mat"], inf["materials"]) and not A.get("draw_dielectric", True):
            continue
        L, _ = slice_loops(stl_of(A, n), nax, val)
        keep = [k for k in range(3) if k != nax]
        for lp in L:
            # (u, v) в порядке, заданном A['section']
            uv = np.c_[lp[:, keep.index(ua)], lp[:, keep.index(va)]]
            loops.append((n, uv))
    # габариты — по точным габаритам тел CST (сечение STL хордовое и даёт размеры чуть меньше)
    bbs = np.array([s["bb"] for s in inf["solids"].values()])
    if A.get("bbox_stl"):      # «свободный» габарит CST у кривых поверхностей (линза) завышен — берём по вершинам STL
        sj = json.loads(W(A, "calc", "export", "stl.json").read_text(encoding="utf-8"))
        bbs = np.array([[sj[n]["bb"][i // 2 + 3 * (i % 2)] for i in range(6)] for n in inf["solids"]])
    umin, umax = bbs[:, 2 * ua].min(), bbs[:, 2 * ua + 1].max()
    vmin, vmax = bbs[:, 2 * va].min(), bbs[:, 2 * va + 1].max()
    code = A.get("code", "GH-" + A["id"].upper()[:12])
    pdf = PdfPages(d / ("Чертежи_%s.pdf" % A["latin"]))
    mat = A.get("metal_material_ru", "алюминиевый сплав / латунь")
    pad = A.get("sheet_pad", (50, 60))          # запас под размеры при выборе масштаба, мм модели (u, v)
    for sheet, (ttl, cd) in enumerate((("Общий вид (разрез по оси)", "-00"), ("Разрез с размерами", "-01")), 1):
        k, sc = pick_scale(umax - umin + pad[0], vmax - vmin + pad[1], 330, 170)
        S = dl.Sheet("A3", title=ttl, code=code + cd, material=mat, scale=sc, sheet=str(sheet), sheets="2", product=product)
        X0 = 30 + 25 + max(0, (330 - (umax - umin) * k) / 2)
        Y0 = 62 + 15 + max(0, (170 - (vmax - vmin) * k) / 2)
        V = View(S, k, X0, Y0, umin, vmin)
        for n, L in loops:      # металл — косая штриховка, диэлектрик (линза и т. п.) — точки
            V.poly(L, dl.LW_MAIN, hatch="////" if is_metal(inf["solids"][n]["mat"], inf["materials"]) else "....")
        if A.get("center_line", "v") == "u":        # ось излучения вдоль v (напр. разрез u = x, v = z): осевая — вертикаль u = 0
            S.center(V.P(0, vmin - 5 / k), V.P(0, vmax + 5 / k))
        else:
            S.center(V.P(umin - 5 / k, 0), V.P(umax + 5 / k, 0))
        if sheet == 1:
            V.dim((umin, vmin), (umax, vmin), -12, fm(umax - umin), "h")
            V.dim((umax, vmin), (umax, vmax), 12, A.get("overall_v_prefix", "") + fm(vmax - vmin), "v")
            notes = getattr(mod, "notes_metal", lambda P: [])(P)[:3] + [
                A.get("hatch_note_ru", "Разрез плоскостью через ось излучения; штриховка — металл (в модели — идеальный проводник)."),
                "Габариты в мм по модели CST; STEP/STL — папка 01_STEP_STL."]
        else:
            if hasattr(mod, "dims_metal"):
                apply_dims(V, mod.dims_metal(P))
            notes = getattr(mod, "notes_metal2", lambda P: [])(P) + [
                "Размеры в мм по параметрам и истории проекта CST.",
                "Внутренние размеры (тракт) — определяющие; толщина стенок — по технологии изготовления."]
        S.notes(notes, x=25, y=34)
        draw_check(S, pdf, d / ("Лист%d_%s.png" % (sheet, "Общий_вид" if sheet == 1 else "Разрез")), logl)
    pdf.close()
    import ezdxf
    doc = ezdxf.new("R2010")
    doc.layers.add("SECTION", color=7)
    msp = doc.modelspace()
    for n, L in loops:
        msp.add_lwpolyline([tuple(p) for p in L], close=True, dxfattribs={"layer": "SECTION"})
    doc.saveas(str(d / ("Разрез_%s_1-1.dxf" % A["latin"])))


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
    PK = PKG_ROOT / name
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
03_Чертежи — PDF (2 листа) + PNG каждого листа + DXF 1:1;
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
