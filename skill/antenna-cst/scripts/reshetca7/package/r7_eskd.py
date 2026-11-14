# -*- coding: utf-8 -*-
"""ЕСКД-чертежи пяти излучателей reshetca7 на C:\\WORK\\gostlib\\eskd.py и помощниках C:\\WORK\\rod143\\rod_eskd.py
(образец - C:\\WORK\\reshetca62\\pkg\\ka_eskd.py). Для каждого излучателя два однолистовых документа:
  <d_rod>    «Стержень диэлектрический» - чертёж детали, A3 (4:1, длинный - 2,5:1);
  <d_ant>МЧ  «Излучатель стержневой … Монтажный чертёж» - продольный разрез: стержень в трубке ⌀7 (волновод ⌀6,2) и пластине 30×30×2."""
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\rod143")
sys.path.insert(0, r"C:\WORK\reshetca7\package")
import eskd as E  # noqa: E402
import rod_eskd as RE  # noqa: E402
from rod_eskd import fm, haxis, ext, dline, vdim, pos, parts_table, mass_kg, r_at, rim, LT, LW, TT_TITLE  # noqa: E402
from r7_def import RAD, geom, RG, WALL, ZF, TP, PS  # noqa: E402

MAT = "АБС-пластик (εr 2,4; tgδ 0,0055)"


def scale(g):
    return 4.0 if g["prof"][-1][0] < 60 else 2.5


def rod_draw(sh, prof, br, X0, Y0, k):
    """Контур стержня + рёбра основной линией только в сечениях br (у головки-полуэллипсоида рёбер нет)."""
    P = lambda s, r: (X0 + s * k, Y0 + r * k)
    sh.poly([P(s, r) for s, r in prof] + [P(s, -r) for s, r in reversed(prof)], LW)
    for s in br[1:-1]:
        rr = max(r for sv, r in prof if abs(sv - s) < 1e-6)
        sh.line(P(s, -rr), P(s, rr), LW)


def sheet_rod(key):
    rd, g = RAD[key], geom(key)
    prof, br, head = g["prof"], g["br"], g["head"]
    k = scale(g)
    L = prof[-1][0]
    sh = E.Sheet("A3", "Стержень диэлектрический", rd["d_rod"], MAT, E.scale_str(k), mass_kg(prof), "", "1")
    E.gen_rough(sh, "Ra 6,3")
    X0, Y0 = (210 - L * k / 2), 190
    X = lambda s: X0 + s * k
    Yr = lambda r: Y0 + r * k
    rod_draw(sh, prof, br, X0, Y0, k)
    sa, sb = g["sc"]
    xm = X(sa + 0.55 * (sb - sa))
    # габариты - с предельными отклонениями (замечание рецензента 13.11.2026); ±0,2 - общий допуск деталей 3D-печати
    # (в исходных данных допуска нет; допущение 14.11.2026)
    s62 = "Ø" + fm(2 * RG) + "±0,2"
    narrow = 2 * RG * k < E.cw() * len(s62) + 3                # число не помещается внутри контура (масштаб 2,5:1)
    haxis(sh, X(0) - 4, X(L) + 4, Y0, gaps=([] if narrow else [(xm - 6.5, xm + 0.6)]))
    dline(sh, (xm, Yr(-RG)), (xm, Yr(RG)), s62, where=("end" if narrow else "mid"))
    if narrow:                                               # знак - на полке выноски слева, чтобы не мешать числу
        RE.rough_left(sh, (X(sa + 0.3 * (sb - sa)), Yr(RG)), xm - 7, Yr(RG) + 14)
    else:
        E.rough(sh, (X(sa + 0.15 * (sb - sa)), Yr(RG)), "Ra 1,6")
    if prof[0][1] > 0.3:                                     # ступень-трансформатор у нижнего конца
        vdim(sh, X(0), Yr(-prof[0][1]), X(0), Yr(prof[0][1]), X(0) - 12, "Ø" + fm(2 * prof[0][1]), where="end")
    for s in br[1:-1]:                                       # излом образующей с другим диаметром (пологий/концевой конус)
        rr = max(r for sv, r in prof if abs(sv - s) < 1e-6)
        if abs(rr - RG) > 1e-3 and rr < RG and not (prof[0][1] > 0.3 and s < sa + 1e-6):
            dline(sh, (X(s), Yr(-rr)), (X(s), Yr(rr)), "Ø" + fm(2 * rr), where="end")
    if prof[-1][1] > 0.1:
        vdim(sh, X(L), Yr(-prof[-1][1]), X(L), Yr(prof[-1][1]), X(L) + 12, "Ø" + fm(2 * prof[-1][1]), where="end")
    y1 = Yr(-RG) - 14
    y2 = y1 - 12
    for s in br:
        rr = max(r for sv, r in prof if abs(sv - s) < 1e-6)
        ext(sh, (X(s), Yr(-rr)), (X(s), (y2 if s in (br[0], br[-1]) else y1) - 1.5))
    for a, b in zip(br[:-1], br[1:]):
        dline(sh, (X(a), y1), (X(b), y1), fm(b - a) + ("*" if b == br[-1] else ""), where=(("start" if a == br[0] else "end") if (b - a) * k < 12 else "mid"))
    dline(sh, (X(0), y2), (X(L), y2), fm(L) + "±0,2")        # габарит с допуском, последнее звено цепи - справочное
    tt = ["Значения εr и tgδ материала - на частоте 34 ГГц, tgδ не более указанного.",
          "Изготовление - 3D-печать послойным наплавлением: сопло 0,2 мм, заполнение 100 % концентрическое, ось "
          "стержня вертикально; пластик перед печатью просушить. После печати - мелкая шлифовка.",
          "Поверхность ⌀%s шлифовать до посадки в волновод ⌀%s без зазора." % (fm(2 * RG), fm(2 * RG))]
    if prof[0][1] < 0.3:
        tt.append("Притупление вершины внутреннего конуса не более ⌀0,1.")
    if head:
        tt.append("Головка - полуэллипсоид вращения.")
    tt += ["* Размеры для справок.", "Остальные ТТ по ОСТ 4ГО.070.014."]
    sh.tnotes(tt, title=TT_TITLE)
    return sh


