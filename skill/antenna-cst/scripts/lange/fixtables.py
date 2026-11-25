# -*- coding: utf-8 -*-
"""Таблицы для ОТЧЁТ.md из results/final_numbers.json (печатает разметку Markdown)."""
import json

import langelib as ll
import langemini as mi

N = json.loads((ll.RES / "final_numbers.json").read_text(encoding="utf-8"))


def ru(x, nd=2, sign=False):
    if x is None:
        return "нет"
    return (("%+.*f" if sign else "%.*f") % (nd, x)).replace(".", ",")


def imb(r):
    return "%s / %s" % (ru(r["imb"][0], 2, True), ru(r["imb"][1], 2, True))


def dph(r):
    return "%s / %s" % (ru(r["dph"][0], 1, True), ru(r["dph"][1], 1, True))


def bnd(r, k="band_05"):
    return ("%s-%s" % (ru(r[k][0]), ru(r[k][1]))) if r.get(k) else "нет"


def cells(r):
    return ru(r["cells"] / 1000.0, 0) if r.get("cells") else "нет"


def table(title, head, rows):
    print("\n" + title + "\n")
    print("| " + " | ".join(head) + " |")
    print("|" + "---|" * len(head))
    for r in rows:
        print("| " + " | ".join(r) + " |")


def row(lab, k, extra=()):
    r = N.get(k)
    if not r:
        return None
    return [lab, imb(r), dph(r), ru(r["vswr"]), ru(r["iso"], 1), ru(r["loss_all_max"] if r["loss_all_max"] else r["loss_max"]),
            bnd(r)] + [e(r) for e in extra]


HEAD = ["Случай", "Разбаланс, дБ (предел ±0,5)", "Фаза минус 90°, град. (предел ±5)", "K_стU (предел 1,3)",
        "Развязка, дБ (не хуже 17)", "Потери, дБ", "Полоса, где выполнено всё, ГГц"]

# сходимость и решатели
rows = [row(lab, k, (lambda r: cells(r), lambda r: "%s ГГц, %s дБ" % (ru(r["f_cpl_max"]), ru(r["cpl_max"]))))
        for lab, k in (("Частотный решатель, грубая сетка", "ref_fd1"), ("Частотный решатель, рабочая сетка", "ref_fd"),
                       ("Частотный решатель, мелкая сетка", "ref_fdx"),
                       ("Временной решатель, 20 шагов на длину волны", "ref_td"),
                       ("Временной решатель, 30 шагов на длину волны", "ref_tdx"))]
table("ОПОРНЫЙ: сетки и решатели", HEAD + ["Ячеек, тыс.", "Пик связи"], [r for r in rows if r])

rows = [row(lab, k, (lambda r: cells(r), lambda r: "%s ГГц, %s дБ" % (ru(r["f_cpl_max"]), ru(r["cpl_max"]))))
        for lab, k in (("Под маской, рабочая сетка", "mask_fd"), ("Под маской, мелкая сетка", "mask_fdx"),
                       ("Под маской, самая мелкая сетка", "mask_fdxx"),
                       ("Укороченный, грубая сетка", "short_fd1"), ("Укороченный, рабочая сетка", "short_fd"),
                       ("Укороченный, мелкая сетка", "short_fdx"),
                       ("Подкова, первая сетка", "fold_fd1"), ("Подкова, вторая сетка", "fold_fd"))]
table("ВАРИАНТЫ: сетки", HEAD + ["Ячеек, тыс.", "Пик связи"], [r for r in rows if r])

rows = [row(lab, k) for lab, k in (("Зазор 0,100 мм (опорный)", "ref_fd"), ("Зазор 0,085 мм", "gap085"), ("Зазор 0,075 мм", "gap075"),
                                   ("Ядро 0,71 мм, зазор 0,100 мм", "h071"), ("Ядро 0,964 мм, зазор 0,100 мм", "h096"),
                                   ("Перемычки чипом 0402 (грубая сетка)", "ref_chip"),
                                   ("Перемычки через отверстия (грубая сетка)", "ref_via"))]
table("ОПОРНЫЙ: зазор, ядро, перемычки", HEAD, [r for r in rows if r])

rows = [row(lab, k) for lab, k in (
    ("Номинал", "mask_fd"), ("Зазор +20 мкм (палец уже)", "mask_gap_p20"), ("Зазор -20 мкм (палец шире)", "mask_gap_m20"),
    ("Зазор +30 мкм", "mask_gap_p30"), ("Зазор -30 мкм", "mask_gap_m30"),
    ("Ядро тоньше на 10 % (0,459 мм)", "mask_h_m10"), ("Ядро толще на 10 % (0,561 мм)", "mask_h_p10"),
    ("ε ядра +0,2", "mask_eps_p"), ("ε ядра -0,2", "mask_eps_m"), ("ε в плоскости платы больше на 0,4", "mask_aniso"),
    ("ε маски +0,3", "mask_me_p"), ("ε маски -0,3", "mask_me_m"), ("Маска над медью 10 мкм вместо 25", "mask_thin"),
    ("Перемычка на высоте 0,30 мм вместо 0,15", "mask_jh30"))]
