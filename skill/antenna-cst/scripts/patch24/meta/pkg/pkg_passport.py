# -*- coding: utf-8 -*-
r"""ПАСПОРТ.txt набора метаповерхностей (МП) к изготовленному патчу 2,45 ГГц с правой КП.

  pkg_passport.py <kit.json> <файл ПАСПОРТ.txt> [--chars характеристики.json] [--log журнал.txt] [--draft]

Все числа берутся из словаря характеристик pkg_mpdata (файл --chars, если он построен по тем же данным, иначе тот же
расчёт в памяти): те же полосы, минимумы, КЭ, КУ, 2θ0,5р и выводы, что на графиках и наглядном листе. Разделы:
назначение, состав с крепежом (у МП из двух или трёх плат каждая плата отдельной позицией, втулки по ярусам и один винт, правило
длины винта из pkg_mpdata.mount_info), характеристики каждой МП против патча без МП с выводом (диапазон расчёта у
каждого расчёта свой), сборка и ориентация каждой платы, чувствительность к допускам (поле "tol" у элемента, иначе
«не проводился»), опыты лабораторной работы (диапазон опыта 1 покрывает расчёты всех МП), файлы пакета (папки
фотошаблонов по платам). Служебных сведений (теги прогонов, пути, имена скриптов) в паспорте нет, они в журнале --log.
Код выхода 0; 2 при ошибках сборки (файл не пишется, с --draft пишется с пометкой пробного выпуска) или тире в тексте."""
import math
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pkg_mpdata as D  # noqa: E402

W_LABEL, W_COL = 50, 32
MESH_PREP = {"грубая": "грубой", "мелкая": "мелкой", "сверхмелкая": "сверхмелкой", "иная": "нестандартной"}
C_MMGHZ = 299.792458            # скорость света, мм·ГГц
NB = " "                   # неразрывный пробел: формулы не переносятся
fc, fk, fg, fmhz = D.fc, D.fk, D.fg, D.fmhz


def nb(s):
    return s.replace(" ", NB)


# число и единица измерения, «поз.», «п.», «табл.», «рис.» и номер не разрываются переносом строки (как в методических
# указаниях, pkg_lab.Doc.rich)
NB_UNIT = re.compile(r"(\d) (?=(?:(?:мм|см|мкм|МГц|ГГц|дБи|дБм|дБ|Ом|нс|мин|м|шт|ч)(?![А-Яа-яёЁ])|%|°))")
NB_ABBR = re.compile(r"(?<![\w.])([Пп]оз\.|[Пп]\.|[Тт]абл\.|[Рр]ис\.) (?=\d)")


def nb_text(s):
    return NB_ABBR.sub("\\1" + NB, NB_UNIT.sub("\\1" + NB, s))


# ------------------------------------------------------------------ текст
def wrap_words(s, width):
    out = []
    for para in nb_text(str(s)).split("\n"):
        cur = ""
        for w in para.split(" "):
            if cur and len(cur) + 1 + len(w) > width:
                out.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        out.append(cur)
    return out


def ttable(rows, widths, indent=2, gap=2):
    lines = []
    for row in rows:
        cells = [wrap_words(c, w) for c, w in zip(row, widths)]
        for i in range(max(len(c) for c in cells)):
            parts = [(c[i] if i < len(c) else "").ljust(w) for c, w in zip(cells, widths)]
            lines.append((" " * indent + (" " * gap).join(parts)).rstrip())
    return lines


def para(text, indent=2, width=116):
    return [" " * indent + ln for ln in wrap_words(text, width - indent)]


def cap(s):
    return s[:1].upper() + s[1:] if s else s


# ------------------------------------------------------------------ ячейки (только из характеристик)
def fcn(x, nd=2):
    """Число или «н/д» (нет данных расчёта на этой частоте): одиночный дефис в таблице читался бы как тире."""
    return "н/д" if x is None else fc(x, nd)


def trio(dct, ref, nd=2):
    return " / ".join(fcn((dct or {}).get(fk(q)), nd) for q in ref)


def ref_txt(ref):
    return "%s ГГц" % D.ref_text(ref)


def kmax_txt(K):
    return "%s на %s МГц" % (fc(K["max_band"]["K"], 2), fmhz(K["max_band"]["f"]))


def mins_txt(K, sep="\n", band=None):
    out = []
    for m in K["minima"]:
        w = m.get("where") or ""
        if band is not None:                       # место минимума по общему правилу (край полосы называется)
            w = D.min_place(m["f"], band)[0].replace("рабочей полосы", "полосы").replace("в рабочей полосе",
                                                                                         "в полосе")
        tags = [w] + (["наименьший"] if m.get("lowest") else [])
        out.append("%s на %s МГц (%s)" % (fc(m["K"], 2), fmhz(m["f"]), ", ".join(tags)))
    if out:
        return sep.join(out)
    g = K["global_min"]
    return "нет, наименьший %s на %s МГц%s" % (fc(g["K"], 2), fmhz(g["f"]), " (край расчёта)" if g["edge"] else "")


def kemax_txt(E):
    m = E["axis_max"]
    return "%s на %s МГц" % (fc(m["KE"], 2), fmhz(m["f"]))


def beams_txt(c, f0):
    """2θ0,5р в сечениях φ = 0° и 90°: «78° / 79°», без дальнего поля на этой частоте «н/д (нет расчёта)»."""
    a, b = D.beam_text(c, f0, 0), D.beam_text(c, f0, 90)
    if a == b and a.startswith("н/д"):
        return a
    return "%s / %s" % (a, b)


def sum_beams_txt(c, f0):
    """2θ0,5р суммы правой и левой КП (полная мощность) в сечениях φ = 0° и 90°: «61° / 72°»."""
    d = ((c.get("DN") or {}).get("hpbw_S") or {}).get(fk(f0)) or {}
    ws = [(d.get(p) or {}).get("w") for p in ("0", "90")]
    if all(w is None for w in ws):
        return "н/д (нет расчёта)"
    return " / ".join("н/д" if w is None else "%s°" % fc(w, 0) for w in ws)


def tau_txt(c, ref):
    """Ось эллипса в зените на опорных частотах по общему правилу (не определена при |КЭ| > 0,9)."""
    vals = [D.tau_text(c, q) for q in ref]
    if all(v.startswith("н/д") for v in vals):
        return "н/д (нет расчёта)"
    return " / ".join("н/д" if v.startswith("н/д") else v for v in vals)


def boards_of(it):
    return it.get("boards") or [it["board"]]


def bw_cmp(name, a, b):
    """Сравнение полос (правило единое: участок с f0): a, b - словари полосы из характеристик."""
    ma, mb = a["mhz"], b["mhz"]
    if ma is None and mb is None:
        s = "полосы %s нет ни с МП, ни без МП" % name
    elif ma is None:
        s = "полосы %s с МП нет (%s), без МП %d МГц" % (name, a["text"][5:-1] if a["text"].startswith("нет (")
                                                        else "ни одного участка", mb)
    elif mb is None:
        s = "полоса %s шириной %d МГц (без МП её нет)" % (name, ma)
    else:
        s = "полоса %s шириной %d МГц против %d МГц без МП (%s МГц)" % (name, ma, mb, D.sgn_int(ma - mb))
    if a["overlap_mhz"] < a["band_mhz"] or b["overlap_mhz"] < b["band_mhz"]:
        s += ", в рабочей полосе %d МГц против %d МГц" % (a["overlap_mhz"], b["overlap_mhz"])
    return s


def g_at(c, nm, f, nd=1):
    return fcn((c["G"][nm] or {}).get(fk(f)), nd)


# ------------------------------------------------------------------ разделы
def sec_head(ch):
    ex = ", ".join("%s с %s" % (it["assembly_ex"], it["key"]) for it in ch["items"])
    L = ["ПАСПОРТ"]
    L += para("%s  Антенна с метаповерхностью для лабораторной работы (патч 2,45 ГГц с правой круговой поляризацией "
              "и сменные платы метаповерхностей)" % ch["assembly"], indent=0)
    L += para("Исполнения %s." % ex, indent=0)
    L += para("Составлен %s по расчётам CST Studio Suite 2026." % ch["date"], indent=0)
    if ch["errors"]:
        L += para("ПРОБНЫЙ ВЫПУСК. Есть ошибки сборки набора, платы с пометкой ВНИМАНИЕ в разделе 2 в таком виде не "
                  "изготавливаются.", indent=0)
    return L + [""]


def mount_words(ch):
    """Как ставятся платы МП: «на полиамидных (нейлон) втулках (у МП-1 две платы одна над другой)»."""
    items = ch["items"]
    flat = [it["key"] for it in items if not it["mount"]["spacer"]]
    s = "на полиамидных (нейлон) втулках"
    if flat:
        s += " или прямо на плате патча (%s)" % D.join_and(flat)
    by_n = {}                                  # МП из нескольких плат по числу плат
    for it in items:
        if it.get("two_layer"):
            by_n.setdefault(len(it.get("boards") or [1, 2]), []).append(it["key"])
    n_multi = sum(len(v) for v in by_n.values())
    if len(by_n) == 1 and n_multi == len(items) and len(items) > 1:
        s += ", у каждой МП %s одна над другой" % D.n_boards_text(next(iter(by_n)))
    elif by_n:
        s += ", " + ", ".join("у %s %s%s" % (D.join_and(ks), "по " if len(ks) > 1 else "", D.n_boards_text(n_))
                              for n_, ks in sorted(by_n.items())) + " одна над другой"
    return s


def sec_purpose(ch):
    items = ch["items"]
    nb_ = sum(len(boards_of(it)) for it in items)
    L = ["1. НАЗНАЧЕНИЕ"]
    L += para("Набор из %d метаповерхностей (МП, всего %d %s) из медных колец на FR4. Платы МП ставятся над "
              "изготовленной патч-антенной 2,45 ГГц с правой круговой поляризацией (%s, далее патч) %s. Патч не "
              "меняется и не разбирается, меняются только платы над ним. Каждая МП показывает своё свойство "
              "метаповерхности на одном и том же излучателе." % (len(items), nb_, D.plural(nb_, ("плата", "платы",
                                                                                                 "плат")),
                                                                  ch["patch"], mount_words(ch)))
    for it in items:
        L += para("%s %s." % (it["label"], it["what"]), indent=4)
    b = ch["base"]
    other = [it for it in items if it["band"] != b["band"] or abs(it["f0"] - b["f0"]) > 1e-9]
    t = "Рабочая полоса патча %s-%s ГГц, f₀ = %s ГГц" % (fc(b["band"][0], 2), fc(b["band"][1], 2), fc(b["f0"], 2))
    if other:
        t += ", " + ", ".join("у %s рабочая полоса %s-%s ГГц, f₀ = %s ГГц" % (
            it["key"], fc(it["band"][0], 2), fc(it["band"][1], 2), fc(it["f0"], 2)) for it in other)
    L += para(t + ". КЭ (коэффициент эллиптичности) равен отношению малой оси эллипса поляризации к большой, у "
              "круговой поляризации КЭ = 1, у линейной КЭ = 0, знак плюс у правой КП. Правая КП означает вращение "
              "вектора E по часовой стрелке, если смотреть вслед уходящей волне. %s, где %s это коэффициент "
              "отражения, Z₁ волновое сопротивление линии передачи (50 Ом), Z₂ входное сопротивление антенны." % (
                  nb("K_стU = (1 + |Г|)/(1 − |Г|)"), nb("Г = (Z₂ − Z₁)/(Z₂ + Z₁)")))
    return L + [""]


