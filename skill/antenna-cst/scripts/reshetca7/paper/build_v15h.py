# -*- coding: utf-8 -*-
"""Статья v8 (регулярный волновод ⌀6,2 в трубке ⌀7, пластина, 5 излучателей, шаги 7,2/8/9 мм, только фазы). Сборка статьи в Word на шаблоне примера (PIERE2026_full_paper_RU): стили, колонтитул, блок авторов и колонки — из примера.
  python build_docx.py <example.docx> <out.docx>"""
import json
import os
import re
import shutil
import struct
import sys
import zipfile

import numpy as np
from xml.sax.saxutils import escape

EX, OUTF = sys.argv[1], sys.argv[2]
BASE = r"C:\WORK\reshetca7"
FIG = os.path.join(BASE, "paper", "fig")
WORK = os.path.join(BASE, "paper", "_build_v15h")
shutil.rmtree(WORK, ignore_errors=True)
with zipfile.ZipFile(EX) as z:
    for n in z.namelist():                      # без символьных ссылок и путей вне архива
        if n.startswith("/") or ".." in n:
            continue
        z.extract(n, WORK)
doc = open(os.path.join(WORK, "word", "document.xml"), encoding="utf-8").read()
ru = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",").replace("-", "−")
FR = ("33", "34", "35")


# ------------------------------------------------------------------ разметка текста
def runs(text, base_rpr=""):
    """Мини-разметка: *курсив*, **полужирный**, _{индекс}, ^{степень}."""
    out = []
    for tok in re.split(r"(\*\*.+?\*\*|\*.+?\*|_\{.+?\}|\^\{.+?\})", text):
        if not tok:
            continue
        rpr = base_rpr
        if tok.startswith("**"):
            tok, rpr = tok[2:-2], rpr + "<w:b/><w:bCs/>"
        elif tok.startswith("*"):
            tok, rpr = tok[1:-1], rpr + "<w:i/><w:iCs/>"
        elif tok.startswith("_{"):
            tok, rpr = tok[2:-1], rpr + '<w:vertAlign w:val="subscript"/>'
        elif tok.startswith("^{"):
            tok, rpr = tok[2:-1], rpr + '<w:vertAlign w:val="superscript"/>'
        out.append('<w:r><w:rPr>%s<w:lang w:val="ru-RU"/></w:rPr><w:t xml:space="preserve">%s</w:t></w:r>' % (rpr, escape(tok.replace("⌀", "Ø"))))
    return "".join(out)


def P(style, text="", ppr="", rpr=""):
    return '<w:p><w:pPr><w:pStyle w:val="%s"/>%s<w:rPr><w:lang w:val="ru-RU"/></w:rPr></w:pPr>%s</w:p>' % (style, ppr, runs(text, rpr))


body = []
H1 = lambda t: body.append(P("1", t))
H2 = lambda t: body.append(P("2", t))
T = lambda t: body.append(P("a3", t))

# ------------------------------------------------------------------ рисунки
rels = open(os.path.join(WORK, "word", "_rels", "document.xml.rels"), encoding="utf-8").read()
rels = re.sub(r'<Relationship Id="[^"]+" Type="[^"]+/image" Target="media/[^"]+"/>', "", rels)
for f in os.listdir(os.path.join(WORK, "word", "media")):
    os.unlink(os.path.join(WORK, "word", "media", f))
fig_n = [0]


def png_size(p):
    with open(p, "rb") as fh:
        h = fh.read(24)
    return struct.unpack(">II", h[16:24])


def FIGURE(fname, caption, width_cm=15.2):
    fig_n[0] += 1
    n = fig_n[0]
    rid = "rIdFig%d" % n
    shutil.copy2(os.path.join(FIG, fname), os.path.join(WORK, "word", "media", "fig%d.png" % n))
    global rels
    rels = rels.replace("</Relationships>", '<Relationship Id="%s" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
                        'Target="media/fig%d.png"/></Relationships>' % (rid, n))
    w, h = png_size(os.path.join(FIG, fname))
    cx = int(width_cm / 2.54 * 914400)
    cy = int(cx * h / w)
    body.append('<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="0"/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
                '<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="%d" cy="%d"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
                '<wp:docPr id="%d" name="Рисунок %d"/><wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
                '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
                '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="%d" name="fig%d.png"/><pic:cNvPicPr/></pic:nvPicPr>'
                '<pic:blipFill><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
                '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
                % (cx, cy, 200 + n, n, 200 + n, n, rid, cx, cy))
    body.append('<w:p><w:pPr><w:pStyle w:val="figurecaption"/><w:rPr><w:lang w:val="ru-RU"/></w:rPr></w:pPr><w:r><w:tab/></w:r>%s</w:p>' % runs(caption))


_SECT = ('<w:p><w:pPr><w:sectPr><w:type w:val="continuous"/><w:pgSz w:w="11906" w:h="16838" w:code="9"/>'
         '<w:pgMar w:top="1077" w:right="907" w:bottom="1440" w:left="907" w:header="720" w:footer="720" w:gutter="0"/>'
         '%s<w:docGrid w:linePitch="360"/></w:sectPr></w:pPr></w:p>')


def FIGURE_WIDE(fname, caption):
    """статья в одну колонку: рисунок на ширину текста, как и остальные"""
    FIGURE(fname, caption, width_cm=16.0)


# ------------------------------------------------------------------ таблицы
BRD = ''.join('<w:%s w:val="single" w:sz="2" w:space="0" w:color="auto"/>' % s for s in ("top", "left", "bottom", "right"))


def TABLE(title, head, rows, widths, align=None, head0=None):
    body.append(P("tablehead", title, ppr="<w:keepNext/><w:keepLines/>"))
    widths = [int(round(w * 9600.0 / sum(widths))) for w in widths]       # одна колонка: таблица на ширину полосы
    tw = sum(widths)
    x = ['<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>%s<w:insideH w:val="single" w:sz="2" w:space="0" w:color="auto"/>'
         '<w:insideV w:val="single" w:sz="2" w:space="0" w:color="auto"/></w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="45" w:type="dxa"/>'
         '<w:right w:w="45" w:type="dxa"/></w:tblCellMar><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>'
         '</w:tblPr><w:tblGrid>%s</w:tblGrid>' % (tw, BRD, "".join('<w:gridCol w:w="%d"/>' % w for w in widths))]

    def cell(txt, w, style, jc, span=1, shade=False, keep=True):
        tcpr = '<w:tcW w:w="%d" w:type="dxa"/>%s<w:tcBorders>%s</w:tcBorders>%s<w:vAlign w:val="center"/>' % (
            w, '<w:gridSpan w:val="%d"/>' % span if span > 1 else "", BRD, '<w:shd w:val="clear" w:color="auto" w:fill="EDEDED"/>' if shade else "")
        return '<w:tc><w:tcPr>%s</w:tcPr><w:p><w:pPr><w:pStyle w:val="%s"/>%s<w:jc w:val="%s"/><w:rPr><w:lang w:val="ru-RU"/></w:rPr></w:pPr>%s</w:p></w:tc>' % (
            tcpr, style, "<w:keepNext/>" if keep else "", jc, runs(txt))
    if head0:                                                   # верхняя строка шапки: [(текст, число столбцов), ...]
        c0, k = [], 0
        for txt, sp in head0:
            c0.append(cell(txt, sum(widths[k:k + sp]), "tablecolsubhead", "center", sp))
            k += sp
        x.append('<w:tr><w:trPr><w:cantSplit/><w:tblHeader/><w:jc w:val="center"/></w:trPr>' + "".join(c0) + "</w:tr>")
    x.append('<w:tr><w:trPr><w:cantSplit/><w:tblHeader/><w:jc w:val="center"/></w:trPr>' +
             "".join(cell(h, w, "tablecolsubhead", "center") for h, w in zip(head, widths)) + "</w:tr>")
    for ri, r in enumerate(rows):
        last = ri == len(rows) - 1
        if isinstance(r, str):                                  # строка-разделитель группы
            x.append('<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>%s</w:tr>' % cell(r, tw, "tablecopy", "left", len(widths), True))
            continue
        x.append('<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>' +
                 "".join(cell(v, w, "tablecopy", (align[i] if align else ("left" if i == 0 else "center")), keep=not last) for i, (v, w) in enumerate(zip(r, widths))) + "</w:tr>")
    x.append("</w:tbl>")
    body.append("".join(x))
    body.append('<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="160" w:lineRule="exact"/></w:pPr></w:p>')   # отбивка после таблицы


def NOTE(text):
    body.append(P("tablecopy", text, ppr='<w:spacing w:before="40" w:after="160"/><w:jc w:val="left"/>'))


def EQ(expr, num):
    body.append('<w:p><w:pPr><w:pStyle w:val="equation"/></w:pPr><w:r><w:tab/></w:r>%s<w:r><w:tab/></w:r>%s</w:p>' % (
        runs(expr, '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:i/>'),
        runs("(%d)" % num, '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>')))



# ================================================================== ТЕКСТ СТАТЬИ v8b
import glob

sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, "paper"))
_argv = sys.argv
sys.argv = [sys.argv[0], "cone"]
import opt_rad as OR  # noqa: E402
sys.argv = _argv
import wide_rule as WR  # noqa: E402
IT = os.path.join(BASE, "итог")
J = lambda n: json.load(open(os.path.join(IT, n), encoding="utf-8"))
RAD = J("radiators.json")
SUM = J("сводка.json")
FW = J("fw_check.json")
BWN = json.load(open(os.path.join(BASE, "paper", "bw_narrow.json"), encoding="utf-8"))
RADS = [("short", "укороченный"), ("cone", "конусный"), ("stepcone", "ступенчато-конусный"), ("prof3", "профилированный"),
        ("dome", "с головкой")]
RSH = {"short": "укороч.", "cone": "конусный", "stepcone": "ступ.-кон.", "prof3": "профил.", "dome": "с головк."}
LAYS = ["крест 20", "крест 28", "5×5 без углов", "5×5", "6×6 без углов", "6×6"]
LK = {"p20": "крест 20", "p28": "крест 28", "g21": "5×5 без углов", "g25": "5×5", "g32": "6×6 без углов", "g36": "6×6"}
RK = {"U": "укороченный", "K": "конусный", "G": "ступенчато-конусный", "P": "профилированный", "D": "с головкой"}
STEPS = (7.2, 8.0, 9.0)
LAM34, LAM35 = 299.792458 / 34, 299.792458 / 35
mn = lambda r: min(r["сектор_E"], r["сектор_H"])
st = lambda d: ru(d, 1) if d % 1 else ru(d, 0)
bwn = lambda r: min(BWN[r["pp"]]["E"], BWN[r["pp"]]["H"])          # ширина узкого луча по нормали, 34 ГГц


def row(lay, d, rad):
    for r in SUM:
        if r["расстановка"] == lay and r["шаг"] == d and r["излучатель"] == rad:
            return r
    return None


def name_pp(pp):
    _, lk, d, rk = pp.split("_")
    return "%s, %s мм, %s" % (LK[lk], {"d7p2": "7,2", "d8": "8", "d9": "9"}[d], RK[rk])


RKS = {"U": "укороч.", "K": "конусный", "G": "ступ.-кон.", "P": "профил.", "D": "с головкой"}


def name_tab(pp):                    # то же, с сокращёнными названиями излучателей — для таблиц
    _, lk, d, rk = pp.split("_")
    return "%s, %s мм, %s" % (LK[lk], {"d7p2": "7,2", "d8": "8", "d9": "9"}[d], RKS[rk])


def geom(fam):
    el = OR.elem(RAD[fam]["x"], fam)
    return max(z2 for *_, z2 in el["diel"]), -min(z1 for *_, z1, _ in el["diel"])


def span(vals, n=0):
    lo, hi = min(vals), max(vals)
    return ru(lo, n) if ru(lo, n) == ru(hi, n) else "%s–%s" % (ru(lo, n), ru(hi, n))


SB = J("strict_broadside.json")                       # широкий луч по нормали, строгий критерий
wide0 = lambda r: SB[r["pp"]].get("W") or 0.0
SC = json.load(open(os.path.join(BASE, "paper", "strict_check.json"), encoding="utf-8"))   # строгая проверка прежних решений
WF = {}
for f_ in glob.glob(os.path.join(IT, "wfixs_pp_*_20_*.json")):
    d_ = json.load(open(f_, encoding="utf-8"))
    for k_, v_ in d_.items():
        if k_ != "pp":
            WF[(d_["pp"], int(round(v_["W0"])))] = v_


def widescan(r, T):                 # одни фазы; решение для большего сектора годится и для меньшего
    w = J("wscan_%s.json" % r["pp"])
    ok = [(v["W"], k) for T2, d in w.items() if T2.isdigit() and int(T2) >= int(T) for k, v in d.items() if v and v["ok"]]
    return max(ok) if ok else (0.0, "—")


def xopt(pp):                        # кресты: подбор амплитуд и фаз на сектор ±20° (разд. VII), лучшее допустимое
    f = os.path.join(IT, "xopt_%s.json" % pp)
    if not os.path.exists(f):
        return 0.0, None
    d = json.load(open(f, encoding="utf-8")).get("20", {})
    c = [(v["W"], v) for v in d.values() if isinstance(v, dict) and v.get("ok")]
    return max(c, key=lambda t: t[0]) if c else (0.0, None)


def wboth(pp, T):                    # амплитуды и фазы (итог/wboth_*.json и xopt_*.json), то же правило; не уже, чем одни фазы
    f = os.path.join(IT, "wboth_%s.json" % pp)
    d = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    c = [v["W"] for T2, v in d.items() if T2.isdigit() and int(T2) >= int(T) and v.get("ok")]
    if int(T) <= 20:
        c.append(xopt(pp)[0])
    r = next(x for x in SUM if x["pp"] == pp)
    ph = wide0(r) if T == "0" else widescan(r, T)[0]
    return max(c + [ph]), ph


def th_free(d, lam):                 # наибольший θ0 без дифракционного лепестка в видимой области
    s = lam / d - 1
    return float(np.degrees(np.arcsin(s))) if s > 0 else 0.0


best_n = max(SUM, key=lambda r: (mn(r), r["сектор_D"], r["излучатель"] == "конусный"))
fw_n = [v for v in FW.values() if v["plan"]["kind"] == "narrow"]
fw_dn = [abs(v["worst"] - v["model"]) for v in fw_n]
fw_w0 = {v["plan"]["pp"]: v for v in FW.values() if v["plan"]["kind"] == "wide0"}
fw_ws = [v for v in FW.values() if v["plan"]["kind"] == "widescan"]
_fwsec = {}                           # решётки, у которых на границе найденного сектора полноволновой УБЛ выше −10 дБ
for v in fw_n:
    p = v["plan"]
    sec = J("scan_%s.json" % p["pp"])["narrow"][p["plane"]]["sector"]
    if p["th0"] == sec and v["worst"] > -9.95:
        _fwsec.setdefault(p["pp"], []).append(v["worst"] - v["model"])
_fw_pp = sorted({v["plan"]["pp"] for v in fw_n})
_wsll = [v["sll"] for v in list(fw_w0.values()) + fw_ws if v["sll"] > -9.95]
best_w = max(SUM, key=wide0)
_bw = WR.best(best_w["pp"])
from synth import Array  # noqa: E402
from wide_lib import pattern as _pat  # noqa: E402
_A = Array(best_w["pp"])
_bwD0 = SB[best_w["pp"]]["D0"] if "D0" in SB[best_w["pp"]] else float(np.mean([_pat(_A, np.exp(1j * np.radians(_bw[2])), f)[0, 0] for f in ("33", "34", "35")]))
_brk = []
for fn in glob.glob(os.path.join(IT, "scan_pp_*.json")):
    s_ = json.load(open(fn, encoding="utf-8"))
    for nm, v in s_["wide"].items():
        _brk.append(min(v["E"]["sector"], v["H"]["sector"]))
_brk = np.array(_brk)
import rad_report as RR  # noqa: E402
_pl = []                              # профилированный: лучший по КНД вариант подбора (штраф за КНД ниже 16,5 дБи)
for ln in open(os.path.join(BASE, "work", "opt_prof3.log"), encoding="utf-8"):
    m_ = re.match(r"(\S+) \[.*?\] КСВН ([\d.]+) штраф ([\d.]+)", ln)
    if m_:
        _pl.append((float(m_.group(2)) + float(m_.group(3)), m_.group(1)))
_pbest = float(RR.pattern(min(_pl)[1], "34")[0, 0])
_bs = sorted(SUM, key=lambda r: -widescan(r, "10")[0])
_w10max = widescan(_bs[0], "10")[0]
_n30 = [r for r in SUM if widescan(r, "30")[0] > 0]
_fwdesc = "расхождение по худшему УБЛ не более %s дБ; у одной из %d проверенных решёток (%s) сектор по полноволновому " \
          "расчёту меньше" % (ru(max(fw_dn)), len(_fw_pp), ", ".join(name_pp(p).rsplit(",", 1)[0] for p in _fwsec))

FW2 = J("fw2_check.json")
_fw2 = list(FW2.values())
_fw2s = [v for v in _fw2 if v["plan"]["kind"] == "widescan"]
_fw2n = {v["plan"]["pp"]: v for v in _fw2 if v["plan"]["kind"] == "wide0"}
_fw2_sll = max(v["sll"] for v in _fw2)
_fw2_dip = max(v["dip"] for v in _fw2)
ceil1 = lambda x: float(np.ceil(x * 10 - 1e-9) / 10)


# амплитудные распределения узкого луча (итог/amp_*.json)
def amp_best(pp):
    L = J("amp_%s.json" % pp)["laws"]
    u = L["равномерное"]
    c = [(min(v["sector"]["E"], v["sector"]["H"]), v["D0"] - u["D0"], k, v) for k, v in L.items()
         if u["D0"] - v["D0"] <= 1.5 and v["vswr"] <= 1.5]
    b = max(c, key=lambda t: (t[0], t[1]))
    return {"u": min(u["sector"]["E"], u["sector"]["H"]), "uD": u["sector"]["D"], "D0": u["D0"], "b": b[0], "law": b[2],
            "dD": b[1], "bD": b[3]["sector"]["D"], "vs": b[3]["vswr"], "L": L}


LAWN = lambda k: "равн." if k == "равномерное" else ("плечи" if k.startswith("ступ") else "p = " + k.split("=")[1].replace(".", ","))
_AB = {r["pp"]: amp_best(r["pp"]) for r in SUM}
_ak = lambda lay, d, nm="конусный": _AB[row(lay, d, nm)["pp"]]
_WB = sorted(os.path.basename(f)[6:-5] for f in glob.glob(os.path.join(IT, "wboth_pp_*.json"))) + ["pp_p20_d7p2_K"]
_wb30 = max(wboth(pp, "30")[0] for pp in _WB)

# кресты: широкий луч одними фазами на сектор ±20° (итог/xphase_*.json), полноволновая проверка (итог/fw4_check.json)
_XP = {os.path.basename(f)[7:-5]: json.load(open(f, encoding="utf-8"))["20"] for f in glob.glob(os.path.join(IT, "xphase_pp_*.json"))}
_xw = lambda pp: _XP[pp]["phase"]["W"] if _XP[pp]["phase"]["ok"] else 0.0
_xbest = max(_XP, key=_xw)
_xbr = next(r for r in SUM if r["pp"] == _xbest)
FW4 = list(J("fw4_check.json").values())
_fw4ws = [v for v in FW4 if v["plan"]["kind"] == "widescan"]
_fw4_0 = next(v for v in FW4 if v["plan"]["kind"] == "wide0")


def worst20(pp):                      # худший УБЛ узкого луча при отклонении 0…20° во всех трёх плоскостях
    s_ = J("scan_%s.json" % pp)["narrow"]
    return max(r_["worst"] for pl in "EHD" for r_ in s_[pl]["rows"] if r_["th0"] <= 20)


# потери мощности в управляемых аттенюаторах при одинаковой мощности каналов: доля 1 − Σa²/(N·max a²)
att = lambda a: float(1 - np.sum(np.abs(a) ** 2) / len(a) / np.max(np.abs(a)) ** 2)
XO = J("xopt_pp_p20_d7p2_K.json")["20"]["refine"]
_attn = [att(np.array(v["amp"])) for r in SUM for k, v in J("amp_%s.json" % r["pp"])["laws"].items() if k.startswith("cos")]
_attw = [att(np.array(J("wboth_%s.json" % pp)[T]["amp"])) for pp in sorted(os.path.basename(f)[6:-5] for f in
         glob.glob(os.path.join(IT, "wboth_pp_*.json"))) for T in ("0", "10", "20", "30")
         if T in J("wboth_%s.json" % pp) and J("wboth_%s.json" % pp)[T].get("ok")]
_attw = [x for x in _attw if x > 0.01]
_att_best = [att(np.array(J("amp_%s.json" % r["pp"])["laws"][amp_best(r["pp"])["law"]]["amp"])) for r in SUM
             if amp_best(r["pp"])["law"] != "равномерное" and r["шаг"] in (7.2, 8.0)
             and r["излучатель"] in ("конусный", "ступенчато-конусный", "укороченный")]      # законы табл. VI
_attr = "%d–%d" % (round(100 * min(_att_best + _attw)), round(100 * max(_att_best + _attw + [att(np.array(XO["amp"]))])))
FW3 = list(J("fw3_check.json").values())

