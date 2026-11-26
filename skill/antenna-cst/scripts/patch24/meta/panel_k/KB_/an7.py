# -*- coding: utf-8 -*-
import json, sys
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
from an1 import line, bstr
T = json.load(open(r"C:\WORK\patch24\meta\panel_k\KB_\table2.json", encoding="utf-8"))
T = [r for r in T if "ff" not in r["extra"]]
print("== w14 >= 270 и КЭ245 >= 0,72")
for r in sorted([r for r in T if r["w14"] >= 270 and r["e245"] >= 0.72], key=lambda r: -r["w14"]): print(line(r)[:250])
print("== граница: наибольшая w14 при КЭ245 >= порога и wE >= 60, Kmax <= 1,35")
for thr in (0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95):
    c = [r for r in T if r["e245"] >= thr and r["kmax"] <= 1.35 and (r["we"] >= 60 or thr < 0.7)]
    if c:
        r = max(c, key=lambda r: r["w14"]); print("КЭ>=%.2f: " % thr + line(r)[:240])
print("== граница: наибольшая wE при w14 >= порога")
for thr in (150, 180, 200, 220, 240, 260, 280, 300, 320, 340):
    c = [r for r in T if r["w14"] >= thr and r["kmax"] <= 1.4]
    if c:
        r = max(c, key=lambda r: r["we"]); print("w14>=%d: " % thr + line(r)[:240])
