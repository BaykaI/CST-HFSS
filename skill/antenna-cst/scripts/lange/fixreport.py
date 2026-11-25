# -*- coding: utf-8 -*-
"""Итоговая сводка после замечаний проверяющего: единые метрики по всем итоговым файлам S-параметров.

  python fixreport.py            таблицы в results/final_numbers.json и на экран
  python fixreport.py td         дополнительно переписать заголовок results/ref_td.s4p (неполная матрица)

Все метрики считаются одинаково: фильтр одиночных ложных точек развёртки (langemini.despike) для каждого файла,
потери по худшему из четырёх входов, полоса 10,7-14,5 ГГц целиком, шаг 0,01 ГГц.
"""
import json
import sys
from pathlib import Path

import numpy as np

import langelib as ll
import langemetrics as lm
import langemini as mi

RES = ll.RES
REQ = lm.REQ

# подпись для людей, файл результата (без расширения), пояснение
FILES = [
    # опорный мост: сетки и решатели
    ("ref_fd1", "c_006", "опорный мост, частотный решатель, грубая сетка"),
    ("ref_fd", "ref_fd", "опорный мост, частотный решатель, рабочая сетка"),
    ("ref_fdx", "ref_fdx", "опорный мост, частотный решатель, мелкая сетка"),
    ("ref_td", "ref_td", "опорный мост, временной решатель, 20 шагов на длину волны"),
    ("ref_tdx", "ref_tdx", "опорный мост, временной решатель, 30 шагов на длину волны"),
    # зазор и ядро
    ("gap085", "alt_s085_fd", "зазор 0,085 мм"),
    ("gap075", "alt_s075_fd", "зазор 0,075 мм"),
    ("h071", "alt_h071_fd", "ядро 0,71 мм"),
    ("h096", "s_h096", "ядро 0,964 мм"),
    # допуски опорного (грубая сетка)
    ("ref_gap_p20", "ref_s_gap_plus20_fd1", "опорный, зазор +20 мкм (грубая сетка)"),
    ("ref_gap_m20", "ref_s_gap_minus20_fd1", "опорный, зазор -20 мкм (грубая сетка)"),
    ("ref_h_m10", "ref_s_h_minus10_fd1", "опорный, ядро -10 % (грубая сетка)"),
    ("ref_h_p10", "ref_s_h_plus10_fd1", "опорный, ядро +10 % (грубая сетка)"),
    ("ref_eps_p", "ref_s_eps_plus02_fd1", "опорный, ε +0,2 (грубая сетка)"),
    ("ref_eps_m", "ref_s_eps_minus02_fd1", "опорный, ε -0,2 (грубая сетка)"),
    ("ref_tand", "ref_s_tand_028_fd1", "опорный, tg δ 0,028 (грубая сетка)"),
    ("ref_chip", "ref_j_chip0402_fd1", "опорный, перемычки чипом 0402 (грубая сетка)"),
    ("ref_via", "ref_j_via_fd1", "опорный, перемычки через отверстия (грубая сетка)"),
    # мост под маской
    ("mask_fd", "mini_mask_fd", "мост под маской, рабочая сетка"),
    ("mask_fdx", "mini_mask_fdx", "мост под маской, мелкая сетка"),
    ("mask_fdxx", "mini_mask_fdxx", "мост под маской, самая мелкая сетка"),
    ("mask_gap_p20", "mini_mask_s_gap_plus20_fd", "под маской, зазор +20 мкм"),
    ("mask_gap_m20", "mini_mask_s_gap_minus20_fd", "под маской, зазор -20 мкм"),
    ("mask_gap_p30", "fx_mask_gap_plus30", "под маской, зазор +30 мкм"),
    ("mask_gap_m30", "fx_mask_gap_minus30", "под маской, зазор -30 мкм"),
    ("mask_h_m10", "fx_mask_h_minus10", "под маской, ядро -10 %"),
    ("mask_h_p10", "fx_mask_h_plus10", "под маской, ядро +10 %"),
    ("mask_eps_p", "mini_mask_s_eps_plus02_fd", "под маской, ε +0,2"),
    ("mask_eps_m", "mini_mask_s_eps_minus02_fd", "под маской, ε -0,2"),
    ("mask_me_p", "mini_mask_s_mask_eps_plus_fd", "под маской, ε маски +0,3"),
    ("mask_me_m", "mini_mask_s_mask_eps_minus_fd", "под маской, ε маски -0,3"),
    ("mask_thin", "fx_mask_thin", "под маской, маска 10 мкм над медью"),
    ("mask_jh30", "fx_mask_jh30", "под маской, перемычка на высоте 0,30 мм"),
    ("mask_aniso", "fx_mask_aniso", "под маской, ε в плоскости платы +0,4"),
    # укороченный
    ("short_fd1", "mini_short_s_nominal_fd1", "укороченный, грубая сетка"),
    ("short_fd", "mini_short_fd", "укороченный, рабочая сетка"),
    ("short_fdx", "mini_short_fdx", "укороченный, мелкая сетка"),
    ("short_gap_p20", "mini_short_s_gap_plus20_fd1", "укороченный, зазор +20 мкм (грубая сетка)"),
    ("short_gap_m20", "mini_short_s_gap_minus20_fd1", "укороченный, зазор -20 мкм (грубая сетка)"),
    # подкова
    ("fold_fd1", "mini_fold_fd1", "подкова, грубая сетка"),
    ("fold_fd", "mini_fold_fd", "подкова, рабочая сетка"),
]


