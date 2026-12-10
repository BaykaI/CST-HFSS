# -*- coding: utf-8 -*-
"""Лучший из кандидатов по FD при обычном полиамиде: наименьший наибольший K_стU в B8 и B3, минимумы внутри полос."""
import json
import sys
from pathlib import Path
FD = Path(r"C:\WORK\cube_ant\fdcheck")
BANDS = {"B8": (0.880, 0.960), "B3": (1.710, 1.880)}


def score(tag):
    m = json.load(open(FD / (tag + "_fd") / "metrics.json", encoding="utf-8"))["metrics"]
    s = max(m[b]["kmax"] for b in BANDS)
    for b, (a, c) in BANDS.items():
        if not any(a <= f <= c for f, k in m[b]["mins"]):
            s += 0.1
        s += sum(0.03 for f, k in m[b]["mins"] if f < a or f > c)
    return s


tags = sys.argv[1:]
best = min(tags, key=score)
sys.stderr.write("оценки: %s -> %s\n" % (", ".join("%s %.4f" % (t, score(t)) for t in tags), best))
print(best)
