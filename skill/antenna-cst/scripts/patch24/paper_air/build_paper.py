# -*- coding: utf-8 -*-
r"""Сборка микростатьи о патч-антенне 2,45 ГГц правой круговой поляризации с воздушным зазором (DOCX и PDF).

  build_paper.py [--facts <facts.json>] [--figs <папка рисунков>] [--out <папка вывода>] [--no-pdf] [--no-figs]

Читает data\facts.json и figs\fig*.png, которые готовит paper_figs.py, пишет в out\:
  Статья_патч_КП_воздушный_зазор_2,45ГГц.docx и .pdf, страницы PDF в out\pages\стр_NN.png (для просмотра глазами).

Все числа текста берутся из facts.json (поля t и v) или вычисляются здесь из его значений (функция D), ручного ввода
чисел нет. После сборки каждое число текста сверяется с числами facts.json и с вычисленными здесь (check_numbers),
непроверенное число даёт код выхода 2. Проверяются также длинное тире, «КСВН», десятичные точки, служебные имена.

Измеренные ДН. Если в data\dn_meas лежат файлы по data\МЕРИТЬ_ДН_README.txt, а facts.json старше них, сначала
запускается paper_figs.py (он рисует figs\fig6_patterns_meas.png и дописывает facts.meas_dn, meas_ku, meas_ke).
Раздел «Диаграммы направленности» тогда получает рисунок сравнения, таблицу и текст, столбец «Измерение» итоговой
таблицы заполняется. Без файлов в разделе стоит пометка, что измерения будут добавлены.

Вёрстка. A4, поля 18 мм, Times New Roman 10, формулы Word (OMML) с номерами, рисунки и таблицы с подписями, список
литературы в порядке первого упоминания. Ширина рисунков берётся из facts.json (width_cm: рисунки нарисованы сразу
в размере вёрстки), вручную её можно задать в FIG_W. После выгрузки PDF печатается свободное
место внизу каждой страницы: пустоту перед рисунком убирает FIG_DEFER (рисунок ставится после следующего блока
текста), затем страницы out\pages\стр_NN.png надо просмотреть.

Нужен python-docx и pywin32 (Word): если их нет в текущем Python (Python CST), скрипт перезапускается системным.
Код выхода: 0 - всё в порядке, 1 - замечания, 2 - ошибка проверки текста."""
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
NAME = "Статья_патч_КП_воздушный_зазор_2,45ГГц"
CST_PY = Path(r"C:\Program Files\CST Studio Suite 2026\Python\python.exe")


# ====================================================================== python-docx: перезапуск системным Python
def _python_candidates():
    c = []
    for nm in ("python", "python3"):
        p = shutil.which(nm)
        if p and "WindowsApps" not in p:
            c.append([p])
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Python"
    if base.exists():
        for d in sorted(base.glob("Python3*"), reverse=True):
            if (d / "python.exe").exists():
                c.append([str(d / "python.exe")])
    p = shutil.which("py")
    if p:
        c.append([p, "-3"])
    out, seen = [], set()
    for x in c:
        k = os.path.normcase(x[0])
        if k not in seen and os.path.normcase(sys.executable) != k:
            seen.add(k)
            out.append(x)
    return out


def ensure_docx(argv):
    try:
        import docx  # noqa: F401
        import win32com.client  # noqa: F401
        return
    except ImportError:
        pass
    if os.environ.get("PAPER_AIR_REEXEC"):
        print("ОШИБКА: нет python-docx или pywin32 и после перезапуска")
        sys.exit(2)
    env = dict(os.environ, PAPER_AIR_REEXEC="1", PYTHONIOENCODING="utf-8")
    for exe in _python_candidates():
        try:
            ok = subprocess.run(exe + ["-c", "import docx, win32com.client"], capture_output=True, env=env,
                                timeout=120).returncode == 0
        except (OSError, subprocess.SubprocessError):
            ok = False
        if ok:
            print("python-docx нет в %s, перезапуск: %s" % (sys.executable, " ".join(exe)))
            sys.stdout.flush()
            sys.exit(subprocess.call(exe + [str(Path(__file__).resolve())] + argv[1:], env=env))
    print("ОШИБКА: не найден Python с python-docx и pywin32")
    sys.exit(2)


if __name__ == "__main__":
    ensure_docx(sys.argv)

from docx import Document  # noqa: E402
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement, parse_xml  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Mm, Pt, RGBColor  # noqa: E402


# ====================================================================== оформление
FONT = "Times New Roman"
BODY_PT = 10                                  # основной текст (как в шаблоне прошлой статьи; иначе объём больше 5 страниц)
SMALL_PT = 9                                  # аннотация, подписи, литература
TABLE_PT = 9
MARG_MM = dict(left=18, right=18, top=18, bottom=18)
TW_CM = (210 - MARG_MM["left"] - MARG_MM["right"]) / 10.0      # ширина текста
INDENT_CM = 1.0
NBSP, THIN, NBHY, MINUS = "\u00a0", "\u2009", "\u2011", "\u2212"
UDC = "621.396.67"
AUTHORS = "[Авторы]"
ORG = "[Организация]"
# ширина рисунков в статье, см: по умолчанию из facts.json (width_cm, рисунки нарисованы сразу в этом размере, кегль
# подписей на них не меньше 7,5 пт); здесь можно задать ширину вручную, но тогда уменьшится и кегль на рисунке
FIG_W = {}
# на сколько блоков текста отложить рисунок, чтобы заполнить пустоту внизу страницы (подбирается по страницам PNG)
FIG_DEFER = {"fig1": 2, "fig5": 1}
VOID_PT = 60                                  # пустота внизу страницы (кроме последней), о которой сообщается, пт
FIT_STEPS = (1.0,)                            # масштаб ширины рисунков (уменьшение отключено: оно мельчит подписи)
FIG_SCALE = [1.0]                             # текущий масштаб (меняет main)
PAGES_OK = (5, 5)                             # ожидаемое число страниц («около 5»)

# обозначения (разметка: *курсив*, **жирный**, _{нижний индекс}, ^{верхний индекс}; в индексе допускается *курсив*)
KST = "*K*_{ст*U*}"
F0S = "*f*_{0}"
L0S = "λ_{0}"
W05 = "2θ_{0,5р}"
GR, DR = "*G*_{*R*}", "*D*_{*R*}"
FU, FV, QU, QV = "*f*_{*u*}", "*f*_{*v*}", "*Q*_{*u*}", "*Q*_{*v*}"
DPSI = "Δψ"
EPSQ = "ε_{экв}"


# ====================================================================== числа: только из facts.json
def fc(x, nd=2):
    """Число с десятичной запятой, половина округляется вверх (1,125 -> 1,13), минус U+2212."""
    q = Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    s = format(q, "f")
    if s.lstrip("-").strip("0.") == "":
        s = s.lstrip("-")
    return s.replace(".", ",").replace("-", MINUS)


def fint(n):
    """Целое с неразрывным пробелом между тысячами: 1 461 672."""
    return "{:,}".format(int(n)).replace(",", NBSP)


class Facts:
    """Доступ к facts.json по пути через «/» (ключи вида 2.400 содержат точку): t - готовый текст, v - значение."""

    def __init__(self, path):
        self.path = Path(path)
        self.d = json.loads(self.path.read_text(encoding="utf-8"))
        self.derived = set()                         # числа, вычисленные здесь из значений facts

    def node(self, path):
        o = self.d
        for k in path.split("/"):
            o = o[int(k)] if isinstance(o, list) else o[k]
        return o

    def t(self, path):
        o = self.node(path)
        return o["t"] if isinstance(o, dict) else str(o)

    def v(self, path):
        o = self.node(path)
        return o["v"] if isinstance(o, dict) else o

    def has(self, path):
        try:
            self.node(path)
            return True
        except (KeyError, IndexError, ValueError, TypeError):
            return False

    def D(self, value, nd=2):
        """Число, вычисленное сборщиком из значений facts: форматируется и запоминается для сверки."""
        s = fc(value, nd)
        self.derived.add(s.lstrip(MINUS))
        return s

    def Dint(self, n):
        self.derived.add(str(int(n)))
        return fint(n)


# ====================================================================== OMML (формулы Word)
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
FUNCS = ("tg", "arctg", "ln", "lg", "sin", "cos", "arg")


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def m_run(text, plain_=False, size=24):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain_ else ""
    return ('<m:r>%s<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:sz w:val="%d"/>'
            '<w:szCs w:val="%d"/></w:rPr><m:t xml:space="preserve">%s</m:t></m:r>' % (sty, size, size, _esc(text)))


def _is_latin(c):
    return ("a" <= c <= "z") or ("A" <= c <= "Z")


class Math:
    r"""Подмножество LaTeX -> OMML: \frac{}{}, \sqrt{}, x_{}, x^{}, \left( \right), \left| \right|, \left[ \right],
    \text{}, функции \tg \arctg \ln \sin, \quad, \cdot, \, . Латинские буквы курсивом, греческие, русские и цифры
    прямо (как принято в отечественной литературе)."""

    def __init__(self, s, size=24):
        self.s, self.i, self.size = s, 0, size

    def run(self, t, plain_):
        return m_run(t, plain_, self.size)

    def group(self):
        if self.i < len(self.s) and self.s[self.i] == "{":
            self.i += 1
            out = self.seq(stop="}")
            self.i += 1
            return out
        c = self.s[self.i]
        self.i += 1
        return [self.run(c, not _is_latin(c))]

    def raw(self):
        assert self.s[self.i] == "{"
        j = self.s.index("}", self.i)
        t = self.s[self.i + 1:j]
        self.i = j + 1
        return t

    def seq(self, stop=None):
        out = []
        while self.i < len(self.s):
            c = self.s[self.i]
            if stop == "}" and c == "}":
                return out
            if stop == "right" and self.s.startswith("\\right", self.i):
                return out
            if self.s.startswith("\\,", self.i):
                self.i += 2
                out.append(self.run(THIN, True))
                continue
            if c == "\\":
                mm = re.match(r"\\([A-Za-z]+)", self.s[self.i:])
                nm = mm.group(1)
                self.i += len(mm.group(0))
                if nm == "frac":
                    a = self.group()
                    b = self.group()
                    out.append("<m:f><m:num>%s</m:num><m:den>%s</m:den></m:f>" % ("".join(a), "".join(b)))
                elif nm == "sqrt":
                    a = self.group()
                    out.append('<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>%s</m:e></m:rad>'
                               % "".join(a))
                elif nm == "text":
                    out.append(self.run(self.raw(), True))
                elif nm in FUNCS:
                    out.append(self.run(nm + THIN, True))
                elif nm == "quad":
                    out.append(self.run("\u2003", True))
                elif nm == "cdot":
                    out.append(self.run("\u00b7", True))
                elif nm == "left":
                    beg = self.s[self.i]
                    self.i += 1
                    inner = self.seq(stop="right")
                    self.i += len("\\right")
                    end = self.s[self.i]
                    self.i += 1
                    out.append('<m:d><m:dPr><m:begChr m:val="%s"/><m:endChr m:val="%s"/></m:dPr><m:e>%s</m:e></m:d>'
                               % (_esc(beg), _esc(end), "".join(inner)))
                else:
                    raise ValueError("формула: неизвестная команда \\%s" % nm)
                continue
            if c in "_^":
                base = out.pop() if out else self.run("", True)
                self.i += 1
                g1 = self.group()
                other = "^" if c == "_" else "_"
                if self.i < len(self.s) and self.s[self.i] == other:
                    self.i += 1
                    g2 = self.group()
                    sub, sup = (g1, g2) if c == "_" else (g2, g1)
                    out.append("<m:sSubSup><m:e>%s</m:e><m:sub>%s</m:sub><m:sup>%s</m:sup></m:sSubSup>"
                               % (base, "".join(sub), "".join(sup)))
                elif c == "_":
                    out.append("<m:sSub><m:e>%s</m:e><m:sub>%s</m:sub></m:sSub>" % (base, "".join(g1)))
                else:
                    out.append("<m:sSup><m:e>%s</m:e><m:sup>%s</m:sup></m:sSup>" % (base, "".join(g1)))
                continue
            if c == "{":
                out.append("".join(self.group()))
                continue
            self.i += 1
            if c == " ":
                continue
            out.append(self.run(c, not _is_latin(c)))
        return out

    def xml(self):
        body = "".join(self.seq())
        return ('<m:oMathPara xmlns:m="%s" xmlns:w="%s"><m:oMathParaPr><m:jc m:val="center"/></m:oMathParaPr>'
                '<m:oMath>%s</m:oMath></m:oMathPara>' % (M_NS, W_NS, body))


