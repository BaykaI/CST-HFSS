# -*- coding: utf-8 -*-
"""Черновой рендер чертежей для проверки глазами (review/sheet_N.png)."""
import json
import sys
from pathlib import Path
sys.path.insert(0, r"C:\WORK\prod\patch22")
import draw22
import geom22
import recipes as R

W = Path(r"C:\WORK\prod\patch22")
src = W / "runs" / "prod" / "params.txt"
if src.exists():
    P = {ln.split("=")[0]: float(ln.split("=")[-1].replace(",", ".")) for ln in src.read_text(errors="replace").splitlines() if "=" in ln}
else:
    J = json.load(open(W / "runs" / "inspect" / "inspect.json", encoding="utf-8"))
    P = {k: v[1] for k, v in J["params"].items()}
    P.update(R.P_LOSS); P.update(R.P_MECH); P.update(R.P_SMA)
G = geom22.build(P)
BOM = [["Поз.", "Наименование", "Кол.", "Ед.", "Примечание"],
       ["1", "Плата А (питание) A_FEED", "1", "шт.", "FR4 1,5"],
       ["2", "Плата Б (патч) B_PATCH", "1", "шт.", "FR4 1,5"],
       ["3", "Штырь D3,2 x 11,0", "1", "шт.", "медь М1"]]
NOTE = "Порядок сборки:\n1) первая строка текста примерно такой длины как надо\n2) ...\n3) ..."
print(draw22.render(G, P, BOM, NOTE, W / "review" / "draft.pdf", W / "review"))
