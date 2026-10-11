A0 = M["ff"]["ff_2.550"]
bs = A0[A0[:, 0] == 0]
pol_x = bs[np.isclose(np.round(bs[:, 1]) % 360, 0)][0, 3] > bs[np.isclose(np.round(bs[:, 1]) % 360, 0)][0, 5]
PE, PH = (0, 90) if pol_x else (90, 0)        # E-плоскость по поляризации (Eθ в φ=0 -> вдоль x)
POLAX = "x (поперёк микрополоски, вдоль плеч U-щелей)" if pol_x else "y (вдоль микрополоски)"
RT = [-20, -10, 0, 10]


def rlabel_angle(curves, win=12):
    """Угол подписей радиальной шкалы: сектор, где кривые дальше всего от радиусов подписей (подписи не ложатся на кривые)."""
    best, ang = -1, 112
    for c in range(-180, 180, 3):
        if abs(c) < 25 or abs(abs(c) - 90) < 6 or abs(abs(c) - 180) < 8 or abs(abs(c) - 45) < 5 or abs(abs(c) - 135) < 5:
            continue                                   # не на линиях угловой сетки и не у главного лепестка
        dmin = 1e9
        for th, g in curves:
            dg = np.degrees(th)
            sel = np.abs(((dg - c + 180) % 360) - 180) <= win
            for t in RT:
                dmin = min(dmin, np.min(np.abs(g[sel] - t)) if sel.any() else 1e9)
        if dmin > best:
            best, ang = dmin, c
    return ang


def plot_cuts(Rr, fname, title, store):
    fig, axs = plt.subplots(1, 2, figsize=(14, 7.2), subplot_kw=dict(projection="polar"))
    for a, (phi0, ttl, co, cr) in zip(axs, ((PE, "E-плоскость (φ = %d°)" % PE, 3 if PE == 0 else 5, 5 if PE == 0 else 3),
                                            (PH, "H-плоскость (φ = %d°)" % PH, 5 if PE == 0 else 3, 3 if PE == 0 else 5))):
        curves = []
        for fk, col in (("2.200", C1), ("2.550", C2), ("2.900", C3)):
            Aff = Rr["ff"]["ff_" + fk]
            th, gco = cut(Aff, phi0, co); _, gcr = cut(Aff, phi0, cr); _, gt = cut(Aff, phi0, 2)
            a.plot(th, np.maximum(gco, -30), color=col, lw=1.8, label="%d МГц, основная поляризация" % round(float(fk) * 1000))
            a.plot(th, np.maximum(gcr, -30), color=col, lw=1.0, ls="--", label="%d МГц, кросс-поляризация" % round(float(fk) * 1000))
            curves += [(th, np.maximum(gco, -30)), (th, np.maximum(gcr, -30))]
            if not store:
                continue
            deg = np.degrees(th); gmx = gt.max(); i0 = int(np.argmax(gt))
            above = gt >= gmx - 3
            j1 = i0
            while j1 > 0 and above[j1 - 1]:
                j1 -= 1
            j2 = i0
            while j2 < len(gt) - 1 and above[j2 + 1]:
                j2 += 1
            HPBW.setdefault(fk, {})[ttl[0]] = float(deg[j2] - deg[j1])
            i180 = int(np.argmin(np.abs(np.abs(deg) - 180)))
            FBR[fk] = float(gt[np.argmin(np.abs(deg))] - gt[i180])
            if ttl[0] == "E":
                XPD[fk] = float(gco[np.argmin(np.abs(deg))] - gcr[np.argmin(np.abs(deg))])
        a.set_theta_zero_location("N"); a.set_theta_direction(-1); a.set_rlim(-30, 10); a.set_rticks(RT)
        a.set_yticklabels([str(t).replace("-", "−") for t in RT])
        a.set_thetagrids(range(0, 360, 45), ["0°", "45°", "90°", "135°", "±180°", "-135°", "-90°", "-45°"])
        a.set_rlabel_position(rlabel_angle(curves))
        for tl in a.get_yticklabels():                 # подложка: подпись шкалы читается даже рядом с кривой
            tl.set_bbox(dict(fc="white", ec="none", alpha=0.85, pad=1.0)); tl.set_zorder(20); tl.set_fontsize(8.5)
        a.set_title(ttl + ", реализованное усиление, дБи", fontsize=10, pad=16)
    h_, l_ = axs[0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="lower center", ncol=3, fontsize=8.5, frameon=False)
    fig.suptitle(title + " (0° - нормаль к патчу, 180° - назад); поляризация линейная, вдоль оси " + POLAX, fontsize=10)
    fig.tight_layout(rect=(0, 0.08, 1, 0.95)); fig.savefig(d_r / fname, dpi=120); plt.close(fig)


