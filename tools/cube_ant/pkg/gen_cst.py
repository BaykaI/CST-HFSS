# -*- coding: utf-8 -*-
"""02_CST производственного пакета антенны B8 + B3 на ящике 300 мм (семейство cube_ant, МГТУ.464656.561).

    set PYTHONIOENCODING=utf-8
    "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" -B gen_cst.py <тег> <папка> [ключи]

<папка>  папка пакета (внутри создаётся 02_CST, прежняя 02_CST удаляется целиком) или сама папка ...\\02_CST.
Ключи    --name ИМЯ      имя проекта и макроса (по умолчанию Antenna_B8B3_cube300; латиница, цифры, _ -)
         --no-check      без проверки макроса в CST (README тогда не говорит о проверке, код выхода 2)
         --recheck       проверить в CST заново, даже если макрос и проект не менялись
         --no-mesh       в проверке не строить сетку (быстрее, без сверки числа ячеек)
         --keep-work     не удалять рабочие проекты проверки (pkg\\_check\\<тег>\\work)
         --from-project  шаги макроса брать из истории сохранённого проекта, а не из cubelib.build
                         (только если cubelib изменилась после расчёта и сверка шагов не сходится)
         --solver fd     расчёт частотным решателем (тег сделан fd2runs.py, в metrics.json "solver": "FD"; сборщик
                         make_package_cube.py ставит ключ сам). По умолчанию td, как раньше. С fd в макрос после
                         шагов cubelib.build добавляются шаги FD на тетраэдрах как в fdcheck.py (fd_history, ключ
                         --ff 1): полоса 0,8-2 ГГц, тетраэдры 6 шагов на длину волны, адаптация по S-параметрам на
                         0,88, 0,92, 0,96, 1,71, 1,795, 1,88 ГГц (dS 0,01 два прохода подряд, 3-10 проходов), второй
                         порядок, широкополосная развёртка не меньше 15 точек, частоты мониторов в отсчётах решателя,
                         до 16 потоков; без плоскостей симметрии, мониторы дальнего поля модели остаются. В 02_CST
                         копируется проект с результатами FD (runs\\<тег>, его история: шаги cubelib.build + шаги
                         fdcheck), с ДН без удаления сохранённых решений. Сверки: шаги построения модели построчно с
                         проектом; основные шаги FD проекта построчно с описанием расчёта (metrics.json, ключ fd),
                         пересозданные fdcheck мониторы как в модели; отличия настроек проекта от макроса (симметрия,
                         критерий, удалённые мониторы) перечисляет README; проверка в CST: (а) cubelib.build + те же
                         шаги FD, начальная сетка тетраэдров как у расчёта, если он посчитан на полной модели с теми же
                         сеткой и полосой; (г) при ДН её КУ на первой частоте в копии проекта как в ff.npz. Решатель
                         не запускается.

Что делает. Все размеры и настройки берутся только из runs\\<тег>\\metrics.json (ключ params).
 1. Полный набор параметров cubelib.prepare(params) и шаги истории, которые cubelib.build отдал бы CST (подставной
    проект). Сверка построчно с историей проекта расчёта runs\\<тег>\\<тег>\\Model\\3D\\ModelHistory.json.
 2. Макрос <имя>_build_CST2024.bas (только ASCII, CRLF): те же шаги через AddToHistory. Флаг useGPU (ускорение на
    видеокарте, по умолчанию выключено, меняется одна строка шага acceleration) и флаг useFilm (изолирующая плёнка
    полиимида вместо воздушного зазора g_air под нижней платой, с отверстием как у ящика, по умолчанию выключено, как
    в расчёте). Статическая проверка: макрос исполняется разбором обратно в шаги при обоих значениях флагов и
    сравнивается с ожидаемыми шагами.
 3. Копия проекта с результатами (если расчёт сохранён, ключ keep) под именем <имя>: без *.lok, Temp, SolCoef*,
    FieldSetFile* и журнала Result\\output.*, в Model.prj убраны имя автора и метка расчёта; пофайловая сверка.
 4. Проверка в СВОЁМ экземпляре CST 2026 без расчёта (решатель не запускается, видеокарта не занимается):
    (а) модель cubelib.build в пустом проекте (как dry), (б) макрос в пустом проекте, (в) макрос с useFilm и useGPU,
    (г) копия проекта пакета во временной папке. Сравниваются число тел, имена, материалы, объёмы и габариты тел,
    число портов, мониторы, полоса, тип решателя, история сохранённых проектов построчно, число ячеек сетки (а, б и
    расчёт); S1,1 копии проекта против s11.npz расчёта. Свой CST закрывается и проверяется по PID, чужие экземпляры
    (обработчики cq.py) не трогаются. Итог кэшируется в pkg\\_check\\<тег>\\check_result.json по хэшу макроса и
    исходного проекта.
 5. README.txt по-русски (состав, модель, тела, как открыть, где результаты, проверка, что убрано, происхождение).
    Текст проверяется: без длинного и среднего тире, без «КСВН», без тега расчёта и путей, десятичная запятая.
Отчёт с путями и тегом (вне пакета): pkg\\_check\\<тег>\\gen_cst_report.json и gen_cst_report.txt.
Реальный стек под нижней платой (params.film, pkg\\set_film.py): расчёт задал нижнюю плату и прокладку одним
эквивалентным слоем (g_air = 0, t_p = t_board + t, ε и tg δ по последовательному соединению). Макрос и проект строят
тот же слой, что посчитан (useFilm тогда нет, заполнять нечего), заголовок макроса и README называют его составом
(плата FR4 и прокладка с их ε и tg δ) и объясняют, почему так можно; ключ film перед cubelib.prepare убирается.
Материалы в README и заголовке по каждой плате (у плат шляпы и диска свои ε и tg δ, если они заданы в slabs).
Код выхода 0, если ошибок нет, иначе 2 (список ошибок в конце вывода).
"""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import textwrap
import time
from fnmatch import fnmatch
from pathlib import Path

sys.dont_write_bytecode = True
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(r"C:\WORK\cube_ant")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "pkg"))
import cubelib as L  # noqa: E402
import set_film as SF  # noqa: E402  реальный стек под нижней платой (params.film), cubelib его не знает
import stands as ST  # noqa: E402  исполнение на покупных стойках (params._fs): стойки и головки винтов в slabs

RUNS = ROOT / "runs"
CHECK_ROOT = ROOT / "pkg" / "_check"
DEFAULT_NAME = "Antenna_B8B3_cube300"
# обозначения КД семейства cube_ant (блок 561-579, ПРАВИЛА_КД.md); общий файл pkg\kd_names.json, если есть, важнее
DES = {"assembly": "МГТУ.464656.561", "bottom": "МГТУ.758755.562", "hat": "МГТУ.758755.563", "disk": "МГТУ.758754.564"}
# исполнение на покупных стойках (params._fs, pkg\stands.py): новые обозначения (ПРАВИЛА_КД.md, семейство cube_ant)
DES_FS = {"assembly": "МГТУ.464656.572", "bottom": "МГТУ.758755.573", "hat": "МГТУ.758755.574", "disk": "МГТУ.758754.575"}
# исполнение под колпаком PETG (09.12, блок 581-599)
DES_CAP = {"assembly": "МГТУ.464656.581", "bottom": "МГТУ.758755.582", "hat": "МГТУ.758755.583", "disk": "МГТУ.758754.584",
           "cap": "МГТУ.468584.589", "skirt": "МГТУ.741124.590", "collar": "МГТУ.741124.591"}
DES_CAPS = dict(DES_CAP, assembly="МГТУ.464656.592", bottom="МГТУ.758755.593", hat="МГТУ.758755.594",
                disk="МГТУ.758754.595", cap="МГТУ.468584.596")
BUMP_H = 1.9                                                # бампер под упором колпака, сжатая высота в модели
DES_JSON = ROOT / "pkg" / "kd_names.json"
IGNORE = ["*.lok", "Temp", "SolCoef*", "FieldSetFile*"]
DROP_FILES = ("Result/output.txt", "Result/output.json")   # журнал окна сообщений CST (путь и метка расчёта)
VAR = "sHist"
FILM_EPS, FILM_TAND = "3.4", "0.005"                        # типичный полиимид, уточнить по паспорту плёнки
TOL_BB, TOL_V = 1e-4, 1e-6                                  # мм; доля объёма
CHECK_VERSION = "cube_ant gen_cst v2"
# ключ --solver fd: настройки частотного решателя как у fdcheck.py по умолчанию (fd_history), но без плоскостей симметрии
# и без удаления мониторов дальнего поля; типы как у argparse fdcheck.py (от них зависит запись чисел в истории)
FD_DEF = dict(f1=0.8, f2=2.0, cpw=6, cpb=10, minp=3, maxp=10, dS=0.01, checks=2,
              adapt=[0.88, 0.92, 0.96, 1.71, 1.795, 1.88], threads=16, bc="Default")
FD_SWEEP_MIN = 15
FD_CAPS = {"macro": dict(freq="fd frequency range", sym="fd symmetry planes",
                         mesh="fd tetrahedral mesh", adapt="fd mesh adaptation", solver="fd solver"),
           "fdcheck": dict(freq="fdcheck: frequency range", sym="fdcheck: symmetry planes",
                           mesh="fdcheck: tetrahedral mesh", adapt="fdcheck: mesh adaptation",
                           solver="fdcheck: FD solver")}
FD_PREFIX = "fdcheck:"                                      # шаги, которые fdcheck.py дописал в историю проекта расчёта
FD_DEL, FD_MON = "fdcheck: delete farfield monitors", "fdcheck: farfield monitors"   # удаление и пересоздание (--ff 1)
FD_TIME, FD_MEM, FD_DS_REF = (20, 30), 12, 0.02             # полные модели FD с критерием 0,02 на 16 потоках, мин и ГБ
                                                            # (fdcheck\ЗАМЕТКИ.md: 21 мин 11,4 ГБ; F1_c2 34 мин 11,1 ГБ)
IGNORE_FD_FF = ["*.lok", "Temp"]                            # FD с ДН: сохранённые решения (SolCoef*, FieldSetFile*)
                                                            # в копии остаются, ДН открывается как в расчёте
COUNT_RU = {1: "один", 2: "два", 3: "три", 4: "четыре"}
TR = str.maketrans({"–": "-", "—": "-", "×": "x", "°": " deg", "ε": "eps", "⌀": "D", "Ø": "D", "≤": "<=", "≥": ">=",
                    "±": "+-", "μ": "u", "·": "*"})


# ============================================================ числа и текст
def en_g(v, nd=3):
    """Число без лишних нулей после точки (0.764; 56.87; 7; -50)."""
    s = "%.*f" % (nd, float(v))
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def ru_g(v, nd=3):
    """То же с десятичной запятой (0,764; 56,87; 7; -50)."""
    return en_g(v, nd).replace(".", ",")


def ru1(v):
    return ("%.1f" % float(v)).replace(".", ",")


def thousands(n):
    return "{:,}".format(int(n)).replace(",", " ")


def plural(n, forms):
    """1 тело, 2 тела, 5 тел."""
    n = abs(int(n))
    if n % 10 == 1 and n % 100 != 11:
        return forms[0]
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return forms[1]
    return forms[2]


def ascii_text(s):
    t = str(s).translate(TR)
    t = t.replace("МГТУ", "MGTU").replace("СБ", "SB")
    return t.encode("ascii", "replace").decode("ascii")


def sci_ru(v):
    """3,56·10⁷ для проводимостей."""
    e = int(math.floor(math.log10(abs(v))))
    sup = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
    return "%s·10%s" % (ru_g(v / 10 ** e, 2), str(e).translate(sup))


def mb(n_bytes):
    return n_bytes / 2 ** 20


# ============================================================ шаги истории
class _Rec:
    """Подставной проект: собирает то, что cubelib.build отдал бы CST через model3d.add_to_history."""

    def __init__(self):
        self.steps = []
        rec = self

        class _H:
            def add_to_history(self, cap, code):
                rec.steps.append((str(cap), str(code)))

        class _S:
            def execute_vba_code(self, code, timeout=None):
                raise RuntimeError("cubelib.build исполнил VBA мимо истории: в макрос это не попадёт")

        self.model3d, self.schematic = _H(), _S()


def code_lines(code):
    lines = [ln.rstrip("\r") for ln in str(code).split("\n")]
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def norm(lines):
    return [x.rstrip() for x in lines if x.strip()]


def rename_mats(lines, mp):
    """Имена материалов в строках шагов (в кавычках: .Name "Diel2", .Material "Diel2") по словарю mp."""
    if not mp:
        return list(lines)
    out = []
    for ln in lines:
        for a, b in mp.items():
            ln = ln.replace('"%s"' % a, '"%s"' % b)
        out.append(ln)
    return out


def record_steps(Q, mesh, ffl):
    rec = _Rec()
    L.build(rec, Q, mesh, ffl)
    return [dict(cap=c, code=code_lines(s)) for c, s in rec.steps]


def read_history(hp):
    """ModelHistory.json проекта -> [{cap, code, hidden}] или None."""
    hp = Path(hp)
    if not hp.exists():
        return None
    H = json.loads(hp.read_text(encoding="utf-8"))["history"]
    return [dict(cap=h["caption"], code=[x.rstrip("\r") for x in (h["code"] if isinstance(h["code"], list)
                                                                  else str(h["code"]).splitlines())],
                 hidden=bool(h.get("hidden"))) for h in H]


def compare_steps(a, b, la="макрос", lb="проект"):
    """Шаги a и b ([{cap, code}]) построчно (пустые строки и хвостовые пробелы не в счёт). -> список различий."""
    diffs = []
    ca, cb = [s["cap"] for s in a], [s["cap"] for s in b]
    if ca != cb:
        diffs.append("состав или порядок шагов: %s %s, %s %s" % (la, ca, lb, cb))
    for x, y in zip(a, b):
        p, r = norm(x["code"]), norm(y["code"])
        if x["cap"] != y["cap"] or p != r:
            i = next((j for j, (u, v) in enumerate(zip(p, r)) if u != v), min(len(p), len(r)))
            diffs.append("шаг %r, строка %d: %s %r, %s %r" % (x["cap"], i + 1, la, p[i] if i < len(p) else None,
                                                              lb, r[i] if i < len(r) else None))
    return diffs


GPU_TRUE = '.HardwareAcceleration "True"'
GPU_FALSE = '.HardwareAcceleration "False"'


def mark_gpu(steps):
    """Строка ускорения на видеокарте (шаг acceleration) становится условной: useGPU."""
    for s in steps:
        s["gpu_line"] = None
        if s["cap"] == "acceleration":
            for i, ln in enumerate(s["code"]):
                if ln.strip() == GPU_TRUE:
                    s["gpu_line"] = i
    return any(s["gpu_line"] is not None for s in steps)


FILM_HOLE_MAX, PIN_HOLE_ADD = 10.0, 0.2       # правило прокладки в чертежах (gen_drw): отверстие под кабель не
                                              # открывает торцы штырей нижней платы, отверстие под штырь = ⌀ + 0,2


def film_hole_d(Q):
    """Отверстие плёнки (прокладки) под кабель у точки питания по правилу чертежей: не больше 10 мм и на 1 мм не
    доходит до отверстий штырей, начинающихся на нижней плате (шаг 0,5 мм). 0, если штырей там нет."""
    xf, yf = float(Q["xf"]), float(Q["yf"])
    ds = []
    for p in Q["pins"]:
        if abs(float(p.get("h1", 0.0))) < 1e-9:
            hd = math.ceil((2 * float(p.get("r", 0.5)) + PIN_HOLE_ADD) / 0.05 - 1e-6) * 0.05
            ds.append(math.hypot(float(p["x"]) - xf, float(p["y"]) - yf) - hd / 2)
    if not ds:
        return min(FILM_HOLE_MAX, float(Q["d_h"]))
    return max(0.0, min(FILM_HOLE_MAX, math.floor((min(ds) - 1.0) * 2 / 0.5) * 0.5))


def drw_geometry(m):
    """Геометрия чертежей пакета (gen_drw.build_geometry рядом с этим файлом), если он есть и строит этот расчёт:
    отверстие прокладки и обозначения деталей. -> (G или None, текст ошибки)."""
    try:
        here = str(Path(__file__).resolve().parent)
        if here not in sys.path:
            sys.path.insert(0, here)
        import gen_drw
        return gen_drw.build_geometry(m), ""
    except Exception as e:
        return None, repr(e)[:300]


def film_step(Q, fh):
    """Необязательный шаг макроса: плёнка полиимида (прокладка) в зазоре g_air под нижней платой (в расчёте воздух),
    по контуру нижней платы, с отверстием fh под кабель у точки питания, как в чертежах. Значения eps и tand
    подставляются переменными макроса."""
    g = float(Q["g_air"])
    if g <= 1e-9 or not Q["board"]:
        return None
    x1, x2 = Q["xp"] - Q["Lp"] / 2, Q["xp"] + Q["Lp"] / 2
    y1, y2 = Q["yp"] - Q["Wp"] / 2, Q["yp"] + Q["Wp"] / 2
    code = ['With Material', '.Reset', '.Name "Film"', '.Type "Normal"', '.Epsilon "{eps}"', '.Mue "1"',
            '.TanD "{tand}"', '.TanDFreq "1.0"', '.TanDGiven "True"', '.TanDModel "ConstTanD"',
            '.Colour "0.85", "0.55", "0.1"', '.Create', 'End With']
    code += code_lines(L._brick("Film", "film", "Film", x1, x2, y1, y2, 0.0, g))
    hole = fh > 1e-9
    if hole:
        code += code_lines(L._cyl("FilmHole", "film", "Film", float(Q["xf"]), float(Q["yf"]), fh / 2, -0.01, g + 0.01))
        code.append('Solid.Subtract "film:Film", "film:FilmHole"')
    vol = (x2 - x1) * (y2 - y1) * g - (math.pi * (fh / 2) ** 2 * g if hole else 0.0)
    return dict(cap="film", after="board", code=code, vol=vol, bb=[x1, x2, y1, y2, 0.0, g], hole=hole, d=fh)


def expected_steps(steps, film, gpu, use_film):
    """Шаги, которые макрос добавит в историю при данных флагах."""
    out = []
    for s in steps:
        code = list(s["code"])
        if s.get("gpu_line") is not None:
            code[s["gpu_line"]] = GPU_TRUE if gpu else GPU_FALSE
        out.append(dict(cap=s["cap"], code=code))
        if use_film and film and s["cap"] == film["after"]:
            out.append(dict(cap=film["cap"], code=[ln.replace("{eps}", FILM_EPS).replace("{tand}", FILM_TAND)
                                                   for ln in film["code"]]))
    return out


