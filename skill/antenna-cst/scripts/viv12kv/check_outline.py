# Сверка восстановленного контура лапы с оцифровкой рис. 3
import sys
sys.path.insert(0, r"C:\WORK\viv12kv")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import vivlib as V

P = dict(V.BASE)
pts = np.array(V.arm_outline(P))
L = np.loadtxt(r"C:\WORK\viv12kv\digit_left.txt")
Rr = np.loadtxt(r"C:\WORK\viv12kv\digit_right.txt")
fig, ax = plt.subplots(figsize=(7, 9))
ax.plot(pts[:, 0], pts[:, 1], "b-", lw=1.2, label="модель (правая лапа)")
ax.plot(-pts[:, 0], pts[:, 1], "b-", lw=1.2)
ax.plot(L[:, 0], L[:, 1], "r.", ms=2, label="оцифровка рис. 3")
ax.plot(Rr[:, 0], Rr[:, 1], "r.", ms=2)
sl = np.array(V.slot_outline(P, P["ypla"]))
ax.fill(sl[:, 0], sl[:, 1], color="c", alpha=0.6, label="PLA")
ax.set_aspect("equal")
ax.set_xlabel("x, мм"); ax.set_ylabel("y, мм")
ax.grid(alpha=0.3)
ax.legend(loc="lower right")
ax.set_title("Лапа Вивальди 642x480: модель против рисунка статьи")
fig.tight_layout()
fig.savefig(r"C:\WORK\viv12kv\pics_outline.png", dpi=110)
# зум на горло
ax.set_xlim(-30, 30); ax.set_ylim(-20, 300)
fig.savefig(r"C:\WORK\viv12kv\pics_outline_throat.png", dpi=110)
for y in (0, 50, 100, 150, 200, 240):
    print("y=%3d  зазор щели %.2f мм" % (y, 2 * V.xs_curve(y, P)))