def sheet_mount(key):
    rd, g = RAD[key], geom(key)
    prof, br, zb, zc, ztop = g["prof"], g["br"], g["zb"], g["zc"], g["ztop"]
    k = scale(g)
    hp = PS / 2
    sh = E.Sheet("A3", "Излучатель стержневой\n%s\nМонтажный чертёж" % rd["short"], rd["d_ant"] + "МЧ", "", E.scale_str(k), "",
                 "", "1")
    X0 = 215 - (ztop - ZF) * k / 2 - ZF * k
    Y0 = 180
    X = lambda z: X0 + z * k
    Q = lambda z, y: (X0 + z * k, Y0 + y * k)
    for sg in (1, -1):                                       # место монтажа: трубка и пластина - разрез, тонкие линии
        sh.poly([Q(z, sg * y) for z, y in [(ZF, RG), (-TP, RG), (-TP, RG + WALL), (ZF, RG + WALL)]], LT, hatch="////")
        sh.poly([Q(z, sg * y) for z, y in [(-TP, RG), (0, RG), (0, hp), (-TP, hp)]], LT, hatch="\\\\\\\\")
    rp = [(zb + s, r) for s, r in prof]
    rod_draw(sh, rp, [zb + s for s in br], X0, Y0, k)
    # видимые рёбра канала ⌀6,2 за секущей плоскостью (замечание 13.11.2026): кромка трубки на входе, стык трубки с
    # пластиной, кромка на наружной плоскости пластины (части, закрытые стержнем, не показываются)
    for zz in (ZF, -TP, 0.0):
        rim(sh, Q, zz, RG, rp)
    xc = X(ZF + 3.5)                                          # ⌀6,2 трубки - в свободной части волновода под стержнем
    haxis(sh, X(ZF) - 4, X(ztop) + 4, Y0, gaps=[(xc - 6.5, xc + 0.6)])
    dline(sh, (xc, Y0 - RG * k), (xc, Y0 + RG * k), "Ø" + fm(2 * RG) + "*")
    vdim(sh, X(ZF), Y0 - (RG + WALL) * k, X(ZF), Y0 + (RG + WALL) * k, X(ZF) - 12, "Ø" + fm(2 * (RG + WALL)) + "*", where="end")
    sh.text(X(ZF) + 1, Y0 - (RG + WALL) * k - 5, "Вход (волна H11)", ha="left")
    # размеры по оси: ряд 1 - толщина пластины и установочный выступ цилиндра ⌀6,2; ряд 2 - трубка, вынос над пластиной
    yb = Y0 - hp * k
    y1 = yb - 12
    y2 = y1 - 12
    ext(sh, Q(ZF, -(RG + WALL)), (X(ZF), y2 - 1.5))
    ext(sh, Q(-TP, -hp), (X(-TP), y1 - 1.5))
    ext(sh, Q(0, -hp), (X(0), y2 - 1.5))
    dline(sh, (X(-TP), y1), (X(0), y1), fm(TP) + "*", where="start")
    if zc > 0.01:
        ext(sh, Q(zc, -RG), (X(zc), y1 - 1.5))
        dline(sh, (X(0), y1), (X(zc), y1), fm(zc), where="end")
    dline(sh, (X(ZF), y2), (X(-TP), y2), fm(-TP - ZF) + "*")
    ext(sh, Q(ztop, -max(prof[-1][1], 0.0)), (X(ztop), y2 - 1.5))
    dline(sh, (X(0), y2), (X(ztop), y2), fm(ztop) + "*")
    vdim(sh, X(-TP), Y0 - hp * k, X(-TP), Y0 + hp * k, X(ZF) - 26, fm(PS) + "*")
    zt = ZF + 0.7 * (-TP - ZF)
    sh.leader(Q(zt, -(RG + WALL)), (X(zt) - 4, Y0 - 30), "трубка Ø%s×%s" % (fm(2 * (RG + WALL)), fm(WALL)), ha="right")
    sh.leader(Q(-TP / 2, hp * 0.75), (X(-TP / 2) + 14, Y0 + hp * k + 6), "пластина %s×%s×%s" % (fm(PS), fm(PS), fm(TP)), ha="left")
    zr = zb + prof[-1][0] * (0.8 if g["head"] is None else 0.45)
    if g["head"]:
        zr = zb + g["sc"][0] * 0.7
    pos(sh, Q(zr, 0.4 * r_at(rp, zr)), (X(zr) + 10, Y0 - 34), 1)
    parts_table(sh, [["1", rd["d_rod"], "Стержень диэлектрический", "1", "АБС-пластик"]])
    if zc > 0.01:
        t1 = ("Стержень поз. 1 вставить в волновод ⌀%s %s вперёд. Упора нет - положение выдержать по установочному "
              "размеру выступа цилиндра ⌀%s над пластиной." % (fm(2 * RG), "ступенью" if prof[0][1] > 0.3 else "внутренним конусом", fm(2 * RG)))
    else:
        t1 = ("Стержень поз. 1 вставить в волновод ⌀%s внутренним конусом вперёд. Упора нет - торец цилиндра ⌀%s "
              "(начало наружного конуса) совместить с наружной плоскостью пластины." % (fm(2 * RG), fm(2 * RG)))
    sh.tnotes([
        t1,
        "Трубка с пластиной (волновод питания) - место монтажа, показаны сплошными тонкими линиями; изображение - "
        "продольный разрез по оси.",
        "* Размеры для справок.",
    ], title=TT_TITLE)
    return sh


