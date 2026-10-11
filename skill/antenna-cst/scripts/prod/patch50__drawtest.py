import sys
from pathlib import Path
sys.path.insert(0, r"C:\WORK\prod\patch50")
import p50lib as L, p50extra as X, geom50, drawings50 as D
P = dict(L.P0); P["t"] = 0.035; P["t_"] = 0.035
G = geom50.build(P, X.EXTRA_PARAMS)
out = Path(r"C:\WORK\prod\patch50\_dt"); out.mkdir(exist_ok=True)
print(D.make_drawings(out, "test", P, X.EXTRA_PARAMS, G, r"C:\WORK\prod\patch50\review"))
