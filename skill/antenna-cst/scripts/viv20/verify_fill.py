# -*- coding: utf-8 -*-
"""Проверка итоговой Вивальди с заполненным стыком линия-шлейф (как в Gerber пакета): брусок x 7,1537-8,3187,
y 52,1127-54,9627, z -0,035-0, объединён с ant:Line. FD fdx, только S11."""
import json
import sys

sys.path.insert(0, r"C:\WORK\viv20")
import viv20 as vv  # noqa: E402

orig = vv.build


def build_fill(prj, P, ff, M):
    orig(prj, P, ff, M)
    prj.model3d.add_to_history(
        "fill stub joint",
        'With Brick\n.Reset\n.Name "Fill"\n.Component "ant"\n.Material "Cu"\n.Xrange "7.1537", "8.3187"\n'
        '.Yrange "52.1127", "54.9627"\n.Zrange "-0.035", "0"\n.Create\nEnd With\nSolid.Add "ant:Line", "ant:Fill"')


vv.build = build_fill
P = json.load(open(r"C:\WORK\viv20\v20_final.json", encoding="utf-8"))["P"]
de = vv.start_de()
vv.run(de, P, "f20_fill_fdx", ff_freqs=(), mesh="fdx")
