import sys, json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, explore
P0 = json.load(open("fit_symq.json"))["K1_a25_g24"]
def mk(a, b, d1, d2, x=0, y=0):
    p = dict(P0, f1=P0["f1"] - x * 1e-3, f2=P0["f2"] + y * 1e-3, fr1=P0["fr1"] + d1 * 1e-3, fr2=P0["fr2"] + d2 * 1e-3)
    p.update(K1=P0["K1"] * a, K1i=P0["K1i"] * a, K2=P0["K2"] * b, K2i=P0["K2i"] * b,
             Bre=P0["Bre"] * np.sqrt(a), Bim=P0["Bim"] * np.sqrt(a), B2re=P0["B2re"] * np.sqrt(b), B2im=P0["B2im"] * np.sqrt(b))
    return p
for a, b, d1, d2 in ((0.63, 1.08, -122, 34), (0.8, 1.08, -122, 34), (1.0, 1.08, -122, 34), (1.2, 1.08, -122, 34), (0.4, 1.08, -122, 34),
                     (0.63, 1.08, -60, 34), (0.63, 1.08, -180, 34), (0.63, 1.08, -122, 100), (0.63, 1.08, -122, -30),
                     (0.63, 0.8, -122, 34), (0.63, 1.3, -122, 34), (1.0, 1.0, -122, 34), (1.0, 1.0, -80, 34), (1.0, 1.0, -160, 60), (1.0, 0.9, -140, 0),
                     (0.8, 0.8, -122, 34), (0.8, 1.0, -160, 34)):
    explore.summ(mk(a, b, d1, d2), "K1 x%.2f K2 x%.2f fr1 %+d fr2 %+d" % (a, b, d1, d2))
print("B не масштабировать (B1 = B2 как у кольца):")
for a, b, d1, d2 in ((0.63, 1.08, -122, 34), (1.0, 1.08, -122, 34)):
    p = mk(a, b, d1, d2); p.update(Bre=P0["Bre"], Bim=P0["Bim"], B2re=P0["B2re"], B2im=P0["B2im"])
    explore.summ(p, "K1 x%.2f K2 x%.2f fr1 %+d fr2 %+d" % (a, b, d1, d2))