# ====================================================================== построитель документа
def plain(text):
    """Текст без разметки (для проверок)."""
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    t = re.sub(r"\*([^*]+)\*", r"\1", t)
    return re.sub(r"[_^]\{([^}]*)\}", r"\1", t)


class Builder:
    """Два прохода: первый собирает порядок рисунков, таблиц, формул и ссылок, второй пишет документ."""

    def __init__(self, plan=None):
        self.doc = Document()
        self.plan = plan
        self.figs, self.tabs, self.eqs, self.cites = [], [], [], []
        self.texts = []                              # текст для проверок (без литературы и формул)
        self.all_texts = []                          # весь текст, включая литературу и формулы
        self.in_refs = False
        self._last_par = None
        self.pending = None                          # отложенный рисунок: [сколько блоков текста пропустить, вставка]
        self._setup()

    # --- нумерация (номера известны во втором проходе)
    def _no(self, kind, key):
        return (self.plan[kind].index(key) + 1) if (self.plan and key in self.plan[kind]) else 0

    def fref(self, key):
        return str(self._no("figs", key))

    def tref(self, key):
        return str(self._no("tabs", key))

    def eref(self, key):
        return "(%d)" % self._no("eqs", key)

    def cite(self, *keys):
        for k in keys:
            if k not in self.cites:
                self.cites.append(k)
        order = self.plan["cites"] if self.plan else self.cites
        nums = sorted(order.index(k) + 1 for k in keys if k in order)
        return "[%s]" % ", ".join(str(n) for n in nums) if nums else "[0]"

    # --- оформление
    def _fonts(self, rpr_owner):
        rpr = rpr_owner.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts")
            rpr.insert(0, rf)
        for a in list(rf.attrib):
            if "heme" in a:
                del rf.attrib[a]
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(a), FONT)

    @staticmethod
    def _lang(rpr_owner):
        rpr = rpr_owner.get_or_add_rPr()
        for old in rpr.findall(qn("w:lang")):
            rpr.remove(old)
        el = OxmlElement("w:lang")
        el.set(qn("w:val"), "ru-RU")
        el.set(qn("w:eastAsia"), "ru-RU")
        el.set(qn("w:bidi"), "ar-SA")
        rpr.append(el)

    @staticmethod
    def no_hyph(par):
        ppr = par._p.get_or_add_pPr()
        if ppr.find(qn("w:suppressAutoHyphens")) is None:
            sa = OxmlElement("w:suppressAutoHyphens")
            ppr.insert_element_before(sa, "w:kinsoku", "w:wordWrap", "w:overflowPunct", "w:topLinePunct",
                                      "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd", "w:snapToGrid",
                                      "w:spacing", "w:ind", "w:contextualSpacing", "w:mirrorIndents",
                                      "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment",
                                      "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr",
                                      "w:sectPr", "w:pPrChange")

    def _setup(self):
        doc = self.doc
        sett = doc.settings.element                  # автоматический перенос слов (язык текста русский)
        ah = OxmlElement("w:autoHyphenation")
        ah.set(qn("w:val"), "true")
        hl = OxmlElement("w:consecutiveHyphenLimit")
        hl.set(qn("w:val"), "2")
        dts = sett.find(qn("w:defaultTabStop"))
        if dts is not None:
            dts.addnext(ah)
        else:
            sett.append(ah)
        ah.addnext(hl)
        sec = doc.sections[0]
        sec.page_width, sec.page_height = Mm(210), Mm(297)
        sec.left_margin, sec.right_margin = Mm(MARG_MM["left"]), Mm(MARG_MM["right"])
        sec.top_margin, sec.bottom_margin = Mm(MARG_MM["top"]), Mm(MARG_MM["bottom"])
        sec.footer_distance = Mm(10)
        sec.header_distance = Mm(10)
        st = doc.styles["Normal"]
        st.font.name = FONT
        st.font.size = Pt(BODY_PT)
        self._fonts(st.element)
        pf = st.paragraph_format
        pf.line_spacing = 1.0
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        pf.first_line_indent = Cm(INDENT_CM)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.widow_control = True
        self._lang(st.element)
        h = doc.styles["Heading 1"]
        h.font.name = FONT
        h.font.size = Pt(BODY_PT)
        h.font.bold = True
        h.font.italic = False
        h.font.color.rgb = RGBColor(0, 0, 0)
        self._fonts(h.element)
        self._lang(h.element)
        hp = h.paragraph_format
        hp.space_before = Pt(6)
        hp.space_after = Pt(2)
        hp.keep_with_next = True
        hp.first_line_indent = Cm(INDENT_CM)
        hp.left_indent = Cm(0)
        hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        hp.line_spacing = 1.0
        fp = sec.footer.paragraphs[0]                # номер страницы внизу по центру
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fp.paragraph_format.first_line_indent = Cm(0)
        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), "PAGE")
        r = OxmlElement("w:r")
        t = OxmlElement("w:t")
        t.text = "1"
        r.append(t)
        fld.append(r)
        fp._p.append(fld)

    def props(self, title, date):
        cp = self.doc.core_properties
        cp.title = title
        cp.subject = "Статья"
        cp.author = AUTHORS
        cp.last_modified_by = AUTHORS
        cp.comments = ""
        cp.keywords = ""
        cp.created = date
        cp.modified = date
        cp.revision = 1
        cp.language = "ru-RU"
        pkg = self.doc.part.package                  # миниатюра пустой страницы шаблона python-docx не нужна
        for rid, rel in list(pkg.rels.items()):
            if rel.reltype.endswith("/metadata/thumbnail"):
                del pkg.rels[rid]

    def rich(self, par, text, size=None, bold=False, italic=False):
        text = text.replace("K_стU", KST)
        # неразрывный пробел между числом и единицей, вокруг знаков сравнения и короткой формулы в строке
        text = re.sub(r"(\d) (?=(?:(?:мм|см|мкм|МГц|ГГц|дБи|дБ|Ом|пФ|мин|м)(?![А-Яа-яёЁ])|%|°))", r"\1" + NBSP, text)
        text = re.sub(r" ([≤≥=≈<>]) ", NBSP + r"\1" + NBSP, text)
        text = re.sub(r"(?<=[\w)*}|²°]) ([+−]) (?=[\w(*|√])", NBSP + r"\1" + NBSP, text)
        text = re.sub(r"(?<=[А-Яа-яёЁ]) (?=\d{1,3}(?:,\d{1,2})?[.;,)](?:\s|$))", NBSP, text)
        text = re.sub(r"(рисунк\w*|таблиц\w*|раздел\w*) (?=\d)", r"\1" + NBSP, text)
        text = re.sub(r"(?<![\w])([абвг]\)) (?=\S)", r"\1" + NBSP, text)         # «а) вид сверху» не рвётся
        text = re.sub(r"(?<=\d) (?=λ)", NBSP, text)                              # «0,328 λ0»
        text = text.replace("tg δ", "tg" + NBSP + "δ")                           # «tg δ» не рвётся
        text = re.sub(r" (?=\[\d+(?:, \d+)*\])", NBSP, text)                     # ссылка не уходит на новую строку
        self.all_texts.append(plain(text))
        if not self.in_refs:
            self.texts.append(plain(text))
        text = re.sub(r"(?<=\d)-(?=\d)", NBHY, text)             # диапазон чисел не переносится по дефису
        tok = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|_\{[^}]*\}|\^\{[^}]*\}|\n)")
        pos = 0
        def run(t, b=False, i=False, sub=False, sup=False):
            if not t:
                return
            r = par.add_run(t)
            if bold or b:
                r.bold = True
            if italic or i:
                r.italic = True
            if sub:
                r.font.subscript = True
            if sup:
                r.font.superscript = True
            if size:
                r.font.size = Pt(size)
        for m in tok.finditer(text):
            run(text[pos:m.start()])
            t = m.group(0)
            if t == "\n":
                par.add_run().add_break()
            elif t.startswith("**"):
                run(t[2:-2], b=True)
            elif t.startswith("*"):
                run(t[1:-1], i=True)
            else:                                    # индекс: внутри допускается *курсив*
                for part in re.split(r"(\*[^*]+\*)", t[2:-1]):
                    it = len(part) > 2 and part.startswith("*") and part.endswith("*")
                    run(part[1:-1] if it else part, i=it, sub=t.startswith("_{"), sup=t.startswith("^{"))
            pos = m.end()
        run(text[pos:])
        return par

    def flush(self):
        """Поставить отложенный рисунок (перед заголовком, таблицей, концом документа или по счётчику блоков)."""
        if self.pending:
            put = self.pending[1]
            self.pending = None
            put()

    def p(self, text, indent=True, align=None, size=None, before=0, after=0, keep=False, bold=False, italic=False):
        if self.pending and indent and align is None:        # начало нового блока текста (абзац с красной строки)
            if self.pending[0] <= 0:
                self.flush()
            else:
                self.pending[0] -= 1
        par = self.doc.add_paragraph()
        f = par.paragraph_format
        if not indent:
            f.first_line_indent = Cm(0)
        if align:
            par.alignment = {"center": WD_ALIGN_PARAGRAPH.CENTER, "left": WD_ALIGN_PARAGRAPH.LEFT,
                             "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]
        f.space_before = Pt(before)
        f.space_after = Pt(after)
        if keep:
            f.keep_with_next = True
        self.rich(par, text, size=size, bold=bold, italic=italic)
        self._last_par = par
        return par

    def h(self, text):
        self.flush()
        par = self.doc.add_paragraph(style="Heading 1")
        self.no_hyph(par)
        self.rich(par, text)
        return par

    def formula(self, key, latex):
        """Формула Word с номером справа (таблица без рамок)."""
        if self._last_par is not None:
            self._last_par.paragraph_format.keep_with_next = True
        if key not in self.eqs:
            self.eqs.append(key)
        xml = Math(latex, size=int(2 * BODY_PT)).xml()
        self.all_texts.append(re.sub(r"<[^>]+>", "", xml))
        t = self.doc.add_table(rows=1, cols=2)
        t.autofit = False
        self._tbl_layout(t, [TW_CM - 1.4, 1.4], borders=False)
        c0, c1 = t.cell(0, 0), t.cell(0, 1)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.first_line_indent = Cm(0)
        p0.paragraph_format.space_before = Pt(2)
        p0.paragraph_format.space_after = Pt(2)
        p0._p.append(parse_xml(xml))
        p1 = c1.paragraphs[0]
        p1.paragraph_format.first_line_indent = Cm(0)
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p1.add_run("(%d)" % self._no("eqs", key))
        for c in (c0, c1):
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        self._last_par = None

    def _tbl_layout(self, t, widths, borders=True, cell_mar=0.08):
        tbl = t._tbl
        tblPr = tbl.tblPr
        lay = OxmlElement("w:tblLayout")
        lay.set(qn("w:type"), "fixed")
        tblPr.append(lay)
        tw = OxmlElement("w:tblW")
        tw.set(qn("w:w"), str(int(sum(widths) / 2.54 * 1440)))
        tw.set(qn("w:type"), "dxa")
        for old in tblPr.findall(qn("w:tblW")):
            tblPr.remove(old)
        tblPr.append(tw)
        bd = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            el = OxmlElement("w:" + edge)
            el.set(qn("w:val"), "single" if borders else "nil")
            if borders:
                el.set(qn("w:sz"), "4")
                el.set(qn("w:space"), "0")
                el.set(qn("w:color"), "000000")
            bd.append(el)
        tblPr.append(bd)
        mar = OxmlElement("w:tblCellMar")
        for edge in ("left", "right"):
            el = OxmlElement("w:" + edge)
            el.set(qn("w:w"), str(int(cell_mar / 2.54 * 1440)))
            el.set(qn("w:type"), "dxa")
            mar.append(el)
        tblPr.append(mar)
        grid = tbl.tblGrid
        for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
            gc.set(qn("w:w"), str(int(w / 2.54 * 1440)))
        for row in t.rows:
            for c, w in zip(row.cells, widths):
                c.width = Cm(w)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER

    def table(self, key, title, header, rows, widths, align=None, font=TABLE_PT):
        self.flush()
        if key not in self.tabs:
            self.tabs.append(key)
        cp = self.p("Таблица %s – %s" % (self.tref(key), title), indent=False, align="left", before=6, after=3,
                    keep=True, size=SMALL_PT)
        self.no_hyph(cp)
        t = self.doc.add_table(rows=1 + len(rows), cols=len(header))
        t.autofit = False
        self._tbl_layout(t, widths)
        align = align or (["left"] + ["center"] * (len(header) - 1))
        def fill(cell, text, bold=False, al="left", keep=False, hyph=True):
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            par = cell.paragraphs[0]
            pf = par.paragraph_format
            pf.first_line_indent = Cm(0)
            pf.space_before = Pt(1)
            pf.space_after = Pt(1)
            if keep:
                pf.keep_with_next = True
            if not hyph:
                self.no_hyph(par)
            par.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER}[al]
            self.rich(par, str(text), size=font, bold=bold)
        for j, hd in enumerate(header):
            fill(t.rows[0].cells[j], hd, al="center", keep=True, hyph=False)
        for i, row in enumerate(rows):
            tr = t.rows[i + 1]
            cs = OxmlElement("w:cantSplit")
            cs.set(qn("w:val"), "true")
            tr._tr.get_or_add_trPr().append(cs)
            for j, val in enumerate(row):
                fill(tr.cells[j], val, al=align[j], keep=(i < len(rows) - 1))
        sp = self.doc.add_paragraph()                # отбивка после таблицы
        sp.paragraph_format.line_spacing = 0.5
        self._last_par = None
        return t

    def figure(self, key, path, caption, width_cm):
        """Рисунок с подписью. FIG_DEFER[key] = k переносит его за k следующих блоков текста (абзац с красной строки
        вместе с формулами и продолжением), чтобы заполнить пустоту внизу страницы; порядок номеров не меняется."""
        self.flush()
        if key not in self.figs:
            self.figs.append(key)
        k = int(FIG_DEFER.get(key, 0))
        if k > 0:
            self.pending = [k, lambda: self._put_figure(key, path, caption, width_cm)]
            return
        self._put_figure(key, path, caption, width_cm)

    def _put_figure(self, key, path, caption, width_cm):
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        f = par.paragraph_format
        f.first_line_indent = Cm(0)
        f.space_before = Pt(6)
        f.keep_with_next = True
        if self.plan is not None:
            par.add_run().add_picture(str(path), width=Cm(width_cm * FIG_SCALE[0]))
        cp = self.p("Рисунок %s – %s" % (self.fref(key), caption), indent=False, align="center", size=SMALL_PT,
                    before=2, after=6)
        cp.paragraph_format.keep_together = True
        self.no_hyph(cp)
        self._last_par = None