table("ПОД МАСКОЙ: допуски (рабочая сетка)", HEAD, [r for r in rows if r])

rows = [row(lab, k) for lab, k in (
    ("Номинал", "ref_fd1"), ("Зазор +20 мкм", "ref_gap_p20"), ("Зазор -20 мкм", "ref_gap_m20"),
    ("Ядро тоньше на 10 %", "ref_h_m10"), ("Ядро толще на 10 %", "ref_h_p10"), ("ε +0,2", "ref_eps_p"), ("ε -0,2", "ref_eps_m"),
    ("tg δ 0,028 вместо 0,022", "ref_tand"))]
table("ОПОРНЫЙ: допуски (грубая сетка)", HEAD, [r for r in rows if r])

rows = [row(lab, k) for lab, k in (("Номинал", "short_fd1"), ("Зазор +20 мкм", "short_gap_p20"), ("Зазор -20 мкм", "short_gap_m20"))]
table("УКОРОЧЕННЫЙ: допуски (грубая сетка)", HEAD, [r for r in rows if r])

# сравнение
V = [("Опорный прямой мост", "params_ref.json", "ref_fd"), ("Опорный с зазором 0,085 мм", "params_gap085.json", "gap085"),
     ("Прямой мост под маской", "params_mask.json", "mask_fd"), ("Укороченный мост", "params_short.json", "short_fd"),
     ("Мост подковой", "params_fold.json", "fold_fd")]
S = [mi.sizes(mi.prep(json.loads((ll.ROOT / pf).read_text(encoding="utf-8")))) for _, pf, _ in V]
R = [N[k] for _, _, k in V]
rows = [
    ["Область связи, мм"] + ["%s × %s" % (ru(s["comb"]["a"]), ru(s["comb"]["b"])) for s in S],
    ["Гребёнка с концевыми узлами, мм"] + ["%s × %s" % (ru(s["ends"]["a"]), ru(s["ends"]["b"])) for s in S],
    ["То же в длинах волны в линии"] + ["%s × %s" % (ru(s["ends"]["a_lam"], 3), ru(s["ends"]["b_lam"], 3)) for s in S],
    ["Наибольший размер к опорному"] + [ru(s["ends"]["a"] / S[0]["ends"]["a"]) for s in S],
    ["Площадь гребёнки с концами, мм²"] + [ru(s["ends"]["area"]) for s in S],
    ["Узел с переходами к 50 Ом, мм"] + ["%s × %s" % (ru(s["node"]["a"]), ru(s["node"]["b"])) for s in S],
    ["Площадь узла, мм²"] + [ru(s["node"]["area"], 1) for s in S],
    ["Разбаланс, дБ (предел ±0,5)"] + [imb(r) for r in R],
    ["Фаза минус 90°, град. (предел ±5)"] + [dph(r) for r in R],
    ["K_стU входов 1 / 2 / 3 / 4 (предел 1,3)"] + [" / ".join(ru(v) for v in r["vswr_ports"]) for r in R],
    ["Развязка, дБ (не хуже 17, цель 20)"] + [ru(r["iso"], 1) for r in R],
    ["Потери с подводами на 12,6 ГГц, дБ"] + [ru(r["loss_f0"]) for r in R],
    ["Потери наибольшие в полосе по всем входам, дБ"] + [ru(r["loss_all_max"]) for r in R],
    ["Прямой / связанный выход на 12,6 ГГц, дБ"] + ["%s / %s" % (ru(r["s21_f0"]), ru(r["s31_f0"])) for r in R],
    ["Наибольшая связь, ГГц / дБ"] + ["%s / %s" % (ru(r["f_cpl_max"]), ru(r["cpl_max"])) for r in R],
    ["Полоса, где выполнено всё, ГГц (нужно 10,7-14,5)"] + [bnd(r) for r in R],
    ["То же при допуске разбаланса ±1 дБ, ГГц"] + [bnd(r, "band_10") for r in R],
    ["Минимум K_стU входа, ГГц"] + [ru(r["vswr1_min_f"], 1) for r in R],
]
table("СРАВНЕНИЕ", ["Показатель"] + [v[0] for v in V], rows)
print(json.dumps(N.get("_retuned_to_12.88"), indent=1))
for k in ("ref_fd", "ref_fdx", "ref_td", "ref_tdx", "mask_fd", "mask_fdx", "mask_fdxx", "mask_aniso", "mask_thin", "mask_jh30"):
    if k in N:
        r = N[k]
        print(k, "eps_eff", r["eps_eff_port"], "Z", r["z_port"], "t_min", r["t_min"], "cells", r["cells"], "loss_f0", r["loss_f0"],
              "eig", r["eig_max"], "despiked", r["despiked"], "s21", r["s21_f0"], "s31", r["s31_f0"])