def load(tag):
    """S-параметры расчёта tag с приведёнными плоскостями и фильтром ложных точек. Возвращает (f, S, json, выбросы)."""
    pj = RES / (tag + ".json")
    if not pj.exists():
        return None
    mj = json.loads(pj.read_text(encoding="utf-8"))
    raw = Path(mj.get("snp_raw") or mj["snp"])
    f, S = lm.read_snp(raw)
    f, S, bad = mi.despike(f, S)
    P = mj.get("params") or {}
    try:
        dl = mi.port_shift(mi.prep(P)) if P.get("topo", "line") == "fold" or "lf" in P else [0.0] * 4
    except Exception:
        dl = [0.0] * 4
    if max(abs(x) for x in dl) > 1e-6:
        S = mi.deembed(f, S, dl)
    return f, S, mj, bad


def band(f, c, imb):
    ok = (np.abs(c["imb"]) <= imb) & (np.abs(c["dph"]) <= REQ["dph"]) & (c["vmax"] <= REQ["vswr"]) & (c["iso"] >= REQ["iso"])
    return lm._interval(f, ok, REQ["f0"])


def numbers(key, tag, note):
    q = load(tag)
    if q is None:
        return None
    f, S, mj, bad = q
    complete = mj.get("complete_matrix", True)
    m = lm.metrics(f, S)
    c = lm.curves(f, S)
    b05, b10 = band(f, c, 0.5), band(f, c, 1.0)
    inb = (f >= REQ["f1"] - 1e-9) & (f <= REQ["f2"] + 1e-9)
    eig = float(max(np.linalg.eigvalsh(S[k].conj().T @ S[k]).max() for k in range(0, len(f), 10)))
    out = dict(key=key, tag=tag, note=note, mesh=mj.get("mesh"), cells=(mj.get("mesh_stats") or {}).get("cells"),
               t_min=mj.get("t_min"), complete=bool(complete), despiked=bad,
               imb=[m["imb_min"], m["imb_max"]], dph=[m["dph_min"], m["dph_max"]],
               vswr_ports=m["vswr_ports"], vswr=m["vswr_max"], iso=m["iso_min"],
               loss_f0=m["loss_f0"], loss_max=m["loss_max"], loss_all_max=m["loss_all_max"],
               s21_f0=m["s21_f0"], s31_f0=m["s31_f0"], f_cpl_max=m["f_cpl_max"], cpl_max=m["cpl_max"],
               vswr1_min_f=m["vswr1_global_min_f"], vswr1_min_inside=m["vswr1_min_inside"],
               band_05=[b05["f1"], b05["f2"]] if b05 else None, band_10=[b10["f1"], b10["f2"]] if b10 else None,
               eig_max=eig, roles_ok=m["roles"]["ok"],
               eps_eff_port=(mj.get("port_info") or {}).get("Effective Dielectric Constant\\1(1)"),
               z_port=(mj.get("port_info") or {}).get("Line Impedance\\1(1)"))
    if not complete:
        # возбуждён только порт 1: K_стU портов 2 и 3 и потери по другим входам не посчитаны
        out["vswr_ports"] = [m["vswr_ports"][0], None, None, m["vswr_ports"][3]]
        out["vswr"] = max(m["vswr_ports"][0], m["vswr_ports"][3])
        out["loss_all_max"] = None
        out["eig_max"] = None
        v1 = c["vswr"][:, 0]
        iso41 = -c["s41"]
        ok = (np.abs(c["imb"]) <= 0.5) & (np.abs(c["dph"]) <= REQ["dph"]) & (v1 <= REQ["vswr"]) & (iso41 >= REQ["iso"])
        bb = lm._interval(f, ok, REQ["f0"])
        out["band_05"] = [bb["f1"], bb["f2"]] if bb else None
        out["iso"] = float(iso41[inb].min())
    return out