# ============================================================ частотный решатель (--solver fd)
def fd_params(d=None):
    """Настройки FD: значения из d (metrics.json, ключ fd) поверх FD_DEF, в типах argparse fdcheck.py."""
    p = dict(FD_DEF)
    for k in FD_DEF:
        if d and d.get(k) is not None:
            p[k] = d[k]
    for k in ("cpw", "cpb", "minp", "maxp", "checks", "threads"):
        p[k] = int(p[k])
    for k in ("f1", "f2", "dS"):
        p[k] = float(p[k])
    p["adapt"] = [float(x) for x in p["adapt"]]
    p["bc"] = str(p["bc"])
    return p


def fd_steps(p, sym=False, add_mon=True, style="macro"):
    """Шаги частотного решателя в историю, строка в строку как fdcheck.fd_history при тех же настройках p (fd_params):
    полоса, [плоскости симметрии x = 0 и y = 0], тетраэдры, адаптация, решатель. add_mon: решатель добавляет частоты
    мониторов дальнего поля к своим отсчётам (fdcheck --ff 1 и макрос, где мониторы есть; fdcheck без --ff удалял
    мониторы и ставил False). Шаги fdcheck удаления и пересоздания мониторов сюда не входят, они сверяются отдельно.
    style: подписи шагов макроса (fd ...) или fdcheck (fdcheck: ...)."""
    c = FD_CAPS[style]
    items = []
    items.append((c["freq"], 'Solver.FrequencyRange "%g", "%g"' % (p["f1"], p["f2"])))
    if sym:
        items.append((c["sym"], 'With Boundary\n.Xsymmetry "magnetic"\n.Ysymmetry "magnetic"\n.Zsymmetry "none"\nEnd With'))
    items.append((c["mesh"],
                  'With Mesh\n.MeshType "Tetrahedral"\nEnd With\n'
                  'On Error Resume Next\n'
                  'Mesh.SetParallelMesherMode "Tet", "user-defined"\n'
                  'Mesh.SetMaxParallelMesherThreads "Tet", "' + str(p["threads"]) + '"\n'
                  'On Error GoTo 0\n'
                  'With MeshSettings\n.SetMeshType "Tet"\n.Set "Version", 1%\n'
                  '.Set "StepsPerWaveNear", "' + str(p["cpw"]) + '"\n.Set "StepsPerWaveFar", "' + str(p["cpw"]) + '"\n'
                  '.Set "StepsPerBoxNear", "' + str(p["cpb"]) + '"\n.Set "StepsPerBoxFar", "1"\n'
                  '.Set "VolMeshGradation", "1.5"\n.Set "SrfMeshGradation", "1.5"\nEnd With'))
    items.append((c["adapt"],
                  'With MeshAdaption3D\n.SetType "HighFrequencyTet"\n.SetAdaptionStrategy "Energy"\n'
                  '.MinPasses "' + str(p["minp"]) + '"\n.MaxPasses "' + str(p["maxp"]) + '"\n'
                  '.MaxDeltaS "' + str(p["dS"]) + '"\n.NumberOfDeltaSChecks "' + str(p["checks"]) + '"\n'
                  '.MultiFrequencyRefinement "True"\nEnd With'))
    ad = "".join('.AddSampleInterval "%g", "%g", "1", "Single", "True"\n' % (f, f) for f in p["adapt"])
    items.append((c["solver"],
                  'ChangeSolverType "HF Frequency Domain"\n'
                  'With FDSolver\n.SetMethod "Tetrahedral", "General purpose"\n.OrderTet "Second"\n'
                  '.MixedOrderTet "False"\n.Stimulation "All", "1"\n.MeshAdaptionTet "True"\n'
                  '.AutoNormImpedance "True"\n.NormingImpedance "50"\n.AddMonitorSamples "' +
                  ("True" if add_mon else "False") + '"\n'
                  '.ExtrudeOpenBC "True"\n.TDCompatibleMaterials "True"\n.SetOpenBCTypeTet "' + p["bc"] + '"\n'
                  '.ResetSampleIntervals "all"\n' + ad +
                  '.AddSampleInterval "", "", "", "Automatic", "False"\n'
                  '.SetNumberOfResultDataSamples "' + str(int(round((p["f2"] - p["f1"]) / 0.001)) + 1) + '"\n'
                  '.UseParallelization "True"\n.MaxCPUs "' + str(p["threads"]) + '"\n'
                  '.MaximumNumberOfCPUDevices "1"\n.UseDistributedComputing "False"\nEnd With\n'
                  'On Error Resume Next\nFDSolver.SweepMinimumSamples "' + str(FD_SWEEP_MIN) + '"\nOn Error GoTo 0'))
    return [dict(cap=cap, code=code_lines(s)) for cap, s in items]


def mhz_list(fs, lang="ru"):
    """880, 920 и 960 (en: 880, 920, 960)."""
    v = ["%d" % round(float(f) * 1000) for f in fs]
    if lang != "ru" or len(v) < 2:
        return ", ".join(v)
    return ", ".join(v[:-1]) + " и " + v[-1]


def fd_diffs(pm, pr, sym_run, ff_deleted, lang="ru"):
    """Чем проект расчёта отличается от макроса: настройки pr (расчёт) против pm (макрос), симметрия, мониторы."""
    ru = lang == "ru"
    g = ru_g if ru else en_g
    out = []
    if sym_run:
        out.append("посчитана четверть модели с магнитными плоскостями симметрии x = 0 и y = 0 (конструкция и ввод "
                   "зеркальны по x и по y, упрощение точное)" if ru else
                   "quarter model with magnetic symmetry planes x = 0 and y = 0")
    if ff_deleted:
        out.append("мониторы дальнего поля перед расчётом удалены, ДН в проекте нет" if ru else
                   "farfield monitors deleted before the run (no farfield results in the project)")
    if (pr["dS"], pr["checks"]) != (pm["dS"], pm["checks"]):
        out.append(("критерий адаптации: изменение S-параметров не больше %s %s %s подряд вместо %s%s" % (
            g(pr["dS"], 4), COUNT_RU.get(pr["checks"], str(pr["checks"])),
            plural(pr["checks"], ("проход", "прохода", "проходов")), g(pm["dS"], 4),
            "" if pr["checks"] == pm["checks"] else " %s %s" % (COUNT_RU.get(pm["checks"], str(pm["checks"])), plural(
                pm["checks"], ("проход", "прохода", "проходов")))))
            if ru else "adaptation criterion dS %s x %d instead of %s x %d" % (g(pr["dS"], 4), pr["checks"],
                                                                              g(pm["dS"], 4), pm["checks"]))
    if (pr["minp"], pr["maxp"]) != (pm["minp"], pm["maxp"]):
        out.append(("от %d до %d проходов адаптации вместо %d-%d" if ru else "%d...%d passes instead of %d...%d") % (
            pr["minp"], pr["maxp"], pm["minp"], pm["maxp"]))
    if [round(f, 4) for f in pr["adapt"]] != [round(f, 4) for f in pm["adapt"]]:
        out.append(("адаптация на %s МГц" % mhz_list(pr["adapt"])) if ru else
                   "adaptation at %s MHz" % mhz_list(pr["adapt"], "en"))
    if (pr["f1"], pr["f2"]) != (pm["f1"], pm["f2"]):
        out.append(("полоса %s-%s ГГц" if ru else "band %s-%s GHz") % (g(pr["f1"]), g(pr["f2"])))
    if (pr["cpw"], pr["cpb"]) != (pm["cpw"], pm["cpb"]):
        out.append(("начальная сетка %d шагов на длину волны и %d на габарит модели" if ru else
                    "initial mesh %d steps per wavelength, %d per box") % (pr["cpw"], pr["cpb"]))
    if pr["threads"] != pm["threads"]:
        out.append(("%d потоков процессора" if ru else "%d CPU threads") % pr["threads"])
    if pr["bc"] != pm["bc"]:
        out.append(("открытая граница %s" if ru else "open boundary type %s") % pr["bc"])
    return out


# ============================================================ макрос
def q(s):
    return '"' + s.replace('"', '""') + '"'


def vb_line(ln, ind, placeholders=False):
    if placeholders:
        parts = [p for p in re.split(r"(\{eps\}|\{tand\})", ln) if p]
        expr = " & ".join({"{eps}": "epsFilm", "{tand}": "tandFilm"}.get(p, q(p)) if p in ("{eps}", "{tand}")
                          else q(p) for p in parts)
    else:
        expr = q(ln)
    return "%s%s = %s & %s & vbLf" % (ind, VAR, VAR, expr or '""')


def make_bas(header, steps, film):
    has_gpu = any(s.get("gpu_line") is not None for s in steps)
    out = [("' " + h) if h else "'" for h in header]
    out += ["Option Explicit", "", "Sub Main()", "  Dim %s As String" % VAR]
    if has_gpu:
        out += ["  Dim useGPU As Boolean",
                "  ' True: GPU acceleration of the TD solver, as in the source run (needs a supported GPU)",
                "  useGPU = False"]
    if film:
        out += ["  Dim useFilm As Boolean",
                "  Dim epsFilm As String",
                "  Dim tandFilm As String",
                "  ' True: fills the air gap under the bottom board with the insulating film (not in the source run);",
                "  ' epsFilm and tandFilm are typical polyimide values, check the film datasheet",
                "  useFilm = False",
                '  epsFilm = "%s"' % FILM_EPS,
                '  tandFilm = "%s"' % FILM_TAND]
    for s in steps:
        out.append('  %s = ""' % VAR)
        for i, ln in enumerate(s["code"]):
            if i == s.get("gpu_line"):
                out += ["  If useGPU Then", vb_line(GPU_TRUE, "    "), "  Else", vb_line(GPU_FALSE, "    "), "  End If"]
            else:
                out.append(vb_line(ln, "  "))
        out.append("  AddToHistory %s, %s" % (q(s["cap"]), VAR))
        if film and s["cap"] == film["after"]:
            out += ["  If useFilm Then", '    %s = ""' % VAR]
            out += [vb_line(ln, "    ", placeholders=True) for ln in film["code"]]
            out += ["    AddToHistory %s, %s" % (q(film["cap"]), VAR), "  End If"]
    out += ["  Plot.ZoomToStructure", "End Sub"]
    txt = "\r\n".join(out) + "\r\n"
    txt.encode("ascii")                                  # только ASCII (ошибка, если нет)
    return txt


def _concat(expr):
    """'"a""b" & var & vbLf' -> [('s', 'a"b'), ('v', 'var'), ('v', 'vbLf')]."""
    parts, i, n = [], 0, len(expr)
    while i < n:
        while i < n and expr[i] == " ":
            i += 1
        if i >= n:
            break
        if expr[i] == '"':
            j, buf = i + 1, []
            while True:
                if j >= n:
                    raise ValueError("незакрытая кавычка: %r" % expr)
                if expr[j] == '"':
                    if j + 1 < n and expr[j + 1] == '"':
                        buf.append('"')
                        j += 2
                        continue
                    break
                buf.append(expr[j])
                j += 1
            parts.append(("s", "".join(buf)))
            i = j + 1
        else:
            mm = re.match(r"[A-Za-z_]\w*", expr[i:])
            if not mm:
                raise ValueError("не разобрать выражение: %r" % expr[i:])
            parts.append(("v", mm.group(0)))
            i += mm.end()
        while i < n and expr[i] == " ":
            i += 1
        if i < n:
            if expr[i] != "&":
                raise ValueError("ожидался &: %r" % expr[i:])
            i += 1
    return parts


def simulate_bas(txt, flags):
    """Исполнить подмножество VBA, из которого состоит макрос (Dim, флаги, строки sHist, If/Else/End If,
    AddToHistory), и вернуть добавленные шаги. Любая другая строка - ошибка. flags: {"useGPU": bool, ...}."""
    if "\r\n" not in txt or re.search(r"(?<!\r)\n", txt):
        raise ValueError("макрос не в CRLF")
    txt.encode("ascii")
    bools, strs, declared = dict(flags), {}, set()
    steps, cur, stack, state = [], None, [], "head"
    for no, raw in enumerate(txt.split("\r\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("'"):
            continue
        active = all(a for a, _ in stack)
        if state == "head":
            if ln == "Option Explicit":
                continue
            if ln == "Sub Main()":
                state = "body"
                continue
            raise ValueError("строка %d до Sub Main: %r" % (no, ln))
        if state == "end":
            raise ValueError("строка %d после End Sub: %r" % (no, ln))
        mm = re.fullmatch(r"Dim (\w+) As (String|Boolean)", ln)
        if mm:
            declared.add(mm.group(1))
            continue
        mm = re.fullmatch(r"If (\w+) Then", ln)
        if mm:
            if mm.group(1) not in bools:
                raise ValueError("строка %d: флаг %s не задан" % (no, mm.group(1)))
            stack.append([bool(bools[mm.group(1)]), False])
            continue
        if ln == "Else":
            if not stack or stack[-1][1]:
                raise ValueError("строка %d: лишний Else" % no)
            stack[-1] = [not stack[-1][0], True]
            continue
        if ln == "End If":
            if not stack:
                raise ValueError("строка %d: лишний End If" % no)
            stack.pop()
            continue
        if ln == "End Sub":
            if stack:
                raise ValueError("End Sub внутри If")
            state = "end"
            continue
        if ln == "Plot.ZoomToStructure":
            continue
        mm = re.fullmatch(r"(\w+) = (True|False)", ln)
        if mm:
            if mm.group(1) not in declared:
                raise ValueError("строка %d: не объявлен %s" % (no, mm.group(1)))
            if active and mm.group(1) not in flags:
                bools[mm.group(1)] = mm.group(2) == "True"
            continue
        mm = re.fullmatch(r'(\w+) = ("(?:[^"]|"")*")', ln)
        if mm and mm.group(1) != VAR:
            if mm.group(1) not in declared:
                raise ValueError("строка %d: не объявлен %s" % (no, mm.group(1)))
            if active:
                strs[mm.group(1)] = _concat(mm.group(2))[0][1]
            continue
        if ln == '%s = ""' % VAR:
            if active:
                cur = []
            continue
        mm = re.fullmatch(r"%s = %s & (.*) & vbLf" % (VAR, VAR), ln)
        if mm:
            parts = _concat(mm.group(1))
            if active:
                if cur is None:
                    raise ValueError("строка %d: %s не обнулена" % (no, VAR))
                s = ""
                for k, v in parts:
                    if k == "s":
                        s += v
                    elif v in strs:
                        s += strs[v]
                    else:
                        raise ValueError("строка %d: неизвестная переменная %s" % (no, v))
                cur.append(s)
            continue
        mm = re.fullmatch(r'AddToHistory ("(?:[^"]|"")*"), %s' % VAR, ln)
        if mm:
            if active:
                steps.append(dict(cap=_concat(mm.group(1))[0][1], code=cur or []))
                cur = None
            continue
        raise ValueError("строка %d не из ожидаемых: %r" % (no, ln))
    if state != "end":
        raise ValueError("нет End Sub")
    return steps


def with_balance(lines):
    d = 0
    for ln in lines:
        s = ln.strip()
        if s.startswith("With "):
            d += 1
        elif s == "End With":
            d -= 1
            if d < 0:
                return False
    return d == 0


# ============================================================ описание модели
def _info(it):
    if "rect" in it:
        x1, x2, y1, y2 = [float(v) for v in it["rect"]]
        return dict(kind="rect", cx=(x1 + x2) / 2, cy=(y1 + y2) / 2, dx=abs(x2 - x1), dy=abs(y2 - y1),
                    area=abs(x2 - x1) * abs(y2 - y1))
    if "circ" in it:
        c = [float(v) for v in it["circ"]]
        r, ri = c[2], (c[3] if len(c) > 3 else 0.0)
        return dict(kind="circ", cx=c[0], cy=c[1], r=r, ri=ri, area=math.pi * (r * r - ri * ri))
    if "poly" in it:
        p = [(float(x), float(y)) for x, y in it["poly"]]
        a = 0.5 * abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))))
        xs, ys = [u for u, _ in p], [v for _, v in p]
        return dict(kind="poly", cx=sum(xs) / len(xs), cy=sum(ys) / len(ys), dx=max(xs) - min(xs), dy=max(ys) - min(ys),
                    area=a)
    if "path" in it:
        p = [(float(x), float(y)) for x, y in it["path"]]
        ln = sum(math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]) for i in range(len(p) - 1))
        xs, ys = [u for u, _ in p], [v for _, v in p]
        return dict(kind="path", cx=sum(xs) / len(xs), cy=sum(ys) / len(ys), dx=max(xs) - min(xs),
                    dy=max(ys) - min(ys), area=ln * float(it["w"]), w=float(it["w"]), length=ln)
    return dict(kind="?", cx=0.0, cy=0.0, area=0.0)


def _near(x, y, u, v, tol=1e-6):
    return abs(x - u) < tol and abs(y - v) < tol


def shape_ru(i):
    if i["kind"] == "rect":
        return "%s × %s мм" % (ru_g(i["dx"]), ru_g(i["dy"]))
    if i["kind"] == "circ":
        return ("⌀%s мм" % ru_g(2 * i["r"])) if not i["ri"] else "кольцо ⌀%s/⌀%s мм" % (ru_g(2 * i["r"]), ru_g(2 * i["ri"]))
    if i["kind"] == "poly":
        return "многоугольник %s × %s мм" % (ru_g(i["dx"]), ru_g(i["dy"]))
    if i["kind"] == "path":
        return "дорожка шириной %s мм длиной %s мм" % (ru_g(i["w"]), ru_g(i["length"]))
    return "?"


def shape_en(i):
    if i["kind"] == "rect":
        return "%s x %s mm" % (en_g(i["dx"]), en_g(i["dy"]))
    if i["kind"] == "circ":
        return ("D%s mm" % en_g(2 * i["r"])) if not i["ri"] else "ring D%s/D%s mm" % (en_g(2 * i["r"]), en_g(2 * i["ri"]))
    if i["kind"] == "poly":
        return "polygon %s x %s mm" % (en_g(i["dx"]), en_g(i["dy"]))
    if i["kind"] == "path":
        return "track %s mm wide, %s mm long" % (en_g(i["w"]), en_g(i["length"]))
    return "?"


def dims_ru(i, t):
    """Плата: 100 × 100 × 0,764 мм или ⌀60 × 0,764 мм."""
    if i["kind"] == "rect":
        return "%s × %s × %s мм" % (ru_g(i["dx"]), ru_g(i["dy"]), ru_g(t))
    if i["kind"] == "circ" and not i["ri"]:
        return "⌀%s × %s мм" % (ru_g(2 * i["r"]), ru_g(t))
    return "%s, толщина %s мм" % (shape_ru(i), ru_g(t))