def part_note(r, ch):
    """Примечание к строке состава: где применяется, укорочение втулок и винтов, длина шпильки."""
    items = {it["key"]: it for it in ch["items"]}
    if r["kind"] == "asm":
        return "изготовлена ранее, на неё ставятся все МП"
    if r["kind"] == "board":
        it = items[r["keys"][0]]
        return "%s «%s»" % (it["key"], it["title"]) if it.get("title") else it["key"]
    parts = []
    for k in r["keys"]:
        m = items[k]["mount"]
        s = k
        if r["kind"] == "bush":
            cuts = [t["cut"]["to"] for t in m.get("tiers") or [] if t.get("spacer") and t.get("cut") and
                    abs(float(t["cut"]["blank"]) - r["L"]) < 1e-9]
            if cuts:
                s += " (укоротить до %s±%s мм)" % (" и ".join(fg(c) for c in cuts), fc(D.SPACER_TOL, 1))
        elif r["kind"] == "screw" and m.get("trim_to"):
            s += " (укоротить до %s±%s мм)" % (fg(m["trim_to"]), fc(D.TRIM_TOL, 1))
        parts.append(s)
    s = ", ".join(parts)
    if r["kind"] == "stud":
        s += ", деталь без чертежа, отрезок резьбового прутка М2,5 длиной %s±%s мм" % (fg(r["L"]),
                                                                                         fc(D.STUD_TOL, 1))
    return s


def board_fit(ch):
    """Как плата МП стоит над платой патча: «центр платы МП над центром патча, стороны параллельны сторонам платы
    патча (платы 60×60 мм выступают за плату патча 55×55 мм на 2,5 мм с каждой стороны)»."""
    S = float(D.BASEP["S"])
    allb = [float(b["Sm"]) for it in ch["items"] for b in boards_of(it)]
    pp = []
    for s in sorted(set(allb)):
        many = sum(1 for x in allb if abs(x - s) < 1e-6) > 1
        nm = "%s %s×%s мм" % ("платы" if many else "плата", fg(s), fg(s))
        if s > S + 1e-6:
            pp.append("%s %s за плату патча %s×%s мм на %s мм с каждой стороны" % (
                nm, "выступают" if many else "выступает", fg(S), fg(S), fg((s - S) / 2)))
        elif s < S - 1e-6:
            pp.append("%s меньше платы патча на %s мм с каждой стороны" % (nm, fg((S - s) / 2)))
        else:
            pp.append("%s по контуру %s с платой патча" % (nm, "совпадают" if many else "совпадает"))
    return "центр платы МП над центром патча, стороны параллельны сторонам платы патча (%s)" % ", ".join(pp)


def item_pos(it, rows):
    """Позиции деталей и крепежа одной МП по составу (кроме антенны): «поз. 2, 5, 9, 12-14»."""
    return D.pos_text([r["pos"] for r in rows if r["kind"] != "asm" and it["key"] in r["keys"]])


def board_posn(it, b, rows):
    bi = boards_of(it).index(b)
    return D.part_pos(rows, "board", key=it["key"], bi=bi)


def sec_parts(ch):
    items = ch["items"]
    rows_p = D.parts_of(ch)
    L = ["2. СОСТАВ"]
    L += para("Позиции и наименования те же, что в таблице состава сборочного чертежа %sСБ. Количество дано на весь "
              "набор (антенна одна на все МП)." % ch["assembly"])
    rows = [("Поз.", "Обозначение", "Наименование", "Кол.", "Примечание")]
    for r in rows_p:
        rows.append((str(r["pos"]), r["des"] or "", r["name"], str(max(r["q"]) if r["kind"] == "asm" else sum(r["q"])),
                     part_note(r, ch)))
    L += ttable(rows, (5, 17, 36, 5, 47))
    L.append("")
    L += para("Платы МП из FR4 Tg135 с фольгой 35 мкм, медь только на одной стороне, без маски, отверстия "
              "неметаллизированные. В расчёте ε %s и tg δ %s. Отверстия ключей ⌀1,6 и отверстия под крепёж в расчёт не "
              "входят: в моделях платы без отверстий." % (
                  "/".join(sorted({fc(b["eps_m"], 1) for it in items for b in boards_of(it)})),
                  "/".join(sorted({fc(b["tand_m"], 3) for it in items for b in boards_of(it)}))))
    for it in items:
        bs = boards_of(it)
        if len(bs) == 1:
            b = bs[0]
            L += para("%s, %s (поз. %s). %s." % (it["key"], it["designation"] or "-", board_posn(it, b, rows_p),
                                                 cap(b["text"])), indent=4)
            L += para("Зазор между медью патча и низом платы МП %s мм, низ платы на высоте %s мм над медью земли, "
                      "верх меди на высоте %s мм." % (fg(b["gm"]), fc(b["z_bot"], 1), fc(b["z_top"], 1)), indent=6)
        else:
            L += para("%s состоит из %s: %s." % (it["key"], {2: "двух плат", 3: "трёх плат"}.get(
                len(bs), "%d плат" % len(bs)), D.join_and([D.name_gen(b["name"]) for b in bs])), indent=4)
            for b in bs:
                L += para("%s плата %s (поз. %s). %s." % (cap(b["name"]), b.get("designation") or "-",
                                                          board_posn(it, b, rows_p), cap(b["text"])), indent=6)
                L += para("Низ платы на %s мм над медью патча (на высоте %s мм над медью земли), верх меди на "
                          "высоте %s мм." % (fg(b["gm"]), fc(b["z_bot"], 1), fc(b["z_top"], 1)), indent=8)
        for x in it["errors"]:
            L += para("ВНИМАНИЕ (пробный выпуск): %s, плата в таком виде не изготавливается." % x, indent=6)
    L.append("")
    m0 = items[0]["mount"]
    studs = [it["key"] for it in items if it["mount"].get("fastener") == "stud"]
    cut_any = any(t.get("cut") for it in items for t in it["mount"].get("tiers") or [] if t.get("spacer"))
    all_stud = len(studs) == len(items)
    fast = ("одна шпилька М2,5 на стойку с гайкой сверху" if all_stud else
            "один винт М2,5 на стойку%s" % ((" (у %s шпилька М2,5 с гайкой сверху)" % D.join_and(studs)) if studs
                                           else ""))
    L += para("Крепёж каждой МП только пластмассовый, основной вариант полиамид (нейлон), допустимые замены ниже, "
              "металлический крепёж искажает поле. На каждую из 4 стоек "
              "антенны ставят втулки без резьбы ⌀5 мм с отверстием ⌀2,7 мм, их общая длина равна зазору (у МП из "
              "нескольких плат ярусами, под нижнюю плату и между платами). %s%s. Сквозь платы МП, втулки и плату "
              "патча %s мм "
              "проходит %s и ввинчивается в стойку антенны М2,5×%s. В расчёте крепежа %s, поэтому ввинчивание не "
              "больше %s мм, а свободную глубину резьбы перед первой сборкой измеряют (раздел 4). %s." % (
                  m0.get("spacer_rule") or D.spacer_rule_text(),
                  (", а если так не набрать, одна втулка укорачивается с допуском ±%s мм" % fc(D.SPACER_TOL, 1))
                  if cut_any else ", высоты плат набора подобраны под этот ряд",
                  fc(m0["t_patch"], 1), fast, fg(m0["standoff"]), D.LOWER_NOTE, fc(D.ENGAGE_MAX, 1), m0["rule"]))
    rows = [("", "Поз.", "Втулки (на каждую из 4 стоек)", "Крепёж (на каждую стойку)", "Ввинчивание в стойку")]
    for it in items:
        m = it["mount"]
        rows.append((it["key"], item_pos(it, rows_p).replace("поз. ", ""), m["spacer_short"],
                     m.get("fast_short") or m["screw_short"],
                     (m.get("engage_text") or "").replace("ввинчивание в стойку ", "") or "н/д"))
    L += ttable(rows, (5, 16, 34, 30, 19), indent=4)
    if cut_any:
        L += para("Укороченные втулки разных МП отличаются по длине на доли миллиметра, их хранят отдельно по МП "
                  "(пакет с надписью МП и длины), иначе зазор уйдёт.", indent=4)
    else:
        chk = []
        for it in items:
            for t in it["mount"].get("tiers") or []:
                if t.get("spacer") and len(t.get("pieces") or []) > 1:
                    chk.append("%s = %s мм (%s, %s)" % (" + ".join(fg(p_) for p_ in t["pieces"]), fg(t["gap"]),
                                                       it["key"], t.get("where") or (
                                                           "между платами" if t.get("n", 1) > 1 else
                                                           "под нижнюю плату")))
        if chk:
            L += para("Проверка составных втулок по высотам набора: %s. Втулки одинаковой длины у разных МП "
                      "взаимозаменяемы." % ", ".join(chk), indent=4)
    L += alt_lines(ch, indent=4)
    L += subst_lines(ch, rows_p, indent=4)
    return L + [""]


def subst_lines(ch, rows_p, indent=4):
    """Допустимые замены крепежа (одни правила и данные с примечанием методических указаний и ТТ СБ):
    pkg_mpdata.fastener_subst, позиции по составу (rows_p)."""
    alt = any(it["mount"].get("alt") for it in ch["items"] if it["mount"].get("fastener") == "stud")
    s = D.fastener_subst(D.subst_entries(ch), rows_p, ch["base"]["f0"],
                         cols_ref=" (колонки каждой МП описаны выше)" if alt else "")
    return para("%s. %s" % (s["head"], s["text"]), indent=indent) if s else []