HPBW, XPD, FBR = {}, {}, {}
plot_cuts(M, "ДН_сечения.png", "ДН производственной модели (FR4 tg 0,02, медь)", True)
plot_cuts(A, "ДН_сечения_исходная.png", "ДН исходной модели разработчика «как есть» (PEC, без потерь)", False)


# --- картинки модели и 3D-ДН из CST (обрезка фона-градиента CST; угол с осями координат не учитывается)
def crop(path, pad=25):
    im = plt.imread(path)[..., :3]
    H_, W_ = im.shape[:2]
    bg = im[:, :8].mean(axis=1, keepdims=True)
    mask = np.abs(im - bg).sum(axis=2) > 0.12
    mask[int(0.86 * H_):, int(0.86 * W_):] = False
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return im
    return im[max(0, ys.min() - pad):min(H_, ys.max() + pad), max(0, xs.min() - pad):min(W_, xs.max() + pad)]


def model_pics(tag, fname, what):
    """4 вида модели из CST: перспектива, торец SMA с портом (img_edge.py), сверху, снизу."""
    img = RUNS / tag / "img"
    views = (("model_persp.png", "Модель CST (%s): перспектива" % what),
             ("model_edge_bottom_view.png", "Вид с торца SMA (y = -%s): красный прямоугольник «1» -\n"
                                            "волноводный порт CST на торце платы А (вместо SMA)" % mm(Y)),
             ("model_top.png", "Вид сверху (плата Б, патч)"), ("model_bottom.png", "Вид снизу (земля платы А, зеркально)"))
    if not all((img / v).exists() for v, _ in views):
        print("НЕТ картинок модели", tag)
        return False
    fig, axs = plt.subplots(2, 2, figsize=(15, 11))
    for a, (v, ttl) in zip(axs.flat, views):
        a.imshow(crop(img / v)); a.axis("off"); a.set_title(ttl, fontsize=11)
    fig.tight_layout(); fig.savefig(d_r / fname, dpi=100); plt.close(fig)
    return True


model_pics(MAIN, "Модель_CST.png", "производственная: стойки, винты, площадки SMA")
model_pics("asis", "Модель_исходная.png", "исходная разработчика «как есть»")
from matplotlib import cm
from matplotlib.colors import Normalize


def ff3d(Rr, fname, title):
    fig = plt.figure(figsize=(18, 6.6))
    norm = Normalize(-20, 8)
    for i, k in enumerate(("2.200", "2.550", "2.900")):
        Aff = Rr["ff"]["ff_" + k]
        th_u = np.unique(Aff[:, 0]); ph_u = np.unique(Aff[:, 1])
        Gd = np.full((len(th_u), len(ph_u)), np.nan)
        Gd[np.searchsorted(th_u, Aff[:, 0]), np.searchsorted(ph_u, Aff[:, 1])] = Aff[:, 2]
        sl_t, sl_p = slice(None, None, 3), slice(None, None, 3)
        Gs = Gd[sl_t, sl_p]; Gs = np.c_[Gs, Gs[:, :1]]
        T, Ph = np.meshgrid(np.radians(th_u[sl_t]), np.radians(np.r_[ph_u[sl_p], ph_u[0] + 360]), indexing="ij")
        r = np.maximum(Gs + 20, 0)
        a = fig.add_subplot(1, 3, i + 1, projection="3d")
        a.plot_surface(r * np.sin(T) * np.cos(Ph), r * np.sin(T) * np.sin(Ph), r * np.cos(T), facecolors=cm.jet(norm(Gs)),
                       rstride=1, cstride=1, linewidth=0.15, edgecolor="#555555", alpha=0.9, shade=False)
        a.plot([-6, 6, 6, -6, -6], [-6, -6, 6, 6, -6], [0, 0, 0, 0, 0], color="k", lw=1.5)
        a.set_xlim(-28, 28); a.set_ylim(-28, 28); a.set_zlim(-28, 28); a.set_box_aspect((1, 1, 1))
        a.set_xlabel("x (поляризация)"); a.set_ylabel("y (к SMA: -y)"); a.set_zlabel("z (нормаль)")
        a.set_xticks([]); a.set_yticks([]); a.set_zticks([]); a.view_init(elev=18, azim=-60)
        a.set_title("%d МГц: макс. %s дБи (радиус = G + 20 дБ)" % (round(float(k) * 1000), mm(np.nanmax(Gd), 1)), fontsize=10)
    sm = cm.ScalarMappable(norm=norm, cmap="jet"); sm.set_array([])
    fig.colorbar(sm, ax=fig.axes, shrink=0.6, label="реализованное усиление, дБи")
    fig.suptitle(title)
    fig.savefig(d_r / fname, dpi=110); plt.close(fig)