def dims_en(i, t):
    if i["kind"] == "rect":
        return "%s x %s x %s mm" % (en_g(i["dx"]), en_g(i["dy"]), en_g(t))
    if i["kind"] == "circ" and not i["ri"]:
        return "D%s x %s mm" % (en_g(2 * i["r"]), en_g(t))
    return "%s, %s mm thick" % (shape_en(i), en_g(t))


def fref_boundary(Q, ffl):
    """Частота, по которой cubelib задаёт расстояние до открытой границы (как в cubelib.build)."""
    return min([Q["fmin"] + 0.5 * (Q["fmax"] - Q["fmin"])] + [f for f in ffl if f >= 0.75])


def pos_text(pts, lang="ru"):
    """Положение группы точек: по диагоналям, на осях на радиусе, на оси x по обе стороны, иначе перечнем."""
    pts = [(round(float(x), 4), round(float(y), 4)) for x, y in pts]
    n = len(pts)
    ru = lang == "ru"
    g = ru_g if ru else en_g
    pm = "±" if ru else "+-"
    mm_ = " мм" if ru else " mm"
    ax, ay = {abs(x) for x, _ in pts}, {abs(y) for _, y in pts}
    quads = {(x > 0, y > 0) for x, y in pts}
    if n == 4 and len(ax) == 1 and len(ay) == 1 and min(ax) > 0 and min(ay) > 0 and len(quads) == 4:
        a, b = ax.pop(), ay.pop()
        if abs(a - b) < 1e-6:
            return ("по диагоналям в точках x = ±%s мм, y = ±%s мм (на радиусе %s мм)" % (g(a), g(b), g(math.hypot(a, b)))
                    if ru else "on the diagonals at x, y = +-%s mm (radius %s mm)" % (g(a), g(math.hypot(a, b))))
        return ("в точках x = ±%s мм, y = ±%s мм" % (g(a), g(b)) if ru else "at x = +-%s mm, y = +-%s mm" % (g(a), g(b)))
    rs = {round(math.hypot(x, y), 4) for x, y in pts}
    on_axes = all(abs(x) < 1e-6 or abs(y) < 1e-6 for x, y in pts)
    if on_axes and len(rs) == 1 and min(rs) > 0:
        r = rs.pop()
        xs = sorted(x for x, y in pts if abs(y) < 1e-6)
        ys = sorted(y for x, y in pts if abs(x) < 1e-6)
        if n == 4 and len(xs) == 2 and len(ys) == 2 and xs[0] < 0 < xs[1] and ys[0] < 0 < ys[1]:
            return ("на осях x и y на радиусе %s мм" % g(r)) if ru else "on the x and y axes at r = %s mm" % g(r)
        if n == 2 and len(xs) == 2 and xs[0] < 0 < xs[1]:
            return ("на оси x в точках x = %s%s мм" % (pm, g(r))) if ru else "on the x axis at x = +-%s mm" % g(r)
        if n == 2 and len(ys) == 2 and ys[0] < 0 < ys[1]:
            return ("на оси y в точках y = %s%s мм" % (pm, g(r))) if ru else "on the y axis at y = +-%s mm" % g(r)
    if n == 1 and _near(pts[0][0], pts[0][1], 0, 0):
        return "в центре" if ru else "in the centre"
    sep = " и " if ru else " and "
    return ("в точках " if ru else "at ") + sep.join("x = %s, y = %s%s" % (g(x), g(y), mm_) for x, y in pts)


def diel_names(Q):
    """Имена диэлектриков плат slabs в модели, как их даёт cubelib.build: ([имя по порядку slabs], {имя: (ε, tg δ)})."""
    dmat, names = {}, []
    for it in Q["slabs"]:
        key = (float(it.get("eps", Q["eps"])), float(it.get("tand", Q["tand"])))
        nm = next((n for n, v in dmat.items() if v == key), None)
        if nm is None:
            nm = "Diel%d" % (len(dmat) + 1)
            dmat[nm] = key
        names.append(nm)
    return names, dmat


def same_diel(Q):
    """У всех плат (нижняя и slabs) одни ε и tg δ (тогда README и заголовок говорят «FR4 всех плат»)."""
    _, dmat = diel_names(Q)
    return all(abs(e - float(Q["eps"])) < 1e-12 and abs(t - float(Q["tand"])) < 1e-12 for e, t in dmat.values())


def mats_ru(D, Q):
    """Предложение README о материалах плат: одно для всех плат или по каждой плате (реальный стек - по слоям)."""
    tcu = D["tcu"]
    cu = "медь плат %s мкм с проводимостью %s См/м" % (ru_g(1000 * tcu, 1), sci_ru(5.8e7))
    names, dmat = diel_names(Q)
    if same_diel(Q):
        return ("Материалы. FR4 всех плат ε = %s, tg δ = %s (постоянный), %s. FR4 плат шляпы и диска в модели назван "
                "%s, у него те же ε и tg δ." % (ru_g(Q["eps"]), ru_g(Q["tand"]), cu, "/".join(sorted(dmat)) or "Diel1"))
    roles = {}
    for b in D["boards"]:
        roles.setdefault(names[b["k"]], []).append({"hat": "шляпы", "disk": "диска"}.get(b.get("role"), "на высоте %s мм"
                                                                                       % ru_g(D["zt"] + b["h"])))
    sl = ", ".join("FR4 плат%s %s ε = %s, tg δ = %s (в модели %s)" % (
        "ы" if len(v) == 1 else "", " и ".join(v), ru_g(dmat[nm][0]), ru_g(dmat[nm][1], 4), nm)
        for nm, v in roles.items())
    F = D.get("film")
    if F:
        bot = "нижняя плата с прокладкой одним слоем ε = %s, tg δ = %s (в модели FR4)" % (ru_g(Q["eps"]),
                                                                                        ru_g(Q["tand"], 4))
    else:
        bot = "FR4 нижней платы ε = %s, tg δ = %s (в модели FR4)" % (ru_g(Q["eps"]), ru_g(Q["tand"], 4))
    ny = ""
    if D.get("stands"):                                   # исполнение на стойках: полиамид стоек и головок винтов
        nn = sorted({names[s["k"]] for s in D["stands"]})
        ny = ", полиамид ПА66 стоек и головок винтов ε = %s, tg δ = %s (в макросе %s, в проекте расчёта %s)" % (
            ru_g(dmat[nn[0]][0]), ru_g(dmat[nn[0]][1], 4), ST.NYLON_CST, "/".join(nn))
    return "Материалы (ε и tg δ постоянные). %s, %s%s, %s." % (sl, bot, ny, cu)


def mats_en(D, Q):
    """Строка заголовка макроса о материалах (латиница)."""
    tcu = D["tcu"]
    names, dmat = diel_names(Q)
    if same_diel(Q):
        return "FR4 eps %s, tanD %s (Diel1 = the same FR4 of the upper boards), copper %s um 5.8e7 S/m, Al 3.56e7 S/m." % (
            en_g(Q["eps"]), en_g(Q["tand"]), en_g(1000 * tcu, 1))
    roles = {}
    for b in D["boards"]:
        roles.setdefault(names[b["k"]], []).append(b.get("role") or "board")
    sl = "; ".join("%s = FR4 of the %s board%s, eps %s, tanD %s" % (nm, " and ".join(v), "s" if len(v) > 1 else "",
                                                                     en_g(dmat[nm][0], 4), en_g(dmat[nm][1], 5))
                   for nm, v in roles.items())
    bot = ("FR4 = bottom board and gasket as one layer, eps %s, tanD %s" if D.get("film") else
           "FR4 = bottom board, eps %s, tanD %s") % (en_g(Q["eps"], 4), en_g(Q["tand"], 5))
    if D.get("stands"):                                   # исполнение на стойках: полиамид под своим именем
        nn = sorted({names[s["k"]] for s in D["stands"]})
        sl += "; %s = polyamide PA66 of the standoffs and screw heads, eps %s, tanD %s (%s in the source project)" % (
            ST.NYLON_CST, en_g(dmat[nn[0]][0], 4), en_g(dmat[nn[0]][1], 5), "/".join(nn))
    return "Materials: %s; %s; copper %s um 5.8e7 S/m, Al 3.56e7 S/m." % (bot, sl, en_g(1000 * tcu, 1))


def describe(Q, geo):
    """Части модели по params: ящик, плёнка, нижняя плата и медь земли, плата шляпы (медь, окна, колечки), плата
    диска (медь, островок ввода), штыри по ролям, питание. ok = False, если строение не узнано (тогда в README
    идёт общий перечень)."""
    zt, tcu, T = L.ztop(Q), float(Q["t_cu"]), L.T_OV
    xf, yf = float(Q["xf"]), float(Q["yf"])
    D = dict(zt=zt, tcu=tcu, h_ant=float(geo["h_ant"]), ok=True, problems=[])
    D["cube"] = dict(on=bool(Q["cube"]), a=float(Q["a_cube"]), t=float(Q["t_w"]), d_h=float(Q["d_h"]),
                     mat="PEC" if str(Q["cube_mat"]).upper() == "PEC" else "Al", hollow=bool(Q["hollow"]))
    D["bottom"] = dict(on=bool(Q["board"]), L=float(Q["Lp"]), W=float(Q["Wp"]), t=float(Q["t_p"]), z1=float(Q["g_air"]),
                       z2=zt, x=float(Q["xp"]), y=float(Q["yp"]))
    # медь нижней платы
    cu = {}
    for it in Q["cu"]:
        g = L._san(it.get("g", "gnd"))
        cu.setdefault(g, dict(adds=[], cuts=[]))["cuts" if it.get("cut") else "adds"].append(_info(it))
    D["cu"] = cu
    # тела вне антенны (колпак, юбка, воротник): по одному телу на группу, как строит cubelib._xbodies
    xg = []
    for it in Q.get("xb") or []:
        g = L._san(it.get("g", "xb%d" % len(xg)))
        if g not in xg:
            xg.append(g)
    D["xb"] = xg
    # листы по группам
    G, order = {}, []
    for it in Q["sheets"]:
        g = L._san(it.get("g", "s"))
        if g not in G:
            G[g] = dict(adds=[], cuts=[], raw=[])
            order.append(g)
        G[g]["cuts" if it.get("cut") else "adds"].append(_info(it))
        G[g]["raw"].append(it)
    for g in order:
        a0 = next(it for it in G[g]["raw"] if not it.get("cut"))
        G[g]["h"] = float(a0.get("h", 0.0))
        G[g]["t"] = float(a0.get("t", tcu))
        G[g]["mat"] = a0.get("mat", "Cu")
        G[g]["area"] = sum(i["area"] for i in G[g]["adds"])
    D["groups"], D["order"] = G, order
    # платы-диэлектрики по высоте (стойки и головки винтов исполнения на стойках - slabs с role, не платы)
    D["stands"] = [dict(k=k, role=it["role"], info=_info(it), h=float(it["h"]), t=float(it["t"]))
                   for k, it in enumerate(Q["slabs"]) if it.get("role")]
    boards = []
    for k, it in sorted(enumerate(Q["slabs"]), key=lambda kv: float(kv[1]["h"])):
        if it.get("role"):
            continue
        top = float(it["h"]) + float(it["t"])
        on = [g for g in order if abs(G[g]["h"] - top) < 1e-6]
        boards.append(dict(k=k, info=_info(it), h=float(it["h"]), t=float(it["t"]), top=top, groups=on,
                           main=max(on, key=lambda g: G[g]["area"]) if on else None,
                           eps=float(it.get("eps", Q["eps"])), tand=float(it.get("tand", Q["tand"]))))
    D["boards"] = boards
    if len(boards) != 2 or not all(b["main"] for b in boards):
        D["ok"] = False
        D["problems"].append("плат-диэлектриков %d, ожидались 2 (шляпа и диск) с медью сверху" % len(boards))
    pins = []
    for k, p in enumerate(Q["pins"]):
        h1, h2, r = float(p.get("h1", 0.0)), float(p["h2"]), float(p.get("r", 0.5))
        pins.append(dict(k=k, x=float(p["x"]), y=float(p["y"]), h1=h1, h2=h2, r=r, mat=p.get("mat", "PEC"),
                         z1=zt + h1, z2=zt + h2 + T, role="other"))
    D["pins"] = pins
    if D["ok"]:
        hat, disk = boards
        hg, dg = G[hat["main"]], G[disk["main"]]
        hat["role"], disk["role"] = "hat", "disk"
        pads = []
        for g in hat["groups"]:
            if g == hat["main"]:
                continue
            inf = G[g]["adds"][0]
            win = next((c for c in hg["cuts"] if c["kind"] == "circ" and _near(c["cx"], c["cy"], inf["cx"], inf["cy"])), None)
            pads.append(dict(g=g, info=inf, win=win))
        feed_win = next((c for c in hg["cuts"] if c["kind"] == "circ" and _near(c["cx"], c["cy"], xf, yf)
                         and all(c is not p["win"] for p in pads)), None)
        other_win = [c for c in hg["cuts"] if c is not feed_win and all(c is not p["win"] for p in pads)]
        hat.update(pads=pads, feed_win=feed_win, other_win=other_win)
        isl = None
        others = []
        for g in disk["groups"]:
            if g == disk["main"]:
                continue
            inf = G[g]["adds"][0]
            if isl is None and _near(inf["cx"], inf["cy"], xf, yf):
                isl = dict(g=g, info=inf, n_adds=len(G[g]["adds"]))
            else:
                others.append(g)
        isl_win = None
        if isl:
            isl_win = next((c for c in dg["cuts"] if _near(c["cx"], c["cy"], xf, yf)), None)
        disk.update(island=isl, island_win=isl_win, others=others,
                    other_win=[c for c in dg["cuts"] if c is not isl_win])
        pad_xy = [(p["info"]["cx"], p["info"]["cy"]) for p in pads]
        for p in pins:
            if abs(p["h2"] - hg["h"]) < 1e-6 and abs(p["h1"]) < 1e-6:
                p["role"] = "jump" if any(_near(p["x"], p["y"], u, v, 1e-3) for u, v in pad_xy) else "hat"
            elif abs(p["h2"] - dg["h"]) < 1e-6:
                p["role"] = "disk"
        if not isl:
            D["problems"].append("островок ввода в центре слоя диска не найден")
    D["vstrips"] = list(Q["vstrips"])
    D["feed"] = dict(kind=Q["feed"], r=float(Q["r_f"]), g_port=float(Q["g_port"]), x=xf, y=yf,
                     z1=zt + tcu + float(Q["g_port"]), z2=zt + float(Q["hf"]) + T, cable=bool(Q["cable"]),
                     L_cab=float(Q["L_cab"]), r_co=float(Q["r_co"]))
    if Q["feed"] not in ("pin", "coax"):
        D["problems"].append("питание %s описано в README в общем виде" % Q["feed"])
    return D


def body_list(Q, D, film=None, des=None):
    """[(компонент:тело, что это по-русски, по-английски)] в порядке построения; des - обозначения деталей."""
    des = des or {}

    def dz(key):
        return (" " + des[key]) if des.get(key) else ""

    out = []
    if Q["cube"]:
        out.append(("cube:Cube", "Ящик.", "box"))
    if Q["board"] and D.get("film"):                     # реальный стек: плата и прокладка одним слоем
        out.append(("board:Sub", "Нижняя плата%s и прокладка%s одним слоем (материал FR4, эквивалентный)." % (
            dz("bottom"), dz("film")), "bottom board and gasket as one layer"))
    elif Q["board"]:
        out.append(("board:Sub", "FR4 нижней платы%s." % dz("bottom"), "bottom board FR4"))
    if film:
        out.append(("film:Film", "Плёнка%s, только при useFilm = True." % ((" (прокладка %s)" % des["film"])
                                                                       if des.get("film") else ""),
                    "film (useFilm = True only)"))
    for g in D["cu"]:
        out.append(("cu:%s" % g, "Медь земли нижней платы." if g == "gnd" else "Медь нижней платы (%s)." % g,
                    "ground copper" if g == "gnd" else "bottom copper"))
    roles = {}
    for b in D["boards"]:
        if b.get("role") == "hat":
            roles[b["main"]] = ("Медь шляпы с окнами.", "hat copper")
            for p in b["pads"]:
                roles[p["g"]] = ("Колечко перемычки.", "jumper ring")
        elif b.get("role") == "disk":
            roles[b["main"]] = ("Медь диска с окном островка.", "disk copper")
            if b["island"]:
                roles[b["island"]["g"]] = ("Островок ввода.", "feed island")
    for g in D["order"]:
        ru, en = roles.get(g, ("Лист меди (%s)." % g, "copper sheet"))
        out.append(("sh:%s" % g, ru, en))
    for b in D["boards"]:
        ru = {"hat": "FR4 платы шляпы%s." % dz("hat"), "disk": "FR4 платы диска%s." % dz("disk")}.get(
            b.get("role"), "FR4 платы на высоте %s мм." % ru_g(D["zt"] + b["h"]))
        en = {"hat": "hat board FR4", "disk": "disk board FR4"}.get(b.get("role"), "board FR4")
        out.append(("slab:D%d" % b["k"], ru, en))
    st_ru = {"st_hat": ("Стойки М3 %s мм под платой шляпы (полиамид ПА66, покупные).", "hat level standoffs (polyamide)"),
             "head_hat": ("Головки винтов стоек на меди шляпы (полиамид).", "screw heads on the hat copper (polyamide)"),
             "st_disk": ("Стойки М3 %s мм под платой диска (полиамид ПА66, покупные).", "disk level standoffs (polyamide)"),
             "head_disk": ("Головки винтов стоек на плате диска (полиамид).", "screw heads on the disk board (polyamide)")}
    for s in D.get("stands") or []:                 # исполнение на стойках: тела в порядке slabs
        ru, en = st_ru.get(s["role"], ("Тело из полиамида.", "polyamide body"))
        out.append(("slab:D%d" % s["k"], ru % ru_g(s["t"]) if "%s" in ru else ru, en))
    xb_ru = {"cap": ("Колпак PETG%s." % dz("cap"), "PETG radome"),
             "floor": ("Дно юбки PETG%s." % dz("skirt"), "PETG skirt floor"),
             "skirt": ("Юбка PETG%s." % dz("skirt"), "PETG skirt"),
             "col": ("Воротник на ящике%s (металл)." % dz("collar"), "metal collar on the box"),
             "frame": ("Рамка установки PETG на грани вокруг нижней платы (выставляет антенну под упоры).",
                       "PETG locating frame"),
             "stop": ("Упоры прижима PETG от крыши колпака (4 цилиндра одним телом, часть колпака%s)." % dz("cap"),
                      "PETG press stops of the radome")}
    for g in D.get("xb") or []:
        ru, en = xb_ru.get(g, ("Тело вне антенны (%s)." % g, "external body"))
        if g.startswith("bump"):
            ru, en = ("Бампер полиуретановый под упором (покупной, в модели высота %s мм)." % ru_g(BUMP_H),
                      "polyurethane bumper under the stop")
        out.append(("xb:%s_0" % g, ru, en))
    pr = {"hat": ("Штыри шляпы%s." % dz("pin_hat"), "hat pins"), "disk": ("Штыри диска%s." % dz("pin_disk"), "disk pins"),
          "jump": ("Перемычки%s." % dz("jump"), "jumpers"), "other": ("Штыри.", "pins")}
    for p in D["pins"]:
        out.append(("pin:Pin%d" % p["k"], pr[p["role"]][0], pr[p["role"]][1]))
    for k, _ in enumerate(D["vstrips"]):
        out.append(("pin:VS%d" % k, "Вертикальная полоса.", "vertical strip"))
    if Q["feed"] in ("pin", "coax"):
        out.append(("feed:FeedPin", "Штырь питания%s." % dz("feed"), "feed pin"))
    if Q["cable"]:
        out.append(("feed:Shield", "Экран кабеля.", "cable shield"))
    if (Q["cable"] or Q["feed"] == "coax_tem") and Q["cb"]:
        out.append(("cb:CbCu", "Медь условной платы управления в ящике.", "control board copper"))
        if Q["board_lossy"]:
            out.append(("cb:CbFR4", "FR4 условной платы управления.", "control board FR4"))
            if Q["cb_bot"]:
                out.append(("cb:CbCuB", "Нижняя медь условной платы управления.", "control board bottom copper"))
    return out