def drawings(key, out, log=None):
    rd, g = RAD[key], geom(key)
    sc = E.scale_str(scale(g))
    sheets = [("Лист1_Стержень", sheet_rod(key), rd["d_rod"] + " «Стержень диэлектрический», чертёж детали, A3, " + sc),
              ("Лист2_Установка", sheet_mount(key),
               rd["d_ant"] + "МЧ «Излучатель стержневой %s. Монтажный чертёж» (разрез: стержень в трубке и пластине), A3, %s"
               % (rd["short"], sc))]
    n = RE.write_sheets(out, "Чертежи_излучатель_%s.pdf" % rd["code"], sheets, rd["name"], "Стержень_%s_1-1.dxf" % rd["code"],
                        log, rd["d_ant"], rd["d_rod"])
    p = Path(out) / "README.txt"
    t = p.read_text(encoding="utf-8").replace("(464658 - антенны стержневые\nдиэлектрические; 34 ГГц - ряд 46466х миллиметровых)",
                                               "(468577 - излучатели решётки стержневые)")
    t = t.replace("python C:\\WORK\\rod143\\simple_rod.py", "python C:\\WORK\\reshetca7\\package\\make_pkg_r7.py --drawings")
    t = t.replace("C:\\WORK\\rod143\\redraw_eskd.py", "C:\\WORK\\reshetca7\\package\\make_pkg_r7.py --drawings")
    t = t.replace('"C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe"', "python")
    t = t.replace("Модель_сбоку.png", "Модель_разрез.png")
    p.write_text(t, encoding="utf-8")
    return n


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    tot = 0
    for kk in (sys.argv[1:] or RAD):
        tot += drawings(kk, Path(r"C:\WORK\reshetca7\package\out") / kk / "dr")
    print("замечаний check():", tot)