_HX37 = J("scan_pp_hex37_d7p2_G.json")
_HX37s = {p: _HX37["narrow"][p]["sector"] for p in "EHD"}
_HX37d = float(np.mean([_HX37["narrow"]["E"]["rows"][0]["D"][f] for f in ("33", "34", "35")]))
_FW6S = J("fw6_strict.json")
_FW6 = J("fw6_check.json")
JP = lambda n: json.load(open(os.path.join(BASE, "paper", n), encoding="utf-8"))      # данные, пересчитанные для v15 в paper/
_S7G = JP("sub7_2deg_v15.json")["pp_hex37_d7p2_G"]       # семёрка, отклонение через 2°
_S7K = JP("sub7_2deg_v15.json")["pp_hex37_d7p2_K"]
_S7U = JP("sub7_2deg_v15.json")["pp_hex37_d7p2_U"]


def s7sec(rows):                     # наибольший θ0, до которого включительно строгий УБЛ семёрки не выше −10 дБ
    return max([r_[0] for r_ in rows if all(q[2] <= -9.95 for q in rows if q[0] <= r_[0])] or [0])


_s7G = {p: s7sec(_S7G[p]) for p in "EHD"}
_s7K = {p: s7sec(_S7K[p]) for p in "EHD"}
def gl_threshold(phi0, f=35.0, a1=(7.2, 0.0), a2=(3.6, 6.3)):
    """наименьший угол отклонения в плоскости φ0, при котором ближайшая копия луча входит в видимую область"""
    lam = 299.792458 / f
    A_ = np.array([a1, a2]).T
    B_ = np.linalg.inv(A_).T * lam                              # векторы обратной решётки ×λ (в u, v)
    for t in np.arange(0, 90.01, 0.1):
        u0, v0 = np.sin(np.radians(t)) * np.cos(np.radians(phi0)), np.sin(np.radians(t)) * np.sin(np.radians(phi0))
        for m in range(-2, 3):
            for n in range(-2, 3):
                if m or n:
                    g = m * B_[:, 0] + n * B_[:, 1]
                    if np.hypot(u0 - g[0], v0 - g[1]) <= 1.0:
                        return float(t)
    return 90.0


_glE, _glH = gl_threshold(90.0), gl_threshold(0.0)
_s7G20 = [next(r_[2] for r_ in _S7G[p] if r_[0] == 20) for p in "EHD"]
nsp = lambda v, n=1: ru(max(v), n) if ru(max(v), n) == ru(min(v), n) else "%s…%s" % (ru(max(v), n), ru(min(v), n))
# какие элементы включать (итог/onoff_*): общие фазы на сектор ±20°
_ONF = {s_: J("onoff_pp_hex37_d7p2_G_%s_20.json" % s_) for s_ in ("c1", "c3", "c4", "c7", "c9x", "c9y", "c13", "c19")}
_HX37G = Array("pp_hex37_d7p2_G")
_rr = np.hypot(*_HX37G.pos.T)
_c0, _nb = int(np.argmin(_rr)), np.where((_rr > 1) & (_rr < 7.5))[0]
_k34 = int(np.argmin(abs(_HX37G.fs - 34.0)))
_cpl34 = 20 * np.log10(np.abs(_HX37G.S[_k34, _nb, _c0]))                       # связь портов центра и соседей, 34 ГГц
# двусторонняя ДН (итог/twoway_cst.json — CST; итог/twoway.json — модель; paper/twoway_lin37.json — семёрка / 37)
_TWC = J("twoway_cst.json")
_TW = J("twoway.json")
_TW37 = json.load(open(os.path.join(BASE, "paper", "twoway_lin37.json"), encoding="utf-8"))["7 лин. / 37 лин."]
# ---------------- v15: излучатели сетки 37 (paper/fig_v15_rads.json <- итог/scan_pp_hex37_d7p2_*.json),
# таблицы фаз с правилом конуса (итог/perang4_*.json), полноволновые проверки (итог/fw16..fw18*_check.json + R35 из logs,
# свод — paper/fig_v15_wide.json), средний луч 19 (итог/fw11_check.json), двусторонняя ДН (итог/twoway_pp_hex37_d7p2_U/G.json)
RV = JP("fig_v15b_rads.json")
P4 = lambda rad, st: J("perang4_pp_hex37_d7p2_%s_%s.json" % (rad, st))["res"]
P4U, P4G, P4U10 = P4("U", "c7_24"), P4("G", "c7_24"), P4("U10", "c7_24")
_SETS = [("c7_24", "семёрка"), ("c7+13_24", "семёрка + 1 элемент на оси E"), ("c7+23_24", "семёрка + 1 элемент на оси E (с другой стороны)"),
         ("c7+13+23_24", "семёрка + 2 элемента на оси E"), ("c7+6+26_24", "семёрка + 2 элемента сверху"),
         ("c7+10+30_24", "семёрка + 2 элемента снизу"), ("c7+6+26+13_24", "семёрка + 3 элемента сверху")]
P4US = {k_: P4("U", k_) for k_, _ in _SETS}
P4GS = {k_: P4("G", k_) for k_, _ in _SETS}
C37 = J("perang4_pp_hex37_d7p2_U_c37_0.json")["res"]
FWU = JP("fig_v15b_wide.json")
CONE = JP("fig_v15b_cone.json")
TOL = JP("tol_U_c7_v15b.json")                         # таблица фаз без учёта ошибок (копия расчёта 04.11 05:57, см. logs/tol_U.txt)
TOL5 = J("tol_perang5_pp_hex37_d7p2_U_c7.json")
TQ72 = J("tol_perang4_pp_hex37_d7p2_U_c7.json")             # из этих файлов берётся только q5mc5 = [среднее, 90 %]
TQ70 = J("tol_perang4_pp_hex37_d7_U_c7.json")
_q5 = lambda D, t, i: max(D["%s%d" % (p, t)]["q5mc5"][i] for p in "EHD")
_q5s = lambda D, t, i: [D["%s%d" % (p, t)]["q5mc5"][i] for p in "EHD"]                    # таблица фаз, подобранная с учётом ошибок 5°/0,3 дБ (20°)
FW20 = J("fw20_check.json")                                # узкий луч укороченного излучателя на краю сектора, полноволновой
_n20 = {v_["plan"]["plane"]: v_ for v_ in FW20.values()}
FW21 = J("fw21_check.json")
FW22 = {(v_["plan"]["plane"], int(v_["plan"]["th0"])): v_ for v_ in J("fw22_check.json").values()}   # узкий луч, 10 и 20°
TWCU = J("twoway_cst_U.json")                              # двусторонняя ДН, полноволновой: передача — семёрка с таблицей фаз                                # широкий луч семёрки при 25°, полноволновой


def _r35(fn):
    r_ = {}
    for ln_ in open(os.path.join(BASE, "logs", fn), encoding="utf-8", errors="replace"):
        m_ = re.match(r"(\S+) .*R35: (-?[\d.]+)", ln_)
        if m_:
            r_[m_.group(1)] = float(m_.group(2))
    return r_


_R21 = _r35("fw21_run.txt")
FW25 = {v_["plan"]["plane"]: dict(v_, worst=max(v_["strict"], v_["inplane"], _R21.get(k_, -99))) for k_, v_ in FW21.items()}
_lim = lambda t: ["%s%s" % (pl, t) for pl in "EHD"]                 # допуски и разрядность ФВ: ideal, q3..q6, mc5/mc10 = [среднее, 90 %]
_NU = J("scan_pp_hex37_d7p2_U.json")["narrow"]
_pkU = lambda p: span([v_ for v_ in next(r_ for r_ in _NU[p]["rows"] if r_["th0"] == _NU[p]["sector"])["th"].values()], 0)
_X1516 = "15–16°"
_N7 = J("scan_pp_hex37_d7_U.json")["narrow"]
_s7n = {p: _N7[p]["sector"] for p in "EHD"}
_pk7 = lambda p: span(list(next(r_ for r_ in _N7[p]["rows"] if r_["th0"] == _N7[p]["sector"])["th"].values()), 0)
_vs7 = max(r_["vswr"] for p in "EHD" for r_ in _N7[p]["rows"] if r_["th0"] <= _N7[p]["sector"])
_D7 = float(np.mean(list(_N7["E"]["rows"][0]["D"].values())))
P47 = J("perang4_pp_hex37_d7_U_c7_24.json")["res"]
FW23 = {v_["plan"]["plane"]: v_ for v_ in J("fw23_check.json").values()}
_R24 = {}
for ln_ in open(os.path.join(BASE, "logs", "fw24_run.txt"), encoding="utf-8", errors="replace"):
    m_ = re.match(r"(\S+) .*R35: (-?[\d.]+)", ln_)
    if m_:
        _R24[m_.group(1)] = float(m_.group(2))
FW24 = {v_["plan"]["plane"]: dict(v_, worst=max(v_["strict"], v_["inplane"], _R24.get(k_, -99))) for k_, v_ in J("fw24_check.json").items()}
_S70 = ("При шаге 7,0 мм (трубки вплотную) сектор узкого луча шире на 2°: %d/%d/%d° (максимум на %s, %s и %s°), "
        "а широкий луч практически тот же: по полноволновому расчёту не выше %s дБ при 20°, по сумме ДН не выше %s дБ при 25°." % (
            _s7n["E"], _s7n["H"], _s7n["D"], _pk7("E"), _pk7("H"), _pk7("D"), ru(max(v_["worst"] for v_ in FW24.values()), 1),
            ru(max(P47["%s25" % p]["sll"] for p in "EHD"), 1)))                                           # крест, одни фазы, ±20°: в зависимости от запуска подбора
FW11 = J("fw11_check.json")
TWU, TWG = J("twoway_pp_hex37_d7p2_U.json"), J("twoway_pp_hex37_d7p2_G.json")
_KU = ["%s%d" % (pl, t) for t in (5, 10, 15, 20) for pl in "EHD"]
_K20 = ["%s20" % pl for pl in "EHD"]
_fwc7 = [k_ for k_ in _KU if "c7+" not in FWU[k_]["set"]]          # проверки в CST именно семёрки
_uw = lambda t: [FWU["%s%d" % (pl, t)]["worst"] for pl in "EHD"]
_rv = lambda k_, p: RV[k_]["sector"][p]
_s7U = {p: s7sec(_S7U[p]) for p in "EHD"} if "s7sec" in globals() else None
# ================================================================== аннотация
body.append(P("Abstract", "Аннотация—Исследована малогабаритная фазированная антенная решётка Ka-диапазона (33–35 ГГц) из "
              "диэлектрических стержневых излучателей в круглых волноводах; управление — только фазами и включением/выключением "
              "каналов. Требования: узкий и широкий (не уже 24°) лучи отклоняются в секторе ±20° при уровне боковых лепестков "
              "(УБЛ) не выше −10 дБ. В квадратной сетке широкого сканирующего луча нет. Рекомендована треугольная сетка из 37 "
              "элементов с шагом 7,2 мм и укороченным излучателем. Узкий луч всей решётки отклоняется на %d° в E-плоскости, %d° "
              "в H-плоскости и %d° по диагонали (расчёт по ДН излучателей в составе решётки, на краю сектора подтверждён "
              "полноволновым расчётом). Широкий луч формирует центральная семёрка со своей таблицей фаз на каждое направление; "
              "по полноволновому расчёту УБЛ не выше %s дБ в секторе ±20°, при 25° — на пороге −10 дБ. С фазовращателями 5 бит "
              "и разбросом каналов 5° и 0,3 дБ требование выполняется в среднем в секторе ±20°, с вероятностью 90 %% — в ±15°. Для подбора фаз критерий УБЛ дополнен ограничением "
              "уровня дальше 35° от оси луча. Шаг 7,0 мм расширяет сектор узкого луча на 2°, но уменьшает запасы." % (
                  _rv("U", "E"), _rv("U", "H"), _rv("U", "D"), ru(max(_uw(20)), 1)),
              rpr="<w:b w:val=\"0\"/><w:i/><w:iCs/>"))
body.append(P("Keywords", "Ключевые слова—фазированная антенная решётка, диэлектрическая стержневая антенна, сектор "
              "сканирования, дифракционный лепесток, расширение луча, фазовое распределение, Ka-диапазон",
              rpr="<w:i w:val=\"0\"/>"))

# ================================================================== I
H1("Введение")
T("Диэлектрические стержневые антенны применяются в миллиметровом диапазоне благодаря простоте и широкополосности "
  "[1]–[3]. Решётки из них с электронным управлением лучом интересны для бортовых систем, где ограничены габариты и "
  "число каналов [4], [5]. Такой решётке нужны два режима: узкий луч, отклоняемый в возможно большем секторе, и "
  "широкий луч для обзора, который тоже желательно отклонять.")
T("Сектор сканирования малой решётки ограничен дифракционным лепестком, а его уровень задаётся диаграммой "
  "направленности (ДН) излучателя в составе решётки и шагом. Шаг здесь ограничен конструкцией: излучатели вставлены "
  "в круглые волноводы ⌀6,2 мм с наружным диаметром трубки 7 мм. В работе для пяти излучателей, трёх шагов и восьми "
  "расстановок (шести с квадратной и двух с треугольной сеткой) найдены углы сканирования узкого и широкого лучей при управлении одними фазами; амплитудное "
  "управление по техническому заданию не используется (в каналах только фазовращатели и коммутация). Для широкого сканирующего луча предложена треугольная сетка с делением "
  "раскрыва: узкий луч формируют все элементы, широкий — центральная группа; для неё сравнены наборы включаемых "
  "элементов и своя таблица фаз на каждое направление луча, а для треугольной сетки дополнительно сравнены "
  "излучатели, в том числе укороченные. Для таблиц фаз критерий уровня боковых лепестков дополнен ограничением "
  "уровня вдали от оси луча (разд. IV). Основные результаты относятся к односторонней ДН; "
  "двусторонняя ДН приёмопередающей РЛС рассмотрена отдельно в конце работы.")

# ================================================================== II
H1("Решётка")
H2("Конструкция")
T("Излучатели установлены в отверстия ⌀6,2 мм общей металлической пластины толщиной 2 мм; под пластиной к отверстиям "
  "примыкают трубки — круглые волноводы ⌀6,2 мм с наружным диаметром 7 мм. Край пластины отстоит на 3 мм от наружного "
  "диаметра крайних трубок. Каждый излучатель питается волной H₁₁ своего волновода, вектор E направлен вдоль оси y; "
  "амплитуда и фаза задаются на входе волновода (порте) каждого излучателя.")
H2("Шаг")
_g = {d: th_free(d, LAM35) for d in STEPS}
T("При трубках вплотную шаг равен 7 мм, поэтому наименьший шаг выбран 7,2 мм (зазор 0,2 мм); кроме него рассмотрены "
  "8 и 9 мм — %s, %s и %s длины волны на 34 ГГц. Дифракционный лепесток множителя решётки не входит в видимую "
  "область при отклонении луча на угол θ₀, если [6], [7]" % (ru(7.2 / LAM34, 2), ru(8 / LAM34, 2), ru(9 / LAM34, 2)))
EQ("d/λ ≤ 1/(1 + sin θ₀),", 1)
body.append(P("a3", "где d — шаг. На верхней частоте 35 ГГц это даёт θ₀ ≤ %s° при шаге 7,2 мм и θ₀ ≤ %s° при 8 мм, а при "
              "9 мм лепесток лежит в видимой области уже при луче по нормали (под углом %s°). Однако для сектора "
              "существенно не само условие (1), а уровень лепестка: множитель решётки периодичен, и дифракционный "
              "лепесток повторяет главный с весом ДН излучателя в направлении лепестка. Поэтому излучатель, ДН "
              "которого быстро спадает за пределами главного лепестка, расширяет сектор, а излучатель с широкой ДН "
              "его сужает." % (ru(_g[7.2], 0), ru(_g[8.0], 0), ru(float(np.degrees(np.arcsin(LAM35 / 9))), 0)),
              ppr='<w:ind w:firstLine="0"/>'))
H2("Расстановки")
T("Рассмотрены восемь расстановок: шесть с квадратной сеткой (рис. 1) — крест из 20 элементов (центральный блок 2×2 и плечи 2×2), крест из 28 "
  "элементов (плечи удлинены на один ряд), квадраты 5×5 и 6×6 и те же квадраты со срезанными угловыми элементами — "
  "далее «без углов», из 21 и 32 элементов; две треугольные сетки из 19 и 37 элементов разобраны в разд. VIII. Каждая расстановка рассчитана при трёх шагах с каждым излучателем, кроме "
  "излучателя с головкой при шаге 9 мм; всего %d решётки. Решётка далее обозначается расстановкой, шагом и "
  "излучателем, например «6×6 без углов, 7,2 мм, конусный». Амплитуды всех излучателей равны и управляются одни "
  "фазы; спад амплитуды к краю раскрыва рассмотрен для сравнения в разд. IX." % len(SUM))
FIGURE("f4_layouts.png", "Расстановки при шагах 7,2, 8 и 9 мм: отверстия ⌀6,2 мм в пластине; подписаны число излучателей "
       "N и габарит пластины.")

# ================================================================== III
H1("Излучатели")
T("Пять излучателей (рис. 2) изготавливаются из пластика с ε = 2,4, tg δ = 0,0055 и различаются способом "
  "согласования с волноводом и формой наружной части. Укороченный (а) и конусный (б) согласуются внутренним конусом, "
  "переходящим в заполненный участок волновода, и излучают наружным конусом длиной 16 и %s мм. "
  "Ступенчато-конусный (в) согласуется одной ступенью уменьшенного диаметра вместо конуса, снаружи — конус. "
  "Профилированный (г) — длинный стержень с пологим сужением и концевым конусом, задуманный как самый направленный. "
  "Излучатель с каплевидной головкой (д), далее — «с головкой», — короткий: над пластиной выступает только головка высотой %s мм. Размеры каждого "
  "подобраны по наименьшему значению наибольшего КСВН в полосе 33–35 ГГц на пластине 30×30 мм, с условием, чтобы минимумы КСВН лежали в "
  "полосе." % (ru(geom("cone")[0] - RAD["cone"]["x"][2], 0), ru(geom("dome")[0], 1)))
FIGURE("f1_rads.png", width_cm=11.0, caption= "Осевые сечения излучателей: а — укороченный; б — конусный; в — ступенчато-конусный; "
       "г — профилированный; д — с головкой. Серым — трубка ⌀6,2/7 мм и пластина 2 мм.")
_rt = []
for fam, nm in RADS:
    p = RAD[fam]["pat"]["34"]
    h, l = geom(fam)
    _rt.append([RSH[fam], ru(h, 1), ru(l, 1), ru(RAD[fam]["vswr_max"], 2), ru(p["D"], 1), "%s/%s" % (ru(p["wE"], 0), ru(p["wH"], 0))])
TABLE("Излучатели на пластине 30×30 мм: высота над пластиной, длина в волноводе, КСВН в 33–35 ГГц; КНД и ширина ДН "
      "(E/H-плоскость) — на 34 ГГц",
      ["Тип", "Высота, мм", "В волноводе, мм", "КСВН", "КНД, дБи", "Ширина ДН, град"],
      _rt, [1000, 700, 860, 640, 700, 960])
T("По ДН излучатели образуют ряд (рис. 3, табл. I), а по согласованию все они равноценны: КСВН не более %s (рис. 4). Излучатель с "
  "головкой имеет самую широкую ДН, %s° в E-плоскости, и под 45° её уровень всего %s дБ (у конусного — %s дБ); "
  "укороченный — %s°, конусный, ступенчато-конусный и профилированный — %s°. Профилированный излучатель длиной %s мм "
  "над пластиной даёт не более %s дБи; в решётках использован вариант с наименьшим КСВН и КНД %s дБи, по ДН близкий к "
  "конусному." % (
      ru(max(RAD[f]["vswr_max"] for f, _ in RADS), 2), ru(RAD["dome"]["pat"]["34"]["wE"], 0), ru(RAD["dome"]["pat"]["34"]["E45"], 0),
      ru(RAD["cone"]["pat"]["34"]["E45"], 0), ru(RAD["short"]["pat"]["34"]["wE"], 0),
      span([RAD[f]["pat"]["34"][k] for f in ("cone", "stepcone", "prof3") for k in ("wE", "wH")]),
      ru(geom("prof3")[0], 0), ru(_pbest, 1), ru(RAD["prof3"]["pat"]["34"]["D"], 1)))
FIGURE_WIDE("f3_pat_v15g.png", "Нормированные ДН излучателей на 34 ГГц: сплошная линия — E-плоскость, штриховая — "
            "H-плоскость; над панелью — название, ширина ДН по уровню −3 дБ в E/H-плоскостях и КНД. Вертикальные линии ±45° "
            "отмечают область, куда при сканировании приходит дифракционный лепесток решётки.")
FIGURE("f2_vswr.png", "КСВН излучателей на пластине 30×30 мм; серым выделена рабочая полоса 33–35 ГГц.")

# ================================================================== IV
H1("Методика")
T("Для каждой решётки в CST Microwave Studio рассчитаны поля при возбуждении каждого порта в отдельности (остальные "
  "нагружены), что даёт ДН каждого излучателя в составе решётки e_{n}(θ, φ) и матрицу рассеяния S на 33, 34 и 35 ГГц; "
  "порты одной четверти рассчитаны явно, остальные получены отражением. Поле при любом возбуждении a_{n} равно сумме")
