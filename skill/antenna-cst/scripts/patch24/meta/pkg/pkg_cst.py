# -*- coding: utf-8 -*-
"""Папка 02_CST пакета «антенна с метаповерхностью» (лабораторная работа, МГТУ.464656.544).

Для каждой МП из набора (и для патча без МП, base_tag) кладёт в 02_CST
  <имя>.cst + папку <имя>      копия проекта CST 2026 runs/<tag> с результатами, без служебных файлов
                               (*.lok, Temp, SolCoef*, FieldSetFile*), пофайловая сверка с исходником и объём;
  <имя>_build_CST2024.bas      макрос для CST 2024 и новее, строит модель с нуля: патч целиком как в
                               thick_fr4\\make_bas.py (patchlib.build), история МП из mslib.ms_vba с параметрами
                               варианта (у МП из двух или трёх плат все платы: компоненты msl, ms, mst), порт, мониторы и зонды
                               дальнего поля, сетка, решатель TD;
и README.txt по-русски: состав (у каждого проекта плата или обе платы МП, полоса расчёта, мониторы, сетка), модель
(крепление на втулках и винтах как в паспорте, в модели не учтено), как открыть, происхождение (только программа и
даты расчётов). Метки расчётов и пути пишутся только в отчёт --report вне пакета; README проверяется на служебные
сведения, тире и КСВН (ошибка). Описание плат и сверка параметров набора с расчётом берутся из pkg_mpdata (размеры с
точностью GEOM_TOL: при мелком отличии макрос строится по расчёту, README называет отличие).

  pkg_cst.py <kit.json> <папка 02_CST> [--mesh project|fine|coarse] [--no-base] [--allow-mismatch]
             [--max-mb 100] [--ignore ШАБЛОН ...] [--report отчёт.json]

kit.json: {"items": [{"key": "МП-1", "title": "широкополосная", "tag": "c4_c3_t08",
                      "designation": "МГТУ.758754.541", "execution": "", "params": {...}}, ...],
           "base_tag": "b0"}
  необязательно: у пункта "cst_name" (имя проекта, иначе <key>_<title>) и "run_dir" (папка расчёта, иначе
  C:\\WORK\\patch24\\meta\\runs\\<tag>), у набора "assembly" (иначе МГТУ.464656.544).
params - как runs/<tag>/metrics.json params (полный словарь или только параметры МП): полный набор собирается как
в mslib.run_ms (PL.DEFAULT + BASE + MS_DEFAULT + params, параметры патча всегда из final_air.json).
Частоты мониторов берутся из runs/<tag>/data.npz, сетка из metrics.json (ключ --mesh меняет её в макросе).
Макрос без кириллицы (ASCII), CRLF; ускорение на видеокарте в нём по флагу useGPU (по умолчанию выключено).

Проверки (CST не запускается): параметры набора = параметры расчёта, патч в расчёте = изготовленный, геометрия МП
(check_geom); макрос ASCII и CRLF, кавычки, Sub/End Sub, If/End If, никаких строк кроме ожидаемых, разбор макроса
обратно в шаги истории и сравнение с ожидаемыми, в каждом шаге With/End With и методы внутри With, логические
значения только "True"/"False" в кавычках, все имена в выражениях определены через StoreParameter, нет следов
Python (None, nan, inf, numpy, скобки), материалы и тела определены до использования, число колец; шаги и
параметры = ModelHistory.json и Parameters.json исходного проекта (то, что CST 2026 уже исполнил).
Код выхода 0 - ошибок нет, 2 - есть ошибки (список в конце вывода и в отчёте)."""
import argparse
import json
import math
import os
import re
import shutil
import sys
import textwrap
import time
from fnmatch import fnmatch
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, r"C:\WORK\patch24\meta")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mslib as M  # noqa: E402
import pkg_mpdata as D  # noqa: E402  (описание плат, крепление, сверка параметров набора с расчётом)

PL = M.PL
RUNS = M.ROOT / "runs"
ASSEMBLY = "МГТУ.464656.544"
PATCH_DES = "МГТУ.464656.281"
IGNORE = ["*.lok", "Temp", "SolCoef*", "FieldSetFile*"]
DROP_FILES = ("Result/output.txt", "Result/output.json")   # журнал окна сообщений CST с путём и меткой расчёта:
                                                           # из копий удаляется, CST пишет его заново при расчёте
MAX_MB = 100.0
VAR = "sHist"                       # строковая переменная макроса (не совпадает ни с одним параметром CST)
GPU_CAP = "gpu"
GPU_CODE = 'With Solver\n.HardwareAcceleration "True"\n.MaximumNumberOfGPUs "1"\nEnd With'   # как в mslib.run_ms
RESERVED = {"short", "rnd", "mesh", "wcs", "ds", "lr", "sgn"}   # занятые имена параметров CST (грабли CST)
EN_TITLE = {"широкополосная": "wideband", "направленная": "directive", "перестройка частоты": "frequency tuning",
            "перестраиваемая": "frequency tuning", "поляризационная": "polarization converter"}
TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
              ["a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t", "u",
               "f", "kh", "ts", "ch", "sh", "shch", "", "y", "", "e", "yu", "ya"]))


def tr(s):
    """Транслитерация в ASCII (заголовки макроса)."""
    out = []
    for ch in str(s):
        lo = ch.lower()
        if lo in TR:
            t = TR[lo]
            out.append(t.capitalize() if ch != lo and t else t)
        else:
            out.append({"–": "-", "—": "-", "×": "x", "°": " deg", "ε": "eps", "⌀": "D", "≤": "<=", "≥": ">="}.get(ch, ch))
    res = "".join(out)
    return res.encode("ascii", "replace").decode("ascii")


def des_ascii(d):
    return tr(d.replace("МГТУ", "MGTU").replace("СБ", "SB"))


def ru(v, nd=1):
    """Число с десятичной запятой."""
    return ("%.*f" % (nd, v)).replace(".", ",")


def ru_g(v):
    """Число без лишних нулей, с запятой (2,425; 3; 0,8)."""
    s = ("%.4f" % float(v)).rstrip("0").rstrip(".")
    return s.replace(".", ",")


def en_g(v):
    return ("%.4f" % float(v)).rstrip("0").rstrip(".")


def en1(v):
    """Толщины и высоты: не меньше одного знака после точки (5.0, 0.8, 1.55)."""
    v = float(v)
    return "%.1f" % v if abs(v * 10 - round(v * 10)) < 1e-9 else en_g(v)


def ru1(v):
    return en1(v).replace(".", ",")


def safe_name(s):
    s = re.sub(r'[<>:"/\\|?*]+', "", str(s)).strip()
    return re.sub(r"\s+", "_", s)


# ============================================================ параметры и шаги истории
def full_params(p):
    """Полный набор параметров как в mslib.run_ms."""
    full = dict(PL.DEFAULT)
    full.update(M.BASE)
    full.update(M.MS_DEFAULT)
    full.update(p or {})
    for k in M.PATCH_KEYS:
        full[k] = M.BASE[k]
    return full


class _Rec:
    """Подставной проект: собирает то, что patchlib.build отдал бы CST (как в thick_fr4\\make_bas.py)."""

    def __init__(self):
        self.steps = []
        rec = self

        class _S:
            def execute_vba_code(self, code, timeout=None):
                rec.steps.append(("params", code))

        class _H:
            def add_to_history(self, cap, code):
                rec.steps.append((cap, code))

        self.schematic, self.model3d = _S(), _H()


def model_steps(full, mesh, ff_freqs):
    """-> (параметры [(имя, значение)], шаги [{cap, code: [строки], opt}]) в том порядке, в каком их строил run_ms."""
    rec = _Rec()
    PL.build(rec, {k: v for k, v in full.items() if k in PL.DEFAULT or k in M.BASE}, mesh=mesh, probes=True,
             ff_freqs=ff_freqs)
    params, steps = [], []
    for cap, code in rec.steps:
        if cap == "params":
            for ln in code.splitlines():
                mm = re.match(r'\s*StoreParameter\s+"([^"]+)",\s*"([^"]*)"\s*$', ln)
                if mm:
                    params.append((mm.group(1), mm.group(2)))
            continue
        steps.append(dict(cap=cap, code=code.splitlines(), opt=False))
    if full.get("ms"):
        steps.append(dict(cap="metasurface", code=M.ms_vba(full).splitlines(), opt=False))
    steps.append(dict(cap=GPU_CAP, code=GPU_CODE.splitlines(), opt=True))     # в макросе по флагу useGPU
    return params, steps


