# -*- coding: utf-8 -*-
r"""Сборщик пакета изготовления набора метаповерхностей (МП) к изготовленному патчу 2,45 ГГц МГТУ.464656.281
(лабораторная работа, антенна с метаповерхностью МГТУ.464656.544).

  make_ms_package.py <kit.json> <папка пакета> [--log файл] [--force] [--lab]

Порядок работы
  1. Нормализованная копия набора (gerber_dir каждой МП равна её ключу, решение 6) в служебной папке.
  2. Проверка набора до сборки (решение 5), две независимые: своя (check_geom, медь колец не ближе
     mslib.HOLE_KEEP к осям стоек, ключ, обозначения, исполнения, расчёты runs\<тег>, геометрия МП в наборе как в
     расчёте) и pkg_mpdata.py, который пишет файл характеристик (решение 2) и сам отказывает при нарушении HOLE_KEEP,
     ошибке геометрии, отсутствии места под ключ и метку, неверном обозначении и т. п. При любой ошибке пакет не
     создаётся.
  3. Сборка во временной папке <папка пакета>.part рядом с целевой:
       01_Gerber_Rezonit\<ключ МП>   ms_gerber.py (файлы фотошаблонов с латинскими именами, в комментариях G04 и
                                     сверловки обозначение платы латиницей), README.txt в каждой папке (ключ и метка
                                     ориентации по файлу характеристик), ЗАКАЗ_README.txt; у МП из двух плат (params
                                     low или top2) две папки <ключ МП>_нижняя и <ключ МП>_верхняя, у МП из трёх плат
                                     (low и top2) три: _нижняя, _средняя, _верхняя; обозначения designation_low
                                     (плата low), designation_top (основная плата), designation_top2 (плата top2);
       02_CST                        pkg_cst.py;
       03_Чертежи                    pkg_eskd.py и pkg_simple.py, один README.txt на оба комплекта;
       04_Характеристики             pkg_plots.py;
       ПАСПОРТ.txt                   pkg_passport.py;
       05_Лабораторная_работа        только с ключом --lab: pkg_lab.py (методические указания, DOCX и PDF), после
                                     остальных шагов; его рисунки и журнал пишутся в служебную папку. Сбой методички
                                     не отменяет остальной пакет: пакет выпускается без папки 05, в журнале стоит
                                     ОШИБКА МЕТОДИЧКИ, код выхода 3.
     Генераторы, которые принимают ключи --chars и --log, получают файл характеристик и служебный журнал.
  4. Проверки готового пакета: состав папок; чертёж (PNG и DXF) у каждой платы по её обозначению; ссылки чертежей на
     папки фотошаблонов (решение 6); крепёж (винт или шпилька с гайкой, длины), ярусы втулок, ключи, метки и
     обозначения плат чертежей ЕСКД как в файле характеристик; винты только из ряда в продаже (pkg_mpdata.SCREWS); нет
     служебных сведений в текстах, README, макросах, надписях DXF и журналах сообщений в копиях проектов CST
     (решение 4: пути C:\WORK, слово runs, kit, имена скриптов, .py, .json, теги прогонов); нет длинного тире и
     слова КСВН. Подписи в PNG не проверяются (их проверяют сами генераторы). Наглядный чертёж из 2-4 листов.
     Элемент набора с полем probe_params (проверка генераторов) даёт предупреждение вместо ошибки сверки с расчётом.
  5. Только если ошибок нет, .part переименовывается в папку пакета (старая заменяется лишь с --force и только если
     похожа на пакет этого сборщика).

Служебное (журнал, отчёты генераторов, нормализованный набор, файл характеристик) пишется вне пакета: рядом с
журналом в папку <имя журнала>_служебное, без --log во временную папку (путь печатается).
Код выхода 0: пакет собран и проверен. 2: ошибка (пакет не создан или не заменён, причины в журнале). 3 (только
с --lab): пакет собран и проверен, но методические указания не собраны (папки 05_Лабораторная_работа в пакете нет).
Python: "C:\Program Files\CST Studio Suite 2026\Python\python.exe", PYTHONIOENCODING=utf-8. CST не нужен."""
import argparse
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
META = HERE.parent
for _p in (str(META), str(HERE), r"C:\WORK\gostlib"):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import mslib  # noqa: E402
import pkg_mpdata as D  # noqa: E402  (платы двухслойной МП, сверка параметров набора с расчётом)

PY = sys.executable
RUNS = META / "runs"
GERBER = META / "ms_gerber.py"
GEN = {k: HERE / ("pkg_%s.py" % k) for k in ("cst", "eskd", "simple", "plots", "passport", "mpdata", "lab")}
LAB_DIR = "05_Лабораторная_работа"
BUSH_D = 5.0                                     # наружный диаметр втулки (размер гайки М2,5 под ключ), мм
LAB_TIMEOUT = 3600
KEY, KEY_KEEP = (0.0, 23.5), 1.5                 # ключ ориентации как в ms_gerber.py и pkg_eskd.py
PATCH_DES = "МГТУ.464656.281"                    # изготовленная антенна, над которой ставятся платы МП
FINISH = "HASL бессвинцовый (допустимая замена: иммерсионное золото)"   # одно покрытие для формы заказа завода
CORNER, CORNER_D, KEY_D, CLR = 23.5, 2.7, 1.6, 0.6
FR4_STD = (0.5, 0.8, 1.0, 1.2, 1.5, 2.0)         # толщины FR4 Резонита, мм
MS_KEYS = ("ms", "Nm", "pm", "am", "wm", "tm", "gm", "Sm", "ms_shape", "ms_side", "eps_m", "tand_m", "amy", "pmy",
           "cm", "rot", "ccut", "cscale", "hcut")                  # параметры платы МП (сверка набора с расчётом)
TOP = ("01_Gerber_Rezonit", "02_CST", "03_Чертежи", "04_Характеристики", "ПАСПОРТ.txt")
SIMPLE_FILES = ("Наглядный_чертёж.pdf", "Наглядный_лист1.png", "Наглядный_лист2.png")
TIMEOUT = 1800
TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
              ["a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t",
               "u", "f", "kh", "ts", "ch", "sh", "shch", "", "y", "", "e", "yu", "ya"]))


# ============================================================================================ мелочи
def fc(v, nd=1):
    """Число с десятичной запятой без лишних нулей: 0,8 / 3 / 23,5."""
    s = ("%.*f" % (nd, float(v))).rstrip("0").rstrip(".")
    return ("0" if s in ("", "-0") else s).replace(".", ",")


def plural(n, forms):
    n = abs(int(n)) % 100
    if 11 <= n <= 19:
        return forms[2]
    n %= 10
    return forms[0] if n == 1 else forms[1] if 2 <= n <= 4 else forms[2]


def translit(s):
    out = []
    for ch in str(s):
        lo = ch.lower()
        if lo in TR:
            t = TR[lo]
            out.append(t.upper() if (ch != lo and t) else t)
        else:
            out.append(ch)
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", "".join(out)).strip("_") or "MS"


def translit_des(des):
    """Обозначение платы латиницей, как в строке G04 фотошаблона: МГТУ.758754.541 -> MGTU.758754.541."""
    return translit(des).upper() if des else ""


def full_params(p):
    """Полный словарь модели как в mslib.run_ms: PL.DEFAULT + BASE + MS_DEFAULT + params, патч всегда BASE."""
    P = dict(mslib.PL.DEFAULT)
    P.update(mslib.BASE)
    P.update(mslib.MS_DEFAULT)
    P.update({k: v for k, v in (p or {}).items() if v is not None})
    for k in mslib.PATCH_KEYS:
        P[k] = mslib.BASE[k]
    return P


def sym90(P):
    def key_of(o):
        return tuple(sorted((round(float(x), 3) + 0.0, round(float(y), 3) + 0.0) for x, y in o))
    R = mslib.ring_polys(P)
    keys = {key_of(o) for _, o, _, _ in R}
    return bool(R) and all(key_of([(-y, x) for x, y in o]) in keys for _, o, _, _ in R)