EQ("E(θ, φ) = Σ_{n} a_{n} e_{n}(θ, φ),", 2)
body.append(P("a3", "а активный коэффициент отражения порта m — Γ_{m} = Σ_{n} S_{mn} a_{n}/a_{m}. Здесь a_{n} = exp(jψ_{n}), "
              "ψ_{n} — фаза n-го излучателя, θ — угол от нормали, φ — азимут. Так любое фазовое распределение "
              "оценивается за доли секунды без нового электродинамического расчёта; выборочные варианты проверены "
              "полноволновым расчётом с одновременным возбуждением всех портов (разд. X).",
              ppr='<w:ind w:firstLine="0"/>'))
T("Критерии одинаковы для всех решёток и проверяются на 33, 34 и 35 ГГц. Узкий луч допустим, если худший уровень "
  "боковых лепестков (УБЛ) по всей передней полусфере вне главного лепестка не выше −10 дБ и активный КСВН всех портов "
  "не более 1,5. Сектор — наибольший угол θ₀, до которого включительно (шагом 2°) луч допустим; луч отклоняется "
  "линейным набегом фазы в E-плоскости (φ = 90°), H-плоскости (φ = 0°) и диагональной (φ = 45°). Широкий луч допустим, "
  "если: уровень ДН в направлении луча не более чем на 3 дБ ниже её максимума (луч не раздвоен); внутренние провалы "
  "в пределах ширины луча не глубже 3 дБ; УБЛ не выше −10 дБ; активный КСВН не более 1,5. Главным лепестком широкого "
  "луча считается связная область выше уровня −3 дБ вокруг направления луча вместе со всем, что достижимо от неё "
  "монотонным спуском; любой отдельный максимум за этим спуском — боковой лепесток (для узкого луча это обычное "
  "определение). Более простое правило — считать частью луча всю связную область выше −10 дБ — засчитывает в луч "
  "«плечи» −5…−7 дБ рядом с главным лепестком; ниже оно называется упрощённым критерием и применяется только для "
  "предварительного подбора в разд. VI, а итог проверяется по основному. Ширина широкого луча — наименьшая ширина по "
  "уровню −3 дБ: по нормали — по E-, H- и диагональному сечениям, при отклонении — в плоскости отклонения.")
_c15 = CONE["fw15_H20"]
T("Этого определения главного лепестка недостаточно, когда фазы подбираются отдельно для каждого направления луча "
  "(разд. VIII-G). Правило «к лучу относится всё, куда можно спуститься от него без подъёма» допускает луч необычной "
  "формы: от главного лепестка в сторону от плоскости отклонения тянется пологая полка уровнем −4…−6 дБ, и луч в "
  "проекции похож на серп (рис. 5, а). В сечении плоскости отклонения такой луч выглядит хорошо — нужная ширина и "
  "низкие лепестки, — но полка нигде не отделена от главного лепестка провалом, и правило засчитывает её в луч. Это "
  "недостаток критерия, а не модели: в примере рис. 5, а (укороченный излучатель, отклонение на 20° в H-плоскости, "
  "фазы подобраны без ограничения вдали от оси луча) на 33 ГГц в направлении θ = 30°, φ = 147° уровень −5,6 дБ по "
  "полноволновому расчёту и −5,5 дБ по сумме ДН (2), то есть модель видит полку так же. Наибольший уровень дальше 35° "
  "от оси луча — до %s дБ (худшее на 33–35 ГГц; %s дБ на 33 ГГц). Критерий только по монотонному спаду для этого луча "
  "даёт по сумме ДН %s дБ, а по полноволновому расчёту — %s дБ: сливается ли полка с лучом, решают малые различия ДН, "
  "поэтому такой критерий неустойчив. Ограничение вдали от оси луча эту неустойчивость устраняет." % (
      ru(max(v_["out_cone"] for v_ in _c15.values()), 1), ru(_c15["33"]["out_cone"], 1),
      ru(J("fw15_check.json")["fw15_H20"]["plan"]["model_worst"], 1), ru(J("fw15_check.json")["fw15_H20"]["strict"], 1)))
T("Поэтому к критерию широкого луча добавлено простое ограничение: всё, что отстоит от оси луча дальше чем на 35°, "
  "должно быть ниже −10 дБ. Луч шириной 24–30° по уровню −3 дБ сам опускается ниже −10 дБ раньше, чем на 35° от оси, "
  "так что правильный луч ограничение не задевает, а любую полку или «хвост» отсекает (рис. 5, б). Кроме того, "
  "требуется, чтобы уровень ДН в заданном направлении был не более чем на 0,5 дБ ниже её максимума: ширина и УБЛ сами "
  "не задают, куда смотрит луч, и без этого условия при подборе фаз максимум может уйти с заданного направления на "
  "склон. На лучи, фазы которых не подбираются (узкий луч и широкий луч с линейным набегом фазы), ограничение не "
  "влияет: полок у них нет.")
FIGURE("fig_v15b_cone.png", width_cm=11.0, caption="ДН широкого луча (укороченный излучатель, отклонение на 20° в H-плоскости, 33 ГГц, "
       "полноволновой расчёт) в проекции u = sin θ cos φ, v = sin θ sin φ: а — центральная семёрка и один элемент второго "
       "кольца, фазы подобраны с ограничением УБЛ по полусфере и в плоскости отклонения; б — центральная семёрка, фазы "
       "подобраны с дополнительным ограничением «всё дальше 35° от оси луча ниже −10 дБ». Штрихпунктирная окружность — "
       "35° от оси луча; крестик — наибольший уровень вне её.")

# ================================================================== V
H1("Сканирование узкого луча")
LAYN = {l: "%s (%d)" % (l, next(r["N"] for r in SUM if r["расстановка"] == l)) for l in LAYS}
T("Узкий луч отклоняется линейным набегом фазы; сектор — наибольший угол, до которого УБЛ не выше −10 дБ и активный "
  "КСВН не более 1,5 на 33, 34 и 35 ГГц; в таблицах — меньший из углов в E- и H-плоскостях (табл. II, III).")
TABLE("Наибольший угол отклонения узкого луча, град, при шаге 7,2 мм (требование — не меньше 20° при УБЛ не выше −10 дБ и КСВН не более 1,5)",
      ["Расстановка (N)", "укороч.", "конусный", "ступ.-кон.", "профил.", "с головкой"],
      [[LAYN[l]] + [str(mn(row(l, 7.2, nm))) for _, nm in RADS] for l in LAYS], [1260, 700, 760, 720, 700, 720])
TABLE("Влияние шага, конусный излучатель (требование к углу — не меньше 20°)",
      ["", "угол", "КНД", "шир."] * 1 + ["угол", "КНД", "шир."] * 2,
      [[LAYN[l]] + sum([[str(mn(row(l, d, "конусный"))), ru(row(l, d, "конусный")["КНД"], 1), ru(bwn(row(l, d, "конусный")), 1)]
                        for d in STEPS], []) for l in LAYS],
      [1000] + [380, 430, 460] * 3, head0=[("Расстановка (N)", 1), ("7,2 мм", 3), ("8 мм", 3), ("9 мм", 3)])
NOTE("Угол — град; КНД — дБи, среднее по 33, 34, 35 ГГц; шир. — ширина луча по нормали, град (−3 дБ, меньшая из E и H, 34 ГГц).")
_dd = [r["сектор_D"] - mn(r) for r in SUM if r["шаг"] == 7.2 and r["излучатель"] in ("конусный", "ступенчато-конусный", "укороченный")
       and not r["расстановка"].startswith("крест")]
T("В диагональной плоскости луч отклоняется дальше, чем в главных: у квадратов с конусным, ступенчато-конусным и "
  "укороченным излучателями при 7,2 мм — на %s°, наибольший угол %d°." % (span(_dd), max(r["сектор_D"] for r in SUM)))
_m = {(d, nm): np.mean([mn(r) for r in SUM if r["шаг"] == d and r["излучатель"] == nm]) for d in STEPS for _, nm in RADS
      if any(r["шаг"] == d and r["излучатель"] == nm for r in SUM)}
_sq = lambda lay, d: [mn(row(lay, d, nm)) for _, nm in RADS[:3]]
_sg = row("6×6 без углов", 7.2, "ступенчато-конусный")
T("Наибольший угол в главных плоскостях (табл. II) — %d° у решётки «%s» (по диагонали %d°, КНД %s дБи); у "
  "ступенчато-конусного излучателя той же решётки %d/%d/%d°; по диагонали сектор достигает %d°. Решающими оказываются "
  "шаг и излучатель. При переходе с 7,2 на 8 и 9 мм средний по расстановкам сектор конусного излучателя (табл. III) уменьшается с "
  "%s° до %s° и %s°. При одном шаге конусный, ступенчато-конусный и укороченный излучатели равноценны по сектору узкого "
  "луча (в среднем %s° при 7,2 мм), а профилированный и с головкой дают меньшие секторы (%s° и %s°): у излучателя с "
  "головкой ДН под 45° в E-плоскости на %s дБ выше, чем у конусного, и не ослабляет дифракционный лепесток, у "
  "длинного профилированного сильнее связь соседних стержней, искажающая ДН излучателя в составе решётки." % (
      mn(best_n), name_pp(best_n["pp"]), best_n["сектор_D"], ru(best_n["КНД"], 1),
      _sg["сектор_E"], _sg["сектор_H"], _sg["сектор_D"], max(r["сектор_D"] for r in SUM),
      ru(_m[(7.2, "конусный")], 0), ru(_m[(8.0, "конусный")], 0), ru(_m[(9.0, "конусный")], 0),
      span([_m[(7.2, nm)] for nm in ("конусный", "ступенчато-конусный", "укороченный")]),
      ru(_m[(7.2, "профилированный")], 0), ru(_m[(7.2, "с головкой")], 0),
      ru(RAD["dome"]["pat"]["34"]["E45"] - RAD["cone"]["pat"]["34"]["E45"], 0)))
T("Квадраты со срезанными углами сканируют дальше полных: при 7,2 мм у 5×5 без углов %s°, у 5×5 — %s°, у 6×6 без углов "
  "%s°, у 6×6 — %s° (конусный, ступенчато-конусный и укороченный излучатели). Кресты с равными амплитудами сканируют "
  "плохо: уже по нормали их УБЛ близок к −10 дБ из-за разреженного раскрыва. У конусного, ступенчато-конусного и "
  "укороченного излучателей малый крест из 20 элементов отклоняет луч на %s°, а крест из 28 — лишь на %s° (7,2 мм): "
  "длинные плечи поднимают боковые лепестки, хотя КНД креста 28 на %s дБ выше. Шаг 9 мм даёт наибольший КНД (до %s дБи "
  "у 6×6) и самый узкий луч (%s°), но сектор не более %s°." % (
      span(_sq("5×5 без углов", 7.2)), span(_sq("5×5", 7.2)), span(_sq("6×6 без углов", 7.2)), span(_sq("6×6", 7.2)),
      span(_sq("крест 20", 7.2)), span(_sq("крест 28", 7.2)),
      ru(np.mean([row("крест 28", 7.2, nm)["КНД"] - row("крест 20", 7.2, nm)["КНД"] for _, nm in RADS]), 1),
      ru(max(r["КНД"] for r in SUM if r["шаг"] == 9.0), 1), ru(bwn(row("6×6", 9.0, "конусный")), 1),
      max(mn(r) for r in SUM if r["шаг"] == 9.0)))

# ================================================================== VI
H1("Расширение луча фазами")
H2("Способы")
T("При равных амплитудах луч расширяется расфокусировкой — фазовым распределением, отклоняющим лучи разных частей "
  "раскрыва в разные стороны [8], [9]. Простейшее — квадратичное:")
EQ("ψ_{n} = β(r_{n}/r_{max})²,", 3)
body.append(P("a3", "где r_{n} — расстояние излучателя от центра, r_{max} — наибольшее из них. Рассмотрены также "
              "полином ψ_{n} = β₂(r_{n}/r_{max})² + β₄(r_{n}/r_{max})⁴, раздельный закон β_{x}(x_{n}/r_{max})² + "
              "β_{y}(y_{n}/r_{max})², сумма β(r_{n}/r_{max})² + γ(x_{n}y_{n}/r²_{max})², конический и пирамидальный "
              "законы — их коэффициенты перебирались по сетке, — а также подбор фаз всех излучателей без условий "
              "симметрии численным подбором, начатым с лучших законов. Подбор фаз выполнялся дважды: только для луча по "
              "нормали — с запасом по критериям (пульсации не более 2 дБ, УБЛ не выше −10,5 дБ) — и сразу на сектор "
              "отклонения (разд. VI-C); из двух результатов берётся лучший. Каждое найденное распределение проверено по "
              "основным критериям разд. IV на 33, 34 и 35 ГГц.", ppr='<w:ind w:firstLine="0"/>'))
H2("Луч по нормали")
_tw = []
for lay in LAYS:
    for d in STEPS:
        rr = [row(lay, d, nm) for _, nm in RADS]
        if not any(rr):
            continue
        _tw.append(["%s" % lay if d == 7.2 else "", st(d)] + [(ru(wide0(r), 1) if wide0(r) > 0 else "—") if r else "—" for r in rr])
TABLE("Ширина луча, расширенного фазами, по нормали, град (шаг — в мм; лучшее допустимое из всех способов; требования разд. IV: УБЛ не выше −10 дБ, провалы и пульсации не более 3 дБ, КСВН не более 1,5)",
      ["Расстановка", "Шаг", "Укор.", "Кон.", "Ст.-кон.", "Проф.", "Гол."],
      _tw, [1060, 400, 680, 680, 680, 680, 680])
_meth = {}
for r in SUM:
    m_ = SB[r["pp"]].get("method")
    if m_:
        _meth[WR.LAB.get(m_, m_)] = _meth.get(WR.LAB.get(m_, m_), 0) + 1
_ndrop = sum(1 for r in SUM if wide0(r) < WR.best(r["pp"])[0] - 1.0)
_nnone = sum(1 for r in SUM if wide0(r) == 0)
T("Наибольшая ширина по нормали (табл. IV) — %s° у решётки «%s» при КНД %s дБи; у квадратов 6×6 с шагом 7,2 мм — "
  "до %s°. Ширина ДН одиночного излучателя — %s° (табл. I): луч решётки расширяется не шире ДН излучателя, а предел "
  "ставит захват дифракционного лепестка частями раскрыва, отклонёнными расфокусировкой; поэтому при шагах 8 и 9 мм "
  "ширина заметно меньше. По основному критерию у %d решёток ширина меньше, чем по упрощённому, часто до ширины узкого "
  "луча — особенно при шагах 8 и 9 мм и у квадратов 6×6; у %d решёток распределения шире узкого луча с УБЛ не выше "
  "−10 дБ нет («—» в табл. IV). Это согласуется с полноволновой проверкой решётки «6×6 без углов, 8 мм, конусный» "
  "(разд. X). Лучшим чаще всего оказывается раздельный закон (%d решёток), затем полином r²+r⁴ (%d), квадратичное "
  "распределение (3) (%d), сумма r² и x²y² (%d), подбор фаз всех излучателей (%d), пирамидальный (%d) и конический "
  "(%d) законы." % (
      ru(wide0(best_w), 1), name_pp(best_w["pp"]), ru(_bwD0, 1),
      ru(max(wide0(row(l, 7.2, nm)) for l in ("6×6 без углов", "6×6") for nm in ("конусный", "ступенчато-конусный")), 1),
      span([RAD[f]["pat"]["34"][k] for f in ("cone", "stepcone") for k in ("wE", "wH")]), _ndrop, _nnone,
      _meth.get("раздельное", 0), _meth.get("полином r²+r⁴", 0), _meth.get("квадратичное", 0), _meth.get("сумма r² и x²y²", 0),
      _meth.get("подбор фаз", 0), _meth.get("пирамидальное", 0), _meth.get("коническое", 0)))
H2("Широкий луч при отклонении")
T("Распределение, подобранное только для нормали, при отклонении луча линейным набегом фазы быстро теряет качество: "
  "из %d таких решений %d не выдерживают критериев уже при отклонении на 2° в E- или H-плоскости и лишь %d — на 10° и "
  "более. Лучшие решения стоят на границе допуска по УБЛ: небольшой сдвиг луча выводит боковой лепесток или "
  "край дифракционного лепестка выше −10 дБ. Поэтому фазы широкого луча подбирались сразу на сектор Θ: критерии "
  "проверялись при всех углах отклонения 0…Θ шагом 2° в трёх плоскостях и на трёх частотах, а ширина бралась "
  "наименьшей по этим углам. При подборе сначала задавался запас — пульсации не более 2,5 дБ и УБЛ не выше −10,5 дБ, "
  "если решения не находилось — 2 дБ и −11 дБ; итог проверялся по основным критериям." % (
      len(_brk), int((_brk == 0).sum()), int((_brk >= 10).sum())))
_sc = J("scan_pp_g21_d7p2_K.json")
_nH = _sc["narrow"]["H"]
_n30w = next(x["worst"] for x in _nH["rows"] if x["th0"] == 30)
from scan_study import wide_metrics  # noqa: E402
from synth import steer as _steer  # noqa: E402
_c0 = [(v["W"], v["ph"]) for v in J("wscan_%s.json" % best_w["pp"])["0"].values() if v and v["ok"]]
for fn_ in sorted(os.listdir(IT)):
    if fn_.startswith("wphase_%s_" % best_w["pp"]):
        d_ = json.load(open(os.path.join(IT, fn_), encoding="utf-8"))
        _c0 += [(v["W"], v["ph"]) for v in (d_["fam"].values() if "fam" in d_ else [d_["best"]]) if v["ok"]]
_ph6 = max(_c0, key=lambda t: t[0])[1]
_wms = [wide_metrics(_pat(_A, _steer(_A.pos, np.exp(1j * np.radians(_ph6)), 10.0, 0.0), f_), 10.0, 0.0, 0)
        for f_ in ("33", "34", "35")]
_wm = (0, max(m_[1] for m_ in _wms))
_w10 = J("wscan_pp_g21_d7p2_K.json")["10"]
_w10b = max((v for v in _w10.values() if v and v["ok"]), key=lambda v: v["W"])
body.append(P("a3", "Рис. 6 показывает, что происходит с лучами решётки «5×5 без углов, 7,2 мм, конусный» при отклонении в "
  "H-плоскости. Узкий луч сохраняет форму до %d°; при 30° с противоположной стороны поднимается дифракционный лепесток "
  "(худший УБЛ %s дБ). Самый широкий луч по нормали (%s°) уже при отклонении на 10° раздваивается: внутри луча "
  "появляется провал, а боковой горб поднимается до %s дБ (худший на 33–35 ГГц) — поэтому распределения, подобранные только для нормали, "
  "для сканирования непригодны. Луч, подобранный на сектор 10°, уже — %s°, но сохраняет форму до 10°." % (
      _nH["sector"], ru(_n30w, 1), ru(_bw[0], 0), ru(_wm[1], 1), ru(_w10b["W"], 0)), ppr="<w:keepNext/>"))
FIGURE_WIDE("fig_scan_cuts_v15g.png", "Сечения ДН решётки «5×5 без углов, 7,2 мм, конусный» в H-плоскости на 34 ГГц при "
            "отклонении луча на θ₀ = 0, 10 и 30° (пунктир по вертикали — направление θ₀): узкий луч — тонкий штрих, самый "
            "широкий луч по нормали — штрих-пунктир, широкий луч, подобранный на сектор 10°, — толстая линия; в легенде — "
            "ширина каждого луча по уровню −3 дБ на 34 ГГц в этом сечении (в тексте и табл. IV — наименьшая по 33–35 ГГц и "
            "сечениям, поэтому 38° против 39° в легенде); горизонтали — уровни −3 и −10 дБ.")
_scw0 = {k.split("|")[1] + "|" + k.split("|")[2]: v for k, v in SC.items() if k.startswith("wscan|")}
_thr = widescan(_bs[7], "10")[0]
_ts = []
_fwbad = {(v["plan"]["pp"], 0 if v["plan"]["kind"] == "wide0" else int(v["plan"]["Theta"])) for v in list(fw_w0.values()) + fw_ws
          if v["sll"] > -9.95}
for r in [r for r in _bs if widescan(r, "10")[0] >= _thr - 0.05]:
    def _cellv(r, T):
        w_ = widescan(r, T)[0]
        if w_ <= 0:
            return "—"
        src = [T2 for T2 in ("10", "20", "30") if int(T2) >= int(T) and (r["pp"] + "|" + T2) in _scw0
               and abs(_scw0[r["pp"] + "|" + T2]["W"] - w_) < 0.05]
        bad = src and all(_scw0[r["pp"] + "|" + T2]["sll_strict"] > -9.95 for T2 in src)
        return ru(w_, 1) + ("*" if bad else "")
    _dg = lambda T_: "^{†}" if (r["pp"], T_) in _fwbad else ""
    _ts.append([name_tab(r["pp"]), (ru(wide0(r), 1) + _dg(0)) if wide0(r) > 0 else "—"] +
               [(_cellv(r, T) + _dg(int(T))) if _cellv(r, T) != "—" else "—" for T in ("10", "20", "30")] + [ru(bwn(r), 1)])
TABLE("Широкий луч одними фазами в секторе 0…Θ, град (требования разд. IV; цель — не уже 24° в секторе ±20°)",
      ["Решётка", "Θ = 0", "Θ = 10°", "Θ = 20°", "Θ = 30°", "Узкий"], _ts, [1950, 580, 580, 580, 580, 580])