# ============================================================ описание МП
def ms_geom(full):
    """Сводка по рисунку колец для заголовка макроса и README."""
    am = float(full["am"])
    amy = float(full.get("amy") or am)
    pm = float(full["pm"])
    pmy = float(full.get("pmy") or pm)
    N = int(full["Nm"])
    rings = M.ring_polys(full)
    nh = dict(full, hcut=0)
    n_noh = len(M.ring_polys(nh))
    removed_cut = N * N - n_noh if float(full.get("cscale") or 0) <= 0 else 0
    removed_hole = n_noh - len(rings)
    # где убраны (или уменьшены) кольца среза решётки: по знаку x*y центров убранных ячеек
    diag = ""
    ccut = int(full.get("ccut") or 0)
    if ccut > 0:
        th = math.radians(float(full.get("rot") or 0.0))
        c, s = math.cos(th), math.sin(th)
        sx = []
        for i in range(N):
            for j in range(N):
                if (N - 1 - i) + j < ccut or i + (N - 1 - j) < ccut:
                    x0, y0 = (i - (N - 1) / 2) * pm, (j - (N - 1) / 2) * pmy
                    x, y = x0 * c - y0 * s, x0 * s + y0 * c
                    sx.append(np.sign(round(x * y, 6)))
        if sx and all(v < 0 for v in sx):
            diag = "patch"
        elif sx and all(v > 0 for v in sx):
            diag = "other"
        else:
            diag = "mixed"
    return dict(N=N, am=am, amy=amy, pm=pm, pmy=pmy, wm=float(full["wm"]), cm=float(full.get("cm") or 0),
                rot=float(full.get("rot") or 0), ccut=ccut, cscale=float(full.get("cscale") or 0),
                n=len(rings), removed_cut=removed_cut, removed_hole=removed_hole, diag=diag,
                round=int(full.get("ms_shape") or 0) == 1, top=float(full.get("ms_side", 1)) > 0,
                Sm=float(full["Sm"]), tm=float(full["tm"]), gm=float(full["gm"]),
                eps=float(full["eps_m"]), tand=float(full["tand_m"]))


def plural(n, forms):
    """1 кольцо, 2 кольца, 5 колец."""
    n = abs(int(n))
    if n % 10 == 1 and n % 100 != 11:
        return forms[0]
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return forms[1]
    return forms[2]


def rot_matters(g):
    """Поворот рисунка стоит упоминать, если он не сводится к переносу среза решётки на другую диагональ."""
    sym = (not g["round"]) and g["amy"] == g["am"] and g["pmy"] == g["pm"] and g["cm"] <= 0
    return bool(g["rot"]) and not (sym and abs(g["rot"] / 90 - round(g["rot"] / 90)) < 1e-9)


def ms_text_en(g):
    if g["N"] == 1 and g["n"] == 1 and not g["round"] and abs(g["am"] - g["amy"]) < 1e-9:     # одно квадратное кольцо
        t = "one copper square ring %s x %s mm, strip %s mm, centred on the board" % (en_g(g["am"]), en_g(g["am"]),
                                                                                     en_g(g["wm"]))
        if g["cm"] > 0:
            t += ", corners cut %s mm" % en_g(g["cm"])
        return t + ", %s side" % ("top" if g["top"] else "bottom (facing the patch)")
    if g["N"] == 1 and g["n"] == 1 and not g["round"]:     # одно кольцо (петля)
        a, b = max(g["am"], g["amy"]), min(g["am"], g["amy"])
        t = "one copper rectangular loop %s x %s mm, strip %s mm" % (en_g(a), en_g(b), en_g(g["wm"]))
        if g["cm"] > 0:
            t += ", corners cut %s mm" % en_g(g["cm"])
        r = g["rot"] % 180.0
        if (abs(r - 45) < 1e-6 and g["am"] >= g["amy"]) or (abs(r - 135) < 1e-6 and g["am"] < g["amy"]):
            t += ", along the long patch diagonal (without corner cuts)"
        elif g["rot"]:
            t += ", rotated %s deg" % en_g(g["rot"])
        return t + ", %s side" % ("top" if g["top"] else "bottom (facing the patch)")
    if g["round"]:
        sz = "round rings D%s mm" % en_g(g["am"])
    elif g["amy"] != g["am"]:
        sz = "rectangular rings %s x %s mm" % (en_g(g["am"]), en_g(g["amy"]))
    else:
        sz = "square rings %s x %s mm" % (en_g(g["am"]), en_g(g["am"]))
    pit = en_g(g["pm"]) if g["pmy"] == g["pm"] else "%s x %s" % (en_g(g["pm"]), en_g(g["pmy"]))
    t = "%d copper %s, width %s mm, pitch %s mm, %d x %d grid" % (g["n"], sz, en_g(g["wm"]), pit, g["N"], g["N"])
    if g["ccut"] > 0:
        where = {"patch": " on the patch-cut diagonal", "other": " on the other diagonal"}.get(g["diag"], "")
        if g["cscale"] > 0:
            t += ", corner rings%s scaled by %s" % (where, en_g(g["cscale"]))
        else:
            t += " without %d corner rings%s" % (g["removed_cut"], where)
    if g["removed_hole"]:
        t += ", %d rings removed at the spacers" % g["removed_hole"]
    if g["cm"] > 0:
        t += ", ring corners cut %s mm" % en_g(g["cm"])
    if rot_matters(g):
        t += ", pattern rotated %s deg" % en_g(g["rot"])
    t += ", %s side" % ("top" if g["top"] else "bottom (facing the patch)")
    return t


def ms_text_ru(g):
    if g["round"]:
        sz = "круглые ⌀%s мм" % ru_g(g["am"])
    elif g["amy"] != g["am"]:
        sz = "прямоугольные %s × %s мм" % (ru_g(g["am"]), ru_g(g["amy"]))
    else:
        sz = "квадратные %s × %s мм" % (ru_g(g["am"]), ru_g(g["am"]))
    pit = ru_g(g["pm"]) if g["pmy"] == g["pm"] else "%s × %s" % (ru_g(g["pm"]), ru_g(g["pmy"]))
    t = "Кольца медные %s, ширина %s мм, шаг %s мм, сетка %d × %d" % (sz, ru_g(g["wm"]), pit, g["N"], g["N"])
    if g["ccut"] > 0:
        where = {"patch": " у углов на диагонали срезов патча", "other": " у углов на другой диагонали"}.get(g["diag"], "")
        if g["cscale"] > 0:
            t += ", угловые кольца%s уменьшены в %s раза" % (where, ru_g(1 / g["cscale"]))
        else:
            t += " без %d %s%s" % (g["removed_cut"], plural(g["removed_cut"], ("углового кольца", "угловых колец",
                                                                               "угловых колец")), where)
    if g["removed_hole"]:
        t += ", у стоек убрано ещё %d %s" % (g["removed_hole"], plural(g["removed_hole"], ("кольцо", "кольца", "колец")))
    if g["cm"] > 0:
        t += ", углы колец срезаны на %s мм" % ru_g(g["cm"])
    if rot_matters(g):
        t += ", рисунок повёрнут на %s°" % ru_g(g["rot"])
    t += ". Всего %d %s на %s стороне платы." % (g["n"], plural(g["n"], ("кольцо", "кольца", "колец")),
                                                 "верхней" if g["top"] else "нижней (к патчу)")
    return t


# ============================================================ макрос
def q(s):
    return '"' + s.replace('"', '""') + '"'