def retuned(tag, f_to):
    """Оценка «если бы вариант перенастроили»: частотная ось растянута так, чтобы пик связи встал на f_to."""
    f, S, mj, bad = load(tag)
    c = lm.curves(f, S)
    k = int(np.argmax(c["s31"]))
    f2 = f * f_to / f[k]
    inb = (f2 >= REQ["f1"]) & (f2 <= REQ["f2"])
    return dict(f_peak=float(f[k]), cpl_max=float(c["s31"][k]), imb=[float(c["imb"][inb].min()), float(c["imb"][inb].max())],
                vswr=float(c["vmax"][inb].max()), iso=float(c["iso"][inb].min()))


def fix_td_header(tag="ref_td"):
    """Переписывает s4p временного решателя с честным заголовком (матрица неполная)."""
    p = RES / (tag + ".s4p")
    if not p.exists():
        return
    f, S = lm.read_snp(p)
    mj = json.loads((RES / (tag + ".json")).read_text(encoding="utf-8"))
    miss = "S22, S23, S32, S33"
    lm.write_snp(p, f, S, comment=(
        "Мост Ланге, модель %s, сетка %s (временной решатель, возбуждён только порт 1)\n"
        "порты: 1 вход, 2 прямой, 3 связанный, 4 развязанный\n"
        "ВНИМАНИЕ: НЕПОЛНАЯ МАТРИЦА. Посчитан столбец возбуждения порта 1, остальное дополнено по симметрии поворота "
        "и взаимности.\nЭлементы %s НЕ ПОСЧИТАНЫ и записаны нулями. Файл не является моделью четырёхполюсника, "
        "матрица непассивна,\nK_стU портов 2 и 3 и потери при их возбуждении по нему не определять" % (tag, mj.get("mesh"), miss)))
    mj["complete_matrix"] = False
    mj["missing"] = miss.split(", ")
    if isinstance(mj.get("vswr_ports"), list):
        mj["vswr_ports"] = [mj["vswr_ports"][0], None, None, mj["vswr_ports"][3]]
        mj["vswr_max"] = max(v for v in mj["vswr_ports"] if v is not None)
    mj["loss_all_max"] = None
    (RES / (tag + ".json")).write_text(json.dumps(mj, indent=1, ensure_ascii=False), encoding="utf-8")
    print("заголовок %s переписан" % p)


def ru(x, nd=2, sign=False):
    if x is None:
        return "нет"
    return (("%+.*f" if sign else "%.*f") % (nd, x)).replace(".", ",")


def line(r):
    vp = " / ".join(ru(v) for v in r["vswr_ports"])
    return ("%-13s %-52s яч. %-7s | разб. %s/%s | фаза %s/%s | K_стU %s (%s) | разв. %s | потери %s, до %s, по всем %s | "
            "пик %s ГГц %s дБ | всё в %s | выбросы %s"
            % (r["key"], r["note"][:52], r["cells"], ru(r["imb"][0], 3, True), ru(r["imb"][1], 3, True),
               ru(r["dph"][0], 2, True), ru(r["dph"][1], 2, True), ru(r["vswr"], 3), vp, ru(r["iso"]), ru(r["loss_f0"], 3),
               ru(r["loss_max"], 3), ru(r["loss_all_max"], 3), ru(r["f_cpl_max"]), ru(r["cpl_max"]),
               ("%s-%s" % (ru(r["band_05"][0]), ru(r["band_05"][1]))) if r["band_05"] else "нет", r["despiked"]))


def main():
    if "td" in sys.argv:
        fix_td_header("ref_td")
    out = {}
    for key, tag, note in FILES:
        try:
            r = numbers(key, tag, note)
        except Exception as e:
            print(key, "ошибка", repr(e)[:200])
            continue
        if r is None:
            continue
        out[key] = r
        print(line(r))
    rt = {}
    for key, tag in (("short", "mini_short_fd"), ("mask", "mini_mask_fd"), ("ref", "ref_fd")):
        try:
            rt[key] = retuned(tag, 12.88)
        except Exception as e:
            print("retuned", key, repr(e)[:100])
    out["_retuned_to_12.88"] = rt
    print(json.dumps(rt, indent=1))
    (RES / "final_numbers.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