NOTE("Показаны решётки с наибольшей шириной при Θ = 10° и равные им. Θ = 0 — ширина по нормали (табл. IV); при Θ ≥ 10° — "
     "наибольшая ширина среди решений, подобранных на сектор не меньше Θ; «Узкий» — ширина узкого луча по нормали. "
     "Звёздочка — решение не проходит проверку по основному критерию разд. IV (худший УБЛ выше −10 дБ) и приведено только "
     "для сравнения. Знак † — ширина подтверждена полноволновым расчётом, но УБЛ в нём %s дБ, на грани требования (разд. X). "
     "При Θ = 20° у малого креста более полный подбор разд. VII даёт 15–16° (табл. VII)." % (
         "%s…%s" % (ru(max(_wsll), 1), ru(min(_wsll), 1)) if ru(max(_wsll), 1) != ru(min(_wsll), 1) else ru(_wsll[0], 1)))
_scw = {k.split("|")[1] + "|" + k.split("|")[2]: v for k, v in SC.items() if k.startswith("wscan|")}
_scok = [v for v in _scw.values() if v["sll_strict"] <= -9.95]
T("Распределения табл. V подбирались по упрощённому критерию (разд. IV). Проверка по основному критерию (худший УБЛ на 33–35 ГГц при всех "
  "углах 0…Θ через 2° в трёх плоскостях) подтверждает %d из %d из них; у остальных строгий худший УБЛ составляет от %s "
  "до %s дБ (в табл. V отмечены звёздочкой)." % (
      len(_scok), len(_scw), ru(min(v["sll_strict"] for v in _scw.values() if v["sll_strict"] > -9.95), 1),
      ru(max(v["sll_strict"] for v in _scw.values() if v["sll_strict"] > -9.95), 1)))
T("Сектор отклонения резко сужает широкий луч (табл. V). При Θ = 10° лучшая ширина — %s° (%s), при Θ = 20° — "
  "%s°, а при Θ = 30° критерии выполняются лишь у %d решёток с шириной %s° — почти как у их узкого луча по нормали "
  "(%s°). Лучше сохраняют ширину при отклонении малые раскрывы: у креста из 20 элементов ширина по нормали меньше, чем у "
  "квадратов, но при отклонении до 10° она наибольшая. При Θ = 20° табл. V даёт результаты общего перебора для всех "
  "решёток; для крестов отдельный, более полный подбор разд. VII даёт 15–16°. Таким образом, в квадратной сетке "
  "одними фазами широкий луч практичен по нормали и при отклонении до 10° (ширина %s°); для широкого луча в секторе "
  "±20° нужна другая компоновка (разд. VIII)." % (
      ru(_w10max, 1), name_pp(_bs[0]["pp"]), ru(max(widescan(r, "20")[0] for r in SUM), 1), len(_n30),
      span([widescan(r, "30")[0] for r in _n30], 1), span([bwn(r) for r in _n30], 1), ru(_w10max, 0)))

# ================================================================== VII
H1("Широкий луч заданной ширины при сканировании до ±20°")
_xs = [pp for pp in _XP if "_p20_" in pp]
_xl = [pp for pp in _XP if "_p28_" in pp]
WF = {}
for f_ in glob.glob(os.path.join(IT, "wfixs_pp_*_20_*.json")):
    d_ = json.load(open(f_, encoding="utf-8"))
    for k_, v_ in d_.items():
        if k_ != "pp":
            WF[(d_["pp"], int(round(v_["W0"])))] = v_
_WFP = ["pp_p20_d7p2_U", "pp_p20_d7p2_K", "pp_g21_d7p2_K", "pp_p28_d7p2_K"]
_W0S = (16, 20, 25)
_wf = lambda pp, w0: WF[(pp, w0)]
H2("Постановка")
T("Для обзора нужен широкий луч, который остаётся широким при любом отклонении. Поэтому здесь ширина луча задана, а "
  "уровень боковых лепестков — результат: требуется, чтобы ширина по уровню −3 дБ была не меньше W₀ = 16, 20 или 25° "
  "при любом отклонении 0…20° в E-, H- и диагональной плоскостях на 33, 34 и 35 ГГц, в направлении луча не было "
  "провала, пульсации внутри луча не превышали 3 дБ, а активный КСВН — 1,5; при этих условиях подбором фаз всех "
  "излучателей добивались наименьшего худшего УБЛ по строгому критерию разд. IV во всей передней полусфере при всех "
  "углах 0…20° через 2°. Расчёт выполнен для малого креста с укороченным и конусным излучателями, квадрата 5×5 без "
  "углов и большого креста при шаге 7,2 мм (табл. VI). Все результаты этого раздела получены по основному критерию разд. IV.")
H2("Почему растёт УБЛ")
_edge = []
for w0 in _W0S:
    for f_ in (33.0, 34.0, 35.0):
        s_ = np.sin(np.radians(20 + w0 / 2)) - 299.792458 / f_ / 7.2
        _edge.append(float(np.degrees(np.arcsin(s_))) if abs(s_) <= 1 else -90.0)
T("У решётки с шагом 7,2 мм (%s длины волны на 34 ГГц) есть копия главного луча — дифракционный лепесток, сдвинутая "
  "по sin θ на λ/d. Когда широкий луч отклонён на 20°, его копия так же широка и своим ближним краем заходит в "
  "область θ от %s до %s° (для W₀ = %d…%d° на 33–35 ГГц). Под этими углами ДН излучателя уже не ослабляет копию до "
  "−10 дБ (рис. 3), а фазы излучателей на неё не влияют: копия повторяет главный луч при любом фазовом распределении. "
  "Поэтому чем шире луч, тем выше лепесток, а чем больше раскрыв, тем уже исходный луч и тем сильнее его приходится "
  "расширять; следует ожидать, что лучшим окажется малый раскрыв." % (
      ru(7.2 / LAM34, 2), ru(min(_edge), 0), ru(max(_edge), 0), _W0S[0], _W0S[-1]))
_tw0 = []
for pp in _WFP:
    r_ = next(r for r in SUM if r["pp"] == pp)
    _tw0.append([name_tab(pp), ru(bwn(r_), 1)] + [ru(_wf(pp, w0)["sll_strict"], 1) if _wf(pp, w0)["ok"] else
                                                  "не дост. (%s°; %s)" % (ru(_wf(pp, w0)["Wmin"], 0), ru(_wf(pp, w0)["sll_strict"], 1))
                                                  for w0 in _W0S])
TABLE("Луч заданной ширины в секторе ±20°: худший УБЛ, дБ, по основному критерию (требование — не выше −10 дБ)",
      ["Решётка", "Узкий луч, град", "W₀ = 16°", "W₀ = 20°", "W₀ = 25°"], _tw0, [2400, 1100, 1450, 1300, 1300])
NOTE("«Узкий луч» — ширина узкого луча по нормали; «не дост.» — заданная ширина не достигнута, в скобках — наибольшая "
     "из достигнутых во всём секторе и худший УБЛ при ней.")
_U, _K = "pp_p20_d7p2_U", "pp_p20_d7p2_K"
T("Одними фазами широкого сканирующего луча в этой решётке не получается. При УБЛ около −10 дБ во всём секторе ±20° "
  "держится лишь 15–16° — разброс повторных подборов ±1° (малый крест с укороченным излучателем; здесь %s° при "
  "худшем УБЛ %s дБ, в разд. VII-C — 16°) при ширине узкого луча %s°. Луч 20° стоит УБЛ %s дБ с укороченным и %s дБ с конусным излучателем, луч 25° — %s и %s дБ. У "
  "квадрата 5×5 без углов луч 16° (фактически %s°) даёт %s дБ, 20° — %s дБ, а 25° не достигается; у большого креста "
  "УБЛ при 16° и 20° — %s и %s дБ. Чем больше раскрыв, тем уже его узкий луч и тем сильнее его приходится "
  "расширять." % (
      ru(_wf(_U, 16)["Wmin"], 0), ru(_wf(_U, 16)["sll_strict"], 1), ru(bwn(next(r for r in SUM if r["pp"] == _U)), 0),
      ru(_wf(_U, 20)["sll_strict"], 1), ru(_wf(_K, 20)["sll_strict"], 1), ru(_wf(_U, 25)["sll_strict"], 1),
      ru(_wf(_K, 25)["sll_strict"], 1), ru(_wf("pp_g21_d7p2_K", 16)["Wmin"], 0), ru(_wf("pp_g21_d7p2_K", 16)["sll_strict"], 1),
      ru(_wf("pp_g21_d7p2_K", 20)["sll_strict"], 1), ru(_wf("pp_p28_d7p2_K", 16)["sll_strict"], 1),
      ru(_wf("pp_p28_d7p2_K", 20)["sll_strict"], 1)))
_FW = json.load(open(os.path.join(BASE, "paper", "fig_wfix_cuts.json"), encoding="utf-8"))
T("Сечения ДН луча 20° малого креста с укороченным излучателем показаны на рис. 7: при отклонении рядом с лучом "
  "поднимаются боковые лепестки до %s дБ — это и есть цена заданной ширины. В отдельных сечениях на 34 ГГц луч шире "
  "заданного (%s° в H-плоскости, %s° по диагонали); 20° — наименьшая ширина по всем плоскостям, частотам и углам." % (
      ru(_FW["sll"], 1), span(list(_FW["widths"]["H-плоскость"]["широкий"].values()), 0),
      span(list(_FW["widths"]["диагональ"]["широкий"].values()), 0)))
FIGURE("fig_wfix_cuts_v15g.png", width_cm=10.0, caption="Сечения ДН малого креста (7,2 мм, укороченный излучатель) с фазами, подобранными на "
            "ширину не меньше 20° во всём секторе ±20° (строгий критерий), на 34 ГГц: верхний ряд — H-плоскость, нижний — "
            "диагональная, θ₀ = 0, 10 и 20° (пунктир по вертикали — направление θ₀). Узкий луч — тонкий штрих, "
            "широкий — толстая линия; в легенде — ширина по уровню −3 дБ; горизонтали — −3 дБ и достигнутый худший УБЛ.")
H2("Наибольшая ширина при УБЛ не выше −10 дБ")
T("В обратной постановке — наибольшая ширина при УБЛ не выше −10 дБ — фазы всех излучателей "
  "подбирались на сектор ±20° для %d крестов (малый и большой, шаги 7,2 и 8 мм; табл. VII); подбор начинался с "
  "симметричного решения и решений табл. V–VI, итог проверен через 2° на трёх частотах. Лучший — «%s»: %s°, в %s раза "
  "шире узкого луча (%s°); у большого креста — не более %s°. Узкий луч креста в этом секторе уже даёт УБЛ от %s до "
  "%s дБ, так что фазы расходуются в основном на подавление лепестков." % (
      len(_XP), name_pp(_xbest), ru(_xw(_xbest), 0), ru(_xw(_xbest) / bwn(_xbr), 1), ru(bwn(_xbr), 1),
      ru(max(_xw(pp) for pp in _xl), 0), ru(max(worst20(pp) for pp in _XP), 0), ru(min(worst20(pp) for pp in _XP), 0)))
_tx = []
for pp in sorted(_XP, key=lambda q: (q.split("_")[1], q.split("_")[2] != "d7p2", -_xw(q))):
    r_ = next(r for r in SUM if r["pp"] == pp)
    _tx.append([name_tab(pp), ru(_xw(pp), 1) if _xw(pp) > 0 else "—", ru(bwn(r_), 1), ru(worst20(pp), 1)])
TABLE("Кресты, одни фазы, сектор ±20°: наибольшая ширина широкого луча при УБЛ не выше −10 дБ (цель — не уже 24°)",
      ["Решётка", "Широкий", "Узкий", "УБЛ узкого"], _tx, [2350, 840, 840, 830])
NOTE("«Широкий» — наибольшая ширина широкого луча в секторе ±20°, град; «Узкий» — ширина узкого луча по нормали, град; "
     "«УБЛ узкого» — худший УБЛ узкого луча при отклонении 0…20°, дБ.")
_xr = lambda pre, pp, T_="20": json.load(open(os.path.join(IT, "%s_%s.json" % (pre, pp)), encoding="utf-8"))[T_]["phase"]
T("Ослабление критерия расширяет луч мало: при УБЛ не выше −9 дБ малый крест даёт не хуже %s° с укороченным и %s° с "
  "конусным излучателем, при −8 дБ подбор нашёл %s° и %s° (меньшее значение при менее жёстком пороге — разброс "
  "численного подбора: решение для −9 дБ годится и для −8 дБ). С запасом по УБЛ (−10,6 дБ) допустимого решения нет; на сектор ±10° с тем же "
  "запасом подбор дал %s°, но итоговую проверку через 2° это решение не прошло." % (
      ru(_xr("xphases9", _U)["W"], 0), ru(_xr("xphases9", _K)["W"], 0), ru(_xr("xphases8", _U)["W"], 0),
      ru(_xr("xphases8", _K)["W"], 0), ru(_xr("xphasem106t10", _U, "10")["W"], 0)))
_CJ = json.load(open(os.path.join(BASE, "paper", "fig_cross_cuts.json"), encoding="utf-8"))
_f4 = lambda pl, t: next(v for v in FW4 if v["plan"]["plane"] == pl and v["plan"]["th0"] == t)
T("По строгому критерию это решение тоже проходит: худший УБЛ %s дБ. В диагональной плоскости ширина широкого луча "
  "этого креста — %s°. "
  "Полноволновой расчёт подтверждает ширину: %s° по нормали, %s/%s° при отклонении на 10° (E/H), %s/%s/%s° при 20° "
  "(E/H/диагональ), активный КСВН — %s; УБЛ не выше −10 дБ везде, кроме края сектора: по полноволновому расчёту "
  "%s…%s дБ при 20° (H-плоскость и диагональ). Итог для креста: 15–16° (разброс повторных подборов ±1°), на "
  "краю сектора −9,4…−9,7 дБ — требование −10 дБ выполняется с недостатком." % (
      ru(SC["xphase|pp_p20_d7p2_U|20"]["sll_strict"], 1), span([v["W"] for v in _CJ["D"].values()], 0),
      ru(_fw4_0["W"], 1), ru(_f4("E", 10)["W"], 0), ru(_f4("H", 10)["W"], 0), ru(_f4("E", 20)["W"], 0),
      ru(_f4("H", 20)["W"], 0), ru(_f4("D", 20)["W"], 0), span([v["vswr"] for v in FW4], 2),
      ru(max(_f4("H", 20)["sll"], _f4("D", 20)["sll"]), 1), ru(min(_f4("H", 20)["sll"], _f4("D", 20)["sll"]), 1)))
H2("Как это делают в других работах")
T("Расширение луча одними фазами — штатный режим радиолокаторов с активными решётками, где усилители работают в "
  "насыщении и амплитуды не регулируются [8]–[11]. Однако в известных работах шаг около 0,5λ и решётки из сотен "
  "элементов: дифракционного лепестка в видимой области нет, и луч надёжно расширяют примерно вдвое. При шаге 0,82λ и "
  "20 элементах ту же задачу ограничивает копия луча, поэтому возможны другие пути: меньший шаг (здесь он ограничен "
  "трубкой ⌀7 мм), меньше элементов или несколько узких лучей вместо одного широкого.")

# ================================================================== VIII (новый)
H1("Компоновки для сканирования узким и широким лучом одними фазами")
HX = {k_: J("scan_pp_%s.json" % k_) for k_ in ("hex19_d7p2_K", "hex19_d7p2_G", "hex19_d7p2_U", "hex19_d7p2_P28", "hex37_d7p2_K",
                                                "hex37_d7p2_G", "hex37_d7p2_U")}
hxs = lambda k_: {p: HX[k_]["narrow"][p]["sector"] for p in "EHD"}
hxd = lambda k_: float(np.mean([HX[k_]["narrow"]["E"]["rows"][0]["D"][f] for f in ("33", "34", "35")]))
S7 = JP("sub7_2deg_v15.json")
FW6 = J("fw6_check.json")
FW6S = J("fw6_strict.json")
H2("Почему мешает квадратная сетка")
_th_sq = float(np.degrees(np.arcsin(299.792458 / 35 / 7.2 - 1)))
_th_hx = float(np.degrees(np.arcsin(2 / np.sqrt(3) * 299.792458 / 35 / 7.2 - 1)))
T("При шаге 0,82λ у квадратной сетки копия луча (дифракционный лепесток) отстоит от него по u = sin θ cos φ на λ/d и "
  "входит в видимую область уже при отклонении на %s° (35 ГГц). В треугольной (гексагональной) сетке с тем же "
  "расстоянием до соседа ближайшие копии отстоят на 2λ/(√3·d), т. е. дальше, и сектор узкого луча без копии в видимой "
  "области получается примерно вдвое больше [12], [13]. Другие пути — апериодические расстановки [14] и излучатели "
  "с плоской вершиной и крутым спадом ДН, гасящие копию [15]. В нашей сетке ряды идут вдоль оси x (H-плоскость) через "
  "6,3 мм. При сканировании в E-плоскости (поперёк рядов) ближайшие копии лежат в самой плоскости сканирования, и "
  "порог их входа в видимую область на 35 ГГц — %s°; в H-плоскости ближайшие копии лежат под ±30° к ней, и порог — "
  "%s°. Этим объясняется больший сектор узкого луча в H-плоскости, чем в E." % (
      ru(_th_sq, 0), ru(_glE, 0), ru(_glH, 0)))
H2("Треугольная сетка в нашей конструкции")
_g70 = gl_threshold(90.0, a1=(7.0, 0.0), a2=(3.5, 6.3 * 7.0 / 7.2)), gl_threshold(0.0, a1=(7.0, 0.0), a2=(3.5, 6.3 * 7.0 / 7.2))
T("Шаг вдоль ряда — 7,2 мм, ряды через 6,3 мм, расстояние до соседа в соседнем ряду 7,26 мм, так что трубки ⌀7 мм "
  "помещаются. Этот шаг близок к наименьшему: трубки имеют наружный диаметр 7 мм, а при шаге меньше 7,09 мм (ряды через 0,875 шага) "
  "прямоугольные порты волноводов соседних рядов в плоскости возбуждения модели перекрываются; шаг 7,0 мм (трубки "
  "вплотную) рассчитан отдельно приёмом, описанным в разд. VIII-J. Рассмотрены раскрывы из 19 и 37 элементов (рис. 8). Для треугольных сеток тракт смоделирован сплошной "
  "металлической плитой с отверстиями ⌀6,2 мм вместо трубок под пластиной: иначе порты CST в треугольной сетке "
  "получают неоднозначную поляризацию моды; внутри волноводов поля те же. Замена модели на результат не влияет: "
  "квадрат 5×5 без углов с конусным излучателем при 7,2 мм, рассчитанный в CST с трубками и со сплошной плитой, даёт "
  "КНД 22,75 и 22,74 дБи, сектор узкого луча 26/26/38° в обоих случаях и активный КСВН 1,14 и 1,16, так что сравнение "
  "треугольных сеток с квадратными корректно.")
FIGURE("f_hex.png", "Треугольные сетки из 19 и 37 элементов (шаг 7,2 мм, ряды через 6,3 мм): узкий луч формируют все "
       "элементы, широкий — центральная семёрка (заштрихована), остальные каналы выключены.")
H2("Узкий луч")
_hrows = [("hex19_d7p2_K", "сетка 19, конусный"), ("hex19_d7p2_G", "сетка 19, ступ.-кон."), ("hex19_d7p2_U", "сетка 19, укороч."),
          ("hex19_d7p2_P28", "сетка 19, профил."), ("hex37_d7p2_K", "сетка 37, конусный"), ("hex37_d7p2_G", "сетка 37, ступ.-кон."),
          ("hex37_d7p2_U", "сетка 37, укороч.")]
_sq = row("6×6 без углов", 7.2, "конусный")
_cr = row("крест 20", 7.2, "конусный")
TABLE("Треугольная сетка, узкий луч при шаге 7,2 мм: наибольший угол отклонения, град (требование — не меньше 20° при "
      "УБЛ не выше −10 дБ и активном КСВН не более 1,5)",
      ["Решётка", "N", "E", "H", "Диаг.", "КНД, дБи"],
      [[nm, str(HX[k_]["N"]), str(hxs(k_)["E"]), str(hxs(k_)["H"]), str(hxs(k_)["D"]), ru(hxd(k_), 1)] for k_, nm in _hrows] +
      [["6×6 без углов, конусный", "32", str(_sq["сектор_E"]), str(_sq["сектор_H"]), str(_sq["сектор_D"]), ru(_sq["КНД"], 1)],
       ["крест 20, конусный", "20", str(_cr["сектор_E"]), str(_cr["сектор_H"]), str(_cr["сектор_D"]), ru(_cr["КНД"], 1)]],
      [3000, 700, 900, 900, 900, 1200])