def bas_header(it, full, steps, params, mesh, same, gpu_src):
    """Заголовок макроса (ASCII, по-английски): антенна, патч, плата (платы) МП, как запустить. Без меток расчётов."""
    P = full
    hdr = []
    boards = D.board_params(full) if full.get("ms") else []
    if it.get("base"):
        hdr.append("Patch 2.45 GHz RHCP alone, without metasurface (%s): reference model for comparison" % des_ascii(PATCH_DES))
    else:
        title = EN_TITLE.get(str(it.get("title", "")).strip().lower(), tr(it.get("title", "")))
        if len(boards) > 1:
            en_nm = {1: [""], 2: ["lower", "upper"], 3: ["lower", "middle", "upper"]}.get(len(boards), [])
            dl = ["%s (%s)" % (des_ascii(it.get(D.DES_KEY[role]) or ""), nm_) for (role, _), nm_ in zip(boards, en_nm)]
            des = "MS boards " + (", ".join(dl[:-1]) + " and " + dl[-1])
        else:
            des = "MS board %s" % des_ascii(it.get("designation", ""))
        hdr.append('Antenna 2.45 GHz RHCP with ring metasurface %s "%s" (%s%s, %s)' % (
            tr(it["key"]), title, des_ascii(it.get("assembly") or ASSEMBLY), tr(it.get("execution") or ""), des))
    hdr.append("Patch, nominal 40.1 mm variant (%s, the variant of the built sample is not established): ground "
               "board FR4 %s mm," % (des_ascii(PATCH_DES), en1(P["hb"])))
    hdr.append("  air %s mm, patch board FR4 %s mm (patch copper at h = %s mm)," % (
        en1(P["ga"]), en1(P["td"]), en1(P["h"])))
    hdr.append("  patch %s x %s mm, corners cut %s mm, center short, feed disc D%s mm, SMA + %s mm coax to the port." % (
        en_g(P["Lx"]), en_g(P["Ly"]), en_g(P["c"]), en_g(2 * P["rd"]), en_g(P["Lcx"])))
    en_names = {1: [""], 2: ["lower", "upper"], 3: ["lower", "middle", "upper"]}.get(len(boards), [""] * len(boards))
    comp = {"low": "msl", "top": "ms", "top2": "mst", "single": "ms"}
    for (role, B), en_ in zip(boards, en_names):
        g = ms_geom(B)
        what = ("Metasurface, %s board (component %s)" % (en_, comp.get(role, "ms"))) if len(boards) > 1 else \
            "Metasurface"
        hdr.append("%s: FR4 %s x %s x %s mm (eps %s, tanD %s), bottom %s mm above the patch copper," % (
            what, en_g(g["Sm"]), en_g(g["Sm"]), en1(g["tm"]), en_g(g["eps"]), en_g(g["tand"]), en1(g["gm"])))
        hdr += ["  " + x for x in textwrap.wrap(ms_text_en(g) + ".", 108, break_on_hyphens=False)]
    if boards:
        hdr.append("Polyamide (nylon) spacers, screws, studs and nuts of the mounting are not modelled.")
    main = [s["cap"] for s in steps if not s["opt"]]
    hdr += ["Usage (CST Studio Suite 2024 or newer): File -> New project (empty, MW & RF & Optical) ->",
            "  Home -> Macros -> Run VBA Macro (or open this file in the VBA editor and press Run).",
            "Builds the full parametric model in the History List: %d parameters, %d history steps" % (len(params), len(main))]
    hdr += ["  " + x for x in textwrap.wrap("(%s)." % ", ".join(main), 108)]
    hdr += ["Then start the solver: Simulation -> Start (Time Domain). Units: mm, GHz, ns.",
            ("Patch dimensions are CST parameters (hand = -1 gives LHCP)." if not full.get("ms") else
             "Patch dimensions are CST parameters; the metasurface is written in numbers (hand = -1 mirrors the patch only)."),
            "Mesh: hexahedral, %d steps per wavelength (near/far), %d per box, ratio limit %d." % (
                mesh["nwl"], mesh["nbox"], mesh["ratio"]),
            "The history steps are identical to the source CST 2026 project in this folder." if same
            else "The source CST 2026 project is in this folder (see the README for differences).",
            "GPU acceleration is off here: set useGPU = True below to add it (the source project ran on a GPU)."
            if gpu_src else "GPU acceleration is off here: set useGPU = True below to add it."]
    return hdr


def make_bas(header, params, steps):
    out = [("' " + h) for h in header]
    out += ["Sub Main()",
            "  Dim %s As String" % VAR,
            "  Dim useGPU As Boolean",
            "  ' True: adds the GPU acceleration step of the TD solver (as in the source project)",
            "  useGPU = False"]
    for n, v in params:
        out.append("  StoreParameter %s, %s" % (q(n), q(v)))
    for st in steps:
        ind = "    " if st["opt"] else "  "
        if st["opt"]:
            out.append("  If useGPU Then")
        out.append(ind + '%s = ""' % VAR)
        for ln in st["code"]:
            out.append(ind + "%s = %s & %s & vbLf" % (VAR, VAR, q(ln)))
        out.append(ind + "AddToHistory %s, %s" % (q(st["cap"]), VAR))
        if st["opt"]:
            out.append("  End If")
    out += ["  Plot.ZoomToStructure", "End Sub"]
    return "\r\n".join(out) + "\r\n"


# ============================================================ статическая проверка макроса
EXPR = {("Material", m) for m in ("Epsilon", "Mue", "TanD", "TanDFreq", "Sigma", "Rho", "Colour")} | \
       {("Brick", m) for m in ("Xrange", "Yrange", "Zrange")} | \
       {("Cylinder", m) for m in ("OuterRadius", "InnerRadius", "Zrange", "Xcenter", "Ycenter", "Segments")} | \
       {("Extrude", m) for m in ("Height", "Twist", "Taper", "Origin", "Uvector", "Vvector", "Point", "LineTo")} | \
       {("Port", m) for m in ("PortNumber", "NumberOfModes", "PolarizationAngle", "ReferencePlaneDistance",
                              "Xrange", "Yrange", "Zrange")} | \
       {("Monitor", "MonitorValue"), ("Probe", "SetPosition1"), ("Probe", "SetPosition2"), ("Probe", "SetPosition3"),
        ("Solver", "SteadyStateLimit"), ("Solver", "NormingImpedance"), ("Solver", "MaximumNumberOfGPUs"),
        ("", "Solver.FrequencyRange")}
BOOL = {("Material", "TanDGiven"), ("Port", "AdjustPolarization"), ("Port", "PortOnBound"),
        ("Port", "ClipPickedPortToBound"), ("Monitor", "ExportFarfieldSource"), ("Monitor", "UseSubvolume")} | \
       {("Solver", m) for m in ("MeshAdaption", "AutoNormImpedance", "CalculateModesOnly", "SParaSymmetry",
                                "StoreTDResultsInCache", "FullDeembedding", "HardwareAcceleration")}
ENUM = {("Units", m) for m in ("Geometry", "Frequency", "Time")} | \
       {(o, m) for o in ("Material", "Brick", "Cylinder", "Extrude", "Port", "Monitor", "Probe")
        for m in ("Reset", "Create", "Name")} | \
       {(o, m) for o in ("Brick", "Cylinder", "Extrude") for m in ("Component", "Material")} | \
       {("Material", "Type"), ("Material", "TanDModel"), ("Cylinder", "Axis"), ("Extrude", "Mode")} | \
       {("Boundary", m) for m in ("Xmin", "Xmax", "Ymin", "Ymax", "Zmin", "Zmax", "Xsymmetry", "Ysymmetry", "Zsymmetry")} | \
       {("Port", m) for m in ("Label", "Coordinates", "Orientation")} | \
       {("Monitor", "Domain"), ("Monitor", "FieldType")} | \
       {("Probe", m) for m in ("AutoLabel", "Field", "SetCoordinateSystemType", "Orientation", "Origin")} | \
       {("Mesh", "MeshType"), ("Mesh", "SetCreator"), ("MeshSettings", "SetMeshType"), ("MeshSettings", "Set")} | \
       {("Solver", m) for m in ("Method", "CalculationType", "StimulationPort", "StimulationMode")} | \
       {("", "Solid.Subtract"), ("", "Solid.Insert"), ("", "ChangeSolverType")}
FUNCS = {"pi", "sin", "cos", "tan", "atn", "sqr", "abs", "exp", "log"}
BUILTIN_MAT = {"PEC", "Vacuum", "Air"}
TOK = re.compile(r"\s*(?:(\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)|([A-Za-z_]\w*)|([-+*/^()]))")
PH = "\x01"


def split_vba(line):
    """Строка VBA -> (скелет, где литералы заменены на \\x01k\\x01 и отброшен комментарий, [литералы])."""
    lits, sk, i, n = [], [], 0, len(line)
    while i < n:
        ch = line[i]
        if ch == '"':
            j, buf = i + 1, []
            while True:
                if j >= n:
                    raise ValueError("незакрытая кавычка")
                if line[j] == '"':
                    if j + 1 < n and line[j + 1] == '"':
                        buf.append('"')
                        j += 2
                        continue
                    break
                buf.append(line[j])
                j += 1
            sk.append("%s%d%s" % (PH, len(lits), PH))
            lits.append("".join(buf))
            i = j + 1
            continue
        if ch == "'":
            break
        sk.append(ch)
        i += 1
    return "".join(sk), lits


def expr_names(e):
    """Имена в выражении CST; ValueError, если в нём есть что-то кроме чисел, имён и + - * / ^ ( )."""
    pos, names, depth = 0, [], 0
    e = e.strip()
    if not e:
        raise ValueError("пустое выражение")
    while pos < len(e):
        m = TOK.match(e, pos)
        if not m or m.end() == pos:
            raise ValueError("недопустимый символ в выражении %r" % e)
        if m.group(2):
            names.append(m.group(2))
        if m.group(3) == "(":
            depth += 1
        elif m.group(3) == ")":
            depth -= 1
            if depth < 0:
                raise ValueError("лишняя скобка в %r" % e)
        pos = m.end()
    if depth:
        raise ValueError("незакрытая скобка в %r" % e)
    return names