# ====================================================================== литература (проверенные записи)
REFS = {
    "sazonov": "Сазонов Д. М. Антенны и устройства СВЧ : учебник для вузов по специальности «Радиотехника». Москва : "
               "Высшая школа, 1988. 430, [2] с.",
    "panchenko": "Панченко Б. А., Нефедов Е. И. Микрополосковые антенны. Москва : Радио и связь, 1986. 144 с.",
    "balanis": "Balanis C. A. Antenna theory : analysis and design. 4th ed. Hoboken : Wiley, 2016. 1104 p.",
    "sharma": "Sharma P. C., Gupta K. C. Analysis and optimized design of single feed circularly polarized microstrip "
              "antennas // IEEE Transactions on Antennas and Propagation. 1983. Vol. 31, no. 6. P. 949-955. "
              "DOI 10.1109/TAP.1983.1143162.",
    "langston": "Langston W. L., Jackson D. R. Impedance, axial-ratio, and receive-power bandwidths of microstrip "
                "antennas // IEEE Transactions on Antennas and Propagation. 2004. Vol. 52, no. 10. P. 2769-2773. "
                "DOI 10.1109/TAP.2004.834421.",
    "lee": "Lee K. F., Tong K. F. Microstrip patch antennas : basic characteristics and some recent advances // "
           "Proceedings of the IEEE. 2012. Vol. 100, no. 7. P. 2169-2180. DOI 10.1109/JPROC.2012.2183829.",
    "hall": "Hall P. S. Probe compensation in thick microstrip patches // Electronics Letters. 1987. Vol. 23, no. 11. "
            "P. 606-607. DOI 10.1049/el:19870434.",
    "wu": "Broadband circularly polarized patch antenna with parasitic strips / J. Wu, Y. Yin, Z. Wang, R. Lian // "
          "IEEE Antennas and Wireless Propagation Letters. 2015. Vol. 14. P. 559-562. DOI 10.1109/LAWP.2014.2373823.",
    "khandamirov": "Исследование характеристик устройств СВЧ и антенн : учебно-методическое пособие / "
                   "В. Л. Хандамиров, В. М. Крехтунов, Ю. С. Русов, Е. В. Комиссарова. 2-е изд., испр. Москва : "
                   "Изд-во МГТУ им. Н. Э. Баумана, 2021. 74, [1] с.",
    "toh": "Toh B. Y., Cahill R., Fusco V. F. Understanding and measuring circular polarization // IEEE Transactions "
           "on Education. 2003. Vol. 46, no. 3. P. 313-318. DOI 10.1109/TE.2003.813519.",
}


# ====================================================================== вычисляемые величины (только из facts)
def derive(F):
    """Величины, которых нет в facts.json готовыми: считаются из его значений, форматируются через F.D."""
    X = {}
    lam0 = F.v("lambda0")                            # мм
    X["half_dpsi"] = F.D(F.v("modes/dphase_equal_amp") / 2.0, 0)    # Δψ/2, град
    X["pin_lam"] = F.D(F.v("geom/pin_height") / lam0, 3)            # высота штыря в длинах волн
    # полосы (по округлённым ширинам, которые напечатаны в тексте)
    kb, keb = F.v("kstu/calc/band_le_1_4/width_mhz"), F.v("ke/calc/axis_ge_0_7/width_mhz")
    X["band_ratio"] = F.D(kb / keb, 1)
    # потери на рассогласование при наибольшем K_стU в рабочей полосе (расчёт), дБ
    k = F.v("kstu/calc/max_in_band")
    g = (k - 1.0) / (k + 1.0)
    X["mismatch_db"] = F.D(-10.0 * math.log10(1.0 - g * g), 2)
    # моды в рабочей полосе: размах сдвига фаз и отношения амплитуд
    lo, hi = F.v("band/lo") * 1000 - 0.5, F.v("band/hi") * 1000 + 0.5
    md = [m for m in F.node("modes/data") if lo <= m["f_mhz"] <= hi]
    X["dpsi_min"] = F.D(min(m["arg_deg"]["v"] for m in md), 0)
    X["dpsi_max"] = F.D(max(m["arg_deg"]["v"] for m in md), 0)
    X["rho_min"] = F.D(min(m["abs"]["v"] for m in md), 2)
    X["rho_max"] = F.D(max(m["abs"]["v"] for m in md), 2)
    # самопроверка формулы (3): КЭ на оси по ρ и Δψ против КЭ на оси из дальнего поля
    err = 0.0
    zen = {e["f_mhz"]: e["zenith"]["v"] for e in F.node("ke/calc/cone_full")}
    for m in F.node("modes/data"):
        rho, dps = m["abs"]["v"], math.radians(m["arg_deg"]["v"])
        ke = math.tan(0.5 * math.asin(min(1.0, 2 * rho * math.sin(dps) / (1 + rho * rho))))
        if m["f_mhz"] in zen:
            err = max(err, abs(ke - zen[m["f_mhz"]]))
    X["f3_err"] = err
    # частоты будущих измерений ДН: края и центр рабочей полосы
    X["meas_f"] = "%s, %s и %s" % (F.t("band/lo"), F.t("f0"), F.t("band/hi"))
    X["n_ff"] = F.Dint(len(F.node("calc_method/ff_freqs")))
    # направления зондов при θ = 45°: число из описания расчёта, шаг по φ; шаг между сечениями ДН
    m = re.search(r"\((\d+) направлени", F.t("calc_method/probes"))
    n_dir = int(m.group(1)) if m else 0
    words = {4: "четырёх", 6: "шести", 8: "восьми", 12: "двенадцати"}
    X["n_dir_w"] = words.get(n_dir, F.Dint(n_dir))
    X["phi_step"] = F.D(360.0 / n_dir, 0) if n_dir else "-"
    secs = sorted(int(k) for k in F.node("dn/per_freq/%.3f/hpbw" % F.v("f0")))
    X["n_sec_w"] = {2: "двум", 3: "трём", 4: "четырём"}.get(len(secs), F.Dint(len(secs)))
    X["secs"] = ", ".join("%s°" % F.D(s, 0) for s in secs[:-1]) + " и %s°" % F.D(secs[-1], 0)
    m = re.search(r"шагом (\d+)°", F.t("calc_method/cone_full"))      # шаг просмотра конуса из описания расчёта
    X["cone_step"] = F.D(int(m.group(1)), 0) if m else "-"
    # шаг оцифровки измеренной кривой, МГц
    X["meas_step"] = F.D(1000.0 * (F.v("kstu/meas_range/1") - F.v("kstu/meas_range/0")) /
                         (F.v("kstu/meas_points") - 1), 0)
    return X


def typo(s):
    """Подписи из facts.json: обозначения с индексами и курсивом."""
    s = s.replace("2θ0,5р", W05)
    s = re.sub(r"\bf0\b", F0S, s)
    s = s.replace("D_R", DR).replace("G_R", GR)
    s = s.replace("плоскостью xz", "плоскостью *xz*").replace("плоскостях xz и yz", "плоскостях *xz* и *yz*")
    s = s.replace(", u и v – ", ", *u* и *v* – ")
    return s


# ====================================================================== текст статьи
def title_text(F):
    return ("Патч-антенна правой круговой поляризации с воздушным зазором и одной точкой питания "
            "на частоту %s ГГц" % F.t("f0"))


