# -*- coding: utf-8 -*-
"""Gerber RS-274X + Excellon платы метаповерхности (требования Резонита).
  ms_gerber.py <params.json> <папка> <имя платы> [подпись] [--board low|top|top2] [--des ОБОЗНАЧЕНИЕ] [--key X,Y]
params.json - параметры МП (как в списках серий: Nm, pm, am, wm, tm, Sm, ccut, cscale, cm, rot ...). У МП из двух или
трёх плат (вложенные словари low и top2, как в mslib.sub_params) нужен ключ --board: low - нижняя плата (словарь low),
top - основная плата (параметры без вложенных словарей), top2 - третья плата над основной (словарь top2).
--des - обозначение платы (МГТУ.758754.541): оно пишется латиницей в комментарии файлов (G04 и ; сверловки) вместо
имени платы. Внутренних имён проекта в файлах нет.
--key X,Y - ось ключевого отверстия D1,6 от центра платы, если в штатном месте (0; +23,5) мешает медь колец (место
подбирает pkg_mpdata.key_place и сборщик пакета). Медь вокруг такого ключа не снимается: по условию подбора она не
ближе 1,5 мм к краю отверстия, слой меди остаётся тем же, что без ключа.
Начало координат - левый нижний угол платы, вид сверху (со стороны колец). Центр платы над центром патча.
Отверстия: 4 x D2,7 под стойки М2,5 в (+-23,5; +-23,5) и ключ ориентации D1,6 в (0; +23,5) - как на платах патча.
Медь вокруг отверстий снимается кольцом 0,6 мм (кольца по построению не ближе 3,5 мм к осям стоек)."""
import json
import re
import sys
import types
from pathlib import Path

sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib  # noqa: E402

_src = open(r"C:\WORK\patch24\thick_fr4\gerber_gen.py", encoding="utf-8").read()
_src = _src[_src.index("def g(v):"):_src.index("def mech_holes():")]
_ns = {"B": 0.0, "C0": 0.0}
exec(_src, _ns)
GG = types.SimpleNamespace(Gbr=_ns["Gbr"], drill=_ns["drill"])
TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
              ["a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t",
               "u", "f", "kh", "ts", "ch", "sh", "shch", "", "y", "", "e", "yu", "ya"]))


def ascii_text(s):
    """Латиница для комментариев Gerber и Excellon: МГТУ.758754.541 -> MGTU.758754.541."""
    out = []
    for ch in str(s):
        lo = ch.lower()
        if lo in TR:
            t = TR[lo]
            out.append(t.upper() if ch != lo else t)
        else:
            out.append(ch)
    return re.sub(r"[^A-Za-z0-9_.,() -]+", "_", "".join(out)).strip()


def parse_argv(argv):
    pos, opt = [], {"--board": None, "--des": "", "--key": None}
    i = 1
    while i < len(argv):
        a = argv[i]
        if a in opt:
            if i + 1 >= len(argv):
                raise SystemExit("после %s нужно значение" % a)
            opt[a] = argv[i + 1]
            i += 2
            continue
        pos.append(a)
        i += 1
    if len(pos) < 3:
        raise SystemExit(__doc__)
    return pos, opt


POS, OPT = parse_argv(sys.argv)
P0 = json.load(open(POS[0], encoding="utf-8"))
OUT = Path(POS[1])
NAME = POS[2]
NOTE = POS[3] if len(POS) > 3 else ""
P = dict(mslib.PL.DEFAULT)
P.update(mslib.BASE)
P.update(mslib.MS_DEFAULT)
P.update(P0)
SUBS = [k for k in ("low", "top2") if P.get(k)]          # дополнительные платы МП: нижняя и третья (над основной)
if OPT["--board"] not in (None, "low", "top", "top2"):
    raise SystemExit("--board %s: допустимо low, top или top2" % OPT["--board"])