def alt_lines(ch, indent=4):
    """Допустимая замена шпильки (одинаково с ТТ СБ и наглядным листом): pkg_mpdata.alt_column по каждой МП."""
    alts = [(it["key"], it["mount"].get("alt")) for it in ch["items"] if it["mount"].get("fastener") == "stud"]
    if not alts:
        return []
    L = para(D.ALT_HEAD + ".", indent=indent)
    for k, a in alts:
        if a:
            L += para("%s: %s." % (k, a["text"]), indent=indent + 2)
            L += para("Для %s на набор нужно %s" % (k, ", ".join("%s%s %d шт." % (nm[:1].lower(), nm[1:], q)
                                                                 for nm, q in a["lines"])), indent=indent + 4)
        else:
            L += para("%s: колонка из ходовых стоек не подбирается, нужна шпилька." % k, indent=indent + 2)
    return L


def minima_note(ch):
    """Где стоят минимумы K_стU с МП относительно рабочей полосы, по данным (правило D.min_place): минимумы должны
    стоять в рабочей полосе, а если нет, это называется прямо."""
    parts, out_items, edge_items = [], [], []
    band = None
    for it in ch["items"]:
        band = it["band"]
        K = it["mp"]["K"]
        txt, inside, strict = D.mins_place_text(K, band)
        parts.append("у %s %s" % (it["key"], txt))
        if not inside:
            out_items.append(it["key"])
        elif not strict:
            edge_items.append(it["key"])
    if not parts or band is None:
        return []
    bt = D.mins_place_text(ch["base"]["chars"]["K"], band)[0]
    t = ("Минимумы K_стU и рабочая полоса %s-%s ГГц. Патч не меняется, а платы МП над ним сдвигают его резонансы. "
         "Высоты и размеры колец подобраны так, чтобы минимум K_стU с МП стоял в рабочей полосе. По расчёту: %s. У "
         "патча без МП %s." % (fc(band[0], 2), fc(band[1], 2), _semi(parts), bt))
    if edge_items:
        t += (" У %s минимум стоит на самом краю рабочей полосы, а не внутри неё, согласование в рабочей полосе у "
              "неё оценивают по наибольшему K_стU (строка таблицы)." % D.join_and(edge_items))
    if out_items:
        t += (" У %s минимумов в рабочей полосе нет, это отступление от правила, согласование в рабочей полосе "
              "оценивают по наибольшему K_стU в ней." % D.join_and(out_items))
    return para(t)


def _semi(parts):
    """Перечень с запятыми внутри частей без точки с запятой: части в отдельных предложениях не нужны, союз «а»."""
    return ", ".join(parts)


def run_rows(it):
    m, b, k, ref, f0, band = it["mp"], it["base"], it["kind"], it["ref_freqs"], it["f0"], it["band"]
    rows = [("K_стU на %s" % ref_txt(ref), trio(b["K"]["at"], ref), trio(m["K"]["at"], ref)),
            ("K_стU наибольший в %s ГГц" % D.band_text_ghz(band), kmax_txt(b["K"]), kmax_txt(m["K"])),
            ("Полоса K_стU ≤ 1,4", b["K"]["band_1.4"]["cell"], m["K"]["band_1.4"]["cell"]),
            ("Полоса K_стU ≤ 2", b["K"]["band_2.0"]["cell"], m["K"]["band_2.0"]["cell"]),
            ("Минимумы K_стU во всём расчёте", mins_txt(b["K"], band=band), mins_txt(m["K"], band=band)),
            ("КЭ на оси, %s" % ref_txt(ref), trio(b["KE"]["axis_at"], ref), trio(m["KE"]["axis_at"], ref))]
    ra, rb = m["KE"].get("axis_range_band"), b["KE"].get("axis_range_band")
    if k == "pol" and ra and rb:
        # у поляризационной МП главное число это наибольший |КЭ| на оси в рабочей полосе (как в методических
        # указаниях); наибольший КЭ во всём расчёте у неё лежит вне рабочей полосы и к свойству не относится
        rows.append(("Наибольший |КЭ| на оси в рабочей полосе %s ГГц" % D.band_text_ghz(band),
                     fc(max(abs(rb[0]), abs(rb[1])), 2), fc(max(abs(ra[0]), abs(ra[1])), 2)))
    else:
        rows.append(("Наибольший КЭ на оси во всём расчёте", kemax_txt(b["KE"]), kemax_txt(m["KE"])))
    rows.append(("Полоса КЭ ≥ 0,7 на оси", b["KE"]["band_axis_0.7"]["cell"], m["KE"]["band_axis_0.7"]["cell"]))
    if m.get("joint") and b.get("joint"):
        rows.append(("Совместная полоса (K_стU ≤ 1,4 и КЭ ≥ 0,7 на оси сразу)", b["joint"]["cell"], m["joint"]["cell"]))
    if k == "pol":
        rows.append(("Полоса КЭ ≤ -0,7 на оси (левая КП)", b["KE"]["band_axisL_0.7"]["cell"],
                     m["KE"]["band_axisL_0.7"]["cell"]))
    if k == "pol" and m["KE"].get("cone_abs_at") and b["KE"].get("cone_abs_at"):
        # у линейной поляризации худшим считается наибольший |КЭ| по азимутам, а не наименьший КЭ со знаком; у патча
        # рядом тот же показатель, чтобы сравнивались одинаковые величины
        rows.append(("Наибольший |КЭ| в конусе 45°, %s (цель МП линейная поляризация, ближе к 0 лучше)" % ref_txt(ref),
                     trio(b["KE"]["cone_abs_at"], ref), trio(m["KE"]["cone_abs_at"], ref)))
    elif k == "pol" and m["KE"].get("cone_abs_at"):
        rows.append(("КЭ в конусе 45°, %s: без МП худший (наименьший), с МП наибольший |КЭ|" % ref_txt(ref),
                     trio(b["KE"]["cone_at"], ref), trio(m["KE"]["cone_abs_at"], ref)))
    else:
        rows.append(("КЭ, худший в конусе 45°, %s" % ref_txt(ref), trio(b["KE"]["cone_at"], ref),
                     trio(m["KE"]["cone_at"], ref)))
    rows += [("Полоса КЭ ≥ 0,7 в конусе 45°", b["KE"]["band_cone_0.7"]["cell"], m["KE"]["band_cone_0.7"]["cell"]),
             ("Полоса КЭ ≥ 0,6 в конусе 45°", b["KE"]["band_cone_0.6"]["cell"], m["KE"]["band_cone_0.6"]["cell"]),
             ("G_R в зените, %s, дБи" % ref_txt(ref), trio(b["G"]["GR_at"], ref), trio(m["G"]["GR_at"], ref)),
             ("D_R в зените, %s, дБи" % ref_txt(ref), trio(b["G"]["DR_at"], ref), trio(m["G"]["DR_at"], ref)),
             ("КУ по обеим поляризациям в зените, %s, дБи" % ref_txt(ref), trio(b["G"]["Gtot_at"], ref),
              trio(m["G"]["Gtot_at"], ref)),
             ("КНД по обеим поляризациям D в зените, %s, дБи" % ref_txt(ref), trio(b["G"].get("Dtot_at"), ref),
              trio(m["G"].get("Dtot_at"), ref)),
             ("Полный КПД, %s" % ref_txt(ref), trio(b["G"]["eff_at"], ref), trio(m["G"]["eff_at"], ref)),
             ("2θ₀,₅р правой КП на %s ГГц, φ = 0° / 90°" % fc(f0, 2), beams_txt(b, f0), beams_txt(m, f0)),
             ("2θ₀,₅р суммы правой и левой КП на %s ГГц, φ = 0° / 90°" % fc(f0, 2), sum_beams_txt(b, f0),
              sum_beams_txt(m, f0))]
    if m["DN"]["fb_db"] or b["DN"]["fb_db"]:
        rows.append(("Зенит к надиру (полная мощность) на %s ГГц, дБ" % fc(f0, 2),
                     fcn((b["DN"]["fb_db"] or {}).get(fk(f0)), 1), fcn((m["DN"]["fb_db"] or {}).get(fk(f0)), 1)))
    if k == "pol":
        rows.append(("Ось поляризации τ в зените, %s (от оси x к оси y)" % ref_txt(ref), tau_txt(b, ref),
                     tau_txt(m, ref)))
    return rows


def calc_line(it):
    """«Расчёт с МП: мелкая сетка (...), 24.11.2026, 2,0-2,9 ГГц. Без МП: ...»."""
    a, b = it["mp"]["calc"], it["base"]["calc"]
    return "Расчёт с МП: %s, %s, %s. Без МП: %s, %s, %s." % (a["text"], a["date"], a["range_text"], b["text"],
                                                              b["date"], b["range_text"])


def conclusion(it):
    """Вывод по расчёту: свойство (что улучшено), попутно лучше, сохранено, хуже, чем у патча, чувствительность к
    допускам. Все фразы из pkg_mpdata.verdict (одни с листами), здесь только пояснения по виду МП."""
    m, b, k, f0 = it["mp"], it["base"], it["kind"], it["f0"]
    f0s = fc(f0, 2)
    v = it["verdict"]
    out = []
    head = "Вывод по расчёту: свойство «%s» %s." % (it["kind_ru"] or it["title"], v.get("status_text") or
                                                    D.VERDICT_WORDS.get(v["status"] or "", "не оценивалось"))
    out.append(head)
    if v.get("text"):
        out.append("Свойство: %s." % v["text"])
    s = []
    if k == "gain":
        s.append("2θ₀,₅р правой КП в сечениях φ = 0° / 90° %s против %s" % (beams_txt(m, f0), beams_txt(b, f0)))
    elif k == "pol":
        taus = [x for x in (m["pol"]["tau_at"].get(fk(q)) for q in it["ref_freqs"]) if x is not None]
        if taus:
            s.append("большая ось эллипса поляризации под углом от %s до %s° к оси x" % (fc(min(taus), 0),
                                                                                         fc(max(taus), 0)))
        s.append("КУ по правой КП G_R на %s ГГц %s дБи против %s дБи у патча, это не потеря усиления, а переход "
                 "мощности в линейную поляризацию (КУ по обеим поляризациям в строках таблицы)" % (
                     f0s, g_at(m, "GR_at", f0), g_at(b, "GR_at", f0)))
        if (m["G"].get("Dtot_at") or {}).get(fk(f0)) is not None:
            s.append("направленность при этом выросла: КНД по обеим поляризациям D %s дБи против %s дБи у патча, луч "
                     "суммы правой и левой КП %s против %s, а D_R и 2θ₀,₅р правой КП относятся только к приёму на "
                     "антенну с правой КП" % (g_at(m, "Dtot_at", f0), g_at(b, "Dtot_at", f0), sum_beams_txt(m, f0),
                                              sum_beams_txt(b, f0)))
    elif k == "tune":
        fa, fb = m["KE"]["axis_max"]["f"], b["KE"]["axis_max"]["f"]
        s.append("максимум КЭ на оси на %s МГц против %s МГц (сдвиг %s МГц)" % (fmhz(fa), fmhz(fb),
                                                                              D.sgn_int(1000 * (fa - fb))))
    if s:
        out.append("Подробно: %s." % ", ".join(s))
    elif k == "wide" and v.get("detail"):
        # из чего состоит расширение полосы: подъём K_стU между двумя минимумами и сдвиг каждого края (из данных)
        out.append("Подробно: %s." % D._join_sent(v["detail"]))
    for hd, lst in D.verdict_parts(v):
        out.append("%s: %s." % (hd, D._join_sent(lst)))
    return out