def check_step(cap, code, pnames, state, err, info):
    """Один шаг истории: With/End With, методы внутри With, выражения, логические, тела и материалы."""
    obj, depth = None, 0
    cur = {}
    for k, raw in enumerate(code):
        where = "шаг %r, строка %d %r" % (cap, k + 1, raw.strip()[:60])
        try:
            sk, lits = split_vba(raw)
        except ValueError as e:
            err.append("%s: %s" % (where, e))
            continue
        s = sk.strip()
        if not s:
            continue
        mw = re.match(r"^With\s+([A-Za-z_]\w*)$", s)
        if mw:
            if depth:
                err.append("%s: вложенный With" % where)
            obj, depth, cur = mw.group(1), depth + 1, {}
            continue
        if s == "End With":
            depth -= 1
            if depth < 0:
                err.append("%s: End With без With" % where)
                depth = 0
            if obj in ("Brick", "Cylinder", "Extrude") and cur.get("created"):
                nm = "%s:%s" % (cur.get("Component", "?"), cur.get("Name", "?"))
                if nm in state["shapes"]:
                    err.append("%s: тело %s уже есть" % (where, nm))
                state["shapes"].add(nm)
                if cur.get("Material") not in state["mats"] | BUILTIN_MAT:
                    err.append("%s: материал %r не определён" % (where, cur.get("Material")))
            if obj == "Material" and cur.get("created"):
                state["mats"].add(cur.get("Name"))
            obj = None
            continue
        mc = re.match(r"^(\.?[A-Za-z_][\w.]*)\s*(.*)$", s)
        if not mc:
            err.append("%s: не разбирается" % where)
            continue
        cmd, args = mc.group(1), mc.group(2)
        if cmd.startswith("."):
            if not depth:
                err.append("%s: метод вне With" % where)
                continue
            key = (obj, cmd[1:])
        else:
            key = ("", cmd)
        rest = re.sub(PH + r"\d+" + PH, "", args)
        if not re.fullmatch(r"[\s,0-9.%+-]*", rest):
            err.append("%s: вне кавычек %r (след Python?)" % (where, rest.strip()))
        ids = [int(x) for x in re.findall(PH + r"(\d+)" + PH, args)]
        vals = [lits[i] for i in ids]
        if key[1] == "Create":
            cur["created"] = True
        if key[1] in ("Name", "Component", "Material") and vals:
            cur[key[1]] = vals[0]
        if key in BOOL:
            if len(vals) != 1 or vals[0] not in ("True", "False"):
                err.append("%s: логическое значение не \"True\"/\"False\"" % where)
        elif key in EXPR:
            if not vals:
                err.append("%s: нет значения" % where)
            for v in vals:
                try:
                    for nm in expr_names(v):
                        if nm not in pnames and nm.lower() not in FUNCS:
                            err.append("%s: имя %r не определено (нет StoreParameter)" % (where, nm))
                except ValueError as e:
                    err.append("%s: %s" % (where, e))
        elif key in ENUM:
            if key == ("MeshSettings", "Set") and len(vals) == 2:
                try:
                    float(vals[1])
                except ValueError:
                    err.append("%s: значение сетки не число" % where)
            if key in (("", "Solid.Subtract"), ("", "Solid.Insert")):
                if len(vals) != 2:
                    err.append("%s: нужно два тела" % where)
                else:
                    for v in vals:
                        if v not in state["shapes"]:
                            err.append("%s: тела %r ещё нет" % (where, v))
                    if key[1] == "Solid.Subtract" and vals[1] in state["shapes"]:
                        state["shapes"].discard(vals[1])
            for v in vals:
                if re.search(r"\b(None|nan|inf)\b|np\.|numpy|float64|int64", v):
                    err.append("%s: след Python в %r" % (where, v))
        else:
            info.setdefault("неизвестные_методы", set()).add("%s.%s" % key)
    if depth:
        err.append("шаг %r: With без End With" % cap)


def check_bas(path, params, steps, n_rings):
    """Статическая проверка готового файла .bas. -> (ошибки, сведения)."""
    err, info = [], {}
    raw = Path(path).read_bytes()
    bad = [i for i, b in enumerate(raw) if b > 127]
    if bad:
        ln = raw[:bad[0]].count(b"\n") + 1
        err.append("не ASCII: %d байт, первый в строке %d" % (len(bad), ln))
    if raw.count(b"\r\n") != raw.count(b"\n") or raw.count(b"\r") != raw.count(b"\n"):
        err.append("переводы строк не CRLF (CR %d, LF %d, CRLF %d)" % (raw.count(b"\r"), raw.count(b"\n"),
                                                                       raw.count(b"\r\n")))
    if not raw.endswith(b"\r\n"):
        err.append("нет перевода строки в конце")
    lines = raw.decode("ascii", "replace").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    info["строк"] = len(lines)
    info["КБ"] = round(len(raw) / 1024, 1)
    if max((len(x) for x in lines), default=0) > 1000:
        err.append("строка длиннее 1000 символов")
    if any(x.rstrip().endswith(" _") for x in lines):
        err.append("строка кончается на ' _' (перенос VBA)")
    # разбор
    st_params, dec, cur, in_if, sub, ended = [], [], None, False, 0, False
    for k, ln in enumerate(lines, 1):
        try:
            sk, lits = split_vba(ln)
        except ValueError as e:
            err.append("строка %d: %s" % (k, e))
            continue
        s = sk.strip()
        if not s:
            continue
        if ended:
            err.append("строка %d: код после End Sub" % k)
            continue

        def lit(i):
            return lits[int(i)]
        P_ = PH + r"(\d+)" + PH
        if s == "Sub Main()":
            sub += 1
        elif s == "End Sub":
            ended = True
        elif s in ("Dim %s As String" % VAR, "Dim useGPU As Boolean", "useGPU = False", "useGPU = True",
                   "Plot.ZoomToStructure"):
            pass
        elif re.fullmatch(r"StoreParameter " + P_ + ", " + P_, s):
            a, b = re.fullmatch(r"StoreParameter " + P_ + ", " + P_, s).groups()
            st_params.append((lit(a), lit(b)))
        elif re.fullmatch("%s = " % VAR + P_, s):
            if lit(re.fullmatch("%s = " % VAR + P_, s).group(1)) != "":
                err.append("строка %d: начало шага не пустой строкой" % k)
            if cur is not None:
                err.append("строка %d: шаг не закрыт AddToHistory" % k)
            cur = []
        elif re.fullmatch("%s = %s & " % (VAR, VAR) + P_ + " & vbLf", s):
            if cur is None:
                err.append("строка %d: строка шага вне шага" % k)
                continue
            cur.append(lit(re.fullmatch("%s = %s & " % (VAR, VAR) + P_ + " & vbLf", s).group(1)))
        elif re.fullmatch("AddToHistory " + P_ + ", %s" % VAR, s):
            if cur is None:
                err.append("строка %d: AddToHistory без шага" % k)
                continue
            dec.append(dict(cap=lit(re.fullmatch("AddToHistory " + P_ + ", %s" % VAR, s).group(1)), code=cur,
                            opt=in_if))
            cur = None
        elif s == "If useGPU Then":
            if in_if:
                err.append("строка %d: вложенный If" % k)
            in_if = True
        elif s == "End If":
            if not in_if:
                err.append("строка %d: End If без If" % k)
            in_if = False
        else:
            err.append("строка %d: неожиданная строка %r" % (k, ln.strip()[:80]))
    if sub != 1 or not ended:
        err.append("нет пары Sub Main() / End Sub")
    if in_if:
        err.append("If без End If")
    if cur is not None:
        err.append("последний шаг не закрыт AddToHistory")
    # сравнение с тем, что должно быть
    if st_params != list(params):
        err.append("StoreParameter в файле не совпадают с ожидаемыми")
    if [(d["cap"], d["code"], d["opt"]) for d in dec] != [(d["cap"], d["code"], d["opt"]) for d in steps]:
        err.append("шаги истории, разобранные из файла, не совпадают с ожидаемыми")
    info["шагов"] = len([d for d in dec if not d["opt"]])
    info["шагов_по_флагу"] = len([d for d in dec if d["opt"]])
    info["параметров"] = len(st_params)
    # параметры
    pn = [n for n, _ in st_params]
    if len({n.lower() for n in pn}) != len(pn):
        err.append("имена параметров повторяются (без учёта регистра)")
    for n, v in st_params:
        if n.lower() in RESERVED:
            err.append("имя параметра %r занято в CST" % n)
        if n.lower() in (VAR.lower(), "usegpu"):
            err.append("параметр %r совпадает с переменной макроса" % n)
        try:
            x = float(v)
            if not math.isfinite(x):
                err.append("параметр %s = %r не конечен" % (n, v))
        except ValueError:
            err.append("параметр %s = %r не число" % (n, v))
    # шаги
    state = dict(shapes=set(), mats=set())
    for d in dec:
        check_step(d["cap"], d["code"], set(pn), state, err, info)
    if "неизвестные_методы" in info:
        info["неизвестные_методы"] = sorted(info["неизвестные_методы"])
    msd = [d for d in dec if d["cap"] == "metasurface"]
    if n_rings is not None:
        got = 0
        if msd:
            for ln in msd[0]["code"]:
                mm = re.match(r'^\.Name "([RQT]\d+_\d+)"$', ln.strip())     # R основная, Q нижняя, T третья плата
                if mm:
                    got += 1
        info["колец"] = got
        if got != n_rings:
            err.append("колец в макросе %d, по ring_polys %d" % (got, n_rings))
    return err, info


