# -*- coding: utf-8 -*-
"""ЕСКД-чертежи излучателей ФАР Ka 34 ГГц (reshetca62) на C:\\WORK\\gostlib\\eskd.py и помощниках rod143\\rod_eskd.py.
Для каждого излучателя два однолистовых документа:
  <d_rod>    «Стержень диэлектрический» - чертёж детали, A3, 4:1;
  <d_ant>МЧ  «Излучатель стержневой … Монтажный чертёж» - установка стержня в ячейку плиты решётки, A3, 4:1."""
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\rod143")
sys.path.insert(0, r"C:\WORK\reshetca62\pkg")
import eskd as E  # noqa: E402
import rod_eskd as RE  # noqa: E402
from rod_eskd import fm, rod_draw, haxis, ext, dline, vdim, pos, parts_table, mass_kg, r_at, rim, LT, TT_TITLE  # noqa: E402
from ka_def import RAD, geom  # noqa: E402

MAT_ABS = RE.MAT_ABS


def _breaks(prof):
    out = []
    for s, _ in prof:
        if not out or abs(s - out[-1]) > 1e-6:
            out.append(s)
    return out


def _cyl(prof):
    """Цилиндрические участки [(sa, sb, r)]."""
    return [(a[0], b[0], a[1]) for a, b in zip(prof[:-1], prof[1:]) if b[0] > a[0] + 1e-6 and abs(a[1] - b[1]) < 1e-6]


def sheet_rod(key):
    rd, g = RAD[key], geom(key)
    prof = g["prof"]
    k = 4.0
    L = prof[-1][0]
    rmax = max(r for _, r in prof)
    sh = E.Sheet("A3", "Стержень диэлектрический", rd["d_rod"], MAT_ABS, E.scale_str(k), mass_kg(prof), "", "1")
    E.gen_rough(sh, "Ra 6,3")
    X0, Y0 = (60 if L > 50 else 96), 190
    X = lambda s: X0 + s * k
    Yr = lambda r: Y0 + r * k
    rod_draw(sh, prof, X0, Y0, k)
    cyl = _cyl(prof)
    main = max(cyl, key=lambda c: c[2])                      # посадочный цилиндр - наибольший диаметр (габарит)
    xm = X(main[0] + 0.55 * (main[1] - main[0]))
    haxis(sh, X(0) - 4, X(L) + 4, Y0, gaps=[(xm - 6.5, xm + 0.6)])
    # габариты - с предельными отклонениями (замечание рецензента 13.11.2026); ±0,2 - общий допуск деталей 3D-печати
    # (в исходных данных допуска нет; допущение 14.11.2026)
    dline(sh, (xm, Yr(-main[2])), (xm, Yr(main[2])), "Ø" + fm(2 * main[2]) + "±0,2")
    xr = X(main[0] + 0.3 * (main[1] - main[0]))
    xos = []
    for c in cyl:                                            # прочие цилиндры (уступ ⌀5,8 над плитой)
        if abs(c[2] - main[2]) > 1e-3 and c[2] > 1.0:
            xo = X((c[0] + c[1]) / 2)
            xos.append(xo)
            dline(sh, (xo, Yr(-c[2])), (xo, Yr(c[2])), "Ø" + fm(2 * c[2]), where="end")
    RE.rough_left(sh, (xr, Yr(main[2])), (min(xos) - 7 if xos else xr + 16), Yr(rmax) + 14)
    if prof[0][1] > 0.3:                                     # ступенька у нижнего конца
        vdim(sh, X(0), Yr(-prof[0][1]), X(0), Yr(prof[0][1]), X(0) - 12, "Ø" + fm(2 * prof[0][1]), where="end")
    vdim(sh, X(L), Yr(-prof[-1][1]), X(L), Yr(prof[-1][1]), X(L) + 12, "Ø" + fm(2 * prof[-1][1]), where="end")
    br = _breaks(prof)
    y1 = Yr(-rmax) - 14
    y2 = y1 - 12
    for s in br:
        rr = max(r for sv, r in prof if abs(sv - s) < 1e-6)
        ext(sh, (X(s), Yr(-rr)), (X(s), (y2 if s in (br[0], br[-1]) else y1) - 1.5))
    for a, b in zip(br[:-1], br[1:]):
        dline(sh, (X(a), y1), (X(b), y1), fm(b - a) + ("*" if b == br[-1] else ""), where=(("start" if a == br[0] else "end") if (b - a) * k < 12 else "mid"))
    dline(sh, (X(0), y2), (X(L), y2), fm(L) + "±0,2")        # габарит с допуском, последнее звено цепи - справочное
    if g["Rp"]:
        tt2 = "Поверхность ⌀%s шлифовать до посадки в гнездо плиты без зазора." % fm(2 * main[2])
    else:
        tt2 = ("Поверхность ⌀%s шлифовать до посадки в канал плиты без зазора. Притупление вершины внутреннего "
               "конуса не более ⌀0,1." % fm(2 * main[2]))
    sh.tnotes([
        "Изготовление - 3D-печать послойным наплавлением: сопло 0,2 мм, заполнение 100 % концентрическое, ось "
        "стержня вертикально; пластик перед печатью просушить. После печати - мелкая шлифовка.",
        tt2,
        "* Размеры для справок.",
        "Остальные ТТ по ОСТ 4ГО.070.014.",
    ], title=TT_TITLE)
    return sh


