# -*- coding: utf-8 -*-
"""Чётная и нечётная моды по S-параметрам (возбуждение портов 1 и 3 синфазно и противофазно).
Первый максимум |Г| моды отвечает четверти волны, по нему оценка Z моды: python modes.py <имя> ... [-t]"""
import sys
import numpy as np
import langemetrics as lm
from pathlib import Path


def first_max(f, g):
    a = np.abs(g)
    for i in range(2, len(f) - 2):
        if a[i] >= a[i - 1] and a[i] > a[i + 1] and a[i] > 0.3 and a[i] >= a[max(0, i - 15):i + 15].max() - 1e-12:
            return f[i], a[i]
    k = int(np.argmax(a))
    return f[k], a[k]


def diag(f, S):
    ge, go = S[:, 0, 0] + S[:, 2, 0], S[:, 0, 0] - S[:, 2, 0]
    fe, ae = first_max(f, ge)
    fo, ao = first_max(f, go)
    ze = 50 * np.sqrt((1 + min(ae, 0.999)) / (1 - min(ae, 0.999)))
    zo = 50 / np.sqrt((1 + min(ao, 0.999)) / (1 - min(ao, 0.999)))
    return dict(fe=float(fe), ge=float(ae), Ze=float(ze), fo=float(fo), go=float(ao), Zo=float(zo))


if __name__ == "__main__":
    tab = "-t" in sys.argv
    for tag in [a for a in sys.argv[1:] if a != "-t"]:
        f, S = lm.read_snp(Path(r"C:\WORK\lange\results") / (tag + ".s4p"))
        d = diag(f, S)
        print("%-16s чётная: |Г| %.3f на %.1f ГГц (Ze около %.0f Ом); нечётная: |Г| %.3f на %.1f ГГц (Zo около %.1f Ом)"
              % (tag, d["ge"], d["fe"], d["Ze"], d["go"], d["fo"], d["Zo"]))
        if tab:
            ge, go = S[:, 0, 0] + S[:, 2, 0], S[:, 0, 0] - S[:, 2, 0]
            for fq in np.arange(2, 22.1, 1.0):
                k = int(np.argmin(abs(f - fq)))
                print("   %5.1f  |Ге| %.3f  |Го| %.3f" % (f[k], abs(ge[k]), abs(go[k])))
