from pathlib import Path
p = Path(r"C:\WORK\diel\cst\stand_view.py"); s = p.read_text(encoding="utf-8")
old_start = s.index("    fig = plt.figure(figsize=(17, 8))")
old_end = s.index("    fig.suptitle(")
new = '''    fig = plt.figure(figsize=(18, 13))
    views = [("Измерение: прижим пружинами 2×200 Н, эксцентрик не касается траверсы", False,
              (-75, 140), (-60, 75), (-50, 75), (24, -62)),
             ("Смена образца: эксцентрик отвёл траверсу на 11 мм, вставка снята со штифтов", True,
              (-75, 140), (-60, 75), (-50, 75), (24, -62)),
             ("Крупно (закрыто): порт 1 со штифтами, вставка с ручкой, порт 2", False,
              (-30, 45), (-45, 45), (-40, 40), (18, -40)),
             ("Крупно (открыто): штифты порта 1 и вставка с образцом", True,
              (-30, 50), (-45, 45), (-40, 75), (18, -40))]
    for k, (title, opened, zl, xl, yl, vw) in enumerate(views):
        ax = fig.add_subplot(2, 2, k + 1, projection="3d")
        V, C = [], []
        for nm, t in parts.items():
            comp, solid = nm.split("__")
            t = t.copy()
            if opened:
                if comp in MOVING or solid.startswith(("KVP2", "Port2")):
                    t[..., 2] += 11
                if comp.startswith("Insert") or comp == "Sample":
                    t[..., 1] += 32
                    t[..., 2] += 4
                if solid == "CamDisc":
                    t[..., 2] += 11
            v = t[:, :, [2, 0, 1]]
            keep = ((v[..., 0] >= zl[0] - 5) & (v[..., 0] <= zl[1] + 5)).all(axis=1)
            v = v[keep]
            if not len(v):
                continue
            n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            sh = 0.45 + 0.55 * np.abs(n @ light)
            key = next((p for p in COL if comp.startswith(p)), "Hardware")
            base = np.array(matplotlib.colors.to_rgb(COL[key]))
            V.append(v)
            C.append(np.clip(base[None] * sh[:, None], 0, 1))
        ax.add_collection3d(Poly3DCollection(np.concatenate(V), facecolor=np.concatenate(C), edgecolor="none"))
        ax.set_xlim(*zl)
        ax.set_ylim(*xl)
        ax.set_zlim(*yl)
        ax.set_box_aspect((zl[1] - zl[0], xl[1] - xl[0], yl[1] - yl[0]))
        ax.view_init(elev=vw[0], azim=vw[1])
        ax.set_xlabel("z (ось канала), мм", labelpad=8)
        ax.set_ylabel("x", labelpad=6)
        ax.set_zlabel("y", labelpad=4)
        ax.set_title(title, fontsize=10, pad=0)
'''
s = s[:old_start] + new + s[old_end:]
s = s.replace("fig.subplots_adjust(left=0.0, right=1.0, top=0.9, bottom=0.02, wspace=0.0)",
              "fig.subplots_adjust(left=0.0, right=1.0, top=0.94, bottom=0.02, wspace=0.0, hspace=0.08)")
p.write_text(s, encoding="utf-8")