def sec_head(B, F, X):
    t, has_dn = F.t, bool(F.d.get("meas_dn"))
    K, KE, SH = F.node("kstu"), F.node("ke/calc"), F.node("kstu/shift")
    B.in_refs = True                                 # УДК в сверку чисел не входит
    B.p("УДК %s" % UDC, indent=False, align="left", size=SMALL_PT, after=3)
    B.in_refs = False
    hp = B.p(title_text(F), indent=False, align="center", bold=True, size=13, after=4)
    B.no_hyph(hp)
    B.p(AUTHORS, indent=False, align="center", after=1)
    B.p(ORG, indent=False, align="center", italic=True, size=SMALL_PT, after=5)
    dn_words = ("Расчётные диаграммы направленности сопоставлены с измеренными." if has_dn else
                "Диаграммы направленности приведены расчётные, их измерение будет добавлено.")
    B.p("**Аннотация.** Рассмотрена патч-антенна правой круговой поляризации с одной точкой питания на частоту "
        "%s ГГц. Патч со срезанными углами на плате FR4 поднят над платой земли на воздушный зазор %s мм, питание "
        "подведено через диск ёмкостной связи. Оценивается, что даёт воздушный зазор и чем за него платят. Расчёт "
        "с учётом разъёма и кабеля дал в полосе %s-%s ГГц K_стU не более %s, коэффициент усиления %s дБи и ширину "
        "главного лепестка %s-%s°. Коэффициент эллиптичности на оси достигает %s, но уровень %s выдержан только "
        "в полосе %s-%s МГц, а его наименьшее значение в конусе ±%s° на центральной частоте равно %s. У "
        "изготовленного образца измеренный K_стU в полосе %s-%s ГГц не превышает %s при требовании %s. Края "
        "измеренной полосы согласования лежат на %s и %s МГц ниже расчётных, обсуждаются возможные причины. %s"
        % (t("f0"), t("geom/air_gap"), t("band/lo"), t("band/hi"), t("kstu/calc/max_in_band"), t("gain/G_R_f0_2"),
           t("dn/hpbw_f0_min"), t("dn/hpbw_f0_max"), KE["axis_peak"]["t"], t("req/ke_min"),
           KE["axis_ge_0_7"]["lo_mhz"]["t"], KE["axis_ge_0_7"]["hi_mhz"]["t"], t("req/cone_deg"), t("ke/cone/f0"),
           t("band/lo"), t("band/hi"), K["meas"]["max_in_band"]["t"], t("req/kstu_max"), SH["abs_lo_edge_mhz"]["t"],
           SH["abs_hi_edge_mhz"]["t"], dn_words), size=SMALL_PT)
    B.p("**Ключевые слова:** патч-антенна, круговая поляризация, одна точка питания, срезанные углы, воздушный "
        "зазор, ёмкостное питание, коэффициент эллиптичности, коэффициент стоячей волны.", size=SMALL_PT, after=2)


def sec_intro(B, F, X):
    t, c = F.t, B.cite
    has_dn = bool(F.d.get("meas_dn"))
    B.h("Введение")
    B.p("Микрополосковые (патч) антенны имеют малую высоту и изготавливаются печатным способом %s. Круговую "
        "поляризацию (КП) в них получают либо питанием в двух точках через квадратурный делитель, либо одной "
        "точкой питания и таким возмущением формы патча, при котором две ортогональные моды имеют близкие частоты "
        "и сдвиг фаз 90° %s. Самое простое возмущение это срез двух противоположных углов квадрата. Одноточечная "
        "схема не требует делителя, но условия КП выполняются в ней только вблизи одной частоты, и полоса по "
        "коэффициенту эллиптичности (КЭ) заметно уже полосы согласования %s."
        % (c("panchenko", "lee"), c("sharma", "balanis"), c("langston")))
    B.p("На тонкой подложке из FR4 обе полосы малы, а потери велики. Полосу расширяют увеличением высоты патча "
        "и снижением проницаемости подложки, в пределе заменой диэлектрика воздухом %s. С высотой растёт "
        "индуктивность штыря питания, её компенсируют последовательной ёмкостью %s. Близкая по построению антенна "
        "с диском ёмкостной связи, центральной закороткой и паразитными полосками описана в %s."
        % (c("lee"), c("hall"), c("wu")))
    B.p("В работе исследуется антенна этого класса из двух плат FR4 стандартной толщины с воздушным зазором. Цель "
        "состоит в том, чтобы оценить, что даёт воздушный зазор по сравнению с требованиями и чем за это платят. "
        "Требования следующие. Рабочая полоса %s-%s ГГц (%s %% от %s = %s ГГц), правая КП, одна точка питания, "
        "K_стU не более %s, КЭ не менее %s (допустимо %s) в конусе с полууглом %s°. Порог %s отвечает осевому "
        "отношению %s дБ, то есть обычному критерию 3 дБ. Измерен K_стU изготовленного образца, %s"
        % (t("band/lo"), t("band/hi"), t("band/width_pct"), F0S, t("f0"), t("req/kstu_max"), t("req/ke_min"),
           t("req/ke_min_low"), t("req/cone_deg"), t("req/ke_min"), t("req/ke_min_ar_db"),
           "расчётные диаграммы направленности (ДН) сопоставлены с измеренными." if has_dn else
           "диаграммы направленности (ДН) пока расчётные."))


def sec_design(B, F, X, figdir):
    t, c = F.t, B.cite
    fg = {f["id"]: f for f in F.d["figures"]}
    FD = F.node("feed")
    B.h("1 Конструкция и принцип действия")
    B.p("Конструкция показана на рисунке %s. Нижняя плата А из FR4 толщиной %s мм и размером %s×%s мм несёт на "
        "нижней стороне сплошную медь (земля антенны). Плата Б той же толщины закреплена над "
        "ней на четырёх нейлоновых стойках М2,5 с воздушным зазором %s мм. На верхней стороне платы Б расположен "
        "квадратный патч со стороной %s мм (%s %s), у которого срезаны два противоположных угла с катетом %s мм. "
        "Высота патча над землёй *h* = %s мм, или %s %s. Центральный проводник разъёма SMA, стоящего под платой А, "
        "удлинён до диска диаметром %s мм на нижней стороне платы Б. Диск смещён от центра на %s мм по оси *x* "
        "и с патчем гальванически не соединён. Центр патча соединён с землёй проводом диаметром %s мм "
        "(закоротка). Для FR4 приняты ε = %s и tg δ = %s."
        % (B.fref("fig1"), t("geom/board_t"), t("geom/board_side"), t("geom/board_side"), t("geom/air_gap"),
           t("geom/patch_side"), t("geom/patch_lambda"), L0S, t("geom/corner_leg"), t("geom/height"),
           t("geom/height_lambda"), L0S, t("geom/disc_d"), t("geom/feed_x"), t("geom/short_d"), t("geom/eps"),
           t("geom/tand")))
    B.figure("fig1", figdir / Path(fg["fig1"]["file"]).name, typo(fg["fig1"]["caption"]), fig_w(F, "fig1"))
    B.p("*Воздушный зазор.* Слои под патчем работают как последовательно включённые конденсаторы, и эквивалентная "
        "проницаемость подложки равна")
    B.formula("eps", r"ε_{экв} = \frac{h}{h_{А}/ε + h_{в} + h_{Б}/ε}")
    B.p("где *h*_{А}, *h*_{в}, *h*_{Б} – толщины платы А, зазора и платы Б. Для исследуемой антенны %s = %s. По той "
        "же модели на FR4 приходится %s %% энергии электрического поля под патчем, поэтому потери в диэлектрике "
        "малы, а изменение ε на 0,1 сдвигает частоту всего на %s МГц. Большая высота при малой %s означает сильное "
        "излучение, то есть низкую добротность и широкую полосу. Платой служат узкая ДН (патч велик в длинах волн) "
        "и излучение высокого штыря питания (раздел 4)."
        % (EPSQ, t("geom/eps_eq_series"), t("geom/fr4_energy_share_pct"), t("geom/eps_sens_mhz_per_0_1"), EPSQ),
        indent=False)
    B.p("*Две моды и условие КП.* У квадратного патча две ортогональные моды низшего типа вырождены %s. Срез углов "
        "снимает вырождение. Собственными становятся моды, поляризованные вдоль диагоналей *u* и *v* (диагональ "
        "*v* проходит через срезанные углы), и частота моды *v* оказывается выше %s. Точка питания на оси *x* "
        "возбуждает обе моды одинаково. Вблизи резонансов отношение полей двух мод на оси *z* описывается моделью "
        "двух контуров" % (c("balanis", "panchenko"), c("sharma")))
    B.formula("modes", r"\frac{E_{v}}{E_{u}} = a\,\frac{1 + jξ_{u}}{1 + jξ_{v}} = ρ\,e^{jΔψ},\quad "
                       r"ξ_{u,v} = Q_{u,v}\left(\frac{f}{f_{u,v}} − \frac{f_{u,v}}{f}\right)")
    B.p("где %s, %s и %s, %s – частоты и полные (собственные) добротности мод с учётом излучения и потерь, ξ – "
        "обобщённая расстройка, *a* ≈ 1. КЭ (отношение малой оси эллипса поляризации к большой %s) зависит "
        "от ρ и %s"
        % (FU, FV, QU, QV, c("sazonov"), DPSI), indent=False)
    B.formula("ke", r"\text{КЭ} = \tg β,\quad \sin 2β = \frac{2ρ\,\sin Δψ}{1 + ρ^{2}}")
    B.p("Круговой поляризации отвечают ρ = 1 и %s = 90°. При ρ = 1 из %s следует КЭ = tg(%s/2). Сдвиг фаз в %s "
        "равен arctg ξ_{*u*} − arctg ξ_{*v*}. На частоте посередине между %s и %s он достигает 90° при "
        "относительном расщеплении мод"
        % (DPSI, B.eref("ke"), DPSI, B.eref("modes"), FU, FV), indent=False)
    B.formula("split", r"\frac{f_{v} − f_{u}}{f_{0}} ≈ \frac{1}{\sqrt{Q_{u}Q_{v}}}")
    B.p("При равных добротностях %s даёт известное условие расщепления 1/*Q* %s, которому у патча со срезанными "
        "углами отвечает доля срезанной площади около 1/(2*Q*) %s. Здесь срезано %s %% площади при "
        "1/(2*Q*) = %s %% (добротности даны в разделе 4). Оба условия КП выполняются на одной частоте, при уходе "
        "от неё ρ отходит от единицы, это и ограничивает полосу по КЭ %s."
        % (B.eref("split"), c("balanis"), c("sharma"), t("modes/corner_area_pct"), t("modes/half_inv_q_pct"),
           c("langston")), indent=False)
    B.p("*Ёмкостное питание.* Штырь высотой %s мм (%s %s) обладает заметным индуктивным сопротивлением "
        "*X*_{ш}, и при прямом соединении с патчем согласовать высокий патч трудно %s. В исследуемой антенне штырь "
        "оканчивается диском. Ёмкость *C*_{д} между диском и патчем через плату Б включена последовательно, "
        "и сопротивление нагрузки линии передачи равно"
        % (t("geom/pin_height"), X["pin_lam"], L0S, c("hall")))
    B.formula("zin", r"Z_{2} = Z_{п} + j\left(X_{ш} − \frac{1}{ωC_{д}}\right)")
    B.p("где *Z*_{п} – сопротивление, вносимое резонатором патча. По формуле плоского конденсатора *C*_{д} ≈ %s пФ, "
        "что на частоте %s даёт %s Ом без учёта краевого поля. Подгонка схемы %s с двумя контурами к расчётному "
        "комплексному Г даёт *X*_{ш} = %s-%s Ом и 1/(ω*C*_{д}) = %s-%s Ом (по отдельности они определяются "
        "неуверенно), а их разность устойчиво равна %s Ом. Компенсация неполная, остаток входит в согласование, "
        "которое подобрано диаметром диска и смещением точки питания."
        % (FD["C_flat_pF"]["t"], F0S, FD["X_flat"]["t"], B.eref("zin"), FD["X_pin_min"]["t"], FD["X_pin_max"]["t"],
           FD["X_disc_min"]["t"], FD["X_disc_max"]["t"], FD["X_net"]["t"]), indent=False)
    B.p("*Закоротка.* В центре патча электрическое поле обеих рабочих мод равно нулю %s, и на них закоротка по "
        "симметрии не влияет. Она задаёт потенциал патча по постоянному току. В %s такая закоротка служит для "
        "выравнивания наклона луча, здесь её влияние на излучение штыря и наклон луча не исследовалось."
        % (c("balanis"), c("wu")))


