# -*- coding: utf-8 -*-
"""Правки размеров в плагинах gh_ant под шрифт ЕСКД 3,5 мм (наезды текста на линии; резерв плагинов —
C:\\WORK\\gost_redo\\backup\\scripts\\gh_ant\\ants)."""
from pathlib import Path

A = Path(r"C:\WORK\gh_ant\ants")
JOBS = {
    "vivaldi_24_rt5880.py": [
        ('        ((0, Y), (cx, Y), 22, None, "h"),                                      # ось щели от левой кромки',
         '        ((0, 0), (cx, 0), -12, None, "h"),                                     # ось щели от левой кромки (внизу)'),
        ('dict(leader=(cx, ys - 0.15), dx=-14, dy=30, text="щель %s (верх)" % _f(P["Ws"], 3)),',
         'dict(leader=(cx, ys - 0.15), dx=-4, dy=34, text="щель %s (верх)" % _f(P["Ws"], 3)),')],
    "vivaldi_5p8_fr4.py": [
        ('        ((0, Y), (cx, Y), 22, None, "h"),                                      # ось щели от левой кромки',
         '        ((0, 0), (cx, 0), -12, None, "h"),                                     # ось щели от левой кромки (внизу)')],
    "_kdext.py": [
        ('        ((x2, y1), (x2, y2), 14, None, "v"),',
         '        ((x1, y1), (x1, y2), ("at", x1, -14), None, "v"),                     # цепочкой с отступом снизу')],
    "p24_2x2_ro3006.py": [
        ('dx=12, dy=-6, text="линия 50 Ом %s" % f_(P["W_50ohm"])))',
         'dx=-10, dy=-14, text="линия 50 Ом %s" % f_(P["W_50ohm"])))')],
    "arr_2x4_24_rt5880.py": [], "arr_4x4_24_rt5880.py": [],
    "array4x4_6_edge_fr4.py": [
        ('        ((0, yt + l), (xl, yt + l), ("at", yt + l, 8), None, "h"),\n'
         '        ((xl, yt + l), (xl + w, yt + l), ("at", yt + l, 8), None, "h"),\n'
         '        ((xl, yt + l), (xl + 30, yt + l), ("at", yt + l, 18), None, "h"),',
         '        ((0, yt + l), (xl, yt + l), ("at", 125.0, 8), None, "h"),          # над платой (1:1 — тесно внутри)\n'
         '        ((xl, yt + l), (xl + w, yt + l), ("at", 125.0, 8), None, "h"),\n'
         '        ((xl, yt + l), (xl + 30, yt + l), ("at", 125.0, 18), None, "h"),'),
        ('        ((xl, 0), (xl, yb), ("at", xl, -6), None, "v"),\n'
         '        ((xl, yb), (xl, yb + 30), ("at", xl, -6), None, "v"),',
         '        ((xl, 0), (xl, yb), ("at", 0.0, -10), None, "v"),                  # слева от платы\n'
         '        ((xl, yb), (xl, yb + 30), ("at", 0.0, -10), None, "v"),')],
}
for fn, reps in JOBS.items():
    p = A / fn
    s = p.read_text(encoding="utf-8")
    if fn.startswith("arr_") and "rt5880" in fn:
        old = "(q[0] + 0.3, q[3], 6, 20,"
        if old in s:
            s = s.replace(old, "(q[0] + 0.3, q[3], 6, 8,")
            print(fn, "dy 20 -> 8")
        else:
            print(fn, "!! нет", old)
    for a, b in reps:
        if a in s:
            s = s.replace(a, b)
            print(fn, "ok")
        elif b in s:
            print(fn, "уже")
        else:
            print(fn, "!! НЕ НАЙДЕНО:", a[:70])
    p.write_text(s, encoding="utf-8")
