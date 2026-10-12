# -*- coding: utf-8 -*-
"""Оценки частот для элементов C/S/L по размерам из STEP (dump/params.json):
спираль осевого излучения (Краус), четвертьволновый штырь в стакане, TE11/TM01 круглого волновода, проверка
кандидатных диапазонов. Выход: dump/freq.json + печать. Запуск: python -I elem_freq.py"""
import os
import sys
import json
import math

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "dump", "params.json"), encoding="utf-8"))
c = 299.792458  # мм·ГГц

# кандидатные диапазоны (гипотезы), МГц
CAND = {
    "L": [("телеметрия L (IRIG-106)", 1435, 1535), ("GNSS L1/E1", 1559, 1610), ("Inmarsat/спутн. L", 1525, 1660),
          ("GNSS L2/L5 (нижн.)", 1164, 1300)],
    "S": [("телеметрия S (IRIG-106)", 2200, 2395), ("S-диапазон КА (вверх/вниз)", 2025, 2290),
          ("ISM 2,4", 2400, 2483.5)],
    "C": [("телеметрия C (IRIG-106)", 4400, 4940), ("телеметрия C (верх.)", 5091, 5150),
          ("ISM/RLAN 5,8", 5725, 5875)],
}

out = {}
for band in ("C", "S", "L"):
    g = P["glass_" + band]
    h = g["helix"]
    R, rin, H = g["R_out"], g["R_in"], g["H"]
    D = 2 * h["R_axis"]
    C = math.pi * D
    p = h["pitch"]
    N = h["turns"]
    Lt = math.hypot(C, p)
    f1 = c / C
    d = {
        "D_axis_mm": D, "C_mm": round(C, 3), "pitch_mm": p, "N": N, "alpha_deg": h["pitch_angle_deg"],
        "L_turn_mm": round(Lt, 3), "L_wire_total_mm": round(N * Lt + h["z_start"], 2),
        "f_C_eq_lambda_GHz": round(f1, 4),
        "kraus_band_GHz_0.75_1.33": [round(0.75 * f1, 3), round(4 / 3 * f1, 3)],
        "kraus_band_GHz_0.8_1.2": [round(0.8 * f1, 3), round(1.2 * f1, 3)],
        "S_over_lambda_at_f1": round(p / C, 4),
        "kraus_HPBW_deg_at_f1": round(52 / math.sqrt(N * p / C), 1),
        "kraus_D_dBi_at_f1": round(10 * math.log10(15 * N * p / C), 2),
        "kraus_R_in_ohm_at_f1": 140,
        "kraus_AR_axis": round((2 * N + 1) / (2 * N), 3),
        "kraus_AR_axis_dB": round(20 * math.log10((2 * N + 1) / (2 * N)), 2),
        "quarter_pin_cavity_depth_GHz": round(c / (4 * (H - 5.0)), 4),
        "quarter_pin_full_height_GHz": round(c / (4 * H), 4),
        "TE11_cut_inner_GHz": round(1.8412 * c / (2 * math.pi * rin), 4),
        "TE11_cut_outer_GHz": round(1.8412 * c / (2 * math.pi * R), 4),
        "TM01_cut_inner_GHz": round(2.4048 * c / (2 * math.pi * rin), 4),
        "half_wave_wire_total_GHz": round(c / (2 * (N * Lt + h["z_start"])), 4),
        "candidates": [],
    }
    for name, a, b in CAND[band]:
        d["candidates"].append({"name": name, "MHz": [a, b],
                                "C_over_lambda": [round(C * a / 1000 / c, 3), round(C * b / 1000 / c, 3)]})
    out[band] = d
    print("== %s: D=%s мм, C=%.2f мм, шаг %.4f (S/λ=%.3f при C=λ), N=%g, α=%.2f°, виток %.2f мм" %
          (band, D, C, p, p / C, N, h["pitch_angle_deg"], Lt))
    print("   f(C=λ)=%.3f ГГц; осевой режим 0,75…1,33: %.2f…%.2f ГГц; HPBW≈%.0f°, D≈%.1f дБи (Краус, завышено для N=2), AR≈%.2f дБ"
          % (f1, 0.75 * f1, 4 / 3 * f1, d["kraus_HPBW_deg_at_f1"], d["kraus_D_dBi_at_f1"], d["kraus_AR_axis_dB"]))
    print("   штырь λ/4 = глубина полости %.2f мм -> %.3f ГГц; = полная высота -> %.3f ГГц" %
          (H - 5, d["quarter_pin_cavity_depth_GHz"], d["quarter_pin_full_height_GHz"]))
    print("   TE11 (внутр. R %.3f) %.3f ГГц, (наруж.) %.3f; TM01 %.3f" %
          (rin, d["TE11_cut_inner_GHz"], d["TE11_cut_outer_GHz"], d["TM01_cut_inner_GHz"]))
    for cc in d["candidates"]:
        print("   кандидат %-28s %s МГц -> C/λ %s" % (cc["name"], cc["MHz"], cc["C_over_lambda"]))
json.dump(out, open(os.path.join(HERE, "dump", "freq.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
