# -*- coding: utf-8 -*-
r"""Сборщик производственного пакета антенны B8 + B3 на грани металлического ящика (семейство cube_ant).

    set PYTHONIOENCODING=utf-8
    "C:\Program Files\CST Studio Suite 2026\Python\python.exe" -B make_package_cube.py <тег> <папка пакета> [ключи]

Вызывает четыре генератора по очереди, каждый пишет только свою часть пакета:
    gen_pcb.py  01_Gerber          фотошаблоны и сверловка трёх плат, README, проверка DRC
    gen_cst.py  02_CST             проект CST с результатами и макрос для CST 2024 (проверка макроса в своём CST
                                   без расчёта, итог кэшируется, CST запускается только если макрос изменился)
    gen_drw.py  03_Чертежи         комплект ЕСКД (PDF, PNG, DXF), DXF 1:1, наглядный комплект
    gen_doc.py  04_Характеристики  графики и ПАСПОРТ.txt (последним: паспорт перечисляет готовые папки)
затем сверяет пакет целиком и дописывает итог сверки в раздел «Что проверено при оформлении» паспорта (разделы
паспорта ищутся по названию, номера не важны):
    состав папок и файлов;
    обозначения: строка семейства в ПРАВИЛА_КД.md, таблица состава сборочного чертежа, основные надписи всех листов,
        паспорт, README всех папок, наглядный комплект, заголовок макроса;
    размеры: отверстия плат (файлы сверловки, таблицы отверстий чертежей, DXF 1:1, модель), медь (фотошаблоны против
        DXF 1:1 растром до 0,005 мм, диаметры на листах против модели), контуры, высоты, длины штырей, втулки,
        прокладка, кабель, наглядные листы, README;
    числа паспорта против metrics.json, s11.npz и ff.npz расчёта, против надписей графиков того же прогона gen_doc
        и против таблицы наглядного листа 2;
    тексты: без тегов расчётов, без длинного тире, «КСВН» только один раз в паспорте, десятичная запятая;
    оформление: на листах ЕСКД только русские термины, кольцевой зазор с допуском GAP_TOL и окно справочным,
        графа «Материал» плат в одной форме, материал втулок по SL_MAT, разделы паспорта «Подгонка» (по
        подстроечным элементам в params), входной контроль колец микроскопом, оснастка с размерами, отступления от
        ТЕХНОЛОГИЧНОСТЬ.md и вопрос о креплении к ящику;
    реальный стек под нижней платой (params.film, pkg\set_film.py: в модели плата и прокладка одним слоем): описание
        сходится с моделью, плата t_board в заказе, README плат, на чертеже и в составе, прокладка t на СБ (поз. 10),
        в составе, на своём чертеже и в наглядном комплекте, в ТТ СБ прилегание без воздушной прослойки, макрос и
        README 02_CST со слоем модели (без useFilm), паспорт с реальным стеком и требованием без воздуха; без film
        замечание, если под нижней платой в модели нет зазора; у плат с кольцевыми зазорами запрет маски и лака над
        ними, фольга 18 мкм в заказе и на чертежах, медь модели в паспорте как в params;
    плата шляпы под подрезку (исполнение <обозначение платы шляпы>-01, если есть её расчёт, pkg\trimdata.py):
        файлы папки 01_Gerber\P2_HAT_под_подрезку с отличимыми именами и обозначением в заголовке, строка в заказе и
        первая строка README с обозначением исполнения, контур, отверстия и круги меди против её расчёта, таблица
        отверстий README, файлы контура и сверловки как у основной платы шляпы (кроме заголовка), медь отличается только
        у колец, итог проверки по правилам; раздел «Подгонка» паспорта против расчётов до и после подрезки, доля
        годных в сводке, в разделе допусков п. 3 (ищется по названию) и в разделе «Подгонка» против json
        суперпозиции (своим разбором json), прямой вывод;
    ДН: 2θ₀,₅р паспорта пересчитана по ff.npz от максимума среднего по азимуту; запрет маски и лака и проверка
        прилегания щупом в ТТ сборочного чертежа и на наглядном листе 1; нет устаревших фраз («этап устойчивости»,
        «подстроечных элементов нет» при плате под подрезку, расчёт с кабелем, которого нет);
    исполнение на покупных стойках (в params сводка _fs, pkg\stands.py): обозначения по строке исполнения в
        ПРАВИЛА_КД.md, отверстия ⌀3,2 под винты стоек в сверловке, таблицах отверстий, DXF 1:1 и README против модели,
        окна в меди шляпы под винты в изделии больше модельных ровно на отступ CLR_NPTH, стойки, винты и кабель в
        «Прочих изделиях» таблицы состава без обозначений (длины, размер под ключ, число, длина винта), листов втулок
        и калибров нет, штыри из проволоки (диаметр справочный, материал по ГОСТ 1066-90), высота до верха головок,
        полиамид в макросе (имя, ε, tgδ, число тел) и в паспорте, порядок сборки со стойками.

Ключи
    --only=pcb,cst,drw,cap,doc запустить только эти генераторы, остальные части пакета остаются как есть
    --check-only             без генераторов, только сверка готового пакета
    --cst-recheck            gen_cst с ключом --recheck (проверка макроса в CST заново)
    --keep-going             не останавливаться, если генератор завершился с ошибкой
    --yield=<путь>           json доли годных (суперпозиция одиночных отклонений); без ключа путь из
                             pkg\trim_sources.json по тегу (gen_pcb и gen_doc получают тот же ключ)

Все размеры и числа генераторы берут только из runs\<тег>\ (metrics.json с params, s11.npz, ff.npz). Повторный
прогон на другом теге того же строения даёт полный комплект без ручных правок.
Расчёт частотным решателем (тег сделан pkg\fd2runs.py, в metrics.json "solver": "FD"): сборщик сам передаёт gen_cst
ключ --solver fd (в 02_CST проект с результатами FD и макрос с настройками FD). Если ДН в расчёте нет (нет ff.npz,
в metrics.json "ff_missing"), пакет собирается без рисунков ДН и КУ, сверка чисел ДН пропускается с замечанием.
Журналы генераторов и подробный отчёт сверки Сверка_пакета.txt (с путями и тегом) лежат вне пакета:
pkg\_check\<тег>\make\ для папки pkg\<тег>, для другой папки pkg\_check\<тег>\make_<хэш папки>\.
Код выхода: 0 всё собрано и расхождений нет; 1 есть расхождения сверки; 2 ошибка генератора или вызова.
Окончательное место пакета (Desktop\Антенны в продакшн\...) сборщик не трогает, пакет туда копируется после выбора
финалиста.
"""
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:                                          # noqa: BLE001
    pass

HERE = Path(__file__).resolve().parent                     # C:\WORK\cube_ant\pkg
ROOT = HERE.parent                                         # C:\WORK\cube_ant
RUNS = ROOT / "runs"
RULES = Path(r"C:\WORK\gostlib\ПРАВИЛА_КД.md")
CHECK_ROOT = HERE / "_check"
SYS_PY = Path.home() / "AppData" / "Local" / "Programs" / "Python" / "Python312" / "python.exe"
GENS = (("pcb", "gen_pcb.py", "01_Gerber"),
        ("cst", "gen_cst.py", "02_CST"),
        ("drw", "gen_drw.py", "03_Чертежи"),
        ("cap", "gen_cap.py", "05_Колпак_и_установка (только исполнение под колпаком)"),
        ("doc", "gen_doc.py", "04_Характеристики и ПАСПОРТ.txt"))
TOP = ("01_Gerber", "02_CST", "03_Чертежи", "04_Характеристики", "ПАСПОРТ.txt")
D5 = "05_Колпак_и_установка"      # исполнение под колпаком (stands.exe = cap): колпак, юбка, воротник и МЧ, gen_cap.py
MOUNT_KEYS = ("cap", "skirt", "collar")
BOARDS = (("P1_GND", "bot"), ("P2_HAT", "hat"), ("P3_DISK", "disk"))
BANDS = (("B8", 0.880, 0.960), ("B3", 1.710, 1.880))
FFREQ = (0.88, 0.92, 0.96, 1.71, 1.795, 1.88)
KLIM = 1.5
MARK = "Сверка пакета сборщиком"
CODE_RE = re.compile(r"МГТУ\.\d{6}\.\d{3}(?:СБ)?")
UNITS = r"(?:мм|мкм|МГц|ГГц|дБи|дБ|%|Ом|°|пФ|нГн|кг|г/см)"

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
import set_film as SF                                      # noqa: E402  реальный стек под нижней платой (params.film)
import stands as ST                                        # noqa: E402  исполнение на покупных стойках (params._fs)


# ============================================================================================ числа и текст
def num(s):
    return float(str(s).strip().replace(",", ".").replace("−", "-"))


def fm(x, nd=3):
    """Как на чертежах: десятичная запятая, без хвостовых нулей."""
    s = ("%.*f" % (nd, float(x))).rstrip("0").rstrip(".")
    return ("0" if s in ("-0", "", "-") else s).replace(".", ",")


def nf(v, n=2):
    s = "%.*f" % (n, v)
    if float(s) == 0:
        s = s.lstrip("-")
    return s.replace(".", ",")


def low(s):
    return re.sub(r"\s+", " ", str(s).lower().replace("ё", "е")).strip()


def plural(n, one, few, many):
    n = abs(int(n))
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def flat(s):
    return re.sub(r"\s+", " ", s)


def pas_section(pas, title):
    """Текст раздела паспорта по заголовку без номера («ФАЙЛЫ ПАКЕТА»), до следующего раздела; '' если нет.
    Номера разделов не важны: их меняет появление новых разделов."""
    m = re.search(r"(?m)^\d+\. %s" % re.escape(title), pas)
    if not m:
        return ""
    nxt = re.search(r"(?m)^\d+\. [А-ЯЁ]", pas[m.end():])
    return pas[m.end(): m.end() + nxt.start()] if nxt else pas[m.end():]


def pas_before(pas, title):
    """Паспорт до раздела с этим заголовком (весь, если раздела нет)."""
    return re.split(r"(?m)^\d+\. %s" % re.escape(title), pas)[0]


def rng_vals(s):
    """«2,5...2,8», «2,5-2,8», «от -1,4 до -1,3», «97» -> (lo, hi)."""
    s = s.strip().strip("()").replace("%", "").strip()
    m = re.fullmatch(r"от (-?[\d,]+) до (-?[\d,]+)", s)
    if m:
        return num(m.group(1)), num(m.group(2))
    m = re.fullmatch(r"(-?[\d,]+)\s*(?:\.\.\.|-)\s*(-?[\d,]+)", s)
    if m:
        return num(m.group(1)), num(m.group(2))
    m = re.fullmatch(r"-?[\d,]+", s)
    if m:
        return num(s), num(s)
    return None


def stems(name):
    """Основы слов наименования для поиска в тексте («Плата нижняя» -> плат, нижн)."""
    out = []
    for w in re.findall(r"[а-яё]+", low(name)):
        if len(w) >= 4:
            out.append(w[:3] if len(w) == 4 else w[:max(4, len(w) - 2)])   # «юбка» -> юбк (юбкой)
    return out


# ============================================================================================ отчёт сверки
class Sverka:
    def __init__(self):
        self.rows = []                                     # (группа, True/False/None, текст)
        self.count = {}

    def add(self, grp, ok, text):
        self.rows.append((grp, ok, text))
        if ok is not None:
            c = self.count.setdefault(grp, [0, 0])
            c[0 if ok else 1] += 1
        return ok

    def ok(self, grp, text):
        return self.add(grp, True, text)

    def bad(self, grp, text):
        return self.add(grp, False, text)

    def warn(self, grp, text):
        return self.add(grp, None, text)

    def eq(self, grp, what, got, exp):
        """Равенство строк (числа уже отформатированы как в документе)."""
        if str(got) == str(exp):
            return self.ok(grp, "%s: %s" % (what, got))
        return self.bad(grp, "%s: %s, ожидалось %s" % (what, got, exp))

    def close(self, grp, what, got, exp, tol):
        if got is None or exp is None:
            return self.bad(grp, "%s: нет значения (%s / %s)" % (what, got, exp))
        if abs(float(got) - float(exp)) <= tol:
            return self.ok(grp, "%s: %s" % (what, got))
        return self.bad(grp, "%s: %s, ожидалось %s" % (what, got, exp))

    def n_bad(self, grp=None):
        return sum(1 for g, ok, _ in self.rows if ok is False and (grp is None or g == grp))

    def n_ok(self, grp=None):
        return sum(1 for g, ok, _ in self.rows if ok is True and (grp is None or g == grp))


# ============================================================================================ источники
def rules_codes(asm=None):
    """{обозначение: наименование} из строки cube_ant таблицы ПРАВИЛА_КД.md. Если в строке несколько исполнений
    (абзацы «Исполнение ...»), только исполнение, в котором есть антенна asm (её обозначение по params исполнения,
    stands.des_table); строка старого вида без исполнений целиком."""
    if asm and ST.rules_segments(RULES) and len(ST.rules_segments(RULES)) > 1:
        return {"МГТУ." + c: n.strip() for n, c in ST.rules_pairs(asm, RULES)}
    try:
        txt = RULES.read_text(encoding="utf-8")
    except Exception:                                      # noqa: BLE001
        return {}
    row = next((ln for ln in txt.splitlines() if ln.lstrip().startswith("|") and "cube_ant" in ln), None)
    if not row:
        return {}
    return {"МГТУ." + c: n.strip() for n, c in re.findall(r"([А-Яа-яЁё][А-Яа-яЁё \-]*?)\s+(\d{6}\.\d{3})", row)}


def dxf_texts(p):
    import ezdxf
    doc = ezdxf.readfile(str(p))
    return [dict(x=float(e.dxf.insert[0]), y=float(e.dxf.insert[1]), r=float(e.dxf.rotation), h=float(e.dxf.height),
                 t=str(e.dxf.text).strip()) for e in doc.modelspace().query("TEXT")]


def sheet_info(texts):
    """Формат, обозначение, наименование (графа 1), материал (графа 3), номер листа и число листов."""
    fmt = "А3" if any(t["t"] == "Формат А3" for t in texts) else "А4" if any(t["t"] == "Формат А4" for t in texts) else "?"
    W = 420.0 if fmt == "А3" else 210.0
    codes = [t["t"] for t in texts if CODE_RE.fullmatch(t["t"]) and t["h"] >= 4.9]
    code = max(set(codes), key=codes.count) if codes else None
    x0 = W - 5 - 185
    cell = [t for t in texts if abs(t["r"]) < 1 and t["t"] and x0 + 60 < t["x"] < x0 + 140]
    name = " ".join(t["t"] for t in sorted([t for t in cell if 20 < t["y"] < 40], key=lambda t: -t["y"]))
    mat = " ".join(t["t"] for t in cell if 8 < t["y"] < 17)
    n = total = None
    for t in texts:
        m = re.fullmatch(r"Лист (\d+)", t["t"])
        if m:
            n = int(m.group(1))
        m = re.fullmatch(r"Листов (\d+)", t["t"])
        if m:
            total = int(m.group(1))
    if n is None:                                          # форма 2а: номер отдельным числом в углу
        c = [t for t in texts if re.fullmatch(r"\d+", t["t"]) and t["y"] < 14 and t["x"] > W - 20]
        n = int(c[0]["t"]) if c else None
    return dict(fmt=fmt, code=code, name=name, mat=mat, n=n, total=total, codes=set(codes))


def sb_table(texts):
    """Таблица состава (лист 2 СБ): [dict(pos, code, name, qty, note)] по строкам сверху вниз."""
    hdr = {t["t"]: t for t in texts if t["t"] in ("Поз.", "Обозначение", "Наименование", "Кол.", "Примечание")}
    if len(hdr) < 5:
        return None
    y0 = hdr["Поз."]["y"]
    cols = sorted((t["x"], k) for k, t in hdr.items())
    rows = {}
    for t in texts:
        if t["y"] >= y0 - 0.5 or abs(t["r"]) > 1:
            continue
        x, k = min(cols, key=lambda c: abs(c[0] - t["x"]))
        if abs(x - t["x"]) > 1.0:
            continue
        rows.setdefault(round(t["y"], 1), {})[k] = t["t"]
    out = []
    for y in sorted(rows, reverse=True):
        r = rows[y]
        out.append(dict(pos=r.get("Поз.", ""), code=r.get("Обозначение", ""), name=r.get("Наименование", ""),
                        qty=r.get("Кол.", ""), note=r.get("Примечание", "")))
    return out


def hole_table(texts):
    hdr = {t["t"]: t for t in texts if t["t"] in ("№ отв.", "⌀ отв., мм", "X, мм", "Y, мм")}
    if len(hdr) < 4:
        return None
    y0 = hdr["№ отв."]["y"]
    cols = {k: t["x"] for k, t in hdr.items()}
    rows = {}
    for t in texts:
        if t["y"] >= y0 - 0.5:
            continue
        for k, x in cols.items():
            if abs(t["x"] - x) < 0.6:
                rows.setdefault(round(t["y"], 1), {})[k] = t["t"]
    out = []
    for y in sorted(rows, reverse=True):
        r = rows[y]
        if len(r) == 4 and all(re.fullmatch(r"-?\d+(,\d+)?", v) for v in r.values()):
            out.append(dict(n=int(r["№ отв."]), d=num(r["⌀ отв., мм"]), x=num(r["X, мм"]), y=num(r["Y, мм"])))
        elif out:
            break
    return out


def dxf_board11(p):
    import ezdxf
    doc = ezdxf.readfile(str(p))
    D = dict(outline=[], copper=[], cut=[], npth=[])
    lay = {"OUTLINE": "outline", "COPPER": "copper", "COPPER_CUT": "cut", "NPTH": "npth"}
    for e in doc.modelspace():
        k = lay.get(e.dxf.layer)
        if not k:
            continue
        if e.dxftype() == "CIRCLE":
            D[k].append(("c", float(e.dxf.center[0]), float(e.dxf.center[1]), float(e.dxf.radius)))
        elif e.dxftype() == "LWPOLYLINE":
            D[k].append(("p", [(float(q[0]), float(q[1])) for q in e.get_points()]))
    return D


def parse_excellon(p):
    txt = Path(p).read_text(encoding="ascii", errors="replace")
    unit = 25.4 if re.search(r"^INCH", txt, re.M) else 1.0
    tools, cur, out = {}, None, []
    for ln in txt.splitlines():
        ln = ln.strip()
        m = re.fullmatch(r"T(\d+)C([0-9.]+)", ln)
        if m:
            tools[int(m.group(1))] = float(m.group(2)) * unit
            continue
        m = re.fullmatch(r"T(\d+)", ln)
        if m:
            cur = int(m.group(1))
            continue
        m = re.fullmatch(r"X([+-]?[0-9.]+)Y([+-]?[0-9.]+)", ln)
        if m and cur in tools:
            out.append((float(m.group(1)) * unit, float(m.group(2)) * unit, tools[cur]))
    return out