def grouped_bodies(bl):
    """Соседние тела с одним описанием в одну строку: «pin:Pin0, Pin1, Pin2, Pin3. Штыри шляпы.»."""
    out = []
    for name, ru, en in bl:
        comp, nm = name.split(":", 1)
        if out and out[-1][1] == ru and out[-1][0][0].split(":", 1)[0] == comp:
            out[-1][0].append(name)
        else:
            out.append(([name], ru, en))
    res = []
    for names, ru, en in out:
        comp = names[0].split(":", 1)[0]
        txt = names[0] if len(names) == 1 else "%s, %s" % (names[0], ", ".join(n.split(":", 1)[1] for n in names[1:]))
        if ru == "Колечко перемычки." and len(names) > 1:
            ru, en = "Колечки перемычек.", "jumper rings"
        res.append((txt, ru, en, comp))
    return res


# ============================================================ заголовок макроса
def bas_header(D, Q, mesh, ffl, steps, m, same, film, des, fdi=None):
    zt, tcu = D["zt"], D["tcu"]
    c = D["cube"]
    h = ["Antenna B8 (880-960 MHz) + B3 (1710-1880 MHz) on the top face of a metal box, %s." % ascii_text(des["assembly"]),
         "Builds the computed model from scratch in CST Studio Suite 2024 or newer. The model is written in numbers",
         "  (no CST parameters), exactly as in the source CST 2026 project in this folder.",
         "Axes: origin at the centre of the top face of the box, z up, top face at z = 0, all z below from it."]
    if c["on"]:
        h.append("  box: %s cube %s x %s x %s mm, wall %s mm%s, hole D%s mm in the centre of the top face;" % (
            "aluminium" if c["mat"] == "Al" else "PEC", en_g(c["a"]), en_g(c["a"]), en_g(c["a"]), en_g(c["t"]),
            ", hollow" if c["hollow"] else "", en_g(c["d_h"])))
    b = D["bottom"]
    if film:
        h.append("  insulating film %s mm under the bottom board = air gap as in the source run (useFilm = True fills it);"
                 % en_g(b["z1"]))
    F = D.get("film")
    if b["on"] and F:                                     # реальный стек: плата и прокладка одним слоем, как посчитано
        h.append("  bottom board %s (FR4 %s mm, eps %s, tanD %s) on the gasket %s (%s %s mm, eps %s, tanD %s) as one "
                 "equivalent layer %s x %s x %s mm, z = %s...%s mm (material FR4: eps %s, tanD %s, the same capacitance "
                 "per unit area, exact for the field normal to the board), copper %s on top;" % (
                     ascii_text(des["bottom"]), en_g(F["t_board"]), en_g(F["eps_board"]), en_g(F["tand_board"], 4),
                     ascii_text(des.get("film", "")), "polyimide" if F.get("mat", SF.MAT) == SF.MAT else "film",
                     en_g(F["t"]), en_g(F["eps"]), en_g(F["tand"], 4), en_g(b["L"]), en_g(b["W"]), en_g(b["t"]),
                     en_g(b["z1"]), en_g(b["z2"]), en_g(Q["eps"], 4), en_g(Q["tand"], 5),
                     ", ".join(shape_en(i) for g in D["cu"] for i in D["cu"][g]["adds"])))
    elif b["on"]:
        h.append("  bottom board %s: FR4 %s x %s x %s mm, z = %s...%s mm, copper %s on top;" % (
            ascii_text(des["bottom"]), en_g(b["L"]), en_g(b["W"]), en_g(b["t"]), en_g(b["z1"]), en_g(b["z2"]),
            ", ".join(shape_en(i) for g in D["cu"] for i in D["cu"][g]["adds"])))
    if D["ok"]:
        hat, disk = D["boards"]
        hg, dg = D["groups"][hat["main"]], D["groups"][disk["main"]]
        s = "  hat board %s: FR4 %s, bottom at z = %s mm, hat copper %s on top" % (
            ascii_text(des["hat"]), dims_en(hat["info"], hat["t"]), en_g(zt + hat["h"]), shape_en(hg["adds"][0]))
        h.append(s + ",")
        w = []
        if hat["feed_win"]:
            w.append("window D%s mm for the feed pin" % en_g(2 * hat["feed_win"]["r"]))
        if hat["pads"]:
            p0 = hat["pads"][0]
            w.append("%d windows D%s mm with jumper rings D%s mm %s" % (
                len(hat["pads"]), en_g(2 * p0["win"]["r"]) if p0["win"] else "?", en_g(2 * p0["info"]["r"]),
                pos_text([(p["info"]["cx"], p["info"]["cy"]) for p in hat["pads"]], "en")))
        h.append("    " + ", ".join(w) + ";")
        s = "  disk board %s: FR4 %s, bottom at z = %s mm, disk copper %s on top" % (
            ascii_text(des["disk"]), dims_en(disk["info"], disk["t"]), en_g(zt + disk["h"]), shape_en(dg["adds"][0]))
        if disk["island"]:
            isl = disk["island"]["info"]
            s += ","
            h.append(s)
            h.append("    feed island %s in a window %s (ring gap %s mm);" % (
                shape_en(isl), shape_en(disk["island_win"]) if disk["island_win"] else "?",
                en_g(disk["island_win"]["r"] - isl["r"]) if disk["island_win"] and isl["kind"] == "circ" else "?"))
        else:
            h.append(s + ";")
        sts = D.get("stands") or []
        if sts:                                       # исполнение на стойках: стойки, головки винтов, окна под винты
            def grp(role):
                return [s for s in sts if s["role"] == role]
            sh_, sd_, hh_, hd_ = grp("st_hat"), grp("st_disk"), grp("head_hat"), grp("head_disk")
            hw = [c for c in hg["cuts"] if c["kind"] == "circ" and any(_near(c["cx"], c["cy"], s["info"]["cx"],
                                                                              s["info"]["cy"], 1e-3) for s in sh_)]
            h.append("  %d hex standoffs %s mm (polyamide, across flats %s mm) %s from the ground copper to the hat "
                     "board, %d standoffs %s mm %s from the hat copper to the disk board;" % (
                         len(sh_), en_g(sh_[0]["t"]) if sh_ else "?",
                         en_g(min(sh_[0]["info"]["dx"], sh_[0]["info"]["dy"])) if sh_ else "?",
                         pos_text([(s["info"]["cx"], s["info"]["cy"]) for s in sh_], "en"), len(sd_),
                         en_g(sd_[0]["t"]) if sd_ else "?", pos_text([(s["info"]["cx"], s["info"]["cy"]) for s in sd_],
                                                                     "en")))
            h.append("  screw heads D%s x %s mm (polyamide) on the hat copper and on the disk board, %d windows D%s mm "
                     "in the hat copper under the screws (screw shanks and screw holes in FR4 not modelled);" % (
                         en_g(2 * hh_[0]["info"]["r"]) if hh_ else "?", en_g(hh_[0]["t"]) if hh_ else "?", len(hw),
                         en_g(2 * hw[0]["r"]) if hw else "?"))
        roles = [("hat", "hat pins"), ("disk", "disk pins"), ("jump", "jumpers"), ("other", "pins")]
        pp = []
        for role, nm in roles:
            ps = [p for p in D["pins"] if p["role"] == role]
            if ps:
                ds = sorted({round(2 * p["r"], 4) for p in ps})
                pp.append("%d %s D%s mm %s" % (len(ps), nm, "/".join(en_g(d) for d in ds),
                                                pos_text([(p["x"], p["y"]) for p in ps], "en")))
        h.append("  " + ", ".join(pp) + ", feed pin D%s mm in the centre (PEC);" % en_g(2 * D["feed"]["r"]))
    else:
        for bd in D["boards"]:
            h.append("  board FR4 %s, bottom at z = %s mm;" % (dims_en(bd["info"], bd["t"]), en_g(zt + bd["h"])))
        h.append("  %d pins, feed pin D%s mm (PEC);" % (len(D["pins"]), en_g(2 * D["feed"]["r"])))
    f = D["feed"]
    if f["kind"] in ("pin", "coax"):
        h.append("  discrete port 50 Ohm, %s mm long, from the ground copper (z = %s mm) up to the feed pin%s." % (
            en_g(f["g_port"]), en_g(zt + tcu), "; cable shield to the control board" if f["cable"] else
            " (cable and connector not modelled)"))
    else:
        h.append("  feed %s (see the README)." % f["kind"])
    h.append(mats_en(D, Q))
    bl = grouped_bodies(body_list(Q, D, film))
    lines, cur = [], "Bodies:"
    for txt, _, en, _ in bl:
        piece = " %s %s," % (txt, en)
        if len(cur) + len(piece) > 112:
            lines.append(cur)
            cur = " "
        cur += piece
    lines.append(cur.rstrip(","))
    h += lines
    ffm = ", ".join("%d" % round(fr * 1000) for fr in ffl)
    if fdi:
        p = fdi["p"]
        h.append("Solver: Frequency Domain (FD), tetrahedral mesh, second order, adaptive mesh refinement by S-parameters at "
                 "%s MHz (dS <= %s for %d passes in a row, %d...%d passes), %s-%s GHz, broadband sweep with at least %d "
                 "samples, no symmetry planes (full model), up to %d CPU threads; expanded open boundaries (distance by %s "
                 "GHz), farfield monitors at %s MHz." % (
                     mhz_list(p["adapt"], "en"), en_g(p["dS"], 4), p["checks"], p["minp"], p["maxp"], en_g(p["f1"]),
                     en_g(p["f2"]), FD_SWEEP_MIN, p["threads"], en_g(fref_boundary(Q, ffl)), ffm))
        h.append("Why FD: the ring gaps of the feed island and of the jumper rings (%s mm) are not resolved by the "
                 "hexahedral mesh of the time domain solver. Its settings of the source runs (steps mesh, solver, "
                 "acceleration) stay in the history but are not used." % (
                     "/".join(en_g(x) for x in sorted({round(float(g_), 3) for g_ in fdi["gaps"]})) or "?"))
        h.append("Mesh: tetrahedral, initial %d steps per wavelength, %d per box, refined by the solver%s." % (
            p["cpw"], p["cpb"], (" (%d tetrahedra after adaptation in the source run)" % fdi["cells"])
            if fdi.get("cells") else ""))
    else:
        h.append("Solver: Time Domain, %s-%s GHz, steady state %s dB, expanded open boundaries (distance by %s GHz),"
                 % (en_g(Q["fmin"]), en_g(Q["fmax"]), en_g(Q["ss"], 0), en_g(fref_boundary(Q, ffl))))
        h.append("  farfield monitors at %s MHz." % ffm)
        h.append("Mesh: hexahedral, %d steps per wavelength, %d per box, ratio limit %d%s." % (
            mesh["nwl"], mesh["nbox"], mesh["ratio"], (" (%d cells in the source run)" % m["cells"]) if m.get("cells") else ""))
    caps = [s["cap"] for s in steps]
    h.append("Usage: File -> New project (empty, MW & RF & Optical) -> Home -> Macros -> Run VBA Macro -> this file,")
    if fdi:
        h.append("  then Simulation -> Start (full model with dS %s on 16 threads: about %d-%d min, about %d GB RAM%s). "
                 "Units: mm, GHz, ns. %d history steps%s:" % (
                     en_g(FD_DS_REF), fdi["t_rng"][0], fdi["t_rng"][1], fdi["mem"],
                     ("; dS %s takes longer and more memory" % en_g(fdi["p"]["dS"], 4))
                     if fdi["p"]["dS"] < FD_DS_REF - 1e-12 else "", len(caps), " (+1 with useFilm)" if film else ""))
    else:
        h.append("  then Simulation -> Start. Units: mm, GHz, ns. %d history steps%s:" % (
            len(caps), " (+1 with useFilm)" if film else ""))
    cur = " "
    for cp in caps:
        piece = " %s," % cp
        if len(cur) + len(piece) > 112:
            h.append(cur)
            cur = " "
        cur += piece
    h.append(cur.rstrip(",") + ".")
    gpu = any(s.get("gpu_line") is not None for s in steps)
    mm_ = D.get("mat_map") or {}
    exc = (" except the name of the polyamide material (%s here, %s in the project)" % (
        ST.NYLON_CST, "/".join(sorted(mm_)))) if mm_ else ""
    if fdi:
        if same:
            h.append("The model steps are identical to the source CST 2026 project in this folder%s%s." % (
                exc, (", its FD settings differ: " + "; ".join(fdi["diffs_en"])) if fdi["diffs_en"] else
                ", and so are the FD settings" if fdi.get("fd_hist_ok") else ""))
    elif same:
        h.append("The history steps are identical to the source CST 2026 project%s." % (
            " (with useGPU = True)" if gpu else ""))
    if gpu:
        h.append("GPU acceleration is off here: set useGPU = True below to add it (the source project ran on a GPU).")
    if film:
        h.append("useFilm = True adds the polyimide film %s mm (eps %s, tanD %s, outline of the bottom board, hole D%s mm "
                 "at the feed%s), not computed in the package." % (
                     en_g(D["bottom"]["z1"]), FILM_EPS, FILM_TAND, en_g(film["d"]),
                     (", as the gasket %s of the drawings" % ascii_text(des["film"])) if des.get("film") else ""))
    out = []
    for x in h:                                       # длинные строки переносятся с отступом
        x = ascii_text(x)
        ind = len(x) - len(x.lstrip(" "))
        out += textwrap.wrap(x, 116, initial_indent="", subsequent_indent=" " * (ind + 2), break_on_hyphens=False,
                             drop_whitespace=True) if len(x) > 116 else [x]
    return out


# ============================================================ копия проекта
def walk_files(root, ignore):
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
            (drop if any(fnmatch(f, p) for p in ignore) else keep)[str(rel / f)] = q_.stat().st_size
    return keep, drop


def clean_prj(prj, name):
    """Model.prj копии: Author очищается, в «Modeler Unique ID» имя файла расчёта заменяется именем копии."""
    if not prj.exists():
        return ""
    try:
        raw = prj.read_bytes()
        bom = raw.startswith(b"\xef\xbb\xbf")
        txt = raw.decode("utf-8-sig")
        d = json.loads(txt)
        if "Author" in d:
            d["Author"] = ""
        mid = d.get("Modeler Unique ID")
        if isinstance(mid, str):
            d["Modeler Unique ID"] = re.sub(r"^(\d+:)[^?:]*\.cst\?", lambda m_: m_.group(1) + name.lower() + ".cst?",
                                            mid, count=1)
        nl = "\r\n" if "\r\n" in txt else "\n"
        out = json.dumps(d, ensure_ascii=False, indent=3).replace("\n", nl) + (nl if txt.endswith("\n") else "")
        json.loads(out)
        prj.write_bytes((b"\xef\xbb\xbf" if bom else b"") + out.encode("utf-8"))
        return ""
    except Exception as ex:
        return "Model.prj не очищен (%s)" % ex


def copy_project(tag, out, name, ignore=None):
    """runs/<тег>/<тег>.cst + папка -> out/<name>.cst + папка <name>. -> (ошибки, предупреждения, сводка).
    ignore: шаблоны того, что не копируется (по умолчанию IGNORE)."""
    ign = list(ignore or IGNORE)
    err, warn = [], []
    src_cst, src_dir = RUNS / tag / (tag + ".cst"), RUNS / tag / tag
    if not src_cst.exists() or not src_dir.is_dir():
        return err, ["проект расчёта не сохранён (keep = 0): в 02_CST только макрос"], None
    locks = [str(p.relative_to(src_dir)) for p in src_dir.rglob("*.lok")]
    if locks:
        warn.append("в проекте расчёта есть блокировки %s: проект открыт в CST, копия может быть несогласованной" % locks)
    dst_cst, dst_dir = out / (name + ".cst"), out / name
    shutil.copy2(src_cst, dst_cst)
    shutil.copytree(src_dir, dst_dir, ignore=shutil.ignore_patterns(*ign))
    keep, drop = walk_files(src_dir, ign)
    for rel in DROP_FILES:
        k = str(Path(rel))
        if (dst_dir / rel).exists():
            (dst_dir / rel).unlink()
        if k in keep:
            drop[k] = keep.pop(k)
    e_ = clean_prj(dst_dir / "Model" / "Model.prj", name)
    if e_:
        warn.append(e_)
    got, _ = walk_files(dst_dir, [])
    miss = sorted(set(keep) - set(got))
    extra = sorted(set(got) - set(keep))
    diff = sorted(f for f in set(keep) & set(got) if keep[f] != got[f] and f != str(Path("Model/Model.prj")))
    if miss:
        err.append("в копии проекта нет %d файлов, например %s" % (len(miss), miss[:3]))
    if extra:
        err.append("лишние файлы в копии проекта %s" % extra[:3])
    if diff:
        err.append("размеры файлов копии не совпадают: %s" % diff[:3])
    if dst_cst.stat().st_size != src_cst.stat().st_size:
        err.append("размер .cst копии не совпадает")
    for need in ("Model/3D/ModelHistory.json", "Result/Model.log"):
        if not (dst_dir / need).exists():
            err.append("в копии нет %s" % need)
    res_files = {p.name for p in (dst_dir / "Result").glob("*")} if (dst_dir / "Result").is_dir() else set()
    if any(dst_dir.rglob("*.lok")):
        err.append("в копии остались .lok")
    size = sum(got.values()) + dst_cst.stat().st_size
    longest = max((len(f) for f in got), default=0) + len(name) + 1
    return err, warn, dict(bytes=size, files=len(got), dropped=sorted(drop), dropped_bytes=sum(drop.values()),
                           longest_rel=longest, res_files=sorted(res_files), ignore=ign)


