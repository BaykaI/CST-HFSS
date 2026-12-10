# -*- coding: utf-8 -*-
"""Варианты крепления антенны к грани ящика: условные разрезы (а), (б), (в).
Высоты из 02_CST/README.txt пакета FSK_c3_fd, колпак 124x124x37, стенка 2."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch

C_MET, C_FR4, C_CU = "#9a9a9a", "#c9b458", "#c46a1e"
C_PA, C_PETG, C_PI, C_PEEK, C_NEW = "#e8e4da", "#8fb4e3", "#e0a020", "#b08850", "#d0302a"

Z_HAT, T_HAT = 14.618, 0.764
Z_DSK, T_DSK = 20.4, 0.764
HEAD = 2.1


def R(ax, x0, z0, w, h, fc, ec="k", lw=0.6, **kw):
    ax.add_patch(Rectangle((x0, z0), w, h, fc=fc, ec=ec, lw=lw, **kw))


def antenna(ax, film_col=C_PI, film_lbl=None):
    R(ax, -90, -4, 180, 4, C_MET)                              # грань ящика
    R(ax, -10, -4, 20, 4, "white", ec="white", lw=0)            # отверстие ⌀20 под кабель
    ax.plot([-10, -10], [-4, 0], "k", lw=0.6); ax.plot([10, 10], [-4, 0], "k", lw=0.6)
    R(ax, -50, 0, 100, 0.25, film_col, lw=0.4)                  # прокладка (утолщена для вида)
    R(ax, -50, 0.25, 100, 0.55, C_FR4, lw=0.4)                  # нижняя плата
    R(ax, -49.5, 0.8, 99, 0.25, C_CU, lw=0)                     # медь земли
    R(ax, -50, Z_HAT, 100, T_HAT, C_FR4, lw=0.4)
    R(ax, -49.5, Z_HAT + T_HAT, 99, 0.25, C_CU, lw=0)           # медь шляпы
    R(ax, -31.3, Z_DSK, 62.7, T_DSK, C_FR4, lw=0.4)
    R(ax, -29.3, Z_DSK + T_DSK, 58.7, 0.25, C_CU, lw=0)         # медный диск
    for s in (-1, 1):
        R(ax, s * 46 - 2.75, 1.05, 5.5, Z_HAT - 1.05, C_PA)     # стойки 14
        R(ax, s * 28.06 - 2.75, Z_HAT + T_HAT + 0.25, 5.5, Z_DSK - Z_HAT - T_HAT - 0.25, C_PA)  # стойки 5
        R(ax, s * 28.06 - 2.75, Z_DSK + T_DSK + 0.25, 5.5, HEAD, C_PA)  # головки винтов на диске
        R(ax, s * 24.3 - 1, 1.05, 2, Z_HAT + T_HAT - 1.05, C_CU, lw=0)  # штыри шляпы ⌀2
        R(ax, s * 14 - 0.75, Z_HAT + T_HAT, 1.5, Z_DSK - Z_HAT - T_HAT, C_CU, lw=0)  # штыри диска
        R(ax, s * 7 - 0.4, 1.05, 0.8, Z_HAT + T_HAT - 1.05, C_CU, lw=0)  # перемычки
    R(ax, -0.65, -2, 1.3, Z_DSK + T_DSK + 2, C_CU, lw=0)         # штырь питания
    ax.plot([0, 0, -3], [-2, -4, -9], color="#333", lw=2.2)     # кабель
    # колпак и юбка
    R(ax, -62, 35, 124, 2, C_PETG, alpha=0.9)
    for s in (-1, 1):
        R(ax, s * 61 - 1, 0, 2, 35, C_PETG, alpha=0.9)
        R(ax, s * 62 if s > 0 else -90, 0, 28, 20, C_PETG, alpha=0.55)
    ax.text(-76, 10, "юбка\nPETG", ha="center", va="center", fontsize=8, color="#244a7a")
    ax.text(0, 38.3, "колпак PETG", ha="center", va="bottom", fontsize=8, color="#244a7a")
    ax.text(-87, -2.2, "грань ящика", va="center", fontsize=8)


def frame(ax, title):
    ax.set_xlim(-90, 90); ax.set_ylim(-11.5, 40); ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")


def note(ax, txt):
    t = TX[list(axs).index(ax)]
    t.axis("off"); t.set_xlim(0, 1); t.set_ylim(0, 1)
    t.text(0, 0.97, txt, va="top", ha="left", fontsize=9, linespacing=1.4, transform=t.transAxes)


fig, AX = plt.subplots(3, 2, figsize=(15, 11.4), gridspec_kw=dict(width_ratios=[3.2, 1.25]))
fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.01, hspace=0.12, wspace=0.03)
axs, TX = AX[:, 0], AX[:, 1]
fig.suptitle("Чем крепить антенну к грани ящика: три варианта (условный разрез, размеры в мм)",
             x=0.02, ha="left", fontsize=13)

# (а) двусторонняя полиимидная лента
ax = axs[0]
antenna(ax, film_col=C_NEW)
frame(ax, "(а) Полиимидная лента с клеем с двух сторон вместо прокладки  (рекомендую)")
ax.annotate("лента полиимидная двусторонняя,\nобщая толщина 0,1 мм, под всей платой",
            xy=(30, 0.15), xytext=(16, -10.5), fontsize=8.5, color=C_NEW,
            arrowprops=dict(arrowstyle="->", color=C_NEW))
ia = TX[0].inset_axes([0.0, 0.0, 0.95, 0.27])
for a, (z0, h, c, t) in enumerate([(-0.3, 0.3, C_MET, "грань (алюминий)"),
                                   (0, 0.1, C_NEW, "лента с клеем 0,1"),
                                   (0.1, 0.5, C_FR4, "нижняя плата FR4 0,5"),
                                   (0.6, 0.018, C_CU, "медь земли")]):
    ia.add_patch(Rectangle((0, z0), 10, h, fc=c, ec="k", lw=0.5))
    ia.text(10.4, z0 + h / 2, t, va="center", fontsize=7.5)
ia.set_xlim(0, 19); ia.set_ylim(-0.4, 0.85); ia.axis("off")
ia.text(0, 0.8, "слои под платой, крупно", fontsize=8)
note(ax, "Как: прокладку заменяет полиимидная лента\n"
         "с клеем с обеих сторон, той же толщины 0,1 мм.\n"
         "Плата приклеивается к грани целиком.\n\n"
         "+ ничего не меняется в модели и в K_стU\n"
         "+ нет воздуха под платой по построению\n"
         "+ ни отверстий, ни деталей\n"
         "− снять антенну трудно (отрывать)\n"
         "− FR4 на алюминии жёстко: при перепадах\n"
         "   температуры пайки штырей нагружены\n"
         "   (под укрытием перепады умеренные)")

# (б) прижим колпаком через упоры
ax = axs[1]
antenna(ax)
z_head = Z_HAT + T_HAT + 0.25
for s in (-1, 1):
    R(ax, s * 46 - 2.75, z_head, 5.5, HEAD, C_PA)                 # головка винта стойки 14
    R(ax, s * 46 - 3, z_head + HEAD, 6, 35 - z_head - HEAD, C_NEW, alpha=0.85)  # упор
frame(ax, "(б) Прижим колпаком через упоры")
for s_ in (-1, 1):
    ax.annotate("", xy=(s_ * 42.8, 29.5), xytext=(s_ * 19, 29.5), arrowprops=dict(arrowstyle="->", color=C_NEW))
ax.text(0, 29.5, "упоры PETG ⌀6 × 17,5\nзаодно с колпаком", ha="center", va="center", fontsize=8.5, color=C_NEW)
ax.text(-88, -5.5, "путь усилия: колпак → упор → шляпа →\nстойки 14 → углы нижней платы → грань",
        ha="left", va="top", fontsize=8)
note(ax, "Как: колпак винтами к воротнику прижимает\n"
         "антенну четырьмя упорами над стойками 14 мм.\n"
         "Прокладка обычная, без клея.\n\n"
         "+ антенна снимается, клея нет\n"
         "+ упоры не новая деталь, они часть колпака\n"
         "− жмёт только углы: середина нижней платы\n"
         "   может отойти, нужен воздух ≤ 0,03 мм\n"
         "   (проверка щупом), плата должна быть ровной\n"
         "− упоры у края шляпы: в модель, пересчёт\n"
         "− натяг зависит от допуска высоты колпака\n"
         "   (±0,2 при печати), нужен подбор")

# (в) винты PEEK в резьбу грани
ax = axs[2]
antenna(ax)
for s in (-1, 1):
    x = s * 46
    R(ax, x - 2.75, z_head, 5.5, HEAD, C_NEW, alpha=0.9)          # головка винта PEEK
    R(ax, x - 1.5, -3.2, 3, z_head + 3.2, C_NEW, alpha=0.75)      # стержень сквозь стойку
    R(ax, x - 2.6, -4, 5.2, 4, "#6c6c6c", lw=0.5)                 # заклёпка-гайка М3 в грани
    R(ax, x - 1.5, -3.2, 3, 3.2, C_NEW, alpha=0.75, lw=0)
frame(ax, "(в) Винты PEEK М3 сквозь стойки в резьбу грани")
ax.annotate("винт PEEK М3 × 25 вместо винта ПА66 М3 × 5,\nсквозь стойку 14 и нижнюю плату", xy=(44, 18.5),
            xytext=(0, 29.5), ha="center", va="center", fontsize=8.5, color=C_NEW,
            arrowprops=dict(arrowstyle="->", color=C_NEW))
ax.annotate("заклёпка-гайка М3 потайная\nв грани (или резьба в грани)", xy=(-47, -3.5), xytext=(-88, -10.5),
            fontsize=8.5, color="#333", arrowprops=dict(arrowstyle="->", color="#333"))
note(ax, "Как: четыре винта стоек 14 мм заменяются\n"
         "длинными винтами PEEK, которые проходят\n"
         "через стойку, нижнюю плату и прокладку\n"
         "в резьбу грани.\n\n"
         "+ надёжно, антенна снимается\n"
         "+ колпак не участвует, его можно снимать\n"
         "− в нижней плате 4 новых отверстия с окнами\n"
         "   в меди земли (новая плата, пересчёт)\n"
         "− 4 отверстия в грани ящика\n"
         "− тоже жмёт только углы, как (б)\n"
         "− сверлить грань у заказчика")

out = r"C:\WORK\cube_ant\c24\варианты_крепления.png"
fig.savefig(out, dpi=110)
print(out)