T("Треугольная сетка заметно расширяет сектор узкого луча (табл. VIII): у сетки 19 — %s/%s/%s° (E/H/диагональ) при КНД "
  "%s дБи, у сетки 37 — %s/%s/%s° при КНД %s дБи, тогда как у квадрата 6×6 без углов — %d/%d/%d°, у креста — %d°. "
  "Длинный профилированный излучатель сектор сужает (%s/%s/%s°): его ДН в составе решётки шире из-за связи стержней." % (
      span([hxs(k_)["E"] for k_ in ("hex19_d7p2_K", "hex19_d7p2_G")]), span([hxs(k_)["H"] for k_ in ("hex19_d7p2_K", "hex19_d7p2_G")]),
      span([hxs(k_)["D"] for k_ in ("hex19_d7p2_K", "hex19_d7p2_G")]), span([hxd(k_) for k_ in ("hex19_d7p2_K", "hex19_d7p2_G")], 1),
      hxs("hex37_d7p2_G")["E"], hxs("hex37_d7p2_G")["H"], hxs("hex37_d7p2_G")["D"],
      span([hxd(k_) for k_ in ("hex37_d7p2_K", "hex37_d7p2_G")], 1),
      _sq["сектор_E"], _sq["сектор_H"], _sq["сектор_D"], mn(_cr),
      hxs("hex19_d7p2_P28")["E"], hxs("hex19_d7p2_P28")["H"], hxs("hex19_d7p2_P28")["D"]))
H2("Выбор излучателя")
_RV = [("G", "ступенчато-конусный"), ("K", "конусный"), ("U", "укороченный, конус 16 мм"), ("U10", "укороченный, конус 10 мм"),
       ("U5", "укороченный, конус 5 мм"), ("D", "с головкой"), ("GD", "гибрид^{1}")]


def _hgt(k_):                          # высота излучателя над пластиной, мм (specs/pp_hex37_d7p2_*.json, поле elem)
    sp_ = json.load(open(os.path.join(BASE, "specs", "pp_hex37_d7p2_%s.json" % k_), encoding="utf-8"))["elem"]["diel"]
    return max(max(q[-1], q[-2]) for q in sp_)


def _vs_sec(k_):                       # наибольший активный КСВН в пределах сектора
    n_ = J("scan_pp_hex37_d7p2_%s.json" % k_)["narrow"]
    return max(r_["vswr"] for p in "EHD" for r_ in n_[p]["rows"] if r_["th0"] <= RV[k_]["sector"][p])


_wo20 = lambda P, f: max(P[k_][f] for k_ in _K20 if k_ in P)
_k20 = max(r_[2] for pl in "EHD" for r_ in S7["pp_hex37_d7p2_K"][pl] if r_[0] == 20)
_trv = []
for k_, nm in _RV:
    h_ = "%s/%s" % (ru(_hgt("D"), 1), ru(_hgt("G"), 1)) if k_ == "GD" else ru(_hgt(k_), 1)
    P_ = {"G": P4G, "U": P4U, "U10": P4U10}.get(k_)
    if P_:
        w_ = "%s → %s" % (ru(_wo20(P_, "sll0"), 1), ru(_wo20(P_, "sll"), 1)) + ("^{3}" if k_ == "U10" else "")
    elif k_ == "K":
        w_ = "%s → —" % ru(_k20, 1)
    else:
        w_ = "—"
    _trv.append([nm, h_, ru(RV[k_]["D0"], 1), "%d/%d/%d" % tuple(RV[k_]["sector"][p] for p in "EHD") + ("^{2}" if k_ == "D" else ""),
                 ru(_vs_sec(k_), 2), w_])
T("Излучатель влияет на оба режима по-разному. Сектор узкого луча задаёт дифракционный лепесток, ослабленный ДН "
  "излучателя в составе решётки (разд. II-B): чем уже эта ДН, тем дальше можно отклонить луч, поэтому короткий "
  "излучатель с широкой ДН сектор сужает. Широкий луч семёрки дифракционного лепестка почти не видит — копии малой "
  "группы в треугольной сетке далеко, — и его боковые лепестки определяются рассеянием на соседних, выключенных "
  "стержнях: они остаются на месте и искажают ДН включённых. Поэтому для сетки 37 сравнены излучатели разной высоты: "
  "ступенчато-конусный, конусный, укороченный с наружным конусом 16 мм (рис. 2, а) и он же с конусом, срезанным до 10 "
  "и 5 мм, излучатель с головкой (рис. 2, д) и гибрид, где центральная семёрка из излучателей с головкой окружена 30 "
  "ступенчато-конусными (табл. IX, рис. 9). Все решётки рассчитаны так же, покомпонентно, с ДН излучателей в составе "
  "решётки.")
TABLE("Излучатели в треугольной сетке 37 (шаг 7,2 мм): высота над пластиной, КНД узкого луча по нормали (среднее 33–35 ГГц), "
      "сектор узкого луча (E/H/диагональ; требование — не меньше 20°), активный КСВН в секторе (требование — не более 1,5); "
      "широкий луч семёрки при 20°: худший УБЛ по трём плоскостям, дБ (требование — не выше −10 дБ), при линейном набеге "
      "фазы → со своей таблицей фаз",
      ["Излучатель", "Высота, мм", "КНД, дБи", "Сектор, град", "КСВН", "Семёрка, 20°"], _trv, [2300, 900, 800, 1100, 700, 1500])
NOTE("^{1} 7 излучателей с головкой в центре и 30 ступенчато-конусных, высота указана для тех и других; ^{2} только по УБЛ: "
     "активный КСВН выше 1,5 уже по нормали; ^{3} только E- и H-плоскости. Сектор — по УБЛ не выше −10 дБ и активному КСВН "
     "не более 1,5; «—» — не рассчитывалось. Расчёт по сумме ДН излучателей в составе решётки.")
FIGURE("fig_v15b_rads.png", width_cm=13.5, caption="Излучатели в треугольной сетке 37: сектор узкого луча по плоскостям (слева) и КНД узкого луча "
       "по нормали (справа); штриховая вертикаль — требуемые ±20°. * — сектор только по УБЛ (активный КСВН выше 1,5).")
T("Укороченный излучатель по узкому лучу почти равен ступенчато-конусному: сектор %d/%d/%d° против %d/%d/%d° при "
  "требовании ±20°, КНД %s и %s дБи, активный КСВН не более %s против %s. Сектор здесь — заданный угол отклонения; "
  "максимум ДН на его границе из-за спада ДН излучателя смещён к нормали: у укороченного излучателя он лежит на %s° в "
  "E-плоскости, %s° в H-плоскости и %s° по диагонали (33–35 ГГц). По широкому лучу укороченный излучатель заметно "
  "лучше: у семёрки с линейным набегом фазы худший УБЛ при 20° — %s дБ, т. е. в основных плоскостях требование −10 дБ выполняется уже без "
  "таблиц фаз (у ступенчато-конусного %s дБ, у конусного %s дБ), а со своей таблицей фаз — %s дБ против %s дБ (сумма "
  "ДН (2), с ограничением вне 35°). Укороченный стержень заметно ниже ступенчато-конусного (%s и %s мм) и меньше "
  "рассеивает на соседей. Поэтому основным выбран укороченный излучатель с конусом 16 мм." % (
      _rv("U", "E"), _rv("U", "H"), _rv("U", "D"), _rv("G", "E"), _rv("G", "H"), _rv("G", "D"),
      ru(RV["U"]["D0"], 1), ru(RV["G"]["D0"], 1), ru(_vs_sec("U"), 2), ru(_vs_sec("G"), 2), _pkU("E"), _pkU("H"), _pkU("D"),
      ru(_wo20(P4U, "sll0"), 1), ru(_wo20(P4G, "sll0"), 1), ru(_k20, 1), ru(_wo20(P4U, "sll"), 1), ru(_wo20(P4G, "sll"), 1),
      ru(_hgt("U"), 0), ru(_hgt("G"), 0)))
T("Дальнейшее укорачивание не помогает. Срезание наружного конуса с 16 до 10 и 5 мм сужает сектор узкого луча до "
  "%d/%d/%d° и %d/%d/%d° (при 5 мм активный КСВН в E-плоскости превышает 1,5 уже после %d°), а широкий луч не "
  "улучшает: с конусом 10 мм при 20° со своей таблицей фаз получено %s дБ в E- и %s дБ в H-плоскости против %s и %s дБ "
  "у конуса 16 мм. Излучатель с головкой даёт в сетке 37 сектор лишь %d/%d/%d° даже без учёта КСВН, а его активный "
  "КСВН по нормали %s — выше допуска. Гибрид не работает: короткие головки в окружении длинных стержней затенены, и "
  "широкий луч семёрки излучателей с головкой имеет КНД около 11 дБи и УБЛ около −5,7 дБ, а узкий луч всего "
  "раскрыва — сектор %d/%d/%d° при КНД %s дБи." % (
      *[_rv("U10", p) for p in "EHD"], *[_rv("U5", p) for p in "EHD"], _rv("U5", "E"),
      ru(P4U10["E20"]["sll"], 1), ru(P4U10["H20"]["sll"], 1), ru(P4U["E20"]["sll"], 1), ru(P4U["H20"]["sll"], 1),
      *[RV["D"]["sector"][p] for p in "EHD"], ru(J("scan_pp_hex37_d7p2_D.json")["narrow"]["E"]["rows"][0]["vswr"], 2),
      *[_rv("GD", p) for p in "EHD"], ru(RV["GD"]["D0"], 1)))
T("Своя таблица фаз на всю решётку сектор узкого луча, по-видимому, не расширяет. При отклонении на 34° — за "
  "границей сектора только в E-плоскости (в H-плоскости и по диагонали 34° ещё внутри сектора) — подбор фаз всех 37 "
  "элементов с теми же ограничениями не превзошёл линейную фазу: в E-плоскости %s дБ против %s дБ (в H-плоскости и по "
  "диагонали %s и %s дБ). Причина — положение дифракционного лепестка: в E-плоскости ближайшая копия луча входит в "
  "видимую область уже при отклонении на %s° (35 ГГц, разд. VIII-A), а при 34° подходит ближе к главному лепестку; "
  "копия смещается вместе с лучом при любом фазовом распределении, и её уровень задан ДН излучателя в составе "
  "решётки." % (
      ru(C37["E34"]["sll"], 1), ru(C37["E34"]["sll0"], 1), ru(C37["H34"]["sll"], 1), ru(C37["D34"]["sll"], 1), ru(_glE, 0)))
H2("Широкий луч")
WL = {}
for f_ in glob.glob(os.path.join(IT, "wfixl_pp_*_20_*.json")):
    d_ = json.load(open(f_, encoding="utf-8"))
    pp_ = os.path.basename(f_)[6:].rsplit("_20_", 1)[0]
    for k_, v_ in d_.items():
        if isinstance(v_, dict) and "W0" in v_:
            WL[(pp_, int(round(v_["W0"])))] = v_
_wlp = [("pp_hex19_d7p2_K", "сетка 19, конусный"), ("pp_hex19_d7p2_G", "сетка 19, ступ.-кон."), ("pp_hex19_d7p2_U", "сетка 19, укороч."),
        ("pp_hex19_d7p2_P28", "сетка 19, профил."), ("pp_hex37_d7p2_K", "сетка 37, конусный"), ("pp_hex37_d7p2_G", "сетка 37, ступ.-кон."), ("pp_g32_d7p2_K", "6×6 без углов, конусный"), ("pp_p20_d7p2_U", "крест 20, укороч.")]
_wlc = lambda pp_, w0: (ru(WL[(pp_, w0)]["sll_strict"], 1) if WL[(pp_, w0)]["ok"] else
                       ("не дост. (%s°)" % ru(WL[(pp_, w0)]["Wmin"], 0) if WL[(pp_, w0)]["Wmin"] < w0 - 0.5 else
                        "не вып. (%s)" % ru(WL[(pp_, w0)]["sll_strict"], 1))) \
    if (pp_, w0) in WL else "—"
_w20 = [WL[(p_, 20)]["sll_strict"] for p_, _ in _wlp if (p_, 20) in WL and WL[(p_, 20)]["ok"]]
T("Подбор фаз всех элементов раскрыва на заданную ширину во всём секторе ±20° (строгий УБЛ, как в разд. VII-A) широкого "
  "сканирующего луча не даёт ни в одной компоновке (табл. X): луч 16° держит УБЛ около −10 дБ лишь у сетки 19 с "
  "профилированным излучателем (%s дБ), где собственный узкий луч и так около 15°, а луч 20° стоит от %s до %s дБ." % (
      ru(WL[("pp_hex19_d7p2_P28", 16)]["sll_strict"], 1), ru(max(_w20), 1), ru(min(_w20), 1)))
T("Для малого креста здесь при W₀ = 16° получено %s дБ, а в разд. VII при УБЛ около −10 дБ — 15–16°. "
  "Это разные точки одной зависимости «ширина — УБЛ»: здесь ширина 16° задана жёстко, и подбор платит за неё УБЛ." % (
      ru(WL[("pp_p20_d7p2_U", 16)]["sll_strict"], 1)))
T("В табл. X включены сетка 19 с тремя излучателями, включая укороченный, и сетка 37 с конусным и "
  "ступенчато-конусным излучателями; у сетки 37 со ступенчато-конусным излучателем луч 16° стоит УБЛ %s дБ, а 20° не "
  "достигается." % ru(WL[("pp_hex37_d7p2_G", 16)]["sll_strict"], 1))
TABLE("Подбор фаз всего раскрыва на заданную ширину в секторе ±20°: худший УБЛ, дБ, по основному критерию (требование — не выше −10 дБ)",
      ["Решётка", "W₀ = 16°", "W₀ = 20°", "W₀ = 25°"], [[nm, _wlc(p_, 16), _wlc(p_, 20), _wlc(p_, 25)] for p_, nm in _wlp],
      [3200, 1400, 1400, 1600])
NOTE("«не дост.» — заданная ширина не достигнута (в скобках — наибольшая достигнутая); «не вып.» — ширина достигнута, но "
     "не выполнены условия по провалу или пульсациям (в скобках — худший УБЛ).")
T("Неудача подбора фаз всего раскрыва согласуется с известным результатом для решёток с равными амплитудами [16]: "
  "чтобы одна решётка переключалась между узким и широким лучом одними фазами, ей нужно заметно больше элементов, чем "
  "для одного узкого луча. Раскрыв из 37 элементов выбран под узкий луч, и запаса элементов на широкий луч в нём нет; "
  "поэтому широкий луч приходится формировать частью раскрыва.")
_s7 = lambda pp_, pl, t: next(r_ for r_ in S7[pp_][pl] if r_[0] == t)      # [θ0, ширина, строгий УБЛ, КНД]
_s7sec = lambda pp_, pl: max([r_[0] for r_ in S7[pp_][pl] if all(q[2] <= -9.95 for q in S7[pp_][pl] if q[0] <= r_[0])] or [0])
_s7p = [("pp_hex19_d7p2_K", "сетка 19, конусный"), ("pp_hex19_d7p2_G", "сетка 19, ступ.-кон."), ("pp_hex37_d7p2_K", "сетка 37, конусный"),
        ("pp_hex37_d7p2_G", "сетка 37, ступ.-кон."), ("pp_hex37_d7p2_U", "сетка 37, укороч.")]
_s7G20v = [_s7(p_, pl, 20)[2] for p_, _ in _s7p if "hex37" in p_ and not p_.endswith("_U") for pl in "EHD"]
_o7G, _o7K = J("sub7opt_pp_hex37_d7p2_G_25.json"), J("sub7opt_pp_hex37_d7p2_K_22.json")
T("Решение даёт деление раскрыва: широкий луч формирует центральная группа из 7 элементов (центр и шесть соседей), "
  "остальные каналы выключены; амплитуды равны, луч отклоняется линейным набегом фазы. Такой приём известен: в связи "
  "миллиметрового диапазона широкие лучи получают отключением части антенн [17], в базовых станциях ширину луча "
  "переключают отключением элементов столбца [18]. Малая группа имеет широкий "
  "собственный луч, а её копии в треугольной сетке лежат далеко. У сетки 37 ширина такого луча — %s° во всём секторе "
  "±20° (табл. XI, отклонение через 2°); строгий УБЛ не выше −10 дБ сохраняется до %d° в E-плоскости, %d° в H и %d° по "
  "диагонали со ступенчато-конусным излучателем и до %d°, %d° и %d° с конусным (при 20° — от %s до %s дБ), а с "
  "укороченным — до %d°, %d° и %d°, т. е. во всём секторе ±20° (при 20° — от %s до %s дБ); КНД %s дБи. У "
  "сетки 19 — до %d/%d/%d° (ступенчато-конусный) и %d/%d/%d° (конусный). Подбор шести фаз семёрки, общих для всего сектора, почти ничего не даёт: "
  "у ступенчато-конусного излучателя худший УБЛ на ±20° улучшается с %s до %s дБ при сужении луча с %s° до %s°, у "
  "конусного — с %s до %s дБ (здесь и далее разброс повторных запусков подбора — ±0,1 дБ). Заметно больше даёт своя "
  "таблица фаз на каждое направление (разд. VIII-G)." % (
      span([_s7(p_, pl, t)[1] for p_, _ in _s7p if "hex37" in p_ for pl in "EHD" for t in range(0, 21, 2)], 0),
      _s7G["E"], _s7G["H"], _s7G["D"], _s7K["E"], _s7K["H"], _s7K["D"],
      ru(max(_s7G20v), 1), ru(min(_s7G20v), 1), _s7U["E"], _s7U["H"], _s7U["D"],
      ru(max(_s7("pp_hex37_d7p2_U", pl, 20)[2] for pl in "EHD"), 1), ru(min(_s7("pp_hex37_d7p2_U", pl, 20)[2] for pl in "EHD"), 1),
      span([_s7(p_, pl, t)[3] for p_, _ in _s7p if "hex37" in p_ for pl in "EHD" for t in range(0, 21, 2)], 1),
      *[s7sec(S7["pp_hex19_d7p2_G"][p]) for p in "EHD"], *[s7sec(S7["pp_hex19_d7p2_K"][p]) for p in "EHD"],
      ru(_o7G["sll0"], 1), ru(_o7G["sll"], 1), ru(_o7G["W00"], 0), ru(_o7G["W"], 0), ru(_o7K["sll0"], 1), ru(_o7K["sll"], 1)))
_t7 = []
for p_, nm in _s7p:
    for t in (0, 10, 14, 16, 20):
        _t7.append([nm if t == 0 else "", "%d°" % t] + ["%s / %s" % (ru(_s7(p_, pl, t)[1], 0), ru(_s7(p_, pl, t)[2], 1)) for pl in "EHD"])
TABLE("Широкий луч центральной семёрки, линейный набег фазы (расчёт через 2°, показаны 0, 10, 14, 16 и 20°): ширина, град / строгий худший УБЛ на 33–35 ГГц, дБ (требования: не уже 24°, не выше −10 дБ)",
      ["Решётка", "θ₀", "E", "H", "Диаг."], _t7, [2800, 700, 1400, 1400, 1400])
H2("Какие элементы включать")
_onf = [("c1", "1 (центр)"), ("c3", "3 (треугольник)"), ("c4", "4 (ромб)"), ("c7", "7 (семёрка)"), ("c9x", "9 (семёрка + 2 вдоль ряда)"),
        ("c9y", "9 (семёрка + 2 поперёк рядов)"), ("c13", "13"), ("c19", "19")]
T("Семёрка выбрана как наименьшая симметричная группа, но не обязательно лучшая. Перебраны наборы включаемых "
  "элементов от одного до 19 при фазах, общих для всего сектора ±20°: равных (луч отклоняется только линейным набегом) "
  "и подобранных с условием ширины не меньше 20°; УБЛ — строгий, худший при отклонении 0…20° через 5° в трёх плоскостях "
  "на 33, 34 и 35 ГГц (табл. XII).")
TABLE("Широкий луч разных наборов включённых элементов сетки 37 (ступенчато-конусный излучатель), общие фазы на сектор ±20°: "
      "строгий худший УБЛ, дБ / ширина, град (требования: не выше −10 дБ, не уже 24°)",
      ["Включено элементов", "Равные фазы", "Подбор фаз"],
      [[nm, "%s / %s" % (ru(_ONF[k_]["sll0"], 1), ru(_ONF[k_]["W00"], 0)), "%s / %s" % (ru(_o7G["sll"] if k_ == "c7" else _ONF[k_]["sll"], 1), ru(_ONF[k_]["W"], 0))]
       for k_, nm in _onf], [3600, 1800, 1800])
NOTE("Подбор фаз — с условием ширины не меньше 20° во всём секторе; разброс повторных запусков подбора ±0,1 дБ. Ширина — "
     "наименьшая по углам, плоскостям и частотам.")
T("Семёрка лучше всех остальных наборов: %s дБ при равных фазах (ширина %s°) и %s дБ с подбором (%s°). Наборы из 3 и 4 "
  "элементов дают луч шире, но боковые лепестки у них от %s до %s дБ. Девять элементов сужают луч до 16–20° при УБЛ "
  "%s…%s дБ; 13 элементов с равными фазами дают %s дБ, но при ширине лишь %s°, а с шириной не меньше 20° — %s дБ. "
  "Показателен одиночный центральный элемент: его ДН в решётке сама даёт боковой лепесток %s дБ. Причина — рассеяние "
  "на соседних стержнях, а не связь по тракту: связь портов центра и соседей на 34 ГГц всего %s…%s дБ. Выключенные "
  "каналы оставляют стержни на месте, и они искажают ДН включённых, поэтому уровень около −9 дБ у семёрки на краю "
  "сектора (ступенчато-конусный излучатель) близок к пределу для такого раскрыва." % (
      ru(_ONF["c7"]["sll0"], 1), ru(_ONF["c7"]["W00"], 0), ru(_o7G["sll"], 1), ru(_ONF["c7"]["W"], 0),
      ru(max(_ONF[k_][f_] for k_ in ("c3", "c4") for f_ in ("sll0", "sll")), 1),
      ru(min(_ONF[k_][f_] for k_ in ("c3", "c4") for f_ in ("sll0", "sll")), 1),
      ru(max(_ONF[k_]["sll"] for k_ in ("c9x", "c9y")), 1), ru(min(_ONF[k_]["sll"] for k_ in ("c9x", "c9y")), 1),
      ru(_ONF["c13"]["sll0"], 1), ru(_ONF["c13"]["W00"], 0), ru(_ONF["c13"]["sll"], 1), ru(_ONF["c1"]["sll0"], 1),
      ru(max(_cpl34), 0), ru(min(_cpl34), 0)))