def cells_word(n):
    """Согласование слова с числом: 1 ячейка, 2 ячейки, 5 ячеек."""
    n = abs(int(n)) % 100
    if 11 <= n <= 19:
        return "ячеек"
    n %= 10
    return "ячейка" if n == 1 else "ячейки" if 2 <= n <= 4 else "ячеек"


def sec_method(B, F, X):
    t, c = F.t, B.cite
    mc = F.node("mesh_cmp")
    ch = mc["change"]
    B.h("2 Методика расчёта")
    B.p("Расчёт выполнен в CST Studio Suite во временной области (метод конечного интегрирования) на "
        "гексаэдрической сетке с %s шагами на длину волны (%s %s). Земля антенны мала (%s %s), разъём и кабель "
        "входят в излучающую систему, поэтому в модель включены фланец разъёма SMA и отрезок кабеля длиной %s мм "
        "с портом на конце. В модель не вошли %s. Дальнее поле записано на %s частотах от %s до %s ГГц."
        % (mc["meshes"][-1]["steps_per_lambda"], F.Dint(mc["meshes"][-1]["cells"]),
           cells_word(mc["meshes"][-1]["cells"]), t("geom/board_lambda"), L0S,
           t("geom/cable_len"), t("calc_method/not_in_model"), X["n_ff"], t("calc_method/ff_freqs/0"),
           t("calc_method/ff_freqs/%d" % (len(F.node("calc_method/ff_freqs")) - 1))))
    B.p("Согласование оценивается коэффициентом отражения Г и коэффициентом стоячей волны по напряжению %s"
        % c("sazonov"))
    B.formula("gam", r"Г = \frac{Z_{2} − Z_{1}}{Z_{2} + Z_{1}},\quad "
                     r"K_{стU} = \frac{1 + \left|Г\right|}{1 − \left|Г\right|}")
    B.p("где *Z*_{1} = %s Ом – волновое сопротивление линии передачи, *Z*_{2} – входное сопротивление антенны. Поле "
        "в дальней зоне раскладывается на правую и левую круговые составляющие (зависимость от времени "
        "*e*^{*j*ω*t*})" % t("z_line"), indent=False)
    B.formula("circ", r"E_{R} = \frac{E_{θ} + jE_{φ}}{\sqrt{2}},\quad E_{L} = \frac{E_{θ} − jE_{φ}}{\sqrt{2}}")
    B.p("и КЭ = (|*E*_{*R*}| − |*E*_{*L*}|)/(|*E*_{*R*}| + |*E*_{*L*}|), что равносильно %s. Знак в %s проверен по правой "
        "круговой составляющей из самой программы. Зависимость КЭ от частоты получена по зондам дальнего "
        "поля на оси и в %s направлениях θ = %s° через %s° по φ. На частотах дальнего поля конус θ ≤ %s° "
        "просмотрен целиком с шагом %s° по θ и φ, и под КЭ в конусе далее понимается наименьшее значение по этому "
        "просмотру."
        % (B.eref("ke"), B.eref("circ"), X["n_dir_w"], t("req/cone_deg"), X["phi_step"], t("req/cone_deg"),
           X["cone_step"]), indent=False)
    up = "вверх " if ch.get("upward") else ""
    B.p("Чувствительность к сетке проверена расчётом с %s шагами на длину волны (%s %s). При сгущении до %s "
        "шагов края полосы согласования сместились %sна %s и %s МГц, частоты максимумов КЭ на %s и %s МГц, "
        "наибольший K_стU в рабочей полосе вырос на %s, максимум КЭ на оси на %s, КУ изменился на %s дБ, ширина "
        "главного лепестка менее чем на 1°. Двух сеток мало для доказательства сходимости, так что эти числа дают "
        "масштаб погрешности дискретизации, а не её границу. Сверх того есть погрешность модели (ε принята, а не "
        "измерена, нет перечисленных деталей). Проверка другим численным методом не проводилась."
        % (mc["meshes"][0]["steps_per_lambda"], F.Dint(mc["meshes"][0]["cells"]),
           cells_word(mc["meshes"][0]["cells"]), mc["meshes"][-1]["steps_per_lambda"], up, ch["lo_edge_mhz"]["t"], ch["hi_edge_mhz"]["t"],
           ch["ke_ax_pk_f_mhz"]["t"], ch["ke_co_pk_f_mhz"]["t"], ch["kmax"]["t"], ch["ke_ax_pk"]["t"],
           ch["G_db"]["t"]))


def sec_sample(B, F, X, figdir):
    t, c = F.t, B.cite
    fg = {f["id"]: f for f in F.d["figures"]}
    K = F.node("kstu")
    G = F.node("geom")
    B.h("3 Изготовленный образец и согласование")
    pv = G["patch_variants"]
    B.p("Образец показан на рисунке %s. Фото на рисунке %s, а дано в ориентации рисунка %s, а. Срезы лежат на той же "
        "диагонали, то есть образец имеет правую КП (проверено по положению разъёма и ключевого отверстия). Для "
        "подстройки частоты изготовлены три платы патча со стороной %s, %s и %s мм, шаг %s %% отвечает сдвигу "
        "частот примерно на %s МГц. Какая плата стоит в измеренном образце, не установлено, а расчёт выполнен для "
        "стороны %s мм. Поэтому сравнение с измерением ниже предварительное, сторону патча образца предстоит "
        "измерить (варианты различаются на %s мм)."
        % (B.fref("fig2"), B.fref("fig2"), B.fref("fig1"), pv[0]["t"], pv[1]["t"], pv[2]["t"],
           G["variant_step_pct"]["t"], G["variant_step_mhz"]["t"], pv[1]["t"], G["variant_step_mm"]["t"]))
    B.figure("fig2", figdir / Path(fg["fig2"]["file"]).name, typo(fg["fig2"]["caption"]), fig_w(F, "fig2"))
    mm, cm, sh = K["meas"], K["calc"], K["shift"]
    B.p("K_стU измерен векторным анализатором цепей %s ([тип анализатора], однопортовая калибровка, по индикации "
        "прибора интерполированная). Образец был навинчен на цепочку коаксиальных переходов измерительного кабеля "
        "и удерживался на весу рядом с прибором и столом (рисунок %s, в), тогда как в модели антенна с прямым "
        "кабелем длиной %s мм находится в свободном пространстве. Кривая оцифрована с фотографии экрана "
        "в диапазоне %s-%s ГГц с шагом %s МГц. Погрешность оцифровки около %s (по маркеру прибора %s при "
        "показании %s), погрешность самого измерения больше. Земля мала, излучение назад достигает %s дБ "
        "(раздел 5), поэтому рука, переходы и окружающий металл влияют на Г, и при измеренных |Г| не более %s это "
        "влияние порядка нескольких сотых по K_стU сравнимо с различием кривых."
        % (c("khandamirov"), B.fref("fig2"), t("geom/cable_len"), t("kstu/meas_range/0"), t("kstu/meas_range/1"),
           X["meas_step"], t("kstu/meas_accuracy"), t("kstu/meas_marker/digitized"), t("kstu/meas_marker/screen"),
           t("dn/back_max_tot_f0"), sh["gamma_meas_max_in_band"]["t"]))
    B.figure("fig3", figdir / Path(fg["fig3"]["file"]).name, typo(fg["fig3"]["caption"]), fig_w(F, "fig3"))
    B.p("Измеренная и расчётная зависимости показаны на рисунке %s (деление оси 0,01 %s равно %s МГц). В рабочей "
        "полосе измеренный K_стU не превышает %s (на частоте %s МГц), расчётный %s (на %s МГц). Требование "
        "K_стU ≤ %s выполнено с запасом %s по измерению и %s по расчёту. Полоса по уровню %s равна %s (%s МГц, "
        "%s %%) по измерению и %s (%s МГц, %s %%) по расчёту."
        % (B.fref("fig3"), F0S, t("f0_step_mhz"), mm["max_in_band"]["t"], mm["max_in_band"]["f_mhz"]["t"],
           cm["max_in_band"]["t"], cm["max_in_band"]["f_mhz"]["t"], t("req/kstu_max"), mm["margin_to_req"]["t"],
           cm["margin_to_req"]["t"], t("req/kstu_max"), mm["band_le_1_4"]["t"], mm["band_le_1_4"]["width_mhz"]["t"],
           mm["band_le_1_4"]["width_pct"]["t"], cm["band_le_1_4"]["t"], cm["band_le_1_4"]["width_mhz"]["t"],
           cm["band_le_1_4"]["width_pct"]["t"]))
    mins_m = " и ".join("%s на %s МГц (%s %s)" % (m["t"], m["f_mhz"]["t"], m["f_ff0"]["t"], F0S)
                        for m in mm["minima"])
    mins_c = " и ".join("%s на %s МГц (%s %s)" % (m["t"], m["f_mhz"]["t"], m["f_ff0"]["t"], F0S)
                        for m in cm["minima"])
    two = len(mm["minima"]) == 2 and len(cm["minima"]) == 1
    B.p("Кривые различаются и по частоте, и по форме. Нижний край измеренной полосы лежит на %s МГц ниже "
        "расчётного, верхний на %s МГц. %s Общий сдвиг расчётной кривой, подобранный по наименьшему "
        "среднеквадратическому отклонению во всём диапазоне оцифровки, равен %s МГц (%s %% от %s), но отклонение "
        "уменьшается при этом только с %s до %s. Образец отличается от модели не одним сдвигом частоты. Нижняя "
        "мода смещена сильнее верхней, то есть изменились расщепление мод и, вероятно, их добротности, от которых "
        "зависит КЭ."
        % (sh["abs_lo_edge_mhz"]["t"], sh["abs_hi_edge_mhz"]["t"],
           ("У измеренной кривой два минимума, %s, с подъёмом до %s между ними, у расчётной один, %s."
            % (mins_m, sh["hump"]["t"], mins_c)) if two else
           ("Минимумы измеренной кривой равны %s, расчётной %s." % (mins_m, mins_c)),
           sh["lsq_mhz"]["t"], sh["lsq_pct"]["t"], F0S, sh["rms_before"]["t"], sh["rms_after"]["t"]))
    B.p("Причины пока не разделены. Вариант платы патча сдвигает обе моды сразу и на величину больше наблюдаемой, "
        "но форму кривой не меняет. Оси не вошедших в модель стоек отстоят на %s мм от несрезанных углов патча, где "
        "электрическое поле моды *u* наибольшее, и стойки понижают частоту именно этой моды (расчёт с ними не "
        "выполнялся). Остаются отклонения сборки (зазор, неплоскостность плат, припой) и условия измерения, "
        "а сгущение сетки сдвигает расчётные частоты вверх и расхождения не уменьшает. Чтобы разделить причины, "
        "нужны размеры патча образца, расчёт со стойками и повторное измерение комплексного Г с калибровкой "
        "в плоскости разъёма (по нему параметры мод образца извлекаются подгонкой схемы %s)."
        % (G["standoff_to_corner_mm"]["t"], B.eref("zin")))


