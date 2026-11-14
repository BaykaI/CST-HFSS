# -*- coding: utf-8 -*-
"""stand.py: плоскости калибровки по умолчанию - торцы портов (TRL/SOLT на пластинах-мерах), команда verify."""
from pathlib import Path

p = Path(r"C:\WORK\diel\stand_ctrl\stand.py")
s = p.read_text(encoding="utf-8")
R = [
    ('''  python stand.py check ref.s2p new.s2p     контроль стыка: дрейф |S21|, фазы, функция потерь
''', '''  python stand.py check ref.s2p new.s2p     контроль стыка: дрейф |S21|, фазы, функция потерь
  python stand.py verify файл.s2p --std thru|short|l8|l4|line [--h 6.731]
                                            проверка калибровки по пластине-мере, снятой как объект:
                                            thru - пустая 15, short - сплошная, l8/l4 - КЗ двойная λ/8 / λ/4
                                            (--h - фактическая глубина кармана), line - 21,7

Калибровка (Калибровка_стенда.txt): TRL на пластинах (прямое 15 = 50,03 пс, КЗ сплошная, линия 21,7 = 72,38 пс),
плоскости отсчёта - торцы портов -> расчёт с --cal faces (по умолчанию).
'''),
    ('''def process(s2p, L, d=None, eps0=None, empty=None, out=None, cal="thru0"):''',
     '''def verify(s2p, std, h=None, L=None):
    """Проверка калибровки: мера, снятая как объект, против своей модели (плоскости - торцы портов)."""
    f, S = nw.read_s2p(s2p)
    g0 = nw.gamma_air(f, A_MM * 1e-3)
    sel = (f >= F_LO) & (f <= F_HI)
    if std in ("thru", "line"):
        Lm = (L if L else (L_PLATE if std == "thru" else 21.7)) * 1e-3
        T = np.exp(-g0 * Lm)
        e_mag = np.abs(20 * np.log10(np.abs(S[:, 1, 0]) / np.abs(T)))
        e_ph = np.abs(np.degrees(np.angle(S[:, 1, 0] / T)))
        r = 20 * np.log10(np.maximum(np.abs(S[:, 0, 0]), np.abs(S[:, 1, 1])) + 1e-12)
        print(f"{std}: |S21| откл. ≤ {e_mag[sel].max():.3f} дБ, фаза ≤ {e_ph[sel].max():.2f}°, "
              f"остаточное отражение ≤ {r[sel].max():.1f} дБ  (хорошо: 0,02 дБ, 0,5°, −40 дБ)")
        return
    hh = 0.0 if std == "short" else (h if h else (3.363 if std == "l8" else 6.725))
    G = -np.exp(-2 * g0 * hh * 1e-3)
    for i, nm in ((0, "S11"), (1, "S22")):
        e_mag = np.abs(20 * np.log10(np.abs(S[:, i, i])))
        e_ph = np.abs(np.degrees(np.angle(S[:, i, i] / G)))
        print(f"{std} {nm}: |Г| откл. ≤ {e_mag[sel].max():.3f} дБ, фаза откл. ≤ {e_ph[sel].max():.2f}°  (хорошо: 0,05 дБ, 1°)")
    iso = 20 * np.log10(np.maximum(np.abs(S[:, 1, 0]), np.abs(S[:, 0, 1])) + 1e-15)
    print(f"{std}: развязка портов {-iso[sel].max():.0f} дБ (должно быть > 60)")


def process(s2p, L, d=None, eps0=None, empty=None, out=None, cal="faces"):'''),
    ('''    p.add_argument("cmd", choices=["state", "open", "close", "stop", "reset", "jog", "sweep", "measure",
                                   "session", "check", "process"])''',
     '''    p.add_argument("cmd", choices=["state", "open", "close", "stop", "reset", "jog", "sweep", "measure",
                                   "session", "check", "process", "verify"])
    p.add_argument("--std", choices=["thru", "short", "l8", "l4", "line"], default="thru", help="мера для verify")
    p.add_argument("--h", type=float, default=None, help="фактическая глубина кармана меры КЗ, мм")'''),
    ('''    p.add_argument("--cal", choices=["thru0", "faces"], default="thru0",''',
     '''    p.add_argument("--cal", choices=["thru0", "faces"], default="faces",'''),
    ('''    if a.cmd == "check":''', '''    if a.cmd == "verify":
        verify(a.args[0], a.std, a.h)
        return
    if a.cmd == "check":'''),
]
for o, n in R:
    assert o in s, o[:60]
    s = s.replace(o, n)
p.write_text(s, encoding="utf-8")
print("ok")