def sheet_mount(key):
    rd, g = RAD[key], geom(key)
    prof, zb, T, Rc, Rp, zp, d = g["prof"], g["zb"], g["T"], g["Rc"], g["Rp"], g["zp"], g["d"]
    k = 4.0
    hd = d / 2
    ztop = zb + prof[-1][0]
    sh = E.Sheet("A3", "Излучатель стержневой\n%s\nМонтажный чертёж" % rd["short"], rd["d_ant"] + "МЧ", "", E.scale_str(k), "",
                 "", "1")
    X0, Y0 = 62 + T * k, 190
    X = lambda z: X0 + z * k
    Q = lambda z, y: (X0 + z * k, Y0 + y * k)
    xc = X(-T * 0.55) if Rp else X((-T + zb) / 2 + 1.2)          # число ⌀ канала - ниже вершины внутреннего конуса
    xpk = X(zp * 0.35) if Rp else None                       # места размерных чисел диаметров (ось под ними прервана)
    for sg in (1, -1):                                       # ячейка плиты (место монтажа) - разрез, тонкие линии
        body = ([(-T, Rc), (zp, Rc), (zp, Rp), (0, Rp), (0, hd), (-T, hd)] if Rp else [(-T, Rc), (0, Rc), (0, hd), (-T, hd)])
        sh.poly([Q(z, sg * y) for z, y in body], LT, hatch="////")
    rp = [(zb + s, r) for s, r in prof]
    rod_draw(sh, rp, X0, Y0, k)
    # видимые рёбра канала за секущей плоскостью (замечание 13.11.2026): кромка на нижнем торце плиты, уступ гнезда,
    # кромка на верхнем торце (части, закрытые стержнем, не показываются)
    rim(sh, Q, -T, Rc, rp)
    if Rp:
        rim(sh, Q, zp, Rc, rp)
    rim(sh, Q, 0, Rp or Rc, rp)
    gaps = [(xc - 6.5, xc + 0.6)] + ([(xpk - 6.5, xpk + 0.6)] if Rp else [])
    haxis(sh, X(-T) - 4, X(ztop) + 4, Y0, gaps=gaps)
    sh.text(X(-T), Y0 + hd * k + 6, "Вход (волна H11)", ha="left")
    cyl = _cyl(prof)
    main = max(cyl, key=lambda c: c[2])
    zc = zb + main[1]                                         # верх посадочного цилиндра
    # размеры: высота плиты, гнездо, выступ (установочный), наружная часть
    y1 = Y0 - hd * k - 12
    y2 = y1 - 12
    ext(sh, Q(-T, -hd), (X(-T), y2 - 1.5))
    ext(sh, Q(0, -hd), (X(0), y1 - 1.5))
    if Rp:
        ext(sh, Q(zp, -Rp), (X(zp), y1 - 1.5))
        dline(sh, (X(zp), y1), (X(0), y1), fm(-zp) + "*")
    if abs(zc) > 0.01:
        ext(sh, Q(zc, -main[2]), (X(zc), y1 - 1.5))
        dline(sh, (X(0), y1), (X(zc), y1), fm(zc), where="end")
    else:                                                     # уступ на торце плиты: показать выступ цилиндра ⌀5,8
        c2 = [c for c in cyl if c[0] >= main[1] - 1e-6 and c[2] > 1.0]
        if c2:
            z2 = zb + c2[0][1]
            ext(sh, Q(z2, -c2[0][2]), (X(z2), y1 - 1.5))
            dline(sh, (X(0), y1), (X(z2), y1), fm(z2), where="end")
    dline(sh, (X(-T), y2), (X(0), y2), fm(T) + "*")
    ext(sh, Q(ztop, -prof[-1][1]), (X(ztop), y2 - 1.5))
    dline(sh, (X(0), y2), (X(ztop), y2), fm(ztop) + "*")
    vdim(sh, X(-T), Y0 - hd * k, X(-T), Y0 + hd * k, X(-T) - 14, fm(d) + "*")
    dline(sh, (xc, Y0 - Rc * k), (xc, Y0 + Rc * k), "Ø" + fm(2 * Rc) + "*")
    if Rp:
        dline(sh, (xpk, Y0 - Rp * k), (xpk, Y0 + Rp * k), "Ø" + fm(2 * Rp) + "*")
    sh.leader(Q(-T * 0.25, hd), (X(-T * 0.25) - 4, Y0 + 30), "плита решётки (ячейка %s×%s)" % (fm(d), fm(d)), ha="right")
    zr = zb + prof[-1][0] * 0.75
    pos(sh, Q(zr, 0.4 * r_at(rp, zr)), (X(zr) + 10, Y0 + 30), 1)
    parts_table(sh, [["1", rd["d_rod"], "Стержень диэлектрический", "1", "АБС-пластик"]])
    if Rp:
        t1 = ("Стержень поз. 1 вставить в гнездо ⌀%s плиты ступенькой ⌀%s к каналу. Упора нет - положение выдержать "
              "по установочному размеру выступа цилиндра ⌀%s над плитой." % (fm(2 * Rp), fm(2 * prof[0][1]), fm(2 * main[2])))
    else:
        t1 = ("Стержень поз. 1 вставить в канал ⌀%s плиты внутренним конусом вперёд до совмещения уступа ⌀%s/⌀%s "
              "с торцом плиты." % (fm(2 * Rc), fm(2 * main[2]), fm(2 * prof[[i for i, p in enumerate(prof) if p[1] < main[2] - 1e-3 and p[0] > main[1] - 1e-6][0]][1])))
    sh.tnotes([
        t1,
        "Плита с каналами - часть решётки (место монтажа), показана сплошными тонкими линиями.",
        "* Размеры для справок.",
    ], title=TT_TITLE)
    return sh