if SUBS:                                                # МП из нескольких плат: одна из них
    if OPT["--board"] is None:
        raise SystemExit("МП из нескольких плат (есть params %s): укажите --board %s" % (
            ", ".join(SUBS), " | ".join(["top"] + SUBS)))
    if OPT["--board"] in ("low", "top2"):
        if OPT["--board"] not in SUBS:
            raise SystemExit("--board %s, но такой платы в параметрах нет" % OPT["--board"])
        P = mslib.sub_params(P, OPT["--board"])
    else:
        P = {k: v for k, v in P.items() if k not in ("low", "top2")}
elif OPT["--board"] in ("low", "top2"):
    raise SystemExit("--board %s, но такой платы в параметрах нет" % OPT["--board"])
COMMENT = "%s, metasurface board" % (ascii_text(OPT["--des"]) if OPT["--des"] else ascii_text(NAME))
B = float(P["Sm"])
C0 = B / 2
_ns["B"], _ns["C0"] = B, C0
CORNER, CORNER_D, KEY, KEY_D, CLR = 23.5, 2.7, (0.0, 23.5), 1.6, 0.6
EDGE = 0.3


def c(x, y):
    return C0 + x, C0 + y


err = mslib.check_geom(P)
hc = mslib.hole_clearance(P)
kc = mslib.hole_clearance(P, holes=[KEY])
if err or hc < mslib.HOLE_KEEP:
    raise SystemExit("геометрия не годится: %s, до стоек %.2f мм" % (err, hc))
holes = [c(sx * CORNER, sy * CORNER) + (CORNER_D,) for sx in (-1, 1) for sy in (-1, 1)]
use_key = kc >= 1.5
KEY_XY = None                                           # смещённый ключ (--key): в сверловке есть, медь не трогает
if OPT["--key"]:
    try:
        KEY_XY = tuple(float(v) for v in str(OPT["--key"]).replace(";", ",").split(","))
    except ValueError:
        raise SystemExit("--key %s: нужны два числа X,Y" % OPT["--key"])
    if len(KEY_XY) != 2:
        raise SystemExit("--key %s: нужны два числа X,Y" % OPT["--key"])
    if use_key:
        raise SystemExit("--key задан, но штатное место ключа (0; %.1f) свободно от меди" % KEY[1])
    kc2 = mslib.hole_clearance(P, holes=[KEY_XY])
    if kc2 < KEY_D / 2 + 1.5 - 1e-9:
        raise SystemExit("--key (%g; %g): от края отверстия до меди %.2f мм, нужно не меньше 1,5 мм"
                         % (KEY_XY[0], KEY_XY[1], kc2 - KEY_D / 2))
    if max(abs(KEY_XY[0]), abs(KEY_XY[1])) + KEY_D / 2 > B / 2 - 2.0 + 1e-9:
        raise SystemExit("--key (%g; %g): отверстие ближе 2 мм к краю платы" % KEY_XY)
    if min(((KEY_XY[0] - sx * CORNER) ** 2 + (KEY_XY[1] - sy * CORNER) ** 2) ** 0.5
           for sx in (-1, 1) for sy in (-1, 1)) < KEY_D / 2 + 2.5 + 1.0 - 1e-9:
        raise SystemExit("--key (%g; %g): отверстие ближе 1 мм к втулке D5 углового отверстия" % KEY_XY)
N_CLR = len(holes) + (1 if use_key else 0)              # отверстия, вокруг которых снимается медь (без смещённого ключа)
if use_key:
    holes.append(c(*KEY) + (KEY_D,))
elif KEY_XY:
    holes.append(c(*KEY_XY) + (KEY_D,))
rings = mslib.ring_polys(P)
pts_all = [p for _, o, _, _ in rings for p in o]
if max(max(abs(x), abs(y)) for x, y in pts_all) > B / 2 - EDGE:
    raise SystemExit("кольца ближе %.1f мм к краю платы" % EDGE)