def sec_chars(ch):
    items = ch["items"]
    P = D.ms_full({})
    cav = D.mesh_caveat(ch)
    rule = D.mark_rule(items, colors=False)              # одно правило оценки строк со сводным и наглядным листами
    L = ["3. ХАРАКТЕРИСТИКИ (РАСЧЁТ)"]
    L += para("CST Studio Suite 2026, временная область, гексаэдральная сетка (%s, подробно у каждого расчёта ниже). "
              "Модель патча: %s, две платы FR4 %s мм, воздух %s мм, патч %s×%s мм со срезанными углами "
              "%s мм, ёмкостный диск ⌀%s мм, центральная закоротка, фланец SMA %s мм и кабель %s мм. FR4 ε %s, "
              "tg δ %s. Полоса это участок всего диапазона расчёта (он указан у каждого расчёта ниже), содержащий "
              "f₀, края по интерполяции пересечения порога. Если такого участка нет, пишется «нет», ближайший участок "
              "и перекрытие условия с рабочей полосой. Ширина полосы в МГц это разность её напечатанных краёв (края "
              "округлены до 1 МГц), в процентах она дана от средней частоты полосы. Совместная "
              "полоса это участок с f₀, где одновременно K_стU ≤ 1,4 и КЭ на оси ≥ 0,7, то есть где антенна сразу и "
              "согласована, и излучает круговую поляризацию. Минимумы "
              "K_стU ищутся во всём диапазоне расчёта, минимумы с K_стU больше %s (сильное рассогласование) не "
              "приводятся. Наибольший K_стU в рабочей полосе по точкам внутри неё и значениям на её краях. КЭ на оси "
              "и худший КЭ в конусе 45° даны по зондам дальнего поля (худший это минимум по 8 азимутам при θ = 45°, а "
              "у поляризационной МП, цель которой линейная поляризация, худшим считается наибольший |КЭ| по тем же "
              "азимутам). G_R это реализованный КУ по правой КП (учтены потери в FR4 и рассогласование), D_R = G_R / "
              "полный КПД, D это то же для КУ по обеим поляризациям. 2θ₀,₅р это ширина главного лепестка по уровню "
              "-3 дБ, она дана для правой КП и для суммы правой и левой КП (сумму измеряют в опыте 4 линейной "
              "антенной при двух её положениях). Ось поляризации τ это угол "
              "большой оси эллипса поляризации в зените, при |КЭ| больше %s она не определена (эллипс почти круг). "
              "В выводах по расчёту характеристика названа сохранённой, если её отличие от патча не больше порога: "
              "%s. Отличие больше порога названо в пунктах «лучше, чем у патча» или «хуже, чем у "
              "патча». Не оцениваются величины, у которых «лучше» и «хуже» не определены: %s. %s. %s. Это же правило и "
              "те же оценки у окраски сводного и наглядного листов.%s" % (
                  D.mesh_text(ch, word=False), ch.get("patch_model") or D.PATCH_MODEL,
                  fg(P["hb"]), fg(P["ga"]), fg(P["Lx"]), fg(P["Ly"]), fg(P["c"]), fg(2 * P["rd"]), fg(P["fl"]),
                  fg(P["Lcx"]), fc(P["eps"], 1), fc(P["tand"], 3), fc(D.MIN_SHOW_K, 0), fc(D.TAU_KE_MAX, 1),
                  rule["thr"], rule["skip"], rule["minima"], rule["three"], (" " + cav + ".") if cav else ""))
    L.append("")
    for n, it in enumerate(items):
        bs = boards_of(it)
        des = ("платы %s" % D.join_and(["%s (%s)" % (b.get("designation") or "-", b["name"]) for b in bs])) \
            if len(bs) > 1 else ("плата %s" % (it["designation"] or "-"))
        L.append("3.%d %s, %s" % (n + 1, it["label"], des))
        L += para(calc_line(it), indent=4)
        rows = [("", "без МП", "с %s" % it["key"])] + run_rows(it)
        L += ttable(rows, (W_LABEL, W_COL, W_COL), indent=4)
        cl = conclusion(it)
        L += para(cl[0], indent=4)
        for x in cl[1:]:
            L += para(x, indent=6)
        L.append("")
    mn = minima_note(ch)
    if mn:
        L += mn + [""]
    if any("н/д" in ln for ln in L):
        L += para("Пометка н/д означает, что для этой величины нет данных расчёта (на этой частоте нет монитора "
                  "дальнего поля или нет сечений ДН ниже горизонта).")
    part = [it["key"] for it in items if not it["mp"]["DN"]["full"]]
    if not ch["base"]["chars"]["DN"]["full"]:
        part.append("патча без МП")
    if not part:
        L += para("ДН рассчитаны в сечениях φ = 0, 45, 90 и 135° по θ от -180 до 180°, на графиках сечения φ = 0° и "
                  "90°.")
    elif len(part) == len(items) + 1:
        L += para("ДН в расчёте выгружены только для верхней полусферы (θ от 0 до 90°), поэтому на графиках ДН "
                  "область |θ| > 90° заштрихована, уровень заднего излучения в паспорте не приводится.")
    else:
        L += para("ДН %s выгружены только для верхней полусферы (θ от 0 до 90°), на их графиках область |θ| > 90° "
                  "заштрихована. Остальные ДН рассчитаны в сечениях φ = 0, 45, 90 и 135° по θ от -180 до 180°, на "
                  "графиках сечения φ = 0° и 90°." % ", ".join(("с " + p) if p.startswith("МП") else p for p in part))
    L.append("")
    return L


MARK_WORDS = "у ключа антенны, вершиной к краю платы со стороны ключа (+y)"    # одна формулировка во всех документах
NEAR_K = D.TOL_NEAR_K     # отклонения, при которых до требования K_стU остаётся меньше этого, названы в разделе
#                           допусков (одно правило с методическими указаниями: pkg_mpdata.tol_margin)


def board_orient(b, two, pos=None):
    """Ориентация одной платы: сторона колец, ключ или метка, что меняет поворот на 90°."""
    nm = ("%s плата %s" % (cap(b["name"]), b.get("designation") or "")).strip() if two else "Плата"
    if pos and two:
        nm += " (поз. %s)" % pos
    t = "%s кольцами %s" % (nm, "вверх (от патча)" if b["side"] > 0 else "вниз (к патчу)")
    if b["key"]["use"] and D.key_shift(b):       # ключ смещён вдоль кромки: рядом с ключом платы патча, не над ним
        t += (", ключевое отверстие ⌀%s платы рядом с ключом платы патча: у этой платы ключ %s, его ось в точке "
              "(%s; %s) от центра платы, потому что над ключом платы патча проходит медь колец" % (
                  fg(b["key"]["d"]), D.key_shift_words(b, "ключа платы патча"), fg(b["key"]["xy"][0]),
                  fg(b["key"]["xy"][1])))
    elif b["key"]["use"]:
        t += ", ключевое отверстие ⌀%s платы над ключом платы патча" % fg(b["key"]["d"])
    elif b["sym90"]:
        t += ", ключевого отверстия нет (кольца рядом с его местом)"
    else:
        side = (b["mark"] or {}).get("side", 1)
        t += ", ключевого отверстия нет, метку ориентации (треугольник на стороне %s) расположить %s" % (
            "колец" if side == 1 else "без колец", MARK_WORDS)
    if b["sym90"] and b["key"]["use"]:
        t += " (рисунок при повороте на 90° не меняется, поворот на свойство МП не влияет)"
    elif b["sym90"]:
        t += ". Рисунок не меняется при повороте на 90°, плату можно ставить любой стороной к ключу"
    else:
        lp = b.get("loop")
        if lp:
            what = "петля должна идти %s" % D.LOOP_ALONG.get(lp["along"], "")
        elif b.get("n_corner"):
            what = "убранные угловые кольца должны стоять %s" % ("по диагонали срезов патча" if b["same_diag"] else
                                                                 "по другой диагонали, чем срезы патча")
        else:
            what = "рисунок колец привязан к срезанным углам патча"
        t += ". Плату НЕ ПОВОРАЧИВАТЬ на 90°, %s, иначе свойство МП не сохраняется" % what
    return t


def orient_text(it, kh, rows_p):
    m = it["mount"]
    bs = boards_of(it)
    sp = ("втулки " + m["spacer_short"]) if m["spacer"] else "втулок нет (плата МП лежит на плате патча)"
    fs = m.get("fast_short") or ("винт " + m["screw_short"])
    t = "%s (%s). %s, %s, %s. " % (it["key"], item_pos(it, rows_p), cap(sp), fs, m.get("engage_text") or "")
    t += ". ".join(board_orient(b, len(bs) > 1, board_posn(it, b, rows_p)) for b in bs)
    if it["kind"] == "pol":
        tau = it["mp"]["pol"]["tau_at"].get(fk(it["f0"]))
        if tau is not None:
            t += ". Плоскость поляризации на %s ГГц под углом %s° к оси x" % (fc(it["f0"], 2), fc(tau, 0))
    return t + "."


