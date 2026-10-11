import numpy as np

files = {"как рассчитано (зазор 0,4)": r"C:\WORK\antenna_check\FINAL_antenna\antenna_final_S11.txt",
         "меандр подключён к рамке": r"C:\WORK\antenna_check\var_conn\antenna_final_S11.txt",
         "без меандра": r"C:\WORK\antenna_check\var_none\antenna_final_S11.txt"}
for name, fn in files.items():
    rows = []
    for line in open(fn, encoding="utf-8", errors="ignore"):
        p = line.replace(",", ".").split()
        try:
            rows.append([float(x) for x in p])
        except ValueError:
            continue
    a = np.array([r for r in rows if len(r) == 2])          # f, ГГц | |S11|, дБ
    f = a[:, 0] * 1000
    s = 10 ** (a[:, 1] / 20)
    v = (1 + s) / (1 - np.clip(s, 0, 0.999))
    lo = (f >= 824) & (f <= 960)
    hi = (f >= 1710) & (f <= 1990)
    print("%-28s КСВН макс 824-960: %5.2f | 1710-1990: %5.2f" % (name, v[lo].max(), v[hi].max()))
