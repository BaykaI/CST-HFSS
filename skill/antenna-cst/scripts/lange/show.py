# -*- coding: utf-8 -*-
"""Таблица S-параметров варианта по частотам: python show.py <имя> [<имя> ...]"""
import sys
import numpy as np
import langemetrics as lm
from pathlib import Path
for tag in sys.argv[1:]:
    f, S = lm.read_snp(Path(r"C:\WORK\lange\results") / (tag + ".s4p"))
    c = lm.curves(f, S)
    print(tag)
    print("   f     S11    S21    S31    S41   imb    dph   loss  S22   S33   S44")
    for fq in (9, 10, 10.7, 11.5, 12.6, 13.5, 14.5, 15.2, 16):
        k = int(np.argmin(abs(f - fq)))
        print("%5.1f %6.1f %6.2f %6.2f %6.1f %6.2f %6.1f %5.2f %5.1f %5.1f %5.1f" % (
            f[k], c["s11"][k], c["s21"][k], c["s31"][k], c["s41"][k], c["imb"][k], c["dph"][k], c["loss"][k],
            lm.db(S[k, 1, 1]), lm.db(S[k, 2, 2]), lm.db(S[k, 3, 3])))