# ============================================================ проверка в CST
DUMP = r'''Sub Main()
  Dim h As Integer, i As Long, n As Long, nm As String
  Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double
  h = FreeFile
  Open "%(fn)s" For Output As #h
  n = Solid.GetNumberOfShapes
  Print #h, "SOLIDS " & n
  For i = 0 To n - 1
    nm = Solid.GetNameOfShapeFromIndex(i)
    Solid.GetLooseBoundingBoxOfShape nm, x1, x2, y1, y2, z1, z2
    Print #h, "SOLID " & nm & " | " & Solid.GetMaterialNameForShape(nm) & " | " & CStr(x1) & " " & CStr(x2) & " " & CStr(y1) & " " & CStr(y2) & " " & CStr(z1) & " " & CStr(z2) & " | " & CStr(Solid.GetVolume(nm))
  Next i
  Print #h, "FMIN " & CStr(Solver.GetFmin)
  Print #h, "FMAX " & CStr(Solver.GetFmax)
  Print #h, "SOLVERTYPE " & GetSolverType()
  n = Monitor.GetNumberOfMonitors
  Print #h, "MONITORS " & n
  For i = 0 To n - 1
    Print #h, "MON " & Monitor.GetMonitorNameFromIndex(i) & " " & CStr(Monitor.GetMonitorFrequencyFromIndex(i))
  Next i
  Dim np As Long, s As String, k As Long
  np = 0
  Port.StartPortNumberIteration
  For k = 1 To 50
    s = CStr(Port.GetNextPortNumber())
    If s = "" Or s = "-1" Or s = "0" Then Exit For
    np = np + 1
  Next k
  Print #h, "PORTS " & np
%(mesh)s  Close #h
End Sub
'''
MESH_PART = '  Mesh.Update\n  Print #h, "CELLS " & CStr(Mesh.GetNumberOfMeshCells)\n'


def _num(s):
    return float(s.strip().replace(",", "."))


def parse_dump(p):
    out = dict(solids={}, mons=[], other={})
    for ln in Path(p).read_text(errors="replace").splitlines():
        if ln.startswith("SOLID "):
            nm, mat, bb, vol = [s.strip() for s in ln[6:].split("|")]
            out["solids"][nm] = dict(mat=mat, bb=[_num(v) for v in bb.split()], vol=_num(vol))
        elif ln.startswith("MON "):
            nm, fr = ln[4:].rsplit(" ", 1)
            out["mons"].append([nm, _num(fr)])
        elif ln.split(" ", 1)[0] in ("SOLIDS", "MONITORS", "PORTS", "CELLS"):
            k, v = ln.split(" ", 1)
            out["other"][k] = int(round(_num(v)))
        elif ln.split(" ", 1)[0] in ("FMIN", "FMAX"):
            k, v = ln.split(" ", 1)
            out["other"][k] = _num(v)
        elif ln.startswith("SOLVERTYPE "):
            out["other"]["SOLVERTYPE"] = ln.split(" ", 1)[1].strip()
    return out


def cmp_dumps(A, B, la, lb, skip_b=(), cells=True, skip_keys=()):
    """Тела, материалы, объёмы, габариты, порты, мониторы, полоса, решатель. -> (различия, наиб. d габарита, dV).
    skip_keys: что не сравнивать (MONITORS - число и список мониторов)."""
    diffs, wbb, wv = [], 0.0, 0.0
    na, nb = set(A["solids"]), set(B["solids"]) - set(skip_b)
    for n in sorted(na - nb):
        diffs.append("тело %s есть в %s, нет в %s" % (n, la, lb))
    for n in sorted(nb - na):
        diffs.append("тело %s есть в %s, нет в %s" % (n, lb, la))
    for n in sorted(na & nb):
        a, b = A["solids"][n], B["solids"][n]
        dbb = max(abs(x - y) for x, y in zip(a["bb"], b["bb"])) if len(a["bb"]) == len(b["bb"]) == 6 else 1e9
        dv = abs(a["vol"] - b["vol"]) / max(abs(a["vol"]), 1e-9)
        wbb, wv = max(wbb, dbb), max(wv, dv)
        if a["mat"] != b["mat"] or dbb > TOL_BB or dv > TOL_V:
            diffs.append("тело %s: материал %s/%s, d габарита %.2e мм, dV %.2e" % (n, a["mat"], b["mat"], dbb, dv))
    for k in ("FMIN", "FMAX", "SOLVERTYPE", "PORTS", "MONITORS") + (("CELLS",) if cells else ()):
        if k in skip_keys:
            continue
        va, vb = A["other"].get(k), B["other"].get(k)
        if va != vb and not (isinstance(va, float) and isinstance(vb, float) and abs(va - vb) < 1e-9):
            diffs.append("%s: %s %s, %s %s" % (k, la, va, lb, vb))
    if A["mons"] != B["mons"] and "MONITORS" not in skip_keys:
        diffs.append("мониторы: %s %s, %s %s" % (la, A["mons"], lb, B["mons"]))
    return diffs, wbb, wv


def _pid_alive(pid):
    try:
        r = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid, "/NH", "/FO", "CSV"], capture_output=True, text=True,
                           timeout=30)
        return ('"%d"' % pid) in r.stdout
    except Exception:
        return False


def _rmtree(p):
    if Path(p).exists():
        shutil.rmtree(p, ignore_errors=True)


def cst_check(W, Q, mesh, ffl, bas_txt, film, src_hist, exp_ff, exp_tt, pkg_cst, name, ref_cells, s11_ref,
              do_mesh=True, keep_work=False, log=print, from_project=False, fd=None, mat_map=None):
    """Проверка макроса в своём CST без расчёта. W - рабочая папка. -> словарь итогов.
    from_project: макрос взят из истории проекта, тогда главная сверка тел с копией проекта, а расхождение с моделью
    cubelib идёт в предупреждения.
    fd (ключ --solver fd): dict(steps=шаги FD макроса, n_td=число шагов cubelib.build, skip_prj=что не сравнивать с
    копией проекта). Тогда (а) это cubelib.build плюс те же шаги FD, src_hist - только шаги построения модели проекта
    (сравниваются с первыми n_td шагами), расхождение числа ячеек с расчётом - предупреждение (начальная сетка
    тетраэдров)."""
    import cst.interface as ci
    R = dict(errors=[], warnings=[], stages={}, t0=time.strftime("%d.%m.%Y %H:%M"))
    work = W / "work"
    _rmtree(work)
    for sub in ("ref", "bas", "bas2", "prj"):
        (work / sub).mkdir(parents=True, exist_ok=True)
    have_prj = pkg_cst is not None
    if have_prj:
        shutil.copy2(pkg_cst, work / "prj" / (name + ".cst"))
        shutil.copytree(pkg_cst.with_suffix(""), work / "prj" / name)
    for lok in work.rglob("*.lok"):
        lok.unlink()
    bas_tt = bas_txt.replace("  useGPU = False\r\n", "  useGPU = True\r\n").replace("  useFilm = False\r\n",
                                                                                      "  useFilm = True\r\n")
    t_all = time.time()
    de = ci.DesignEnvironment()
    pid = de.pid()
    R["pid"] = pid
    (W / "_my_cst_pid.txt").write_text(str(pid))
    log("  свой CST запущен, PID %d" % pid)

    def vba(prj, code, timeout):
        prj.schematic.execute_vba_code(code, timeout=int(timeout))

    def dump(prj, fn, with_mesh):
        vba(prj, DUMP % dict(fn=str(fn), mesh=MESH_PART if with_mesh else ""), 1800)
        return parse_dump(fn)

    try:
        de.set_quiet_mode(True)
        # (а) модель cubelib.build, как при расчёте (dry)
        t0 = time.time()
        prj = de.new_mws()
        prj.save(str(work / "ref" / "ref.cst"), allow_overwrite=True)
        L.build(prj, Q, mesh, ffl)
        for s in (fd or {}).get("steps") or []:            # частотный решатель: те же шаги, что в макросе
            prj.model3d.add_to_history(s["cap"], "\n".join(s["code"]))
        prj.save()
        A = dump(prj, W / "ref_info.txt", do_mesh)
        prj.close()
        R["stages"]["ref"] = dict(t=round(time.time() - t0, 1), solids=len(A["solids"]), other=A["other"])
        log("  (а) модель cubelib: %d тел%s, %.0f с" % (len(A["solids"]), (", %s ячеек" % thousands(A["other"]["CELLS"]))
                                                       if "CELLS" in A["other"] else "", time.time() - t0))
        # (б) макрос в пустом проекте
        t0 = time.time()
        prj = de.new_mws()
        prj.save(str(work / "bas" / "bas.cst"), allow_overwrite=True)
        vba(prj, bas_txt, 1800)
        prj.save()
        B = dump(prj, W / "bas_info.txt", do_mesh)
        prj.close()
        R["stages"]["bas"] = dict(t=round(time.time() - t0, 1), solids=len(B["solids"]), other=B["other"])
        log("  (б) макрос: %d тел%s, %.0f с" % (len(B["solids"]), (", %s ячеек" % thousands(B["other"]["CELLS"]))
                                               if "CELLS" in B["other"] else "", time.time() - t0))
        # (в) макрос с useFilm = True и useGPU = True
        C = None
        if film or "useGPU = False" in bas_txt:
            t0 = time.time()
            prj = de.new_mws()
            prj.save(str(work / "bas2" / "bas2.cst"), allow_overwrite=True)
            vba(prj, bas_tt, 1800)
            prj.save()
            C = dump(prj, W / "bas2_info.txt", False)
            prj.close()
            R["stages"]["bas2"] = dict(t=round(time.time() - t0, 1), solids=len(C["solids"]), other=C["other"])
            log("  (в) макрос с плёнкой и видеокартой: %d тел, %.0f с" % (len(C["solids"]), time.time() - t0))
        # (г) копия проекта пакета
        Dp = None
        if have_prj:
            t0 = time.time()
            prj = de.open_project(str(work / "prj" / (name + ".cst")))
            Dp = dump(prj, W / "prj_info.txt", False)
            ffr = (fd or {}).get("ff_ref")
            if ffr:                         # частотный решатель с ДН: ДН открывается в копии и совпадает с ff.npz
                try:
                    import numpy as np
                    th_c, ph_c, Fx = L.export_ff(prj, W, [ffr["f"]], 30.0, 90.0)
                    Gc = np.asarray(Fx[ffr["f"]]["G"], float)
                    th_r, ph_r, G_r = np.asarray(ffr["th"]), np.asarray(ffr["ph"]), np.asarray(ffr["G"], float)
                    bad_ = 0
                    for i_, t_ in enumerate(th_c):
                        for j_, p_ in enumerate(ph_c):
                            g_ = G_r[int(np.argmin(np.abs(th_r - t_))), int(np.argmin(np.abs(ph_r - p_)))]
                            if abs(Gc[i_, j_] - g_) > 1e-6 * max(abs(g_), 1e-6) + 1e-12:
                                bad_ += 1
                    R["ff_open"] = dict(f=ffr["f"], points=int(Gc.size), bad=bad_)
                    if bad_:
                        R["errors"].append("ДН копии проекта на %g ГГц не как в ff.npz в %d направлениях из %d" % (
                            ffr["f"], bad_, Gc.size))
                except Exception as e:
                    R["errors"].append("ДН в копии проекта не выгрузилась: %r" % e)
            prj.close()
            R["stages"]["prj"] = dict(t=round(time.time() - t0, 1), solids=len(Dp["solids"]), other=Dp["other"])
            log("  (г) копия проекта пакета открыта: %d тел, %.0f с" % (len(Dp["solids"]), time.time() - t0))
    except Exception as e:
        R["errors"].append("CST: %r" % e)
        A = B = C = Dp = None
    finally:
        try:
            if de.is_connected():
                de.close()
        except Exception as e:
            R["warnings"].append("закрытие CST: %r" % e)
        for _ in range(60):
            if not _pid_alive(pid):
                break
            time.sleep(1)
        if _pid_alive(pid):
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
            time.sleep(3)
            R["warnings"].append("свой CST (PID %d) не закрылся сам, снят по PID" % pid)
        R["pid_closed"] = not _pid_alive(pid)
        log("  свой CST закрыт (PID %d): %s" % (pid, "да" if R["pid_closed"] else "НЕТ"))
    R["t_total"] = round(time.time() - t_all, 1)
    if A is None or B is None:
        return R
    E = R["errors"]
    if mat_map:                                        # полиамид в макросе назван иначе, чем в cubelib и в проекте
        for D_ in (A, Dp):
            for s_ in ((D_ or {}).get("solids") or {}).values():
                s_["mat"] = mat_map.get(s_["mat"], s_["mat"])
        R["mat_map"] = dict(mat_map)
    # сравнения тел
    d, wbb, wv = cmp_dumps(A, B, "модели cubelib", "макросе", cells=do_mesh)
    R["ref_match"] = not d
    if from_project:
        R["warnings"] += d
        if Dp is None:
            E.append("макрос из истории проекта, но копии проекта для сверки нет")
    else:
        E += d
    R["n_solids"], R["max_bb"], R["max_dv"] = len(B["solids"]), wbb, wv
    R["solid_names"] = sorted(B["solids"])
    R["ports"], R["monitors"], R["cells"] = B["other"].get("PORTS"), B["other"].get("MONITORS"), B["other"].get("CELLS")
    R["fmin"], R["fmax"], R["solver"] = B["other"].get("FMIN"), B["other"].get("FMAX"), B["other"].get("SOLVERTYPE")
    if not B["other"].get("PORTS"):
        E.append("в модели макроса нет порта")
    if B["other"].get("MONITORS") != len(ffl):
        E.append("мониторов %s вместо %d" % (B["other"].get("MONITORS"), len(ffl)))
    if do_mesh and ref_cells and B["other"].get("CELLS") != ref_cells:
        (R["warnings"] if fd else E).append("ячеек сетки %s, в расчёте %s%s" % (
            B["other"].get("CELLS"), ref_cells, " (начальная сетка тетраэдров)" if fd else ""))
    R["cells_match_run"] = bool(do_mesh and ref_cells and B["other"].get("CELLS") == ref_cells)
    if fd and "frequency" not in str(R["solver"]).lower():
        E.append("решатель модели макроса %s, ожидался частотный" % R["solver"])
    if C is not None:
        d, _, _ = cmp_dumps(B, C, "макросе", "макросе с флагами", skip_b=("film:Film",), cells=False)
        E += d
        if film:
            fb = C["solids"].get("film:Film")
            if not fb:
                E.append("с useFilm = True нет тела film:Film")
            else:
                dv = abs(fb["vol"] - film["vol"]) / film["vol"]
                if dv > 1e-4 or fb["mat"] != "Film":
                    E.append("плёнка: объём %.4f вместо %.4f мм3, материал %s" % (fb["vol"], film["vol"], fb["mat"]))
                R["film_vol"] = fb["vol"]
        R["n_solids_flags"] = len(C["solids"])
    if Dp is not None:
        d, _, _ = cmp_dumps(B, Dp, "макросе", "проекте пакета", cells=False, skip_keys=(fd or {}).get("skip_prj", ()))
        E += d
        R["prj_solids"] = len(Dp["solids"])
        R["prj_monitors"], R["prj_solver"] = Dp["other"].get("MONITORS"), Dp["other"].get("SOLVERTYPE")
    # история сохранённых проектов
    h_ref = read_history(work / "ref" / "ref" / "Model" / "3D" / "ModelHistory.json")
    h_bas = read_history(work / "bas" / "bas" / "Model" / "3D" / "ModelHistory.json")
    h_tt = read_history(work / "bas2" / "bas2" / "Model" / "3D" / "ModelHistory.json") if C is not None else None
    n_td = (fd or {}).get("n_td")                         # частотный решатель: с проектом сверяются шаги модели
    if h_bas is None:
        E.append("нет ModelHistory.json проекта, построенного макросом")
    else:
        E += compare_steps([s for s in h_bas if not s["hidden"]], exp_ff, "история после макроса", "ожидаемые шаги")
        if src_hist:
            src_ff = src_hist if fd else [dict(cap=s["cap"], code=[GPU_FALSE if ln.strip() == GPU_TRUE else ln
                                                                   for ln in s["code"]]) for s in src_hist]
            hb = [s for s in h_bas if not s["hidden"]]
            dd = compare_steps(hb[:n_td] if fd else hb, src_ff, "история после макроса", "проект расчёта")
            E += dd
            R["history_same_as_run"] = not dd
    if h_tt is not None:
        E += compare_steps([s for s in h_tt if not s["hidden"]], exp_tt, "история макроса с флагами", "ожидаемые шаги")
    if h_ref is not None and src_hist:
        hr = [dict(s, code=rename_mats(s["code"], mat_map)) for s in h_ref if not s["hidden"]]
        dd = compare_steps(hr[:n_td] if fd else hr, src_hist, "история cubelib", "проект расчёта")
        if dd:
            R["warnings"].append("история модели cubelib не как у проекта расчёта: %s" % dd[:2])
    # S1,1 копии проекта против s11.npz
    if have_prj and s11_ref is not None:
        try:
            res = L.read_results(work / "prj" / (name + ".cst"))
            f1, s1 = res["f"], res["s11_cst"]
            f0, s0 = s11_ref
            if len(f1) != len(f0) or max(abs(a - b) for a, b in zip(f1, f0)) > 1e-9:
                E.append("частоты S1,1 копии не как в расчёте")
            else:
                ds = max(abs(a - b) for a, b in zip(s1, s0))
                R["s11_max_diff"] = ds
                if ds > 1e-9:
                    E.append("S1,1 копии отличается от расчёта на %.2e" % ds)
            R["s11_points"] = len(f1)
        except Exception as e:
            E.append("S1,1 копии проекта не прочитан: %r" % e)
    if not keep_work:
        for sub in ("ref", "bas", "bas2", "prj"):
            _rmtree(work / sub)
    return R