_m19 = [FW11["fw11_mid19_%s20" % pl] for pl in "EHD"]
T("Полезен и набор из 19 центральных элементов с равными фазами: он даёт «средний» луч шириной %s° с УБЛ не выше %s дБ "
  "во всём секторе ±20° (ступенчато-конусный излучатель). Полноволновой расчёт при отклонении на 20° это подтверждает: "
  "худший УБЛ %s, %s и %s дБ в E-, H- и диагональной плоскостях, ширина %s°, активный КСВН не более %s. Фазы этого луча "
  "не подбираются, поэтому ограничение вне 35° (разд. IV) его не меняет. Это третий режим между узким и широким лучом, без "
  "таблиц фаз. Подбор фаз этого набора на ширину 20° даёт УБЛ лишь %s дБ, так что расширять его не стоит." % (
      ru(_ONF["c19"]["W00"], 0), ru(_ONF["c19"]["sll0"], 1), ru(_m19[0]["strict"], 1), ru(_m19[1]["strict"], 1),
      ru(_m19[2]["strict"], 1), span([v_["W"] for v_ in _m19], 0), ru(max(v_["vswr"] for v_ in _m19), 2),
      ru(_ONF["c19"]["sll"], 1)))
H2("Своя таблица фаз на каждое направление")
T("Фазы, общие для всего сектора, — компромисс: поправка, гасящая боковой лепесток при одном угле, поднимает его при "
  "другом. Если поправки хранить отдельно для каждого направления луча, компромисс снимается, а аппаратуре это ничего "
  "не стоит: фазовращатели и так переустанавливаются при каждом переключении луча. Для θ₀ = 5, 10, 15 и 20° в E-, H- и "
  "диагональной плоскостях численно подбирались шесть поправок к линейному набегу фазы у соседей центра (фаза центра — "
  "опорная), так что на каждое направление хранится таблица из 7 фаз. Требования (разд. IV): ширина луча не меньше 24° "
  "на 33, 34 и 35 ГГц; уровень в заданном направлении не более чем на 0,5 дБ ниже максимума; худший УБЛ по полусфере, "
  "в сечении плоскости отклонения и дальше 35° от оси луча — как можно ниже, не выше −10 дБ. Набор включённых "
  "элементов — одна и та же центральная семёрка на всех направлениях; остальные 30 каналов выключены.")
_tq = []
for t in (5, 10, 15, 20, 25, 27.5, 30):
    ks_ = ["%s%s" % (pl, ("%g" % t)) for pl in "EHD"]
    fs_ = [FWU.get(k_) or (FW25[k_[0]] if t == 25 else None) for k_ in ks_]
    j_ = lambda f: "/".join(f(k_, f_) for k_, f_ in zip(ks_, fs_))
    _tq.append([("%g°" % t).replace(".", ","), j_(lambda k_, f_: ru(P4U[k_]["sll0"], 1)), j_(lambda k_, f_: ru(P4U[k_]["sll"], 1)),
                j_(lambda k_, f_: ru(f_["worst"], 1) if f_ else "—"),
                j_(lambda k_, f_: ru(f_["W"], 0) if f_ else "(%s)" % ru(P4U[k_]["W"], 0)),
                span([f_["vswr"] for f_ in fs_], 2) if all(fs_) else "—"])
TABLE("Широкий луч центральной семёрки сетки 37, укороченный излучатель (значения — E/H/диагональ): худший УБЛ на 33–35 ГГц, "
      "дБ (требование — не выше −10 дБ), по сумме ДН (2) при линейном набеге фазы и со своей таблицей фаз и по "
      "полноволновому расчёту со своей таблицей; ширина луча (требование — не меньше 24°) и активный КСВН (не более 1,5) — "
      "по полноволновому расчёту",
      ["θ₀", "Линейная фаза", "Таблица фаз", "Полноволн.", "Ширина, град", "КСВН"], _tq,
      [500, 1900, 1900, 1900, 1200, 900])
NOTE("УБЛ — по полусфере, в сечении плоскости отклонения и дальше 35° от оси луча (берётся худшее). При 27,5 и 30° "
     "полноволновой расчёт не выполнялся, в скобках — ширина по сумме ДН.")
_gain = [P4U[k_]["sll0"] - P4U[k_]["sll"] for k_ in _KU]
_dmod = [abs(FWU[k_]["worst"] - FWU[k_]["model"]) for k_ in _KU]
T("В трёх основных плоскостях требование −10 дБ выполняется во всём секторе ±20° уже при линейном набеге фазы (худший УБЛ %s дБ при 20°, табл. "
  "XIII); своя таблица фаз добавляет к этому %s дБ. По полноволновому расчёту худший УБЛ со своей таблицей — %s дБ при "
  "20°, %s дБ при 15°, %s дБ при 10° и %s дБ при 5° при требовании −10 дБ; ширина луча %s° при требовании не меньше "
  "24°; уровень в заданном направлении не более чем на %s дБ ниже максимума; активный КСВН не более %s. Полноволновой "
  "расчёт и сумма ДН (2) расходятся не более чем на %s дБ. Этот запас относится к точным фазам; допуски фазовращателей "
  "его уменьшают (разд. VIII-H). Сечения ДН (рис. 10) показывают обычный широкий луч: с таблицей фаз он почти совпадает "
  "с лучом при линейной фазе, а снижаются боковые лепестки по сторонам от него; полок и засветки направлений по другую "
  "сторону от нормали нет." % (
      nsp([P4U[k_]["sll0"] for k_ in _K20]), span(_gain, 1),
      ru(max(_uw(20)), 1), nsp(_uw(15)), nsp(_uw(10)), nsp(_uw(5)), span([FWU[k_]["W"] for k_ in _KU], 0),
      ru(max(FWU[k_]["point"] for k_ in _KU), 1), ru(max(FWU[k_]["vswr"] for k_ in _KU), 2), ru(max(_dmod), 1)))
T("Предел сектора широкого луча найден тем же подбором при 25, 27,5 и 30° (табл. XIII). Уверенно широкий луч "
  "сканирует до ±20°: по полноволновому расчёту УБЛ не выше %s дБ. При 25° он на границе требований: по полноволновому "
  "расчёту %s, %s и %s дБ в E-, H- и диагональной плоскостях (сумма ДН — %s, %s и %s дБ) при ширине %s°, т. е. в "
  "E-плоскости УБЛ ровно на пороге −10 дБ, а в H-плоскости и по диагонали уровень в заданном направлении на %s дБ ниже "
  "максимума при допуске 0,5 дБ. При 27,5° по сумме ДН требование нарушено в E-плоскости (%s дБ) и на пределе по "
  "диагонали (%s дБ); при 30° — %s, %s и %s дБ: в H-плоскости луч держит −10 дБ до 30° с запасом %s дБ (только по "
  "сумме ДН), в E-плоскости и по диагонали — нет. Причина та же, что у узкого луча: в E-плоскости копия луча входит в "
  "видимую область раньше всего (разд. VIII-A)." % (
      ru(max(_uw(20)), 1), ru(FW25["E"]["worst"], 1), ru(FW25["H"]["worst"], 1), ru(FW25["D"]["worst"], 1),
      ru(P4U["E25"]["sll"], 1), ru(P4U["H25"]["sll"], 1), ru(P4U["D25"]["sll"], 1), span([FW25[p]["W"] for p in "EHD"], 0),
      span([FW25[p]["point"] for p in "HD"], 2),
      ru(P4U["E27.5"]["sll"], 1), ru(P4U["D27.5"]["sll"], 1), ru(P4U["E30"]["sll"], 1), ru(P4U["H30"]["sll"], 1),
      ru(P4U["D30"]["sll"], 1), ru(-10 - P4U["H30"]["sll"], 1)))
FIGURE("fig_v15g_wide.png", "Сечения ДН широкого луча центральной семёрки сетки 37 (укороченный излучатель) в плоскости "
       "отклонения на 34 ГГц при θ₀ = 10, 15 и 20° (треугольник сверху — направление θ₀). Сплошная линия — полноволновой "
       "расчёт со своей таблицей фаз, штрих с кружками — сумма ДН (2) с той же таблицей, пунктир — сумма ДН при линейном "
       "набеге фазы; горизонтали — −3 и −10 дБ. Над панелью — ширина луча и худший УБЛ на 33–35 ГГц по полноволновому "
       "расчёту.", width_cm=11.0)
# наборы «семёрка + 1–3 элемента второго кольца»: выигрыш/проигрыш по плоскостям при 20°
_sg = {st_: [P4U[k_]["sll"] - P4US[st_][k_]["sll"] for k_ in _K20] for st_, _ in _SETS[1:]}
_sgmax = max(max(v_) for v_ in _sg.values())
_sg1 = all(sum(1 for g_ in v_ if g_ > 0.05) <= 1 for v_ in _sg.values())
_sgloss = min(min(v_) for v_ in _sg.values() if max(v_) > 0.05)
assert _sg1
_gs20 = [max(P4GS[st_][k_]["sll"] for k_ in _K20) for st_, _ in _SETS]
_sgall = min(min(v_) for v_ in _sg.values())
_better = "на %s дБ при линейной фазе и на %s дБ со своей таблицей фаз (на %s дБ — против лучшего набора «семёрка + 1–3 элемента» ступенчато-конусного излучателя)" % (
    ru(_wo20(P4G, "sll0") - _wo20(P4U, "sll0"), 1), ru(_wo20(P4G, "sll") - _wo20(P4U, "sll"), 1), ru(min(_gs20) - _wo20(P4U, "sll"), 1))
T("Проверено, не лучше ли включать дополнительно один–три элемента второго кольца: перебраны шесть таких наборов "
  "(элементы на оси E-плоскости, пары сверху и снизу от семёрки). Каждый набор при 20° выигрывает у семёрки не более "
  "%s дБ и лишь в одной плоскости, проигрывая в других; проигрыш наборов достигает %s дБ. Поэтому на всех направлениях "
  "включена одна и та же семёрка. Для ступенчато-конусного излучателя та же процедура даёт при 20° у семёрки %s дБ, а "
  "с лучшим из наборов — %s дБ; укороченный излучатель при 20° лучше %s." % (
      ru(_sgmax, 1), ru(-_sgall, 1), ru(_gs20[0], 1), ru(min(_gs20), 1), _better))
# промежуточные азимуты (logs/P4_U_c7_az.txt): плоскости A = 6°, B = 24°
_AZ = {}
_azf = os.path.join(BASE, "logs", "P4_U_c7_az.txt")
if os.path.exists(_azf):
    for ln_ in open(_azf, encoding="utf-8", errors="replace"):
        m_ = re.search(r" ([AB])(\d+): линейная фаза УБЛ (-?[\d.]+) дБ \(ширина (\d+)°.*своя таблица УБЛ (-?[\d.]+) дБ \(ширина (\d+)°", ln_)
        if m_:
            _AZ[m_.group(1) + m_.group(2)] = (float(m_.group(3)), float(m_.group(4)), float(m_.group(5)), float(m_.group(6)))
if len(_AZ) >= 6:
    T("Таблицы подбирались в трёх плоскостях; луч должен отклоняться и в промежуточных. Треугольная сетка повторяет себя "
      "при повороте на 60° и отражении относительно плоскостей через 30°, поэтому все азимуты сводятся к интервалу 0…30°: "
      "H-плоскость — это 0°, E-плоскость (90°) равносильна 30°, диагональная (45°) — 15°. Дополнительно проверены "
      "азимуты 6° и 24° при θ₀ = 10, 15 и "
      "20° (сумма ДН (2), те же ограничения): при линейной фазе худший УБЛ %s дБ (наибольший — при 20° на азимуте %s°, "
      "%s дБ — без таблицы фаз требование там чуть превышено), со своей таблицей — %s дБ при ширине %s°: между "
      "проверенными плоскостями луч со своей таблицей фаз ведёт себя так же, как в них." % (
          nsp([v_[0] for v_ in _AZ.values()]), {"A": 6, "B": 24}[max(_AZ, key=lambda k_: _AZ[k_][0])[0]], ru(max(v_[0] for v_ in _AZ.values()), 1),
          nsp([v_[2] for v_ in _AZ.values()]), span([v_[3] for v_ in _AZ.values()], 0)))
else:
    T("Таблицы подобраны и проверены на 12 направлениях (θ₀ = 5…20° в E-, H- и диагональной плоскостях); промежуточные "
      "азимуты покрываются симметрией треугольной сетки, которая повторяет себя при повороте на 60° и отражении, так что "
      "все азимуты сводятся к интервалу между H-плоскостью и плоскостью симметрии сетки.")
H2("Допуски и разрядность фазовращателей")
_tl = []
for t in (5, 10, 15, 20):
    ks_ = ["%s%d" % (pl, t) for pl in "EHD"]
    g_ = lambda f, i=None: max((TOL[k_][f] if i is None else TOL[k_][f][i]) for k_ in ks_)
    _tl.append(["%d°" % t, ru(g_("ideal"), 1), ru(g_("q3"), 1), ru(g_("q4"), 1), ru(g_("q5"), 1), ru(g_("q6"), 1),
                "%s / %s" % (ru(g_("mc5", 0), 1), ru(g_("mc5", 1), 1)), "%s / %s" % (ru(g_("mc10", 0), 1), ru(g_("mc10", 1), 1)),
                "%s / %s" % (ru(_q5(TQ72, t, 0), 1), ru(_q5(TQ72, t, 1), 1)), "%s / %s" % (ru(_q5(TQ70, t, 0), 1), ru(_q5(TQ70, t, 1), 1))])
_ql = lambda q: [TOL[k_][q] - TOL[k_]["ideal"] for k_ in TOL]
_ml = lambda m, i: [TOL[k_][m][i] - TOL[k_]["ideal"] for k_ in TOL]
T("Таблица фаз хранится с конечной разрядностью фазовращателя, а сами фазовращатели и тракты имеют разброс фазы и "
  "амплитуды. Для таблиц табл. XIII рассчитано (сумма ДН (2)), как меняется худший УБЛ при округлении фаз до 3–6 бит "
  "(шаг 45…5,6°), при случайных ошибках фазы и амплитуды каналов с СКО 5° и 0,3 дБ и 10° и 0,5 дБ и при совместном "
  "действии округления до 5 бит и ошибок 5° и 0,3 дБ (табл. XIV; для последнего случая — и для шага 7,0 мм).")
TABLE("Широкий луч семёрки, укороченный излучатель, своя таблица фаз: худший УБЛ по трём плоскостям на 33–35 ГГц, дБ "
      "(требование — не выше −10 дБ), при точных фазах, при округлении фаз до 3–6 бит, при случайных ошибках каналов и при "
      "округлении до 5 бит вместе с ошибками 5° и 0,3 дБ (среднее / уровень, не превышаемый в 90 % случаев; 40 реализаций)",
      ["θ₀", "Точно", "3 бит", "4 бит", "5 бит", "6 бит", "5°, 0,3 дБ", "10°, 0,5 дБ", "5 бит + 5°, 0,3 дБ (7,2 мм)",
       "то же, 7,0 мм"], _tl, [450, 650, 600, 600, 600, 600, 1050, 1050, 1250, 1100])
T("При 3 и 4 битах запас теряется: худший УБЛ доходит до %s и %s дБ (потери до %s дБ). При 5 битах худший УБЛ не "
  "выше %s дБ, потери в среднем %s дБ, в отдельных направлениях до %s дБ; при 6 битах — %s дБ, потери не более %s дБ. "
  "Поэтому нужны фазовращатели не менее 5 бит. Случайные ошибки 5° и 0,3 дБ (40 реализаций на направление; оценка "
  "уровня 90 %% неустойчива примерно на ±0,3 дБ) отнимают в среднем %s дБ; в 90 %% случаев "
  "УБЛ не выше %s дБ, т. е. при 20° требование −10 дБ может быть превышено на %s дБ. При ошибках 10° и 0,5 дБ "
  "требование не выполняется. Таким образом, запас таблицы фаз над требованием (1–3 дБ) расходуется на разрядность и разброс каналов: "
  "фазовращатели должны быть не хуже 5 бит, а разброс каналов после калибровки — не больше 5° и 0,3 дБ." % (
      ru(max(TOL[k_]["q3"] for k_ in TOL), 1), ru(max(TOL[k_]["q4"] for k_ in TOL), 1), ru(max(_ql("q3") + _ql("q4")), 1),
      ru(max(TOL[k_]["q5"] for k_ in TOL), 1), ru(float(np.mean(_ql("q5"))), 1), ru(max(_ql("q5")), 1),
      ru(max(TOL[k_]["q6"] for k_ in TOL), 1), ru(max(_ql("q6")), 1), span(_ml("mc5", 0), 1),
      ru(max(TOL[k_]["mc5"][1] for k_ in TOL), 1), ru(max(TOL[k_]["mc5"][1] for k_ in TOL) + 10, 1)))
T("При совместном действии округления до 5 бит и разброса 5° и 0,3 дБ (два правых столбца табл. XIV) требование "
  "−10 дБ в среднем выполняется во всём секторе ±20° (средний УБЛ при 20° не выше %s дБ), а с вероятностью 90 %% — в "
  "секторе ±15° (не выше %s дБ); при 20° уровень 90 %% составляет %s дБ. У шага 7,0 мм картина та же, но запас меньше: "
  "при 10° по диагонали уровень 90 %% уже %s дБ. Оценка уровня 90 %% по 40 реализациям неустойчива примерно на ±0,3 дБ." % (
      ru(_q5(TQ72, 20, 0), 1), ru(_q5(TQ72, 15, 1), 1), nsp(_q5s(TQ72, 20, 1)), ru(TQ70["D10"]["q5mc5"][1], 1)))
T("Подбор таблицы фаз с учётом случайных ошибок 5° и 0,3 дБ мало что меняет: уровень, не превышаемый в 90 %% случаев, "
  "при 20° снижается на 0–0,5 дБ (%s → %s дБ в E-, %s → %s дБ в H-плоскости, %s → %s дБ по диагонали) и на краю сектора "
  "остаётся около −10 дБ (при неустойчивости оценки ±0,3 дБ), так что нужна калибровка каналов, а не особая таблица." % (
      ru(TOL["E20"]["mc5"][1], 1), ru(TOL5["E20"]["mc5"][1], 1), ru(TOL["H20"]["mc5"][1], 1), ru(TOL5["H20"]["mc5"][1], 1),
      ru(TOL["D20"]["mc5"][1], 1), ru(TOL5["D20"]["mc5"][1], 1)))
H2("Полноволновая проверка")
_f6 = lambda k_: FW6[k_]
_t8 = ["укороченный излучатель"]
for t_ in (10, 20):
    for pl_, nm_ in (("E", "E"), ("H", "H"), ("D", "диаг.")):
        v_ = FW22[(pl_, t_)]
        _t8.append(["узкий, %s %d°" % (nm_, t_), "—", ru(v_["model"], 1), ru(v_["worst"], 1), ru(v_["vswr"], 2)])
for pl_, nm_ in (("E", "E"), ("H", "H"), ("D", "диаг.")):
    v_ = _n20[pl_]
    _t8.append(["узкий, %s %d°" % (nm_, v_["plan"]["th0"]), "—", ru(v_["model"], 1), ru(v_["worst"], 1), ru(v_["vswr"], 2)])
_t8.append("ступенчато-конусный излучатель")
for k_, lab in (("fw6_hex37G_nE34", "узкий, E 34°"), ("fw6_hex37G_nH42", "узкий, H 42°"), ("fw6_hex37G_w7E0", "семёрка, 0°"),
                ("fw6_hex37G_w7E10", "семёрка, E 10°"), ("fw6_hex37G_w7H10", "семёрка, H 10°"), ("fw6_hex37G_w7E20", "семёрка, E 20°"),
                ("fw6_hex37G_w7H20", "семёрка, H 20°"), ("fw6_hex37G_w7D20", "семёрка, диаг. 20°")):
    v_ = _f6(k_)
    pl_ = v_["plan"]["plane"]
    md_ = v_["model"] if "model" in v_ else _s7("pp_hex37_d7p2_G", pl_, int(v_["plan"]["th0"]))[2]
    _t8.append([lab, ru(v_["W"], 1) if "W" in v_ else "—", ru(md_, 1), ru(FW6S[k_], 1), ru(v_["vswr"], 2)])
for pl_, v_ in zip(("E", "H", "диаг."), _m19):
    _t8.append(["19 элементов, %s 20°" % pl_, ru(v_["W"], 1), ru(v_["plan"]["model_worst"], 1), ru(v_["strict"], 1), ru(v_["vswr"], 2)])
