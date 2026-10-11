def sheet4(pdf, G, P, snap):
    fig = plt.figure(figsize=(11.69, 8.27))
    frame(fig, "Плата Б (патч) - верхний слой (Top): патч с двумя U-щелями, FR4 %s мм" % mm(G["h3"], 1), 4)
    X, Y = G["dX"] / 2, G["dY"] / 2
    x0, x1, y0, y1 = G["patch"]["rect"]
    U1, U2 = G["patch"]["U1"], G["patch"]["U2"]
    # ---------------- основной вид (слева сверху)
    ax = fig.add_axes([0.02, 0.29, 0.48, 0.63])
    board_rect(ax, G)
    draw_patch(ax, G)
    draw_holes(ax, G["holes_B"])
    axes_cross(ax, G)
    ax.set_xlim(-X - 12, X + 12); ax.set_ylim(-Y - 14, Y + 10); ax.set_aspect("equal"); ax.axis("off")
    hdim(ax, -X, X, -Y, -Y, -Y - 9, mm(2 * X), fs=8)
    vdim(ax, -Y, Y, X, X, X + 5, mm(2 * Y), fs=8)
    # подписи a и b сдвинуты вдоль размерных линий с осевых x = 0 / y = 0
    hdim(ax, x0, x1, y1, y1, y1 + 4.5, "a = %s" % mm(x1 - x0), fs=8, tx=x0 + 0.27 * (x1 - x0))
    vdim(ax, y0, y1, x0, x0, x0 - 6, "b = %s" % mm(y1 - y0), fs=8, ty=y0 + 0.76 * (y1 - y0))
    hdim(ax, x0, 0, y0, -U2["yb"] - U2["w"] / 2, y0 - 4.5, mm(-x0), fs=7.5)
    hdim(ax, 0, x1, None, y0, y0 - 4.5, mm(x1), fs=7.5)
    note(ax, (P["k_x"], 0.8), (27, 12), "ключ D%s" % mm(P["d_key"], 1), fs=7.5, ha="center", va="bottom")
    note(ax, (-0.9, 1.2), (-26, Y + 3), "отв. штыря D%s +0,1\n(металлиз.)" % mm(gm.PIN_HOLE, 1), fs=7.5, ha="center", va="bottom")
    ax.add_patch(Rectangle((-15, -12.5), 30.5, 25, fc="none", ec="#c0392b", lw=0.9, ls="--", zorder=8))
    ax.text(15.5, 13.0, "узел Б", color="#c0392b", fontsize=8, ha="right", va="bottom", zorder=ZT)
    # ---------------- узел Б (справа сверху)
    az = fig.add_axes([0.51, 0.40, 0.47, 0.51])
    board_rect(az, G)
    draw_patch(az, G)
    draw_holes(az, G["holes_B"])
    az.plot([-14.2, 14.6], [0, 0], "k-.", lw=0.3, zorder=7); az.plot([0, 0], [-12.0, 12.0], "k-.", lw=0.3, zorder=7)
    az.set_xlim(-17.5, 18.5); az.set_ylim(-16.5, 15.5); az.set_aspect("equal"); az.axis("off")
    az.set_title("Узел Б: U-щели (увеличено), координаты от оси штыря", fontsize=9, color="#c0392b")
    k = dict(fs=7)
    hdim(az, U2["x_out"], U2["x_end"], U2["yb"] + U2["w"] / 2, U2["yb"] + U2["w"] / 2, 13.3,
         "x: %s ... %s" % (mm(U2["x_out"]), mm(U2["x_end"])), tx=U2["x_out"] + 0.36 * (U2["x_end"] - U2["x_out"]), **k)
    vdim(az, -U2["yb"] - U2["w"] / 2, U2["yb"] + U2["w"] / 2, U2["x_out"], U2["x_out"], U2["x_out"] - 1.6,
         "y: ±%s" % mm(U2["yb"] + U2["w"] / 2), ty=0.5 * (U2["yb"] + U2["w"] / 2), **k)
    vdim(az, U2["yb"] - U2["w"] / 2, U2["yb"] + U2["w"] / 2, U2["x_end"], U2["x_end"], U2["x_end"] + 1.2, "w2 = %s" % mm(U2["w"]), side="right", **k)
    hdim(az, U1["x_end"], U1["x_out"], -U1["yb"] - U1["w"] / 2, -U1["yb"] - U1["w"] / 2, -7.0, "x: %s ... %s" % (mm(U1["x_end"]), mm(U1["x_out"])), **k)
    vdim(az, -U1["yb"] - U1["w"] / 2, U1["yb"] + U1["w"] / 2, U1["x_out"], U1["x_out"], U1["x_out"] + 1.6,
         "y: ±%s" % mm(U1["yb"] + U1["w"] / 2), ty=0.62 * (U1["yb"] + U1["w"] / 2), **k)
    vdim(az, U1["yb"] - U1["w"] / 2, U1["yb"] + U1["w"] / 2, U1["x_end"], U1["x_end"], U1["x_end"] - 1.2, "w1 = %s" % mm(U1["w"]), side="left", **k)
    note(az, (U2["x_out"] + 0.5, -6), (-9, -13.8), "большая U-щель", fs=7, ha="left", va="center")
    note(az, (0.5 * (U1["x_end"] + U1["x_out"]) + 1.0, U1["yb"] + 0.3), (12.6, 8.2), "малая U-щель", fs=7, ha="center", va="bottom")
    # ---------------- таблицы
    rows = [["Вырез меди (щель)", "x1", "x2", "y1", "y2"]]
    for nm, U in (("большая U", U2), ("малая U", U1)):
        r = U["rects"]
        rows.append([nm + ": плечо (2 шт.)", mm(r[0][0]), mm(r[0][1]), "±" + mm(r[0][2]), "±" + mm(r[0][3])])
        rows.append([nm + ": основание", mm(r[2][0]), mm(r[2][1]), mm(r[2][2]), mm(r[2][3])])
    rows.append(["патч (медь)", mm(x0), mm(x1), mm(y0), mm(y1)])
    table(fig, [0.53, 0.13, 0.44, 0.22], rows, fs=7.5, colw=[0.32, 0.17, 0.17, 0.17, 0.17], title="Патч и щели (прямоугольники; в щелях меди нет)")
    table(fig, [0.04, 0.085, 0.44, 0.20], hole_rows(G["holes_B"]), fs=7.5, colw=[0.27, 0.13, 0.17, 0.17, 0.26],
          title="Таблица отверстий платы Б (x, y от оси штыря)", sc=1.2)
    fig.text(0.53, 0.105, ("Нижний слой платы Б: только кольцо D%s вокруг отверстия штыря (B_PATCH_Bot.gbl),\n"
                           "остальное без меди. Допуск готовых отверстий: штырь D%s +0,1/-0, остальные ±0,1.\n"
                           "Допуск травления ±0,05 мм.") % (mm(gm.PIN_RING_B, 1), mm(gm.PIN_HOLE, 1)),
             fontsize=7.5, va="top", linespacing=1.5)
    pdf.savefig(fig); snap(fig); plt.close(fig)