def sec_assembly(ch):
    items = ch["items"]
    kh = D.key_hole()
    P = D.ms_full({})
    two = [it["key"] for it in items if it.get("two_layer")]
    L = ["4. СБОРКА И ОРИЕНТАЦИЯ"]
    L += para("Оси антенны: x от центра патча к штырю питания (питание в точке x = %s мм), y к ключевому отверстию "
              "⌀%s платы патча в точке (%s; %s), z от земли к патчу. Стойки по углам в точках (±%s; ±%s)." % (
                  fg(P["xf"]), fg(kh["key_d"]), fg(kh["key"][0]), fg(kh["key"][1]), fg(kh["corner"]),
                  fg(kh["corner"])))
    rows_p = D.parts_of(ch)
    studs = [it for it in items if it["mount"].get("fastener") == "stud"]
    screws = [it for it in items if it["mount"].get("fastener") != "stud"]
    ks = lambda lst: D.join_and([it["key"] for it in lst])                               # noqa: E731
    steps = ["Антенну %s (поз. 1) не разбирать. Вывернуть 4 верхних полиамидных винта М2,5 платы патча и сохранить "
             "их для работы без МП. Нижние винты не трогать." % ch["patch"]]
    steps.append(D.depth_check_text(bool(studs)) + ".")
    if studs:
        steps.append("%s ввернуть 4 шпильки через угловые отверстия платы патча в стойки антенны на %d оборота после "
                     "захода резьбы (%s мм, не больше %s мм), без усилия." % (
                         ("У %s затем" % ks(studs)) if screws else "Затем", D.STUD_TURNS, fc(D.ENGAGE_STUD, 1),
                         fc(D.ENGAGE_MAX, 1)))
    if studs and not screws:
        steps.append("На каждую шпильку надеть до упора в плату патча полиамидные втулки ⌀5/⌀2,7 мм длиной, указанной "
                     "ниже для выбранной МП.")
    else:
        steps.append("На каждое угловое отверстие платы патча над стойкой%s поставить полиамидные втулки ⌀5/⌀2,7 мм "
                     "длиной, указанной ниже для выбранной МП (если втулок на стойку несколько, поставить их друг на "
                     "друга)." % (" (у МП со шпильками на шпильки)" if studs else ""))
    steps.append("Положить плату МП так, как указано для неё ниже, отверстия платы над втулками, %s." % board_fit(ch))
    if two:
        three = [it["key"] for it in items if len(it.get("boards") or []) > 2]
        steps.append("%s сначала положить нижнюю плату, затем на её угловые отверстия поставить втулки между "
                     "платами и положить следующую плату, отверстия каждой платы над отверстиями платы под ней%s." %
                     ("У каждой МП" if len(two) == len(items) and len(items) > 1 else "У %s" % D.join_and(two),
                      (". У %s так ставятся три платы подряд: нижняя, средняя, верхняя" % D.join_and(three))
                      if three else ""))
    if screws:
        sc_two = any(it.get("two_layer") for it in screws)
        steps.append("%sропустить через плат%s МП, втулки и плату патча полиамидный винт М2,5 указанной ниже длины и "
                     "ввернуть в стойку антенны до прилегания головки, без усилия." % (
                         ("У %s п" % ks(screws)) if studs else "П", "ы" if sc_two else "у"))
    if studs:
        ov = [float(it["mount"].get("stud_over") or D.STUD_OVER) for it in studs]
        ov_t = fc(min(ov), 1) if max(ov) - min(ov) < 0.05 else "%s...%s" % (fc(min(ov), 1), fc(max(ov), 1))
        steps.append("%sавернуть на шпильки полиамидные гайки М2,5 до прилегания, без усилия, конец шпильки выходит "
                     "из гайки примерно на %s мм." % (("У %s н" % ks(studs)) if screws else "Н", ov_t))
    # высоты плат после сборки (замечание контроля): высота платы над платой патча накопительная, допуск каждой платы
    # по посчитанным отклонениям её высоты (поле tol набора, раздел 5), а не одно число в коде
    hts = [(it["key"], [float(b["gm"]) for b in boards_of(it) if b.get("gm") is not None]) for it in items]
    hts = [(k, h) for k, h in hts if h]
    if hts and hasattr(D, "height_check_text"):
        tol_w, ref_w = "", ""
        if hasattr(D, "height_tols"):
            ents = [(it["key"], [b.get("name") or "" for b in boards_of(it)],
                     D.height_tols(it.get("tol"), [b.get("name") or "" for b in boards_of(it)])) for it in items]
            tol_w = D.height_tol_words(ents, ex_lead="не больше ")
            if any(D.H_TOL_LABEL.match(str(t.get("label") or "")) and not t.get("missing")
                   for it in items for t in it.get("tol") or []):
                ref_w = "(такие отклонения высот посчитаны в разделе%s5)" % NB
        hc = D.height_check_text("(по низу каждой платы снизу вверх %s, как в разделе 2)" % ", ".join(
            "у %s %s мм" % (k, " / ".join(fg(x) for x in h)) for k, h in hts), tol_w, ref_w)
        steps.append(cap(hc) + ".")
    steps += ["Металлический крепёж не применять, он искажает поле. Ввинчивание в стойку %s...%s мм, у каждой МП "
              "указано ниже." % (fc(D.ENGAGE_MIN, 1), fc(D.ENGAGE_MAX, 1)),
              "Для замены МП %s, снять платы и втулки. Для работы без МП вернуть на место исходные верхние винты "
              "платы патча." % ("вывернуть 4 винта" if not studs else "снять гайки и вывернуть шпильки"
                                if not screws else "вывернуть винты (у МП со шпильками снять гайки и вывернуть "
                                                   "шпильки)")]
    for n, s in enumerate(steps, 1):
        L += para("%d) %s" % (n, s), 4)
    for it in items:
        L += para(orient_text(it, kh, rows_p), indent=4)
    if studs:
        L += para("Если шпилек нет, %s собирают на колонках из стоек по допустимой замене (раздел 2): колонку "
                  "собирают снизу вверх, кладя платы по ходу сборки, ориентация плат та же." % (
                      "МП" if len(studs) == len(items) else ks(studs)), indent=4)
    L += para("Перевёрнутая плата (кольцами к патчу) меняет зазор на толщину платы и сдвигает характеристики. "
              "Зазоры между медью патча и платами МП задаются только втулками (в допустимой замене стойками), "
              "прокладки и шайбы не добавлять.")
    return L + [""]


def _tol_cols(kind):
    """Столбцы таблицы допусков по виду МП: [(заголовок, ширина, функция(строка tol_chars, опорные, f0))]. У каждой МП
    показано её свойство и то, что должно сохраниться."""
    def mhz(v):
        return ("%d МГц" % v) if v is not None else "нет"

    def kmin(t, ref, f0):
        ms = t.get("K_minima") or []
        return " и ".join(fmhz(x["f"]) for x in ms) if ms else "нет"

    def kerng(t, ref, f0):
        r = t.get("KE_axis_range")
        return "н/д" if not r else "%s...%s" % (fc(r[0], 2), fc(r[1], 2))
    cols = [("Вариант", 38, None), ("K_стU макс.", 7, lambda t, ref, f0: fc(t["K_max"]["K"], 2))]
    if kind == "wide":
        # между двумя минимумами K_стU поднимается («горб»): пока он не выше 1,4, полоса K_стU ≤ 1,4 не рвётся
        cols = [("Вариант", 30, None), cols[1],
                ("K_стU между мин.", 7, lambda t, ref, f0: fcn((t.get("K_hump") or {}).get("K"), 2))]
    if kind == "pol":
        cols += [("КЭ на оси на опорных частотах", 18, lambda t, ref, f0: trio(t["KE_axis_at"], ref)),
                 ("КЭ на оси в полосе", 11, kerng),
                 ("Мин. K_стU, МГц", 9, kmin),
                 ("Полоса K_стU ≤ 1,4", 9, lambda t, ref, f0: mhz(t.get("K_band_14")))]
    elif kind == "wide":
        # свойство широкополосной МП это полоса согласования (полосы K_стU ≤ 1,4 и ≤ 2), сохраниться должна круговая
        # поляризация на оси (КЭ на опорных частотах и полоса КЭ ≥ 0,7)
        cols += [("Полоса K_стU ≤ 1,4", 11, lambda t, ref, f0: mhz(t.get("K_band_14"))),
                 ("Полоса K_стU ≤ 2", 9, lambda t, ref, f0: mhz(t.get("K_band_20"))),
                 ("КЭ на оси на опорных частотах", 18, lambda t, ref, f0: trio(t["KE_axis_at"], ref)),
                 ("КЭ ≥ 0,7 на оси", 9, lambda t, ref, f0: mhz(t.get("KE_band_axis"))),
                 ("G_R, дБи", 6, lambda t, ref, f0: fcn(t.get("GR_f0"), 2))]
    else:
        cols += [("КЭ на оси на опорных частотах", 18, lambda t, ref, f0: trio(t["KE_axis_at"], ref)),
                 ("КЭ ≥ 0,7 на оси", 9, lambda t, ref, f0: mhz(t.get("KE_band_axis"))),
                 ("Мин. K_стU, МГц", 12, kmin),
                 ("G_R, дБи", 6, lambda t, ref, f0: fcn(t.get("GR_f0"), 2))]
    return cols


def _tol_self(it):
    """Номинал паспорта в виде строки tol_chars (те же поля), чтобы таблица строилась одной функцией."""
    m = it["mp"]
    E = m.get("KE") or {}
    return dict(mesh=m["calc"]["mesh"], K_max=m["K"]["max_band"], KE_axis_at=E.get("axis_at") or {},
                KE_band_axis=(E.get("band_axis_0.7") or {}).get("mhz"), KE_cone_min=E.get("cone_min_band"),
                KE_max=dict(f=(E.get("axis_max") or {}).get("f")), GR_f0=m["G"]["GR_at"].get(fk(it["f0"])),
                K_band_14=(m["K"].get("band_1.4") or {}).get("mhz"), K_minima=m["K"].get("minima") or [],
                K_hump=m["K"].get("hump"),
                K_band_20=(m["K"].get("band_2.0") or {}).get("mhz"),
                joint=(m.get("joint") or {}).get("mhz"), KE_axis_range=E.get("axis_range_band"))