TABLE("Сетка 37, линейный набег фазы: полноволновой расчёт (требования: УБЛ не выше "
      "−10 дБ, КСВН не более 1,5)",
      ["Луч", "Ширина, град", "УБЛ, прогноз, дБ", "Строгий УБЛ, дБ", "КСВН"], _t8, [2600, 1300, 1700, 1700, 1000])
T("Полноволновой расчёт сетки 37 со ступенчато-конусным излучателем (табл. XV, нижние строки) подтверждает режимы с линейной фазой: "
  "узкий луч на краю сектора — %s дБ при 34° в E-плоскости и %s дБ при 42° в H; широкий луч семёрки по нормали — %s° "
  "при УБЛ %s дБ и КНД %s дБи, при 10° — %s/%s° и %s/%s дБ (E/H), при 20° — %s° и от %s до %s дБ; средний луч из 19 "
  "элементов при 20° — %s дБ; активный КСВН — %s. Для укороченного излучателя полноволновой расчёт широкого луча со "
  "своими таблицами фаз приведён в табл. XIII." % (
      ru(FW6S["fw6_hex37G_nE34"], 1), ru(FW6S["fw6_hex37G_nH42"], 1), ru(_f6("fw6_hex37G_w7E0")["W"], 1),
      ru(FW6S["fw6_hex37G_w7E0"], 1), ru(_f6("fw6_hex37G_w7E0")["D0"], 1),
      ru(_f6("fw6_hex37G_w7E10")["W"], 0), ru(_f6("fw6_hex37G_w7H10")["W"], 0), ru(FW6S["fw6_hex37G_w7E10"], 1),
      ru(FW6S["fw6_hex37G_w7H10"], 1), span([_f6(k_)["W"] for k_ in ("fw6_hex37G_w7E20", "fw6_hex37G_w7H20", "fw6_hex37G_w7D20")], 0),
      ru(max(FW6S[k_] for k_ in ("fw6_hex37G_w7E20", "fw6_hex37G_w7H20", "fw6_hex37G_w7D20")), 1),
      ru(min(FW6S[k_] for k_ in ("fw6_hex37G_w7E20", "fw6_hex37G_w7H20", "fw6_hex37G_w7D20")), 1),
      nsp([v_["strict"] for v_ in _m19]), span([v_["vswr"] for v_ in list(FW6.values()) + _m19], 2)))
T("Узкий луч укороченного излучателя на краю сектора проверен полноволновым расчётом (табл. XV): %s дБ "
  "при %d° в E-плоскости, %s дБ при %d° в H-плоскости и %s дБ при %d° по диагонали при требовании −10 дБ (сумма ДН — %s, "
  "%s и %s дБ), активный КСВН %s." % (
      ru(_n20["E"]["worst"], 1), _n20["E"]["plan"]["th0"], ru(_n20["H"]["worst"], 1), _n20["H"]["plan"]["th0"],
      ru(_n20["D"]["worst"], 1), _n20["D"]["plan"]["th0"], ru(_n20["E"]["model"], 1), ru(_n20["H"]["model"], 1),
      ru(_n20["D"]["model"], 1), span([v_["vswr"] for v_ in _n20.values()], 2)))
T("Внутри сектора узкий луч проверен при 10 и 20°. При 10° полноволновой расчёт совпадает с суммой ДН: %s дБ "
  "(E/H/диагональ, сумма ДН — %s дБ), активный КСВН %s. При 20° полноволновой расчёт даёт %s, %s и %s дБ, а сумма ДН — "
  "%s, %s и %s дБ, т. е. модель здесь оптимистичнее на %s дБ; требование −10 дБ выполняется с запасом около 3 дБ, "
  "активный КСВН %s. На краю сектора расхождение снова мало, так что сектор узкого луча по модели не завышен." % (
      "/".join(ru(FW22[(p, 10)]["worst"], 1) for p in "EHD"), "/".join(ru(FW22[(p, 10)]["model"], 1) for p in "EHD"),
      span([FW22[(p, 10)]["vswr"] for p in "EHD"], 2),
      ru(FW22[("E", 20)]["worst"], 1), ru(FW22[("H", 20)]["worst"], 1), ru(FW22[("D", 20)]["worst"], 1),
      ru(FW22[("E", 20)]["model"], 1), ru(FW22[("H", 20)]["model"], 1), ru(FW22[("D", 20)]["model"], 1),
      span([FW22[(p, 20)]["worst"] - FW22[(p, 20)]["model"] for p in "EHD"], 1), span([FW22[(p, 20)]["vswr"] for p in "EHD"], 2)))
H2("Шаг 7,0 мм")
_dth = lambda d_, f: (gl_threshold(90.0, f=f, a1=(d_, 0.0), a2=(d_ / 2, 6.3 * d_ / 7.2)), gl_threshold(0.0, f=f, a1=(d_, 0.0), a2=(d_ / 2, 6.3 * d_ / 7.2)))
_g72, _g70 = _dth(7.2, 35.0), _dth(7.0, 35.0)
T("Наименьший возможный шаг — 7,0 мм, когда трубки ⌀7 мм стоят вплотную; ряды тогда идут через 6,125 мм. Уменьшение "
  "шага отодвигает копии луча: порог их входа в видимую область на 35 ГГц растёт с %s до %s° в E-плоскости и с %s до "
  "%s° в H-плоскости. Для расчёта такой сетки понадобился приём модели. При шаге рядов 0,875 шага вдоль ряда "
  "прямоугольные области портов соседних рядов в плоскости возбуждения перекрываются, если шаг меньше 7,09 мм. Поэтому "
  "порты нечётных рядов подняты на 1 мм внутрь волновода (ниже — металл), а результаты приведены к общей плоскости. При "
  "временной зависимости exp(jωt) ДН каждого поднятого порта умножается на exp(−jβd), где d = 1 мм, β — постоянная "
  "распространения волны H₁₁; элемент матрицы рассеяния — на произведение множителей обоих портов. В полноволновом "
  "расчёте с одновременным возбуждением фаза поднятого порта уменьшена на βd (фаза порта задаётся как задержка); β взят "
  "на 34 ГГц, поэтому на 33 и 35 ГГц у 20 из 37 элементов остаётся ошибка фазы ±2,2°. Угол поляризации портов — "
  "87…90°. Проверка: фазы соседних излучателей у нормали совпадают с сеткой 7,2 мм в пределах 2–3°. На изделии этот "
  "приём не сказывается." % (ru(_g72[0], 0), ru(_g70[0], 0), ru(_g72[1], 0), ru(_g70[1], 0)))
_r70 = lambda P, t, f="sll": "/".join(ru(P["%s%d" % (p, t)][f], 1) for p in "EHD")
_t70 = [["Узкий луч: сектор E/H/диаг., град (требование ±20°)", "%d/%d/%d" % tuple(_rv("U", p) for p in "EHD"),
         "%d/%d/%d" % tuple(_s7n[p] for p in "EHD")],
        ["Узкий луч: максимум ДН на границе сектора, град", "%s/%s/%s" % (_pkU("E"), _pkU("H"), _pkU("D")),
         "%s/%s/%s" % (_pk7("E"), _pk7("H"), _pk7("D"))],
        ["Узкий луч: КНД, дБи", ru(RV["U"]["D0"], 1), ru(_D7, 1)],
        ["Узкий луч: активный КСВН в секторе", ru(_vs_sec("U"), 2), ru(_vs7, 2)],
        ["Узкий луч на краю сектора, полноволн., дБ", "/".join(ru(_n20[p]["worst"], 1) for p in "EHD"),
         "/".join(ru(FW23[p]["worst"], 1) for p in "EHD")],
        ["Широкий луч 5°, сумма ДН, дБ", _r70(P4U, 5), _r70(P47, 5)],
        ["Широкий луч 10°, сумма ДН, дБ", _r70(P4U, 10), _r70(P47, 10)],
        ["Широкий луч 15°, сумма ДН, дБ", _r70(P4U, 15), _r70(P47, 15)],
        ["Широкий луч 5/10/15°, полноволн., дБ (худшее)", "/".join(ru(max(FWU["%s%d" % (p, t)]["worst"] for p in "EHD"), 1) for t in (5, 10, 15)), "—"],
        ["Широкий луч 20°, сумма ДН, дБ", _r70(P4U, 20), _r70(P47, 20)],
        ["Широкий луч 20°, полноволн., дБ", "/".join(ru(FWU["%s20" % p]["worst"], 1) for p in "EHD"),
         "/".join(ru(FW24[p]["worst"], 1) for p in "EHD")],
        ["Широкий луч 20°, ширина (полноволн.), град", "/".join(ru(FWU["%s20" % p]["W"], 0) for p in "EHD"),
         "/".join(ru(FW24[p]["W"], 0) for p in "EHD")],
        ["Широкий луч 25°, сумма ДН, дБ", _r70(P4U, 25), _r70(P47, 25)]]
TABLE("Сетка 37 с укороченным излучателем при шаге 7,2 и 7,0 мм (значения — E/H/диагональ; требования: УБЛ не выше −10 дБ, "
      "ширина широкого луча не меньше 24°, КСВН не более 1,5)",
      ["Параметр", "7,2 мм", "7,0 мм"], _t70, [4200, 2400, 2400])
_dsmall = [P47["%s%d" % (p, t)]["sll"] - P4U["%s%d" % (p, t)]["sll"] for p in "EHD" for t in (5, 10, 15)]
T("При шаге 7,0 мм сектор узкого луча шире на 2° во всех плоскостях: %d/%d/%d° против %d/%d/%d° (табл. XVI), хотя и "
  "при 7,2 мм он с запасом превышает требуемые ±20°. На краю сектора полноволновой расчёт даёт %s дБ против %s дБ при "
  "7,2 мм: запас к −10 дБ в E-плоскости %s дБ против %s дБ. КНД %s и %s дБи. Широкий луч семёрки со своей таблицей фаз "
  "при шаге 7,0 мм хуже: при 5, 10 и 15° УБЛ по сумме ДН выше на %s дБ, при 20° по полноволновому расчёту %s дБ против "
  "%s дБ (в H-плоскости на %s дБ выше); при 25° по сумме ДН — %s дБ. С округлением до 5 бит и разбросом 5° и 0,3 дБ "
  "запас у шага 7,0 мм меньше: уровень 90 %% при 10° по диагонали — %s дБ (разд. VIII-H). Зазор на сборку трубок равен нулю. Поэтому основным остаётся шаг 7,2 мм; шаг 7,0 мм — вариант, "
  "если конструкция допускает трубки вплотную и нужен больший сектор узкого луча." % (
      _s7n["E"], _s7n["H"], _s7n["D"], _rv("U", "E"), _rv("U", "H"), _rv("U", "D"),
      "/".join(ru(FW23[p]["worst"], 1) for p in "EHD"), "/".join(ru(_n20[p]["worst"], 1) for p in "EHD"),
      ru(-10 - FW23["E"]["worst"], 1), ru(-10 - _n20["E"]["worst"], 1), ru(RV["U"]["D0"], 1), ru(_D7, 1),
      span(_dsmall, 1), "/".join(ru(FW24[p]["worst"], 1) for p in "EHD"), "/".join(ru(FWU["%s20" % p]["worst"], 1) for p in "EHD"),
      ru(FW24["H"]["worst"] - FWU["H20"]["worst"], 1), _r70(P47, 25), ru(TQ70["D10"]["q5mc5"][1], 1)))

H2("Цена деления раскрыва")
T("Выключение 30 из 37 каналов — не то же, что аттенюаторы. Выключенный усилитель не потребляет мощности и не "
  "греется, мощность нигде не рассеивается, и активный КСВН включённых каналов не растёт; аттенюатор же при полной "
  "накачке усилителя рассеивает в себе ту долю мощности, на которую ослаблен канал. Плата за деление раскрыва — меньшая "
  "эффективная изотропно излучаемая мощность (ЭИИМ) широкого луча: подводимая мощность меньше на %s дБ (7 каналов "
  "из 37), а КНД широкого луча (у укороченного излучателя %s дБи по нормали) ниже, чем у узкого (%s дБи), так что "
  "ЭИИМ широкого луча примерно на %s дБ ниже, чем узкого." % (
      ru(10 * np.log10(37 / 7), 1), ru(_S7U["E"][0][3], 1), ru(RV["U"]["D0"], 1),
      ru(10 * np.log10(37 / 7) + RV["U"]["D0"] - _S7U["E"][0][3], 0)))
H2("Разнотипные излучатели в одном раскрыве")
HA, HB = J("hyb_pp_hA_d7p2.json"), J("hyb_pp_hB_d7p2.json")
HS = J("hyb_sub_phase.json")
T("Проверено и деление раскрыва между излучателями разного типа: короткие излучатели с головкой для широкого луча "
  "среди конусных для узкого. Результат отрицательный. ДН короткого излучателя в окружении длинных стержней затенена: "
  "КНД по нормали %s дБи вместо %s дБи у того же излучателя в составе однородной решётки (порядка 4πd²/λ² для "
  "ячейки 7,2×7,2 мм), максимум уходит на 20–40°. Широкий луч угловой подрешётки 2×2 по нормали — "
  "%s°, но строгий УБЛ не выше −10 дБ держится лишь до %s–%s°; узкий луч креста из конусных излучателей ухудшается "
  "(сектор 0–%s° вместо %d°: в одном из вариантов УБЛ %s дБ уже по нормали), подбор фаз подрешётки не помогает (сектор %s°). Разнотипные излучатели разной высоты в "
  "одном раскрыве мешают друг другу; то же показал гибрид в треугольной сетке 37 (разд. VIII-D): деление раскрыва "
  "работает только в однородной сетке." % (
      span([HA["element_cmp"]["гибрид"]["D0"], HB["element_cmp"]["гибрид"]["D0"]], 1),
      ru(HA["element_cmp"]["однородная"]["D0"], 1),
      span([r_["W"] for r_ in HA["wide_sub"]["E"]["rows"][:1]] + [r_["W"] for r_ in HA["wide_sub"]["H"]["rows"][:1]], 0),
      min(HA["wide_sub"][p]["sector"] for p in "EHD"), max(HA["wide_sub"][p]["sector"] for p in "EHD"),
      max(HA["narrow_cross"][p]["sector"] for p in "EHD"), mn(_cr), ru(HB["narrow_cross"]["E"]["rows"][0]["sll"], 1),
      HS["best"][0]))

# ================================================================== VIII
H1("Амплитудные распределения (справка)")
T("Амплитудное управление в изделии не используется: по техническому заданию в каналах только фазовращатели и "
  "коммутация. Для справки: спад амплитуды к краю раскрыва по закону p + (1 − p)cos²(πr/2R) расширяет сектор узкого "
  "луча только там, где при равных амплитудах его ограничивают боковые лепестки самого раскрыва — у полных квадратов "
  "и крестов (у креста из 28 элементов при шаге 7,2 мм с %d° до %d°), но не у квадратов без углов, где предел задаёт "
  "дифракционный лепесток; подбор амплитуд и фаз расширяет отклоняемый широкий луч лишь умеренно (в секторе 30° — не "
  "шире %s°). При этом с управляемыми аттенюаторами %s %% подводимой мощности не доходит до раскрыва." % (
      _ak("крест 28", 7.2)["u"], _ak("крест 28", 7.2)["b"], ru(_wb30, 0), _attr))

H1("Полноволновая проверка")
_fr = []
for pp in _fw_pp:
    vv = sorted([v for v in fw_n if v["plan"]["pp"] == pp], key=lambda v: (v["plan"]["plane"], v["plan"]["th0"]))
    _fr.append([name_tab(pp)] + ["%d°: %s / %s" % (v["plan"]["th0"], ru(v["model"]), ru(v["worst"])) for v in vv if v["plan"]["th0"] ==
                                min(x["plan"]["th0"] for x in vv if x["plan"]["plane"] == v["plan"]["plane"])])
TABLE("Узкий луч на границе сектора: угол и худший УБЛ, дБ, по сумме ДН (2) / полноволновой (требование −10 дБ)",
      ["Решётка", "E-плоскость", "H-плоскость"], _fr, [2250, 1300, 1300])
_p8 = list(_fwsec)[0]
T("Полноволновой расчёт решёток с одновременным возбуждением всех портов (табл. XVII) отличается от суммы ДН (2) по "
  "худшему УБЛ не более чем на %s дБ (в среднем на %s дБ) на границе сектора и на следующем угле; активный КСВН — "
  "%s. У решётки «%s» сумма ДН оптимистична на %s дБ, и её сектор по полноволновому расчёту меньше не менее чем на 2°. "
  "Широкий луч по нормали подтверждается у решёток с шагом 7,2 мм: %s. У решётки «%s» полноволновой расчёт дал %s° "
  "вместо %s°: при шаге 8 мм решение лежит на краю допуска. Широкий луч, подобранный на сектор, при отклонении на Θ "
  "имеет в полноволновом расчёте ширину %s° при прогнозе %s°. Два фазовых решения подтвердились по ширине, но не по "
  "УБЛ: %s. Их УБЛ в полноволновом расчёте — %s дБ, на %s дБ выше требования (в табл. V они отмечены знаком †); "
  "прогноз стоял на грани, и при подборе нужен запас не менее 0,3 дБ." % (
      ru(max(fw_dn)), ru(float(np.mean(fw_dn))), span([v["vswr"] for v in fw_n], 2), name_pp(_p8),
      span([abs(v["worst"] - v["model"]) for v in fw_n if v["plan"]["pp"] == _p8], 1),
      "; ".join("%s — %s° (прогноз %s°)" % (name_pp(pp).split(",")[0], ru(v["W"], 1), ru(v["plan"]["model_W"], 1))
                for pp, v in fw_w0.items() if "_d7p2_" in pp),
      name_pp([pp for pp in fw_w0 if "_d8_" in pp][0]), ru(fw_w0[[pp for pp in fw_w0 if "_d8_" in pp][0]]["W"], 1),
      ru(fw_w0[[pp for pp in fw_w0 if "_d8_" in pp][0]]["plan"]["model_W"], 1),
      span([v["W"] for v in fw_ws if v["plan"]["th0"] > 0]),
      span([v["plan"]["model_W"] for v in fw_ws if v["plan"]["th0"] > 0]),
      "; ".join(("луча %s° по нормали у решётки «%s»" % (ru(v["W"], 1), name_pp(v["plan"]["pp"]))) if v["plan"]["kind"] == "wide0"
                else ("луча, подобранного на сектор %d°, у решётки «%s» (%s, %d°)" % (v["plan"]["Theta"], name_pp(v["plan"]["pp"]),
                                                                                     v["plan"]["plane"], v["plan"]["th0"]))
                for v in list(fw_w0.values()) + fw_ws if v["sll"] > -9.95),
      ("%s…%s" % (ru(max(_wsll), 1), ru(min(_wsll), 1))) if ru(min(_wsll), 1) != ru(max(_wsll), 1) else ru(min(_wsll), 1),
      span([v + 10 for v in _wsll], 1)))

# ================================================================== двусторонняя ДН
H1("Двусторонняя ДН приёмопередающей РЛС")
T("Всё сказанное выше относится к односторонней ДН — передающей или приёмной. В приёмопередающей РЛС отражённый сигнал "
  "проходит через решётку дважды, и для обзора важна двусторонняя ДН — произведение ДН передачи и приёма:")
EQ("F₂(θ, φ) = F_{пер}(θ, φ)·F_{пр}(θ, φ),", 4)
T("а в децибелах уровни передачи и приёма в каждом направлении складываются. Если на передачу и приём работает одна и "
  "та же семёрка с одинаковыми фазами, уровень каждого бокового лепестка в децибелах удваивается: лепесток −9 дБ "
  "становится лепестком −18 дБ. Сужается и главный лепесток: граница двусторонней ДН по уровню −3 дБ — это уровень "
  "−1,5 дБ односторонней. Если на приём включить больший раскрыв, ширину задаёт приёмный луч, а его боковые лепестки "
  "ослабляются ДН передачи. Здесь фазы — только линейный набег, без таблиц.")
_twa = lambda d, t, i: max(v_[i] for k_, v_ in d.items() if int(k_[1:]) == t)
_twc = lambda t, f: [v_[f] for v_ in _TWC.values() if v_["th0"] == t]
_tww = lambda d: span([v_[3] for v_ in d.values()], 0)
_tw7 = TWG["7 лин. / 7 лин."]
_twm = lambda d: max(v_[2] for v_ in d.values())
_twr = ["укороченный излучатель"]
for nm_, d_ in (("семёрка, односторонняя", None), ("семёрка / семёрка", TWU["7 лин. / 7 лин."]), ("семёрка / 19", TWU["7 лин. / 19 лин."]),
                ("семёрка / 37", TWU["7 лин. / 37 лин."])):
    if d_ is None:
        d1 = TWU["7 лин. / 7 лин."]
        _twr.append([nm_, "модель", ru(_twa(d1, 0, 0), 1), ru(_twa(d1, 10, 0), 1), ru(_twa(d1, 20, 0), 1),
                     ru(max(v_[0] for v_ in d1.values()), 1), span([v_[1] for v_ in d1.values()], 0)])
        continue
    _twr.append([nm_, "модель", ru(_twa(d_, 0, 2), 1), ru(_twa(d_, 10, 2), 1), ru(_twa(d_, 20, 2), 1), ru(_twm(d_), 1), _tww(d_)])
