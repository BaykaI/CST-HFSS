import json, numpy as np
from strict_lib import sll_strict
from metrics import TH, PH
exec(open("fwset_check.py",encoding="utf-8").read().split("def sll1d")[0].split("FR = ")[1].join(["FR = ",""]) if False else "")
def pattern(name, f):
    S = json.load(open(r"work\%s_out\summary.json" % name, encoding="utf-8"))
    a = np.loadtxt(S["ff"][f]["file"])
    Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
    Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
    Eco = Et * np.sin(ph) + Ep * np.cos(ph)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * np.sin(th)).sum() * np.radians(1) * np.radians(3)) + 1e-30)
import sys
NM=sys.argv[1]; TT=int(sys.argv[2]); PP=int(sys.argv[3])
for f in ("33","34","35"):
    D = pattern(NM, f); up = TH<=90
    s = sll_strict(D, TT, PP)
    Du=D[up]; pk=Du.max(); i,j=np.unravel_index(Du.argmax(),Du.shape)
    # level near target
    print(f, "strict %.1f"%s, "pk at th=%d ph=%d"%(TH[i],PH[j]), "D(20,0)=%.1f"%(D[20,0]-pk), "D(20,180)=%.1f"%(D[20,60]-pk))
    # print cut of phi=0/180 along x
    row=[D[t,0]-pk for t in range(0,60,4)]; row2=[D[t,60]-pk for t in range(0,60,4)]
    print("  phi0  ", " ".join("%.0f"%v for v in row)); print("  phi180", " ".join("%.0f"%v for v in row2))