def sheet5(pdf, G, P, snap, bom):
    fig = plt.figure(figsize=(11.69, 8.27))
    frame(fig, "Деталь поз. 3 - штырь; спецификация сборки", 5)
    H = G["h1"] + G["h2"] + G["h3"]
    Hc = H + 2 * 0.035
    Lp = gm.PIN_BLANK
    ax = fig.add_axes([0.04, 0.42, 0.40, 0.48])
    rp = gm.PIN_D / 2
    ax.add_patch(Rectangle((-rp, 0), 2 * rp, Lp, fc="#d9a066", ec="k", lw=1.0))
    ax.plot([0, 0], [-1.0, Lp + 1.0], "k-.", lw=0.4)
    ax.plot([-rp - 0.6, rp + 0.6], [Hc, Hc], color="#c0392b", lw=0.8, ls=(0, (4, 2)))
    ax.set_xlim(-12, 12); ax.set_ylim(-4.5, Lp + 3); ax.set_aspect("equal"); ax.axis("off")
    vdim(ax, 0, Lp, rp, rp, rp + 4.2, mm(Lp, 1) + " ±0,1 (заготовка)", fs=8)
    vdim(ax, 0, Hc, -rp, -rp, -rp - 1.6, mm(Hc, 2), fs=7.5, side="left")
    ax.text(rp + 0.9, Hc + 0.25, "линия подрезки\nпосле пайки", fontsize=7, color="#c0392b", ha="left", va="bottom")
    hdim(ax, -rp, rp, 0, 0, -2.2, "D" + mm(gm.PIN_D, 2) + " -0,02", fs=8)
    ax.text(-rp - 4.6, 1.2, "нижний торец\nплоский, фаска\n0,2 x 45°", fontsize=7.5, ha="right", va="bottom")
    ax.set_title("Штырь, 1 шт. (увеличено)", fontsize=9)
    fig.text(0.47, 0.88, ("Материал: медь М1 (допускается латунь Л63), лужёный; точёный\n"
                          "из прутка, D%s -0,02 (как параметр d1 модели CST).\n"
                          "Калиброванный пруток D3,2 без обработки допустим, но по расчёту\n"
                          "КСВН растёт до %s - на границе требования 1,4 (ПАСПОРТ, п. 2).\n"
                          "Заготовка %s мм длиннее пакета плат: %s мм по номиналу\n"
                          "(h1 + h2 + h3 + 2 x 0,035), %s...%s мм с допусками стоек и плат.\n"
                          "Нижний торец - заподлицо с медью земли платы А (в вырезе D%s);\n"
                          "верхний конец после пайки к патчу подрезать заподлицо с медью\n"
                          "патча (выступ после подрезки не более 0,2 мм).\n"
                          "Отверстия под штырь в обеих платах - металлизированные\n"
                          "D%s +0,1/-0 (готовый диаметр). Пайка: сверху платы А - к площадке\n"
                          "D%s микрополоски; сверху платы Б - к патчу по периметру отверстия.")
             % (mm(gm.PIN_D, 2), INFO.get("v_pin32", "1,40"), mm(Lp, 1), mm(Hc, 2),
                mm(2 * 1.35 + G["h2"] - 0.2 + 0.07, 1), mm(2 * 1.65 + G["h2"] + 0.1 + 0.07, 1), mm(G["d4"]), mm(gm.PIN_HOLE, 1), mm(G["dT"])),
             fontsize=9, va="top", linespacing=1.6)
    table(fig, [0.04, 0.06, 0.92, 0.30], bom, fs=8, colw=[0.05, 0.36, 0.07, 0.06, 0.46], title="Спецификация (на одну антенну)", sc=1.35)
    pdf.savefig(fig); snap(fig); plt.close(fig)


