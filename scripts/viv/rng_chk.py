import sys, math, numpy as np, os
os.environ.setdefault("CORE_FMT", "core_s3.8_M4pi1200_Lf60_Mp1200_Lp6.38_m%+.2f")
os.environ.setdefault("ATT_FMT", "att_M4pi1200_La22_Lr14_Lt4_tf0.1_s3.8_La20_Rs100_m%g")
os.environ.setdefault("TR_TAG", "trS38_full")
sys.path.insert(0, r"C:\WORK\viv")
import sysmodel2 as sm
mx = 0
for b in ((0,0),(30,0),(30,90),(30,45),(30,135),(30,180),(30,270),(30,225),(30,315)):
    m, ma, uu, vv, t = sm.steer(*b)
    adv=np.array([float(sm._advF[1](mi)) for mi in m]); mx=max(mx, adv.max())
    print(b, "%.0f" % math.degrees(adv.max()), end="; ")
print("\nмакс %.0f° из %.0f°" % (math.degrees(mx), math.degrees(sm.ADV_MAX)))