_tc = lambda t, rx, f="sll": [TWCU["%s%d 7/%d" % (p, t, rx)][f] for p in "EHD"]
_tcs = lambda t, rx: "%s (%s)" % (ru(max(_tc(t, rx)), 1), ru(max(_tc(t, rx, "cone")), 1))
_twr += [["семёрка (табл. фаз) / семёрка", "полноволн.", "—", ru(max(_tc(10, 7)), 1), ru(max(_tc(20, 7)), 1), "—",
          span(_tc(10, 7, "W") + _tc(20, 7, "W"), 0)],
         ["семёрка (табл. фаз) / 37", "полноволн.", "—", _tcs(10, 37), _tcs(20, 37), "—", span(_tc(10, 37, "W") + _tc(20, 37, "W"), 0)]]
_twr.append("ступенчато-конусный излучатель")
_twr += [["семёрка, односторонняя", "полноволн.", ru(max(_twc(0, "sll1")), 1), ru(max(_twc(10, "sll1")), 1), ru(max(_twc(20, "sll1")), 1),
          "—", span([v_["W1"] for v_ in _TWC.values()], 0)],
         ["семёрка / семёрка", "полноволн.", ru(max(_twc(0, "sll2")), 1), ru(max(_twc(10, "sll2")), 1), ru(max(_twc(20, "sll2")), 1),
          "—", span([v_["W2"] for v_ in _TWC.values()], 0)]]
for nm_, d_ in (("семёрка / семёрка", TWG["7 лин. / 7 лин."]), ("семёрка / 19", TWG["7 лин. / 19 лин."]), ("семёрка / 37", TWG["7 лин. / 37 лин."])):
    _twr.append([nm_, "модель", ru(_twa(d_, 0, 2), 1), ru(_twa(d_, 10, 2), 1), ru(_twa(d_, 20, 2), 1), ru(_twm(d_), 1), _tww(d_)])
TABLE("Двусторонняя ДН сетки 37: строгий худший УБЛ, дБ, по плоскостям E, H, диагональной и частотам 33–35 ГГц; ширина "
      "по −3 дБ, град (явного требования к двусторонней ДН нет). Передача — семёрка с линейным набегом фазы, кроме строк «табл. фаз»",
      ["Передача / приём", "Расчёт", "0°", "10°", "20°", "0…20°", "Ширина"], _twr, [2500, 1100, 850, 850, 850, 900, 1000])
NOTE("«Модель» — сумма ДН излучателей в составе решётки (2), отклонение 0…20° через 5°; «0…20°» — худшее по всему "
     "сектору; «полноволн.» — полноволновой расчёт при 0, 10 и 20° (для укороченного излучателя — при 10 и 20°). "
     "«Табл. фаз» — передача семёркой со своей таблицей фаз (разд. VIII-G), приём — с линейным набегом фазы; в скобках — "
     "худший уровень дальше 20° от оси луча. Строки «односторонняя» — для сравнения.")
_dtw = max(abs(_tw7["%s%d" % (v_["plane"], v_["th0"])][2] - v_["sll2"]) for v_ in _TWC.values())
_twU = TWU["7 лин. / 7 лин."]
T("Явного требования к двусторонней ДН в техническом задании нет, поэтому ниже приводятся её уровни без сравнения с "
  "требованием −10 дБ к односторонней ДН. Для укороченного излучателя по сумме ДН излучателей в составе решётки при "
  "передаче семёркой с линейным набегом фазы (табл. XVIII) УБЛ двусторонней ДН семёрки на передачу и приём не выше "
  "%s дБ во всём секторе ±20° при ширине %s°; семёрка на передачу и 19 элементов на приём дают не выше %s дБ при "
  "ширине %s°, все 37 элементов на приём — не выше %s дБ при %s°. У ступенчато-конусного излучателя те же сочетания "
  "дают %s, %s и %s дБ (сумма ДН). Для ступенчато-конусного излучателя полноволновой расчёт семёрки на передачу и приём "
  "дал %s дБ по нормали, %s дБ при 10° и %s дБ при 20°; сумма ДН отличается от него не более чем на %s дБ." % (
      ru(_twm(_twU), 1), _tww(_twU), ru(_twm(TWU["7 лин. / 19 лин."]), 1), _tww(TWU["7 лин. / 19 лин."]),
      ru(_twm(TWU["7 лин. / 37 лин."]), 1), _tww(TWU["7 лин. / 37 лин."]),
      ru(_twm(TWG["7 лин. / 7 лин."]), 1), ru(_twm(TWG["7 лин. / 19 лин."]), 1), ru(_twm(TWG["7 лин. / 37 лин."]), 1),
      ru(max(_twc(0, "sll2")), 1), nsp(_twc(10, "sll2")), nsp(_twc(20, "sll2")), ru(_dtw, 1)))
T("Для укороченного излучателя выполнен и полноволновой расчёт рабочего режима: на передачу работает семёрка со своей "
  "таблицей фаз (разд. VIII-G), на приём — та же семёрка или вся решётка с линейным набегом фазы. Это другое "
  "возбуждение передачи, чем в модели табл. XVIII (там передача с линейной фазой), поэтому цифры сравнимы лишь по "
  "порядку. Семёрка на передачу и приём даёт УБЛ двусторонней ДН %s дБ при 10° и %s дБ при 20° (E/H/диагональ) при "
  "ширине %s°, т. е. не выше %s дБ. При приёме всей решёткой ширина двусторонней ДН сужается до %s°, а УБЛ по "
  "полусфере — %s дБ при 10° и %s дБ при 20°; дальше 20° от оси луча — %s и %s дБ. Таким образом, режим «семёрка / "
  "37» даёт при 20° %s дБ, а режим «семёрка / семёрка» — не выше %s дБ." % (
      "/".join(ru(v_, 1) for v_ in _tc(10, 7)), "/".join(ru(v_, 1) for v_ in _tc(20, 7)),
      span(_tc(10, 7, "W") + _tc(20, 7, "W"), 0), ru(max(_tc(10, 7) + _tc(20, 7)), 1),
      span(_tc(10, 37, "W") + _tc(20, 37, "W"), 0),
      "/".join(ru(v_, 1) for v_ in _tc(10, 37)), "/".join(ru(v_, 1) for v_ in _tc(20, 37)),
      nsp(_tc(10, 37, "cone")), nsp(_tc(20, 37, "cone")), nsp(_tc(20, 37)), ru(max(_tc(10, 7) + _tc(20, 7)), 1)))
# ================================================================== заключение
H1("Заключение")
T("Для решётки диэлектрических стержневых излучателей в волноводах ⌀6,2 мм при управлении только фазами и "
  "включением/выключением каналов рекомендуется треугольная сетка из 37 элементов с шагом 7,2 мм вдоль ряда и рядами "
  "через 6,3 мм с укороченным излучателем (наружный конус 16 мм, высота над пластиной %s мм). Узкий луч формирует вся "
  "решётка линейным набегом фазы: КНД %s дБи, сектор %d° в E-плоскости, %d° в H-плоскости и %d° по диагонали при "
  "требовании ±20° (сумма ДН излучателей в составе решётки; максимум луча на границе сектора — %s°, %s° и %s°); на "
  "краю сектора полноволновой расчёт даёт %s дБ, активный КСВН не более %s. Широкий луч формирует центральная семёрка; "
  "остальные 30 каналов выключаются — это коммутация, а не аттенюаторы. На каждое направление хранится своя таблица "
  "из 7 фаз; по полноволновому расчёту ширина луча %s° при требовании не меньше 24°, худший УБЛ — %s дБ при 20°, %s дБ "
  "при 15°, %s дБ при 10° и %s дБ при 5° при требовании −10 дБ. Уверенно широкий луч сканирует до ±20°; при 25° он на "
  "границе требований (по полноволновому расчёту −10,0 дБ в E-плоскости, спад уровня в заданном направлении 0,53–0,54 дБ "
  "при допуске 0,5 дБ), в H-плоскости — до 30°, но это только по сумме ДН с запасом 0,4 дБ. При разбросе каналов 5° и "
  "0,3 дБ средний УБЛ растёт на 0,6–1,1 дБ, а в 10 %% случаев на краю сектора доходит до %s дБ; поэтому требуются "
  "калибровка каналов не хуже 5° и 0,3 дБ и фазовращатели не менее 5 бит. При совместном действии округления до 5 бит "
  "и такого разброса требование −10 дБ в среднем выполняется во всём секторе ±20°, а с вероятностью 90 %% — в секторе "
  "±15° (при 20° уровень 90 %% — %s дБ). Плата за деление раскрыва — ЭИИМ широкого луча примерно на 15 дБ ниже, чем у узкого (подводимая "
  "мощность ниже на %s дБ)." % (
      ru(_hgt("U"), 0), ru(RV["U"]["D0"], 1), _rv("U", "E"), _rv("U", "H"), _rv("U", "D"), _pkU("E"), _pkU("H"), _pkU("D"),
      "/".join(ru(_n20[p]["worst"], 1) for p in "EHD"), ru(_vs_sec("U"), 2),
      span([FWU[k_]["W"] for k_ in _KU], 0), ru(max(_uw(20)), 1), nsp(_uw(15)), nsp(_uw(10)), nsp(_uw(5)),
      ru(max(TOL[k_]["mc5"][1] for k_ in TOL), 1), nsp(_q5s(TQ72, 20, 1)), ru(10 * np.log10(37 / 7), 1)))
T("В сетке 37 укороченный излучатель по узкому лучу почти равен ступенчато-конусному (сектор меньше на 2° в "
  "E-плоскости и по диагонали), а по широкому лучу при 20° лучше %s. Укорачивание наружного конуса до 10 и 5 мм сужает "
  "сектор узкого луча до %d/%d/%d° и %d/%d/%d° без выигрыша для широкого; излучатель с головкой в решётке не "
  "согласуется (активный КСВН выше 1,5 уже по нормали), а гибрид из коротких и длинных излучателей не работает из-за "
  "затенения. Подбор фаз всей решётки за границей сектора узкого луча не превзошёл линейную фазу. Набор из 19 "
  "центральных элементов с линейной фазой даёт третий, «средний» луч шириной %s°: по полноволновому расчёту при 20° — "
  "%s дБ (ступенчато-конусный излучатель). Шаг 7,0 мм (трубки вплотную) — вариант: сектор узкого луча на 2° шире "
  "(%d/%d/%d°), но на краю сектора запас в E-плоскости %s дБ против %s дБ, широкий луч при 5–15° хуже на %s дБ, при 20° "
  "в H-плоскости — на %s дБ, с допусками запас меньше (уровень 90 %% при 10° по диагонали %s дБ), зазор на сборку нулевой. Подбор фаз всего раскрыва широкого "
  "сканирующего луча не даёт, что согласуется с выводом [16] о числе элементов, нужном для переключения узкого и "
  "широкого лучей одними фазами." % (
      _better, *[_rv("U10", p) for p in "EHD"], *[_rv("U5", p) for p in "EHD"],
      span([v_["W"] for v_ in _m19], 0), nsp([v_["strict"] for v_ in _m19]),
      _s7n["E"], _s7n["H"], _s7n["D"], ru(-10 - FW23["E"]["worst"], 1), ru(-10 - _n20["E"]["worst"], 1), span(_dsmall, 1),
      ru(FW24["H"]["worst"] - FWU["H20"]["worst"], 1), ru(TQ70["D10"]["q5mc5"][1], 1)))
T("Подбор таблиц фаз требует полного критерия. Определение главного лепестка «всё, куда можно спуститься от луча без "
  "подъёма» допускает луч-«серп» с полкой −4…−6 дБ в стороне от плоскости отклонения, и слияние полки с лучом решают "
  "малые различия ДН. Простое ограничение — всё дальше 35° от оси луча ниже −10 дБ — такие решения исключает, а "
  "правильные лучи не задевает. Для приёмопередающей РЛС, где семёрка работает на передачу и приём, уровни боковых "
  "лепестков двусторонней ДН складываются в децибелах: по полноволновому расчёту с таблицей фаз на передаче они не "
  "выше %s дБ при 10 и 20°, а при приёме всей решёткой — %s дБ при 20°; явного требования к двусторонней ДН нет." % (
      ru(max(_tc(10, 7) + _tc(20, 7)), 1), nsp(_tc(20, 37))))
T("Для сравнения, в квадратной сетке при шаге 0,82λ наибольший сектор узкого луча — %d/%d/%d° (6×6 без углов, "
  "конусный), широкий луч по нормали одними фазами получается до %s° (5×5 без углов; по полноволновому расчёту на грани "
  "требования), но широкого сканирующего луча "
  "нет: при УБЛ около −10 дБ во всём секторе ±20° держится лишь 15–16° (разброс повторных подборов ±1°; по полноволновому расчёту на краю "
  "сектора −9,4…−9,7 дБ) при узком луче %s°, а луч 20° стоит УБЛ от %s до %s дБ. "
  "Причина — копия луча, которая расширяется вместе с ним; в треугольной сетке копии лежат дальше. Конусный, "
  "ступенчато-конусный и укороченный излучатели равноценны по сектору узкого луча; излучатель с головкой и длинный "
  "профилированный сканируют хуже, а разнотипные излучатели в одном раскрыве мешают друг другу. Сумма ДН излучателей "
  "в составе решётки предсказывает УБЛ с точностью до 0,3 дБ для широкого луча и края сектора узкого (до %s дБ у "
  "квадратных сеток), а для узкого луча при 20° — до 1,3 дБ в сторону занижения УБЛ; решения на границе допуска "
  "следует подбирать с запасом." % (
      best_n["сектор_E"], best_n["сектор_H"], best_n["сектор_D"], ru(wide0(best_w), 1),
      ru(bwn(next(r for r in SUM if r["pp"] == "pp_p20_d7p2_U")), 0),
      ru(max(WF[(p, 20)]["sll_strict"] for p in ("pp_p20_d7p2_U", "pp_p20_d7p2_K")), 1),
      ru(min(WF[(p, 20)]["sll_strict"] for p in ("pp_p20_d7p2_U", "pp_p20_d7p2_K")), 1), ru(max(fw_dn))))


# ------------------------------------------------------------------ литература: из файла-источника (REFS_SRC, по умолчанию - образец)
_rsrc = os.environ.get("REFS_SRC")
_rdoc = zipfile.ZipFile(_rsrc).read("word/document.xml").decode("utf-8") if _rsrc else doc
refs = re.findall(r'<w:p [^>]*>(?:(?!</w:p>).)*?<w:pStyle w:val="references"/>.*?</w:p>', _rdoc, re.S)
body.append(P("5", "Список литературы"))
_R = lambda t: body.append(P("references", t))
_R("S. Kobayashi, R. Mittra, R. Lampe, «Dielectric tapered rod antennas for millimeter-wave applications», IEEE Trans. "
   "Antennas Propag., vol. 30, no. 1, pp. 54–58, 1982, doi: 10.1109/TAP.1982.1142758.")
_R("J. P. Pousi, D. V. Lioubtchenko, S. N. Dudorov, A. V. Räisänen, «High permittivity dielectric rod waveguide as an antenna "
   "array element for millimeter waves», IEEE Trans. Antennas Propag., vol. 58, no. 3, pp. 714–719, 2010, "
   "doi: 10.1109/TAP.2009.2039314.")
_R("R. Kazemi, A. E. Fathy, R. A. Sadeghzadeh, «Dielectric rod antenna array with substrate integrated waveguide planar feed "
   "network for wideband applications», IEEE Trans. Antennas Propag., vol. 60, no. 3, pp. 1312–1319, 2012, "
   "doi: 10.1109/TAP.2011.2182489.")
body += [refs[i] for i in (3, 4) if i < len(refs)]       # Самойленко и др.; Русов, Прохоренко — оригиналы на русском
_R("R. J. Mailloux, Phased Array Antenna Handbook, 3rd ed. Norwood, MA, USA: Artech House, 2018.")
_R("C. A. Balanis, Antenna Theory: Analysis and Design, 4th ed. Hoboken, NJ, USA: Wiley, 2016.")
_R("D. Orlando, A. Farina, «Phase-only array transmit beamforming without iterative/numerical optimization methods», "
   "Front. Signal Process., vol. 3, art. 1244530, 2023, doi: 10.3389/frsip.2023.1244530.")
_R("L. Maman, S. Zach, A. Boag, «Phase-only beam shaping for transmitting array antennas in radar applications», "
   "arXiv:2407.05107, 2024.")
_R("MathWorks, «Beam Spoiling for Uniform Rectangular Phased Array», Phased Array System Toolbox Documentation. [Электронный "
   "ресурс]. URL: https://www.mathworks.com/help/phased/ug/beam-spoiling-for-uniform-rectangular-phased-array.html")
_R("M. Y. Jin, «Beam broadening with large spoil factors», патент US 9620856 B2 (Raytheon Co.), 2017.")
_R("E. Sharp, «A triangular arrangement of planar-array elements that reduces the number needed», IRE Trans. Antennas "
   "Propag., vol. 9, no. 2, pp. 126–129, 1961.")
_R("T. Pavlidis, «Wide-scan patch antenna arrays in triangular lattice for K-/Ka-band 6G SATCOM», лиценциатская "
   "диссертация, Chalmers University of Technology, 2026. URL: https://research.chalmers.se/en/publication/551829")
_R("M. C. Viganò, G. Toso, G. Caille, C. Mangenot, I. E. Lager, «Sunflower array antenna with adjustable density taper», "
   "Int. J. Antennas Propag., vol. 2009, art. 624035, 2009, doi: 10.1155/2009/624035.")
_R("Y.-S. Kim, B.-S. Kang, B.-J. Ku, J.-M. Park, D.-S. Ahn, «Hexagonal array structure of dielectric rod to shape "
   "flat-topped element pattern», патент US 7167139 B2 (ETRI), 2007.")
_R("O. M. Bucci, S. Perna, D. Pinchera, «Synthesis of isophoric sparse arrays allowing zoomable beams and arbitrary coverage "
   "in satellite communications», IEEE Trans. Antennas Propag., vol. 63, no. 4, pp. 1445–1457, 2015.")
_R("Z. Xiao, T. He, P. Xia, X.-G. Xia, «Hierarchical codebook design for beamforming training in millimeter-wave "
   "communication», IEEE Trans. Wireless Commun., vol. 15, no. 5, pp. 3380–3392, 2016.")
_R("M. Brobston, J. C. Veihl, «Phased array antennas having switched elevation beamwidths and related methods», патент "
   "US 10916835 B2 (CommScope Technologies LLC), 2021.")

# ------------------------------------------------------------------ сборка document.xml
i_body = doc.index("<w:body>") + len("<w:body>")
i_abs = doc.index('<w:pStyle w:val="Abstract"/>')
i_abs = doc.rindex("<w:p ", 0, i_abs)
head = doc[i_body:i_abs]
title = "Сектор сканирования узкого и широкого лучей малогабаритной фазированной антенной решётки Ka-диапазона на диэлектрических стержневых излучателях"
head = re.sub(r'(<w:pStyle w:val="papertitle"/>.*?</w:pPr>).*?(</w:p>)', lambda m: m.group(1) + runs(title) + m.group(2), head, count=1, flags=re.S)
# хвост: если основной текст образца закрыт абзацем с разрывом раздела (колонки), берём этот абзац + конечный sectPr
i_last = doc.rindex("<w:sectPr")
k_sect = doc.rfind("<w:sectPr", 0, i_last)
if k_sect > i_abs:
    p0 = max(doc.rfind("<w:p ", 0, k_sect), doc.rfind("<w:p>", 0, k_sect))
    tail = doc[p0:]
else:
    tail = doc[i_last:]
new = doc[:i_body] + head + "".join(body) + tail
new = new.replace('<w:cols w:num="2" w:space="360"/>', '<w:cols w:space="720"/>')   # текст статьи в одну колонку (блок авторов — как в шаблоне)
open(os.path.join(WORK, "word", "document.xml"), "w", encoding="utf-8").write(new)
open(os.path.join(WORK, "word", "_rels", "document.xml.rels"), "w", encoding="utf-8").write(rels)
# свойства документа: заголовок
cp = os.path.join(WORK, "docProps", "core.xml")
if os.path.exists(cp):
    c = open(cp, encoding="utf-8").read()
    c = re.sub(r"<dc:title>.*?</dc:title>", "<dc:title>%s</dc:title>" % escape(title), c)
    open(cp, "w", encoding="utf-8").write(c)
# типы содержимого: рисунки - PNG (в образце могут быть только TIFF)
ct = os.path.join(WORK, "[Content_Types].xml")
_c = open(ct, encoding="utf-8").read()
if 'Extension="png"' not in _c:
    _c = _c.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1)
    open(ct, "w", encoding="utf-8").write(_c)
# подписи по-русски: нумерация рисунков и таблиц задаётся списком в numbering.xml
_np = os.path.join(WORK, "word", "numbering.xml")
_n = open(_np, encoding="utf-8").read().replace('w:val="Fig. %1."', 'w:val="Рис. %1."').replace('w:val="TABLE %1. "', 'w:val="Таблица %1. "')
open(_np, "w", encoding="utf-8").write(_n)
if os.path.exists(OUTF):
    os.unlink(OUTF)
with zipfile.ZipFile(OUTF, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(WORK):
        for f in files:
            full = os.path.join(root, f)
            z.write(full, os.path.relpath(full, WORK).replace("\\", "/"))
print("рисунков", fig_n[0], "->", OUTF)