def sec_pol(B, F, X, figdir):
    t = F.t
    fg = {f["id"]: f for f in F.d["figures"]}
    KE, MD, G, CN, FD = F.node("ke/calc"), F.node("modes"), F.node("gain"), F.node("ke/cone"), F.node("feed")
    lo_k, hi_k = "%.3f" % F.v("band/lo"), "%.3f" % F.v("band/hi")
    f0k = "%.3f" % F.v("f0")
    B.h("4 Поляризационные и энергетические характеристики")
    B.p("Расчётные зависимости КЭ, КНД и коэффициента усиления (КУ) от частоты показаны на рисунке %s. На оси "
        "КЭ достигает %s на частоте %s МГц (%s %s). Уровень %s выдержан в полосе %s (%s МГц, %s %%). Это меньше "
        "рабочей полосы (%s МГц) и в %s раза уже полосы согласования. На краях рабочей полосы КЭ на оси равен "
        "%s и %s."
        % (B.fref("fig4"), KE["axis_peak"]["t"], KE["axis_peak"]["f_mhz"]["t"], KE["axis_peak"]["f_ff0"]["t"], F0S,
           t("req/ke_min"), KE["axis_ge_0_7"]["t"], KE["axis_ge_0_7"]["width_mhz"]["t"],
           KE["axis_ge_0_7"]["width_pct"]["t"], t("band/width_mhz"), X["band_ratio"], KE["axis_at"][lo_k]["t"],
           KE["axis_at"][hi_k]["t"]))
    B.figure("fig4", figdir / Path(fg["fig4"]["file"]).name, typo(fg["fig4"]["caption"]), fig_w(F, "fig4"))
    B.p("Подгонка модели %s к расчётному полю на оси даёт %s = %s МГц, %s = %s МГц, %s = %s, %s = %s при "
        "погрешности не более %s. Расщепление мод равно %s %% при требуемых по %s %s %%. Поэтому на частоте "
        "равных амплитуд (%s МГц) сдвиг фаз равен %s° вместо 90°, и по %s КЭ = tg %s° = %s, как у расчётной "
        "кривой. В рабочей полосе сдвиг фаз меняется мало, от %s° до %s°, а отношение амплитуд ρ от %s до %s, то "
        "есть полосу по КЭ ограничивает разбаланс амплитуд. По %s и %s увеличение среза до расщепления %s подняло "
        "бы максимум КЭ на оси до %s, но полоса по уровню %s выросла бы только с %s до %s МГц. Этот резерв не "
        "использован."
        % (B.eref("modes"), FU, MD["f_u"]["f_mhz"]["t"], FV, MD["f_v"]["f_mhz"]["t"], QU, MD["Q_u"]["t"], QV,
           MD["Q_v"]["t"], MD["fit_maxerr"]["t"], MD["split_pct"]["t"], B.eref("split"), MD["split_need_pct"]["t"],
           MD["f_equal_amp"]["f_mhz"]["t"], MD["dphase_equal_amp"]["t"], B.eref("ke"), X["half_dpsi"],
           MD["ke_equal_amp"]["t"], X["dpsi_min"], X["dpsi_max"], X["rho_min"], X["rho_max"], B.eref("modes"),
           B.eref("ke"), B.eref("split"), MD["model_opt_split"]["peak"]["t"], t("req/ke_min"),
           MD["model_now"]["width_07_mhz"]["t"], MD["model_opt_split"]["width_07_mhz"]["t"]))
    met = bool(F.v("ke/req_met_in_cone"))
    verdict = ("Требование КЭ ≥ %s в конусе выполнено" % t("req/ke_min") if met else
               "Требование КЭ ≥ %s в конусе не выполнено ни на одной частоте" % t("req/ke_min"))
    B.p("В стороне от оси поляризация хуже. На частоте %s наименьший КЭ в конусе θ ≤ %s° равен %s (θ = %s°, "
        "φ = %s°), на краях рабочей полосы %s и %s. %s (кривая по %s направлениям на рисунке %s, а идёт чуть "
        "выше, до %s, так как худшее направление лежит между ними). Причин две. Первая это различие ДН каждой "
        "моды в плоскостях *E* и *H*, из-за которого вне оси амплитуды ортогональных составляющих не равны. Вторая "
        "это излучение вертикальных токов штыря, закоротки и оболочки кабеля. Оно не зависит от φ и складывается "
        "с полем патча то в фазе, то в противофазе. Поэтому при θ = %s° КЭ меняется по φ от %s до %s, а в сечении "
        "φ = 0° составляющая *E*_{θ} при θ = +%s° и −%s° равна %s и %s от значения на оси при почти одинаковой "
        "*E*_{φ} (%s и %s). Если оставить в расчётном поле только часть, нечётную относительно поворота на 180° "
        "вокруг оси *z* (её создают горизонтальные токи патча), наименьший КЭ в конусе равен %s. Остальное падение "
        "до %s вносят вертикальные токи при уровне их поля всего %s дБ относительно поля на оси. Вклады штыря "
        "и кабеля не разделены."
        % (F0S, t("req/cone_deg"), CN["f0"]["t"], CN["f0"]["theta"]["t"], CN["f0"]["phi"]["t"], CN["at_lo"]["t"],
           CN["at_hi"]["t"], verdict, X["n_dir_w"], B.fref("fig4"), KE["cone45_peak"]["t"], t("req/cone_deg"),
           CN["ring45_min"]["t"], CN["ring45_max"]["t"], t("req/cone_deg"), t("req/cone_deg"),
           CN["cut0_Et_plus"]["t"], CN["cut0_Et_minus"]["t"], CN["cut0_Ep_plus"]["t"], CN["cut0_Ep_minus"]["t"],
           CN["odd_only_min"]["t"], CN["f0"]["t"], CN["even_level_db"]["t"]))
    B.p("КНД правой КП на оси на частоте %s равен %s = %s дБи, КУ равен %s = %s дБи, в рабочей полосе "
        "%s = %s-%s дБи. Эти величины связаны соотношением"
        % (F0S, DR, G["D_R_f0_2"]["t"], GR, G["G_R_f0_2"]["t"], GR, G["G_R_band_min_2"]["t"],
           G["G_R_band_max_2"]["t"]))
    B.formula("gain", r"G_{R} = η\left(1 − \left|Г\right|^{2}\right)D_{R}")
    B.p("где η – КПД излучения. На частоте %s η = %s (потери %s дБ), потери на рассогласование равны %s дБ на %s "
        "и не превышают %s дБ в рабочей полосе. Заметная часть потерь приходится на FR4 под диском связи, "
        "последовательное сопротивление потерь которого tg δ/(ω*C*_{д}) ≈ %s Ом отвечает при *Z*_{1} = %s Ом "
        "примерно %s %% мощности."
        % (F0S, G["eta_rad_f0"]["t"], G["loss_db_f0"]["t"], G["mismatch_db_f0"]["t"], F0S, X["mismatch_db"],
           FD["R_loss_disc"]["t"], t("z_line"), FD["P_loss_disc_pct"]["t"]), indent=False)
    assert f0k in KE["axis_at"]


def meas_dn_block(B, F, X, figdir):
    """Измеренные ДН: рисунок сравнения, таблица и текст. Вызывается, если в facts.json есть раздел meas_dn."""
    t, c = F.t, B.cite
    fg = {f["id"]: f for f in F.d["figures"]}
    md = F.d["meas_dn"]
    kinds = {m["kind"] for m in md}
    how = []
    if "RL" in kinds:
        how.append("по правой и левой круговым составляющим")
    if "PMAXMIN" in kinds:
        how.append("вращающейся линейно поляризованной вспомогательной антенной (в каждой точке записаны наибольший "
                   "и наименьший уровни за оборот)")
    if "LIN2" in kinds:
        how.append("в двух ортогональных положениях линейно поляризованной вспомогательной антенны (без разделения "
                   "круговых составляющих)")
    fr = sorted({m["f_mhz"] for m in md})
    ph = sorted({m["phi"] for m in md})
    B.p("ДН образца измерены %s. Об измерении круговой поляризации см. %s. Измерения выполнены на %s %s МГц в %s "
        "φ = %s°. Сравнение с расчётом показано на рисунке %s и в таблице %s."
        % (", ".join(how), c("toh"), "частоте" if len(fr) == 1 else "частотах",
           ", ".join(F.Dint(f).replace(NBSP, "") for f in fr), "сечении" if len(ph) == 1 else "сечениях",
           " и ".join(F.D(p, 0) for p in ph), B.fref("fig6"), B.tref("dn")))
    zen = {e["f_mhz"]: e["zenith"] for e in F.node("ke/calc/cone_full")}
    rows, dmax, kes, kcs = [], None, [], []
    for m in sorted(md, key=lambda q: (q["f_mhz"], q["phi"])):
        hm, hc = m["hpbw"], m["hpbw_calc"]
        dd = None if (hm["v"] is None or hc["v"] is None) else hm["v"] - hc["v"]
        if dd is not None:
            dmax = abs(dd) if dmax is None else max(dmax, abs(dd))
        kz = m["ke_zenith"]
        kc = zen.get(m["f_mhz"])
        if kz["v"] is not None:
            kes.append(kz["v"])
            if kc:
                kcs.append(kc["v"])
        rows.append([F.Dint(m["f_mhz"]).replace(NBSP, ""), F.D(m["phi"], 0), hm["t"], hc["t"],
                     "-" if dd is None else F.D(dd, 0), kz["t"], kc["t"] if kc else "-"])
    # таблица и текст идут перед рисунком: высокий рисунок сравнения не оставляет пустоты внизу страницы
    B.table("dn", "Измеренные и расчётные параметры ДН",
            ["Частота, МГц", "φ, град", "%s, град, измерение" % W05, "%s, град, расчёт" % W05,
             "Разность, град", "КЭ на оси, измерение", "КЭ на оси, расчёт"],
            rows, [2.2, 1.6, 2.7, 2.5, 2.1, 2.5, 2.3], align=["center"] * 7)
    s = []
    if dmax is not None:
        s.append("Измеренная ширина главного лепестка отличается от расчётной не более чем на %s°." % F.D(dmax, 0))
    if kes:
        calc_rng = (" при расчётных %s-%s" % (F.D(min(kcs), 2), F.D(max(kcs), 2))) if kcs else ""
        s.append("КЭ на оси по измеренным ДН лежит в пределах %s-%s%s." %
                 (F.D(min(kes), 2), F.D(max(kes), 2), calc_rng) if len(kes) > 1 else
                 "КЭ на оси по измеренной ДН равен %s%s." % (F.D(kes[0], 2), calc_rng.replace("расчётных", "расчётном")
                                                             .split("-")[0]))
    if F.d.get("meas_ke"):
        mk = F.d["meas_ke"]
        best = max(mk, key=lambda q: q["ke"]["v"])
        s.append("Отдельно измеренный КЭ на оси достигает %s на частоте %s ГГц при расчётном максимуме %s (точки на "
                 "рисунке %s, а)." % (best["ke"]["t"], best["f_ghz"]["t"], t("ke/calc/axis_peak"), B.fref("fig4")))
    if F.d.get("meas_ku"):
        mg = F.d["meas_ku"]
        gv = [q["G"]["v"] for q in mg]
        s.append("Измеренный КУ правой КП на оси составил %s-%s дБи при расчётном %s-%s дБи в рабочей полосе (точки "
                 "на рисунке %s, б)." % (F.D(min(gv), 1), F.D(max(gv), 1), t("gain/G_R_band_min"),
                                        t("gain/G_R_band_max"), B.fref("fig4")))
    if s:
        B.p(" ".join(s))
    B.figure("fig6", figdir / Path(fg["fig6"]["file"]).name, typo(fg["fig6"]["caption"]), fig_w(F, "fig6"))


