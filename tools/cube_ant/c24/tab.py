# -*- coding: utf-8 -*-
"""Таблица ДН по углу места (КНД = G/tot) для тегов по приставкам: python tab.py ПРИСТАВКА [...]"""
import sys, json, math
sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import el
q = json.load(open(r"C:\WORK\cube_ant\c24\q24.json", encoding="utf-8"))
pre = tuple(sys.argv[1:]) + ("C24A_base", "C24A_col_D80")
for t, _ in q:
    if not t.startswith(pre):
        continue
    try:
        r = el.el(t)
    except Exception:
        print("%-20s нет" % t); continue
    s = []
    for f in ("0.920", "1.795"):
        x = r[f]; d = -10 * math.log10(max(x["tot"], 1e-9))
        s.append("%s e %+3.0f D0 %+5.1f D+10 %+5.1f D-10 %+5.1f up %2.0f%% az %.1f tot %.2f" % (
            f, x["e_max"], x["D0"], x["gp10"] + d, x["gm10"] + d, 100 * x["up_share"], x["az_rip"], x["tot"]))
    print("%-20s" % t, " | ".join(s))