def sec_tol(ch):
    items = ch["items"]
    L = ["5. ЧУВСТВИТЕЛЬНОСТЬ К ДОПУСКАМ"]
    if not any(it["tol"] for it in items):
        L += para("Расчёт допусков не проводился.")
        return L + [""]
    L += para("K_стU макс. взят в рабочей полосе, полосы по общему правилу (участок, содержащий f₀), минимумы K_стU "
              "во всём диапазоне расчёта, G_R на f₀. У каждой МП в таблице её свойство и то, что должно сохраниться.")
    L.append("")
    for it in items:
        if not it["tol"]:
            continue
        L.append("  %s, номинал и отклонения" % it["label"])
        ref, f0 = it["ref_freqs"], it["f0"]
        cols = _tol_cols(it["kind"])
        nom = _tol_self(it)
        nm_mesh = nom["mesh"]

        def line(label, t):
            return tuple([label] + [fn(t, ref, f0) for _, _, fn in cols[1:]])
        rows = [tuple(c[0] for c in cols), line("номинал (%s сетка)" % nm_mesh, nom)]
        tn = it.get("tol_nom")
        tn = tn if (tn and not tn.get("missing")) else None
        mns = [x for x in it.get("mesh_noms") or [] if not x.get("missing")]
        for mn_ in mns:                                   # номинал на промежуточной сетке (проверка сходимости)
            rows.append(line("номинал (%s сетка)" % mn_["mesh"], mn_))
        if tn:
            rows.append(line("номинал (%s сетка)" % tn["mesh"], tn))
        for t in it["tol"]:
            if t.get("missing"):
                rows.append(tuple(["%s: нет данных расчёта" % (t["label"] or "отклонение")] + [""] * (len(cols) - 1)))
                continue
            rows.append(line("%s (%s сетка)" % (t["label"], t["mesh"]), t))
        L += ttable(rows, tuple(c[1] for c in cols), indent=4)
        ok = [t for t in it["tol"] if not t.get("missing")]
        tm = sorted({t["mesh"] for t in ok})
        r2 = lambda v: round(float(v), 2)                                           # noqa: E731
        # разности считаются по округлённым значениям таблицы, чтобы текст сходился со строками над ним
        if tm and tm != [nm_mesh]:
            mp_ = lambda s_: MESH_PREP.get(s_, s_)                                   # noqa: E731
            if tn:
                # величина полосы, по которой сравнивают: у каждой МП своя (у поляризационной полоса K_стU ≤ 1,4)
                key = "KE_band_axis" if it["kind"] not in ("pol", "wide") else "K_band_14"
                kname = {"KE_band_axis": "полосе КЭ ≥ 0,7 на оси", "K_band_14": "полосе K_стU ≤ 1,4"}.get(key)
                parts_n, parts_t = [], []
                if key and None not in (nom.get(key), tn.get(key)):
                    parts_n.append("%d МГц по %s" % (abs(nom[key] - tn[key]), kname))
                    vv = [t[key] for t in ok if t.get(key) is not None]
                    if vv:                               # величина названа, рядом сами значения таблицы и номинал
                        parts_t.append("%d МГц по %s (%s МГц при номинале %d МГц)" % (
                            max(abs(v_ - tn[key]) for v_ in vv), kname,
                            ("%d" % vv[0]) if min(vv) == max(vv) else "%d-%d" % (min(vv), max(vv)), tn[key]))
                parts_n.append("%s по K_стU макс." % fc(abs(r2(nom["K_max"]["K"]) - r2(tn["K_max"]["K"])), 2))
                dk = [abs(r2(t["K_max"]["K"]) - r2(tn["K_max"]["K"])) for t in ok]
                if dk:
                    parts_t.append("%s по K_стU макс." % fc(max(dk), 2))
                L += para("Отклонения посчитаны на %s сетке, номинал на %s. Отклонения сравнивают с номиналом на той "
                          "же сетке (строка «номинал (%s сетка)»). Номиналы на этих двух сетках различаются на %s, "
                          "отклонения от номинала на той же сетке до %s (разности по значениям таблицы)." % (
                              " и ".join(mp_(s_) for s_ in tm), mp_(nm_mesh), tn["mesh"], " и на ".join(parts_n),
                              " и до ".join(parts_t)), 4)
                for mn_ in mns:                           # третья сетка: сошёлся ли номинал паспорта
                    pn_ = []
                    if key and None not in (nom.get(key), mn_.get(key)):
                        pn_.append("%d МГц по %s" % (abs(nom[key] - mn_[key]), kname))
                    pn_.append("%s по K_стU макс." % fc(abs(r2(nom["K_max"]["K"]) - r2(mn_["K_max"]["K"])), 2))
                    L += para("Сходимость по сетке: номинал на %s сетке (строка таблицы) отличается от номинала на %s "
                              "всего на %s, то есть на %s сетке решение сошлось. %s сетка даёт заметно большее "
                              "расхождение, поэтому по строкам отклонений судят о том, в какую сторону и насколько "
                              "сильно влияет каждое отклонение, а не о точных значениях." % (
                                  mp_(mn_["mesh"]), mp_(nm_mesh), " и на ".join(pn_), mp_(nm_mesh),
                                  cap(tn["mesh"])), 4)
            else:
                L += para("Номинал посчитан на %s сетке, отклонения на %s, поэтому разность строк включает и "
                          "влияние сетки." % (mp_(nm_mesh), " и ".join(mp_(s_) for s_ in tm)), 4)
            # сходимость по сетке: если номиналы на двух сетках расходятся сильнее, чем сами отклонения, и
            # расчёта на промежуточной сетке нет, это сказано прямо (числа таблицы показывают знак и порядок влияния)
            if tn and dk:
                dn_ = abs(r2(nom["K_max"]["K"]) - r2(tn["K_max"]["K"]))
                between = {"грубая": ["мелкая"], "мелкая": []}.get(tn["mesh"], [])
                have = set(it.get("meshes") or [])
                if dn_ > max(dk) + 1e-9 and between and not (set(between) & have):
                    L += para("Номиналы на двух сетках расходятся по K_стU макс. сильнее (%s), чем номинал и отклонения "
                              "на одной сетке (до %s), а расчёта на промежуточной %s сетке для этой МП нет. Поэтому "
                              "сходимость по сетке для неё не подтверждена, и таблица показывает, в какую сторону и "
                              "насколько сильно влияет каждое отклонение, а не точные значения характеристик." % (
                                  fc(dn_, 2), fc(max(dk), 2), mp_(between[0])), 4)
        sens = (it.get("verdict") or {}).get("sens") or []
        if sens:
            L += para("Чувствительность: %s." % D._join_sent(sens), 4)
        elif ok:
            # наименьший запас называется прямо: студент увидит на образце значение у самой границы
            mg = D.tol_margin(ok)                # одно правило запаса с методическими указаниями
            req, tw, kw = mg["req"], mg["worst"], mg["kw"]
            if kw > req + 1e-9:                  # до сотых равно требованию, в третьем знаке выше
                L += para("Ни одно из посчитанных отклонений не снимает свойство МП, наибольший K_стU в рабочей "
                          "полосе с округлением до сотых не выше %s." % fc(req, 1), 4)
            else:
                L += para("Ни одно из посчитанных отклонений не выводит наибольший K_стU в рабочей полосе за %s и не "
                          "снимает свойство МП." % fc(req, 1), 4)
            notes = []
            lv, near = mg["over"], mg["near"]
            k3 = lambda t_: "«%s» (%s, до округления %s)" % (t_["label"], fc(t_["K_max"]["K"], 2),      # noqa: E731
                                                            fc(t_["K_max"]["K"], 3))
            if lv:                               # все отклонения с превышением в третьем знаке, а не одно худшее
                notes.append("при %s %s наибольший K_стU в рабочей полосе формально выше требования %s, но только в "
                             "третьем знаке (превышение не больше %s)" % (
                                 "отклонении" if len(lv) == 1 else "отклонениях", D.join_and([k3(t_) for t_ in lv]),
                                 fc(req, 1), fc(kw - req, 3)))
            if len(near) == 1:
                notes.append("при отклонении %s запас до требования %s всего %s" % (
                    k3(near[0]), fc(req, 1), fc(req - float(near[0]["K_max"]["K"]), 3)))
            elif near:
                notes.append("при отклонениях %s запас до требования %s меньше %s" % (
                    D.join_and([k3(t_) for t_ in near]), fc(req, 1), fc(NEAR_K, 2)))
            if it["kind"] == "wide":
                b0, b1 = D.rhu(it["band"][0] * 1000), D.rhu(it["band"][1] * 1000)
                segs = [(t_, t_.get("K_band_14_seg")) for t_ in ok if t_.get("K_band_14_seg")]
                if segs:
                    tl, sl = min(segs, key=lambda p_: b0 - p_[1][0])
                    if b0 - sl[0] < 5:
                        notes.append("при отклонении «%s» полоса K_стU ≤ 1,4 начинается на %d МГц, запас до нижнего "
                                     "края рабочей полосы %d МГц" % (tl["label"], sl[0], b0 - sl[0]))
                    tu, su = min(segs, key=lambda p_: p_[1][1] - b1)
                    if su[1] - b1 < 5:
                        notes.append("при отклонении «%s» полоса K_стU ≤ 1,4 кончается на %d МГц, запас до верхнего "
                                     "края рабочей полосы %d МГц" % (tu["label"], su[1], su[1] - b1))
            if notes:
                L += para("%s: %s. Поэтому у изготовленного образца значение у самой границы (например, "
                          "K_стU около %s на краю рабочей полосы) лежит в пределах допусков." % (
                              "У границы требования" if lv else "Наименьший запас", D._join_sent(notes), fc(req, 1)), 4)
        if it["kind"] == "wide" and ok:              # подъём K_стU между двумя минимумами: цела ли полоса K_стU ≤ 1,4
            hh = [(D.wide_hump({"hump": t_.get("K_hump")}), t_) for t_ in ok]
            hh = [(h_, t_) for h_, t_ in hh if h_]
            hn = D.wide_hump({"hump": (tn or nom).get("K_hump")})
            req_ = fc(D.KEEP["k_req"], 1)
            if hh and hn:
                good_ = [(h_, t_) for h_, t_ in hh if h_["ok"]]
                brk_ = [(h_, t_) for h_, t_ in hh if not h_["ok"]]
                nomw = "у номинала%s %s" % (" на той же сетке" if tn else "", fc(hn["K"], 2))
                if not brk_:
                    hw, tw_ = max(good_, key=lambda p_: p_[0]["raw"])
                    L += para("Подъём K_стU между двумя минимумами (столбец «K_стU между мин.») при отклонениях не "
                              "выше %s (отклонение «%s»), %s. Запас до %s не меньше %s, полоса K_стU ≤ %s ни при одном "
                              "из посчитанных отклонений не рвётся.%s" % (
                                  fc(hw["K"], 2), tw_["label"], nomw, req_, fc(hw["margin"], 2), req_,
                                  (" Отклонения без данных расчёта в эту оценку не входят." if len(ok) < len(it["tol"])
                                   else "")), 4)
                else:
                    L += para("Подъём K_стU между двумя минимумами (столбец «K_стU между мин.») выше %s при %s %s, %s. "
                              "При этих отклонениях полоса K_стU ≤ %s по правилу участка с f₀ обрывается у подъёма.%s" % (
                                  req_, "отклонении" if len(brk_) == 1 else "отклонениях",
                                  D.join_and(["«%s» (%s на %s МГц)" % (t_["label"], fc(h_["K"], 2), fmhz(h_["f"]))
                                              for h_, t_ in brk_]), nomw, req_,
                                  (" При остальных отклонениях подъём не выше %s." % fc(
                                      max(h_["K"] for h_, _ in good_), 2)) if good_ else ""), 4)
        if it["kind"] == "pol" and ok:               # свойство при отклонениях: наибольший |КЭ| на оси в рабочей полосе
            rr = [(max(abs(float(a_)) for a_ in t_["KE_axis_range"]), t_["label"]) for t_ in ok
                  if t_.get("KE_axis_range")]
            nr = (tn or nom).get("KE_axis_range")
            if rr and nr:
                wv, wl = max(rr)
                lin = D.VERDICT["pol_lin"][0]
                L += para("Наибольший |КЭ| на оси в рабочей полосе при отклонениях не больше %s (отклонение «%s»), у "
                          "номинала%s %s. %s" % (
                              fc(wv, 2), wl, " на той же сетке" if tn else "",
                              fc(max(abs(float(a_)) for a_ in nr), 2),
                              ("Поляризация остаётся почти линейной (|КЭ| не больше %s)." % fc(lin, 1))
                              if wv <= lin + 1e-9 else
                              ("Это больше %s, поляризация при этом отклонении уже не почти линейная." % fc(lin, 1))), 4)
        L.append("")
    return L