def pdf_dump(paths, work):
    """Тексты и размеры страниц PDF через PyMuPDF системного Python (у Python CST его нет). None, если нельзя."""
    if not SYS_PY.exists():
        return None
    scr = work / "_pdf_dump.py"
    scr.write_text(
        "import sys, json, warnings\nwarnings.simplefilter('ignore')\ntry:\n    import pymupdf as fitz\n"
        "except ImportError:\n    import fitz\nsys.stdout.reconfigure(encoding='utf-8')\nout = []\n"
        "for p in sys.argv[1:]:\n    d = fitz.open(p)\n    pages = []\n    for pg in d:\n        spans = []\n"
        "        for b in pg.get_text('dict')['blocks']:\n            for l in b.get('lines', []):\n"
        "                for s in l.get('spans', []):\n                    if s['text'].strip():\n"
        "                        spans.append([s['bbox'][0], s['bbox'][1], s['bbox'][2], s['bbox'][3], s['text']])\n"
        "        pages.append(dict(w=pg.rect.width, h=pg.rect.height, text=pg.get_text(), spans=spans))\n"
        "    out.append(dict(path=p, pages=pages))\nprint(json.dumps(out, ensure_ascii=False))\n", encoding="utf-8")
    try:
        r = subprocess.run([str(SYS_PY), "-I", str(scr)] + [str(p) for p in paths], capture_output=True, timeout=300,
                           encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        if r.returncode != 0:
            return None
        js = next(ln for ln in r.stdout.splitlines() if ln.startswith("["))
        return {Path(d["path"]).name: d["pages"] for d in json.loads(js)}
    except Exception:                                      # noqa: BLE001
        return None


def span_rows(spans, y1, y2, tol=2.5):
    """Строки таблицы из фрагментов PDF между y1 и y2 (сверху вниз): [[(x, текст)]]."""
    sel = sorted([s for s in spans if y1 < s[1] < y2], key=lambda s: (s[1], s[0]))
    rows = []
    for s in sel:
        if rows and abs(rows[-1][0] - s[1]) <= tol:
            rows[-1][1].append((s[0], s[4]))
        else:
            rows.append([s[1], [(s[0], s[4])]])
    return [sorted(r[1]) for r in rows]


# ============================================================================================ данные расчёта
class Run:
    def __init__(self, tag):
        d = RUNS / tag
        self.tag = tag
        self.m = json.load(open(d / "metrics.json", encoding="utf-8"))
        self.P = self.m.get("params", {})
        s = np.load(d / "s11.npz")
        self.f = np.asarray(s["f"], float)
        g = np.abs(np.asarray(s["s11"]))
        self.K = np.asarray(s["K"], float) if "K" in s.files else (1 + g) / (1 - np.minimum(g, 0.9999))

    def kband(self, b1, b2):
        sel = (self.f > b1) & (self.f < b2)
        fx = np.r_[b1, self.f[sel], b2]
        kx = np.r_[np.interp(b1, self.f, self.K), self.K[sel], np.interp(b2, self.f, self.K)]
        i = int(np.argmax(kx))
        return float(kx[i]), float(fx[i])

    def band_le(self, b1, b2, lim):
        f, K = self.f, self.K
        i = int(np.argmin(np.abs(f - 0.5 * (b1 + b2))))
        if K[i] > lim:
            return None
        lo, hi = i, i
        while lo > 0 and K[lo - 1] <= lim:
            lo -= 1
        while hi < len(f) - 1 and K[hi + 1] <= lim:
            hi += 1

        def x(a, b):
            return f[a] + (lim - K[a]) * (f[b] - f[a]) / (K[b] - K[a])
        return (f[lo] if lo == 0 else x(lo, lo - 1)), (f[hi] if hi == len(f) - 1 else x(hi, hi + 1))

    def minima(self, b1, b2, pad=0.02):
        f, K = self.f, self.K
        return [(float(f[i]), float(K[i])) for i in range(1, len(f) - 1)
                if b1 - pad <= f[i] <= b2 + pad and K[i] < K[i - 1] and K[i] <= K[i + 1]]


def model_levels(P):
    """Уровни модели от поверхности грани (z) и платы: [(ключ, низ FR4, верх FR4, прямоугольник)]. При реальном стеке
    (params.film) нижняя плата изделия толщиной film.t_board (в модели она с прокладкой одним слоем t_p, верх тот же)."""
    ga, tp = float(P.get("g_air", 0) or 0), float(P["t_p"])
    zt = ga + tp
    F = SF.info(P)
    if F and not F.get("problems"):
        tp = F["t_board"]
    Lp, Wp, xp, yp = float(P["Lp"]), float(P["Wp"]), float(P.get("xp", 0)), float(P.get("yp", 0))
    bl = [("bot", -tp, 0.0, (xp - Lp / 2, xp + Lp / 2, yp - Wp / 2, yp + Wp / 2))]
    for key, s in zip(("hat", "disk"), [s for _, s in ST.board_slabs(P)]):    # платы (тела стоек с role не платы)
        x1, x2, y1, y2 = map(float, s["rect"])
        bl.append((key, float(s["h"]), float(s["h"]) + float(s.get("t", 1.5)), (min(x1, x2), max(x1, x2),
                                                                             min(y1, y2), max(y1, y2))))
    return zt, bl


def expected_holes(P, bl, hole_rule, cab_hole):
    """Отверстия плат по params (центр платы - начало): {ключ: [(x, y, ⌀)]}. Штырь даёт отверстие в плате, если идёт
    сквозь неё или начинается на её верхней стороне (нижняя плата), штырь питания проходит платы шляпы и диска, под ним
    в нижней плате отверстие кабеля."""
    out = {}
    pins = [p for p in P.get("pins") or [] if str(p.get("mat", "PEC")) in ("PEC", "Cu", "Al")]
    xf, yf, hf = float(P.get("xf", 0)), float(P.get("yf", 0)), float(P.get("hf", 0))
    for key, zb, ztop, (x1, x2, y1, y2) in bl:
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        L = []
        for p in pins:
            h1, h2 = float(p.get("h1", 0)), float(p["h2"])
            if h1 <= ztop + 0.02 and h2 >= ztop - 0.02 and (key != "bot" or abs(h1) < 0.02) and (key == "bot" or h1 <= zb + 0.02):
                L.append((float(p["x"]) - cx, float(p["y"]) - cy, hole_rule(2 * float(p["r"]))))
        if key == "bot":
            L.append((float(P.get("x_cab", xf) if P.get("x_cab") is not None else xf) - cx,
                      float(P.get("y_cab", yf) if P.get("y_cab") is not None else yf) - cy, cab_hole))
        elif hf >= ztop - 0.02:
            L.append((xf - cx, yf - cy, hole_rule(2 * float(P.get("r_f", 0.65)))))
        out[key] = L
    STI = ST.info(P)                                       # исполнение на стойках: отверстия под винты стоек
    if STI and not STI["problems"]:
        for key, zb, ztop, (x1, x2, y1, y2) in bl:
            lv = STI["levels"].get(key)
            if lv:
                cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
                out[key] += [(x - cx, y - cy, ST.DRILL) for x, y in lv["xy"]]
    return out


def copper_circles(P, bl):
    """Круги меди (наружные и вырезы) по params на каждой плате: {ключ: [(x, y, r, вырез?)]}, центр платы - начало."""
    out = {k: [] for k, *_ in bl}
    for key, zb, ztop, (x1, x2, y1, y2) in bl:
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        items = (P.get("cu") or []) if key == "bot" else []
        if key != "bot":
            grp = {}
            for s in P.get("sheets") or []:
                grp.setdefault(s.get("g", "s"), []).append(s)
            for g, its in grp.items():
                h = next((float(s["h"]) for s in its if "h" in s), None)
                if h is not None and abs(h - ztop) < 0.02:
                    items = items + its
        for s in items:
            if "circ" in s:
                c = list(map(float, s["circ"]))
                out[key].append((c[0] - cx, c[1] - cy, c[2], bool(s.get("cut"))))
                if len(c) > 3 and c[3] > 0:
                    out[key].append((c[0] - cx, c[1] - cy, c[3], True))
    return out


# ============================================================================================ медь: растр фотошаблона и DXF
def circle_poly(cx, cy, r, tol=1e-4):
    n = max(64, int(math.ceil(math.pi / math.acos(max(-1.0, 1 - tol / r)))))
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.column_stack([cx + r * np.cos(a), cy + r * np.sin(a)])


def dxf_loops(D):
    loops = []
    for k in ("copper", "cut"):
        for it in D[k]:
            loops.append(circle_poly(it[1], it[2], it[3]) if it[0] == "c" else np.array(it[1], float))
    return loops


def boundary(M):
    b = np.zeros_like(M)
    b[1:, :] |= M[1:, :] != M[:-1, :]
    b[:-1, :] |= M[1:, :] != M[:-1, :]
    b[:, 1:] |= M[:, 1:] != M[:, :-1]
    b[:, :-1] |= M[:, 1:] != M[:, :-1]
    return b


def dilate(M, n):
    out = M.copy()
    for _ in range(n):
        o = out.copy()
        o[1:, :] |= out[:-1, :]
        o[:-1, :] |= out[1:, :]
        o[:, 1:] |= out[:, :-1]
        o[:, :-1] |= out[:, 1:]
        out = o
    return out


def compare_copper(GP, gobjs, loops, box, h, band):
    """Растр меди фотошаблона и DXF на одной сетке; число ячеек расхождения дальше band ячеек от границы."""
    x1, x2, y1, y2 = box
    grid = GP.make_grid(x1, x2, y1, y2, h)
    Mg = GP.raster_objs(gobjs, grid)
    Md = GP.fill_contours(loops, grid)
    X = Mg ^ Md
    near = dilate(boundary(Mg) | boundary(Md), band)
    return int((X & ~near).sum()), int(Mg.sum()), int(Md.sum())


# ============================================================================================ запуск генераторов
def run_gen(key, script, tag, out, extra, logdir):
    cmd = [sys.executable, "-B", str(HERE / script), tag, str(out)] + list(extra)
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    logp = logdir / ("%s_%s.log" % ([g[0] for g in GENS].index(key) + 1, key))
    print("\n=== %s: %s %s %s" % (key, script, tag, " ".join(extra)), flush=True)
    t0 = time.time()
    keep = re.compile(r"ОШИБК|ВНИМАНИЕ|ПРЕДУПРЕЖД|ИТОГ|Итог:|итог:|нарушений [1-9]|check: [1-9]|РАСХОЖДЕНИЕ|Traceback|Error")
    tail = []
    with open(logp, "w", encoding="utf-8") as fh:
        p = subprocess.Popen(cmd, cwd=str(HERE), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             encoding="utf-8", errors="replace")
        for line in p.stdout:
            fh.write(line)
            fh.flush()
            s = line.rstrip()
            tail = (tail + [s])[-12:]
            if keep.search(s):
                print("  %s| %s" % (key, s[:220]), flush=True)
        rc = p.wait()
    dt = time.time() - t0
    print("  %s| ... последние строки:" % key)
    for s in tail[-6:]:
        print("  %s| %s" % (key, s[:220]))
    print("  %s: код %d, %.1f мин, журнал %s" % (key, rc, dt / 60, logp), flush=True)
    return rc, dt, logp


# ============================================================================================ сверка пакета
class Ctx:
    pass


def load_ctx(tag, out, work, S, yield_path=None):
    C = Ctx()
    C.tag, C.out, C.work = tag, Path(out), work
    C.yield_path = yield_path
    C.run = Run(tag)
    C.m, C.P = C.run.m, C.run.P
    C.zt, C.bl = model_levels(C.P)
    C.STI = ST.info(C.P)                                  # исполнение на покупных стойках или None
    if C.STI and C.STI["problems"]:
        S.bad("размеры", "исполнение на стойках: params не сходятся (%s)" % "; ".join(C.STI["problems"]))
    C.Pc, C.cu_win = ST.pcb_params(C.P)                   # медь изделия (окна под винты стоек шире модельных)
    C.rules = rules_codes(ST.des_table(C.P)["asm"])
    C.rules_seg = ST.rules_segment_raw(ST.des_table(C.P)["asm"], RULES)
    import gen_drw as D                                   # только правила производства (константы), не геометрия
    C.D = D
    C.pos = D.pos_for(C.P)                                # позиции состава исполнения (на стойках свои)
    C.hole_rule = lambda d: math.ceil((float(d) + D.HOLE_ADD) / 0.05 - 1e-6) * 0.05
    C.cab_hole = float(D.CAB_HOLE)
    C.d3 = C.out / "03_Чертежи"
    C.d1 = C.out / "01_Gerber"
    C.d2 = C.out / "02_CST"
    C.d4 = C.out / "04_Характеристики"
    C.pas_path = C.out / "ПАСПОРТ.txt"
    C.pas_full = C.pas_path.read_text(encoding="utf-8") if C.pas_path.exists() else ""
    mk = re.search(r"^   \d+\) %s" % MARK, C.pas_full, re.M)  # итог прошлой сверки в паспорте не сверяется
    base = C.pas_full[:mk.start()] if mk else C.pas_full
    C.pas = (base.rstrip("\n") + "\n\n") if base.strip() else ""   # как записал gen_doc
    C.T = flat(C.pas)
    C.sheets = []                                          # [(файл, тексты, сведения)]
    for p in sorted(C.d3.glob("ЕСКД_*.dxf")):
        tx = dxf_texts(p)
        C.sheets.append((p, tx, sheet_info(tx)))
    C.pdf = pdf_dump([q for q in (C.d3 / "Наглядный_чертёж.pdf",) if q.exists()] +
                     sorted(C.d3.glob("Чертежи_ЕСКД_*.pdf")), work)
    if C.pdf is None:
        S.warn("состав", "PDF не прочитаны (нет PyMuPDF системного Python), тексты наглядного комплекта не сверены")
    fj = ROOT / "pkg" / "work" / tag / "doc" / ("figs_text_%s.json" % hashlib.sha1(
        str(Path(out).resolve()).lower().encode("utf-8")).hexdigest()[:10])     # имя как в gen_doc.figs_text_name
    C.figs = json.load(open(fj, encoding="utf-8")) if fj.exists() else None
    return C


# ---------------------------------------------------------------------------- 1. состав пакета
def check_structure(C, S):
    g = "состав"
    have = sorted(q.name for q in C.out.iterdir()) if C.out.exists() else []
    for t in TOP:
        (S.ok if t in have else S.bad)(g, "%s в папке пакета %s" % (t, "есть" if t in have else "НЕТ"))
    top = TOP + ((D5,) if ST.exe(C.P) == "cap" else ())
    if ST.exe(C.P) == "cap":
        (S.ok if D5 in have else S.bad)(g, "%s в папке пакета %s" % (D5, "есть" if D5 in have else "НЕТ"))
        d5 = C.out / D5
        for k in [k for k in MOUNT_KEYS + ("frame",) if k in ST.des_cap(C.P)]:
            code = ST.des_cap(C.P)[k]
            pdfs = list(d5.glob("ЕСКД_*_%s_*.pdf" % code)) if d5.exists() else []
            (S.ok if pdfs else S.bad)(g, "%s: чертёж %s %s" % (D5, code, pdfs[0].name if pdfs else "НЕТ"))
        for n in ("README.txt", "колпак_124x124x37%s.stl" % ("_упоры" if ST.stops_on(C.P) else ""),
                  "юбка_половина_250x125x20.stl"):
            (S.ok if (d5 / n).exists() else S.bad)(g, "%s\\%s" % (D5, n))
        mch = list(d5.glob("ЕСКД_*_%sМЧ_*.pdf" % ST.des_cap(C.P)["asm"])) if d5.exists() else []
        (S.ok if mch else S.bad)(g, "%s: монтажный чертёж %sМЧ %s" % (D5, ST.des_cap(C.P)["asm"], mch[0].name if mch else "НЕТ"))
    extra = [q for q in have if q not in top]
    if extra:
        S.bad(g, "лишнее в папке пакета: %s" % ", ".join(extra))
    for key, _ in BOARDS:
        for suf in ("_Top.gtl", "_Contour.gko", "_NPTH.drl"):
            f = C.d1 / key / (key + suf)
            (S.ok if f.exists() else S.bad)(g, "01_Gerber\\%s\\%s" % (key, f.name))
        f = C.d1 / key / "README.txt"
        (S.ok if f.exists() else S.bad)(g, "01_Gerber\\%s\\README.txt" % key)
    for n in ("ЗАКАЗ_README.txt", "Проверка_DRC.txt", "preview.png"):
        (S.ok if (C.d1 / n).exists() else S.bad)(g, "01_Gerber\\%s" % n)
    cst = sorted(C.d2.glob("*.cst"))
    bas = sorted(C.d2.glob("*_build_CST2024.bas"))
    if len(cst) == 1 and (C.d2 / cst[0].stem).is_dir():
        S.ok(g, "02_CST: проект %s с папкой результатов" % cst[0].name)
    else:
        S.bad(g, "02_CST: проектов %d, папка результатов %s" % (len(cst), "есть" if cst and (C.d2 / cst[0].stem).is_dir()
                                                                else "нет"))
    (S.ok if len(bas) == 1 else S.bad)(g, "02_CST: макрос для CST 2024 (%d)" % len(bas))
    (S.ok if (C.d2 / "README.txt").exists() else S.bad)(g, "02_CST\\README.txt")
    # 03: пары PNG/DXF листов, PDF, DXF 1:1, наглядный комплект
    pngs = sorted(p.stem for p in C.d3.glob("ЕСКД_*.png"))
    dxfs = sorted(p.stem for p in C.d3.glob("ЕСКД_*.dxf"))
    (S.ok if pngs == dxfs and pngs else S.bad)(g, "03_Чертежи: листов ЕСКД %d (PNG и DXF парами)" % len(pngs))
    nums = [int(re.match(r"ЕСКД_(\d+)_", s).group(1)) for s in pngs]
    (S.ok if nums == list(range(1, len(nums) + 1)) else S.bad)(g, "03_Чертежи: номера листов подряд 1-%d" % len(nums))
    for n in ("Наглядный_чертёж.pdf", "Наглядный_лист1.png", "README.txt", "Плата_нижняя_1к1.dxf",
              "Плата_шляпы_1к1.dxf", "Плата_диска_1к1.dxf", "Прокладка_1к1.dxf"):
        (S.ok if (C.d3 / n).exists() else S.bad)(g, "03_Чертежи\\%s" % n)
    pdfs = sorted(C.d3.glob("Чертежи_ЕСКД_*.pdf"))
    (S.ok if len(pdfs) == 1 else S.bad)(g, "03_Чертежи: один PDF комплекта ЕСКД (%d)" % len(pdfs))
    if C.pdf and pdfs:
        pages = C.pdf.get(pdfs[0].name) or []
        fm_ = [si["fmt"] for _, _, si in C.sheets]
        got = ["А3" if abs(pg["w"] - 1190.55) < 2 and abs(pg["h"] - 841.89) < 2 else
               "А4" if abs(pg["w"] - 595.28) < 2 and abs(pg["h"] - 841.89) < 2 else "?%dx%d" % (pg["w"], pg["h"])
               for pg in pages]
        (S.ok if got == fm_ else S.bad)(g, "PDF ЕСКД: %d страниц, форматы по порядку листов %s" % (
            len(got), "совпадают" if got == fm_ else "НЕ совпадают: %s / %s" % (got, fm_)))
        vis = C.pdf.get("Наглядный_чертёж.pdf") or []
        nv = len(list(C.d3.glob("Наглядный_лист*.png")))
        (S.ok if len(vis) == nv and all(abs(p["w"] - 1190.55) < 2 for p in vis) else S.bad)(
            g, "наглядный PDF: %d страниц A3, PNG листов %d" % (len(vis), nv))
    # 04 и раздел «Файлы пакета» паспорта
    figs = sorted(p.name for p in C.d4.glob("*.png"))
    (S.ok if figs else S.bad)(g, "04_Характеристики: рисунков %d" % len(figs))
    sec8 = pas_section(C.pas, "ФАЙЛЫ ПАКЕТА")
    sec8f = flat(sec8)
    miss = [f for f in figs if f not in sec8f]
    (S.ok if not miss else S.bad)(g, "раздел «Файлы пакета» паспорта перечисляет все рисунки 04_Характеристики%s" % (
        "" if not miss else ", нет %s" % miss))
    listed = re.findall(r"([^\s(),]+\.png) \(", sec8f)
    ghost = [f for f in listed if f not in figs]
    (S.ok if not ghost else S.bad)(g, "раздел «Файлы пакета» паспорта без несуществующих рисунков%s" % ("" if not ghost else ": %s" % ghost))
    for pre in ("01_Gerber", "02_CST", "03_Чертежи"):
        ok_ = pre in sec8f and "К моменту составления паспорта папки нет" not in flat(sec8.split(pre)[1][:200] if pre in sec8 else "")
        (S.ok if ok_ else S.bad)(g, "раздел «Файлы пакета» паспорта: папка %s описана как готовая" % pre)
    names3 = re.findall(r"(Наглядный_лист\d\.png|Чертежи_ЕСКД_[^\s,]+\.pdf|Наглядный_чертёж\.pdf)", sec8f)
    for n in sorted(set(names3)):
        (S.ok if (C.d3 / n).exists() else S.bad)(g, "раздел «Файлы пакета» паспорта: %s существует" % n)
    # README 03: перечень листов и DXF 1:1
    rd = (C.d3 / "README.txt").read_text(encoding="utf-8") if (C.d3 / "README.txt").exists() else ""
    st = re.findall(r"^\s+(ЕСКД_\d+_\S+)\s", rd, re.M)
    (S.ok if sorted(st) == pngs else S.bad)(g, "README 03_Чертежи: перечень листов как файлы (%d/%d)" % (len(st), len(pngs)))
    for n in re.findall(r"(\S+_1к1\.dxf)", rd):
        (S.ok if (C.d3 / n.strip(",")).exists() else S.bad)(g, "README 03_Чертежи: %s существует" % n.strip(","))


# ---------------------------------------------------------------------------- 2. обозначения
def check_designations(C, S):
    g = "обозначения"
    R = C.rules
    if not R:
        S.bad(g, "в ПРАВИЛА_КД.md нет строки семейства cube_ant")
        return
    S.ok(g, "строка cube_ant в ПРАВИЛА_КД.md: %d обозначений%s" % (len(R), (" исполнения «%s»" % re.split(
        r"[,:]", C.rules_seg)[0].strip()) if C.rules_seg else ""))
    if C.rules_seg and "УСТАРЕЛО" in C.rules_seg:
        S.warn(g, "исполнение пакета в ПРАВИЛА_КД.md помечено как устаревшее (по нему не изготавливать)")
    asm = next((c for c, n in R.items() if "антенн" in low(n)), None)
    if asm != ST.des_table(C.P)["asm"]:
        S.bad(g, "антенна в строке правил КД %s, у генераторов для этого исполнения %s" % (asm, ST.des_table(C.P)["asm"]))
    C.asm = asm
    sb1 = next(((p, tx, si) for p, tx, si in C.sheets if si["code"] == (asm or "") + "СБ" and si["n"] == 1), None)
    sb2 = next(((p, tx, si) for p, tx, si in C.sheets if si["code"] == (asm or "") + "СБ" and si["n"] == 2), None)
    if not sb2:
        S.bad(g, "нет листа 2 сборочного чертежа с таблицей состава")
        C.sb = []
        return
    rows = sb_table(sb2[1]) or []
    C.sb_all = rows
    C.sb = [r for r in rows if r["pos"]]
    S.ok(g, "таблица состава СБ: позиций %d" % len(C.sb))
    pos = [int(r["pos"]) for r in C.sb]
    (S.ok if pos == list(range(1, len(pos) + 1)) else S.bad)(g, "позиции таблицы состава подряд 1-%d" % len(pos))
    doc_rows = [r for r in rows if r["code"].endswith("СБ")]
    (S.ok if doc_rows and doc_rows[0]["code"] == asm + "СБ" else S.bad)(
        g, "раздел «Документация»: %s" % (doc_rows[0]["code"] if doc_rows else "нет"))
    C.code_name = {asm: R[asm]}
    for r in C.sb:
        if not r["code"]:
            continue
        if r["code"] not in R:
            S.bad(g, "поз. %s %s: обозначения нет в строке правил КД" % (r["pos"], r["code"]))
            continue
        C.code_name[r["code"]] = r["name"]
        S.eq(g, "поз. %s %s наименование (СБ / правила КД)" % (r["pos"], r["code"]), low(r["name"]), low(R[r["code"]]))
    mount = {ST.des_cap(C.P)[k] for k in MOUNT_KEYS + ("frame",) if k in ST.des_cap(C.P)} if ST.exe(C.P) == "cap" else set()   # ставятся по МЧ, не в СБ
    left = [c for c in R if c not in C.code_name and c not in mount]
    for c in mount:                                       # колпак, юбка, воротник: известны для сверки текстов
        if c in R:
            C.code_name[c] = R[c]
    (S.ok if not left else S.bad)(g, "все обозначения правил КД есть в таблице состава%s" % ("" if not left else
                                                                                          ", нет %s" % left))
    # основные надписи листов
    docs = {}
    for p, tx, si in C.sheets:
        fcode = re.match(r"ЕСКД_\d+_(МГТУ\.\d{6}\.\d{3}(?:СБ)?)_", p.name)
        fcode = fcode.group(1) if fcode else None
        S.eq(g, "%s: обозначение в основной надписи / в имени файла" % p.stem, si["code"], fcode)
        if len(si["codes"]) != 1:
            S.bad(g, "%s: в основной надписи и графе 26 разные обозначения %s" % (p.stem, sorted(si["codes"])))
        docs.setdefault(si["code"], []).append(si)
        if si["total"] is not None:
            base = si["code"][:-2] if si["code"] and si["code"].endswith("СБ") else si["code"]
            exp = (R.get(base, "") + " Сборочный чертёж") if si["code"] and si["code"].endswith("СБ") else \
                C.code_name.get(base, R.get(base, ""))
            S.eq(g, "%s: наименование в основной надписи" % p.stem, low(si["name"]), low(exp))
    for code, L in docs.items():
        ns = sorted(si["n"] for si in L if si["n"])
        tot = next((si["total"] for si in L if si["total"]), None)
        (S.ok if ns == list(range(1, len(L) + 1)) and tot == len(L) else S.bad)(
            g, "%s: листов %d, номера %s, в основной надписи «Листов %s»" % (code, len(L), ns, tot))
    exp_docs = {asm + "СБ"} | {r["code"] for r in C.sb if r["code"]}
    (S.ok if set(docs) == exp_docs else S.bad)(g, "документы ЕСКД ровно по таблице состава (%d): %s" % (
        len(exp_docs), "совпадают" if set(docs) == exp_docs else "лишние %s, нет %s" % (
            sorted(set(docs) - exp_docs), sorted(exp_docs - set(docs)))))
    # номера позиций на разрезе СБ
    if sb1:
        nums = {t["t"] for t in sb1[1] if re.fullmatch(r"\d+", t["t"]) and t["h"] >= 4.9}
        need = {r["pos"] for r in C.sb if r["qty"]}
        miss = sorted(need - nums, key=int)
        (S.ok if not miss else S.bad)(g, "номера позиций на листе 1 СБ: %s" % ("все %d" % len(need) if not miss else
                                                                               "нет %s" % miss))
    # паспорт: шапка и раздел 4
    T = C.T
    m = re.search(r"Обозначение (МГТУ\.\d{6}\.\d{3}) \(([^,]+), сборочный чертёж (МГТУ\.\d{6}\.\d{3}СБ)\)\. Платы "
                  r"(МГТУ\.\d{6}\.\d{3}) \(нижняя\), (МГТУ\.\d{6}\.\d{3}) \(шляпы\), (МГТУ\.\d{6}\.\d{3}) \(диска\)", T)
    if m:
        S.eq(g, "паспорт, шапка: антенна", m.group(1), asm)
        S.eq(g, "паспорт, шапка: наименование антенны", low(m.group(2)), low(R[asm]))
        S.eq(g, "паспорт, шапка: сборочный чертёж", m.group(3), asm + "СБ")
        for nm, c in zip(("нижн", "шляп", "диск"), m.groups()[3:]):
            exp = next((r["code"] for r in C.sb if "плат" in low(r["name"]) and nm in low(r["name"])), None)
            S.eq(g, "паспорт, шапка: плата %s" % nm, c, exp)
    else:
        S.bad(g, "паспорт: в шапке не найдены обозначения антенны и плат")
    sec4 = pas_section(C.pas, "СОСТАВ")
    prow = {}
    cur = None
    for ln in sec4.splitlines()[1:]:
        mm = re.match(r"^   (\d{1,2}) +(\S.*)$", ln)
        if mm:
            cur = int(mm.group(1))
            prow[cur] = mm.group(2)
        elif cur is not None and ln.startswith("      "):
            prow[cur] += " " + ln.strip()
        elif ln.strip() and not ln.startswith(" " * 6):
            cur = None
    for r in C.sb:
        p = prow.get(int(r["pos"]))
        if p is None:
            S.bad(g, "паспорт, раздел 4: нет поз. %s %s" % (r["pos"], r["name"]))
            continue
        pf = flat(p)
        (S.ok if pf.startswith(r["name"]) else S.bad)(g, "паспорт поз. %s: наименование «%s»%s" % (
            r["pos"], r["name"], "" if pf.startswith(r["name"]) else ", в паспорте «%s»" % pf[:40]))
        if r["code"]:
            (S.ok if r["code"] in pf else S.bad)(g, "паспорт поз. %s: обозначение %s" % (r["pos"], r["code"]))
        if r["qty"]:
            q = re.search(r"\s(\d+) шт\.", pf)
            S.eq(g, "паспорт поз. %s: количество" % r["pos"], q.group(1) if q else None, r["qty"])
    extra = sorted(set(prow) - {int(r["pos"]) for r in C.sb})
    (S.ok if not extra else S.bad)(g, "в разделе 4 паспорта нет лишних позиций%s" % ("" if not extra else ": %s" % extra))
    # README 01_Gerber
    bname = {k: next((r for r in C.sb if "плат" in low(r["name"]) and w in low(r["name"])), None)
             for k, w in (("bot", "нижн"), ("hat", "шляп"), ("disk", "диск"))}
    zr = (C.d1 / "ЗАКАЗ_README.txt").read_text(encoding="utf-8") if (C.d1 / "ЗАКАЗ_README.txt").exists() else ""
    for key, bk in BOARDS:
        r = bname[bk]
        mm = re.search(r"^\s+%s\s+(.+?)\s+(МГТУ\.\d{6}\.\d{3})\s" % key, zr, re.M)
        if not (mm and r):
            S.bad(g, "ЗАКАЗ_README: нет строки %s" % key)
        else:
            S.eq(g, "ЗАКАЗ_README %s: обозначение" % key, mm.group(2), r["code"])
            (S.ok if mm.group(1).startswith(r["name"]) else S.bad)(g, "ЗАКАЗ_README %s: наименование «%s»" % (
                key, mm.group(1)))
        f = C.d1 / key / "README.txt"
        first = f.read_text(encoding="utf-8").splitlines()[0] if f.exists() else ""
        mm = re.match(r"(.+?) (МГТУ\.\d{6}\.\d{3}),", first)
        if not (mm and r):
            S.bad(g, "%s\\README.txt: нет обозначения в первой строке" % key)
        else:
            S.eq(g, "%s\\README.txt: обозначение" % key, mm.group(2), r["code"])
            (S.ok if mm.group(1).startswith(r["name"]) else S.bad)(g, "%s\\README.txt: наименование «%s»" % (key, mm.group(1)))
    # README 03: перечень документов
    rd = (C.d3 / "README.txt").read_text(encoding="utf-8") if (C.d3 / "README.txt").exists() else ""
    blk = rd.split("\nДокументы")[1].split("\n\n")[0] if "\nДокументы" in rd else ""
    got = {}
    for ln in blk.splitlines():
        mm = re.match(r"^\s+(МГТУ\.\d{6}\.\d{3}(?:СБ)?)\s+(.+?)(?: \(|$)", ln)
        if mm:
            got[mm.group(1)] = mm.group(2).strip()
    (S.ok if set(got) == exp_docs else S.bad)(g, "README 03_Чертежи: перечень документов как таблица состава (%d)" % len(got))
    for c, n in got.items():
        exp = (R[asm] + ". Сборочный чертёж") if c.endswith("СБ") else C.code_name.get(c, "")
        S.eq(g, "README 03_Чертежи: %s наименование" % c, low(n), low(exp))
    # все упоминания обозначений в текстах: известны и стоят рядом со словами своего наименования
    texts = [("ПАСПОРТ.txt", C.pas), ("01_Gerber\\ЗАКАЗ_README.txt", zr), ("03_Чертежи\\README.txt", rd)]
    for key, _ in BOARDS:
        f = C.d1 / key / "README.txt"
        if f.exists():
            texts.append(("01_Gerber\\%s\\README.txt" % key, f.read_text(encoding="utf-8")))
    import trimdata as TD
    for f in (C.d1 / "Проверка_DRC.txt", C.d2 / "README.txt", C.d1 / TD.TRIM_DIR / "README.txt",
              C.d1 / TD.TRIM_DIR / "Проверка_DRC.txt"):
        if f.exists():
            texts.append((str(f.relative_to(C.out)), f.read_text(encoding="utf-8")))
    for p, tx, si in C.sheets:
        texts.append((p.stem, "\n".join(t["t"] for t in tx)))
    family_assemblies = {"МГТУ." + code for segment in ST.rules_segments(RULES)
                         for name, code in segment if name.lower().startswith("антенна ")}
    nmen, bad = 0, []
    for src, txt in texts:
        for ln in ([txt] if src.startswith("ЕСКД_") else [flat(txt)]):
            for mm in CODE_RE.finditer(ln):
                c = mm.group(0)
                base = c[:-2] if c.endswith("СБ") else c
                nmen += 1
                if base not in C.code_name:
                    if (src == "ПАСПОРТ.txt" and c in family_assemblies
                            and ln[:mm.start()].endswith("от предыдущей антенны ")):
                        continue  # Явная ссылка на другую зарегистрированную сборку при сравнении исполнений.
                    bad.append("%s: неизвестное %s" % (src, c))
                    continue
                if src.startswith("ЕСКД_") or "ЗАКАЗ" in src:
                    continue                               # листы и заказ сверены выше построчно
                ctx = low(ln[max(0, mm.start() - 70):mm.end() + 25])
                if base == asm:                            # антенна, её сборочный чертёж или комплект КД
                    ok_ = any(s_ in ctx for s_ in ("антен", "сборочн", "ескд", "монтажн"))
                else:
                    ok_ = all(s_ in ctx for s_ in stems(C.code_name[base]))
                if not ok_:
                    bad.append("%s: %s рядом с «%s»" % (src, c, ln[max(0, mm.start() - 50):mm.end() + 20].strip()))
    (S.ok if not bad else S.bad)(g, "упоминаний обозначений в текстах %d%s" % (
        nmen, ", все известны и стоят при своих наименованиях" if not bad else "; не так: " + "; ".join(bad[:8])))
    # макрос (латиница MGTU.)
    bas = sorted(C.d2.glob("*_build_CST2024.bas"))
    if bas:
        bt = bas[0].read_text(encoding="ascii", errors="replace")
        eng = {"bot": "bottom board", "hat": "hat board", "disk": "disk board"}
        for bk, w in eng.items():
            r = bname[bk]
            mm = re.search(r"%s (MGTU\.\d{6}\.\d{3})" % w, bt)
            S.eq(g, "макрос: %s" % w, mm.group(1).replace("MGTU", "МГТУ") if mm else None, r["code"] if r else None)
        allc = {c.replace("MGTU", "МГТУ") for c in re.findall(r"MGTU\.\d{6}\.\d{3}", bt)}
        unk = sorted(allc - set(C.code_name))
        (S.ok if not unk else S.bad)(g, "макрос: обозначений %d, все известны%s" % (len(allc), "" if not unk else
                                                                                   ", неизвестные %s" % unk))
    # наглядный комплект
    if C.pdf and "Наглядный_чертёж.pdf" in C.pdf:
        pg = C.pdf["Наглядный_чертёж.pdf"]
        t1 = flat(pg[0]["text"])
        m = re.search(r"КД ЕСКД: (.+?)\. Файлы", t1)
        if m:
            codes, pre = set(), None
            for tok in re.split(r",\s*", m.group(1)):
                tok = tok.strip()
                mm = re.search(r"(?:МГТУ\.)?(\d{6})\.(\d{3})(?:-(\d{3}))?(СБ)?$", tok)
                mm2 = re.search(r"^\.(\d{3})$", tok)
                if mm:
                    pre = mm.group(1)
                    a_, b_ = int(mm.group(2)), int(mm.group(3) or mm.group(2))
                    codes |= {"МГТУ.%s.%03d%s" % (pre, k, mm.group(4) or "") for k in range(a_, b_ + 1)}
                elif mm2 and pre:
                    codes.add("МГТУ.%s.%s" % (pre, mm2.group(1)))
            S.eq(g, "наглядный лист 1: перечень КД ЕСКД", ", ".join(sorted(codes)), ", ".join(sorted(exp_docs)))
        else:
            S.bad(g, "наглядный лист 1: нет перечня КД ЕСКД")
        sp = pg[0]["spans"]
        hdr = [s for s in sp if s[4].strip() in ("№", "Что", "Из чего", "Сколько")]
        nxt = [s for s in sp if s[4].strip() == "Как собрать"]
        if len(hdr) == 4 and nxt:
            xs = sorted((s[0], s[4].strip()) for s in hdr)
            vis = {}
            sp_t = [s for s in sp if s[0] >= xs[0][0] - 3]     # только столбцы таблицы (не подписи вида слева)
            for row in span_rows(sp_t, max(s[1] for s in hdr) + 1, nxt[0][1] - 1):
                cell = {}
                for x, t in row:
                    col = [c for c in xs if c[0] <= x + 3]
                    if col:
                        cell[col[-1][1]] = (cell.get(col[-1][1], "") + " " + t).strip()
                if re.fullmatch(r"\d+", cell.get("№", "")):
                    vis[int(cell["№"])] = cell
            for r in C.sb:
                v = vis.get(int(r["pos"]))
                if not v:
                    S.bad(g, "наглядный лист 1: нет поз. %s" % r["pos"])
                    continue
                what = v.get("Что", "")
                ok_ = low(what).startswith(low(r["name"])) if r["code"] else stems(r["name"])[0] in low(what)
                (S.ok if ok_ else S.bad)(g, "наглядный лист 1, поз. %s: «%s» (в СБ «%s»)" % (r["pos"], what, r["name"]))
                if r["qty"]:
                    S.eq(g, "наглядный лист 1, поз. %s: количество" % r["pos"], v.get("Сколько", ""), r["qty"])
            C.vis1 = vis
        else:
            S.bad(g, "наглядный лист 1: таблица состава не найдена")


# ---------------------------------------------------------------------------- 3. размеры
def check_dimensions(C, S):
    g = "размеры"
    import gen_pcb as GP
    P, D = C.P, C.D
    exp_h = expected_holes(P, C.bl, C.hole_rule, C.cab_hole)
    circ = copper_circles(C.Pc, C.bl)                      # медь изделия (у исполнения на стойках окна под винты шире)
    STI = C.STI
    if STI:                                                # медь изделия отличается от модели только окнами под винты
        cm = copper_circles(P, C.bl)
        diff = [(bk, a, b) for bk in cm for a, b in zip(cm[bk], circ[bk]) if a != b]
        hxy = {(round(x, 4), round(y, 4)) for x, y in STI["levels"]["hat"]["xy"]}
        ok_ = (all(len(cm[bk]) == len(circ[bk]) for bk in cm) and len(diff) == STI["levels"]["hat"]["n"] and
               all(bk == "hat" and a[3] and (round(a[0], 4), round(a[1], 4)) in hxy and a[:2] == b[:2] and
                   abs(b[2] - a[2] - ST.CLR_NPTH) < 1e-9 for bk, a, b in diff))
        (S.ok if ok_ else S.bad)(g, "медь изделия: от модели отличаются только %d окна шляпы под винты стоек, ⌀%s в "
                                    "модели, ⌀%s в изделии (отступ %s мм от отверстия ⌀%s)" % (
                                        len(diff), fm((C.cu_win or {}).get("d_model") or 0),
                                        fm((C.cu_win or {}).get("d_cu") or 0), fm(ST.CLR_NPTH), fm(ST.DRILL)))
    board_doc = {}
    for p, tx, si in C.sheets:
        board_doc.setdefault(si["code"], []).append((p, tx, si))
    names = {"bot": "нижн", "hat": "шляп", "disk": "диск"}
    C.nholes = [0, 0]
    for (key, bk), (_, zb, ztop, (x1, x2, y1, y2)) in zip(BOARDS, C.bl):
        W, H = x2 - x1, y2 - y1
        r = next((r for r in getattr(C, "sb", []) if "плат" in low(r["name"]) and names[bk] in low(r["name"])), None)
        title = r["name"] if r else bk
        # контур: фотошаблон и модель
        gko = C.d1 / key / (key + "_Contour.gko")
        if not gko.exists():
            S.bad(g, "%s: нет контура" % key)
            continue
        segs = [o for o in GP.parse_gerber(gko) if o["kind"] == "draw"]
        pts = np.array([q for o in segs for q in (o["seg"][1], o["seg"][2])])
        gx1, gy1 = pts.min(axis=0)
        gx2, gy2 = pts.max(axis=0)
        S.close(g, "%s: ширина контура в фотошаблоне" % title, round(gx2 - gx1, 4), W, 1e-3)
        S.close(g, "%s: высота контура в фотошаблоне" % title, round(gy2 - gy1, 4), H, 1e-3)
        cxf, cyf = (gx1 + gx2) / 2, (gy1 + gy2) / 2
        # отверстия: сверловка, таблица чертежа, DXF 1:1, модель
        drl = [(x - cxf, y - cyf, d) for x, y, d in parse_excellon(C.d1 / key / (key + "_NPTH.drl"))]
        dx11 = C.d3 / ("%s_1к1.dxf" % title.replace(" ", "_"))
        D11 = dxf_board11(dx11) if dx11.exists() else None
        if D11 is None:
            S.bad(g, "%s: нет DXF 1:1" % title)
        sh = [x for x in board_doc.get(r["code"] if r else None, []) if hole_table(x[1])]
        tab = hole_table(sh[0][1]) if sh else None
        if not tab:
            S.bad(g, "%s: на чертеже нет таблицы отверстий" % title)
        srcs = [("сверловка", sorted(drl)), ("модель", sorted(exp_h[bk]))]
        if tab:
            srcs.append(("таблица чертежа", sorted((t["x"], t["y"], t["d"]) for t in tab)))
            (S.ok if [t["n"] for t in tab] == list(range(1, len(tab) + 1)) else S.bad)(
                g, "%s: номера в таблице отверстий подряд" % title)
        if D11:
            srcs.append(("DXF 1:1", sorted((it[1], it[2], 2 * it[3]) for it in D11["npth"] if it[0] == "c")))
            ol = [it for it in D11["outline"] if it[0] == "p"]
            if ol:
                a = np.array(ol[0][1])
                S.close(g, "%s: контур DXF 1:1 ширина" % title, round(a[:, 0].max() - a[:, 0].min(), 4), W, 1e-3)
                S.close(g, "%s: контур DXF 1:1 высота" % title, round(a[:, 1].max() - a[:, 1].min(), 4), H, 1e-3)
        ref = srcs[0][1]
        for nm, L in srcs[1:]:
            if len(L) != len(ref):
                S.bad(g, "%s: отверстий %s %d, в сверловке %d" % (title, nm, len(L), len(ref)))
                continue
            used, worst = set(), (0.0, 0.0)
            ok_ = True
            for x, y, d in ref:
                j = min((k for k in range(len(L)) if k not in used), key=lambda k: math.hypot(L[k][0] - x, L[k][1] - y))
                used.add(j)
                dp, dd = math.hypot(L[j][0] - x, L[j][1] - y), abs(L[j][2] - d)
                worst = (max(worst[0], dp), max(worst[1], dd))
                tolp = 0.0015 if nm == "таблица чертежа" else 1e-3
                if dp > tolp or dd > 1e-3:
                    ok_ = False
            (S.ok if ok_ else S.bad)(g, "%s: %d отверстий, сверловка и %s %s (место до %s, ⌀ до %s мм)" % (
                title, len(ref), nm, "совпадают" if ok_ else "НЕ совпадают", fm(worst[0], 4), fm(worst[1], 4)))
            C.nholes[0 if ok_ else 1] += len(ref) if nm == "модель" else 0
        # медь: фотошаблон против DXF 1:1 (растр), круги DXF против модели, диаметры на листах против модели
        gtl = C.d1 / key / (key + "_Top.gtl")
        if D11 and gtl.exists():
            gobj = GP.parse_gerber(gtl, origin=(-cxf, -cyf))
            loops = dxf_loops(D11)
            n_out, ag, ad = compare_copper(GP, gobj, loops, (-W / 2 - 0.2, W / 2 + 0.2, -H / 2 - 0.2, H / 2 + 0.2), 0.05, 1)
            (S.ok if n_out == 0 else S.bad)(g, "%s: медь фотошаблона и DXF 1:1 на сетке 0,05 мм, расхождений вне "
                                               "границы %d" % (title, n_out))
            small = [it for it in D11["copper"] + D11["cut"] if it[0] == "c" and it[3] < 5.0]
            worst = 0
            for it in small:
                rr = it[3] + 0.15
                n_o, _, _ = compare_copper(GP, gobj, loops, (it[1] - rr, it[1] + rr, it[2] - rr, it[2] + rr), 0.0025, 2)
                worst = max(worst, n_o)
            if small:
                (S.ok if worst == 0 else S.bad)(g, "%s: окна, кольца и островки (%d кругов) в фотошаблоне и DXF 1:1 на "
                                                   "сетке 0,0025 мм совпадают до 0,005 мм%s" % (
                                                       title, len(small), "" if worst == 0 else ", ячеек расхождения %d" % worst))
            mc = sorted((round(x, 4), round(y, 4), round(rad, 4)) for x, y, rad, _ in circ[bk])
            dc = sorted((round(it[1], 4), round(it[2], 4), round(it[3], 4)) for it in D11["copper"] + D11["cut"]
                        if it[0] == "c")
            S.eq(g, "%s: круги меди DXF 1:1 и модели (центр, радиус)" % title, dc, mc)
        # диаметры и размеры на листах платы
        docs = board_doc.get(r["code"], []) if r else []
        alltx = [t["t"] for _, tx, _ in docs for t in tx]
        dmeter = {fm(2 * rad) for _, _, rad, _ in circ[bk]}
        cu_tol, gap_tol = fm(D.CU_TOL), fm(D.GAP_TOL)          # допуски меди и зазоров - параметры генератора чертежей
        ctrl = {mm.group(1) for t in alltx for mm in [re.fullmatch(r"⌀(\d+(?:,\d+)?)±%s" % re.escape(cu_tol), t)] if mm}
        refd = {mm.group(1) for t in alltx for mm in [re.fullmatch(r"⌀(\d+(?:,\d+)?)\*", t)] if mm}
        onsheet = ctrl | refd
        (S.ok if onsheet == dmeter else S.bad)(g, "%s: диаметры меди на листах %s, в модели %s" % (
            title, sorted(onsheet), sorted(dmeter)))
        # окно вокруг кольца или островка справочное (цепь размеров замыкает зазор), кольцо и островок с допуском
        for c in circ[bk]:
            for w in circ[bk]:
                if (not c[3]) and w[3] and abs(w[0] - c[0]) < 1e-6 and abs(w[1] - c[1]) < 1e-6 and w[2] > c[2]:
                    ok_ = fm(2 * w[2]) in refd and fm(2 * w[2]) not in ctrl and fm(2 * c[2]) in ctrl
                    (S.ok if ok_ else S.bad)(g, "%s: окно ⌀%s справочное, %s ⌀%s±%s" % (
                        title, fm(2 * w[2]), "кольцо" if bk == "hat" else "островок", fm(2 * c[2]), cu_tol))
        outl = {t for t in alltx if re.fullmatch(r"\d+(?:,\d+)?±0,2", t)}
        exp_o = {"%s±0,2" % fm(W), "%s±0,2" % fm(H)}
        (S.ok if outl == exp_o else S.bad)(g, "%s: размеры контура на листе %s, по модели %s" % (title, sorted(outl), sorted(exp_o)))
        t_ = (C.bl[[b[0] for b in C.bl].index(bk)][2] - C.bl[[b[0] for b in C.bl].index(bk)][1])
        th = {t for t in alltx if re.fullmatch(r"\d+,\d+\*", t) and abs(num(t[:-1]) - (t_ + D.T_CU)) < 0.006}
        (S.ok if th else S.bad)(g, "%s: толщина с фольгой %s* на виде на кромку" % (title, fm(t_ + D.T_CU, 2)))
        gaps = sorted({fm(w[2] - c[2]) for c in circ[bk] if not c[3] for w in circ[bk] if w[3]
                       and abs(w[0] - c[0]) < 1e-6 and abs(w[1] - c[1]) < 1e-6 and w[2] > c[2]})
        txs = set(alltx)
        for gp in gaps:                                      # зазор - контролируемый размер с допуском GAP_TOL
            s_ = "%s±%s" % (gp, gap_tol)
            (S.ok if s_ in txs and gp + "*" not in txs else S.bad)(g, "%s: кольцевой зазор %s на листе" % (title, s_))
        if gaps:
            tt_ = flat(" ".join(alltx))
            ok_ = "по файлам фотошаблонов" in tt_ and "контролировать на каждой плате" in tt_
            (S.ok if ok_ else S.bad)(g, "%s: в ТТ конфигурация меди по файлам фотошаблонов и контроль кольцевых "
                                        "зазоров на каждой плате" % title)
        # графа «Материал»: одна форма для всех плат (ряд FR4 изготовителя, толщина с фольгой)
        if docs:
            got_m = next((si["mat"] for _, _, si in docs if si["mat"]), "")
            S.eq(g, "%s: графа «Материал»" % title, got_m, D.fr4_text(t_, short=True))
    # высоты, детали (правила производства из gen_drw, геометрия из params)
    P_ = P
    ga, tp = float(P_.get("g_air", 0) or 0), float(P_["t_p"])
    ga_model, tp_model = ga, tp                             # слой модели (README 02_CST, макрос)
    FI = SF.info(P_)
    if FI and not FI.get("problems"):                       # изделие: прокладка film.t и плата film.t_board
        ga, tp = FI["t"], FI["t_board"]
    tcu = float(P_.get("t_cu", 0.035))
    (_, _, _, _), (kh, h0, h1, _), (kd, d0, d1, _) = C.bl
    g1 = h0 - tcu
    hat_cu_t = next((float(s.get("t", tcu)) for s in P_.get("sheets") or [] if "h" in s and abs(float(s["h"]) - h1) < 0.02), tcu)
    g2 = d0 - (h1 + hat_cu_t)
    Tc = D.T_CU
    zb0, zbc = ga, ga + tp + Tc
    zh0 = zbc + g1
    zhc = zh0 + (h1 - h0) + Tc
    zd0 = zhc + g2
    zdc = zd0 + (d1 - d0) + Tc
    feed0 = zbc + float(P_.get("g_port", 0.5))
    r01 = lambda v: round(float(v) * 10.0) / 10.0           # noqa: E731
    Lp = {"Штырь шляпы": r01(zhc + D.PROT - zb0), "Перемычка": r01(zhc + D.PROT - zb0),
          "Штырь диска": r01(zdc + D.PROT - zh0), "Штырь питания": r01(zdc + D.PROT - feed0)}
    pin_d = {}
    for p in P_.get("pins") or []:
        h1p, h2p = float(p.get("h1", 0)), float(p["h2"])
        rr = 2 * float(p["r"])
        jx = any(abs(float(p["x"]) - c[0]) < 1e-6 and abs(float(p["y"]) - c[1]) < 1e-6 for bk_, L in
                 copper_circles(P_, C.bl).items() if bk_ == "hat" for c in L if not c[3])
        nm = "Перемычка" if jx and abs(h1p) < 0.02 else "Штырь шляпы" if abs(h1p) < 0.02 else "Штырь диска"
        pin_d.setdefault(nm, set()).add(fm(rr))
    pin_d["Штырь питания"] = {fm(2 * float(P_.get("r_f", 0.65)))}
    C.exp = dict(g1=g1, g2=g2, H=zdc, L=Lp, pin_d=pin_d)
    sb = next(((p, tx, si) for p, tx, si in C.sheets if si["code"] and si["code"].endswith("СБ") and si["n"] == 1), None)
    head_top = zd0 + (d1 - d0) + ST.SCREW["head_k"] if STI else None   # головки винтов диска на FR4 вне меди диска
    C.head_top = head_top
    if sb and STI:                                         # зазоры задают покупные стойки: размеры справочные
        tx = {t["t"] for t in sb[1]}
        need_ = (("зазор под платой шляпы (длина стоек)", "%s*" % fm(g1, 2)),
                 ("зазор под платой диска (длина стоек)", "%s*" % fm(g2, 2)),
                 ("полная высота", "%s*" % fm(zdc, 2)), ("высота до верха головок винтов", "%s*" % fm(head_top, 2)))
        for what, s in need_:
            (S.ok if s in tx else S.bad)(g, "сборочный чертёж: %s %s" % (what, s if s in tx else "нет %s" % s))
        hit = [t for t in tx if re.fullmatch(r"\d+(?:,\d+)?\*", t)]
        sizes = {fm(C.bl[1][3][1] - C.bl[1][3][0]) + "*"} | {s for _, s in need_}
        (S.ok if set(hit) <= sizes else S.bad)(g, "сборочный чертёж: справочные размеры %s (ожидались %s)" % (
            sorted(set(hit)), sorted(sizes)))
        tol_ = [t for t in tx if re.fullmatch(r"\d+(?:,\d+)?±\d+(?:,\d+)?", t) and
                num(t.split("±")[0]) in (round(g1, 2), round(g2, 2))]
        (S.ok if not tol_ else S.bad)(g, "сборочный чертёж: зазоры без допуска (их задают покупные стойки)%s" % (
            "" if not tol_ else ", есть %s" % tol_))
    elif sb:
        tx = {t["t"] for t in sb[1]}
        for what, s in (("зазор под платой шляпы", "%s±" % fm(g1, 2)), ("зазор под платой диска", "%s±" % fm(g2, 2)),
                        ("полная высота", "%s*" % fm(zdc, 2))):
            hit = [t for t in tx if t.startswith(s)]
            (S.ok if hit else S.bad)(g, "сборочный чертёж: %s %s" % (what, hit[0] if hit else "нет %s..." % s))
        hit = [t for t in tx if re.fullmatch(r"\d+(?:,\d+)?\*", t) and t != "%s*" % fm(zdc, 2)]
        sizes = {fm(C.bl[1][3][1] - C.bl[1][3][0]) + "*"}
        (S.ok if set(hit) <= sizes else S.bad)(g, "сборочный чертёж, вид сверху: размеры %s (плата шляпы %s)" % (
            sorted(set(hit)), sorted(sizes)))
    sb2 = next(((p, tx, si) for p, tx, si in C.sheets if si["code"] and si["code"].endswith("СБ") and si["n"] == 2), None)
    if sb2:
        exp = "%s±0,2" % fm(float(P_.get("g_port", 0.5)))
        (S.ok if any(t["t"] == exp for t in sb2[1]) else S.bad)(g, "выносной элемент Б: зазор ввода %s" % exp)
    # листы деталей
    parts = {}
    for p, tx, si in C.sheets:
        parts[low(si["name"])] = (p, [t["t"] for t in tx], si)
    for nm, L in Lp.items():
        it = parts.get(low(nm))
        if not it:
            S.bad(g, "нет листа детали «%s»" % nm)
            continue
        txs = it[1]
        S.eq(g, "%s: длина" % nm, next((t for t in txs if re.fullmatch(r"\d+(?:,\d+)?±0,1", t)), None), "%s±0,1" % fm(L))
        if STI:                                            # отрезок проволоки: диаметр даёт материал, он справочный
            ds = {t[1:-1] for t in txs if re.fullmatch(r"⌀\d+(?:,\d+)?\*", t)}
            S.eq(g, "%s: диаметр справочный (по проволоке)" % nm, sorted(ds), sorted(pin_d.get(nm, set())))
            dt_ = sorted(t for t in txs if re.fullmatch(r"⌀\d+(?:,\d+)?±\d+(?:,\d+)?", t))
            (S.ok if not dt_ else S.bad)(g, "%s: диаметр без допуска точения%s" % (nm, "" if not dt_ else ", есть %s" % dt_))
            exp_m = D.wire_mat(num(sorted(pin_d.get(nm, {"0"}))[0]))
            S.eq(g, "%s: материал (проволока ГОСТ 1066-90 по диаметру)" % nm, it[2]["mat"], exp_m)
        else:
            ds = {t[1:].split("±")[0] for t in txs if re.fullmatch(r"⌀\d+(?:,\d+)?±0,02", t)}
            S.eq(g, "%s: диаметр" % nm, sorted(ds), sorted(pin_d.get(nm, set())))
            (S.ok if "Латунь" in it[2]["mat"] else S.bad)(g, "%s: материал «%s»" % (nm, it[2]["mat"]))
    if STI:                                                # втулок в исполнении на стойках нет
        sl_ = sorted(k for k in parts if "втулк" in k)
        (S.ok if not sl_ else S.bad)(g, "листов втулок нет (зазоры задают покупные стойки)%s" % (
            "" if not sl_ else ", есть %s" % sl_))
    for nm, gap, tol in (() if STI else (("Втулка шляпы", g1, D.SL_TOL["sl_hat"]), ("Втулка диска", g2, D.SL_TOL["sl_disk"]))):
        it = parts.get(low(nm))
        if not it:
            S.bad(g, "нет листа детали «%s»" % nm)
            continue
        S.eq(g, "%s: длина равна зазору модели" % nm,
             next((t for t in it[1] if re.fullmatch(r"\d+,\d+±0,\d+", t)), None), "%s±%s" % (fm(gap, 2), fm(tol)))
        S.eq(g, "%s: материал (параметр SL_MAT генератора чертежей)" % nm, it[2]["mat"], D.SL_MAT["name"])
    it = parts.get("прокладка")
    if it:
        fh = [t for t in it[1] if re.fullmatch(r"⌀\d+(?:,\d+)?±0,2", t)]
        C.film_hole = num(fh[0][1:].split("±")[0]) if fh else None
        S.eq(g, "прокладка: размеры", sorted({t for t in it[1] if re.fullmatch(r"\d+(?:,\d+)?±0,5", t)}),
             sorted({"%s±0,5" % fm(float(P_["Lp"])), "%s±0,5" % fm(float(P_["Wp"]))}))
        bas = sorted(C.d2.glob("*_build_CST2024.bas"))
        if bas and C.film_hole and ga_model > 1e-9:          # воздушный зазор модели: плёнка шагом useFilm макроса
            bt = bas[0].read_text(encoding="ascii", errors="replace")
            mm = re.search(r'\.Name ""FilmHole"".*?\.OuterRadius ""([\d.]+)""', bt, re.S)
            S.close(g, "отверстие прокладки: макрос CST (useFilm) и чертёж", 2 * float(mm.group(1)) if mm else None,
                    C.film_hole, 1e-6)
    # паспорт: раздел 2 и состав против модели и чертежей
    T = C.T
    ng = lambda v: fm(v, 3)                                 # noqa: E731
    for what, s in (("зазор 1", "Воздушный зазор 1 %s " % ng(g1)), ("зазор 2", "Воздушный зазор 2 %s " % ng(g2)),
                    ("плата шляпы z", "z от %s до %s" % (ng(ga + tp + h0), ng(ga + tp + h1))),
                    ("плата диска z", "z от %s до %s" % (ng(ga + tp + d0), ng(ga + tp + d1))),
                    ("высота по чертежу", "%s по сборочному чертежу" % fm(zdc, 2)),
                    ("высота модели", "Полная высота %s над гранью" % nf(float(C.m.get("h_ant", 0)), 1))):
        (S.ok if s in T else S.bad)(g, "паспорт, раздел 2: %s «%s»" % (what, s))
    for c in sorted({(round(2 * rad, 3), cut) for L in circ.values() for _, _, rad, cut in L}):
        s = "⌀%s" % ng(c[0])
        (S.ok if s in T else S.bad)(g, "паспорт, раздел 2: %s %s" % ("окно" if c[1] else "медь", s))
    for nm, L in Lp.items():
        ds = sorted(pin_d.get(nm, []))
        s = "⌀%s × %s" % (ds[0] if ds else "?", fm(L))
        m4 = re.search(r"\s%s\s+МГТУ\.\S+\s+\d+ шт\.\s+(⌀\d+(?:,\d+)? × \d+(?:,\d+)?)" % re.escape(nm), T)
        S.eq(g, "паспорт, состав: %s" % nm, m4.group(1) if m4 else None, s)
    for nm, gap in (() if STI else (("Втулка шляпы", g1), ("Втулка диска", g2))):
        m4 = re.search(r"\s%s\s+МГТУ\.\S+\s+\d+ шт\.\s+⌀[\d,]+ × ([\d,]+), отверстие" % nm, T)
        S.eq(g, "паспорт, состав: %s длина" % nm, m4.group(1) if m4 else None, fm(gap, 2))
    if getattr(C, "film_hole", None):
        (S.ok if "отверстие ⌀%s под кабель" % fm(C.film_hole) in T else S.bad)(g, "паспорт: отверстие прокладки ⌀%s"
                                                                                  % fm(C.film_hole))
    cab = "наружный ⌀%s мм (по сборочному чертежу), отверстие нижней платы ⌀%s" % (fm(D.CAB["od"]), fm(C.cab_hole))
    (S.ok if cab in T else S.bad)(g, "паспорт: кабель ⌀%s в отверстии ⌀%s" % (fm(D.CAB["od"]), fm(C.cab_hole)))
    # README плат: размер и отверстия
    for (key, bk), (_, zb, ztop, (x1, x2, y1, y2)) in zip(BOARDS, C.bl):
        f = C.d1 / key / "README.txt"
        if not f.exists():
            continue
        t = f.read_text(encoding="utf-8")
        s = "Размер %s x %s мм" % (nf(x2 - x1, 2), nf(y2 - y1, 2))
        (S.ok if s in t else S.bad)(g, "%s\\README.txt: %s" % (key, s))
        rows = re.findall(r"^\s+([\d,]+)\s{2,}.*?\s(-?[\d,]+); (-?[\d,]+)\s{2,}", t, re.M)
        got = sorted((num(x), num(y), num(d)) for d, x, y in rows)
        S.eq(g, "%s\\README.txt: таблица отверстий как в модели" % key,
             sorted(tuple(round(v, 3) + 0.0 for v in q) for q in got),
             sorted(tuple(round(v, 3) + 0.0 for v in q) for q in expected_holes(P_, C.bl, C.hole_rule, C.cab_hole)[bk]))
    # 02_CST README
    f = C.d2 / "README.txt"
    if f.exists():
        t = flat(f.read_text(encoding="utf-8"))
        wl = "%s × %s × %s мм" % (fm(C.bl[0][3][1] - C.bl[0][3][0]), fm(C.bl[0][3][3] - C.bl[0][3][2]), fm(tp_model))
        for s in (("одним слоем " + wl) if FI and not FI.get("problems") else ("FR4 " + wl),
                  "низ на высоте %s мм (воздух %s мм" % (ng(ga + tp + h0), ng(g1)),
                  "низ на высоте %s мм (воздух %s мм" % (ng(ga + tp + d0), ng(g2))):
            (S.ok if s in t else S.bad)(g, "02_CST README: «%s»" % s)
    # наглядный комплект: размеры
    if C.pdf and "Наглядный_чертёж.pdf" in C.pdf:
        pg = C.pdf["Наглядный_чертёж.pdf"]
        t2 = flat(pg[1]["text"]) if len(pg) > 1 else ""
        for s in ("%s всего от грани" % fm(zdc, 2), "%s зазор" % fm(g1, 2), "%s зазор" % fm(g2, 2)):
            (S.ok if s in t2 else S.bad)(g, "наглядный лист 2: «%s»" % s)
        seen = set()
        hb = next((b for b in C.bl if b[0] == "hat"), None)   # окно питания шляпы: вырез в точке питания (у F1 окна
        fwx = float(C.P.get("xf", 0)) - ((hb[3][0] + hb[3][1]) / 2 if hb else 0.0)   # колец больше окна питания,
        fwy = float(C.P.get("yf", 0)) - ((hb[3][2] + hb[3][3]) / 2 if hb else 0.0)   # наибольшим его не найти)
        sxy = {(round(x, 4), round(y, 4)) for x, y in STI["levels"]["hat"]["xy"]} if STI else set()
        for bk, L in circ.items():
            for x, y, rad, cut in L:
                s = "⌀%s" % fm(2 * rad)
                if bk == "bot" or (bk == "hat" and cut and abs(x - fwx) < 1e-6 and abs(y - fwy) < 1e-6) or (bk, s) in seen:
                    continue                               # окно питания шляпы на наглядном листе не подписано
                if bk == "hat" and cut and (round(x, 4), round(y, 4)) in sxy:
                    continue                               # окна под винты стоек тоже (они на листах ЕСКД платы шляпы)
                seen.add((bk, s))
                (S.ok if s in t2 else S.bad)(g, "наглядный лист 2: %s на плате %s" % (
                    s, {"hat": "шляпы", "disk": "диска"}.get(bk, bk)))
        vis = getattr(C, "vis1", {})
        for nm, L in Lp.items():
            ds = sorted(pin_d.get(nm, []))
            s = "%s ⌀%s×%s" % (nm, ds[0] if ds else "?", fm(L))
            row = next((v for v in vis.values() if v.get("Что", "").startswith(nm)), None)
            (S.ok if row and row["Что"].startswith(s) else S.bad)(g, "наглядный лист 1: «%s»" % s)
        for nm, gap in (() if STI else (("Втулка шляпы", g1), ("Втулка диска", g2))):
            row = next((v for v in vis.values() if v.get("Что", "").startswith(nm)), None)
            (S.ok if row and row["Что"].endswith("×%s" % fm(gap, 2)) else S.bad)(
                g, "наглядный лист 1: %s длиной %s" % (nm, fm(gap, 2)))
        if STI:                                            # стойки на наглядных листах: длины, число, вне разреза
            for k_, gap in (("st_hat", g1), ("st_disk", g2)):
                lv = STI["levels"]["hat" if k_ == "st_hat" else "disk"]
                s = "Стойка %s×%s %s" % (ST.STANDOFF["thread"], fm(gap, 2), ST.STANDOFF["kind"])
                row = (vis or {}).get(int(C.pos[k_]))
                ok_ = bool(row) and row.get("Что", "").startswith(s) and row.get("Сколько") == str(lv["n"])
                (S.ok if ok_ else S.bad)(g, "наглядный лист 1, поз. %d: «%s», %d шт." % (C.pos[k_], s, lv["n"]))
                s2 = "%s зазор (стойки %d вне разреза)" % (fm(gap, 2), C.pos[k_])
                (S.ok if s2 in t2 else S.bad)(g, "наглядный лист 2: «%s»" % s2)
            row = (vis or {}).get(int(C.pos["screw"]))
            s = "Винт %s×%s" % (ST.SCREW["thread"], fm(STI["screw"]["L"]))
            ok_ = bool(row) and row.get("Что", "").startswith(s) and row.get("Сколько") == str(STI["screw"]["n"])
            (S.ok if ok_ else S.bad)(g, "наглядный лист 1, поз. %d: «%s», %d шт." % (C.pos["screw"], s, STI["screw"]["n"]))


# ---------------------------------------------------------------------------- 3а. реальный стек, маска и лак, фольга
def sheet_text(C, code):
    """Все надписи листов документа с этим обозначением одной строкой (как check_dimensions)."""
    return flat(" ".join(t["t"] for p, tx, si in C.sheets if si["code"] == code for t in tx))


def sb_tt_text(C):
    """ТТ первого листа сборочного чертежа одной строкой (колонка пунктов шрифтом 2,5, как check_order)."""
    sb1 = next((tx for p, tx, si in C.sheets if si["code"] and si["code"].endswith("СБ") and si["n"] == 1), None)
    if not sb1:
        return ""
    first = [t for t in sb1 if t["t"].startswith("1. ") and abs(t["h"] - 2.5) < 0.1]
    if not first:
        return ""
    xt = first[0]["x"]
    return flat(" ".join(t["t"] for t in sorted([t for t in sb1 if abs(t["x"] - xt) < 0.5 and abs(t["h"] - 2.5) < 0.1],
                                                key=lambda t: -t["y"])))


def check_film(C, S):
    """Реальный стек под нижней платой (params.film, pkg\\set_film.py): в модели нижняя плата и прокладка одним слоем,
    изготавливаются плата t_board и прокладка t. Сверяется: описание против модели, заказ и README плат, чертёж платы,
    состав СБ, ТТ СБ (без воздушной прослойки), чертёж прокладки, макрос и README 02_CST (слой модели, без useFilm),
    паспорт, наглядный комплект и README 03_Чертежи. Без film замечание, если под нижней платой нет зазора. Всегда:
    запрет маски и лака у кольцевых зазоров на чертежах плат шляпы и диска, фольга на чертежах и в заказе, медь модели
    в паспорте."""
    g, gt, D = "размеры", "тексты", C.D
    P = C.P
    import gen_pcb as GP
    FI = SF.info(P)
    zr = (C.d1 / "ЗАКАЗ_README.txt").read_text(encoding="utf-8") if (C.d1 / "ЗАКАЗ_README.txt").exists() else ""
    r1 = (C.d1 / "P1_GND" / "README.txt").read_text(encoding="utf-8") if (C.d1 / "P1_GND" / "README.txt").exists() else ""
    rd = (C.d3 / "README.txt").read_text(encoding="utf-8") if (C.d3 / "README.txt").exists() else ""
    rc = (C.d2 / "README.txt").read_text(encoding="utf-8") if (C.d2 / "README.txt").exists() else ""
    bas = sorted(C.d2.glob("*_build_CST2024.bas"))
    bt = bas[0].read_text(encoding="ascii", errors="replace") if bas else ""
    code = {k: next((r["code"] for r in getattr(C, "sb", []) if "плат" in low(r["name"]) and w in low(r["name"])), None)
            for k, w in (("bot", "нижн"), ("hat", "шляп"), ("disk", "диск"))}
    code["film"] = next((r["code"] for r in getattr(C, "sb", []) if "прокладк" in low(r["name"])), None)
    T = C.T
    if FI is None:
        if float(P.get("g_air", 0) or 0) <= 1e-9:
            S.warn(gt, "под нижней платой в модели нет зазора, а описания плёнки params.film нет: если плата и плёнка "
                       "посчитаны одним слоем, описать стек утилитой pkg\\set_film.py, иначе плата изготавливается "
                       "толщиной слоя модели и прокладка без толщины")
    else:
        pr = FI.get("problems") or []
        (S.ok if not pr else S.bad)(g, "params.film сходится с моделью%s" % (
            (": " + SF.describe(FI)) if not pr else ": " + "; ".join(pr)))
    if FI and not FI.get("problems"):
        tb, tf, teq = FI["t_board"], FI["t"], FI["t_eq"]
        # 01_Gerber: плата t_board в заказе и README нижней платы, прокладка t
        ordr = GP.order_thickness(tb)[0]
        (S.ok if ("P1_GND: %s." % ordr) in zr else S.bad)(g, "ЗАКАЗ_README: нижняя плата «%s»" % ordr)
        (S.ok if ("Материал %s." % ordr) in r1 else S.bad)(g, "P1_GND\\README.txt: материал «%s»" % ordr)
        s_ = "через прокладку из полиимидной плёнки %s мм" % GP.fs(tf, 2)
        (S.ok if s_ in flat(zr) and s_ in flat(r1) else S.bad)(g, "01_Gerber: «%s» в заказе и README нижней платы" % s_)
        # чертёж нижней платы: материал по ряду для t_board, полная форма в ТТ
        tx = sheet_text(C, code["bot"])
        full = D.fr4_text(tb)
        (S.ok if flat(full) in tx else S.bad)(g, "чертёж нижней платы, ТТ: «%s»" % full)
        # состав СБ: прокладка поз. 10 с толщиной плёнки
        row = next((r for r in getattr(C, "sb", []) if "прокладк" in low(r["name"])), None)
        S.eq(g, "таблица состава СБ: прокладка, примечание", row["note"] if row else None, "плёнка %s мм" % fm(tf))
        # ТТ СБ: прилегание без воздушной прослойки
        (S.ok if flat(D.film_tt_for(P)) in sb_tt_text(C) else S.bad)(gt, "ТТ сборочного чертежа: прокладка клеится "
                                                                        "или прижимается без воздушной прослойки")
        # чертёж прокладки: материал, толщина и ε плёнки
        it = next(((p, tx_, si) for p, tx_, si in C.sheets if si["code"] == code["film"]), None)
        if it:
            S.eq(g, "чертёж прокладки: графа «Материал»", it[2]["mat"], D.film_mat(dict(t=tf, mat=FI["mat"]), short=True))
            tt_ = sheet_text(C, code["film"])
            for s_ in ("толщиной %s мм" % fm(tf), "проницаемость плёнки %s" % fm(FI["eps"], 2)):
                (S.ok if s_ in tt_ else S.bad)(g, "чертёж прокладки, ТТ: «%s»" % s_)
        else:
            S.bad(g, "нет чертежа прокладки %s" % code["film"])
        # макрос: слой модели как посчитан, плёнки шагом useFilm нет
        if bt:
            (S.ok if "useFilm" not in bt else S.bad)(g, "макрос: шага useFilm нет (прокладка уже в слое модели)")
            mz = re.search(r'\.Name ""Sub"".*?\.Zrange ""([-\d.eE]+)"", ""([-\d.eE]+)""', bt, re.S)
            ok_ = bool(mz) and abs(float(mz.group(1)) - 0.0) < 1e-9 and abs(float(mz.group(2)) - teq) < 1e-9
            (S.ok if ok_ else S.bad)(g, "макрос: слой нижней платы с прокладкой z от 0 до %s (%s)" % (
                fm(teq), "%s...%s" % (mz.group(1), mz.group(2)) if mz else "нет"))
            me = re.search(r'\.Name ""FR4"".*?\.Epsilon ""([\d.eE+-]+)"".*?\.TanD ""([\d.eE+-]+)""', bt, re.S)
            ok_ = bool(me) and abs(float(me.group(1)) - FI["eps_eq"]) <= SF.TOL_EPS and \
                abs(float(me.group(2)) - FI["tand_eq"]) <= SF.TOL_TAND
            (S.ok if ok_ else S.bad)(g, "макрос: материал слоя FR4 ε %s, tgδ %s (по плате и плёнке %s, %s)" % (
                me.group(1) if me else "-", me.group(2) if me else "-", fm(FI["eps_eq"], 4), fm(FI["tand_eq"], 5)))
            hdr = flat(" ".join(ln[1:].strip() for ln in bt.splitlines() if ln.startswith("'")))  # строки переносятся
            ok_ = ("on the gasket %s" % (code["film"] or "-").replace("МГТУ", "MGTU")) in hdr and \
                "as one equivalent layer" in hdr and "exact for the field normal to the board" in hdr
            (S.ok if ok_ else S.bad)(gt, "заголовок макроса: нижняя плата и прокладка одним эквивалентным слоем")
        # README 02_CST: состав слоя и почему так можно
        t2 = flat(rc)
        for s_ in ("плата FR4 %s мм" % fm(tb), "прокладке из полиимида %s мм" % fm(tf),
                   "одним слоем %s × %s × %s мм" % (fm(float(P["Lp"])), fm(float(P["Wp"])), fm(teq)),
                   "с ε %s" % fm(FI["eps_eq"]), "точно для поля, нормального к плате"):
            (S.ok if s_ in t2 else S.bad)(gt, "02_CST README: «%s»" % s_)
        # паспорт: реальный стек, модель одним слоем, без воздуха
        for s_ in ("Прокладка %s %s под всей нижней платой" % (str(FI["mat"]).capitalize(), fm(tf)),
                   "FR4 %s (ε %s" % (fm(tb), nf(FI["eps_board"], 1)),
                   "одним слоем %s от 0 до %s с ε %s" % (fm(teq), fm(C.zt), fm(FI["eps_eq"])),
                   "воздушная прослойка недопустима", "ОТЧЁТ_FD.md, разд. 6.3"):
            (S.ok if s_ in T else S.bad)(gt, "паспорт: «%s»" % s_)
        bad_ = [s_ for s_ in ("в модели воздушный зазор", "заменена воздушным зазором") if s_ in T]
        (S.ok if not bad_ else S.bad)(gt, "паспорт: нет «воздушного зазора» вместо прокладки%s" % (
            "" if not bad_ else ", есть %s" % bad_))
        # наглядный комплект и README 03_Чертежи
        if C.pdf and "Наглядный_чертёж.pdf" in C.pdf:
            pg = C.pdf["Наглядный_чертёж.pdf"]
            v = (getattr(C, "vis1", {}) or {}).get(int(row["pos"])) if row else None
            S.eq(g, "наглядный лист 1, прокладка: из чего", (v or {}).get("Из чего"),
                 D.film_mat(dict(t=tf, mat=FI["mat"])))
            t2v = flat(pg[1]["text"]) if len(pg) > 1 else ""
            s_ = "одним слоем %s мм" % fm(teq)
            (S.ok if s_ in t2v else S.bad)(gt, "наглядный лист 2: «%s»" % s_)
        s_ = "Изготавливаются плата FR4 %s мм" % fm(tb)
        (S.ok if s_ in flat(rd) else S.bad)(gt, "README 03_Чертежи: «%s»" % s_)
    # маска и лак над кольцевыми зазорами (платы шляпы и диска)
    circ = copper_circles(P, C.bl)
    for bk in ("hat", "disk"):
        rings = any((not c[3]) and w[3] and abs(w[0] - c[0]) < 1e-6 and abs(w[1] - c[1]) < 1e-6 and w[2] > c[2]
                    for c in circ.get(bk, []) for w in circ.get(bk, []))
        if not rings or not code.get(bk):
            continue
        tx = sheet_text(C, code[bk])
        ok_ = ("влагозащитный лак над кольцевыми зазорами" in tx and
               ("в кольце шириной %s мм вокруг каждого зазора" % fm(D.MASK_KEEP)) in tx)
        (S.ok if ok_ else S.bad)(gt, "чертёж платы %s, ТТ: маска и лак над кольцевыми зазорами и в кольце %s мм вокруг "
                                     "них запрещены" % ({"hat": "шляпы", "disk": "диска"}[bk], fm(D.MASK_KEEP)))
    # фольга: на чертежах плат и в заказе по правилу генератора чертежей, медь модели в паспорте как в params
    foil = fm(1000 * D.T_CU, 1)
    for bk in ("bot", "hat", "disk"):
        if code.get(bk):
            (S.ok if ("фольгой медной %s мкм" % foil) in sheet_text(C, code[bk]) else S.bad)(
                g, "чертёж платы %s: фольга %s мкм" % ({"bot": "нижней", "hat": "шляпы", "disk": "диска"}[bk], foil))
    (S.ok if ("Фольга %s мкм" % foil) in zr else S.bad)(g, "ЗАКАЗ_README: фольга %s мкм" % foil)
    tcu = float(P.get("t_cu", 0.035))
    s_ = "по модели (медь %s мкм)" % fm(1000 * tcu, 1)
    (S.ok if s_ in T else S.bad)(g, "паспорт: медь модели «%s» (t_cu %s)" % (s_, fm(tcu)))
    if abs(tcu - D.T_CU) < 1e-9:                            # медь модели как фольга изделия
        bad_ = [s_ for s_ in ("медь 35 мкм", "в модели 0,035") if s_ in T or s_ in flat(rd)]
        (S.ok if not bad_ else S.bad)(g, "фольга %s мкм как в модели: в паспорте и README 03_Чертежи нет 35 мкм%s" % (
            foil, "" if not bad_ else ", есть %s" % bad_))


# ---------------------------------------------------------------------------- 3б. исполнение на покупных стойках
def check_stands(C, S):
    """Исполнение на покупных стойках (params._fs, pkg\\stands.py). Стойки, винты и кабель в «Прочих изделиях» таблицы
    состава без обозначений (длины по зазорам модели, размер под ключ, число), длина винта по правилу (в резьбе стойки
    не меньше SCREW_ENGAGE_MIN, до нижнего торца стойки не меньше SCREW_MARGIN) по уровням модели, отверстия под винты
    в заказе, паспорт (раздел 2, состав, высота до головок, полиамид, сухой и влажный полиамид одной строкой), макрос
    (полиамид, число его тел, окна меди шляпы под винты модели), README 02_CST и 03_Чертежи, нет втулок и калибров."""
    STI = C.STI
    if not STI or STI["problems"]:
        return
    g, gt, D = "размеры", "тексты", C.D
    lv = STI["levels"]
    (_, _, _, _), (_, h0, h1, _), (_, d0, d1, _) = C.bl
    tcu = float(C.P.get("t_cu", 0.035))
    g1, g2 = (C.exp["g1"], C.exp["g2"]) if hasattr(C, "exp") else (STI["gap1"], STI["gap2"])
    # ---- винт: одна длина на оба уровня по уровням модели (своим счётом)
    cm = copper_circles(C.P, C.bl)
    r_disk = max([r for _, _, r, cut in cm.get("disk", []) if not cut] or [0.0])
    hr = 0.5 * ST.SCREW["head_d"]
    on_cu = all(math.hypot(x, y) - hr < r_disk for x, y in lv["disk"]["xy"])
    off_cu = all(math.hypot(x, y) - hr > r_disk for x, y in lv["disk"]["xy"])
    (S.ok if off_cu else S.bad)(g, "головки винтов платы диска вне меди диска (⌀%s), под ними только FR4" % fm(2 * r_disk))
    plate = {"hat": (h1 - h0) + tcu, "disk": (d1 - d0) + (tcu if on_cu else 0.0)}
    Lst = {"hat": g1, "disk": g2}
    lim = min(Lst[k] + plate[k] - ST.SCREW_MARGIN for k in Lst)
    cand = [x for x in ST.SCREW["lengths"] if x <= lim + 1e-9]
    Ls = float(max(cand)) if cand else None
    S.eq(g, "винт: длина М3×%s (наибольшая из ряда, конец не ближе %s мм к торцу стойки)" % (
        fm(Ls) if Ls else "-", fm(ST.SCREW_MARGIN)), fm(STI["screw"]["L"] or 0), fm(Ls or 0))
    for k in ("hat", "disk"):
        eng = (Ls or 0) - plate[k]
        (S.ok if eng >= ST.SCREW_ENGAGE_MIN - 1e-9 else S.bad)(
            g, "винт в резьбе стойки %s мм на %s мм (не меньше %s)" % (fm(Lst[k], 2), fm(eng, 2), fm(ST.SCREW_ENGAGE_MIN)))
    # ---- таблица состава: прочие изделия без обозначений
    rows = getattr(C, "sb_all", []) or []
    names = [low(r["name"]) for r in rows]
    i0 = next((k for k, n in enumerate(names) if n == "прочие изделия"), None)
    i1 = next((k for k, n in enumerate(names) if n == "материалы"), None)
    buy = [r for r in rows[(i0 or 0) + 1:i1] if r["pos"]] if i0 is not None and i1 is not None and i0 < i1 else []
    (S.ok if buy else S.bad)(g, "таблица состава СБ: раздел «Прочие изделия» (%d позиций)" % len(buy))
    nsc = lv["hat"]["n"] + lv["disk"]["n"]
    exp_ = [("st_hat", "Стойка %s×%s %s, ПА66, под ключ %s" % (ST.STANDOFF["thread"], fm(g1, 2), ST.STANDOFF["kind"],
                                                             fm(lv["hat"]["s"], 2)), lv["hat"]["n"]),
            ("st_disk", "Стойка %s×%s %s, ПА66, под ключ %s" % (ST.STANDOFF["thread"], fm(g2, 2), ST.STANDOFF["kind"],
                                                              fm(lv["disk"]["s"], 2)), lv["disk"]["n"]),
            ("screw", "Винт %s×%s с цилиндрической головкой, ПА66" % (ST.SCREW["thread"], fm(Ls or 0)), nsc),
            ("cable", "Кабель радиочастотный 50 Ом ⌀%s (типа RG-316)" % fm(D.CAB["od"]), 1)]
    for key, nm, n in exp_:
        r = next((r for r in buy if r["pos"] == str(C.pos[key])), None)
        ok_ = bool(r) and r["name"] == nm and not r["code"] and r["qty"] == str(n)
        (S.ok if ok_ else S.bad)(g, "таблица состава СБ, прочие изделия, поз. %d: «%s», %d шт., без обозначения%s" % (
            C.pos[key], nm, n, "" if ok_ else ", в таблице %s" % (
                "«%s», %s шт., «%s»" % (r["name"], r["qty"], r["code"]) if r else "нет")))
        if key in ("st_hat", "st_disk") and r:
            ex = ST.STANDOFF["example"].get(round(Lst["hat" if key == "st_hat" else "disk"], 3))
            S.eq(g, "таблица состава СБ, поз. %d: пример покупной стойки в примечании" % C.pos[key], r["note"], ex or "")
    extra = [r["name"] for r in buy if r["pos"] not in {str(C.pos[k]) for k, _, _ in exp_}]
    (S.ok if not extra else S.bad)(g, "прочие изделия: лишних нет%s" % ("" if not extra else ", есть %s" % extra))
    det = [r for r in rows[:i0 or 0] if r["pos"]]
    (S.ok if all(r["code"] for r in det) else S.bad)(g, "таблица состава СБ: у деталей обозначения есть (%d)" % len(det))
    sl_ = [r["name"] for r in rows if "втулк" in low(r["name"])]
    (S.ok if not sl_ else S.bad)(g, "таблица состава СБ: втулок нет%s" % ("" if not sl_ else ", есть %s" % sl_))
    # ---- паспорт
    T = C.T
    sec2 = flat(pas_section(C.pas, "КОНСТРУКЦИЯ"))
    for k, nm in (("hat", "шляпы"), ("disk", "диска")):
        x_, y_ = lv[k]["xy"][0]
        s_ = "%d отверстия ⌀%s под винты стоек в точках (±%s; ±%s)" % (lv[k]["n"], fm(ST.DRILL), fm(abs(x_)), fm(abs(y_)))
        (S.ok if s_ in sec2 else S.bad)(g, "паспорт, раздел 2: «%s»" % s_)
        s_ = "Стойки %s %d шт. покупные шестигранные %s×%s %s из полиамида ПА66 под ключ %s в точках (±%s; ±%s)" % (
            nm, lv[k]["n"], ST.STANDOFF["thread"], fm(Lst[k], 2), ST.STANDOFF["kind"], fm(lv[k]["s"], 2),
            fm(abs(x_)), fm(abs(y_)))
        (S.ok if s_ in sec2 else S.bad)(g, "паспорт, раздел 2: «%s»" % s_)
    cw = C.cu_win or {}
    s_ = "окна в меди шляпы вокруг них ⌀%s (в модели ⌀%s" % (fm(cw.get("d_cu") or 0), fm(cw.get("d_model") or 0))
    (S.ok if s_ in sec2 else S.bad)(g, "паспорт, раздел 2: «%s»" % s_)
    s_ = "до верха головок винтов на плате диска %s по сборочному чертежу" % fm(C.head_top or 0, 2)
    (S.ok if s_ in sec2 else S.bad)(g, "паспорт, раздел 2: «%s»" % s_)
    ny = STI["nylon"]
    s_ = "ε %s, tgδ %s (обычная влажность)" % (nf(ny["eps"], 1), fm(ny["tand"], 3))
    (S.ok if s_ in T else S.bad)(gt, "паспорт: полиамид в модели «%s»" % s_)
    k_ = T.count("сухой и влажный полиамид не считались")
    (S.ok if k_ == 1 else S.bad)(gt, "паспорт: сухой и влажный полиамид не считались, одной строкой (%d раз)" % k_)
    sec4 = flat(pas_section(C.pas, "СОСТАВ"))
    for key, nm, n in exp_[:3]:
        s_ = "%d %s покупное %d шт." % (C.pos[key], nm, n)
        (S.ok if s_ in sec4 else S.bad)(g, "паспорт, состав: «%s»" % s_)
    sec5 = flat(pas_section(C.pas, "СБОРКА"))
    rd_g = [("01_Gerber\\%s" % p_.relative_to(C.d1), p_.read_text(encoding="utf-8")) for p_ in sorted(C.d1.rglob("*.txt"))]
    bad_ = [w for w, txt in [("раздел 4", sec4), ("раздел 5", sec5), ("раздел 6", flat(pas_section(C.pas, "КОНТРОЛЬ"))),
                             ("раздел 7", flat(pas_section(C.pas, "ПОДГОНКА"))), ("ТТ сборочного чертежа", sb_tt_text(C))]
            + rd_g if "втулк" in low(txt)]
    (S.ok if not bad_ else S.bad)(gt, "нет втулок в составе, сборке, контроле, подгонке, ТТ и текстах 01_Gerber (%d)%s" % (
        len(rd_g), "" if not bad_ else ", есть: %s" % ", ".join(bad_)))
    cal = [m_.group(0) for m_ in re.finditer(r"калибр\w*", low(sec5))]
    (S.ok if cal == ["калибров"] and "зазоры задают покупные стойки" in sec5 else S.bad)(
        gt, "паспорт, оснастка: калибров зазоров нет, зазоры задают покупные стойки (%s)" % (", ".join(cal) or "-"))
    for k, nm in (("hat", "шляпы"), ("disk", "диска")):
        s_ = "Стойки %s (поз. %d, %d шт.) привернуть" % (nm, C.pos["st_" + k], lv[k]["n"])
        (S.ok if s_ in sec5 else S.bad)(gt, "паспорт, сборка: «%s»" % s_)
    # ---- заказ плат, README чертежей и 02_CST
    zr = flat((C.d1 / "ЗАКАЗ_README.txt").read_text(encoding="utf-8")) if (C.d1 / "ЗАКАЗ_README.txt").exists() else ""
    s_ = "Отверстия ⌀%s под винты стоек (P2_HAT, P3_DISK) не паяются, медь вокруг них отступает от края отверстия на %s мм" \
        % (fm(ST.DRILL), fm(ST.CLR_NPTH))
    (S.ok if s_ in zr else S.bad)(g, "ЗАКАЗ_README: «%s»" % s_)
    rd = flat((C.d3 / "README.txt").read_text(encoding="utf-8")) if (C.d3 / "README.txt").exists() else ""
    for s_ in ("Калибры зазоров не нужны", "Стойки, винты и кабель покупные, чертежей на них нет",
               "до верха головок винтов на плате диска %s мм" % fm(C.head_top or 0, 2)):
        (S.ok if s_ in rd else S.bad)(gt, "README 03_Чертежи: «%s»" % s_)
    rc = flat((C.d2 / "README.txt").read_text(encoding="utf-8")) if (C.d2 / "README.txt").exists() else ""
    for s_ in ("4 стойки длиной %s мм" % fm(g1, 2), "4 стойки длиной %s мм" % fm(g2, 2), "в макросе %s" % ST.NYLON_CST,
               "4 окна ⌀%s мм под винты стоек" % fm(cw.get("d_model") or 0)):
        (S.ok if s_ in rc else S.bad)(gt, "02_CST README: «%s»" % s_)
    # ---- макрос: полиамид, тела из него, окна меди шляпы под винты
    bas = sorted(C.d2.glob("*_build_CST2024.bas"))
    if not bas:
        S.bad(g, "макрос: нет файла")
        return
    bt = bas[0].read_text(encoding="ascii", errors="replace")
    me = re.search(r'\.Name ""%s"".*?\.Epsilon ""([\d.eE+-]+)"".*?\.TanD ""([\d.eE+-]+)""' % ST.NYLON_CST, bt, re.S)
    ok_ = bool(me) and abs(float(me.group(1)) - ny["eps"]) < 1e-6 and abs(float(me.group(2)) - ny["tand"]) < 1e-6
    (S.ok if ok_ else S.bad)(g, "макрос: материал %s ε %s, tgδ %s" % (ST.NYLON_CST, me.group(1) if me else "-",
                                                                     me.group(2) if me else "-"))
    nb = bt.count('.Material ""%s""' % ST.NYLON_CST)
    ns = sum(len(v["slabs"]) + len(v["head_slabs"]) for v in lv.values())
    S.eq(g, "макрос: тел из полиамида (стойки и головки винтов)", nb, ns)
    (S.ok if '.Material ""Diel2""' not in bt else S.bad)(g, "макрос: материала Diel2 в шагах нет (переименован)")
    cuts = []
    for m_ in re.finditer(r'\.Name ""(hat_c\d+)""((?:(?!\.Name "").)*)', bt, re.S):   # блок одного тела
        q = [re.search(r'\.%s ""(-?[\d.]+)""' % k_, m_.group(2)) for k_ in ("OuterRadius", "Xcenter", "Ycenter")]
        if all(q):
            cuts.append((m_.group(1), q[0].group(1), q[1].group(1), q[2].group(1)))
    hx = {(round(x, 3), round(y, 3)) for x, y in lv["hat"]["xy"]}
    sc_ = [c for c in cuts if (round(float(c[2]), 3), round(float(c[3]), 3)) in hx]
    ok_ = len(sc_) == lv["hat"]["n"] and all(abs(2 * float(c[1]) - (cw.get("d_model") or 0)) < 1e-6 for c in sc_)
    (S.ok if ok_ else S.bad)(g, "макрос: %d окна в меди шляпы под винты ⌀%s, как в модели" % (
        len(sc_), fm(cw.get("d_model") or 0)))


# ---------------------------------------------------------------------------- 4. числа паспорта
def check_numbers(C, S):
    g = "числа"
    T, m, R = C.T, C.m, C.run
    b8, b3 = BANDS
    k8, k3 = R.kband(*b8[1:]), R.kband(*b3[1:])
    S.close(g, "K_стU B8 по s11.npz и metrics.json", round(k8[0], 4), m["K"]["B8"], 5e-4)
    S.close(g, "K_стU B3 по s11.npz и metrics.json", round(k3[0], 4), m["K"]["B3"], 5e-4)
    mm = re.search(r"K_стU в полосах, номинал B8 ([\d,]+), B3 ([\d,]+)", T)
    S.eq(g, "паспорт: K_стU номинал", mm.groups() if mm else None, (nf(m["K"]["B8"]), nf(m["K"]["B3"])))
    mm = re.search(r"K_стU в полосе, наибольший B8 ([\d,]+) \(на (\d+) МГц\), B3 ([\d,]+) \(на (\d+) МГц\)", T)
    S.eq(g, "паспорт: наибольший K_стU и его частота", mm.groups() if mm else None,
         (nf(k8[0]), "%d" % round(1000 * k8[1]), nf(k3[0]), "%d" % round(1000 * k3[1])))
    mm = re.search(r"K_стU на краях и в середине B8 ([\d,]+) / ([\d,]+) / ([\d,]+) \([^)]*\), B3 ([\d,]+) / ([\d,]+) / "
                   r"([\d,]+)", T)
    ke, kc = m.get("Kedge", {}), m.get("Kc", {})
    exp = tuple(nf(v) for v in (ke.get("0.880", 0), kc.get("0.920", 0), ke.get("0.960", 0), ke.get("1.710", 0),
                                kc.get("1.795", 0), ke.get("1.880", 0)))
    S.eq(g, "паспорт: K_стU на краях и в середине (metrics Kedge, Kc)", mm.groups() if mm else None, exp)
    mins = []
    for bn, x1, x2 in BANDS:
        q = R.minima(x1, x2)
        if q:
            mins.append("%s %s" % (bn, " и ".join("%s на %d МГц" % (nf(k), round(1000 * f)) for f, k in q)))
    s = "Минимумы K_стU %s" % ", ".join(mins)
    (S.ok if s in T else S.bad)(g, "паспорт: «%s»" % s)
    for bn, x1, x2 in BANDS:
        q = R.minima(x1, x2, pad=0.0)
        if q and (m.get("Kmin") or {}).get(bn) is not None:
            S.close(g, "минимум %s по s11.npz и metrics.json" % bn, round(min(k for _, k in q), 4), m["Kmin"][bn], 5e-4)
    for lim, key in ((KLIM, "band15"), (2.0, "band20")):
        parts, ok_m = [], True
        for bn, x1, x2 in BANDS:
            r_ = R.band_le(x1, x2, lim)
            parts.append("%s %s" % (bn, ("%d-%d МГц" % (round(1000 * r_[0]), round(1000 * r_[1]))) if r_ else "нет"))
            mb = (m.get(key) or {}).get(bn)
            if r_ and mb:
                ok_m &= abs(r_[0] - mb[0]) <= 0.0021 and abs(r_[1] - mb[1]) <= 0.0021
        s = "Полоса по K_стU ≤ %s %s" % (nf(lim, 1), ", ".join(parts))
        (S.ok if s in T else S.bad)(g, "паспорт: «%s»" % s)
        (S.ok if ok_m else S.bad)(g, "полоса K_стU ≤ %s по s11.npz и %s metrics.json в пределах шага частот" % (nf(lim, 1), key))
    eff = m.get("eff") or {}

    def er(bn, k):
        v = [eff["%.3f" % f][k] for f in FFREQ if "%.3f" % f in eff and dict(BANDS_D)[bn][0] - 1e-6 <= f <= dict(BANDS_D)[bn][1] + 1e-6]
        return v
    rng = lambda a, b: ("%d" % round(a)) if round(a) == round(b) else "%d-%d" % (round(a), round(b))  # noqa: E731
    if eff:
        mm = re.search(r"КПД полный B8 ([\d-]+) %, B3 ([\d-]+) %", T)
        exp = tuple(rng(100 * min(er(b, 1)), 100 * max(er(b, 1))) for b in ("B8", "B3"))
        S.eq(g, "паспорт: КПД полный (metrics eff)", mm.groups() if mm else None, exp)
        for bn in ("B8", "B3"):
            fl = [f for f in FFREQ if "%.3f" % f in eff and dict(BANDS_D)[bn][0] - 1e-6 <= f <= dict(BANDS_D)[bn][1] + 1e-6]
            s = "%s, %s МГц излучательный %s %%, полный %s %%" % (
                bn, " / ".join("%d" % round(1000 * f) for f in fl), " / ".join("%d" % round(100 * eff["%.3f" % f][0]) for f in fl),
                " / ".join("%d" % round(100 * eff["%.3f" % f][1]) for f in fl))
            (S.ok if s in T else S.bad)(g, "паспорт 3.6: «%s»" % s)
    else:
        S.warn(g, "КПД в файлах расчёта нет, сверка КПД паспорта пропущена")
    ff = m.get("ff") or {}
    gm = {f: ff["%.3f" % f] for f in FFREQ if "%.3f" % f in ff}
    rr1 = lambda a, b: nf(a, 1) if nf(a, 1) == nf(b, 1) else ("от %s до %s" % (nf(a, 1), nf(b, 1)) if a < 0 or b < 0  # noqa: E731
                                                              else "%s-%s" % (nf(a, 1), nf(b, 1)))
    sel = {bn: [gm[f] for f in gm if x1 - 1e-6 <= f <= x2 + 1e-6] for bn, x1, x2 in BANDS}
    C.hor_rip = {}
    C.no_ff = not gm or not (RUNS / C.tag / "ff.npz").exists()
    if C.no_ff:                                            # частотный решатель без мониторов дальнего поля (fd2runs)
        S.warn(g, "ДН в расчёте нет (%s), сверка КУ, ДН и поляризации паспорта пропущена" % (
            m.get("ff_note") or "нет ff.npz или метрик ДН"))
        (S.ok if "ДН будет добавлена после расчёта" in T else S.bad)(
            g, "паспорт: ДН нет, сказано, что ДН будет добавлена после расчёта")
    else:
        s = "КУ в максимуме ДН B8 %s дБи, B3 %s дБи" % tuple(rr1(min(v["gmax"] for v in sel[b]), max(v["gmax"] for v in sel[b]))
                                                         for b in ("B8", "B3"))
        (S.ok if s in T else S.bad)(g, "паспорт: «%s» (metrics gmax)" % s)
        bm = [v["belt_mean"] for v in gm.values()]
        s = "Средний КУ в поясе углов места от 0 до 30° %s дБи" % rr1(min(bm), max(bm))
        (S.ok if s in T else S.bad)(g, "паспорт: «%s» (metrics belt_mean)" % s)
        vp = [v["vpol"] for v in gm.values()]
        s = "доля E_θ в поясе углов места от 0 до 30° %s %%" % rng(100 * min(vp), 100 * max(vp))
        (S.ok if s in T else S.bad)(g, "паспорт: «%s» (metrics vpol)" % s)
        ck = [v["chk"] for v in gm.values() if v.get("chk")]
        if ck:
            s = "равен %s" % (nf(min(ck), 3) if nf(min(ck), 3) == nf(max(ck), 3) else "%s-%s" % (nf(min(ck), 3), nf(max(ck), 3)))
            (S.ok if s in T else S.bad)(g, "паспорт: интеграл ДН «%s» (metrics chk)" % s)
        # 3.7: КУ в максимуме и его направление, у горизонта по ff.npz
        z = np.load(RUNS / C.tag / "ff.npz")
        th, fr = np.asarray(z["th"], float), np.asarray(z["freqs"], float)
        kh = int(np.argmin(np.abs(th - 90)))
        for f, v in gm.items():
            i = int(np.argmin(np.abs(fr - f)))
            G = np.asarray(z["G"][i], float)
            hg = 10 * np.log10(np.maximum(G[kh], 1e-30))
            hm = 10 * np.log10(G[kh].mean())
            C.hor_rip[f] = float(hg.max() - hg.min())
            el, ph = 90 - v["gmax_dir"][0], v["gmax_dir"][1]
            s = "%d %s (ε %s°, φ %s°) %s (от %s до %s) %s дБ" % (round(1000 * f), nf(v["gmax"], 1), "%+d" % round(el) if el else "0",
                                                           nf(ph, 0), nf(hm, 1), nf(hg.min(), 1), nf(hg.max(), 1),
                                                           nf(hg.max() - hg.min(), 1))
            (S.ok if s in T else S.bad)(g, "паспорт 3.7: «%s»" % s)
            mm = re.search(r"%d МГц максимум на [^,]+, .*?верхнюю полусферу мощности больше, чем в нижнюю, на (-?[\d,]+) дБ"
                           % round(1000 * f), T)
            S.eq(g, "паспорт 3.8, %d МГц: верх/низ (metrics updown)" % round(1000 * f), mm.group(1) if mm else None,
                 nf(v["updown"], 1))
            # 2θ₀,₅р по ff.npz своим счётом: от максимума самой кривой (среднее по азимуту), участок вокруг максимума
            co = np.abs(np.asarray(z["Et"][i])) ** 2
            mn = co.mean(axis=1)
            o = np.argsort(90.0 - th)
            e_ = (90.0 - th)[o]
            v_ = 10 * np.log10(np.maximum(mn[o] / mn.max(), 1e-30))
            k_ = int(np.argmax(v_))
            lo, hi = k_, k_
            while lo > 0 and v_[lo - 1] >= -3.0:
                lo -= 1
            while hi < len(v_) - 1 and v_[hi + 1] >= -3.0:
                hi += 1
            x = lambda a, b: e_[a] + (-3.0 - v_[a]) * (e_[b] - e_[a]) / (v_[b] - v_[a])   # noqa: E731
            w1, w2 = (e_[lo] if lo == 0 else x(lo, lo - 1)), (e_[hi] if hi == len(v_) - 1 else x(hi, hi + 1))
            mm = re.search(r"%d МГц максимум на [^,]+, 2θ₀,₅р (\d+)° \(от ([+-]?\d+)° до ([+-]?\d+)°\)" % round(1000 * f), T)
            S.eq(g, "паспорт 3.7, %d МГц: 2θ₀,₅р от максимума среднего по азимуту (ff.npz)" % round(1000 * f),
                 mm.groups() if mm else None, (nf(w2 - w1, 0), "%+d" % round(w1) if round(w1) else "0",
                                               "%+d" % round(w2) if round(w2) else "0"))
        hv = [C.hor_rip[f] for f in gm]
        mm = re.search(r"у горизонта неравномерность до ([\d,]+) дБ", T)
        S.eq(g, "паспорт: неравномерность у горизонта", mm.group(1) if mm else None, nf(max(hv), 1))
    mm = re.search(r"Полная высота ([\d,]+) над гранью по модели", T)
    S.eq(g, "паспорт: высота модели (metrics h_ant)", mm.group(1) if mm else None, nf(float(m["h_ant"]), 1))
    # проверочные расчёты (номера разделов 3.3-3.5 по надписям рисунков того же прогона)
    F = C.figs
    if not F:
        S.bad(g, "нет надписей рисунков прогона gen_doc для этой папки (pkg\\work\\<тег>\\doc\\figs_text_*.json)")
        return
    sha = hashlib.sha256(C.pas.encode("utf-8")).hexdigest()
    (S.ok if F.get("passport_sha") == sha else S.bad)(g, "надписи рисунков и паспорт из одного прогона gen_doc")
    runs = F.get("runs") or {}
    for kind, sec in (("chk", "3.3"), ("tol", "3.4"), ("fil", "3.5")):
        for t in runs.get(kind, []):
            try:
                r = Run(t)
            except Exception as e:                         # noqa: BLE001
                S.bad(g, "проверочный расчёт не читается: %s" % e)
                continue
            q8, q3 = r.kband(*b8[1:]), r.kband(*b3[1:])
            s = "K_стU B8 до %s, B3 до %s" % (nf(q8[0]), nf(q3[0]))
            (S.ok if s in T else S.bad)(g, "паспорт %s: проверочный расчёт «%s»" % (sec, s))
    # надписи рисунков против паспорта
    figs = F.get("figs") or {}
    nfig = 0
    for name, tx in figs.items():
        for t in tx:
            t1 = flat(t)
            m1 = re.fullmatch(r"(.+): B8 до ([\d,]+), B3 до ([\d,]+)", t1)
            if m1:
                lab, x8, x3 = m1.groups()
                if lab.startswith("номинал"):
                    s = "K_стU в полосах, номинал B8 %s, B3 %s" % (x8, x3)
                else:
                    s = "%s K_стU B8 до %s, B3 до %s" % (lab, x8, x3)
                (S.ok if s in T else S.bad)(g, "%s: «%s» в паспорте" % (name, t1))
                nfig += 1
                continue
            m1 = re.fullmatch(r"(B8|B3) (\d+)-(\d+) МГц: номинал до ([\d,]+)(?:, при отклонениях до ([\d,]+))?", t1)
            if m1:
                bn = m1.group(1)
                S.eq(g, "%s: номинал %s" % (name, bn), m1.group(4), nf(m["K"][bn]))
                if m1.group(5):
                    mm = re.search(r"K_стU при отклонениях \(п\. [\d.]+\) B8 до ([\d,]+) \([^)]*\), B3 до ([\d,]+)", T)
                    S.eq(g, "%s: при отклонениях %s" % (name, bn), mm.group(1 if bn == "B8" else 2) if mm else None,
                         m1.group(5))
                nfig += 1
                continue
            m1 = re.fullmatch(r"(\d+) МГц: максимум на ([+-]?\d+)°, 2θ₀,₅р = (\d+)° \(от ([+-]?\d+)° до ([+-]?\d+)°\) "
                              r"у горизонта (-?[\d,]+) дБ, кросс-поляризация до (-?[\d,]+) дБ (.+)", t1)
            if m1:
                f_, e_, w_, a_, b_, hz, xp, low_ = m1.groups()
                s = "%s МГц максимум на %s°, 2θ₀,₅р %s° (от %s° до %s°), у горизонта %s дБ, %s" % (f_, e_, w_, a_, b_, hz, low_)
                ok_ = s in T and re.search(r"%s МГц максимум на .*? кросс-поляризация до %s дБ" % (f_, re.escape(xp)), T)
                (S.ok if ok_ else S.bad)(g, "%s: «%s» в паспорте 3.8" % (name, s))
                nfig += 1
                continue
            m1 = re.fullmatch(r"(B8|B3): КУ в максимуме (.+?) дБи, у горизонта в среднем (.+?) дБи", t1)
            if m1:
                bn, a_, b_ = m1.groups()
                mm = re.search(r"КУ в максимуме ДН B8 (.+?) дБи, B3 (.+?) дБи", T)
                S.eq(g, "%s: КУ в максимуме %s" % (name, bn), mm.group(1 if bn == "B8" else 2) if mm else None, a_)
                mm = re.search(r"КУ у горизонта, среднее B8 (.+?) дБи, B3 (.+?) дБи", T)
                S.eq(g, "%s: КУ у горизонта %s" % (name, bn), mm.group(1 if bn == "B8" else 2) if mm else None, b_)
                nfig += 1
                continue
            m1 = re.fullmatch(r"(\d+) МГц: неравномерность ([\d,]+) дБ", t1)
            if m1:
                mm = re.search(r"(?<!\d)%s -?[\d,]+ \(ε [^)]*\) -?[\d,]+ \([^)]*\) ([\d,]+) дБ" % m1.group(1), T)
                S.eq(g, "%s: неравномерность %s МГц" % (name, m1.group(1)), mm.group(1) if mm else None, m1.group(2))
                nfig += 1
                continue
            m1 = re.fullmatch(r"ε ([+-]?\d+)°, φ (\d+)°", t1)
            if m1:
                (S.ok if "(ε %s°, φ %s°)" % m1.groups() in T else S.bad)(g, "%s: подпись «%s» в таблице 3.7" % (name, t1))
                nfig += 1
                continue
            m1 = re.fullmatch(r"(B8|B3): КПД излучательный ([\d-]+) %, полный ([\d-]+) %", t1)
            if m1:
                bn, a_, b_ = m1.groups()
                mm = re.search(r"%s, [\d /]+ МГц излучательный ([\d /]+) %%, полный ([\d /]+) %%" % bn, T)
                if mm:
                    ra = [int(v) for v in mm.group(1).split(" / ")]
                    rb = [int(v) for v in mm.group(2).split(" / ")]
                    S.eq(g, "%s: КПД %s" % (name, bn), (a_, b_), (rng(min(ra), max(ra)), rng(min(rb), max(rb))))
                else:
                    S.bad(g, "%s: КПД %s, в паспорте нет строки 3.6" % (name, bn))
                nfig += 1
                continue
            m1 = re.fullmatch(r"(B8|B3), (\d+) МГц: максимум на угле места ([+-]?\d+)°", t1)
            if m1:
                (S.ok if "%s МГц максимум на %s°" % (m1.group(2), m1.group(3)) in T else S.bad)(
                    g, "%s: «%s» в паспорте 3.8" % (name, t1))
                nfig += 1
    need = 20 if not C.no_ff else (5 if eff else 3)        # без ДН нет рисунков ДН и КУ
    (S.ok if nfig >= need else S.bad)(g, "надписей рисунков с числами сверено %d" % nfig)
    C.nfig = nfig
    # наглядный лист 2: таблица главных характеристик
    if not (C.pdf and "Наглядный_чертёж.pdf" in C.pdf and len(C.pdf["Наглядный_чертёж.pdf"]) > 1):
        return
    lines = [ln.strip() for ln in C.pdf["Наглядный_чертёж.pdf"][1]["text"].splitlines() if ln.strip()]

    def vals(label):
        i = next((k for k, ln in enumerate(lines) if ln.startswith(label)), None)
        if i is None:
            return None
        out = []
        for ln in lines[i + 1:i + 8]:
            v = rng_vals(ln)
            if v is not None:
                out.append(v)
            if len(out) == 2:
                return out
        return out
    nvis = 0
    rows_vis = [("KстU в полосе", lambda: [(round(m["K"][b], 2),) * 2 for b in ("B8", "B3")]),
                ("Полоса KстU", lambda: [tuple(round(1000 * v) for v in R.band_le(x1, x2, KLIM)) for _, x1, x2 in BANDS])]
    if not C.no_ff:
        rows_vis += [("КУ наибольший", lambda: [(round(min(v["gmax"] for v in sel[b]), 1),
                                                 round(max(v["gmax"] for v in sel[b]), 1)) for b in ("B8", "B3")]),
                     ("Неравномерность ДН", lambda: [(round(min(C.hor_rip[f] for f in gm if x1 - 1e-6 <= f <= x2 + 1e-6), 1),
                                                      round(max(C.hor_rip[f] for f in gm if x1 - 1e-6 <= f <= x2 + 1e-6), 1))
                                                     for _, x1, x2 in BANDS])]
    if eff:
        rows_vis.append(("КПД полный", lambda: [(round(100 * min(er(b, 1))), round(100 * max(er(b, 1))))
                                                for b in ("B8", "B3")]))
    for label, expf in rows_vis:
        exp = expf()
        got = vals(label)
        ok_ = got is not None and len(got) == 2 and all(abs(a[0] - b[0]) < 0.051 and abs(a[1] - b[1]) < 0.051
                                                         for a, b in zip(got, exp))
        (S.ok if ok_ else S.bad)(g, "наглядный лист 2: %s %s, по расчёту и паспорту %s" % (label, got, exp))
        nvis += 1
    i = next((k for k, ln in enumerate(lines) if ln == "Поляризация"), None)
    if i is not None and not C.no_ff:
        pv = [(float(a_), float(b_ or a_)) for a_, b_ in
              re.findall(r"\((\d+)(?:\.\.\.(\d+))?\s*%\)", " ".join(lines[i + 1:i + 6]))]
        exp = [(round(100 * min(v["vpol"] for v in sel[b])), round(100 * max(v["vpol"] for v in sel[b]))) for b in ("B8", "B3")]
        (S.ok if pv[:2] == [tuple(float(q) for q in e) for e in exp] else S.bad)(
            g, "наглядный лист 2: поляризация %s, по расчёту %s" % (pv[:2], exp))
        nvis += 1
    C.nvis = nvis


BANDS_D = (("B8", (0.880, 0.960)), ("B3", (1.710, 1.880)))


# ---------------------------------------------------------------------------- 5. тексты для людей
def check_texts(C, S):
    g = "тексты"
    files = [C.pas_path, C.d1 / "ЗАКАЗ_README.txt", C.d1 / "Проверка_DRC.txt", C.d2 / "README.txt", C.d3 / "README.txt"]
    files += [C.d1 / k / "README.txt" for k, _ in BOARDS]
    items = [(f.relative_to(C.out), f.read_text(encoding="utf-8")) for f in files if f.exists()]
    items = [(n, C.pas if str(n) == "ПАСПОРТ.txt" else t) for n, t in items]
    items += [(p.stem, "\n".join(t["t"] for t in tx)) for p, tx, _ in C.sheets]
    if C.pdf and "Наглядный_чертёж.pdf" in C.pdf:
        items += [("Наглядный_лист%d" % (k + 1), pg["text"]) for k, pg in enumerate(C.pdf["Наглядный_чертёж.pdf"])]
    bas = sorted(C.d2.glob("*.bas"))
    tagre = re.compile(r"(?<![A-Za-z0-9])(?:%s|S\d_[A-Za-z0-9]+)(?![A-Za-z0-9])" % re.escape(C.tag))
    dec = re.compile(r"(?<![\w.,/\\])(\d+\.\d+)\s?%s" % UNITS)
    for n, t in items:
        body = pas_before(t, "ФАЙЛЫ ПАКЕТА") if str(n) == "ПАСПОРТ.txt" else t
        hits = sorted(set(tagre.findall(body)))
        (S.ok if not hits else S.bad)(g, "%s: без тегов расчётов%s" % (n, "" if not hits else ", есть %s" % hits))
        d = [ch for ch in ("—", "–") if ch in t]
        (S.ok if not d else S.bad)(g, "%s: без длинного и среднего тире%s" % (n, "" if not d else ", есть %s" % d))
        k = t.count("КСВН")
        lim = 1 if str(n) == "ПАСПОРТ.txt" else 0
        (S.ok if k <= lim else S.bad)(g, "%s: «КСВН» %d раз (можно %d)" % (n, k, lim))
        dd = sorted(set(dec.findall(t)))
        (S.ok if not dd else S.bad)(g, "%s: десятичная запятая%s" % (n, "" if not dd else ", точка в %s" % dd[:6]))
    for b in bas:
        bt = b.read_text(encoding="ascii", errors="replace")
        hits = sorted(set(tagre.findall(bt)))
        (S.ok if not hits else S.bad)(g, "%s: без тегов расчётов%s" % (b.name, "" if not hits else ", есть %s" % hits))
    # отчёты проверок генераторов
    t = (C.d1 / "Проверка_DRC.txt").read_text(encoding="utf-8") if (C.d1 / "Проверка_DRC.txt").exists() else ""
    mm = re.search(r"Итог: проверок (\d+), нарушений (\d+)", t)
    (S.ok if mm and mm.group(2) == "0" else S.bad)(g, "проверка DRC плат: %s" % (mm.group(0) if mm else "нет итога"))
    rd = (C.d3 / "README.txt").read_text(encoding="utf-8") if (C.d3 / "README.txt").exists() else ""
    mm = re.search(r"check\(\) ЕСКД (\d+) замечаний, наглядный комплект (\d+)", rd)
    (S.ok if mm and mm.group(1) == "0" and mm.group(2) == "0" else S.bad)(
        g, "check() листов: %s" % (mm.group(0) if mm else "нет итога"))
    sg = re.findall(r"^\s+(Плата \S+): (совпадает|РАСХОЖДЕНИЕ)", rd, re.M)
    (S.ok if len(sg) == 3 and all(s[1] == "совпадает" for s in sg) else S.bad)(
        g, "сверка чертежей с 01_Gerber в README 03_Чертежи: %s" % (sg or "нет"))
    rep = CHECK_ROOT / C.tag / "gen_cst_report.json"
    if rep.exists():
        r = json.load(open(rep, encoding="utf-8"))
        (S.ok if not r.get("errors") else S.bad)(g, "gen_cst: ошибок %d, тел в CST %s" % (
            len(r.get("errors") or []), (r.get("check") or {}).get("n_solids")))
    else:
        S.bad(g, "нет отчёта gen_cst")
    if "ПРЕДУПРЕЖДЕНИЯ ГЕНЕРАТОРА" in rd:
        S.warn(g, "в README 03_Чертежи есть предупреждения генератора чертежей")


def check_kd(C, S):
    """Замечания проверки оформления 28.11: русские термины на листах ЕСКД, разделы паспорта (подгонка, входной
    контроль колец, оснастка с размерами, отступления от ТЕХНОЛОГИЧНОСТЬ.md, крепление к ящику, ε втулок)."""
    g = "тексты"
    D = C.D
    lat = re.compile(r"Gerber|Excellon|README|01_|\.drl|\.gtl")
    for p, tx, si in C.sheets:
        hits = sorted({t["t"] for t in tx if lat.search(t["t"])})
        (S.ok if not hits else S.bad)(g, "%s: на листе ЕСКД только русские термины%s" % (
            p.stem, "" if not hits else ", есть %s" % hits[:3]))
    for title in ("СОСТАВ", "СБОРКА", "КОНТРОЛЬ", "ПОДГОНКА", "ОТСТУПЛЕНИЯ И ОТКРЫТЫЕ ВОПРОСЫ", "ФАЙЛЫ ПАКЕТА",
                  "ДОПУЩЕНИЯ МОДЕЛИ", "ЧТО ПРОВЕРЕНО"):
        (S.ok if pas_section(C.pas, title) else S.bad)(g, "паспорт: раздел «%s»" % title)
    # подгонка по описанию подстроечных элементов в params
    try:
        import gen_doc as GD
        trims, _ = GD.trim_elements(C.P)
    except Exception as e:                                 # noqa: BLE001
        trims = None
        S.bad(g, "паспорт: подстроечные элементы по params не прочитаны (%r)" % e)
    sec = flat(pas_section(C.pas, "ПОДГОНКА"))
    import trimdata as TD
    has_trim = TD.trim_tags(C.tag)[0] is not None           # подгонка платой под подрезку: сверяет check_trim
    if trims is not None and not has_trim:
        ok_ = ("Подстроечных элементов в конструкции нет" in sec) if not trims else (
            "Подстроечных элементов в конструкции нет" not in sec and all(flat(t)[:40] in sec for t in trims))
        (S.ok if ok_ else S.bad)(g, "паспорт, подгонка: %s" % ("подстроечных элементов нет, как в params" if not trims
                                                               else "по описанию %d подстроечных элементов" % len(trims)))
    (S.ok if "Если K_стU выше нормы" in sec else S.bad)(g, "паспорт, подгонка: порядок действий при K_стU выше нормы")
    # входной контроль колец и островка по допускам чертежей
    sec6 = flat(pas_section(C.pas, "КОНТРОЛЬ"))
    circ = copper_circles(C.P, C.bl)
    need = []
    for bk in ("hat", "disk"):
        for c in circ.get(bk, []):
            for w in circ.get(bk, []):
                if (not c[3]) and w[3] and abs(w[0] - c[0]) < 1e-6 and abs(w[1] - c[1]) < 1e-6 and w[2] > c[2]:
                    need.append("зазор %s±%s мм и ⌀%s±%s мм" % (fm(w[2] - c[2]), fm(D.GAP_TOL), fm(2 * c[2]),
                                                               fm(D.CU_TOL)))
    miss = [s for s in sorted(set(need)) if s not in sec6]
    ok_ = not miss and "ценой деления не хуже 0,01 мм" in sec6 and "LCR-метром" in sec6
    (S.ok if ok_ else S.bad)(g, "паспорт, входной контроль: микроскоп 0,01 мм, зазоры и диаметры с допусками чертежей%s" % (
        "" if not miss else ", нет %s" % miss))
    # оснастка с размерами: калибры зазоров по длинам и допускам втулок
    sec5 = flat(pas_section(C.pas, "СБОРКА"))
    pa = C.exp if hasattr(C, "exp") else {}
    for key, gap in (("sl_hat", (pa or {}).get("g1")), ("sl_disk", (pa or {}).get("g2"))):
        if gap is None or C.STI:                           # на стойках калибров нет (сверяет check_stands)
            continue
        L_ = round(float(gap), 2)
        s_ = "ПР ⌀%s и НЕ ⌀%s" % (fm(L_ - D.SL_TOL[key], 3), fm(L_ + D.SL_TOL[key], 3))
        (S.ok if s_ in sec5 else S.bad)(g, "паспорт, оснастка: калибры «%s»" % s_)
    ok_ = "Опора плоская" in sec5 and "Шаблон вертикальности" in sec5 and "мм, неплоскостность" in sec5
    (S.ok if ok_ else S.bad)(g, "паспорт, оснастка: опора и шаблоны с размерами и материалом")
    # отступления от ТЕХНОЛОГИЧНОСТЬ.md, крепление к ящику, ε материала втулок
    sec9 = flat(pas_section(C.pas, "ОТСТУПЛЕНИЯ И ОТКРЫТЫЕ ВОПРОСЫ"))
    if ST.stops_on(C.P):                                   # крепление решено: прижим колпаком с упорами (разд. 4)
        ok_ = "К грани её прижимает колпак" in flat(C.pas) and "Крепление антенны к ящику не определено" not in sec9
        (S.ok if ok_ else S.bad)(g, "паспорт: крепление прижимом колпака с упорами, вопрос заказчику снят")
    for s_ in ("10.2.1", "10.2.5", "10.2.8") + (() if ST.stops_on(C.P) else ("Крепление антенны к ящику не определено",)) + (
            ("10.2.7", "из полиамида ПА66 (ε %s, tgδ %s в расчёте" % (nf(C.STI["nylon"]["eps"], 1),
                                                                   fm(C.STI["nylon"]["tand"], 3)))
            if C.STI else ("ε около %s" % nf(float(D.SL_MAT["eps"]), 1),)):
        (S.ok if s_ in sec9 else S.bad)(g, "паспорт, отступления и вопросы: «%s»" % s_)
    # замечания беспристрастной проверки 29.11 (пп. 2, 6, 8): ТЕХНОЛОГИЧНОСТЬ.md 10.1 с числами, нет устаревших фраз,
    # запрет маски и лака и проверка прилегания в ТТ сборочного чертежа и на наглядном листе 1
    try:
        tech = (ROOT / "ТЕХНОЛОГИЧНОСТЬ.md").read_text(encoding="utf-8").split("### 10.1", 1)[1].split("\n### ", 1)[0]
        req = num(re.search(r"\n1\. \*\*Запас по K_стU\.\*\*.*?не хуже (\d+,\d+)", tech, re.S).group(1))
    except Exception:                                      # noqa: BLE001
        req = None
    if req is not None:
        over = [(f, float(np.interp(f, C.run.f, C.run.K))) for _, a_, b_ in BANDS for f in (a_, b_)]
        over = [(f, k) for f, k in over if k > req + 1e-9]
        if over:
            s_ = "10.1 (доводка и модель) выполнено не полностью. П. 1 (номинал на краях обеих полос не хуже %s): %s." % (
                nf(req), ", ".join("на %d МГц %s" % (round(1000 * f), nf(k)) for f, k in over))
            (S.ok if s_ in sec9 else S.bad)(g, "паспорт, отступления: «%s»" % s_)
    for lab, tg in (("ε 4,3", "eps 4,3"), ("ε 4,7", "eps 4,7")):
        t_ = next((t for t, txt in TD.tol_runs(C.tag) if txt.startswith(tg)), None)
        if t_:
            r_ = Run(t_)
            k_ = max(r_.kband(*BANDS[0][1:])[0], r_.kband(*BANDS[1][1:])[0])
            if k_ > KLIM:
                (S.ok if "%s при %s" % (nf(k_), lab) in sec9 else S.bad)(
                    g, "паспорт, отступления 10.1 п. 3: K_стU %s при %s (расчёт допуска)" % (nf(k_), lab))
    for s_, where in (("этап устойчивости", "паспорт"), ("этапа устойчивости", "паспорт"),
                      ("пока не определено", "паспорт")):
        (S.ok if s_ not in C.T else S.bad)(g, "%s: нет устаревшего «%s»" % (where, s_))
    rd3 = flat((C.d3 / "README.txt").read_text(encoding="utf-8")) if (C.d3 / "README.txt").exists() else ""
    (S.ok if "этап устойчивости" not in rd3 else S.bad)(g, "README 03_Чертежи: нет устаревшего «этап устойчивости»")
    (S.ok if "годность платы по размерам не означает годности антенны по K_стU" in rd3 and
     ("±%s мм на кольцевой зазор" % fm(D.GAP_TOL)) in rd3 else S.bad)(
        g, "README 03_Чертежи: допуск чертежа ±%s шире электрического окна, годность решает измерение" % fm(D.GAP_TOL))
    sec6 = flat(pas_section(C.pas, "КОНТРОЛЬ"))
    (S.ok if "годность платы по размерам не означает годности антенны по K_стU" in sec6 else S.bad)(
        g, "паспорт, раздел 6: годность по размерам не означает годности по K_стU")
    cab = any(r.P.get("feed") == "coax" or r.P.get("cable") for r in [Run(t) for t in ((C.figs or {}).get("runs") or {})
                                                                       .get("chk", [])])
    if not cab:
        bad_ = [s_ for s_ in ("с кабелем B8", "другая сетка или кабель", "на других сетках, с кабелем",
                              "между сетками и с кабелем") if s_ in C.T]
        (S.ok if not bad_ else S.bad)(g, "паспорт: расчёта с кабелем нет, и он не упоминается как сделанный%s" % (
            "" if not bad_ else ", есть %s" % bad_))
    ttsb = sb_tt_text(C)
    rb = ", ".join(str(C.pos[k]) for k in ("hat", "disk"))
    (S.ok if flat(D.SB_MASK_TT % rb) in ttsb else S.bad)(g, "ТТ сборочного чертежа: «%s»" % (D.SB_MASK_TT % rb))
    if SF.info(C.P):
        (S.ok if ("щуп %s мм" % fm(D.FILM_GAUGE)) in ttsb else S.bad)(
            g, "ТТ сборочного чертежа: прилегание прокладки щупом %s мм" % fm(D.FILM_GAUGE))
        (S.ok if ("щупом %s мм" % fm(D.FILM_GAUGE)) in sec6 else S.bad)(
            g, "паспорт, раздел 6: прилегание прокладки щупом %s мм" % fm(D.FILM_GAUGE))
    if C.pdf and "Наглядный_чертёж.pdf" in C.pdf:
        t1 = flat(C.pdf["Наглядный_чертёж.pdf"][0]["text"])
        ok_ = "Лак и маску на кольцевые зазоры" in t1 and ("на %s мм вокруг них не наносить" % fm(D.MASK_KEEP)) in t1
        (S.ok if ok_ else S.bad)(g, "наглядный лист 1: лак и маску на кольцевые зазоры и на %s мм вокруг не наносить" %
                                 fm(D.MASK_KEEP))
        if SF.info(C.P):
            (S.ok if ("щуп %s мм" % fm(D.FILM_GAUGE)) in t1 else S.bad)(
                g, "наглядный лист 1: прилегание прокладки щупом %s мм" % fm(D.FILM_GAUGE))


def check_order(C, S):
    """Порядок сборки одинаков в ТТ сборочного чертежа, в паспорте и на наглядном листе 1: штыри диска паяются в плату
    шляпы на опоре до того, как плата шляпы ставится на штыри шляпы (потом упора под ней нет)."""
    g = "тексты"
    pos = {low(r["name"]): r["pos"] for r in getattr(C, "sb", [])}
    p_hat, p_dp = pos.get("плата шляпы"), pos.get("штырь диска")
    sec5 = flat(pas_section(C.pas, "СБОРКА"))
    a_ = sec5.find("Штыри диска")
    b_ = sec5.find("Плату шляпы со штырями диска надеть")
    S.add(g, 0 <= a_ < b_, "паспорт, раздел 5: штыри диска паяются в плату шляпы до её установки на штыри шляпы")
    sb1 = next((tx for p, tx, si in C.sheets if si["code"] and si["code"].endswith("СБ") and si["n"] == 1), None)
    if sb1 and p_hat and p_dp:
        first = [t for t in sb1 if t["t"].startswith("1. ") and abs(t["h"] - 2.5) < 0.1]
        if first:
            xt = first[0]["x"]
            tt = flat(" ".join(t["t"] for t in sorted([t for t in sb1 if abs(t["x"] - xt) < 0.5 and abs(t["h"] - 2.5) < 0.1],
                                                      key=lambda t: -t["y"])))
            a_ = tt.find("штыри поз. %s в плате поз. %s" % (p_dp, p_hat))
            if C.STI:                                      # на стойках: стойки к плате шляпы, затем она на штыри
                b_ = tt.find("к плате поз. %s привернуть винтами поз. %s стойки поз. %s" % (
                    p_hat, C.pos["screw"], C.pos["st_hat"]))
                c_ = tt.find("надеть её на штыри", max(b_, 0))
                S.add(g, 0 <= a_ < b_ < c_, "ТТ сборочного чертежа: штыри поз. %s паяются в плату поз. %s, затем к ней "
                                            "привёртываются стойки поз. %s, затем она ставится на штыри" % (
                                                p_dp, p_hat, C.pos["st_hat"]))
            else:
                b_ = tt.find("плату поз. %s и паять" % p_hat)
                S.add(g, 0 <= a_ < b_, "ТТ сборочного чертежа: штыри поз. %s паяются в плату поз. %s до её установки" % (
                    p_dp, p_hat))
        else:
            S.bad(g, "ТТ сборочного чертежа не найдены")
    if C.pdf and "Наглядный_чертёж.pdf" in C.pdf and p_dp:
        t1 = flat(C.pdf["Наглядный_чертёж.pdf"][0]["text"])
        a_ = t1.find("штыри диска (%s)" % p_dp)
        b_ = t1.find("Плату шляпы надеть на штыри шляпы")
        S.add(g, 0 <= a_ < b_, "наглядный лист 1: штыри диска паяются в плату шляпы до её установки")


# ---------------------------------------------------------------------------- 6. плата шляпы под подрезку
def yield_expect(path):
    """Своим разбором json суперпозиции (не через trimdata): по σ подтрава наименьшая из моделей подтрава доля годных
    без подстройки и наименьшая из оценок с подрезкой, в процентах."""
    R = json.loads(Path(path).read_text(encoding="utf-8"))
    out = []
    for k, row in R.items():
        try:
            sig = float(k)
        except ValueError:
            continue
        ys = [row[m]["y15"] for m in ("lin", "cj", "q") if m in row]
        tr = [row[q][0] for q in ("trim_model", "trim_fd") if q in row]
        if ys:
            out.append((sig, round(100 * min(ys)), round(100 * min(tr)) if tr else None))
    return sorted(out)


def check_trim(C, S):
    """Плата шляпы под подрезку (исполнение -01) сверяется как остальные платы: файлы и обозначение (заказ, README,
    заголовки файлов), контур, отверстия и круги меди против её расчёта, таблица отверстий README, отличие от основной
    платы шляпы (параметры, файлы контура и сверловки, медь растром), итог проверки по правилам. Паспорт: раздел
    «Подгонка» против расчётов до и после подрезки, доля годных против json суперпозиции, прямой вывод."""
    import trimdata as TD
    import gen_pcb as GP
    gs, gd, gr, gn, gt = "состав", "обозначения", "размеры", "числа", "тексты"
    n0 = S.n_ok()
    tt, tc = TD.trim_tags(C.tag)
    d = C.d1 / TD.TRIM_DIR
    if tt is None:
        (S.ok if not d.exists() else S.bad)(gs, "плата шляпы под подрезку: расчёта нет, папки %s %s" % (
            TD.TRIM_DIR, "нет" if not d.exists() else "быть не должно"))
        return
    key = TD.TRIM_KEY
    need = ["%s_Top.gtl" % key, "%s_Contour.gko" % key, "%s_NPTH.drl" % key, "README.txt", "Проверка_DRC.txt",
            TD.FIG_NAME]
    have_ = sorted(p.name for p in d.iterdir()) if d.exists() else []
    for n in need:
        (S.ok if n in have_ else S.bad)(gs, "01_Gerber\\%s\\%s" % (TD.TRIM_DIR, n))
    extra = [n for n in have_ if n not in need]
    (S.ok if not extra else S.bad)(gs, "01_Gerber\\%s: лишних файлов нет%s" % (TD.TRIM_DIR, "" if not extra else
                                                                               ": %s" % extra))
    if any(n not in have_ for n in need[:4]):
        return
    # ---- обозначение исполнения: заказ, README, заголовки файлов, паспорт, README 03_Чертежи
    hat = next((r for r in getattr(C, "sb", []) if "плат" in low(r["name"]) and "шляп" in low(r["name"])), None)
    des = (hat["code"] if hat else "?") + TD.SUFFIX
    zr = (C.d1 / "ЗАКАЗ_README.txt").read_text(encoding="utf-8") if (C.d1 / "ЗАКАЗ_README.txt").exists() else ""
    mm = re.search(r"^\s+%s\s+(.+?)\s+(МГТУ\.\d{6}\.\d{3}-\d{2})\s" % key, zr, re.M)
    S.eq(gd, "ЗАКАЗ_README %s: обозначение исполнения" % key, mm.group(2) if mm else None, des)
    (S.ok if mm and mm.group(1).startswith("Плата шляпы под подрезку") else S.bad)(
        gd, "ЗАКАЗ_README %s: наименование «%s»" % (key, mm.group(1) if mm else "-"))
    rt_txt = (d / "README.txt").read_text(encoding="utf-8")
    mm = re.match(r"(.+?) (МГТУ\.\d{6}\.\d{3}-\d{2}),", rt_txt.splitlines()[0])
    S.eq(gd, "%s\\README.txt: обозначение исполнения в первой строке" % TD.TRIM_DIR, mm.group(2) if mm else None, des)
    (S.ok if mm and mm.group(1) == "Плата шляпы под подрезку" else S.bad)(
        gd, "%s\\README.txt: наименование «%s»" % (TD.TRIM_DIR, mm.group(1) if mm else "-"))
    for n in need[:3]:
        head = [ln for ln in (d / n).read_text(encoding="ascii").splitlines()[:3] if ln.startswith(("G04 ", "; "))][:1]
        ok_ = bool(head) and des.replace("МГТУ", "MGTU") in head[0] and "hat board for trimming" in head[0]
        (S.ok if ok_ else S.bad)(gd, "%s: в заголовке обозначение %s и пометка платы под подрезку" % (
            n, des.replace("МГТУ", "MGTU")))
    sec7 = flat(pas_section(C.pas, "ПОДГОНКА"))
    (S.ok if des in sec7 and des in C.T.split("1. НАЗНАЧЕНИЕ")[0] else S.bad)(
        gd, "паспорт: исполнение %s в шапке и в разделе «Подгонка»" % des)
    rd = flat((C.d3 / "README.txt").read_text(encoding="utf-8")) if (C.d3 / "README.txt").exists() else ""
    (S.ok if des in rd else S.bad)(gd, "README 03_Чертежи: исполнение %s (отдельного чертежа нет)" % des)
    # ---- размеры против расчёта платы под подрезку
    Rt = Run(tt)
    zt_t, bl_t = model_levels(Rt.P)
    hb = next(b for b in bl_t if b[0] == "hat")
    x1, x2, y1, y2 = hb[3]
    W, H = x2 - x1, y2 - y1
    segs = [o for o in GP.parse_gerber(d / need[1]) if o["kind"] == "draw"]
    pts = np.array([q for o in segs for q in (o["seg"][1], o["seg"][2])])
    gx1, gy1 = pts.min(axis=0)
    gx2, gy2 = pts.max(axis=0)
    S.close(gr, "%s: ширина контура в фотошаблоне" % key, round(gx2 - gx1, 4), W, 1e-3)
    S.close(gr, "%s: высота контура в фотошаблоне" % key, round(gy2 - gy1, 4), H, 1e-3)
    cxf, cyf = (gx1 + gx2) / 2, (gy1 + gy2) / 2
    r3 = lambda v: float(round(float(v), 3)) + 0.0                     # noqa: E731  без «-0.0» и типов numpy
    drl = sorted((r3(x - cxf), r3(y - cyf), r3(dd)) for x, y, dd in parse_excellon(d / need[2]))
    exp = sorted((r3(x), r3(y), r3(dd)) for x, y, dd in expected_holes(Rt.P, bl_t, C.hole_rule, C.cab_hole)["hat"])
    S.eq(gr, "%s: отверстия сверловки и расчёта платы под подрезку (%d)" % (key, len(exp)), drl, exp)
    rows = re.findall(r"^\s+([\d,]+)\s{2,}.*?\s(-?[\d,]+); (-?[\d,]+)\s{2,}", rt_txt, re.M)
    got = sorted((r3(num(x)), r3(num(y)), r3(num(dd))) for dd, x, y in rows)
    S.eq(gr, "%s\\README.txt: таблица отверстий как в расчёте" % TD.TRIM_DIR, got, exp)
    s_ = "Размер %s x %s мм" % (nf(W, 2), nf(H, 2))
    (S.ok if s_ in rt_txt else S.bad)(gr, "%s\\README.txt: %s" % (TD.TRIM_DIR, s_))
    objs = GP.parse_gerber(d / need[0], origin=(-cxf, -cyf))
    r4 = lambda v: float(round(float(v), 4)) + 0.0                     # noqa: E731
    gc = set()
    for o in objs:
        if o["kind"] == "flash" and o["ap"][0] == "C":
            gc.add((r4(o["x"]), r4(o["y"]), r4(o["ap"][1][0] / 2)))
        elif o["kind"] == "region":
            for c in o["contours"]:
                for sg in c:
                    if sg[0] == "A":
                        gc.add((r4(sg[3][0]), r4(sg[3][1]), r4(math.hypot(sg[1][0] - sg[3][0], sg[1][1] - sg[3][1]))))
    cx_, cy_ = (x1 + x2) / 2, (y1 + y2) / 2
    mc = {(r4(x), r4(y), r4(r)) for x, y, r, _ in copper_circles(ST.pcb_params(Rt.P)[0], bl_t)["hat"]}  # медь изделия
    S.eq(gr, "%s: круги меди фотошаблона и расчёта (центр, радиус)" % key, sorted(gc), sorted(mc))
    # ---- отличие от основной платы шляпы: параметры, файлы, медь
    P0, P1 = C.P, Rt.P
    skip = {"desc", "_geo", "x_p", "x_tol", "film", "_film", ST.KEY}  # описания (film - описание стека, модель та же)
    dk = sorted(k for k in set(P0) | set(P1) if k not in skip and k != "sheets" and P0.get(k) != P1.get(k))
    (S.ok if not dk else S.bad)(gr, "расчёт платы под подрезку: от номинала отличаются только листы меди%s" % (
        "" if not dk else ", ещё %s" % dk))
    if ST.on(P0) or ST.on(P1):                             # сводка исполнения на стойках: те же стойки, другое кольцо
        f0, f1 = dict(P0.get(ST.KEY) or {}), dict(P1.get(ST.KEY) or {})
        dd = sorted(k for k in set(f0) | set(f1) if k not in ("dev", "tol", "tol_of", "p") and f0.get(k) != f1.get(k))
        p0, p1 = list(f0.get("p") or []), list(f1.get("p") or [])
        dp = [i for i, (a_, b_) in enumerate(zip(p0, p1)) if abs(float(a_) - float(b_)) > 1e-9]
        ok_ = not dd and len(p0) == len(p1) and dp == [3] and (ST.info(P1) or {}).get("problems") == []
        (S.ok if ok_ else S.bad)(gr, "расчёт платы под подрезку: стойки, головки и зазоры как у номинала, в сводке "
                                     "исполнения другой только радиус кольца перемычки%s" % (
                                         "" if ok_ else " (отличия %s, параметры %s)" % (dd, dp)))
    s0, s1 = P0.get("sheets") or [], P1.get("sheets") or []
    rng_ = {(round(float(q["circ"][0]), 6), round(float(q["circ"][1]), 6)) for q in s0
            if "circ" in q and str(q.get("g", "")).startswith("jr")}
    ok_ = len(s0) == len(s1)
    drs = set()
    for a_, b_ in zip(s0, s1):
        if not ok_:
            break
        if {k: v for k, v in a_.items() if k != "circ"} != {k: v for k, v in b_.items() if k != "circ"}:
            ok_ = False
        elif "circ" in a_:
            ca, cb = [float(v) for v in a_["circ"]], [float(v) for v in b_["circ"]]
            if ca[:2] != cb[:2]:
                ok_ = False
            elif abs(ca[2] - cb[2]) > 1e-9:
                if (round(ca[0], 6), round(ca[1], 6)) not in rng_:
                    ok_ = False
                drs.add(round(cb[2] - ca[2], 6))
    ok_ = ok_ and len(drs) == 1 and min(drs) > 0
    (S.ok if ok_ else S.bad)(gr, "листы меди: больше только кольца перемычек и их окна, на одну величину (%s мм)" % (
        "/".join(fm(v) for v in sorted(drs)) or "-"))
    for n_m, n_t in (("P2_HAT_Contour.gko", need[1]), ("P2_HAT_NPTH.drl", need[2])):
        st = lambda p: [ln for ln in p.read_text(encoding="ascii").splitlines()                 # noqa: E731
                        if not ln.startswith(("G04 ", "%TF.", ";"))]
        (S.ok if st(C.d1 / "P2_HAT" / n_m) == st(d / n_t) else S.bad)(
            gr, "%s как P2_HAT\\%s (кроме заголовка)" % (n_t, n_m))
    grid = GP.make_grid(x1 - cx_, x2 - cx_, y1 - cy_, y2 - cy_, 0.025)
    gm_ = GP.parse_gerber(C.d1 / "P2_HAT" / "P2_HAT_Top.gtl", origin=(-cxf, -cyf))
    Mm, Mt = GP.raster_objs(gm_, grid), GP.raster_objs(objs, grid)
    X, Y = np.meshgrid(*GP.grid_xy(grid))
    near = np.zeros(Mm.shape, bool)
    rw = max(r for x, y, r, cut in copper_circles(P1, bl_t)["hat"] if cut and (round(x + cx_, 6), round(y + cy_, 6)) in rng_)
    for x, y in rng_:
        near |= (X - (x - cx_)) ** 2 + (Y - (y - cy_)) ** 2 <= (rw + 0.05) ** 2
    nfar = int(((Mm ^ Mt) & ~near).sum())
    (S.ok if nfar == 0 else S.bad)(gr, "медь %s и P2_HAT растром 0,025 мм: отличия только у колец (вне колец %d)" % (
        key, nfar))
    t_ = (d / "Проверка_DRC.txt").read_text(encoding="utf-8")
    mm = re.search(r"Итог: проверок (\d+), нарушений (\d+)", t_)
    (S.ok if mm and mm.group(2) == "0" else S.bad)(gt, "%s\\Проверка_DRC.txt: %s" % (
        TD.TRIM_DIR, mm.group(0) if mm else "нет итога"))
    for nm_, txt_ in (("%s\\README.txt" % TD.TRIM_DIR, rt_txt), ("%s\\Проверка_DRC.txt" % TD.TRIM_DIR, t_)):
        bad_ = [ch for ch in ("—", "–") if ch in txt_]
        (S.ok if not bad_ else S.bad)(gt, "%s: без длинного и среднего тире" % nm_)
        hits = sorted(set(re.findall(r"(?<![A-Za-z0-9])(?:%s|%s|%s)(?![A-Za-z0-9])" % (
            re.escape(C.tag), re.escape(tt), re.escape(tc or tt)), txt_)))
        (S.ok if not hits else S.bad)(gt, "%s: без тегов расчётов%s" % (nm_, "" if not hits else ", есть %s" % hits))
        (S.ok if "КСВН" not in txt_ else S.bad)(gt, "%s: без «КСВН»" % nm_)
        dd_ = sorted(set(re.findall(r"(?<![\w.,/\\])(\d+\.\d+)\s?%s" % UNITS, txt_)))
        (S.ok if not dd_ else S.bad)(gt, "%s: десятичная запятая%s" % (nm_, "" if not dd_ else ", точка в %s" % dd_[:4]))
    # ---- паспорт: раздел «Подгонка» против расчётов до и после подрезки
    b3a, b3b = BANDS[1][1:]
    f3 = (b3a, 0.5 * (b3a + b3b), b3b)
    for lab, t_run in (("до подрезки", tt), ("после подрезки", tc)):
        if not t_run:
            continue
        r_ = Run(t_run)
        s_ = "K_стU B8 %s, B3 %s (на %s МГц %s" % (
            nf(r_.kband(*BANDS[0][1:])[0]), nf(r_.kband(*BANDS[1][1:])[0]), " / ".join("%d" % round(1000 * f) for f in f3),
            " / ".join(nf(float(np.interp(f, r_.f, r_.K))) for f in f3))
        (S.ok if s_ in sec7 else S.bad)(gn, "паспорт, подгонка, %s: «%s» (расчёт)" % (lab, s_))
        mins = [f for f, k in r_.minima(*BANDS[1][1:])]
        s_ = "минимумы K_стU в B3 на %s МГц" % " и ".join("%d" % round(1000 * f) for f in mins)
        (S.ok if s_ in sec7 else S.bad)(gn, "паспорт, подгонка, %s: «%s» (расчёт)" % (lab, s_))
    (S.ok if "Подстроечных элементов в конструкции нет" not in C.T else S.bad)(
        gt, "паспорт: нет «подстроечных элементов нет» (есть плата под подрезку)")
    for s_ in ("плату диска снять", "на наружной кромке каждого кольца перемычки, на обоих кольцах одинаково",
               "измерять K_стU в B3 после каждого шага", "вышел нижний край B3), плата не годится",
               "Если K_стU выше нормы"):
        (S.ok if s_ in sec7 else S.bad)(gt, "паспорт, подгонка: «%s»" % s_)
    # ---- доля годных: сводка, раздел допусков п. 3 и «Подгонка» против json (свой разбор)
    yp = C.yield_path or (TD.sources(C.tag).get("yield"))
    if not yp or not Path(yp).exists():
        S.warn(gn, "json доли годных не найден (ключ --yield или pkg\\trim_sources.json), сверка доли годных пропущена")
        yph_ = [s_ for s_ in ("без подстройки около", "с платой шляпы под подрезку и подрезкой около") if s_ in C.T]
        (S.ok if not yph_ and "Доля годных не посчитана" in C.T.replace("Доля годных для этого исполнения не "
                                                                         "посчитана", "Доля годных не посчитана")
         else S.bad)(gt, "паспорт: доли годных нет, и она не приводится как посчитанная%s" % (
            "" if not yph_ else ", есть %s" % yph_))
    else:
        C.yield_checked = True
        Y = yield_expect(yp)
        pat = (r"без подстройки около (\d+) % при σ подтрава ([\d,]+) мм и около (\d+) % при ([\d,]+) мм, с платой шляпы "
               r"под подрезку и подрезкой около (\d+) % и (\d+) %")
        exp_ = (str(Y[0][1]), fm(Y[0][0], 4), str(Y[1][1]), fm(Y[1][0], 4), str(Y[0][2]), str(Y[1][2])) \
            if len(Y) >= 2 else None
        # раздел допусков ищется по названию (без проверочного расчёта модели он 3.3, с ним 3.4)
        mt_ = re.search(r"^ 3\.(\d+) Допуски", C.pas, re.M)
        tol_ = ""
        if mt_:
            rest_ = C.pas[mt_.end():]
            mn_ = re.search(r"^ 3\.\d+ ", rest_, re.M)
            tol_ = flat(rest_[:mn_.start()] if mn_ else rest_)
        for where, txt_ in (("сводка", flat(C.pas.split(" 3.1 Модель")[0])),
                            ("п. 3.%s" % (mt_.group(1) if mt_ else "?"), tol_), ("подгонка", sec7)):
            mm = re.search(pat, txt_)
            S.eq(gn, "паспорт, %s: доля годных как в json суперпозиции (%s)" % (where, Path(yp).name),
                 mm.groups() if mm else None, exp_)
        third = Y[0][1] / 100.0
        s_ = "без подстройки годных около трети" if abs(third - 1 / 3) <= 0.03 else None
        if s_:
            ok_ = s_ in C.T and "серия только с подрезкой кольца перемычки по измерению K_стU" in C.T and \
                "Номинал по расчёту в норме" in C.T
            (S.ok if ok_ else S.bad)(gt, "паспорт: прямой вывод «номинал по расчёту в норме, %s, серия только с "
                                         "подрезкой кольца перемычки по измерению K_стU»" % s_)
        # перенесённые отклонения: у исполнения на стойках они названы по длине стоек и взяты из прежнего варианта
        tr_ = "в оценке они взяты из расчётов прежнего варианта антенны" if getattr(C, "STI", None) else \
            "перенесены с предыдущей точки"
        for s_ in ("Основа оценки. Суперпозиция одиночных отклонений", tr_,
                   "Совместные отклонения расчётом не проверены", "кабель, маска и воздух под прокладкой в оценку не",
                   "Подрезка в оценке предполагается точной, на изделиях она не проверена",
                   "оценки скорее оптимистичны"):
            (S.ok if s_ in C.T else S.bad)(gt, "паспорт, основа доли годных: «%s»" % s_)
    C.ntrim = S.n_ok() - n0


# ============================================================================================ итог в паспорт
def passport_note(C, S):
    p = C.pas_path
    if not p.exists():
        return
    base = C.pas.rstrip("\n")
    items = re.findall(r"^   (\d+)\) ", pas_section(base, "ЧТО ПРОВЕРЕНО"), re.M)
    k = int(items[-1]) + 1 if items else 1
    nsh = len(C.sheets)
    nb = S.n_bad()
    nd, nh, nr = S.n_ok("обозначения"), (C.nholes[0] if hasattr(C, "nholes") else 0), S.n_ok("размеры")
    nfg, nvs, nn = getattr(C, "nfig", 0), getattr(C, "nvis", 0), S.n_ok("числа")
    txt = ("%s (make_package_cube.py, без запуска решателя). Обозначения на %d %s ЕСКД, в таблице состава "
           "сборочного чертежа, в паспорте, в наглядном комплекте, в README папок и в заголовке макроса одинаковы и "
           "совпадают со строкой семейства в правилах КД (%d %s). Отверстия плат в файлах сверловки, таблицах "
           "отверстий чертежей, DXF 1:1 и модели совпадают (%d %s), медь в фотошаблонах и DXF 1:1 чертежей совпадает "
           "до 0,005 мм, диаметры меди, контуры плат, высоты, длины штырей, %s прокладка на листах совпадают с "
           "моделью и правилами производства (%d %s). Числа паспорта совпадают с файлами расчёта, с надписями "
           "графиков и с таблицей наглядного листа 2 (%d %s, из них %d по графикам и %d по наглядному листу)." % (
               MARK, nsh, plural(nsh, "листе", "листах", "листах"), nd, plural(nd, "сверка", "сверки", "сверок"),
               nh, plural(nh, "отверстие", "отверстия", "отверстий"),
               "покупные стойки, винты и" if getattr(C, "STI", None) else "втулки и",
               nr, plural(nr, "сверка", "сверки", "сверок"),
               nn, plural(nn, "сверка", "сверки", "сверок"), nfg, nvs))
    nt = getattr(C, "ntrim", 0)
    if nt:
        txt += (" Плата шляпы под подрезку сверена как остальные платы (файлы, обозначение исполнения, контур, отверстия "
                "и медь против её расчёта, отличие от основной платы шляпы только в кольцах), раздел «Подгонка» с "
                "расчётами до и после подрезки%s (%d %s)." % (
                    ", доля годных с json суперпозиции" if getattr(C, "yield_checked", False) else
                    ", доли годных нет, она не посчитана", nt, plural(nt, "сверка", "сверки", "сверок")))
    txt += " Расхождений нет." if nb == 0 else " Расхождений %d, они перечислены в отчёте сборщика." % nb
    import textwrap
    lines = textwrap.wrap(txt, width=116, initial_indent="   %d) " % k, subsequent_indent="      ",
                          break_long_words=False, break_on_hyphens=False)
    p.write_text(base + "\n" + "\n".join(lines) + "\n\n", encoding="utf-8")


# ============================================================================================ главная
def main(argv):
    args = [x for x in argv if not x.startswith("--")]
    opts = {x.split("=")[0]: (x.split("=", 1)[1] if "=" in x else "1") for x in argv if x.startswith("--")}
    if len(args) != 2:
        print(__doc__)
        return 2
    tag, out = args[0], Path(args[1]).resolve()
    t_start = time.time()
    mp = RUNS / tag / "metrics.json"
    if not mp.exists():
        print("нет %s" % mp)
        return 2
    m = json.load(open(mp, encoding="utf-8"))
    if m.get("error") or (m.get("params") or {}).get("dry"):
        print("расчёт %s не годится для пакета (ошибка или только построение)" % tag)
        return 2
    fd_run = m.get("solver") == "FD"                       # частотный решатель (fd2runs.py): ДН может не быть
    for f in ("s11.npz",) + (() if fd_run else ("ff.npz",)):
        if not (RUNS / tag / f).exists():
            print("нет %s" % (RUNS / tag / f))
            return 2
    if fd_run:
        print("расчёт частотным решателем: gen_cst с ключом --solver fd%s" % (
            "" if (RUNS / tag / "ff.npz").exists() else "; ДН в расчёте нет (нет ff.npz), пакет без ДН"), flush=True)
    std = (HERE / tag).resolve()                           # обычное место пакета: pkg\<тег>
    work = CHECK_ROOT / tag / ("make" if str(out).lower() == str(std).lower() else "make_%s" % hashlib.sha1(
        str(out).lower().encode("utf-8")).hexdigest()[:8])
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    only = [s for s in opts.get("--only", "").split(",") if s]
    todo = [] if "--check-only" in opts else [g for g in GENS if not only or g[0] in only]
    status = []
    yp = opts.get("--yield") or None                       # json доли годных (иначе pkg\trim_sources.json по тегу)
    for key, script, part in todo:
        extra = ["--recheck"] if key == "cst" and "--cst-recheck" in opts else []
        if key == "cst" and fd_run:
            extra.append("--solver=fd")
        if key in ("pcb", "doc") and yp:
            extra.append("--yield=%s" % yp)
        if key == "doc":                                   # старые рисунки и паспорт не должны пережить пересборку
            if (out / "04_Характеристики").exists():
                shutil.rmtree(out / "04_Характеристики")
            if (out / "ПАСПОРТ.txt").exists():
                (out / "ПАСПОРТ.txt").unlink()
        rc, dt, logp = run_gen(key, script, tag, out, extra, work)
        status.append((key, part, rc, dt, logp))
        if rc != 0 and "--keep-going" not in opts:
            print("\nГенератор %s завершился с кодом %d, сборка остановлена (журнал %s)" % (script, rc, logp))
            break
    gen_bad = [s for s in status if s[2] != 0]
    # сверка
    print("\n=== сверка пакета %s" % out, flush=True)
    S = Sverka()
    try:
        C = load_ctx(tag, out, work, S, yp)
        for fn in (check_structure, check_designations, check_dimensions, check_film, check_stands, check_numbers,
                   check_texts, check_order, check_kd, check_trim):
            try:
                fn(C, S)
            except Exception as e:                         # noqa: BLE001
                import traceback
                S.bad(fn.__name__, "сверка упала: %r" % e)
                traceback.print_exc()
        if not gen_bad and C.pas_path.exists():
            passport_note(C, S)
    except Exception as e:                                 # noqa: BLE001
        import traceback
        traceback.print_exc()
        S.bad("сверка", "сверка не выполнена: %r" % e)
    # отчёт
    L = ["Сборка пакета %s -> %s, %s" % (tag, out, time.strftime("%d.%m.%Y %H:%M")), ""]
    L.append("Генераторы")
    for key, part, rc, dt, logp in status:
        L.append("  %-4s %-36s код %d, %.1f мин, журнал %s" % (key, part, rc, dt / 60, logp))
    if not status:
        L.append("  не запускались (--check-only)")
    L += ["", "Сверка: верно %d, расхождений %d, замечаний %d" % (S.n_ok(), S.n_bad(),
                                                                sum(1 for r in S.rows if r[1] is None))]
    for grp in ("состав", "обозначения", "размеры", "числа", "тексты"):
        L.append("  %-12s верно %d, расхождений %d" % (grp, S.n_ok(grp), S.n_bad(grp)))
    bad = [r for r in S.rows if r[1] is False]
    if bad:
        L += ["", "РАСХОЖДЕНИЯ"] + ["  [%s] %s" % (gr, t) for gr, ok, t in bad]
    wr = [r for r in S.rows if r[1] is None]
    if wr:
        L += ["", "ЗАМЕЧАНИЯ"] + ["  [%s] %s" % (gr, t) for gr, ok, t in wr]
    L += ["", "ВСЕ СВЕРКИ"] + ["  %s [%s] %s" % ("+" if ok else "-" if ok is False else "?", gr, t) for gr, ok, t in S.rows]
    files = sorted(p for p in out.rglob("*") if p.is_file())
    size = sum(p.stat().st_size for p in files)
    L += ["", "Пакет: файлов %d, %.1f МБ" % (len(files), size / 2 ** 20)]
    for t in TOP:
        q = out / t
        if q.is_dir():
            fs = [p for p in q.rglob("*") if p.is_file()]
            L.append("  %-20s файлов %4d, %8.1f МБ" % (t, len(fs), sum(p.stat().st_size for p in fs) / 2 ** 20))
        elif q.exists():
            L.append("  %-20s %8.1f КБ" % (t, q.stat().st_size / 1024))
    L.append("Время сборки %.1f мин" % ((time.time() - t_start) / 60))
    (work / "Сверка_пакета.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    (work / "Сверка_пакета.json").write_text(json.dumps(dict(tag=tag, out=str(out), gens=[(s[0], s[2], round(s[3], 1))
                                                                                         for s in status],
                                                             rows=S.rows), ensure_ascii=False, indent=1),
                                             encoding="utf-8")
    head = L[:L.index("ВСЕ СВЕРКИ") - 1] if "ВСЕ СВЕРКИ" in L else L
    print("\n".join(head))
    print("Пакет: %d файлов, %.1f МБ. Отчёт сверки: %s" % (len(files), size / 2 ** 20, work / "Сверка_пакета.txt"))
    if gen_bad:
        return 2
    return 0 if S.n_bad() == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
