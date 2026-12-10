# -*- coding: utf-8 -*-
import cadquery as cq, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import importlib.util, sys
spec = importlib.util.spec_from_file_location("gp", __file__.replace("view.py", "gen_print.py"))
def mesh(s):
    v, t = s.val().tessellate(0.2, 0.3)
    V = np.array([[p.x, p.y, p.z] for p in v]); return V[np.array(t)]
if __name__ != "__main__": pass
import gen_print as G
fig = plt.figure(figsize=(13, 6.5))
for k, (title, parts) in enumerate((("Сборка: колпак + юбка на грани ящика", [(G.cap(), "#d9a441"), (G.skirt(), "#7fa6c9")]),
                                     ("Разнесено", [(G.cap().translate((0, 0, 60)), "#d9a441"), (G.skirt(), "#7fa6c9")]))):
    ax = fig.add_subplot(1, 2, k + 1, projection="3d")
    for s, c in parts:
        tri = mesh(s)
        ax.add_collection3d(Poly3DCollection(tri, facecolors=c, edgecolors=c, linewidths=0.1, shade=True, lightsource=matplotlib.colors.LightSource(315, 45)))
    face = np.array([[[-150, -150, -0.1], [150, -150, -0.1], [150, 150, -0.1], [-150, 150, -0.1]]])
    ax.add_collection3d(Poly3DCollection(face, facecolor="#9a9a9a", alpha=0.5))
    ax.set_xlim(-150, 150); ax.set_ylim(-150, 150); ax.set_zlim(-20, 120); ax.set_box_aspect((1, 1, 0.47))
    ax.view_init(28, -60); ax.set_axis_off(); ax.set_title(title, fontsize=12)
plt.tight_layout(); plt.savefig("детали_PETG.png", dpi=110)