# ============================================================ README
def fd_readme(fdi, Q, ffl):
    """Абзацы README о частотном решателе: настройки макроса, почему FD, время и память, проект этой папки."""
    p, r = fdi["p"], fdi["run"]
    out = []
    nch = COUNT_RU.get(p["checks"], str(p["checks"]))
    out.append("Расчёт. Частотный решатель (Frequency Domain) на тетраэдрах второго порядка с адаптацией сетки по "
               "S-параметрам на %s МГц: сетка уточняется, пока изменение S-параметров на каждой из этих частот не "
               "станет не больше %s %s %s подряд (от %d до %d проходов), начальная сетка %d шагов на длину волны. Полоса "
               "%s-%s ГГц, широкополосная развёртка не меньше %d точек, до %d потоков процессора. Плоскостей симметрии "
               "нет, считается полная модель. Границы открытые с добавленным пространством (expanded open), расстояние "
               "до них задано по частоте %s ГГц. Мониторы дальнего поля на %s МГц." % (
                   mhz_list(p["adapt"]), ru_g(p["dS"], 4), nch, plural(p["checks"], ("проход", "прохода", "проходов")),
                   p["minp"], p["maxp"], p["cpw"], ru_g(p["f1"]), ru_g(p["f2"]), FD_SWEEP_MIN, p["threads"],
                   ru_g(fref_boundary(Q, ffl)), mhz_list(ffl)))
    gs = sorted({round(float(x), 3) for x in fdi["gaps"]})
    only03 = gs == [0.3]
    out.append("Почему частотный решатель. Ёмкость ввода и ёмкости перемычек заданы кольцевыми зазорами %s мм в слое "
               "меди. Сетка из шестигранников решателя во временной области %s: поперёк зазора%s одна ячейка, а по "
               "высоте у слоя меди ячейки 0,8-1,2 мм, поэтому ёмкости зазоров и K_стU получаются неверными, а общее "
               "сгущение сетки этих ячеек не меняет. Тетраэдры с адаптацией сами сгущаются в зазорах. Шаги решателя во "
               "временной области из исходных расчётов (mesh, solver, acceleration) в истории остались, но не "
               "используются." % (" и ".join(ru_g(x) for x in gs) if gs else "?",
                                  "их не разрешает" if only03 else "такие зазоры не разрешает",
                                  "" if only03 else " 0,3 мм"))
    out.append("Время и память. Полная модель с критерием %s на 16 потоках процессора считается около %d-%d мин и "
               "требует около %d ГБ оперативной памяти%s." % (
                   ru_g(FD_DS_REF), fdi["t_rng"][0], fdi["t_rng"][1], fdi["mem"],
                   (", с критерием %s, как в макросе, расчёт дольше и памяти нужно больше (если памяти меньше 16 ГБ, в "
                    "шаге fd mesh adaptation можно поставить MaxDeltaS %s)" % (ru_g(p["dS"], 4), ru_g(FD_DS_REF)))
                   if p["dS"] < FD_DS_REF - 1e-12 else ""))
    s = "Проект в этой папке посчитан частотным решателем %s" % fdi["date"]
    det = []
    if r.get("t_solve_min"):
        det.append("%s мин" % ru1(r["t_solve_min"]))
    if r.get("cells"):
        det.append("после адаптации %s %s%s" % (thousands(r["cells"]), plural(r["cells"], ("тетраэдр", "тетраэдра",
                                                                                         "тетраэдров")),
                                               (" (%d %s)" % (r["n_passes"], plural(r["n_passes"], (
                                                   "проход", "прохода", "проходов")))) if r.get("n_passes") else ""))
    if r.get("dof"):
        det.append("%s млн неизвестных" % ru_g(r["dof"] / 1e6, 2))
    if r.get("peak_mem_gb"):
        det.append("пик памяти %s ГБ" % ru1(r["peak_mem_gb"]))
    if r.get("sweep_samples"):
        det.append("развёртка %d %s" % (r["sweep_samples"], plural(r["sweep_samples"], ("точка", "точки", "точек"))))
    s += (": " + ", ".join(det) + ".") if det else "."
    if not fdi.get("fd_hist_ok"):
        s += (" Шаги частотного решателя в истории проекта (подписи fdcheck) с описанием расчёта построчно не "
              "сошлись, его настройки надо смотреть в истории проекта.")
    elif fdi["diffs"]:
        s += " Настройки те же, что в макросе, кроме следующего: " + "; ".join(fdi["diffs"]) + "."
    else:
        s += " Настройки те же, что в макросе."
    out.append(s)
    return out