def far_zone(ch):
    """Дальняя зона опыта 2: R >= 2(L1 + L2)²/λ и R >= 10λ (условие r >> λ)."""
    items = ch["items"]
    P = D.ms_full({})
    side = max([float(P["G"])] + [b["Sm"] for it in items for b in boards_of(it)])
    tops = [float(b["gm"]) + float(b["tm"]) for it in items for b in boards_of(it)]
    height = float(P["h"]) + float(P["tcu"]) + (max(tops) if tops else 0.0)   # от меди земли до верха верхней платы
    L1 = math.sqrt(2 * side * side + height * height)                         # как в методических указаниях
    fl = min([ch["base"]["band"][0]] + [it["band"][0] for it in items])
    fh = max([ch["base"]["band"][1]] + [it["band"][1] for it in items])
    lam_lo, lam_hi = C_MMGHZ / fh, C_MMGHZ / fl                  # наименьшая и наибольшая длина волны
    lam0 = C_MMGHZ / ch["base"]["f0"]
    aux = [("полуволнового диполя (%s)" % nb("L₂ ≈ %s мм" % fc(lam0 / 2, 0)), lam0 / 2),
           ("рупора с раскрывом 150 мм", 150.0), ("рупора с раскрывом 250 мм", 250.0)]
    r_aux = [(nm, L2, 2 * (L1 + L2) ** 2 / lam_lo) for nm, L2 in aux]
    r10 = 10 * lam_hi
    horn = 150.0                                 # вспомогательный и эталонный рупоры наименьшего раскрыва
    r_rec = max(2 * (max(L1, horn) + horn) ** 2 / lam_lo, r10)
    return dict(side=side, height=height, L1=L1, lam_lo=lam_lo, lam_hi=lam_hi, r_aux=r_aux, r10=r10, fl=fl, fh=fh,
                r_rec=r_rec, horn=horn)


def sec_lab(ch):
    items, base = ch["items"], ch["base"]
    ref0 = base["ref_freqs"]
    same_ref = all(it["ref_freqs"] == ref0 for it in items)
    runs = [("без МП", base["chars"], ref0)] + [("с %s" % it["key"], it["mp"], it["ref_freqs"]) for it in items]
    kinds = {"с %s" % it["key"]: it["kind"] for it in items}
    lab_ref = "методических указаниях (папка 05_Лабораторная_работа)"

    def tri(dct, ref, nd=2):
        s = trio(dct, ref, nd)
        return s if same_ref else "%s (%s)" % (s, ref_txt(ref))
    L = ["6. ЛАБОРАТОРНАЯ РАБОТА: ЧТО ИЗМЕРЯТЬ"]
    L += para("Исследуемая антенна: патч без МП, затем патч с каждой МП по очереди. Результаты сравнивать с "
              "разделом 3 и графиками в 04_Характеристики (сводный лист Сводный_лист_МП.png). Расчёт сделан для "
              "модели патча: %s. Поэтому абсолютные числа у образца могут отличаться от расчётных, сравнивать нужно "
              "прежде всего изменение от МП: что стало с полосой, минимумом, КЭ и КУ по сравнению с тем же образцом "
              "без МП." % (ch.get("patch_model") or D.PATCH_MODEL))
    L.append("")
    L.append("  Опыт 1. K_стU векторным анализатором цепей")
    L += para("Калибровка на конце измерительного кабеля методом КЗ, холостой ход, согласованная нагрузка (плоскость "
              "калибровки у разъёма антенны). Снять K_стU в %s ГГц (весь диапазон расчёта всех МП), найти полосы "
              "K_стU ≤ 2 и ≤ 1,4 и частоты всех минимумов, проверить, попадают ли минимумы в рабочую полосу. Рядом с "
              "антенной не должно быть металла и рук. Ожидаемое (расчёт и измерение образца без МП):" %
              D.range_text(ch["calc_range"]), 4)
    rows = [("", "K_стU на %s" % (ref_txt(ref0) if same_ref else "опорных частотах"), "Наиб. в полосе",
             "Полоса K_стU ≤ 1,4", "Минимумы")]
    for nm, c, ref in runs:
        rows.append((nm, tri(c["K"]["at"], ref), fc(c["K"]["max_band"]["K"], 2), c["K"]["band_1.4"]["cell"],
                     mins_txt(c["K"], band=base["band"])))
    pm = ch.get("patch_meas") or {}
    if pm.get("K"):
        Km = pm["K"]
        rows.insert(1, ("без МП, измерено", trio(Km["at"], ref0), fc(Km["max_band"]["K"], 2), Km["band_1.4"]["cell"],
                        mins_txt(Km, band=base["band"])))
        rows[2] = ("без МП, расчёт",) + tuple(rows[2][1:])
    L += ttable(rows, (17, 18, 8, 31, 36), indent=6)
    if pm.get("K"):
        Kb = base["chars"]["K"]
        L += para("Строка «без МП, измерено» это K_стU изготовленного образца патча, снятый %s векторным анализатором "
                  "цепей (%s, диапазон %s ГГц, данные в пакете патча, папка 05_Изготовленный_образец). Это опорные "
                  "значения опыта 1: измерение без МП должно повторить эту строку. С расчётом она сходится по полосе "
                  "K_стU ≤ 1,4 (%d МГц против %d МГц), а значения на опорных частотах и минимумы у образца другие, "
                  "потому что вариант образца не установлен. Ожидаемое с МП оценивают так: к измеренному без МП "
                  "прикладывают расчётное изменение от МП (разность строк «с МП» и «без МП, расчёт»)." % (
                      pm.get("date") or "", pm.get("note") or "", D.range_text(pm["range"], 2),
                      Km["band_1.4"]["mhz"] or 0, Kb["band_1.4"]["mhz"] or 0), 4)
    for it in items:                             # у широкополосной МП опыт 1 главный: её свойство это полоса согласования
        if it["kind"] != "wide":
            continue
        Km_, Kb_ = it["mp"]["K"], it["base"]["K"]
        prs = [(thr_, D._seg(Km_.get(k_) or {}), D._seg(Kb_.get(k_) or {}))
               for thr_, k_ in (("1,4", "band_1.4"), ("2", "band_2.0"))]
        prs = [p_ for p_ in prs if p_[1] and p_[2]]
        if not prs:
            continue
        sw = D.wide_sweep(it["mp"], it["base"])
        det = (it.get("verdict") or {}).get("detail") or []
        hm_ = D.wide_hump(it["mp"]["K"]) if hasattr(D, "wide_hump") else None
        L += para("Для %s «%s» опыт 1 главный: её свойство это широкая полоса согласования. K_стU патча без МП и патча "
                  "с %s снимают в одной и той же полосе %s и сравнивают ширину полос по уровням %s. По расчёту %s.%s%s" % (
                      it["key"], it["title"], it["key"],
                      ("не уже %s ГГц" % D.range_text(sw)) if sw else "обзора",
                      " и ".join("K_стU ≤ %s" % p_[0] for p_ in prs),
                      ", ".join("полоса K_стU ≤ %s %s" % (p_[0], D._pair(p_[1], p_[2])) for p_ in prs),
                      (" %s." % cap(D._join_sent(det))) if det else "",
                      (" Если у образца подъём K_стU между минимумами выше %s, полоса по правилу участка с f₀ "
                       "обрывается у него, поэтому на образце кроме ширины полос записывают и наибольший K_стU между "
                       "двумя минимумами, а также наибольший K_стU в рабочей полосе (как в бланке опыта 1 методических "
                       "указаний)." % fc(D.KEEP["k_req"], 1)) if hm_ else ""), 4)
    L.append("")
    fz = far_zone(ch)
    L.append("  Опыт 2. КЭ вращением линейной антенны")
    aux_txt = ", ".join("для %s %s м" % (nm, fc(r / 1000, 2)) for nm, L2, r in fz["r_aux"])
    rmin = max(fz["r10"], fz["r_aux"][1][2])
    del rmin
    L += para("Методика опытов 2, 3 и 4, формулы и оценки погрешности даны в %s, здесь только суть и ожидаемые "
              "значения. Вспомогательная антенна с линейной поляризацией стоит на оси исследуемой антенны в дальней "
              "зоне Фраунгофера: %s и %s (условие r ≫ λ), где %s наибольший размер исследуемой антенны (диагональ "
              "объёма %s×%s×%s мм, который занимает антенна с самой высокой МП набора от земли до верхней платы), L₂ "
              "наибольший размер вспомогательной антенны, λ = %s-%s мм в %s-%s ГГц. По первому условию %s, второе "
              "условие даёт %s м. Расстояние R не меньше %s м (вспомогательная и эталонная антенны это рупоры с "
              "раскрывом %s мм, с рупорами большего раскрыва расстояние больше)." % (
                  lab_ref, nb("R ≥ 2(L₁ + L₂)²/λ"), nb("R ≥ 10λ"), nb("L₁ = %s мм" % fc(fz["L1"], 0)),
                  fg(fz["side"]), fg(fz["side"]), fc(fz["height"], 0), fc(fz["lam_lo"], 0), fc(fz["lam_hi"], 0),
                  fc(fz["fl"], 2), fc(fz["fh"], 2), aux_txt, fc(fz["r10"] / 1000, 2), fc(fz["r_rec"] / 1000, 2),
                  fg(fz["horn"])), 4)
    low = [(it, it["mp"]["KE"]["axis_at"].get(fk(it["f0"]))) for it in items]
    low = [(it, e) for it, e in low if e is not None and abs(e) < 0.4]
    ex = ""
    if low:
        it, e = min(low, key=lambda p: abs(p[1]))
        ex = (" У почти линейной поляризации (%s) глубину минимума P(ψ) ограничивает поляризационная развязка самой "
              "вспомогательной антенны, обычно 25-30 дБ, поэтому |КЭ| меньше 0,03-0,06 на образце не различить." %
              it["key"])
    L += para("Линейную антенну поворачивают вокруг линии визирования с шагом 15° (12 положений на полуоборот) и при "
              "каждом положении записывают принятую мощность P(ψ). К точкам подгоняют зависимость %s методом "
              "наименьших квадратов, тогда %s, а τ даёт направление большой оси эллипса. Подгонка по всем точкам не "
              "требует попадать в минимум P(ψ).%s Линейная антенна не различает правое и левое вращение, его "
              "проверяют по фазе или антенной с известной круговой поляризацией. Ожидаемое на оси по расчёту:" % (
                  nb("P(ψ) = A + B cos 2(ψ − τ)"), nb("КЭ = √((A − B)/(A + B))"), ex), 4)
    rows = [("", "КЭ на %s" % (ref_txt(ref0) if same_ref else "опорных частотах"), "Наибольший КЭ на оси",
             "Большая ось τ на тех же частотах")]
    for nm, c, ref in runs:
        if kinds.get(nm) == "pol" and c["KE"].get("axis_range_band"):
            rb = c["KE"]["axis_range_band"]          # у линейной поляризации важен наибольший |КЭ| в рабочей полосе
            kmx = "|КЭ| в рабочей полосе до %s" % fc(max(abs(rb[0]), abs(rb[1])), 2)
        else:
            kmx = kemax_txt(c["KE"])
        rows.append((nm, tri(c["KE"]["axis_at"], ref), kmx, tau_txt(c, ref)))
    L += ttable(rows, (9, 30, 22, 36), indent=6)
    L += para("При |КЭ| больше %s угол τ не определён (эллипс почти круг), его смотрят прежде всего у "
              "поляризационной МП." % fc(D.TAU_KE_MAX, 1), 4)
    L.append("")
    L.append("  Опыт 3. КУ методом сравнения (замещения)")
    L += para("Передающая антенна неподвижна. В точку приёма ставится эталонная антенна с известным КУ G_эт, "
              "записывается принятая мощность P_эт, затем на её место ставится исследуемая антенна (P_иссл), "
              "%s [дБ]. При линейной эталонной антенне и антенне с круговой поляризацией КУ измеряют при двух "
              "ортогональных положениях передающей антенны (G1 и G2), КУ по обеим поляризациям %s, КУ по правой КП "
              "%s. Значения включают потери рассогласования, как реализованный КУ расчёта. Ожидаемое в зените:" % (
                  nb("G = G_эт + P_иссл − P_эт"), nb("G = 10 lg(10^(G1/10) + 10^(G2/10))"),
                  nb("G_R = G + 10 lg((1 + КЭ)²/(2(1 + КЭ²)))")), 4)
    rows = [("", "G_R, дБи", "КУ по обеим поляризациям, дБи", "Полный КПД")]
    for nm, c, ref in runs:
        rows.append((nm, tri(c["G"]["GR_at"], ref, 1), trio(c["G"]["Gtot_at"], ref, 1), trio(c["G"]["eff_at"], ref)))
    L += ttable(rows, (9, 30, 30, 22), indent=6)
    if same_ref:
        L += para("Значения даны на %s." % ref_txt(ref0), 4)
    gains = [it for it in items if it["kind"] == "gain"]
    if gains:
        g = gains[0]
        d_ = D.at(g["mp"], "G", "GR_at", g["f0"]) - D.at(g["base"], "G", "GR_at", g["f0"])
        L += para("Прирост КУ у %s по расчёту %s дБ, это близко к погрешности метода сравнения. Поэтому %s и патч без "
                  "МП измеряют подряд, не трогая эталонную и передающую антенны и кабели, и сравнивают разность "
                  "показаний, а не абсолютные КУ." % (g["key"], fc(d_, 1), g["key"]), 4)
        # другие МП набора, которые попутно тоже поднимают КУ правой КП больше порога: разница с направленной МП
        # меньше, чем её прирост к патчу, и это названо числами (по округлённым значениям таблиц)
        ga2 = round(D.at(g["mp"], "G", "GR_at", g["f0"]), 2)
        for o in items:
            if o is g or o["kind"] == "gain":
                continue
            oa, ob = D.at(o["mp"], "G", "GR_at", o["f0"]), D.at(o["base"], "G", "GR_at", o["f0"])
            if oa is None or ob is None or abs(o["f0"] - g["f0"]) > 1e-9:
                continue
            oa2, ob2 = round(oa, 2), round(ob, 2)
            if oa2 - ob2 < D.KEEP["g_same"] - 1e-9 or ga2 <= oa2:
                continue
            L += para("%s тоже поднимает КУ правой КП (на %s дБ, %s против %s дБи у патча) и сужает луч правой КП (%s "
                      "против %s у патча, у %s %s). Поэтому G_R у %s выше, чем у %s, только на %s дБ (%s против %s дБи), "
                      "и свойство %s оценивают сравнением с патчем без МП, а не с %s." % (
                          o["key"], fc(oa2 - ob2, 2), fc(oa2, 2), fc(ob2, 2), beams_txt(o["mp"], o["f0"]),
                          beams_txt(o["base"], o["f0"]), g["key"], beams_txt(g["mp"], g["f0"]), g["key"], o["key"],
                          fc(ga2 - oa2, 2), fc(ga2, 2), fc(oa2, 2), g["key"], o["key"]), 4)
    L.append("")
    f0 = base["f0"]
    L.append("  Опыт 4. ДН и ширина главного лепестка поворотом исследуемой антенны")
    L += para("Исследуемую антенну поворачивают вокруг вертикальной оси в сечениях φ = 0° и φ = 90° при θ от -90 до "
              "90° с шагом 5°, расстояние как в опыте 2. Вспомогательная антенна линейная, всю ДН снимают при двух "
              "её ортогональных положениях и для каждого θ складывают мощности. Получается нормированная ДН F(θ) "
              "суммы правой и левой КП в дБ, её строят в декартовых координатах, проводят линию -3 дБ и отсчитывают "
              "2θ₀,₅р. С измерением сравнивают ширину луча суммы и её изменение от МП. Сужение главного лепестка у "
              "направленной МП измеряется надёжнее, чем прирост КУ. Ожидаемое по расчёту на %s ГГц:" % fc(f0, 2), 4)
    rows = [("", "2θ₀,₅р суммы правой и левой КП, φ = 0° / 90°", "2θ₀,₅р правой КП, φ = 0° / 90°", "D, дБи", "D_R, дБи",
             "Зенит к надиру, дБ")]
    for nm, c, ref in runs:
        rows.append((nm, sum_beams_txt(c, f0), beams_txt(c, f0), fcn((c["G"].get("Dtot_at") or {}).get(fk(f0)), 1),
                     fcn(c["G"]["DR_at"].get(fk(f0)), 1), fcn((c["DN"]["fb_db"] or {}).get(fk(f0)), 1)))
    L += ttable(rows, (9, 26, 22, 8, 9, 18), indent=6)
    pol_ = [it["key"] for it in items if it["kind"] == "pol"]
    L += para("D это КНД по обеим поляризациям, D_R и ширина луча правой КП относятся к приёму на антенну с правой "
              "КП.%s Нормированные ДН расчёта на опорных частотах лежат в 04_Характеристики (файлы с ДН)." % (
                  (" У %s с линейной поляризацией D_R меньше D примерно на 3 дБ, это не падение направленности: "
                   "полный КНД и ширину луча смотрят по столбцам D и суммы." % D.join_and(pol_)) if pol_ else ""), 4)
    return L + [""]


