# -*- coding: utf-8 -*-
"""Доля годных доводки под полиимидную плёнку (номинал FR_pirp_fd по FD) с чувствительностями, перенесёнными с
финалиста (модель с воздухом 0,1). Оценка, не расчёт допусков этой точки.
  python -B mc_pirp.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import mc  # noqa: E402

OUT = Path(r"C:\WORK\cube_ant\fdretune")


def main():
    res = {}
    for nm in ("FR_pi_fd", "FR_pirp_fd"):
        if not mc.have(nm):
            continue
        zn = mc.zb(nm)
        k8, k3, _ = mc.kmax(zn[None, :])
        row = {"nom": [float(k8[0]), float(k3[0])]}
        for se in (0.0125, 0.025):
            d = mc.draw(40000, se, seed=11)
            row["y_%g" % se] = mc.yield_of(mc.zsample(d, "q", znom=zn))
            row["trim_%g" % se] = mc.trim_yield(d, "q", zn, 0.047)
        res[nm] = row
        print(nm, json.dumps(row), flush=True)
    (OUT / "mc_pirp.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