def readme(D, Q, mesh, ffl, m, name, bas_name, bas_kb, n_steps, cp, chk, film, des, same, gpu, date, from_project,
           fdi=None):
    zt, tcu = D["zt"], D["tcu"]
    c, b = D["cube"], D["bottom"]
    Ls = ["02_CST. Расчётная модель антенны B8 и B3 на ящике 300 мм (%s)" % des["assembly"]
          if abs(c["a"] - 300) < 1e-6 else "02_CST. Расчётная модель антенны B8 и B3 на ящике (%s)" % des["assembly"], ""]
    Ls.append(("Здесь лежит проект CST Studio Suite 2026 с результатами расчёта и макрос, который строит ту же модель с "
               "нуля в CST 2024 и новее.") if cp else "Здесь лежит макрос, который строит расчётную модель с нуля в "
              "CST 2024 и новее (проект с результатами не сохранялся).")
    Ls += ["", "СОСТАВ"]
    k = 1
    if cp:
        Ls.append("%d. %s.cst и папка %s, %s МБ. Проект с результатами расчёта, открывается в CST 2026 и новее." % (
            k, name, name, ru1(mb(cp["bytes"]))))
        k += 1
    Ls.append("%d. %s, %s КБ. Макрос для CST 2024 и новее, %d %s истории%s." % (
        k, bas_name, ru1(bas_kb), n_steps, plural(n_steps, ("шаг", "шага", "шагов")),
        " (с плёнкой на один больше)" if film else ""))
    k += 1
    Ls.append("%d. README.txt. Этот файл." % k)
    Ls += ["", "МОДЕЛЬ",
           "Оси. Начало координат в центре верхней грани ящика, ось z вверх, грань ящика на z = 0. Все высоты ниже "
           "отсчитаны от грани ящика."]
    if c["on"]:
        Ls.append("Ящик. %s, куб %s × %s × %s мм, стенка %s мм%s, в центре верхней грани отверстие ⌀%s мм." % (
            "Алюминий (проводимость %s См/м)" % sci_ru(3.56e7) if c["mat"] == "Al" else "Идеальный проводник",
            ru_g(c["a"]), ru_g(c["a"]), ru_g(c["a"]), ru_g(c["t"]), ", внутри полость" if c["hollow"] else "",
            ru_g(c["d_h"])))
    if film:
        Ls.append("Плёнка. Изолирующая плёнка %s мм под нижней платой задана в расчёте воздушным зазором той же толщины. "
                  "В макросе её можно заполнить полиимидом по контуру нижней платы с отверстием ⌀%s мм под кабель у "
                  "штыря питания%s (useFilm = True, ε = %s, tg δ = %s, это типичные значения, их надо уточнить по "
                  "паспорту плёнки). Такой расчёт в пакет не входит." % (
                      ru_g(b["z1"]), ru_g(film["d"]), (", как у прокладки %s по чертежу" % des["film"]) if des.get("film")
                      else "", FILM_EPS.replace(".", ","), FILM_TAND.replace(".", ",")))
    elif b["z1"] <= 1e-9 and not D.get("film"):
        Ls.append("Плёнка. Зазора под нижней платой в модели нет, плата лежит на грани.")
    cu_txt = ", ".join(shape_ru(i) for g in D["cu"] for i in D["cu"][g]["adds"])
    ncut = sum(len(D["cu"][g]["cuts"]) for g in D["cu"])
    F = D.get("film")
    if b["on"] and F:                                     # реальный стек: плата и прокладка одним слоем, как посчитано
        Ls.append("Нижняя плата %s и прокладка %s. В изделии плата FR4 %s мм (ε %s, tg δ %s) лежит на прокладке %s "
                  "%s мм (ε %s, tg δ %s). В модели они заданы одним слоем %s × %s × %s мм (тело board:Sub, материал "
                  "FR4) с ε %s и tg δ %s, низ на высоте %s мм, верх на %s мм. Сверху медь земли %s%s." % (
                      des["bottom"], des.get("film", "поз. 10"), ru_g(F["t_board"]), ru_g(F["eps_board"]),
                      ru_g(F["tand_board"], 4), "из полиимида" if F.get("mat", SF.MAT) == SF.MAT else
                      "из материала %s" % F["mat"], ru_g(F["t"]), ru_g(F["eps"]), ru_g(F["tand"], 4), ru_g(b["L"]),
                      ru_g(b["W"]), ru_g(b["t"]), ru_g(Q["eps"]), ru_g(Q["tand"], 4), ru_g(b["z1"]), ru_g(b["z2"]),
                      cu_txt, (" с %d %s" % (ncut, plural(ncut, ("окном", "окнами", "окнами")))) if ncut else ""))
        Ls.append("Почему одним слоем. Под медью земли слои платы и прокладки соединены последовательно, у одного слоя "
                  "той же толщины с ε = (%s + %s) / (%s / %s + %s / %s) = %s та же ёмкость на единицу площади. Это точно "
                  "для поля, нормального к плате, а поле между медью земли и гранью ящика почти нормально к плате. "
                  "tg δ слоя = (%s / %s × %s + %s / %s × %s) / (%s / %s + %s / %s) = %s (вес каждого слоя t / ε). "
                  "Отверстие прокладки ⌀%s мм под кабель лежит над отверстием ⌀%s мм грани, в модели слой сплошной. "
                  "Воздуха между гранью, прокладкой и платой в модели нет, в изделии его тоже быть не должно (ТТ "
                  "сборочного чертежа). Тонкий воздух под платой возвращает в полосу B3 собственный резонанс меди "
                  "земли над гранью ящика." % (
                      ru_g(F["t_board"]), ru_g(F["t"]), ru_g(F["t_board"]), ru_g(F["eps_board"]), ru_g(F["t"]),
                      ru_g(F["eps"]), ru_g(F["eps_eq"]), ru_g(F["t_board"]), ru_g(F["eps_board"]),
                      ru_g(F["tand_board"], 4), ru_g(F["t"]), ru_g(F["eps"]), ru_g(F["tand"], 4), ru_g(F["t_board"]),
                      ru_g(F["eps_board"]), ru_g(F["t"]), ru_g(F["eps"]), ru_g(F["tand_eq"], 4),
                      ru_g(D.get("film_hole") or 0), ru_g(c["d_h"])))
    elif b["on"]:
        Ls.append("Нижняя плата %s. FR4 %s × %s × %s мм, низ на высоте %s мм, верх на %s мм. Сверху медь земли %s%s." % (
            des["bottom"], ru_g(b["L"]), ru_g(b["W"]), ru_g(b["t"]), ru_g(b["z1"]), ru_g(b["z2"]), cu_txt,
            (" с %d %s" % (ncut, plural(ncut, ("окном", "окнами", "окнами")))) if ncut else ""))
    gnd_top = zt + tcu
    if D["ok"]:
        hat, disk = D["boards"]
        hg, dg = D["groups"][hat["main"]], D["groups"][disk["main"]]
        s = "Плата шляпы %s. FR4 %s, низ на высоте %s мм (воздух %s мм над медью земли). Сверху медь шляпы %s" % (
            des["hat"], dims_ru(hat["info"], hat["t"]), ru_g(zt + hat["h"]), ru_g(zt + hat["h"] - gnd_top),
            shape_ru(hg["adds"][0]))
        parts = []
        if hat["feed_win"]:
            parts.append("окно ⌀%s мм в центре под штырь питания" % ru_g(2 * hat["feed_win"]["r"]))
        if hat["pads"]:
            p0 = hat["pads"][0]
            gap = (p0["win"]["r"] - p0["info"]["r"]) if p0["win"] else None
            n = len(hat["pads"])
            parts.append("%d %s ⌀%s мм с %s перемычек ⌀%s мм (зазор %s мм) %s" % (
                n, plural(n, ("окно", "окна", "окон")), ru_g(2 * p0["win"]["r"]) if p0["win"] else "?",
                "колечком" if n == 1 else "колечками", ru_g(2 * p0["info"]["r"]), ru_g(gap) if gap is not None else "?",
                pos_text([(p["info"]["cx"], p["info"]["cy"]) for p in hat["pads"]])))
        sth_ = [s_ for s_ in D.get("stands") or [] if s_["role"] == "st_hat"]
        scw = [w for w in hat["other_win"] if any(_near(w["cx"], w["cy"], s_["info"]["cx"], s_["info"]["cy"], 1e-3)
                                                   for s_ in sth_)]
        oth = [w for w in hat["other_win"] if all(w is not v for v in scw)]
        if scw:                                           # исполнение на стойках: окна в меди шляпы под винты стоек
            parts.append("%d %s %s под винты стоек %s" % (len(scw), plural(len(scw), ("окно", "окна", "окон")),
                                                          shape_ru(scw[0]), pos_text([(w["cx"], w["cy"]) for w in scw])))
        if oth:
            parts.append("ещё %d %s (%s)" % (len(oth), plural(len(oth), ("окно", "окна", "окон")),
                                            ", ".join(shape_ru(w) for w in oth)))
        Ls.append(s + (", в ней " + " и ".join(parts) if parts else "") + ".")
        s = "Плата диска %s. FR4 %s, низ на высоте %s мм (воздух %s мм над медью шляпы). Сверху медь диска %s" % (
            des["disk"], dims_ru(disk["info"], disk["t"]), ru_g(zt + disk["h"]),
            ru_g(zt + disk["h"] - (zt + hg["h"] + hg["t"])), shape_ru(dg["adds"][0]))
        if disk["island"]:
            isl, w = disk["island"]["info"], disk["island_win"]
            gap = (w["r"] - isl["r"]) if (w and w["kind"] == "circ" and isl["kind"] == "circ") else None
            s += (", в центре островок ввода %s в окне %s (кольцевой зазор %s мм, это ёмкость ввода)" % (
                shape_ru(isl), shape_ru(w) if w else "?", ru_g(gap) if gap is not None else "?"))
            if disk["island"]["n_adds"] > 1:
                s += ", у островка %d доп. элемента" % (disk["island"]["n_adds"] - 1)
        Ls.append(s + ".")
        sts = D.get("stands") or []
        if sts:                                           # исполнение на стойках: стойки и головки винтов в модели
            def grp(role):
                return [s_ for s_ in sts if s_["role"] == role]
            sh_, sd_, hh_, hd_ = grp("st_hat"), grp("st_disk"), grp("head_hat"), grp("head_disk")
            Ls.append("Стойки. Покупные шестигранные стойки М3 из полиамида ПА66 под ключ %s мм заданы призмами: %d "
                      "стойки длиной %s мм %s от верха меди земли (z = %s мм) до низа платы шляпы и %d стойки длиной %s "
                      "мм %s от верха меди шляпы до низа платы диска. Головки винтов ⌀%s × %s мм лежат на меди шляпы и "
                      "на плате диска над стойками. Стержни винтов и отверстия под них в FR4 плат в модели не заданы. "
                      "Полиамид при обычной влажности, сухой и влажный полиамид не считались." % (
                          ru_g(min(sh_[0]["info"]["dx"], sh_[0]["info"]["dy"])) if sh_ else "?", len(sh_),
                          ru_g(sh_[0]["t"]) if sh_ else "?", pos_text([(s_["info"]["cx"], s_["info"]["cy"])
                                                                       for s_ in sh_]),
                          ru_g(zt + sh_[0]["h"]) if sh_ else "?", len(sd_), ru_g(sd_[0]["t"]) if sd_ else "?",
                          pos_text([(s_["info"]["cx"], s_["info"]["cy"]) for s_ in sd_]),
                          ru_g(2 * hh_[0]["info"]["r"]) if hh_ else "?", ru_g(hh_[0]["t"]) if hh_ else "?"))
        hat_top, disk_top = zt + hg["h"] + hg["t"], zt + dg["h"] + dg["t"]
        P_ = []
        for role, nm1, nm2 in (("hat", "штыря шляпы", "штырей шляпы"), ("disk", "штыря диска", "штырей диска"),
                               ("jump", "перемычки", "перемычек"), ("other", "штыря", "штырей")):
            ps = [p for p in D["pins"] if p["role"] == role]
            if not ps:
                continue
            ds = sorted({round(2 * p["r"], 4) for p in ps})
            lens = sorted({round(p["z2"] - p["z1"], 4) for p in ps})
            n = len(ps)
            word = {"hat": ("штырь шляпы", "штыря шляпы", "штырей шляпы"), "disk": ("штырь диска", "штыря диска", "штырей диска"),
                    "jump": ("перемычка", "перемычки", "перемычек"), "other": ("штырь", "штыря", "штырей")}[role]
            z1s = sorted({round(p["z1"], 4) for p in ps})
            if role == "hat":
                path = "от верха FR4 нижней платы сквозь медь земли и плату шляпы до верха меди шляпы"
            elif role == "jump":
                path = "от верха FR4 нижней платы сквозь плату шляпы до верха колечек"
            elif role == "disk":
                if len(z1s) == 1 and abs(z1s[0] - (zt + hat["h"])) < 1e-6:
                    path = "от низа платы шляпы сквозь неё, медь шляпы и плату диска до верха меди диска"
                elif len(z1s) == 1 and abs(z1s[0] - hat_top + hg["t"]) < 1e-6:
                    path = "от меди шляпы сквозь плату диска до верха меди диска"
                else:
                    path = "от высоты %s мм до верха меди диска" % "/".join(ru_g(z) for z in z1s)
            else:
                path = "от высоты %s до %s мм" % ("/".join(ru_g(z) for z in z1s),
                                                 "/".join(ru_g(z) for z in sorted({round(p["z2"], 4) for p in ps})))
            P_.append("%d %s ⌀%s мм %s %s, длина %s мм" % (
                n, plural(n, word), "/".join(ru_g(d) for d in ds), pos_text([(p["x"], p["y"]) for p in ps]), path,
                "/".join(ru_g(x) for x in lens)))
        f = D["feed"]
        if f["kind"] in ("pin", "coax"):
            P_.append("штырь питания ⌀%s мм в центре от порта сквозь окно шляпы и плату диска до верха островка, длина "
                      "%s мм" % (ru_g(2 * f["r"]), ru_g(f["z2"] - f["z1"])))
        Ls.append("Штыри. В модели все штыри из идеального проводника. " + ". ".join(x[0].upper() + x[1:] for x in P_)
                  + ".")
        if abs(disk_top - D["h_ant"]) > 1e-3:
            Ls.append("Наибольшая высота металла антенны над гранью ящика %s мм." % ru_g(D["h_ant"]))
        else:
            Ls.append("Высота антенны над гранью ящика по верху меди диска %s мм." % ru_g(D["h_ant"]))
    else:
        for bd in D["boards"]:
            Ls.append("Плата FR4 %s, низ на высоте %s мм." % (dims_ru(bd["info"], bd["t"]), ru_g(zt + bd["h"])))
        for g in D["order"]:
            G = D["groups"][g]
            Ls.append("Медь %s на высоте %s мм%s." % (", ".join(shape_ru(i) for i in G["adds"]), ru_g(zt + G["h"]),
                                                    (", %d окон" % len(G["cuts"])) if G["cuts"] else ""))
        Ls.append("Штырей %d, идеальный проводник." % len(D["pins"]))
        Ls.append("Наибольшая высота металла антенны над гранью ящика %s мм." % ru_g(D["h_ant"]))
    f = D["feed"]
    if f["kind"] in ("pin", "coax"):
        s = ("Питание. Дискретный порт 50 Ом длиной %s мм в центре между верхом меди земли (z = %s мм) и нижним концом "
             "штыря питания, там, где к плате снизу подходит кабель." % (ru_g(f["g_port"]), ru_g(gnd_top)))
        if f["cable"]:
            s += (" Экран кабеля ⌀%s мм в модели есть (сплошной проводник от меди земли сквозь отверстие в нижней плате "
                  "и отверстие ящика), внутренняя линия кабеля заменена портом." % ru_g(2 * f["r_co"]))
            if Q["cb"]:
                s += (" Внизу экран приходит на условную плату управления, медную пластину %s × %s мм на глубине %s мм "
                      "под гранью%s." % (ru_g(Q["cb_L"]), ru_g(Q["cb_W"]), ru_g(Q["L_cab"]),
                                         (" с FR4 %s мм под медью" % ru_g(Q["cb_t"])) if Q["board_lossy"] else ""))
        else:
            s += " Кабель и разъём в модели не учтены."
        Ls.append(s)
    else:
        Ls.append("Питание. Порт типа %s, подробности в истории модели (шаг port)." % f["kind"])
    Ls.append(mats_ru(D, Q))
    if D.get("mat_map"):
        Ls.append("Имя полиамида. В макросе материал стоек и головок винтов назван %s, в проекте расчёта тот же "
                  "материал (те же ε и tg δ) назван %s. При сверке макроса с проектом это имя приравнивается, других "
                  "отличий в шагах построения нет." % (ST.NYLON_CST, "/".join(sorted(D["mat_map"]))))
    Ls.append("Чего нет в модели. Отверстий под штыри (штырь проходит сквозь медь и FR4 сплошным металлом), припоя и "
              "выступающих над пайкой концов штырей (в модели штырь кончается на верху меди), %s, %s, %s%s." % (
                  ("стержней винтов стоек и отверстий под них в FR4 (окна в меди шляпы под винты в модели ⌀%s мм, в "
                   "изделии ⌀%s мм, отступ меди от неметаллизированного отверстия %s мм)" % (
                       ru_g(ST.DRILL), ru_g(ST.DRILL + 2 * ST.CLR_NPTH), ru_g(ST.CLR_NPTH)))
                  if D.get("stands") else "крепежа и опор (втулки, буртики штырей, кондуктор)",
                  "разъёма" if f["cable"] and Q["cb"] else "разъёма и платы управления внутри ящика" if f["cable"]
                  else "кабеля и разъёма, платы управления внутри ящика",
                  ("винтов колпака, юбки и воротника и стыка половин юбки (колпак, юбка и воротник в модели есть, тела xb)"
                   if ST.col_on(Q) else "крепежа колпака и юбки и стыка половин юбки (монтаж без воротника)")
                  if D.get("xb") else "обтекателя",
                  ", отверстия прокладки под кабель" if D.get("film") else ""))
    if abs(tcu - 0.018) > 1e-6:
        Ls.append("Медь. В модели медь всех плат %s мкм, платы заказываются с фольгой 18 мкм (01_Gerber, 03_Чертежи)." % (
            ru_g(1000 * tcu, 1)))
    cells = m.get("cells")
    gpu_src = bool(Q["gpu"])
    if fdi:
        Ls += fd_readme(fdi, Q, ffl)
    else:
        Ls.append("Расчёт. Решатель во временной области, сетка из шестигранников %d %s на длину волны%s. Полоса %s-%s "
                  "ГГц, установление энергии до %s дБ. Границы открытые с добавленным пространством (expanded open), "
                  "расстояние до них задано по частоте %s ГГц. Мониторы дальнего поля на %s МГц.%s" % (
                      mesh["nwl"], plural(mesh["nwl"], ("шаг", "шага", "шагов")),
                      (", всего %s %s" % (thousands(cells), plural(cells, ("ячейка", "ячейки", "ячеек")))) if cells else "",
                      ru_g(Q["fmin"]), ru_g(Q["fmax"]), ru_g(Q["ss"], 0), ru_g(fref_boundary(Q, ffl)),
                      (", ".join("%d" % round(fr * 1000) for fr in ffl[:-1]) + " и %d" % round(ffl[-1] * 1000))
                      if len(ffl) > 1 else ", ".join("%d" % round(fr * 1000) for fr in ffl),
                      (" Расчёт %s мин на %s, %s." % (ru1(m["t_min"]), "видеокарте" if gpu_src else "процессоре", date))
                      if m.get("t_min") else ""))
    Ls.append("Модель записана числами, без параметров CST. Размеры взяты из тех же параметров расчёта, что и размеры "
              "чертежей и фотошаблонов пакета.")
    Ls += ["", "ТЕЛА МОДЕЛИ (компонент:тело в дереве Components, обозначение детали по чертежам)"]
    for txt, ru, _, _ in grouped_bodies(body_list(Q, D, film, des)):
        Ls.append("%s. %s" % (txt, ru))
    Ls += ["", "КАК ОТКРЫТЬ"]
    if cp:
        Ls.append("CST 2026 и новее. Открыть файл .cst, папка с тем же именем должна лежать рядом. Результаты уже "
                  "посчитаны.")
    Ls.append("CST 2024. Создать пустой проект (File, New Project, MW & RF & Optical), затем Home, Macros, Run VBA Macro "
              "и выбрать файл .bas. Модель строится в History List. После этого запустить расчёт (Simulation, Start)%s." % (
                  ", частотный решатель с адаптацией сетки макрос уже выбрал и настроил (последние шаги истории, подписи "
                  "fd)" if fdi else ""))
    Ls.append("Заголовок и комментарии в макросе написаны латиницей, без русских букв, чтобы файл .bas одинаково "
              "открывался при любой кодировке системы. Описание модели по-русски дано в этом файле.")
    if gpu:
        Ls.append("Видеокарта. Исходный проект считался на видеокарте. В макросе ускорение выключено, на процессоре "
                  "расчёт идёт в несколько раз дольше. Чтобы включить ускорение, в начале макроса заменить "
                  "useGPU = False на useGPU = True.")
    if film:
        Ls.append("Плёнка. Чтобы заполнить зазор под нижней платой полиимидом, в начале макроса заменить useFilm = False "
                  "на useFilm = True, там же epsFilm и tandFilm.")
    if cp and fdi:
        Ls += ["", "ГДЕ РЕЗУЛЬТАТЫ В ДЕРЕВЕ ПРОЕКТА",
               "1D Results\\S-Parameters\\S1,1. Коэффициент отражения на входе, по нему K_стU.",
               "1D Results\\Power\\Excitation [1]. Принятая мощность и потери в металле и диэлектрике на частотах, где "
               "решатель считал поле (в том числе на всех частотах адаптации), по ним КПД.",
               "1D Results\\Adaptive Meshing. Ход адаптации сетки на каждой частоте адаптации: S1,1, изменение "
               "S-параметров и число тетраэдров по проходам."]
        if fdi.get("ff_in_prj"):
            Ls.append("Farfields\\%s [1] и соседние. ДН и КУ на частоте монитора, число в имени это частота в МГц." %
                      L.ff_name(ffl[0]))
        elif fdi["run"].get("ff_deleted"):
            Ls.append("ДН в этом проекте нет: мониторы дальнего поля удалены перед расчётом. Макрос их сохраняет, ДН "
                      "даёт расчёт по макросу.")
        else:
            Ls.append("ДН в этом проекте нет: результатов мониторов дальнего поля в папке результатов нет.")
    elif cp:
        Ls += ["", "ГДЕ РЕЗУЛЬТАТЫ В ДЕРЕВЕ ПРОЕКТА",
               "1D Results\\S-Parameters\\S1,1. Коэффициент отражения на входе, по нему K_стU.",
               "1D Results\\Efficiencies. КПД излучательный (Rad. Efficiency) и полный (Tot. Efficiency).",
               "Farfields\\%s [1] и соседние. ДН и КУ на частоте монитора, число в имени это частота в МГц." %
               L.ff_name(ffl[0])]
    if cp:
        pk = m.get("pk") or 1.0
        if pk > 1.002:
            Ls.append("В этом расчёте CST поделил S1,1 на %s (так он делает, если где-то в полосе |S1,1| выходит за 1), "
                      "графики пакета построены по S1,1, умноженному обратно." % ru_g(math.sqrt(pk), 4))
    Ls += ["", "ПРОВЕРКА МАКРОСА"]
    if chk and chk.get("ok"):
        s = ("Макрос выполнен в пустом проекте CST 2026 без расчёта (CST 2024 на этом ПК нет), %s. Получилось %d %s. "
             % (chk["date"], chk["n_solids"], plural(chk["n_solids"], ("тело", "тела", "тел"))))
        if chk.get("ref_match", True):
            s += ("Имена, материалы, объёмы и габариты всех тел совпали с моделью, построенной тем же способом, что и "
                  "при расчёте" + (" (с теми же шагами частотного решателя)" if fdi else "") +
                  (", и с телами проекта из этой папки." if chk.get("prj_solids") else "."))
        else:
            s += "Имена, материалы, объёмы и габариты всех тел совпали с телами проекта из этой папки."
        s += " Порт, %d %s дальнего поля, полоса расчёта и решатель%s те же." % (
            chk["monitors"], plural(chk["monitors"], ("монитор", "монитора", "мониторов")),
            " (частотный)" if fdi else "")
        if fdi and chk.get("prj_monitors") is not None and chk["prj_monitors"] != chk["monitors"]:
            if chk["prj_monitors"]:
                s += " В проекте этой папки %d %s дальнего поля." % (
                    chk["prj_monitors"], plural(chk["prj_monitors"], ("монитор", "монитора", "мониторов")))
            else:
                s += " В проекте этой папки мониторов дальнего поля нет%s." % (
                    ", они удалены перед расчётом" if fdi["run"].get("ff_deleted") else "")
        if chk.get("cells_match_run"):
            if fdi:
                s += (" Начальная сетка построена заново и дала %s %s, как начальная сетка расчёта (до адаптации)." % (
                    thousands(chk["cells"]), plural(chk["cells"], ("тетраэдр", "тетраэдра", "тетраэдров"))))
            else:
                s += " Сетка построена заново и дала %s %s, как в расчёте." % (
                    thousands(chk["cells"]), plural(chk["cells"], ("ячейку", "ячейки", "ячеек")))
        elif fdi and chk.get("cells"):
            s += " Начальная сетка построена заново, %s %s." % (
                thousands(chk["cells"]), plural(chk["cells"], ("тетраэдр", "тетраэдра", "тетраэдров")))
        if chk.get("history_same_as_run"):
            if fdi:
                s += (" Шаги построения модели в истории проекта, сохранённого после макроса, совпали построчно с "
                      "историей исходного проекта%s." % (" (имя материала полиамида приравнено)" if D.get("mat_map")
                                                         else ""))
            else:
                s += " История проекта, сохранённого после макроса, совпала построчно с историей исходного проекта%s." % (
                    " (при выключенной видеокарте отличается одна строка ускорения)" if gpu else "")
        if chk.get("s11_max_diff") is not None:
            s += " S1,1 в копии проекта совпадает с расчётом на всех частотах (%d %s)." % (
                chk["s11_points"], plural(chk["s11_points"], ("точка", "точки", "точек")))
        fo = chk.get("ff_open") or {}
        if fdi and fo.get("points") and not fo.get("bad"):
            s += (" ДН в копии проекта открывается: реализованный КУ на %d МГц в %d направлениях совпал с файлами "
                  "расчёта." % (round(1000 * float(fo["f"])), fo["points"]))
        flags = [f_ for f_, on in (("useFilm = True", film), ("useGPU = True", gpu)) if on]
        if flags:
            s += " С %s макрос тоже строится без ошибок%s." % (" и ".join(flags), " и добавляет одно тело, плёнку"
                                                                if film else "")
        Ls.append(s)
    else:
        Ls.append("Проверка макроса в CST для этого комплекта не выполнялась.")
    if cp:
        ign = cp.get("ignore") or IGNORE
        if fdi and "SolCoef*" not in ign:                  # частотный решатель с ДН: решения оставлены
            what = "Файлы блокировки и временная папка"
        elif fdi and "FieldSetFile*" in ign:
            what = "Файлы блокировки, временная папка и сохранённые решения (коэффициенты и поля)"
        else:
            what = "Файлы блокировки, временная папка и коэффициенты решения"
        Ls += ["", "ЧТО УБРАНО ИЗ КОПИИ",
               "%s (%s), а также журнал окна сообщений прежнего "
               "расчёта (файл output в папке Result, CST пишет его заново при следующем расчёте). Убрано %s МБ. Все "
               "результаты открываются без них.%s Из сводки проекта (Model.prj) убрано имя автора." % (
                   what, ", ".join(ign), ru_g(mb(cp["dropped_bytes"]), 2),
                   " Сохранённые решения частотного решателя (SolCoef*, FieldSetFile*) оставлены вместе с ДН."
                   if fdi and "SolCoef*" not in ign else "")]
    Ls += ["", "ПРОИСХОЖДЕНИЕ"]
    if fdi:
        s = "Проект CST Studio Suite 2026, расчёт частотным решателем %s." % date
        if same or from_project:
            s += " Шаги построения модели в макросе %s%s." % ("совпадают построчно с историей проекта" if same else
                                                              "взяты из истории проекта без изменений",
                                                              ", кроме имени материала полиамида" if D.get("mat_map")
                                                              else "")
        if fdi.get("fd_hist_ok") and not fdi["diffs"]:
            s += " Шаги частотного решателя совпадают с настройками проекта построчно, кроме подписей шагов."
        else:
            s += " Шаги частотного решателя в макросе свои (подписи fd), отличия проекта от них даны в разделе МОДЕЛЬ."
    else:
        s = "Проект CST Studio Suite 2026, расчёт %s." % date
        if same:
            s += " Шаги истории в макросе совпадают построчно с историей проекта%s." % (
                ", кроме строки ускорения на видеокарте, которую задаёт useGPU" if gpu else "")
        elif from_project:
            s += " Шаги истории в макросе взяты из истории проекта без изменений."
    Ls.append(s)
    return "\r\n".join(Ls) + "\r\n"


def text_problems(txt, tag):
    bad = []
    if "\u2014" in txt:
        bad.append("длинное тире")
    if "\u2013" in txt:
        bad.append("среднее тире")
    if "КСВН" in txt:
        bad.append("КСВН вместо K_стU")
    if tag and re.search(r"(?<![A-Za-z0-9])%s(?![A-Za-z0-9])" % re.escape(tag), txt, re.I):
        bad.append("тег расчёта %s" % tag)
    if re.search(r"[A-Za-z]:\\", txt):
        bad.append("путь с буквой диска")
    for mm in re.finditer(r"(?<![\w.,])\d+\.\d+(?![\w.])", txt):
        bad.append("десятичная точка: %s" % mm.group(0))
    if "Константин" in txt:
        bad.append("имя пользователя")
    return bad