def sec_files(ch):
    items = ch["items"]
    des = ", ".join([ch["assembly"] + "СБ"] + [b.get("designation") or it["designation"] for it in items
                                                for b in boards_of(it) if (b.get("designation") or it["designation"])])
    dirs = []
    for it in items:
        for b in boards_of(it):
            gd = b.get("gerber_dir") or it["gerber_dir"]
            dirs.append("01_Gerber_Rezonit\\%s" % gd if gd.startswith(it["key"]) else
                        "01_Gerber_Rezonit\\%s (%s)" % (gd, it["key"]))
    L = ["7. ФАЙЛЫ ПАКЕТА"]
    rows = [("01_Gerber_Rezonit", "фотошаблоны и сверловка плат МП, по папке на плату: %s, README в каждой папке" %
             ", ".join(dirs)),
            ("02_CST", "проекты CST 2026 с результатами (патч без МП и с каждой МП) и макросы .bas, строящие модель "
                       "с нуля в CST 2024"),
            ("03_Чертежи", "ЕСКД (%s) и наглядный чертёж, PDF, DXF и PNG" % des),
            ("04_Характеристики", "графики (PNG)")]
    L += ttable(rows, (20, 92))
    for fn, d in D.plot_files(ch):
        L += ttable([("", fn, d)], (20, 34, 56))
    L += ttable([("ПАСПОРТ.txt", "этот файл")], (20, 92))
    return L + [""]


def build(ch):
    L = []
    for f in (sec_head, sec_purpose, sec_parts, sec_chars, sec_assembly, sec_tol, sec_lab, sec_files):
        L += f(ch)
    return "\n".join(L).rstrip() + "\n"


BAD = ("\N{EM DASH}", "\N{EN DASH}", " - ")


def main(argv):
    pos, opt = D.parse_args(argv)
    if pos is None:
        print(__doc__)
        return 2
    try:
        kit, ch, src = D.prepare(pos[0], opt["--chars"])
    except Exception as ex:                      # noqa: BLE001
        print("ОШИБКА: %s: %s" % (type(ex).__name__, ex))
        D.write_log(opt["--log"], ["pkg_passport: ОШИБКА %s: %s" % (type(ex).__name__, ex)])
        return 2
    log = ["pkg_passport: характеристики: %s" % src]
    for x in ch["errors"]:
        print("ОШИБКА СБОРКИ %s" % x)
    if ch["errors"] and not opt["--draft"]:
        print("паспорт не записан: ошибки сборки (для просмотра пробного набора ключ --draft)")
        D.write_log(opt["--log"], log + ["паспорт не записан"] + D.service_lines(kit, ch))
        return 2
    if opt["--chars"] and not src.startswith("файл"):
        D.write_chars(ch, opt["--chars"])
        log.append("записан %s" % opt["--chars"])
    txt = build(ch)
    bad = ["%r в строке «%s»" % (b, ln.strip()[:90]) for ln in txt.splitlines() for b in BAD if b in ln]
    out = Path(pos[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(txt, encoding="utf-8")
    for b in bad:
        print("ОШИБКА тире: %s" % b)
    print("ok: %s (%d строк)%s" % (out, txt.count("\n"), ", пробный выпуск с ошибками" if ch["errors"] else ""))
    D.write_log(opt["--log"], log + ["записан %s" % out] + ["тире: " + b for b in bad] + D.service_lines(kit, ch))
    return 2 if (ch["errors"] or bad) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