def sec_dn(B, F, X, figdir):
    t, c = F.t, B.cite
    fg = {f["id"]: f for f in F.d["figures"]}
    DN = F.node("dn")
    xp = DN["xpol_point_phi90"]
    kc = DN["ke_cut_min_cone"]
    ks = sorted(kc, key=int)
    B.h("5 Диаграммы направленности")
    B.p("Расчётные ДН на частоте %s показаны на рисунке %s, а, б в общей нормировке к максимуму правой КП. Ширина "
        "главного лепестка %s равна %s° в сечении φ = 0° и %s° в сечении φ = 90°, по %s сечениям %s-%s°, с учётом "
        "краёв рабочей полосы %s-%s°. В плоскости *xz* ось главного лепестка отклонена на %s°, уровни при "
        "θ = +%s° и −%s° различаются на %s дБ. Уровень левой КП на оси равен %s дБ, при |θ| ≤ %s° он не превышает "
        "%s дБ в сечении φ = 0° и %s дБ в сечении φ = 90°. Эти уровни отнесены к максимуму ДН, а на краю конуса, "
        "где правая КП ослаблена на %s дБ, уровню %s дБ отвечает КЭ %s (рисунок %s, в). Наименьший КЭ при "
        "|θ| ≤ %s° равен %s в сечениях φ = %s, худшее направление конуса лежит между сечениями. Отношение "
        "вперёд-назад по полной мощности равно %s дБ, в задней полусфере преобладает левая КП с уровнем до %s дБ. "
        "Несимметрия ДН и излучение назад в расчёте зависят от кабеля длиной %s мм."
        % (F0S, B.fref("fig5"), W05, DN["hpbw_f0_phi0"]["t"], DN["hpbw_f0_phi90"]["t"], X["n_sec_w"],
           DN["hpbw_f0_min"]["t"], DN["hpbw_f0_max"]["t"], DN["hpbw_band_min"]["t"], DN["hpbw_band_max"]["t"],
           DN["tilt_phi0_deg"]["t"], t("req/cone_deg"), t("req/cone_deg"), DN["asym_phi0_45_db"]["t"],
           t("ke/xpol_zenith_f0_db"), t("req/cone_deg"), DN["xpol_f0_phi0_cone"]["t"], DN["xpol_f0_phi90_cone"]["t"],
           xp["R_drop_db"]["t"], xp["L_db"]["t"], xp["ke"]["t"], B.fref("fig5"), t("req/cone_deg"),
           ", ".join(kc[k]["t"] for k in ks[:-1]) + " и " + kc[ks[-1]]["t"], X["secs"], DN["fb_f0"]["t"],
           DN["back_max_tot_f0"]["t"], t("geom/cable_len")))
    B.figure("fig5", figdir / Path(fg["fig5"]["file"]).name, typo(fg["fig5"]["caption"]), fig_w(F, "fig5"))
    if F.d.get("meas_dn") and "fig6" in fg:
        meas_dn_block(B, F, X, figdir)
    else:
        B.p("Измерения ДН и КЭ образца пока не выполнены и будут добавлены (сечения φ = 0° и 90°, частоты %s ГГц, "
            "вращаемая линейно поляризованная вспомогательная антенна %s). Кабель нужно вести вдоль оси *z*, как "
            "в модели, и подавить токи по его оболочке, иначе сравнение в задней полусфере и по КЭ в конусе "
            "будет некорректным." % (X["meas_f"], c("toh")), italic=True)


def sec_concl(B, F, X):
    t = F.t
    K, KE, G, DN, CN = F.node("kstu"), F.node("ke/calc"), F.node("gain"), F.node("dn"), F.node("ke/cone")
    SH, SE = K["shift"], F.node("ke/sample_estimate")
    hi_k = "%.3f" % F.v("band/hi")
    md = F.d.get("meas_dn") or []
    has_dn = bool(md)
    B.h("Заключение")
    B.p("Исследуемая антенна из двух плат FR4 с воздушным зазором %s мм при высоте %s мм (%s %s) согласована "
        "в полосе %s %% по измерению. Требование K_стU ≤ %s в полосе %s-%s ГГц выполнено и по расчёту "
        "(%s), и по измерению (%s). Измеренная и расчётная кривые расходятся по частоте (края полосы на %s и "
        "%s МГц ниже расчётных) и по форме. Причины не разделены, так как не установлен вариант платы патча, "
        "в модели нет стоек, а условия измерения отличались от модели."
        % (t("geom/air_gap"), t("geom/height"), t("geom/height_lambda"), L0S,
           K["meas"]["band_le_1_4"]["width_pct"]["t"], t("req/kstu_max"), t("band/lo"), t("band/hi"),
           K["calc"]["max_in_band"]["t"], K["meas"]["max_in_band"]["t"], SH["abs_lo_edge_mhz"]["t"],
           SH["abs_hi_edge_mhz"]["t"]))
    B.p("Требование к поляризации выполнено частично. На оси КЭ достигает %s, но уровень %s выдержан только в полосе "
        "%s (%s %%). В конусе ±%s° наименьший КЭ на частоте %s равен %s при требовании %s, в рабочей полосе "
        "%s-%s. Если моды образца смещены так же, как края полосы согласования, полоса КЭ ≥ %s на оси сместится "
        "примерно к %s-%s МГц, а КЭ на частоте %s ГГц снизится с %s до %s-%s. КЭ образца не измерялся."
        % (KE["axis_peak"]["t"], t("req/ke_min"), KE["axis_ge_0_7"]["t"], KE["axis_ge_0_7"]["width_pct"]["t"],
           t("req/cone_deg"), F0S, CN["f0"]["t"], t("req/ke_min"), CN["band_min"]["t"], CN["band_max"]["t"],
           t("req/ke_min"), SE["band_lo_mhz"]["t"], SE["band_hi_mhz"]["t"], t("band/hi"), KE["axis_at"][hi_k]["t"],
           SE["axis_at_hi_min"]["t"], SE["axis_at_hi_max"]["t"]))
    B.p("Воздушный зазор дал КУ %s дБи, КПД %s, слабую зависимость от ε и конструкцию из двух стандартных плат. "
        "Платой стали узкая ДН (%s-%s°) и ограничение КЭ в конусе неравенством ДН в плоскостях *E* и *H* "
        "и излучением вертикальных токов. Антенна пригодна там, где КП нужна вблизи оси в полосе шириной %s МГц, "
        "а для конуса ±%s° нужны равные ДН в двух плоскостях и подавление излучения вертикальных токов (меньшая "
        "высота, симметричное питание). Сводка характеристик дана в таблице %s."
        % (G["G_R_f0_2"]["t"], G["eta_rad_f0"]["t"], DN["hpbw_f0_min"]["t"], DN["hpbw_f0_max"]["t"],
           KE["axis_ge_0_7"]["width_mhz"]["t"], t("req/cone_deg"), B.tref("sum")))
    nm, nr = "не измерялось", "не задано"
    hp_m, ke_m = nm, nm
    if has_dn:
        f0m = [m for m in md if abs(m["f_mhz"] - F.v("f0") * 1000) < 1] or md
        hv = [m["hpbw"]["v"] for m in f0m if m["hpbw"]["v"] is not None]
        kv = [m["ke_zenith"]["v"] for m in f0m if m["ke_zenith"]["v"] is not None]
        if hv:
            hp_m = F.D(min(hv), 0) if max(hv) - min(hv) < 0.5 else "%s-%s" % (F.D(min(hv), 0), F.D(max(hv), 0))
        if kv:
            ke_m = F.D(min(kv), 2) if max(kv) - min(kv) < 0.005 else "%s-%s" % (F.D(min(kv), 2), F.D(max(kv), 2))
    g_m = nm
    if F.d.get("meas_ku"):
        gv = [q["G"]["v"] for q in F.d["meas_ku"]]
        g_m = "%s-%s" % (F.D(min(gv), 1), F.D(max(gv), 1))
    rows = [
        ["K_стU в полосе %s-%s ГГц, наибольший" % (t("band/lo"), t("band/hi")), "не более %s" % t("req/kstu_max"),
         K["calc"]["max_in_band"]["t"], K["meas"]["max_in_band"]["t"]],
        ["Полоса K_стU ≤ %s, МГц" % t("req/kstu_max"),
         "%s-%s" % (F.Dint(F.v("band/lo") * 1000).replace(NBSP, ""), F.Dint(F.v("band/hi") * 1000).replace(NBSP, "")),
         "%s-%s" % (K["calc"]["band_le_1_4"]["lo_mhz"]["t"], K["calc"]["band_le_1_4"]["hi_mhz"]["t"]),
         "%s-%s" % (K["meas"]["band_le_1_4"]["lo_mhz"]["t"], K["meas"]["band_le_1_4"]["hi_mhz"]["t"])],
        ["КЭ на оси в рабочей полосе (полоса КЭ ≥ %s, МГц)" % t("req/ke_min"), "не менее %s" % t("req/ke_min"),
         "%s-%s (%s-%s)" % (KE["axis_min_in_band"]["t"], KE["axis_peak"]["t"], KE["axis_ge_0_7"]["lo_mhz"]["t"],
                            KE["axis_ge_0_7"]["hi_mhz"]["t"]), ke_m],
        ["КЭ, наименьший в конусе θ ≤ %s°, на %s (в рабочей полосе)" % (t("req/cone_deg"), F0S),
         "не менее %s" % t("req/ke_min"), "%s (%s-%s)" % (CN["f0"]["t"], CN["band_min"]["t"], CN["band_max"]["t"]),
         nm],
        ["%s на %s (в рабочей полосе), дБи" % (GR, F0S), nr,
         "%s (%s-%s)" % (G["G_R_f0_2"]["t"], G["G_R_band_min_2"]["t"], G["G_R_band_max_2"]["t"]), g_m],
        ["%s на %s, град" % (W05, F0S), nr, "%s-%s" % (DN["hpbw_f0_min"]["t"], DN["hpbw_f0_max"]["t"]), hp_m],
    ]
    B.table("sum", "Характеристики исследуемой антенны рядом с требованиями",
            ["Характеристика", "Требование", "Расчёт", "Измерение"], rows, [8.8, 2.4, 3.3, 2.9])


def sec_refs(B):
    B.h("Список литературы")
    B.in_refs = True
    order = B.plan["cites"] if B.plan else B.cites
    for n, k in enumerate(order):
        ref = re.sub(r"(?<=\d) (?=[сp]\.)", NBSP, REFS[k])               # «144 с.», «1104 p.» не рвутся
        ref = re.sub(r"(№|no\.|Vol\.|P\.|ed\.|DOI|им\.|\]) (?=[\d\[сА-ЯЁ])", r"\1" + NBSP, ref)
        ref = re.sub(r"(?<=[A-ZА-ЯЁ]\.) (?=[A-ZА-ЯЁ])", NBSP, ref)       # инициалы и фамилия
        par = B.p("%d.%s%s" % (n + 1, NBSP, ref), size=SMALL_PT)
        par.paragraph_format.keep_together = True
        B.no_hyph(par)
    B.in_refs = False