# ============================================================ главная
def sha(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p if isinstance(p, bytes) else str(p).encode("utf-8"))
    return h.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description="02_CST пакета антенны B8 + B3 на ящике (cube_ant)")
    ap.add_argument("tag")
    ap.add_argument("out")
    ap.add_argument("--name", default=DEFAULT_NAME)
    ap.add_argument("--no-check", action="store_true")
    ap.add_argument("--recheck", action="store_true")
    ap.add_argument("--no-mesh", action="store_true")
    ap.add_argument("--keep-work", action="store_true")
    ap.add_argument("--from-project", action="store_true")
    ap.add_argument("--solver", choices=("td", "fd"), default="td")
    a = ap.parse_args(argv)
    t_start = time.time()
    tag, name = a.tag, a.name
    fdm = a.solver == "fd"
    if not re.fullmatch(r"[A-Za-z0-9_\-]+", name):
        raise SystemExit("--name: только латиница, цифры, _ и -")
    errors, warns = [], []
    rep = dict(tag=tag, name=name, started=time.strftime("%d.%m.%Y %H:%M:%S"))
    try:                                                   # исполнение на стойках: свои обозначения по умолчанию
        _P = json.loads((RUNS / tag / "metrics.json").read_text(encoding="utf-8")).get("params")
        des = dict({"cap": DES_CAPS if ST.stops_on(_P) else DES_CAP, "fs": DES_FS}.get(ST.exe(_P), DES))
    except Exception:
        des = dict(DES)
    if DES_JSON.exists() and des == DES:
        try:
            des.update({k: v for k, v in json.loads(DES_JSON.read_text(encoding="utf-8")).items() if k in DES})
        except Exception as e:
            warns.append("kd_names.json не прочитан: %r" % e)
    rep["des"] = des

    # ---- 1. параметры и шаги
    mp = RUNS / tag / "metrics.json"
    if not mp.exists():
        raise SystemExit("нет %s" % mp)
    m = json.loads(mp.read_text(encoding="utf-8"))
    if m.get("error") or m.get("dry"):
        raise SystemExit("расчёт %s не годится для пакета (ошибка или только построение)" % tag)
    if fdm and m.get("solver") != "FD":
        raise SystemExit("--solver fd: расчёт %s во временной области (в metrics.json нет \"solver\": \"FD\"), сначала "
                         "fd2runs.py" % tag)
    if not fdm and m.get("solver") == "FD":
        raise SystemExit("расчёт %s частотным решателем: нужен ключ --solver fd (сборщик make_package_cube.py ставит "
                         "его сам)" % tag)
    rep["solver"] = a.solver
    FI = SF.info(m["params"])                              # реальный стек под нижней платой (params.film) или None
    if FI and FI.get("problems"):
        errors += ["params.film не сходится с моделью: %s" % p for p in FI["problems"]]
        FI = None
    rep["film"] = {k: v for k, v in (FI or {}).items() if k != "problems"} or None
    Q, mesh, ffl, warn0, geo = L.prepare(SF.for_cubelib(m["params"]))
    warns += ["cubelib.prepare: %s" % w for w in warn0]
    if m.get("mesh") and dict(m["mesh"]) != dict(mesh):
        errors.append("сетка params %s не как в расчёте %s" % (mesh, m["mesh"]))
    if m.get("ff_freqs") is not None and [round(f, 3) for f in m["ff_freqs"]] != [round(f, 3) for f in ffl]:
        errors.append("частоты мониторов %s не как в расчёте %s" % (ffl, m["ff_freqs"]))
    if m.get("h_ant") is not None and abs(float(m["h_ant"]) - geo["h_ant"]) > 1e-6:
        errors.append("высота антенны %s не как в расчёте %s" % (geo["h_ant"], m["h_ant"]))
    steps = record_steps(Q, mesh, ffl)
    n_td = len(steps)
    src_hp = RUNS / tag / tag / "Model" / "3D" / "ModelHistory.json"
    src_hist_all = read_history(src_hp)
    src_hist = [dict(cap=s["cap"], code=s["code"]) for s in src_hist_all if not s["hidden"]] if src_hist_all else None
    src_td, src_fd = src_hist, []                          # частотный решатель: шаги модели и шаги fdcheck проекта
    if fdm and src_hist is not None:
        i0 = next((i for i, s in enumerate(src_hist) if s["cap"].startswith(FD_PREFIX)), len(src_hist))
        src_td, src_fd = src_hist[:i0], src_hist[i0:]
    same = False
    if src_hist is not None:
        dd = compare_steps(steps, src_td, "cubelib", "проект расчёта")
        same = not dd
        rep["steps_vs_run"] = dd
        rep["steps_same_initial"] = same
        if dd:
            if a.from_project:
                warns.append("шаги cubelib не как в проекте расчёта, макрос взят из истории проекта (--from-project)")
                steps = [dict(cap=s["cap"], code=list(s["code"])) for s in src_td]
                n_td = len(steps)
                same = True
            else:
                errors.append("шаги cubelib.build по params не как история проекта расчёта: %s (cubelib изменилась "
                              "после расчёта? ключ --from-project)" % dd[:3])
        if any(s["hidden"] for s in src_hist_all):
            warns.append("в истории проекта есть скрытые шаги, в макрос не включены")
    else:
        warns.append("нет истории проекта расчёта, сверка шагов с проектом пропущена")
    fdi, steps_fd, fdrun = None, [], {}
    if fdm:                                                # шаги FD макроса и сверка шагов FD проекта с описанием
        fdrun = dict(m.get("fd") or {})
        fdp, fdr = fd_params(), fd_params(fdrun)
        sym_run, ff_del = bool(fdrun.get("sym")), bool(fdrun.get("ff_deleted"))
        if src_hist is not None:
            caps_fd = [s["cap"] for s in src_fd]
            core = [s for s in src_fd if s["cap"] not in (FD_DEL, FD_MON)]
            dd_fd = compare_steps(fd_steps(fdr, sym=sym_run, add_mon=FD_MON in caps_fd, style="fdcheck"), core,
                                  "описание расчёта", "проект расчёта")
            if FD_MON in caps_fd:                          # fdcheck --ff 1: мониторы заданы заново, как в cubelib.build
                mon_td = next((s for s in steps if s["cap"] == "farfield monitors"), None)
                mon_fd = next(s for s in src_fd if s["cap"] == FD_MON)
                if mon_td is None or norm(mon_td["code"]) != norm(mon_fd["code"]):
                    dd_fd.append("мониторы дальнего поля, заданные fdcheck заново, не как в модели")
            if (FD_DEL in caps_fd and FD_MON not in caps_fd) != ff_del:
                dd_fd.append("удаление мониторов: в истории %s, в описании расчёта %s" % (
                    FD_DEL in caps_fd and FD_MON not in caps_fd, ff_del))
        else:
            dd_fd = ["нет истории проекта"]
        rep["fd_steps_vs_run"] = dd_fd
        if dd_fd:
            warns.append("шаги частотного решателя в проекте не как в описании расчёта (metrics.json, fd): %s" % dd_fd[:2])
        steps_fd = fd_steps(fdp, add_mon=True)             # в макросе мониторы дальнего поля есть
        steps = steps + steps_fd
        t_hi, mem_ = FD_TIME[1], FD_MEM
        if not sym_run and abs(fdr["dS"] - FD_DS_REF) < 1e-12:      # полная модель с тем же критерием: её время
            if fdrun.get("t_solve_min"):
                t_hi = max(t_hi, int(5 * math.ceil(float(fdrun["t_solve_min"]) / 5)))
            if fdrun.get("peak_mem_gb"):
                mem_ = max(mem_, int(math.ceil(float(fdrun["peak_mem_gb"]))))
        dt_ = str(fdrun.get("date") or "")
        fdi = dict(p=fdp, pr=fdr, run=fdrun, diffs=fd_diffs(fdp, fdr, sym_run, ff_del),
                   diffs_en=fd_diffs(fdp, fdr, sym_run, ff_del, "en"), gaps=[], t_rng=(FD_TIME[0], t_hi), mem=mem_,
                   cells=fdrun.get("cells"), fd_hist_ok=not dd_fd, ff_in_prj=False,
                   date=("%s.%s.%s" % (dt_[8:10], dt_[5:7], dt_[:4])) if re.fullmatch(r"\d{4}-\d\d-\d\d", dt_) else None)
        rep["fd"] = dict(macro=fdp, run=fdr, diffs=fdi["diffs"], fd_hist_ok=fdi["fd_hist_ok"])
        for s in steps:                                     # ускорение видеокарты только у временной области: без флага
            s["gpu_line"] = None
        gpu = False
    else:
        gpu = mark_gpu(steps)
    # исполнение на стойках: полиамид стоек и головок в макросе под понятным именем ST.NYLON_CST (cubelib.build в
    # проекте расчёта назвал его DielN); при сверках макроса с проектом и с моделью cubelib имя приравнивается
    mat_map = {}
    if ST.on(m["params"]):
        names_, _ = diel_names(Q)
        for k_, it_ in enumerate(Q["slabs"]):
            if it_.get("role"):
                mat_map[names_[k_]] = ST.NYLON_CST
        if len(set(mat_map)) != 1 or any(names_[k_] in mat_map for k_, it_ in enumerate(Q["slabs"])
                                         if not it_.get("role")):
            errors.append("материал полиамида стоек делит имя с FR4 плат или их несколько: %s" % mat_map)
        steps = [dict(s, code=rename_mats(s["code"], mat_map)) for s in steps]
        src_td = [dict(s, code=rename_mats(s["code"], mat_map)) for s in src_td] if src_td is not None else None
    rep["mat_map"] = mat_map
    fh = film_hole_d(Q)
    G_drw, e_drw = drw_geometry(m)
    if G_drw is None:
        warns.append("геометрия чертежей (gen_drw.build_geometry) недоступна, отверстие плёнки по своему правилу, "
                     "обозначения деталей из таблицы по умолчанию: %s" % e_drw)
    else:
        try:
            fh_d = float(G_drw["parts"]["film"]["hole"][2])
            if abs(fh_d - fh) > 1e-6:
                warns.append("отверстие прокладки в чертежах %s мм, по правилу %s мм: взято из чертежей" % (fh_d, fh))
                fh = fh_d
            dd_ = G_drw.get("des") or {}
            for k_my, k_drw in (("assembly", "asm"), ("bottom", "bot"), ("hat", "hat"), ("disk", "disk")):
                if dd_.get(k_drw) and dd_[k_drw] != des[k_my]:
                    warns.append("обозначение %s в чертежах %s: взято из чертежей" % (des[k_my], dd_[k_drw]))
                    des[k_my] = dd_[k_drw]
            for k in ("pin_hat", "pin_disk", "jump", "feed", "film", "cap", "skirt", "collar"):
                if dd_.get(k):
                    des[k] = dd_[k]
        except Exception as e:
            warns.append("геометрия чертежей прочитана не полностью: %r" % e)
    rep["des"], rep["film_hole"] = des, fh
    film = film_step(Q, fh)
    for s in steps + ([dict(cap="film", code=film["code"])] if film else []):
        if not with_balance(s["code"]):
            errors.append("шаг %r: With/End With не парны" % s["cap"])
    D = describe(Q, geo)
    D["film"], D["film_hole"] = FI, fh
    D["mat_map"] = mat_map
    if FI and film:                                        # слой плёнки посчитан, заполнять в макросе нечего
        errors.append("params.film и воздушный зазор g_air под нижней платой одновременно")
    if D["problems"]:
        warns += ["описание модели: %s" % p for p in D["problems"]]
    if fdi and D["ok"]:                                    # кольцевые зазоры колечек перемычек и островка ввода
        hat_, disk_ = D["boards"]
        gl = [p["win"]["r"] - p["info"]["r"] for p in hat_["pads"]
              if p["win"] and p["win"]["kind"] == "circ" and p["info"]["kind"] == "circ"]
        if disk_.get("island") and disk_.get("island_win") and disk_["island"]["info"]["kind"] == "circ":
            gl.append(disk_["island_win"]["r"] - disk_["island"]["info"]["r"])
        fdi["gaps"] = gl
    for key, bd in (("hat", D["boards"][0] if D["ok"] else None), ("disk", D["boards"][1] if D["ok"] else None)):
        if bd and bd["info"]["kind"] == "rect":
            w = max(bd["info"]["dx"], bd["info"]["dy"])
            dig = 1 if w <= 20 else 2 if w <= 30 else 3 if w <= 50 else 4 if w <= 80 else 5 if w <= 125 else 6 if w <= 200 else 7
            if des[key].split(".")[1][:5] == "75875" and des[key].split(".")[1][5] != str(dig):
                warns.append("обозначение %s: ширина платы %s мм по классификатору даёт 75875%d" % (des[key], ru_g(w), dig))

    # ---- 2. макрос и статическая проверка
    hdr = bas_header(D, Q, mesh, ffl, steps, m, same, film, des, fdi)
    bas_txt = make_bas(hdr, steps, film)
    exp_ff = expected_steps(steps, film, False, False)
    exp_tt = expected_steps(steps, film, True, True)
    try:
        sim_ff = simulate_bas(bas_txt, {})
        sim_tt = simulate_bas(bas_txt, {"useGPU": True, "useFilm": True})
        errors += ["макрос (флаги по умолчанию): %s" % d for d in compare_steps(sim_ff, exp_ff, "разбор", "ожидалось")]
        errors += ["макрос (useGPU, useFilm): %s" % d for d in compare_steps(sim_tt, exp_tt, "разбор", "ожидалось")]
        if same and src_hist is not None:
            src_true = [dict(cap=s["cap"], code=list(s["code"])) for s in src_td]
            sim_gpu = simulate_bas(bas_txt, {"useGPU": True, "useFilm": False})
            errors += ["макрос (useGPU) против проекта: %s" % d for d in compare_steps(
                sim_gpu[:n_td] if fdm else sim_gpu, src_true, "разбор", "проект")]
        rep["static"] = dict(steps_default=len(sim_ff), steps_flags=len(sim_tt))
    except Exception as e:
        errors.append("разбор макроса: %r" % e)

    # ---- 3. папка 02_CST и копия проекта
    out = Path(a.out)
    out = out if out.name == "02_CST" else out / "02_CST"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    bas_name = name + "_build_CST2024.bas"
    (out / bas_name).write_bytes(bas_txt.encode("ascii"))
    e_, w_, cp = copy_project(tag, out, name, ignore=IGNORE_FD_FF if (fdm and not m.get("ff_missing")) else IGNORE)
    errors += e_
    warns += w_
    rep["copy"] = cp
    if cp:
        miss = [ffn for ffn in (L.ff_name(f) for f in ffl)
                if not any(f.startswith(ffn) and f.endswith(".ffm") for f in cp["res_files"])]
        if fdm:                                            # у частотного решателя ДН может не быть (fd2runs: ff_missing)
            fdi["ff_in_prj"] = not miss
            if miss and not m.get("ff_missing"):
                warns.append("в копии нет результатов мониторов %s, хотя ДН расчёта выгружена" % miss)
        else:
            for ffn in miss:
                errors.append("в копии нет результата монитора %s" % ffn)
    pkg_cst = (out / (name + ".cst")) if cp else None

    # ---- 4. проверка в CST
    W = CHECK_ROOT / tag
    W.mkdir(parents=True, exist_ok=True)
    s11_ref = None
    sp = RUNS / tag / "s11.npz"
    if sp.exists():
        import numpy as np
        z = np.load(sp)
        s11_ref = (list(map(float, z["f"])), list(map(complex, z["s11_cst"])))
    ref_cells, fdc = m.get("cells"), None
    if fdm:                     # начальная сетка тетраэдров сверяется с расчётом, если он на полной модели с той же сеткой
        same_mesh = not fdrun.get("sym") and all(fdi["pr"][k] == fdi["p"][k] for k in ("cpw", "cpb", "f1", "f2", "threads"))
        ref_cells = fdrun.get("cells0") if same_mesh else None
        fdc = dict(steps=steps_fd, n_td=n_td, skip_prj=("MONITORS",) if fdrun.get("ff_deleted") else ())
        ffz = RUNS / tag / "ff.npz"
        if ffz.exists() and cp and fdi.get("ff_in_prj"):  # ДН есть: в копии проекта она должна открываться
            import numpy as np
            z_ = np.load(ffz)
            fdc["ff_ref"] = dict(f=float(z_["freqs"][0]), th=[float(x) for x in z_["th"]],
                                 ph=[float(x) for x in z_["ph"]], G=np.asarray(z_["G"][0], float).tolist())
    key = sha(CHECK_VERSION, bas_txt, json.dumps(L._jsonable(Q), sort_keys=True, ensure_ascii=False),
              src_hp.read_bytes() if src_hp.exists() else b"", str((RUNS / tag / (tag + ".cst")).stat().st_size)
              if cp else "", "mesh" if not a.no_mesh else "nomesh", name, str(m.get("cells")),
              ("fd %s %s %s" % (ref_cells, fdc["skip_prj"], bool(fdc.get("ff_ref")))) if fdm else "")
    chk = None
    cr = W / "check_result.json"
    if a.no_check:
        warns.append("проверка в CST не выполнялась (--no-check), README так и говорит")
    else:
        old = json.loads(cr.read_text(encoding="utf-8")) if cr.exists() else None
        if old and old.get("key") == key and old.get("ok") and not a.recheck:
            chk = old
            print("Проверка в CST: макрос и проект не менялись, итог %s взят из %s" % (old.get("date"), cr))
        else:
            print("Проверка макроса в своём CST (без расчёта)...", flush=True)
            R = cst_check(W, Q, mesh, ffl, bas_txt, film, src_td, exp_ff, exp_tt, pkg_cst, name, ref_cells,
                          s11_ref, do_mesh=not a.no_mesh, keep_work=a.keep_work, log=lambda s: print(s, flush=True),
                          from_project=a.from_project and not rep.get("steps_same_initial", True), fd=fdc,
                          mat_map=mat_map)
            R["ok"] = not R["errors"] and bool(R.get("pid_closed")) and R.get("n_solids") is not None
            R["key"], R["date"] = key, time.strftime("%d.%m.%Y")
            cr.write_text(json.dumps(L._jsonable(R), ensure_ascii=False, indent=1), encoding="utf-8")
            chk = R
        if not chk.get("ok"):
            errors += ["проверка в CST: %s" % e for e in chk.get("errors", [])] or ["проверка в CST не прошла"]
        warns += ["проверка в CST: %s" % w for w in chk.get("warnings", [])]
        if chk.get("solid_names") is not None:           # перечень тел README против тел, построенных CST
            mine = sorted(n for n, _, _ in body_list(Q, D, None))
            if mine != sorted(chk["solid_names"]):
                errors.append("перечень тел README не как в CST: лишние %s, нет %s" % (
                    sorted(set(mine) - set(chk["solid_names"])), sorted(set(chk["solid_names"]) - set(mine))))
    rep["check"] = chk

    # ---- 5. README
    date = time.strftime("%d.%m.%Y", time.localtime(mp.stat().st_mtime))
    if fdi and fdi.get("date"):                            # дата расчёта частотным решателем, а не перевода fd2runs
        date = fdi["date"]
    n_steps = len(steps)
    txt = readme(D, Q, mesh, ffl, m, name, bas_name, len(bas_txt) / 1024, n_steps, cp, chk if chk and chk.get("ok")
                 else None, film, des, same, gpu, date, a.from_project, fdi)
    bad = text_problems(txt, tag) + ["макрос: " + p for p in text_problems(bas_txt, tag) if "десятичная" not in p]
    errors += ["README: %s" % b_ for b_ in bad]
    (out / "README.txt").write_bytes(txt.encode("utf-8"))

    # ---- итог
    files = sorted((str(p.relative_to(out)), p.stat().st_size) for p in out.iterdir())
    total = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    rep.update(out=str(out), files=files, total_bytes=total, steps=[s["cap"] for s in steps], same_as_run=same,
               gpu_flag=gpu, film=bool(film), errors=errors, warnings=warns, t_min=round((time.time() - t_start) / 60, 2))
    (W / "gen_cst_report.json").write_text(json.dumps(L._jsonable(rep), ensure_ascii=False, indent=1), encoding="utf-8")
    lines = ["gen_cst.py %s -> %s (%s)%s" % (tag, out, time.strftime("%d.%m.%Y %H:%M"),
                                             ", частотный решатель (--solver fd)" if fdm else "")]
    lines += ["  %s  %s" % (f, ("%.1f МБ" % mb(sz)) if sz > 2 ** 20 else ("%.1f КБ" % (sz / 1024))) for f, sz in files]
    lines.append("  всего %.1f МБ, шагов истории %d (%s), совпадают с проектом расчёта: %s" % (
        mb(total), n_steps, ", ".join(s["cap"] for s in steps), "да" if same else "нет"))
    if chk:
        lines.append("  CST: тел %s, портов %s, мониторов %s, ячеек %s, d габарита %.1e мм, dV %.1e, S1,1 копии %s" % (
            chk.get("n_solids"), chk.get("ports"), chk.get("monitors"), chk.get("cells"), chk.get("max_bb") or 0,
            chk.get("max_dv") or 0, "совпал" if chk.get("s11_max_diff") is not None and not chk.get("errors") else "-"))
    lines += ["  ПРЕДУПРЕЖДЕНИЕ: " + w for w in warns]
    lines += ["  ОШИБКА: " + e for e in errors]
    lines.append("  итог: %s, %.1f мин" % ("ошибок нет" if not errors else "ошибок %d" % len(errors),
                                         (time.time() - t_start) / 60))
    (W / "gen_cst_report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if not errors else 2


if __name__ == "__main__":
    sys.exit(main())
