# Проверка контура с гофрами на тыльной кромке
import sys
sys.path.insert(0, r"C:\WORK\viv12kv")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import vivlib as V

P = dict(V.BASE)
P.update(nc=14, cw=5.0, cd=30.0, cp=16.0, cy0=170.0)
pts = np.array(V.arm_outline(P))
fig, ax = plt.subplots(figsize=(7, 7))
ax.plot(pts[:, 0], pts[:, 1], "b-", lw=1)
ax.plot(-pts[:, 0], pts[:, 1], "b-", lw=1)
ax.set_aspect("equal")
ax.grid(alpha=0.3)
ax.set_title("Лапы с гофрами на тыльной кромке (пример)")
fig.savefig(r"C:\WORK\viv12kv\pics_corr_test.png", dpi=90)
print("точек контура:", len(pts))