def min_ring_gap(P):
    """Наименьший зазор между медью соседних колец, мм (как в mslib.check_geom)."""
    rp = mslib.ring_polys(P)
    best = None
    for a in range(len(rp)):
        for b in range(a + 1, len(rp)):
            oa, ob = rp[a][1], rp[b][1]
            if (max(x for x, _ in oa) < min(x for x, _ in ob) - 5 or max(x for x, _ in ob) < min(x for x, _ in oa) - 5
                    or max(y for _, y in oa) < min(y for _, y in ob) - 5 or max(y for _, y in ob) < min(y for _, y in oa) - 5):
                continue
            d = min(min(mslib._dseg(p, ob) for p in oa), min(mslib._dseg(p, oa) for p in ob))
            best = d if best is None else min(best, d)
    return best


class Log:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.f = open(self.path, "w", encoding="utf-8")
        self.errors, self.warnings = [], []

    def __call__(self, *a, echo=True):
        s = " ".join(str(x) for x in a)
        self.f.write(s + "\n")
        self.f.flush()
        if echo:
            try:
                print(s, flush=True)
            except UnicodeEncodeError:
                print(s.encode("ascii", "replace").decode("ascii"), flush=True)

    def err(self, s):
        self.errors.append(s)
        self("ОШИБКА: " + s)

    def warn(self, s):
        self.warnings.append(s)
        self("ПРЕДУПРЕЖДЕНИЕ: " + s)

    def close(self):
        self.f.close()