def fig_w(F, key):
    """Ширина рисунка в статье, см: рисунки подготовлены сразу в размере вёрстки (поле width_cm в facts.json),
    поэтому кегль подписей на них не уменьшается; FIG_W позволяет задать ширину вручную."""
    if key in FIG_W:
        return FIG_W[key]
    return float(next(f for f in F.d["figures"] if f["id"] == key).get("width_cm", 16.5))


def build_doc(F, figdir, plan=None):
    B = Builder(plan)
    X = derive(F)
    sec_head(B, F, X)
    sec_intro(B, F, X)
    sec_design(B, F, X, figdir)
    sec_method(B, F, X)
    sec_sample(B, F, X, figdir)
    sec_pol(B, F, X, figdir)
    sec_dn(B, F, X, figdir)
    sec_concl(B, F, X)
    B.flush()
    sec_refs(B)
    B.props(title_text(F), datetime.datetime.now())
    return B, X


# ====================================================================== проверки текста
STRUCT = {str(i) for i in range(0, 13)}              # номера рисунков, таблиц, формул, разделов, ссылок; 0° и т. п.
CONST = {"90"}                                       # 90°: квадратура фаз (условие КП) и сечение φ = 90°
SERVICE = ["C:\\", "WORK", ".py", ".json", ".npz", "FIN0", "airF", "runs", "paper_figs", "patchlib", "Резонит",
           "Tg135"]


def facts_numbers(F):
    """Все числа, которые встречаются в facts.json (поля t и строки), кроме служебных разделов с путями."""
    ok = set()

    def walk(o, key=""):
        if key in ("_sources", "_info", "file", "src", "script", "photos", "photo_px"):
            return
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, k)
        elif isinstance(o, list):
            for v in o:
                walk(v, key)
        elif isinstance(o, str):
            for m in re.finditer(r"\d+(?:,\d+)?", o):
                ok.add(m.group(0))
        elif isinstance(o, bool):
            return
        elif isinstance(o, int) and key in ("steps_per_lambda", "f_mhz", "phi", "cells"):
            ok.add(str(o))
    walk(F.d)
    return ok


def check_numbers(B, F):
    """Каждое число текста (без списка литературы и формул) должно быть в facts.json или вычислено через F.D."""
    ok = facts_numbers(F) | F.derived | STRUCT | CONST
    bad = []
    for txt in B.texts:
        s = txt.replace(NBHY, "-")
        s = re.sub(r"(?<=\d)\u00a0(?=\d{3}(?!\d))", "", s)
        for m in re.finditer(r"(?<![A-Za-zА-Яа-яёЁ\u0370-\u03ff\d,])\d+(?:,\d+)?", s):
            if m.group(0) not in ok:
                bad.append("«%s» в «…%s…»" % (m.group(0), s[max(0, m.start() - 30):m.end() + 20]))
    return bad


def text_checks(B, F):
    txt = "\n".join(B.all_texts)
    errs, notes = [], []
    if "\u2014" in txt:
        errs.append("длинное тире: %d" % txt.count("\u2014"))
    for m in re.finditer(r".{0,30} - .{0,30}", txt):
        errs.append("« - » как тире: «%s»" % m.group(0))
    if "КСВН" in txt or "КСВ " in txt:
        errs.append("КСВН вместо K_стU")
    for pat in SERVICE:
        if pat in txt:
            errs.append("служебное «%s»" % pat)
    body = "\n".join(B.texts)
    for m in re.finditer(r"(?<![\w.])\d+\.\d+(?![\w.])", body):
        errs.append("десятичная точка: «%s»" % body[max(0, m.start() - 20):m.end() + 20].replace("\n", " "))
    for m in re.finditer(r"(?<![\w)\]}])-\d", body):
        errs.append("дефис вместо знака минус: «%s»" % body[max(0, m.start() - 20):m.end() + 10].replace("\n", " "))
    errs += ["число не из facts.json: " + b for b in check_numbers(B, F)]
    notes.append("коротких тире: %d (подписи рисунков и таблиц, расшифровки обозначений), точек с запятой: %d, "
                 "двоеточий: %d" % (body.count("\u2013"), body.count(";"), body.count(":")))
    return errs, notes


# ====================================================================== Word -> PDF -> PNG
def to_pdf(docx_path, pdf_path):
    """PDF через отдельный экземпляр Word (DispatchEx); DOCX не пересохраняется. Возвращает число страниц."""
    import pythoncom
    import win32com.client as w
    pythoncom.CoInitialize()
    word = w.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    pages = None
    try:
        doc = word.Documents.Open(str(docx_path), False, True, False)
        doc.Repaginate()
        pages = int(doc.ComputeStatistics(2))
        doc.ExportAsFixedFormat(str(pdf_path), 17, False, 0, 0, 1, 1, 0, True, True, 0, True, True, False)
        doc.Close(False)
    finally:
        word.Quit()
        pythoncom.CoUninitialize()
    return pages


def pdf_pages_png(pdf_path, out_dir, dpi=110):
    try:
        import fitz
    except ImportError:
        return []
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("стр_*.png"):
        old.unlink()
    out = []
    with fitz.open(str(pdf_path)) as pdf:
        for i, page in enumerate(pdf):
            p = out_dir / ("стр_%02d.png" % (i + 1))
            page.get_pixmap(dpi=dpi).save(str(p))
            out.append(p)
    return out


def page_voids(pdf_path):
    """Свободное место внизу каждой страницы, пт (до нижнего поля): для подбора FIG_DEFER и ширины рисунков."""
    try:
        import fitz
    except ImportError:
        return None
    out = []
    with fitz.open(str(pdf_path)) as pdf:
        for page in pdf:
            H = page.rect.height
            bottom = H - MARG_MM["bottom"] / 25.4 * 72.0
            ys = [b["bbox"][3] for b in page.get_text("dict")["blocks"] if b["bbox"][3] < bottom + 6]
            out.append(max(0.0, bottom - max(ys)) if ys else bottom)
    return out


# ====================================================================== измеренные ДН: обновление рисунков и чисел
def refresh_figs(base, facts_path):
    """Если в data\\dn_meas появились файлы новее facts.json, перезапустить paper_figs.py (он допишет meas_dn)."""
    dn_dir = base / "data" / "dn_meas"
    files = [p for p in dn_dir.glob("*.csv")] if dn_dir.exists() else []
    if not files:
        return "файлов измеренных ДН нет"
    if facts_path.exists() and max(p.stat().st_mtime for p in files) <= facts_path.stat().st_mtime:
        return "файлы измеренных ДН уже учтены в facts.json"
    script = base / "paper_figs.py"
    exe = str(CST_PY) if CST_PY.exists() else sys.executable
    print("новые файлы измеренных ДН: запуск %s" % script.name)
    sys.stdout.flush()
    rc = subprocess.call([exe, str(script)], env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    return "paper_figs.py выполнен, код выхода %d" % rc


# ====================================================================== запуск
def main(argv):
    try:                                             # знак минус U+2212 в сообщениях не должен ронять вывод в cp1251
        sys.stdout.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass
    opt = {"--facts": None, "--figs": None, "--out": None}
    flags = set()
    i = 1
    while i < len(argv):
        a = argv[i]
        if a in opt:
            opt[a] = argv[i + 1]
            i += 2
        elif a in ("--no-pdf", "--no-figs"):
            flags.add(a)
            i += 1
        else:
            print(__doc__)
            return 2
    facts_path = Path(opt["--facts"]) if opt["--facts"] else HERE / "data" / "facts.json"
    figdir = Path(opt["--figs"]) if opt["--figs"] else HERE / "figs"
    out = (Path(opt["--out"]) if opt["--out"] else HERE / "out").resolve()    # Word нужен полный путь
    out.mkdir(parents=True, exist_ok=True)
    if "--no-figs" not in flags and not opt["--facts"]:
        print(refresh_figs(HERE, facts_path))
    F = Facts(facts_path)
    for f in F.d["figures"]:
        if not (figdir / Path(f["file"]).name).exists():
            print("ОШИБКА: нет рисунка %s" % (figdir / Path(f["file"]).name))
            return 2
    B1, _ = build_doc(F, figdir, None)               # первый проход: порядок рисунков, таблиц, формул, ссылок
    plan = dict(figs=B1.figs, tabs=B1.tabs, eqs=B1.eqs, cites=B1.cites)
    docx_path = out / (NAME + ".docx")
    pdf_path = out / (NAME + ".pdf")
    pages, pdf_err = None, None
    for sc in FIT_STEPS:                             # рисунки уменьшаются, только если страниц больше допустимого
        FIG_SCALE[0] = sc
        F.derived.clear()
        B, X = build_doc(F, figdir, plan)
        try:
            B.doc.save(str(docx_path))
        except PermissionError:
            docx_path = out / (NAME + "_новый.docx")
            B.doc.save(str(docx_path))
            print("ЗАМЕЧАНИЕ: файл открыт в Word, сохранено как %s" % docx_path.name)
        if "--no-pdf" in flags:
            break
        try:
            pages = to_pdf(docx_path, pdf_path)
        except Exception as e:                       # noqa: BLE001  Word недоступен или PDF открыт
            pages, pdf_err = None, e
            break
        if pages <= PAGES_OK[1]:
            break
        print("страниц %d при масштабе рисунков %s, допустимо не больше %d" % (pages, fc(sc, 2), PAGES_OK[1]))
    errs, notes = text_checks(B, F)
    if FIG_SCALE[0] != 1.0:
        notes.append("ширина рисунков умножена на %s, чтобы уложиться в %d страниц (подобрать FIG_W и FIG_DEFER)"
                     % (fc(FIG_SCALE[0], 2), PAGES_OK[1]))
    if X["f3_err"] > 0.01:
        errs.append("формула (3) расходится с КЭ в зените на %s" % fc(X["f3_err"], 3))
    unused = [k for k in REFS if k not in plan["cites"]]
    if unused:
        notes.append("источники без ссылки в тексте (в список не попали): %s" % ", ".join(unused))
    rc = 0
    print("DOCX: %s" % docx_path)
    print("рисунков %d, таблиц %d, формул %d, источников %d; измеренные ДН: %s"
          % (len(plan["figs"]), len(plan["tabs"]), len(plan["eqs"]), len(plan["cites"]),
             "есть" if F.d.get("meas_dn") else "нет"))
    print("проверка формулы (3) по полю в зените: расхождение не более %s" % fc(X["f3_err"], 4))
    if "--no-pdf" not in flags:
        if pdf_err is not None:
            notes.append("PDF не создан: %s" % pdf_err)
        if pages is not None:
            pngs = pdf_pages_png(pdf_path, out / "pages")
            voids = page_voids(pdf_path)
            print("PDF: %s, страниц %d; страницы PNG: %s" % (pdf_path, pages, (out / "pages") if pngs else "нет"))
            if voids:
                print("свободно внизу страниц, пт: %s" % ", ".join("%d" % v for v in voids))
                big = [i + 1 for i, v in enumerate(voids[:-1]) if v > VOID_PT]
                if big:
                    notes.append("пустота внизу страниц %s больше %d пт (подобрать FIG_DEFER или ширину рисунков)"
                                 % (", ".join(str(i) for i in big), VOID_PT))
            if not (PAGES_OK[0] <= pages <= PAGES_OK[1]):
                notes.append("страниц %d, ожидалось %d-%d" % (pages, PAGES_OK[0], PAGES_OK[1]))
    for n in notes:
        print("ЗАМЕЧАНИЕ:", n)
    for e in errs:
        print("ОШИБКА:", e)
    if errs:
        rc = 2
    elif any("страниц" in n or "PDF" in n for n in notes):
        rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