ff3d(M, "ДН_3D.png", "3D ДН производственной модели (расчёт CST, сетка 3°; патч сверху, нормаль - ось z)")
ff3d(A, "ДН_3D_исходная.png", "3D ДН исходной модели разработчика «как есть» (PEC, без потерь; сетка 3°; нормаль - ось z)")


# --- допуски: по 2-3 варианта на панель
PANELS = [("Диэлектрик FR4 ниже номинала 4,45", (("prod__e42", "eps 4,2"), ("prod__e43", "eps 4,3"), ("prod__e44", "eps 4,4"))),
          ("Диэлектрик FR4 выше номинала 4,45", (("prod__e45", "eps 4,5"), ("prod__e46", "eps 4,6"), ("prod__e47", "eps 4,7"))),
          ("Воздушный зазор (стойки)", (("prod__h2_78", "зазор 7,8 мм"), ("prod__h2_81", "зазор 8,1 мм"), ("prod__h2_82", "зазор 8,2 мм"))),
          ("Толщина обеих плат ±10 %", (("prod__t135", "обе платы 1,35 мм"), ("prod__t165", "обе платы 1,65 мм"))),
          ("Толщина платы А (питание) ±10 %", (("prod__ta135", "плата А 1,35 мм"), ("prod__ta165", "плата А 1,65 мм"))),
          ("Толщина платы Б (патч) ±10 %", (("prod__tb135", "плата Б 1,35 мм"), ("prod__tb165", "плата Б 1,65 мм"))),
          ("Конструкция", (("loss", "без стоек, винтов и площадок SMA"), ("so", "стойки, без площадок SMA"), ("prodm", "стойки и винты латунные"))),
          ("Штырь и сетка", (("prod__pin32", "штырь D3,2 (в модели 3,16)"), ("prod__fine", "сетка мельче (30 шагов/λ)"))),
          ("eps 4,7: подстройка высотой стоек", (("prod__e47", "eps 4,7, стойки 8,0"), ("prod__e47__h2_78", "eps 4,7, стойки 7,8"),
                                                 ("prod__e47__h2_76", "eps 4,7, стойки 7,6")))]
TOL = []
fig, axs = plt.subplots(3, 3, figsize=(16, 13.5))
for a, (ttl, items) in zip(axs.flat, PANELS):
    bandfill(a)
    a.plot(M["f"], M["v"], color=INK, lw=1.4, label="номинал (%s)" % fv(vmax(M)))
    for (tg, lab), col in zip(items, (C1, C2, C3)):
        if tg in OPT:
            vm = vmax(OPT[tg])
            if tg not in [t for t, _, _ in TOL]:
                TOL.append((tg, lab, vm))
            a.plot(OPT[tg]["f"], OPT[tg]["v"], color=col, lw=1.6, ls={C1: "-", C2: "--", C3: "-."}[col], label="%s (%s)" % (lab, fv(vm)))
    a.axhline(1.4, color=INK, ls=":", lw=1)
    a.set_xlim(2.1, 3.0); a.set_ylim(1, 2.5); a.grid(alpha=0.3); a.set_title(ttl, fontsize=10); a.legend(fontsize=8, loc="upper center")
    a.set_xlabel("Частота, ГГц"); a.set_ylabel("КСВН")
for a in list(axs.flat)[len(PANELS):]:
    a.axis("off")
fig.suptitle("Допуски и проверки: КСВН производственной модели (в скобках - максимум в полосе 2,2-2,9 ГГц, края полосы включены;\n"
             "точки - требование 1,4)", fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(d_r / "Допуски.png", dpi=110); plt.close(fig)

