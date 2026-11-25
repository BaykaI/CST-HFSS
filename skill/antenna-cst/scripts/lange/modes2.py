# -*- coding: utf-8 -*-
"""Моды в рабочей полосе: |Ге|, |Го|, разность фаз передачи мод arg(Те/То). У идеального моста |Ге| = |Го| = C, arg = 0."""
import sys
import numpy as np
import langemetrics as lm
from pathlib import Path
FQ = (10.7, 11.65, 12.6, 13.55, 14.5)


def resid(f, S, fq=FQ):
    ge, go = S[:, 0, 0] + S[:, 2, 0], S[:, 0, 0] - S[:, 2, 0]
    te, to = S[:, 1, 0] + S[:, 3, 0], S[:, 1, 0] - S[:, 3, 0]
    out = []
    for q in fq:
        k = int(np.argmin(abs(f - q)))
        out.append((abs(ge[k]), abs(go[k]), float(np.degrees(np.angle(te[k] / to[k]))), abs(te[k]), abs(to[k]),
                    float(np.degrees(np.angle(-ge[k] / go[k])))))
    return np.array(out)


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        f, S = lm.read_snp(Path(r"C:\WORK\lange\results") / (tag + ".s4p"))
        r = resid(f, S)
        print("%-12s |Ге| %s  |Го| %s  arg Те/То %s  arg(-Ге/Го) %s" % (
            tag, " ".join("%.2f" % v for v in r[:, 0]), " ".join("%.2f" % v for v in r[:, 1]),
            " ".join("%+4.0f" % v for v in r[:, 2]), " ".join("%+4.0f" % v for v in r[:, 5])))