def drawings(key, out, log=None):
    rd = RAD[key]
    sheets = [("Лист1_Стержень", sheet_rod(key), rd["d_rod"] + " «Стержень диэлектрический», чертёж детали, A3, 4:1"),
              ("Лист2_Установка", sheet_mount(key),
               rd["d_ant"] + "МЧ «Излучатель стержневой %s. Монтажный чертёж» (установка в ячейку плиты), A3, 4:1" % rd["code"])]
    n = RE.write_sheets(out, "Чертежи_излучатель_%s.pdf" % rd["code"], sheets, rd["name"], "Стержень_%s_1-1.dxf" % rd["code"],
                        log, rd["d_ant"], rd["d_rod"])
    # README: обозначения этого семейства (468577 - излучатели решётки стержневые)
    p = Path(out) / "README.txt"
    t = p.read_text(encoding="utf-8").replace("(464658 - антенны стержневые\nдиэлектрические; 34 ГГц - ряд 46466х миллиметровых)",
                                               "(468577 - излучатели решётки стержневые)")
    t = t.replace("python C:\\WORK\\rod143\\simple_rod.py", "python C:\\WORK\\reshetca62\\pkg\\ka_simple.py")
    t = t.replace("C:\\WORK\\rod143\\redraw_eskd.py", "C:\\WORK\\reshetca62\\pkg\\make_pkg_ka.py --drawings")
    p.write_text(t, encoding="utf-8")
    return n


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    tot = 0
    for kk in (sys.argv[1:] or RAD):
        tot += drawings(kk, Path(r"C:\WORK\reshetca62\pkg\out") / kk / "dr")
    print("замечаний check():", tot)