def run(cmd, log, title, timeout=TIMEOUT):
    """Запуск генератора отдельным процессом; весь вывод в журнал, на экран хвост. Возвращает (код, вывод)."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    log("")
    log("---- %s" % title)
    log("     " + " ".join('"%s"' % c if " " in str(c) else str(c) for c in cmd), echo=False)
    t0 = time.time()
    try:
        p = subprocess.run([str(c) for c in cmd], capture_output=True, env=env, timeout=timeout)
        out = p.stdout.decode("utf-8", "replace") + (("\n" + p.stderr.decode("utf-8", "replace")) if p.stderr else "")
        rc = p.returncode
    except subprocess.TimeoutExpired:
        out, rc = "превышено время %d с" % timeout, -1
    for ln in out.rstrip().splitlines():
        log("     | " + ln, echo=False)
    tail = [ln for ln in out.rstrip().splitlines() if ln.strip()][-3:]
    for ln in tail:
        log("     | " + ln[:200])
    log("     код выхода %s, %.0f с" % (rc, time.time() - t0))
    return rc, out


def rmtree(p):
    def onerr(func, path, _exc):
        try:
            os.chmod(path, 0o666)
            func(path)
        except Exception:                                  # noqa: BLE001
            pass
    shutil.rmtree(p, onerror=onerr)


def src_of(script):
    try:
        return Path(script).read_text(encoding="utf-8")
    except OSError:
        return ""


def supports(script, flag):
    """Принимает ли генератор ключ командной строки (по тексту скрипта; общий разбор pkg_mpdata.parse_args знает
    --chars, --log и --draft)."""
    s = src_of(script)
    return ('"%s"' % flag) in s or (flag in ("--chars", "--log", "--draft") and "D.parse_args(" in s)


# ============================================================================================ 1. набор
def board_infos(it, k, P, used):
    """Платы одной МП для фотошаблонов снизу вверх (pkg_mpdata.board_params): одна, две (нижняя и верхняя) или три
    (нижняя, средняя, верхняя). Каждая: role, name, P (параметры одной платы), des, gdir (папка в 01_Gerber_Rezonit),
    ascii (имена файлов), hc, kc, use_key, sym."""
    out = []
    bps = D.board_params(P)
    for (role, Pb), name in zip(bps, D.board_names(len(bps))):
        gdir = ("%s_%s" % (k, name)) if name else k
        des = str(it.get(D.DES_KEY[role]) or "") if role in D.DES_KEY else str(it.get("designation") or "")
        a = translit(gdir)                                    # латинское имя файлов фотошаблонов
        b, i = a, 2
        while b.lower() in used:
            b, i = "%s_%d" % (a, i), i + 1
        used.add(b.lower())
        hc = mslib.hole_clearance(Pb)
        kp = D.key_place(Pb)                                  # штатное место ключа или смещённое вдоль кромки
        out.append(dict(role=role, name=name, P=Pb, des=des, gdir=gdir, ascii=b, hc=hc, kc=kp["std_clear"],
                        use_key=kp["use"], key_xy=tuple(kp["xy"]), key_shift=kp["shift"], keyplace=kp,
                        sym=sym90(Pb)))
    return out


def check_kit(kit, log):
    """Своя проверка набора до сборки. Возвращает список описаний МП."""
    items = kit.get("items") or []
    if not items:
        log.err("в наборе нет МП (items)")
        return []
    keys = [str(it.get("key") or "") for it in items]
    if any(not k for k in keys) or len(set(keys)) != len(keys):
        log.err("ключи МП пустые или повторяются: %s" % keys)
    des = []
    for it in items:
        pr = it.get("params") or {}
        if pr.get("low") or pr.get("top2"):                   # МП из нескольких плат: обозначение у каждой платы
            roles = (["low"] if pr.get("low") else []) + ["top"] + (["top2"] if pr.get("top2") else [])
            des += [str(it.get(D.DES_KEY[r_]) or "") for r_ in roles]
        else:
            des.append(str(it.get("designation") or ""))
    for d in des:
        if not re.match(r"^МГТУ\.\d{6}\.\d{3}$", d):
            log.err("обозначение «%s» не вида МГТУ.ХХХХХХ.ХХХ" % d)
    if len(set(des)) != len(des):
        log.err("обозначения плат МП повторяются: %s" % des)
    exs = [str(it.get("execution") or "") for it in items]
    if exs[0] != "" or len(set(exs)) != len(exs):
        log.err("исполнения: у первой МП основное (пустое), без повторов, сейчас %s" % exs)
    base = kit.get("base_tag") or "b0"
    for t in [base] + [it.get("tag") for it in items]:
        if not t or not (RUNS / str(t) / "data.npz").exists() or not (RUNS / str(t) / "metrics.json").exists():
            log.err("нет расчёта %s (data.npz и metrics.json)" % t)
    info, used = [], set()
    for n, it in enumerate(items):
        k = it.get("key") or ("МП-%d" % (n + 1))
        mp = {}
        try:
            mp = json.loads((RUNS / str(it.get("tag")) / "metrics.json").read_text(encoding="utf-8")).get("params") or {}
        except Exception:                                     # noqa: BLE001
            pass
        P = full_params(it.get("params") or mp)
        g = mslib.check_geom(P)                               # у МП из нескольких плат все платы и зазоры
        if g:
            log.err("%s: геометрия МП, %s" % (k, g))
        boards = board_infos(it, k, P, used)
        for bd in boards:
            pre = ("%s плата %s" % (k, bd["name"])) if bd["name"] else k
            if bd["hc"] < mslib.HOLE_KEEP - 1e-9:
                log.err("%s: медь колец в %s мм от оси стойки, нужно не меньше %s (HOLE_KEEP)" % (
                    pre, fc(bd["hc"], 2), fc(mslib.HOLE_KEEP, 2)))
            tm = float(bd["P"]["tm"])
            if not any(abs(tm - t) < 1e-6 for t in FR4_STD):
                log.err("%s: толщина FR4 %s мм не из ряда Резонита %s" % (pre, fc(tm, 3), ", ".join(
                    fc(t) for t in FR4_STD)))
            log("  %-5s %s %s%s «%s»: колец %d, до стоек %s мм, место ключа %s мм%s, %s, плата %s × %s × %s, зазор %s, "
                "папка %s" % (k, it.get("tag"), bd["des"], (" (%s)" % bd["name"]) if bd["name"] else "",
                              it.get("title", ""), len(mslib.ring_polys(bd["P"])), fc(bd["hc"], 2), fc(bd["kc"], 2),
                              (" (ключ смещён в (%s; %s): от края до меди %s, до втулки %s, до края платы %s мм)" % (
                                  fc(bd["key_xy"][0], 2), fc(bd["key_xy"][1], 2), fc(bd["keyplace"]["cu_edge"], 2),
                                  fc(bd["keyplace"]["bush_edge"], 2), fc(bd["keyplace"]["board_edge"], 2)))
                              if bd["key_shift"] else "",
                              "симметрия 90°" if bd["sym"] else "несимметрична", fc(bd["P"]["Sm"]),
                              fc(bd["P"]["Sm"]), fc(tm, 3), fc(bd["P"]["gm"], 3), bd["gdir"]))
        if mp:                                                # набор против расчёта: размеры с точностью D.GEOM_TOL
            pd = D.params_diff(it.get("params") or mp, mp)
            big = [x for x in pd if not x[3]]
            small = [x for x in pd if x[3]]
            probe = str(it.get("probe_params") or "").strip()
            if big:
                msg = "%s: геометрия МП в наборе отличается от расчёта %s: %s" % (k, it.get("tag"), ", ".join(
                    "%s %s/%s" % (kk, a_, b_) for kk, a_, b_, _ in big))
                if probe:                                     # только проверка генераторов, такой пакет не выпускается
                    log.warn("ПРОБА (%s), %s" % (probe, msg))
                else:
                    log.err(msg)
            if small:
                log.warn("%s: размеры в наборе и в расчёте %s отличаются не больше %s мм: %s" % (
                    k, it.get("tag"), fc(D.GEOM_TOL, 3), ", ".join("%s %s/%s" % (kk, a_, b_)
                                                                   for kk, a_, b_, _ in small)))
        top = boards[-1]
        info.append(dict(it=it, key=k, P=P, hc=min(bd["hc"] for bd in boards), kc=top["kc"], use_key=top["use_key"],
                         sym=top["sym"], ascii=top["ascii"], boards=boards, two=len(boards) > 1, board=None,
                         mount=None))
    return info


def normalize(kit):
    """Копия набора: gerber_dir каждой МП равна её ключу (решение 6); без params у МП подставляются params расчёта,
    чтобы все генераторы видели одну и ту же плату."""
    k2 = json.loads(json.dumps(kit, ensure_ascii=False))
    for it in k2["items"]:
        it["gerber_dir"] = it.get("key")
        if not it.get("params"):
            try:
                it["params"] = json.loads((RUNS / str(it.get("tag")) / "metrics.json").read_text(
                    encoding="utf-8")).get("params") or {}
            except (OSError, ValueError):
                pass
    return k2


def attach_chars(info, ch, log):
    """Ключ, метка и крепёж каждой МП из файла характеристик; сверка со своей проверкой."""
    by_key = {it.get("key"): it for it in ch.get("items") or []}
    for d in info:
        c = by_key.get(d["key"])
        if c is None:
            log.err("%s: нет в файле характеристик" % d["key"])
            continue
        b, m = c.get("board") or {}, c.get("mount") or {}
        d["board"], d["mount"] = b, m
        cbs = c.get("boards") or [b]
        if len(cbs) != len(d["boards"]):
            log.err("%s: плат по файлу характеристик %d, по своей проверке %d" % (d["key"], len(cbs), len(d["boards"])))
        for cb, bd in zip(cbs, d["boards"]):
            pre = ("%s плата %s" % (d["key"], bd["name"])) if bd["name"] else d["key"]
            bd["board"] = cb
            use = bool((cb.get("key") or {}).get("use"))
            if use != bd["use_key"]:
                log.err("%s: ключ по файлу характеристик %s, по своей проверке %s" % (pre, use, bd["use_key"]))
            kxy = (cb.get("key") or {}).get("xy") or list(KEY)
            if use and (abs(float(kxy[0]) - bd["key_xy"][0]) > 1e-6 or abs(float(kxy[1]) - bd["key_xy"][1]) > 1e-6):
                log.err("%s: место ключа по файлу характеристик (%s; %s), по своей проверке (%s; %s)" % (
                    pre, fc(kxy[0], 2), fc(kxy[1], 2), fc(bd["key_xy"][0], 2), fc(bd["key_xy"][1], 2)))
            if abs(float(cb.get("hole_clear") or 0) - bd["hc"]) > 0.01:
                log.err("%s: зазор до стоек по файлу характеристик %s мм, по своей проверке %s мм" % (
                    pre, fc(cb.get("hole_clear") or 0, 2), fc(bd["hc"], 2)))
            if cb.get("gerber_dir") not in (None, "", bd["gdir"]):
                log.err("%s: папка фотошаблонов в файле характеристик %s, нужна %s" % (pre, cb.get("gerber_dir"),
                                                                                       bd["gdir"]))
            if cb.get("designation") not in (None, "", bd["des"]):
                log.err("%s: обозначение в файле характеристик %s, в наборе %s" % (pre, cb.get("designation"), bd["des"]))
            if not use and not cb.get("mark") and not cb.get("sym90"):
                log.err("%s: нет ни ключа, ни метки ориентации" % pre)
        if c.get("gerber_dir") not in (None, d["key"]):
            log.err("%s: папка фотошаблонов в файле характеристик %s, нужна %s" % (d["key"], c.get("gerber_dir"), d["key"]))
        if m.get("fastener") == "stud":
            if m.get("stud_L") is None or not m.get("nut"):
                log.err("%s: шпилька не подобрана (%s)" % (d["key"], m.get("fast_short")))
        elif m.get("screw_L") is None:
            log.err("%s: винт не подобран (%s)" % (d["key"], m.get("screw_text")))
        if m.get("screw_L") is not None and m["screw_L"] not in D.SCREWS:
            log.err("%s: винт М2,5×%s не из ряда винтов в продаже %s" % (d["key"], m["screw_L"], D.SCREWS))


# ============================================================================================ 2. фотошаблоны
def gerber_readme(d, bd, files):
    """README папки фотошаблонов одной платы (у МП из нескольких плат своя папка у каждой платы)."""
    it, P, b = d["it"], bd["P"], bd.get("board") or d["board"] or {}
    side = int(P.get("ms_side") or 1)
    n = len(mslib.ring_polys(P))
    gap = min_ring_gap(P)
    cu = files.get("top") or files.get("bot")
    other = [x for x in d["boards"] if x is not bd]
    L = ["Плата метаповерхности %s «%s»%s, %s. Количество на один комплект 1 шт." % (
        d["key"], it.get("title", ""), (", %s" % bd["name"]) if bd["name"] else "", bd["des"])]
    if other:
        L.append("%s состоит из %s. Эта плата %s, %s." % (
            d["key"], {2: "двух плат", 3: "трёх плат"}.get(len(d["boards"]), "%d плат" % len(d["boards"])),
            bd["name"], ", ".join("%s плата %s в папке 01_Gerber_Rezonit\\%s" % (o["name"], o["des"], o["gdir"])
                                  for o in other)))
    L += ["Материал FR4 (Tg 135), толщина %s мм, фольга 35 мкм. Без паяльной маски, без маркировки на заводе. "
          "Покрытие %s." % (fc(P["tm"], 3), FINISH),
          "Размер %s × %s мм, контур в файле %s." % (fc(P["Sm"], 2), fc(P["Sm"], 2), files["gko"]),
          "Медь только на %s стороне (файл %s), %d %s. Вторая сторона без меди." % (
              "верхней" if side > 0 else "нижней", cu, n, plural(n, ("кольцо", "кольца", "колец"))),
          "Отверстия неметаллизированные (файл %s), 4 отв. ⌀%s мм под крепёж М2,5 в точках (±%s; ±%s) от центра "
          "платы%s. Медь вокруг отверстий снята кольцом %s мм." % (
              files["drl"], fc(CORNER_D), fc(CORNER), fc(CORNER),
              (", ключ ориентации ⌀%s мм в точке (%s; %s)" % (fc(KEY_D), fc(bd["key_xy"][0], 2),
                                                               fc(bd["key_xy"][1], 2))) if bd["use_key"] else "",
              fc(CLR))]
    if bd["use_key"] and bd["key_shift"]:
        kp = bd["keyplace"]
        L[-1] = L[-1].replace("Медь вокруг отверстий снята", "Медь вокруг отверстий под крепёж снята")
        L.append("Ключ ориентации у этой платы смещён вдоль кромки на %s мм от штатного места (%s; %s), где у остальных "
                 "плат набора и у платы патча ключ стоит на оси платы: в штатном месте проходит медь колец. Так и должно "
                 "быть, отверстие не переносить. От края ключа до меди %s мм, до края платы %s мм. По ключу плату "
                 "ставят при сборке, без него её легко повернуть на 90°." % (
                     fc(abs(bd["key_shift"]), 2), fc(kp["std_xy"][0], 2), fc(kp["std_xy"][1], 2),
                     D.fg(math.floor(kp["cu_edge"] * 100 + 1e-9) / 100),      # 2,354 -> 2,35 (вниз, без лишних нулей)
                     fc(math.floor(kp["board_edge"] * 10 + 1e-9) / 10, 1)))
    if not bd["use_key"]:
        if b.get("mark"):
            L.append("Ключа ориентации нет (кольца рядом с его местом). Завод метку ориентации не наносит: её "
                     "наносит лаборатория маркировочной краской на готовую плату по чертежу платы %s (п. ТТ о "
                     "метке ориентации). От метки зависит правильная установка платы, без неё плату легко "
                     "повернуть на 90°." % bd["des"])
        else:
            L.append("Ключа ориентации нет, рисунок колец не меняется при повороте на 90°, положение платы при "
                     "сборке не важно.")
    if bd["hc"] < BUSH_D / 2 + 1.0:                           # медь колец ближе 1 мм к втулке ⌀5 (гайке, головке винта)
        L.append("Медь колец подходит к отверстиям под крепёж ближе, чем у остальных плат: от оси отверстия до меди "
                 "%s мм, от втулки ⌀%s мм до меди %s мм. Шайбы под крепёж не подкладывать. Крепёж полиамидный, "
                 "замыкания нет." % (fc(bd["hc"], 2), fc(BUSH_D), fc(bd["hc"] - BUSH_D / 2, 1)))
    L += ["Координаты в мм, начало в левом нижнем углу платы, вид сверху со стороны колец. Центр платы стоит над "
          "центром патча.",
          "Наименьшая ширина полоски кольца %s мм%s." % (
              fc(P["wm"], 2), (", наименьший зазор между кольцами %s мм" % fc(gap, 2)) if gap is not None else ""),
          "Чертёж платы %s в папке 03_Чертежи." % bd["des"]]
    return "\r\n".join(L) + "\r\n"


def order_readme(kit, info):
    asm = kit.get("assembly") or "МГТУ.464656.544"
    patch = kit.get("patch") or PATCH_DES
    L = ["Платы метаповерхностей к антенне %s (сборка %sСБ, лабораторная работа). Файлы фотошаблонов RS-274X и "
         "сверловки Excellon, единицы мм." % (patch, asm), "", "Состав заказа (на один комплект):"]
    for d in info:
        for bd in d["boards"]:
            P = bd["P"]
            L.append("  %s%s  %s  %s × %s мм, толщина %s мм, медь %s, %s, 1 шт., папка %s, файлы %s_*" % (
                d["key"], (" %s" % bd["name"]) if bd["name"] else "", bd["des"], fc(P["Sm"], 2), fc(P["Sm"], 2),
                fc(P["tm"], 3), "сверху" if int(P.get("ms_side") or 1) > 0 else "снизу",
                ("с ключом ⌀1,6" + (" (смещён)" if bd["key_shift"] else "")) if bd["use_key"] else "без ключа",
                bd["gdir"], bd["ascii"]))
    th = sorted({round(float(bd["P"]["tm"]), 3) for d in info for bd in d["boards"]})
    marks = ["%s%s" % (d["key"], (" %s" % bd["name"]) if bd["name"] else "") for d in info for bd in d["boards"]
             if not bd["use_key"] and (bd.get("board") or {}).get("mark")]
    shifted = [("%s%s" % (d["key"], (" %s" % bd["name"]) if bd["name"] else ""), bd) for d in info for bd in d["boards"]
               if bd["use_key"] and bd["key_shift"]]
    L += ["",
          "Имена папок даны кириллицей по обозначению плат в документации, имена файлов внутри латиницей. Если при "
          "упаковке или загрузке на сайт завода имя папки исказится, плата опознаётся по началу имени файла (столбец "
          "«файлы» выше) и по обозначению в первой строке каждого файла (строка G04 фотошаблона и комментарий файла "
          "сверловки, например %s)." % translit_des(info[0]["boards"][0]["des"]),
          "",
          "Общее для всех плат: FR4 (Tg 135), фольга 35 мкм, медь только на одной стороне, без паяльной маски, без "
          "маркировки на заводе, покрытие %s. Все отверстия неметаллизированные. Контур фрезеровать по файлу "
          "*_Contour.gko." % FINISH,
          ] + [("У платы %s (%s) ключевое отверстие ⌀%s мм стоит не на оси платы, а в точке (%s; %s) от её центра: "
                "смещено вдоль кромки на %s мм, потому что на оси проходит медь колец. Сверлить по файлу сверловки, "
                "не переносить." % (nm_, bd_["des"], fc(KEY_D), fc(bd_["key_xy"][0], 2), fc(bd_["key_xy"][1], 2),
                                    fc(abs(bd_["key_shift"]), 2))) for nm_, bd_ in shifted
               ] + ([("У %s %s ключевого отверстия нет. Метку ориентации на %s завод не наносит, её наносит лаборатория "
                 "маркировочной краской на готовую плату по чертежу платы." % (
                     "платы" if len(marks) == 1 else "плат", ", ".join(marks),
                     "эту плату" if len(marks) == 1 else "эти платы"))] if marks else []) + [
          ("Платы разной толщины (%s и %s мм) заказываются отдельными позициями." % (
              " мм, ".join(fc(t, 3) for t in th[:-1]), fc(th[-1], 3)))
          if len(th) > 1 else "Все платы одной толщины %s мм." % fc(th[0], 3),
          "В каждой папке README.txt с описанием платы. Чертежи плат и сборки в папке 03_Чертежи."]
    return "\r\n".join(L) + "\r\n"


def build_gerber(kit, info, stage, work, log):
    gdir = stage / "01_Gerber_Rezonit"
    gdir.mkdir(parents=True, exist_ok=True)
    tmp = work / "gerber_tmp"
    if tmp.exists():
        rmtree(tmp)
    tmp.mkdir(parents=True)
    for d in info:
        for bd in d["boards"]:                                # у МП из нескольких плат папка у каждой платы
            what = ("%s, %s плата" % (d["key"], bd["name"])) if bd["name"] else d["key"]
            pj = work / ("gerber_params_%s.json" % bd["ascii"])
            pj.write_text(json.dumps(bd["P"], ensure_ascii=False, indent=1), encoding="utf-8")
            cmd = [PY, "-B", GERBER, pj, tmp, bd["ascii"]] + (["--des", bd["des"]] if bd["des"] else [])
            if bd["use_key"] and bd["key_shift"]:             # ключ не на штатном месте: его ось задаётся явно
                cmd += ["--key", "%.4f,%.4f" % bd["key_xy"]]
            rc, out = run(cmd, log, "фотошаблоны %s (ms_gerber.py)" % what)
            src = tmp / bd["ascii"]
            if rc != 0 or not src.is_dir():
                log.err("ms_gerber.py для %s завершился с кодом %s" % (what, rc))
                continue
            m = re.search(r"колец (\d+)", out)
            n = len(mslib.ring_polys(bd["P"]))
            if not m or int(m.group(1)) != n:
                log.err("%s: ms_gerber.py вывел колец %s, а по mslib.ring_polys %d" % (what, m.group(1) if m else "?",
                                                                                        n))
            if ("без ключа" in out) == bd["use_key"]:
                log.err("%s: ключ в фотошаблонах и в проверке набора не совпадает" % what)
            dst = gdir / bd["gdir"]
            shutil.move(str(src), str(dst))
            a = bd["ascii"]
            files = dict(gko="%s_Contour.gko" % a, drl="%s_NPTH.drl" % a)
            if (dst / ("%s_Top.gtl" % a)).exists():
                files["top"] = "%s_Top.gtl" % a
            if (dst / ("%s_Bot.gbl" % a)).exists():
                files["bot"] = "%s_Bot.gbl" % a
            for f in [files["gko"], files["drl"]] + [files[x] for x in ("top", "bot") if x in files]:
                if not (dst / f).exists() or (dst / f).stat().st_size == 0:
                    log.err("%s: нет файла %s" % (what, f))
            if not ("top" in files or "bot" in files):
                log.err("%s: нет слоя меди (_Top.gtl или _Bot.gbl)" % what)
            drl = (dst / files["drl"]).read_text(encoding="ascii", errors="replace") if (dst / files["drl"]).exists() \
                else ""
            nh = len(re.findall(r"^X[-\d.]+Y[-\d.]+$", drl, flags=re.M))
            if nh != 4 + (1 if bd["use_key"] else 0):
                log.err("%s: в файле сверловки %d отверстий, ожидалось %d" % (what, nh, 4 + (1 if bd["use_key"] else 0)))
            if bd["use_key"]:                                 # ключ в сверловке стоит там же, где в проверке набора
                c0 = float(bd["P"]["Sm"]) / 2
                want = "X%.4fY%.4f" % (c0 + bd["key_xy"][0], c0 + bd["key_xy"][1])
                if not re.search(r"T\d+C1\.600", drl) or want not in drl:
                    log.err("%s: в файле сверловки нет ключа ⌀1,6 в точке (%s; %s) от центра платы" % (
                        what, fc(bd["key_xy"][0], 2), fc(bd["key_xy"][1], 2)))
            (dst / "README.txt").write_bytes(gerber_readme(d, bd, files).encode("utf-8"))
    (gdir / "ЗАКАЗ_README.txt").write_bytes(order_readme(kit, info).encode("utf-8"))
    rmtree(tmp)


# ============================================================================================ 3. чертежи
def merge_readme(ddir, work, log):
    """03_Чертежи: один README.txt на ЕСКД и наглядный комплект, служебные отчёты из пакета убрать."""
    for f in list(ddir.glob("*.json")):
        shutil.move(str(f), str(work / f.name))
        log("  служебный %s перенесён из 03_Чертежи в служебную папку" % f.name)
    eskd_rd = ddir / "README_ЕСКД.txt"
    rd = ddir / "README.txt"
    parts = []
    if rd.exists():
        parts.append(rd.read_text(encoding="utf-8").rstrip())
    if eskd_rd.exists():
        parts.append(eskd_rd.read_text(encoding="utf-8").rstrip())
        eskd_rd.unlink()
    txt = "\n\n".join(p for p in parts if p)
    if not txt:
        log.err("03_Чертежи: генератор ЕСКД не написал README")
    simple = sorted(p.name for p in ddir.glob("Наглядный_лист*.png"))
    if "Наглядный_лист1.png" not in txt and simple:
        chars_t = ("что показывает каждая метаповерхность по расчёту: таблица характеристик из паспорта, эллипсы "
                   "поляризации, графики K_стU и КЭ")
        lines = ["  Наглядный_чертёж.pdf  все листы",
                 "  Наглядный_лист1.png  из чего состоит антенна и как поставить метаповерхность: разнесённый вид, "
                 "состав набора с позициями сборочного чертежа, порядок сборки%s" % (
                     ", виды сверху всех плат МП" if len(simple) == 2 else "")]
        if len(simple) >= 3:
            for i_ in range(2, len(simple)):
                lines += ["  Наглядный_лист%d.png  виды сверху плат МП с ключами ориентации и креплением" % i_]
            lines += ["  Наглядный_лист%d.png  %s" % (len(simple), chars_t)]
        else:
            lines += ["  Наглядный_лист2.png  " + chars_t]
        txt += "\n\nНаглядный чертёж (простой чертёж-пояснение, не ГОСТ)\n" + "\n".join(lines)
    rd.write_bytes((txt.rstrip() + "\n").replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))


def check_eskd_report(rep_path, info, log):
    """Винты, ключи и метки чертежей ЕСКД против файла характеристик (тот же крепёж и та же ориентация)."""
    if not rep_path or not Path(rep_path).exists():
        log.warn("отчёт pkg_eskd не найден, винты и ключи чертежей ЕСКД со сводкой не сверены")
        return
    try:
        rep = json.loads(Path(rep_path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as ex:
        log.warn("отчёт pkg_eskd не прочитан (%s)" % ex)
        return
    rows = {r.get("key"): r for r in rep.get("items") or []}
    for d in info:
        r = rows.get(d["key"])
        if r is None:
            log.err("в отчёте pkg_eskd нет %s" % d["key"])
            continue
        m, b = d["mount"] or {}, d["board"] or {}
        if (r.get("fastener") or "screw") != (m.get("fastener") or "screw"):
            log.err("%s: крепёж на чертеже ЕСКД %s, в паспорте и наглядном %s" % (d["key"], r.get("fastener"),
                                                                                  m.get("fastener")))
        if r.get("stud_L") is not None or m.get("stud_L") is not None:
            if r.get("stud_L") is None or m.get("stud_L") is None or abs(float(r["stud_L"]) - float(m["stud_L"])) > 1e-6:
                log.err("%s: шпилька на чертеже ЕСКД %s мм, в паспорте и наглядном %s мм" % (
                    d["key"], r.get("stud_L"), m.get("stud_L")))
        if (r.get("screw") is None) != (m.get("screw_L") is None) or (
                r.get("screw") is not None and abs(float(r["screw"]) - float(m["screw_L"])) > 1e-6):
            log.err("%s: на чертеже ЕСКД винт М2,5×%s, в паспорте и наглядном М2,5×%s (решение 1)" % (
                d["key"], r.get("screw"), m.get("screw_L")))
        # ярусы втулок: (длина в сборе, заготовка) на чертеже против характеристик
        tiers_m = []
        for t in m.get("tiers") or []:
            sp = [[float(p), float(p)] for p in t.get("pieces") or []] if t.get("spacer") else []
            if t.get("spacer") and t.get("cut"):
                sp.append([float(t["cut"]["to"]), float(t["cut"]["blank"])])
            tiers_m.append(sp)
        tiers_r = [[[float(a_), float(b_)] for a_, b_ in t] for t in r.get("tiers") or []]
        if "tiers" in r and tiers_r != tiers_m:
            log.err("%s: ярусы втулок на чертеже ЕСКД %s, по файлу характеристик %s" % (d["key"], tiers_r, tiers_m))
        des_r = list(r.get("designations") or [])
        des_m = [bd["des"] for bd in d["boards"]]
        if des_r and des_r != des_m:
            log.err("%s: обозначения плат на чертеже ЕСКД %s, в наборе %s" % (d["key"], des_r, des_m))
        if "trim_to" in r and (r["trim_to"] is None) != (m.get("trim_to") is None) or \
                (r.get("trim_to") is not None and m.get("trim_to") is not None and
                 abs(float(r["trim_to"]) - float(m["trim_to"])) > 1e-6):
            log.err("%s: укорочение винта на чертеже ЕСКД %s, в паспорте и наглядном %s" % (
                d["key"], r.get("trim_to"), m.get("trim_to")))
        if "key_hole" in r and bool(r["key_hole"]) != bool((b.get("key") or {}).get("use")):
            log.err("%s: ключ на чертеже ЕСКД %s, по файлу характеристик %s" % (
                d["key"], "есть" if r["key_hole"] else "нет", "есть" if (b.get("key") or {}).get("use") else "нет"))
        sp = r["spacer"] if "spacer" in r else (r["stand"] is not None if "stand" in r else None)
        if sp is not None and bool(sp) != bool(m.get("spacer")):
            log.err("%s: втулки на чертеже ЕСКД %s, по файлу характеристик %s (решение 1)" % (
                d["key"], "есть" if sp else "нет", "есть" if m.get("spacer") else "нет"))
        if "mark" in r and (r["mark"] is None) != (b.get("mark") is None):
            log.err("%s: метка ориентации на чертеже ЕСКД %s, по файлу характеристик %s" % (
                d["key"], "нет" if r["mark"] is None else "есть", "нет" if b.get("mark") is None else "есть"))
        ok_dirs = {bd["gdir"] for bd in d["boards"]}
        refs = [r.get("gerber_dir")] + list(r.get("gerber_dirs") or [])
        for ref in refs:
            gd = re.split(r"[\\/]+", str(ref or "").strip("\\/"))[-1]
            if gd and gd not in ok_dirs:
                log.err("%s: чертёж ЕСКД ссылается на папку фотошаблонов %s, а у платы (плат) МП папки %s (решение 6)"
                        % (d["key"], ref, ", ".join(sorted(ok_dirs))))


# ============================================================================================ 4. проверки
def service_patterns(kit, english=False):
    """Служебные сведения (решение 4). В английском тексте макросов слово runs ищется только как часть пути."""
    tags = {str(kit.get("base_tag") or "b0")}
    for it in kit.get("items") or []:
        if it.get("tag"):
            tags.add(str(it["tag"]))
        for t in it.get("tol") or []:
            tags.add(str(t["tag"] if isinstance(t, dict) else t))
    pats = [("путь", re.compile(r"[A-Za-z]:[\\/]")),
            ("путь", re.compile(r"[\\/]WORK[\\/]", re.I)),
            ("слово runs", re.compile(r"(?<![\w])runs[\\/]", re.I) if english else
             re.compile(r"(?<![\w])runs(?![\w])", re.I)),
            ("kit", re.compile(r"(?<![\w])kit[\w.]*", re.I)),
            ("имя скрипта", re.compile(r"\.py\b|\b(?:pkg_\w+|ms_gerber|mslib|patchlib|msq|msopt\w*|make_ms_package)\b")),
            ("файл .json", re.compile(r"\.json\b", re.I)),
            ("поле описания набора", re.compile(r"\b(?:gerber_dir|base_tag|ref_freqs|cuts_dir|run_dir|cst_name|"
                                                r"probe_params)\b"))]
    for t in sorted(tags):
        pats.append(("тег %s" % t, re.compile(r"(?<![\w.])%s(?![\w])" % re.escape(t))))
    return pats


def dxf_texts(p):
    try:
        import ezdxf                                          # noqa: PLC0415
        doc = ezdxf.readfile(str(p))
        out = []
        for e in doc.modelspace().query("TEXT MTEXT"):
            out.append(e.dxf.text if e.dxftype() == "TEXT" else e.text)
        return out
    except Exception as ex:                                   # noqa: BLE001
        return ["<не прочитан: %s>" % ex]


def scan(name, text, pats, log, rus=True):
    bad = 0
    for what, rx in pats:
        m = rx.search(text)
        if m:
            a, b = max(0, m.start() - 40), min(len(text), m.end() + 40)
            log.err("решение 4: %s в %s: «%s»" % (what, name, text[a:b].replace("\n", " ").replace("\r", "")))
            bad += 1
    for ch, nm in (("\u2014", "длинное тире"), ("\u2013", "короткое тире (en dash)")):
        if ch in text:
            i = text.index(ch)
            log.err("%s в %s: «%s»" % (nm, name, text[max(0, i - 40):i + 40].replace("\n", " ")))
            bad += 1
    if "КСВН" in text:
        log.err("КСВН вместо K_стU в %s" % name)
        bad += 1
    if rus:
        for m in re.finditer(r"(?<![\w.,])\d+\.\d+(?![\w.])", text):
            ctx = text[max(0, m.start() - 12):m.end() + 6]
            if re.search(r"МГТУ\.|MGTU\.|\.\d{3}\b|CST|\.gko|\.drl|\.gtl|\.gbl", ctx):
                continue
            line0 = text.rfind("\n", 0, m.start()) + 1
            if not text[line0:m.start()].strip():               # номер раздела в начале строки: 3.1 МП-1 ...
                continue
            log.warn("десятичная точка в %s: «%s»" % (name, text[max(0, m.start() - 30):m.end() + 20].replace("\n", " ")))
            break
    return bad


def check_package(stage, kit, info, log, work, lab=False):
    log("")
    log("---- проверки пакета")
    top = sorted(p.name for p in stage.iterdir())
    extra = sorted(set(top) - set(TOP) - ({LAB_DIR} if lab else set()))
    miss = sorted(set(TOP) - set(top))
    if extra:
        log.err("лишнее в корне пакета: %s" % extra)
    if miss:
        log.err("нет в пакете: %s" % miss)
    def cst_inside(p):                                       # файлы внутри проектов CST (их журналы CST нужны)
        rel = p.relative_to(stage)
        return rel.parts[0] == "02_CST" and len(rel.parts) > 2
    junk = [str(p.relative_to(stage)) for p in stage.rglob("*")
            if p.name == "__pycache__" or p.suffix.lower() in (".pyc", ".py", ".lok")
            or (p.suffix.lower() == ".log" and not cst_inside(p))]
    if junk:
        log.err("служебные файлы в пакете: %s" % junk[:8])
    # ---- 01_Gerber_Rezonit
    g = stage / "01_Gerber_Rezonit"
    have = set()
    if g.is_dir():
        want = {bd["gdir"] for d in info for bd in d["boards"]}
        have = {p.name for p in g.iterdir() if p.is_dir()}
        if have != want:
            log.err("папки фотошаблонов %s, ожидались %s (по ключам МП и платам)" % (sorted(have), sorted(want)))
        if not (g / "ЗАКАЗ_README.txt").exists():
            log.err("нет 01_Gerber_Rezonit\\ЗАКАЗ_README.txt")
        for k in sorted(have):
            if not (g / k / "README.txt").exists():
                log.err("нет README.txt в 01_Gerber_Rezonit\\%s" % k)
    # ---- 02_CST
    c = stage / "02_CST"
    if c.is_dir():
        if not (c / "README.txt").exists():
            log.err("нет 02_CST\\README.txt")
        cst = sorted(c.glob("*.cst"))
        bas = sorted(c.glob("*.bas"))
        if len(cst) < len(info) or len(bas) < len(info):
            log.err("в 02_CST проектов %d и макросов %d при %d МП" % (len(cst), len(bas), len(info)))
        for p in cst:
            if not (c / p.stem).is_dir():
                log.err("02_CST: у %s нет папки проекта" % p.name)
            for rel in ("Result/output.txt", "Result/output.json"):   # журнал сообщений CST с путём и меткой расчёта
                f_ = c / p.stem / rel
                if f_.exists():
                    nbad_ = scan("02_CST\\%s\\%s" % (p.stem, rel.replace("/", "\\")),
                                 f_.read_text(encoding="utf-8", errors="replace"), service_patterns(kit, english=True),
                                 log, rus=False)
                    if not nbad_:
                        log.warn("02_CST: в копии %s остался %s (служебного не найдено)" % (p.stem, rel))
    # ---- 03_Чертежи
    dr = stage / "03_Чертежи"
    dxf_all = {}
    if dr.is_dir():
        rds = sorted(p.name for p in dr.glob("*.txt"))
        if rds != ["README.txt"]:
            log.err("в 03_Чертежи должен быть один README.txt, сейчас %s" % rds)
        for f in SIMPLE_FILES:
            if not (dr / f).exists():
                log.err("нет 03_Чертежи\\%s" % f)
        if not list(dr.glob("*СБ*.png")) or not [p for p in dr.glob("*.pdf") if p.name not in SIMPLE_FILES]:
            log.err("в 03_Чертежи нет листов ЕСКД (СБ, PDF)")
        for d in info:
            for bd in d["boards"]:                            # у МП из нескольких плат чертёж у каждой платы
                des = bd["des"]
                if not des or not list(dr.glob("*%s*.png" % des)) or not list(dr.glob("*%s*.dxf" % des)):
                    log.err("нет чертежа платы %s%s в 03_Чертежи (PNG и DXF)" % (
                        des or "(без обозначения)", (" (%s, %s)" % (d["key"], bd["name"])) if bd["name"] else ""))
        nsimple = len(list(dr.glob("Наглядный_лист*.png")))
        if not 2 <= nsimple <= 4:
            log.err("в 03_Чертежи %d листов наглядного чертежа, ожидалось от 2 до 4" % nsimple)
        for p in sorted(dr.glob("*.json")):
            log.err("служебный JSON в 03_Чертежи: %s" % p.name)
        for p in sorted(dr.glob("*.dxf")):
            dxf_all[p.name] = dxf_texts(p)
    # ---- 04_Характеристики
    h = stage / "04_Характеристики"
    if h.is_dir():
        pngs = sorted(p.name for p in h.glob("*.png"))
        if not pngs:
            log.err("04_Характеристики пустая")
        chars = work / "характеристики.json"
        try:
            import pkg_mpdata as D                            # noqa: PLC0415
            want = [fn for fn, _ in D.plot_files(json.loads(chars.read_text(encoding="utf-8")))]
            lack = [fn for fn in want if fn not in pngs]
            if lack:
                log.err("в 04_Характеристики нет %s" % lack)
        except Exception as ex:                               # noqa: BLE001
            log.warn("список графиков pkg_mpdata.plot_files не получен (%s), проверено только наличие PNG" % ex)
        others = sorted(p.name for p in h.iterdir() if p.suffix.lower() != ".png")
        if others:
            log.err("в 04_Характеристики не только PNG: %s" % others)
    pas = stage / "ПАСПОРТ.txt"
    if pas.exists() and pas.stat().st_size < 200:
        log.err("ПАСПОРТ.txt почти пустой")
    # ---- решение 6: ссылки на папки фотошаблонов
    texts = {}
    for p in sorted(stage.rglob("*.txt")):
        rel = p.relative_to(stage)
        if rel.parts[0] == "02_CST" and len(rel.parts) > 2:
            continue                                         # файлы внутри проектов CST пишет сам CST
        texts[str(rel)] = p.read_text(encoding="utf-8", errors="replace")
    for name, tl in dxf_all.items():
        texts["03_Чертежи\\" + name] = "\n".join(tl)
    for name, t in texts.items():
        flat = re.sub(r"\s+", " ", t)
        for m in re.finditer(r"01_Gerber_Rezonit[\\/]+([^\s\\/,;:)«»\"]+)", flat):
            ref = m.group(1).rstrip(".")
            if ref not in have and not any(h_.startswith(ref) for h_ in have):
                log.err("решение 6: %s ссылается на несуществующую папку 01_Gerber_Rezonit\\%s" % (name, ref))
    for d in info:
        for bd in d["boards"]:
            k = bd["gdir"]
            refd = [n for n, tl in dxf_all.items()
                    if re.search(r"01_Gerber_Rezonit[\\/]%s(?![\w-])" % re.escape(k), re.sub(r"\s+", "", "".join(tl)))]
            if dxf_all and not refd:
                log.err("решение 6: ни один чертёж ЕСКД не ссылается на папку 01_Gerber_Rezonit\\%s" % k)
            else:
                log("  на папку 01_Gerber_Rezonit\\%s ссылаются: %s" % (k, ", ".join(refd) or "чертежей DXF нет"))
    # ---- решение 4: служебные сведения
    pats = service_patterns(kit)
    nbad = 0
    for name, t in texts.items():
        nbad += scan(name, t, pats, log, rus=not name.lower().endswith(".dxf"))
    pats_en = service_patterns(kit, english=True)
    bas = sorted((stage / "02_CST").glob("*.bas")) if (stage / "02_CST").is_dir() else []
    for p in bas:
        nbad += scan("02_CST\\" + p.name, p.read_text(encoding="ascii", errors="replace"), pats_en, log, rus=False)
    gbr = sorted(p for p in (stage / "01_Gerber_Rezonit").rglob("*")
                 if p.suffix.lower() in (".gko", ".gtl", ".gbl", ".drl")) if (stage / "01_Gerber_Rezonit").is_dir() else []
    pats_g = pats_en + [("внутреннее имя проекта", re.compile(r"patch24|RHCP", re.I))]
    for p in gbr:                                            # комментарии файлов фотошаблонов и сверловки
        nbad += scan(str(p.relative_to(stage)), p.read_text(encoding="ascii", errors="replace"), pats_g, log, rus=False)
    for p in sorted(stage.rglob("*")):                       # имена файлов и папок вне проектов CST
        rel = p.relative_to(stage)
        if rel.parts[0] == "02_CST" and len(rel.parts) > 2:
            continue
        for what, rx in pats:
            if rx.search(p.name) and p.suffix.lower() != ".py":
                log.err("решение 4: %s в имени %s" % (what, rel))
                nbad += 1
    log("  проверено текстов %d, макросов %d, листов DXF %d, файлов Gerber и сверловки %d; найдено служебного, тире и "
        "КСВН: %d" % (len([n for n in texts if not n.endswith(".dxf")]), len(bas), len(dxf_all), len(gbr), nbad))


# ============================================================================================ 5. методичка
def build_lab(kpath, stage, chars, work, log):
    """Методические указания (pkg_lab.py) в <пакет>\\05_Лабораторная_работа, рисунки и журнал в служебной папке.
    Возвращает пустую строку или причину сбоя. При сбое недописанная папка убирается из пакета (в служебную папку),
    остальной пакет не трогается. Код 1 у pkg_lab.py это замечания (страницы, образец), они идут предупреждением."""
    ldir = stage / LAB_DIR
    lwork = work / "lab_work"
    llog = work / "журнал_pkg_lab.log"
    reason = ""
    try:
        if not GEN["lab"].exists():
            reason = "нет скрипта %s" % GEN["lab"].name
        else:
            ldir.mkdir(parents=True, exist_ok=True)
            cmd = [PY, "-B", GEN["lab"], kpath, ldir, "--chars", chars, "--log", llog, "--work", lwork]
            rc, out = run(cmd, log, "%s (pkg_lab.py)" % LAB_DIR, timeout=LAB_TIMEOUT)
            docx = sorted(ldir.glob("*.docx"))
            pdf = sorted(ldir.glob("*.pdf"))
            if rc not in (0, 1):
                tail = [ln.strip() for ln in out.splitlines() if ln.strip()]
                reason = "pkg_lab.py завершился с кодом %s%s" % (rc, (" (%s)" % tail[-1][:200]) if tail else "")
            elif not docx or not pdf:
                reason = "pkg_lab.py не написал %s" % " и ".join(
                    n for n, v in (("DOCX", docx), ("PDF", pdf)) if not v)
            elif rc == 1:
                log.warn("методические указания собраны с замечаниями (код 1 pkg_lab.py), см. %s" % llog)
            if not reason:
                junk = [p.name for p in ldir.iterdir() if p.suffix.lower() not in (".docx", ".pdf")]
                if junk:
                    reason = "в папке методических указаний лишние файлы: %s" % ", ".join(junk[:6])
    except Exception as ex:                                   # noqa: BLE001
        reason = "%s: %s" % (type(ex).__name__, ex)
    if reason:
        log("ОШИБКА МЕТОДИЧКИ: %s. Журнал генератора %s. Остальной пакет собирается дальше." % (reason, llog))
        if ldir.exists():                                     # недописанное из пакета убрать
            bad = work / "lab_failed"
            try:
                if bad.exists():
                    rmtree(bad)
                shutil.move(str(ldir), str(bad))
                log("  недописанная папка %s перенесена в %s" % (LAB_DIR, bad))
            except OSError:
                rmtree(ldir)
    else:
        log("  методические указания: %s" % ", ".join(p.name for p in sorted(ldir.iterdir())))
        pas = stage / "ПАСПОРТ.txt"                           # строка о папке методички в перечне файлов паспорта
        try:
            raw = pas.read_bytes().decode("utf-8")
            nl = "\r\n" if "\r\n" in raw else "\n"
            key = "  ПАСПОРТ.txt"
            i = raw.rfind(nl + key)
            add = nl + "  %s" % LAB_DIR + nl + " " * 24 + "методические указания к лабораторной работе (DOCX и PDF)"
            # строки ещё нет в перечне файлов (имя папки в тексте опытов строкой перечня не считается)
            if i >= 0 and add not in raw:
                pas.write_bytes((raw[:i] + add + raw[i:]).encode("utf-8"))
        except OSError as ex:
            log.warn("строка о методических указаниях не добавлена в ПАСПОРТ.txt (%s)" % ex)
    return reason


# ============================================================================================ главная
def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:                                         # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description="Сборщик пакета набора метаповерхностей")
    ap.add_argument("kit")
    ap.add_argument("out", help="папка пакета")
    ap.add_argument("--log", help="служебный журнал (вне пакета)")
    ap.add_argument("--force", action="store_true", help="заменить существующую папку пакета этого сборщика")
    ap.add_argument("--lab", action="store_true",
                    help="после остальных шагов собрать методические указания (pkg_lab.py) в 05_Лабораторная_работа")
    a = ap.parse_args(argv)
    kit_path = Path(a.kit).resolve()
    out = Path(a.out).resolve()
    stage = out.parent / (out.name + ".part")
    if a.log:
        logp = Path(a.log).resolve()
        work = logp.parent / (logp.stem + "_служебное")
    else:
        work = Path(tempfile.mkdtemp(prefix="ms_pkg_"))
        logp = work / "сборка.log"
    for p, nm in ((logp, "журнал"), (work, "служебная папка")):
        if p == out or out in p.parents or p == stage or stage in p.parents:
            print("ОШИБКА: %s %s внутри пакета" % (nm, p))
            return 2
    work.mkdir(parents=True, exist_ok=True)
    for old in list(work.glob("журнал_*.log")) + [work / "генераторы.log"]:
        if old.exists():
            old.unlink()
    log = Log(logp)
    t0 = time.time()
    log("Сборка пакета набора МП, %s" % datetime.datetime.now().strftime("%d.%m.%Y %H:%M"))
    log("  набор %s" % kit_path)
    log("  пакет %s" % out)
    log("  журнал %s, служебная папка %s" % (logp, work))
    try:
        kit = json.loads(kit_path.read_text(encoding="utf-8"))
    except Exception as ex:                                   # noqa: BLE001
        log.err("набор не прочитан: %s" % ex)
        log.close()
        return 2
    # ---- 1-2. нормализованный набор и проверки до сборки
    log("")
    log("---- проверка набора (решение 5)")
    info = check_kit(kit, log)
    probe = [str(it.get("key")) for it in kit.get("items") or [] if str(it.get("probe_params") or "").strip()]
    if probe:
        log.warn("в наборе пробные МП (%s, параметры платы не как в расчёте): пакет только для проверки "
                 "генераторов, не выпускать" % ", ".join(probe))
    kn = normalize(kit) if kit.get("items") else kit
    kpath = work / "kit_norm.json"
    kpath.write_text(json.dumps(kn, ensure_ascii=False, indent=1), encoding="utf-8")
    chars = work / "характеристики.json"
    if chars.exists():
        chars.unlink()
    ch = {}
    if info:
        rc, out_mp = run([PY, "-B", GEN["mpdata"], kpath, chars, "--log", work / "журнал_pkg_mpdata.log"], log,
                         "характеристики и проверка набора (pkg_mpdata.py)")
        for ln in out_mp.splitlines():
            if ln.startswith("ОШИБКА"):
                log.err("pkg_mpdata: " + ln.split(" ", 2)[-1] if ln.startswith("ОШИБКА СБОРКИ") else "pkg_mpdata: " + ln)
        if rc != 0 or not chars.exists():
            log.err("pkg_mpdata.py не записал файл характеристик (код %s)" % rc)
        else:
            ch = json.loads(chars.read_text(encoding="utf-8"))
            attach_chars(info, ch, log)
    chars_fp = (ch.get("service") or {}).get("fingerprint")
    if out.exists() and any(out.iterdir()):
        names = {p.name for p in out.iterdir()}
        if not a.force:
            log.err("папка пакета %s уже есть и не пустая (ключ --force заменит её)" % out)
        elif not names <= set(TOP) | {LAB_DIR}:
            log.err("папка %s не похожа на пакет этого сборщика (%s), не заменяю" % (
                out, sorted(names - set(TOP) - {LAB_DIR})))
    if log.errors:
        log("")
        log("ПАКЕТ НЕ СОБРАН: ошибок %d, предупреждений %d. Журнал %s" % (len(log.errors), len(log.warnings), logp))
        log.close()
        return 2
    if stage.exists():
        rmtree(stage)
    stage.mkdir(parents=True)

    def opts(script):
        o = []
        if supports(script, "--chars"):
            o += ["--chars", chars]
        if supports(script, "--log"):                       # свой журнал у каждого (иные его перезаписывают)
            o += ["--log", work / ("журнал_%s.log" % Path(script).stem)]
        return o
    # ---- 3. части пакета
    build_gerber(kn, info, stage, work, log)
    rc, _ = run([PY, "-B", GEN["cst"], kpath, stage / "02_CST", "--report", work / "pkg_cst_report.json"], log,
                "02_CST (pkg_cst.py)")
    if rc != 0:
        log.err("pkg_cst.py завершился с кодом %s" % rc)
    ddir = stage / "03_Чертежи"
    eskd_rep = work / "eskd_report.json"
    if eskd_rep.exists():
        eskd_rep.unlink()
    cmd = [PY, "-B", GEN["eskd"], kpath, ddir] + opts(GEN["eskd"])
    if supports(GEN["eskd"], "--report"):
        cmd += ["--report", eskd_rep]
    if supports(GEN["eskd"], "--final"):
        cmd += ["--final"]
    rc, _ = run(cmd, log, "03_Чертежи, ЕСКД (pkg_eskd.py)")
    if rc != 0:
        log.err("pkg_eskd.py завершился с кодом %s" % rc)
    rc, _ = run([PY, "-B", GEN["simple"], kpath, ddir] + opts(GEN["simple"]), log, "03_Чертежи, наглядный (pkg_simple.py)")
    if rc != 0:
        log.err("pkg_simple.py завершился с кодом %s" % rc)
    if ddir.is_dir():
        merge_readme(ddir, work, log)
    check_eskd_report(eskd_rep, info, log)
    rc, _ = run([PY, "-B", GEN["plots"], kpath, stage / "04_Характеристики"] + opts(GEN["plots"]), log,
                "04_Характеристики (pkg_plots.py)")
    if rc != 0:
        log.err("pkg_plots.py завершился с кодом %s" % rc)
    rc, _ = run([PY, "-B", GEN["passport"], kpath, stage / "ПАСПОРТ.txt"] + opts(GEN["passport"]), log,
                "ПАСПОРТ.txt (pkg_passport.py)")
    if rc != 0:
        log.err("pkg_passport.py завершился с кодом %s" % rc)
    # ---- 3а. методические указания (ключ --lab): после остальных шагов, сбой не отменяет остальной пакет
    lab_fail = ""
    if a.lab:
        lab_fail = build_lab(kpath, stage, chars, work, log)
    # ---- 4. проверки
    try:
        fp_end = (json.loads(chars.read_text(encoding="utf-8")).get("service") or {}).get("fingerprint")
    except (OSError, ValueError):
        fp_end = None
    if chars_fp and fp_end != chars_fp:
        log.err("файл характеристик пересчитан во время сборки (менялись скрипты или расчёты), числа в документах "
                "могут расходиться: собрать пакет заново")
    check_package(stage, kn, info, log, work, lab=bool(a.lab and not lab_fail))
    mb = sum(p.stat().st_size for p in stage.rglob("*") if p.is_file()) / 2 ** 20
    log("")
    if log.errors:
        log("ПАКЕТ НЕ ГОТОВ: ошибок %d, предупреждений %d. Собранное лежит в %s, журнал %s" % (
            len(log.errors), len(log.warnings), stage, logp))
        if lab_fail:
            log("ОШИБКА МЕТОДИЧКИ: %s" % lab_fail)
        log.close()
        return 2
    try:
        if out.exists():
            rmtree(out)
        os.replace(stage, out)
    except OSError as ex:
        log.err("пакет собран и проверен, но не переименован из %s в %s (%s): закрыть файлы пакета и собрать заново" % (
            stage.name, out.name, ex))
        log.close()
        return 2
    if lab_fail:
        log("ПАКЕТ ГОТОВ БЕЗ МЕТОДИЧЕСКИХ УКАЗАНИЙ: %s, %.1f МБ, %.0f с. Предупреждений %d, журнал %s" % (
            out, mb, time.time() - t0, len(log.warnings), logp))
        log("ОШИБКА МЕТОДИЧКИ: %s. Остальной пакет собран и проверен, папки %s в нём нет. Код выхода 3." % (
            lab_fail, LAB_DIR))
        log.close()
        return 3
    log("ПАКЕТ ГОТОВ: %s, %.1f МБ, %.0f с. Предупреждений %d, журнал %s" % (out, mb, time.time() - t0,
                                                                           len(log.warnings), logp))
    log.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