def top(gb):
    for _, o, i, _ in rings:
        gb.region([c(x, y) for x, y in o])
        if i:
            gb.region([c(x, y) for x, y in i], pol="C")
            gb.polarity("D")
    for x, y, d in holes[:N_CLR]:
        gb.circle(x, y, d + 2 * CLR, pol="C")


def gbr(func):
    """Файл Gerber с нейтральным комментарием (обозначение платы вместо внутреннего имени проекта)."""
    g_ = GG.Gbr(NAME, func)
    g_.l[0] = "G04 %s*" % COMMENT
    g_.l += ["G75*", "G01*"]                            # режим интерполяции задан явно (строгие проверки RS-274X)
    return g_


d = OUT / NAME
d.mkdir(parents=True, exist_ok=True)
o = gbr("Profile,NP")
o.outline()
o.save(d / (NAME + "_Contour.gko"))
side = int(P["ms_side"])
g1 = gbr("Copper,L1,Top" if side > 0 else "Copper,L2,Bot")
top(g1)
g1.save(d / (NAME + ("_Top.gtl" if side > 0 else "_Bot.gbl")))
drl = d / (NAME + "_NPTH.drl")
GG.drill(drl, holes, False)
t = drl.read_text(encoding="ascii").splitlines()
t = [(";%s NON-PLATED" % COMMENT) if ln.startswith(";") and "PLATED" in ln else ln for ln in t]
drl.write_text("\n".join(t) + "\n", encoding="ascii")
for f in d.iterdir():                                   # во внутренних файлах нет имени проекта
    if f.suffix.lower() in (".gko", ".gtl", ".gbl", ".drl") and re.search(r"patch24|RHCP",
                                                                          f.read_text(encoding="ascii"), re.I):
        raise SystemExit("в %s осталось внутреннее имя проекта" % f.name)
txt = ("Плата метаповерхности %s. %s\n"
       "Материал FR4 (Tg 135), толщина %s мм, фольга 35 мкм, без паяльной маски, без маркировки,\n"
       "покрытие HASL или иммерсионное золото. Размер %s x %s мм, контур в файле *_Contour.gko.\n"
       "Медь только на %s стороне (%s): %d колец. Вторая сторона без меди.\n"
       "Отверстия (все неметаллизированные, файл *_NPTH.drl): 4 x D%.1f под стойки М2,5 в (+-%.1f; +-%.1f) от центра%s.\n"
       "Координаты в мм, начало в левом нижнем углу платы, вид сверху (со стороны колец). Центр платы над центром патча.\n"
       "Наименьшая ширина полоски кольца %.2f мм, наименьший зазор между кольцами %.2f мм.\n"
       % (NAME, NOTE, ("%g" % P["tm"]).replace(".", ","), ("%g" % B).replace(".", ","), ("%g" % B).replace(".", ","),
          "верхней" if side > 0 else "нижней", "Top" if side > 0 else "Bot", len(rings), CORNER_D, CORNER, CORNER,
          (", ключ ориентации D%.1f в (0; +%.1f), совместить с ключом платы патча" % (KEY_D, KEY[1])) if use_key else
          (", ключ ориентации D%.1f в (%g; %g): смещён от ключа платы патча вдоль кромки, в штатном месте медь колец"
           % (KEY_D, KEY_XY[0], KEY_XY[1])) if KEY_XY else
          " (ключа нет: кольца рядом с его местом; ориентация по маркировке на чертеже)",
          P["wm"], min(P["pm"], P.get("pmy") or P["pm"]) - max(P["am"], P.get("amy") or P["am"])))
(d / "README.txt").write_text(txt, encoding="utf-8")
print("ok", NAME, "колец", len(rings), "до стоек %.2f мм" % hc,
      "ключ" if use_key else ("ключ смещён (%g; %g)" % KEY_XY) if KEY_XY else "без ключа")