# ============================================================ сверка с исходным проектом
def norm(code):
    return [x.rstrip() for x in code if x.strip()]


def compare_project(run, tag, params, steps, mesh_override):
    """Шаги и параметры макроса против ModelHistory.json и Parameters.json проекта. -> (ошибки, предупреждения, сводка)."""
    err, warn = [], []
    hp = run / tag / "Model" / "3D" / "ModelHistory.json"
    pp = run / tag / "Model" / "Parameters.json"
    if not hp.exists() or not pp.exists():
        warn.append("нет ModelHistory.json/Parameters.json в проекте %s, сверка с проектом пропущена" % tag)
        return err, warn, None
    H = [h for h in json.loads(hp.read_text(encoding="utf-8"))["history"] if not h.get("hidden")]
    proj = [(h["caption"], norm(h["code"] if isinstance(h["code"], list) else h["code"].splitlines())) for h in H]
    mine = [(s["cap"], norm(s["code"]), s["opt"]) for s in steps]
    pcaps = [c for c, _ in proj]
    exp = [(c, cd) for c, cd, o in mine if not o or c in pcaps]
    same = 0
    if [c for c, _ in exp] != pcaps:
        err.append("порядок/состав шагов не как в проекте: проект %s, макрос %s" % (pcaps, [c for c, _ in exp]))
    for (c1, a), (c2, b) in zip(exp, proj):
        if c1 == c2 and a == b:
            same += 1
            continue
        if c1 == "mesh" and c2 == "mesh" and mesh_override:
            warn.append("шаг mesh отличается от проекта намеренно (сетка задана ключом --mesh)")
            continue
        i = next((j for j, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        err.append("шаг %r не как в проекте, строка %d: макрос %r, проект %r" % (
            c1, i + 1, a[i] if i < len(a) else None, b[i] if i < len(b) else None))
    P = json.loads(pp.read_text(encoding="utf-8"))["parameters"]
    pj = [(p["name"], p["expr"]) for p in P]
    if [n for n, _ in pj] != [n for n, _ in params]:
        err.append("имена/порядок параметров не как в проекте")
    else:
        for (n, a), (_, b) in zip(params, pj):
            try:
                if abs(float(a) - float(b)) > 1e-9 * max(1.0, abs(float(b))):
                    err.append("параметр %s: макрос %s, проект %s" % (n, a, b))
            except ValueError:
                if a != b:
                    err.append("параметр %s: макрос %r, проект %r" % (n, a, b))
    gpu_in_proj = GPU_CAP in pcaps
    return err, warn, dict(steps_same=same, steps_project=len(proj), params=len(pj), gpu_in_project=gpu_in_proj)


# ============================================================ копия проекта
def walk_files(root, ignore):
    """Файлы дерева (отн. путь -> размер) с отбрасыванием как shutil.ignore_patterns; и список отброшенного."""
    keep, drop = {}, {}
    for dp, dns, fns in os.walk(root):
        rel = Path(dp).relative_to(root)
        for d in list(dns):
            if any(fnmatch(d, p) for p in ignore):
                dns.remove(d)
                for dp2, _, fns2 in os.walk(Path(dp) / d):
                    for f in fns2:
                        q_ = Path(dp2) / f
                        drop[str(q_.relative_to(root))] = q_.stat().st_size
        for f in fns:
            q_ = Path(dp) / f
            if any(fnmatch(f, p) for p in ignore):
                drop[str(rel / f)] = q_.stat().st_size
            else:
                keep[str(rel / f)] = q_.stat().st_size
    return keep, drop


def clean_prj(prj, name):
    """Model.prj копии (текстовый JSON сводки проекта): поле Author с именем учётной записи Windows очищается, в
    «Modeler Unique ID» имя файла внутреннего расчёта заменяется именем файла копии (так его записал бы CST при
    «Сохранить как»), хэш и остальное не меняются. Структура JSON, порядок ключей и отступ 3 пробела сохраняются.
    -> текст ошибки или ""."""
    if not prj.exists():
        return ""
    try:
        raw = prj.read_bytes()
        bom = raw.startswith(b"\xef\xbb\xbf")
        txt = raw.decode("utf-8-sig")
        d = json.loads(txt)
        if not isinstance(d, dict):
            return "Model.prj не словарь JSON, не менялся"
        if "Author" in d:
            d["Author"] = ""
        mid = d.get("Modeler Unique ID")
        if isinstance(mid, str):
            d["Modeler Unique ID"] = re.sub(r"^(\d+:)[^?:]*\.cst\?", lambda m_: m_.group(1) + name.lower() + ".cst?",
                                            mid, count=1)
        nl = "\r\n" if "\r\n" in txt else "\n"
        out = json.dumps(d, ensure_ascii=False, indent=3).replace("\n", nl) + (nl if txt.endswith(("\n", "\r\n"))
                                                                              else "")
        json.loads(out)                                            # проверка: JSON цел
        prj.write_bytes((b"\xef\xbb\xbf" if bom else b"") + out.encode("utf-8"))
        return ""
    except Exception as ex:                                        # копия без правки лучше, чем испорченная
        return "Model.prj не очищен (%s)" % ex


def copy_project(run, tag, out, name, ignore, ff_names, max_mb):
    err, warn = [], []
    src_cst, src_dir = run / (tag + ".cst"), run / tag
    if not src_cst.exists() or not src_dir.is_dir():
        return ["нет проекта %s (.cst и папки)" % src_cst], warn, {}
    locks = [str(p.relative_to(src_dir)) for p in src_dir.rglob("*.lok")]
    if locks:
        warn.append("в исходном проекте %s есть блокировки %s: проект открыт в CST, копия может быть несогласованной" %
                    (tag, locks))
    if not (run / "metrics.json").exists():
        warn.append("у %s нет metrics.json: расчёт не завершён?" % tag)
    dst_cst, dst_dir = out / (name + ".cst"), out / name
    shutil.copy2(src_cst, dst_cst)
    shutil.copytree(src_dir, dst_dir, ignore=shutil.ignore_patterns(*ignore))
    keep, drop = walk_files(src_dir, ignore)
    for rel in DROP_FILES:                     # журнал сообщений CST: путь и метка расчёта, в копию не идёт
        key_ = str(Path(rel))
        if (dst_dir / rel).exists():
            (dst_dir / rel).unlink()
        if key_ in keep:
            drop[key_] = keep.pop(key_)
    got, _ = walk_files(dst_dir, [])
    miss = sorted(set(keep) - set(got))
    extra = sorted(set(got) - set(keep))
    diff = sorted(f for f in set(keep) & set(got) if keep[f] != got[f])
    if miss:
        err.append("%s: в копии нет %d файлов, например %s" % (name, len(miss), miss[:3]))
    if extra:
        err.append("%s: лишние файлы в копии %s" % (name, extra[:3]))
    if diff:
        err.append("%s: размеры не совпадают у %s" % (name, diff[:3]))
    if dst_cst.stat().st_size != src_cst.stat().st_size:
        err.append("%s: размер .cst не совпадает" % name)
    for need in ("Model/3D/ModelHistory.json", "Model/Parameters.json", "Result/Model.log"):
        if not (dst_dir / need).exists():
            err.append("%s: нет %s" % (name, need))
    e_ = clean_prj(dst_dir / "Model" / "Model.prj", name)          # личные данные и метка расчёта
    if e_:
        warn.append("%s: %s" % (name, e_))
    res_files = [p.name for p in (dst_dir / "Result").glob("*")] if (dst_dir / "Result").is_dir() else []
    for ffn in ff_names:
        if not any(f.startswith(ffn) and f.endswith(".ffm") for f in res_files):
            err.append("%s: нет результата монитора %s (Result/%s*.ffm)" % (name, ffn, ffn))
    if any(dst_dir.rglob("*.lok")):
        err.append("%s: в копии остались .lok" % name)
    mb = (sum(got.values()) + dst_cst.stat().st_size) / 2 ** 20
    if mb > max_mb:
        warn.append("%s: объём %.1f МБ больше порога %.0f МБ" % (name, mb, max_mb))
    longest = max((len(str(dst_dir / f)) for f in got), default=0)
    if longest > 240:
        warn.append("%s: длина пути до %d символов (предел Windows 260)" % (name, longest))
    return err, warn, dict(mb=round(mb, 2), files=len(got), dropped=len(drop), dropped_mb=round(sum(drop.values()) / 2 ** 20, 3),
                           dropped_examples=sorted(drop)[:5], src_mb=round((sum(keep.values()) + sum(drop.values()) +
                                                                            src_cst.stat().st_size) / 2 ** 20, 2),
                           longest_path=longest)


# ============================================================ README
def solver_cells(m):
    mm = re.search(r"cells=(\d+)", str(m.get("solver", "")))
    return int(mm.group(1)) if mm else None


def ff_text(ff):
    """«2250, 2300 и 2650 МГц»."""
    v = ["%d" % round(f * 1000) for f in ff]
    return (", ".join(v[:-1]) + " и " + v[-1]) if len(v) > 1 else (v[0] if v else "-")


def ru_dates(ds):
    ds = sorted(set(ds), key=lambda s: (s[6:], s[3:5], s[:2]))
    return " и ".join(ds) if len(ds) <= 2 else ", ".join(ds[:-1]) + " и " + ds[-1]


def readme(rows, kit, ignore, base_p, dates):
    P = base_p
    two = [r["key"] for r in rows if r.get("two")]
    by_n = {}
    for r in rows:
        if r.get("two"):
            by_n.setdefault(int(r.get("n_boards") or 2), []).append(r["key"])
    multi_t = ""
    if by_n:
        multi_t = ", " + ", ".join("у %s %s%s" % (D.join_and(ks), "по " if len(ks) > 1 else "", D.n_boards_text(n_))
                                   for n_, ks in sorted(by_n.items())) + " одна над другой"
    fmid = (float(P["fmin"]) + float(P["fmax"])) / 2
    ffs = sorted({f for r in rows for f in r["ff"]})
    f_lo = ffs[0] if ffs else fmid
    lows = [f for f in ffs if f < fmid - 0.05 - 1e-9]       # мониторы заметно ниже опорной частоты границы
    f_lo_hi = max(lows) if lows else f_lo
    L = ["02_CST. Расчётные модели антенны с метаповерхностями (%s)" % (kit.get("assembly") or ASSEMBLY), "",
         "Здесь лежат проекты CST Studio Suite 2026 с результатами расчёта и макросы, которые строят те же модели с нуля "
         "в CST 2024 и новее. В каждой модели стоит патч %s без изменений (%s), над ним на расчётной высоте "
         "плата метаповерхности (МП)%s." % (PATCH_DES, D.PATCH_MODEL, multi_t),
         "", "СОСТАВ"]
    for k, r in enumerate(rows, 1):
        L.append("%d. %s.cst и папка %s, %s МБ." % (k, r["name"], r["name"], ru(r["copy"].get("mb", 0))))
        L += ["   " + x for x in r["ru"]]
        L.append("   Расчёт во временной области в полосе %s-%s ГГц, мониторы дальнего поля на %s МГц." % (
            ru1(r["frange"][0]), ru1(r["frange"][1]), ff_text(r["ff"])))
        L.append("   Макрос %s, %s КБ, %d шагов истории." % (r["bas_name"], ru(r["bas_kb"]), r["n_steps"]))
        cl = "   Сетка из шестигранников, %d %s на длину волны" % (r["mesh"]["nwl"], plural(r["mesh"]["nwl"], (
            "ячейка", "ячейки", "ячеек")))
        if r["cells"]:
            cl += ", всего %s %s" % ("{:,}".format(r["cells"]).replace(",", " "),
                                     plural(r["cells"], ("ячейка", "ячейки", "ячеек")))
        if r.get("t_min"):
            cl += ", расчёт %s мин на %s" % (ru(r["t_min"] or 0), "видеокарте" if r["gpu"] else "процессоре")
        L.append(cl + ", %s." % r["date"])
    tot = sum(r["copy"].get("mb", 0) for r in rows) + sum(r["bas_kb"] for r in rows) / 1024
    L += ["", "Всего в папке около %s МБ." % ru(tot), "",
          "МОДЕЛЬ",
          "Патч. Плата земли FR4 %s мм (медь снизу, %s × %s мм), воздух %s мм на стойках, плата патча FR4 %s мм. "
          "Патч %s × %s мм со срезанными углами %s мм, закоротка в центре, ёмкостный диск ⌀%s мм под патчем, "
          "соединитель SMA и отрезок кабеля %s мм до порта. Медь патча на высоте %s мм над землёй." % (
              ru1(P["hb"]), ru_g(P["G"]), ru_g(P["G"]), ru1(P["ga"]), ru1(P["td"]), ru_g(P["Lx"]), ru_g(P["Ly"]),
              ru_g(P["c"]), ru_g(2 * P["rd"]), ru_g(P["Lcx"]), ru1(P["h"])),
          "Метаповерхность. Платы FR4 с медью 35 мкм. Высота платы МП отсчитывается от верха меди патча до низа платы. "
          "В модели есть только платы МП, втулки и крепёж не учтены. На антенне плата МП стоит на полиамидных (нейлон) "
          "втулках ⌀5/⌀2,7 мм длиной, равной зазору, поставленных на угловые отверстия платы патча над стойками "
          "(верхние винты антенны снимаются), и крепится полиамидными винтами М2,5 или шпильками М2,5 с гайками, "
          "ввинченными в стойки антенны. У МП из нескольких плат втулки стоят ярусами (под нижней платой и между "
          "платами), винт или шпилька одни на все платы. Длины втулок и крепежа даны в паспорте.",
          "Порт волноводный в конце кабеля, S-параметры нормированы к 50 Ом. Границы открытые, нижняя граница проходит "
          "по плоскости порта." + ((
              " При расчёте CST предупреждает, что опорная частота открытой границы (%s ГГц, середина полосы расчёта) "
              "выше нижнего монитора дальнего поля (%s ГГц). Это известно и на рабочую полосу %s-%s ГГц не влияет, ДН "
              "и КУ на нижних мониторах (до %s ГГц) могут быть немного менее точными." % (
                  ru(fmid, 2), ru(f_lo, 2), ru(D.BAND[0], 2), ru(D.BAND[1], 2), ru(f_lo_hi, 2)))
              if f_lo < fmid - 1e-9 else ""),
          "Зонды дальнего поля в зените и на θ = 45° через 45° по φ дают КЭ во всей полосе расчёта. Полоса расчёта, "
          "частоты мониторов дальнего поля и сетка у каждого проекта указаны в разделе СОСТАВ.",
          "Размеры патча в макросе заданы параметрами CST. Метаповерхность записана числами, поэтому параметр hand = -1 "
          "зеркалит только патч.", "",
          "КАК ОТКРЫТЬ",
          "CST 2026 и новее. Открыть файл .cst, папка с тем же именем должна лежать рядом. Результаты уже посчитаны.",
          "CST 2024. Создать пустой проект (File, New Project, MW & RF & Optical), затем Home, Macros, Run VBA Macro и "
          "выбрать файл .bas. Модель строится в History List. После этого запустить расчёт (Simulation, Start).",
          "Заголовок и комментарии в макросах написаны латиницей (по-английски), без русских букв, чтобы файл .bas "
          "одинаково открывался в редакторе VBA CST при любой кодировке системы. То же описание моделей по-русски "
          "дано в этом файле (разделы СОСТАВ и МОДЕЛЬ).",
          "Видеокарта. %s В макросах ускорение выключено, на процессоре расчёт идёт в несколько раз дольше. Чтобы "
          "включить ускорение, в начале макроса заменить useGPU = False на useGPU = True." % (
              "Исходные проекты считались на видеокарте." if all(r["gpu"] for r in rows) else
              "Часть исходных проектов считалась на видеокарте." if any(r["gpu"] for r in rows) else
              "Исходные проекты считались на процессоре."), "",
          "ГДЕ РЕЗУЛЬТАТЫ В ДЕРЕВЕ ПРОЕКТА",
          "1D Results\\S-Parameters\\S1,1. Коэффициент отражения на входе, по нему K_стU.",
          "Farfields\\ff2450 [1] и соседние. ДН и КУ на частоте монитора (число в имени это частота в МГц), "
          "в настройках графика можно выбрать круговые составляющие поля.",
          "1D Results\\Probes. Составляющие E_θ и E_φ в дальней зоне по частоте для каждого зонда, по ним считается КЭ.", "",
          "ЧТО УБРАНО ИЗ КОПИЙ",
          "Файлы блокировки, временная папка и коэффициенты решения (%s), а также журнал окна сообщений прежнего "
          "расчёта (файлы output в папке Result, CST пишет их заново при следующем расчёте). Убрано %s МБ. Все "
          "результаты открываются без них." % (", ".join(ignore), ru(sum(r["copy"].get("dropped_mb", 0) for r in rows),
                                                                    1)), "",
          "ПРОИСХОЖДЕНИЕ",
          "Проекты CST Studio Suite 2026, расчёты %s. Параметры патча во всех моделях одни и те же: номинальный "
          "вариант 40,1 мм по документации патча, какой из вариантов патча установлен в изготовленном образце, не "
          "установлено." %
          ru_dates(dates)]
    if all(r["same"] for r in rows):
        L.append("Шаги истории в макросах совпадают построчно с историей проектов.")
    else:
        L.append("Макросы отличаются от истории проектов у %s (сетка или параметры, см. заголовок макроса)." %
                 ", ".join(r["name"] for r in rows if not r["same"]))
    for r in rows:
        if r.get("small"):
            L.append("У %s размеры в расчёте отличаются от чертежей не больше чем на %s мм (%s), это меньше допуска "
                     "изготовления." % (r["key"], ru_g(D.GEOM_TOL), ", ".join(r["small"])))
    return "\r\n".join(L) + "\r\n"


def board_lines_ru(bi, it):
    """Строки README о платах МП (по описанию набора): у МП из нескольких плат каждая плата."""
    out = []
    layers = bi["layers"]
    for L_ in layers:
        des = L_.get("designation") or ""
        nm = ("%s плата%s," % (L_["name"].capitalize(), (" " + des) if des else "")) if len(layers) > 1 else "Плата"
        out.append("%s %s × %s × %s мм, низ платы на %s мм выше меди патча, %s." % (
            nm, ru_g(L_["Sm"]), ru_g(L_["Sm"]), ru1(L_["tm"]), ru_g(L_["gm"]), D.board_text(L_, short=True)))
    eps = sorted({(L_["eps_m"], L_["tand_m"]) for L_ in layers})
    pl_ = "" if len(layers) > 1 else "ы"
    s = "FR4 плат%s ε = %s, tg δ = %s" % (pl_, "/".join(ru_g(e) for e, _ in eps), "/".join(ru_g(t) for _, t in eps))
    if all(L_["side"] > 0 for L_ in layers):
        s += ", медь на верхней стороне плат%s" % pl_
    out.append(s + ".")
    return out


# ============================================================ главная
def build(kit_path, out, mesh_mode="project", base=True, allow_mismatch=False, max_mb=MAX_MB, ignore=None,
          log=print):
    kit_path, out = Path(kit_path), Path(out)
    kit = json.loads(kit_path.read_text(encoding="utf-8"))
    ignore = list(IGNORE) + list(ignore or [])
    errors, warns, rows = [], [], []
    items = [dict(it) for it in kit["items"]]
    if base and kit.get("base_tag"):
        items.append(dict(key="Патч", title="без МП", tag=kit["base_tag"], designation=PATCH_DES, execution="",
                          params=None, base=True, cst_name="Патч_без_МП"))
    # папка вывода: только своя (02_CST, наш README или пустая)
    if out.exists() and any(out.iterdir()):
        rd = out / "README.txt"
        ours = out.name == "02_CST" or (rd.exists() and rd.read_text(encoding="utf-8", errors="replace").startswith("02_CST."))
        if not ours:
            raise SystemExit("папка %s не пустая и не похожа на 02_CST, не трогаю" % out)
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    names = set()
    ffs_all, meshes, frng, dates = [], [], [], []
    for it in items:
        tag = it["tag"]
        run = Path(it["run_dir"]) if it.get("run_dir") else RUNS / tag     # папка расчёта: <tag>.cst, <tag>\, metrics.json
        e_it, w_it = [], []
        am_ = allow_mismatch or bool(str(it.get("probe_params") or "").strip())    # проба генераторов: не ошибка
        m = json.loads((run / "metrics.json").read_text(encoding="utf-8")) if (run / "metrics.json").exists() else {}
        mp = m.get("params") or {}
        small = []
        if it.get("base"):
            full = full_params(dict(mp, ms=0) if mp else dict(ms=0))
        else:
            full = full_params(it.get("params") or mp)
            if not full.get("ms"):
                e_it.append("%s: ms = 0, метаповерхности нет" % it["key"])
            g_err = M.check_geom(full) if full.get("ms") else ""
            if g_err:
                e_it.append("%s: геометрия МП, %s" % (it["key"], g_err))
        # набор против расчёта (размеры с точностью D.GEOM_TOL, нижняя плата тоже) и патч против изготовленного
        if mp:
            if not it.get("base"):
                pd = D.params_diff(it.get("params") or mp, mp)
                big = [x for x in pd if not x[3]]
                sm_ = [x for x in pd if x[3]]
                if big:
                    (w_it if am_ else e_it).append("%s: параметры набора не как в расчёте %s: %s" % (
                        it["key"], tag, ", ".join("%s %s/%s" % (k, a, b) for k, a, b, _ in big)))
                if sm_:
                    w_it.append("%s: размеры набора и расчёта %s отличаются не больше %s мм: %s; макрос построен по "
                                "расчёту" % (it["key"], tag, ru_g(D.GEOM_TOL), ", ".join(
                                    "%s %s/%s" % (k, a, b) for k, a, b, _ in sm_)))
                    small = ["%s %s мм вместо %s мм по чертежу" % (D.param_name(k), ru_g(b), ru_g(a))
                             for k, a, b, _ in sm_]
                    if not big or am_:
                        full = full_params(mp)            # макрос повторяет расчёт, описание платы по набору
            bad = [k for k in M.PATCH_KEYS if k in mp and abs(float(mp[k]) - float(M.BASE[k])) > 1e-9]
            if bad:
                e_it.append("%s: патч в расчёте %s отличается от изготовленного: %s" % (it["key"], tag, bad))
        else:
            e_it.append("%s: нет %s" % (it["key"], run / "metrics.json"))
        # частоты мониторов и сетка - как в расчёте
        try:
            d = np.load(run / "data.npz")
            ff = [float(x) for x in d["ff_freqs"]]
            dates.append(time.strftime("%d.%m.%Y", time.localtime((run / "data.npz").stat().st_mtime)))
        except Exception as ex:
            ff = list(M.FF_WIDE)
            w_it.append("%s: частоты мониторов не прочитаны из data.npz (%r), взяты mslib.FF_WIDE" % (tag, ex))
        if mesh_mode == "fine":
            mesh = dict(PL.MESH_FINE)
        elif mesh_mode == "coarse":
            mesh = dict(PL.MESH_COARSE)
        else:
            mesh = dict(m.get("mesh") or PL.MESH_COARSE)
            if not m.get("mesh"):
                w_it.append("%s: в metrics.json нет сетки, взята грубая" % tag)
        params, steps = model_steps(full, mesh, ff)
        name = safe_name(it.get("cst_name") or "%s_%s" % (it["key"], it.get("title", "")))
        if name.lower() in names:
            e_it.append("имя %s повторяется" % name)
        names.add(name.lower())
        bas_name = name + "_build_CST2024.bas"
        # сверка шагов с тем, что CST 2026 уже исполнил в исходном проекте
        c_err, c_warn, c_info = compare_project(run, tag, params, steps, mesh_mode != "project")
        (w_it if am_ else e_it).extend("%s: %s" % (bas_name, x) for x in c_err)
        w_it += ["%s: %s" % (bas_name, x) for x in c_warn]
        same = bool(c_info) and not c_err and not c_warn
        gpu_src = bool(c_info and c_info.get("gpu_in_project"))
        # макрос
        it.setdefault("assembly", kit.get("assembly") or ASSEMBLY)
        hdr = bas_header(it, full, steps, params, mesh, same, gpu_src)
        txt = make_bas(hdr, params, steps)
        try:
            txt.encode("ascii")
        except UnicodeEncodeError as ex:
            e_it.append("%s: в макросе не ASCII (%s)" % (bas_name, ex))
        (out / bas_name).write_bytes(txt.encode("ascii", "replace"))
        n_rings = sum(len(M.ring_polys(B)) for _, B in D.board_params(full)) if full.get("ms") else None
        b_err, b_info = check_bas(out / bas_name, params, steps, n_rings)
        e_it += ["%s: %s" % (bas_name, x) for x in b_err]
        if b_info.get("неизвестные_методы"):
            w_it.append("%s: команды вне списков проверки (проверены только сверкой с проектом): %s" % (
                bas_name, ", ".join(b_info["неизвестные_методы"])))
        # проект
        ffn = [PL.ff_name(f) for f in ff]
        p_err, p_warn, p_info = copy_project(run, tag, out, name, ignore, ffn, max_mb)
        e_it += p_err
        w_it += p_warn
        two = False
        if it.get("base"):                      # «с теми же настройками» только при той же сетке, полосе и мониторах
            mp_rows = [r_ for r_ in rows if not r_.get("base")]
            diff_ = []
            if any(r_["mesh"] != mesh for r_ in mp_rows):
                diff_.append("сетка %d %s на длину волны (у %s %s)" % (
                    mesh["nwl"], plural(mesh["nwl"], ("ячейка", "ячейки", "ячеек")),
                    ", ".join(r_["key"] for r_ in mp_rows if r_["mesh"] != mesh),
                    " и ".join(sorted({str(r_["mesh"]["nwl"]) for r_ in mp_rows if r_["mesh"] != mesh}))))
            # значения полосы и мониторов стоят в следующей строке README, здесь только что отличается (без повтора)
            if any(tuple(r_["ff"]) != tuple(ff) for r_ in mp_rows):
                diff_.append("другие частоты мониторов дальнего поля")
            if any(r_["frange"] != (float(full["fmin"]), float(full["fmax"])) for r_ in mp_rows):
                diff_.append("другая полоса расчёта")
            ru_lines = ["Патч %s без метаповерхности. Опорный расчёт для сравнения%s." % (
                PATCH_DES, (" с теми же настройками, что у моделей с МП" if not diff_ else
                            ", отличия от моделей с МП: " + ", ".join(diff_)))]
        else:
            ex = it.get("execution") or ""
            bi = D.board_info(it.get("params") or mp)          # описание плат по набору (как на чертежах)
            two = bool(bi["two"])
            if two:
                for L_ in bi["layers"]:
                    L_["designation"] = it.get(D.DES_KEY.get(L_["role"], "designation")) or ""
                head = "%s, %s. Антенна %s%s с %s из %s: %s." % (
                    it["key"], it.get("title", ""), kit.get("assembly") or ASSEMBLY, ex, it["key"],
                    {2: "двух плат", 3: "трёх плат"}.get(len(bi["layers"]), "%d плат" % len(bi["layers"])),
                    D.join_and(["%s %s" % (L_["name"], L_["designation"] or "-") for L_ in bi["layers"]]))
            else:
                head = "%s, %s. Антенна %s%s с платой %s %s." % (
                    it["key"], it.get("title", ""), kit.get("assembly") or ASSEMBLY, ex, it["key"],
                    it.get("designation", ""))
            ru_lines = [head] + board_lines_ru(bi, it)
            hc = M.hole_clearance(full)
            if hc < M.HOLE_KEEP:
                w_it.append("%s: медь колец в %s мм от оси стойки ±23,5 (нужно не меньше %s)" % (
                    it["key"], ru(hc, 2), ru(M.HOLE_KEEP, 1)))
        rows.append(dict(key=it["key"], name=name, tag=tag, src=str(run.parent), bas_name=bas_name, bas_kb=b_info.get("КБ", 0),
                         n_steps=b_info.get("шагов", 0), bas_info=b_info, project_cmp=c_info, copy=p_info,
                         cells=solver_cells(m), t_min=m.get("t_min"), gpu=gpu_src, same=same, ru=ru_lines,
                         rings=n_rings, errors=e_it, warnings=w_it, mesh=mesh, ff=ff, two=two, small=small,
                         n_boards=(len(D.board_params(full)) if full.get("ms") else 0),
                         frange=(float(full["fmin"]), float(full["fmax"])), date=dates[-1] if dates else ""))
        ffs_all.append(tuple(ff))
        meshes.append(tuple(sorted(mesh.items())))
        frng.append((float(full["fmin"]), float(full["fmax"])))
        errors += e_it
        warns += w_it
        log("%-24s %s: макрос %s КБ, %d шагов + %d по флагу, колец %s, сверка с проектом %s; копия %s МБ (%d файлов, "
            "убрано %d) %s" % (name, tag, ru(b_info.get("КБ", 0)), b_info.get("шагов", 0), b_info.get("шагов_по_флагу", 0),
                               n_rings if n_rings is not None else "-",
                               ("%d/%d шагов" % (c_info["steps_same"], c_info["steps_project"])) if c_info else "нет",
                               ru(p_info.get("mb", 0)), p_info.get("files", 0), p_info.get("dropped", 0),
                               "ОШИБКИ %d" % len(e_it) if e_it else "ок"))
    if len(set(ffs_all)) > 1:
        warns.append("частоты мониторов у проектов разные (в README указаны у каждого): %s" % sorted(set(ffs_all)))
    if len(set(meshes)) > 1:
        warns.append("сетки у проектов разные (в README указаны у каждого): %s" % sorted(set(meshes)))
    if len(set(frng)) > 1:
        warns.append("полосы расчёта у проектов разные (в README указаны у каждого): %s" % sorted(set(frng)))
    rd = readme(rows, kit, ignore, full_params({}), dates)
    for ch_, nm_ in (("—", "длинное тире"), ("–", "короткое тире")):
        if ch_ in rd:
            errors.append("README: %s" % nm_)
    if "КСВН" in rd:
        errors.append("README: КСВН вместо K_стU")
    svc = [("путь", r"[A-Za-z]:[\\/]"), ("слово runs", r"(?<![\w])runs(?![\w])"),
           ("имя скрипта", r"\.py\b|\bpkg_\w+|\bmslib\b|\bpatchlib\b"), ("описание набора", r"(?<![\w])kit[\w.]*")]
    svc += [("метка %s" % r["tag"], r"(?<![\w.])%s(?![\w])" % re.escape(r["tag"])) for r in rows]
    for what, rx in svc:
        mm_ = re.search(rx, rd)
        if mm_:
            errors.append("README: служебные сведения (%s) «%s»" % (what, rd[max(0, mm_.start() - 30):mm_.end() + 30]))
    (out / "README.txt").write_bytes(rd.encode("utf-8"))
    total_mb = sum(p.stat().st_size for p in out.rglob("*") if p.is_file()) / 2 ** 20
    return dict(out=str(out), kit=str(kit_path), total_mb=round(total_mb, 2), rows=rows, errors=errors, warnings=warns,
                files=sorted([p.name + (" (папка)" if p.is_dir() else "") for p in out.iterdir()]))


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="02_CST пакета антенны с метаповерхностями")
    ap.add_argument("kit")
    ap.add_argument("out")
    ap.add_argument("--mesh", choices=("project", "fine", "coarse"), default="project",
                    help="сетка в макросе: как в проекте (по умолчанию), мелкая или грубая")
    ap.add_argument("--no-base", action="store_true", help="не класть патч без МП (base_tag)")
    ap.add_argument("--allow-mismatch", action="store_true", help="расхождения с проектом считать предупреждениями")
    ap.add_argument("--max-mb", type=float, default=MAX_MB, help="порог объёма одного проекта, МБ")
    ap.add_argument("--ignore", action="append", default=[], help="ещё шаблон файлов, которые не копировать")
    ap.add_argument("--report", help="записать отчёт JSON")
    a = ap.parse_args(argv)
    t0 = time.time()
    rep = build(a.kit, a.out, a.mesh, not a.no_base, a.allow_mismatch, a.max_mb, a.ignore)
    rep["t_s"] = round(time.time() - t0, 1)
    print("02_CST: %s, %s МБ, %.0f с" % (rep["out"], ru(rep["total_mb"]), rep["t_s"]))
    for f in rep["files"]:
        print("  ", f)
    for w in rep["warnings"]:
        print("ПРЕДУПРЕЖДЕНИЕ:", w)
    for e in rep["errors"]:
        print("ОШИБКА:", e)
    if a.report:
        Path(a.report).write_text(json.dumps(rep, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print("итог:", "ошибок нет" if not rep["errors"] else "ошибок %d" % len(rep["errors"]))
    return 0 if not rep["errors"] else 2


if __name__ == "__main__":
    sys.exit(main())
