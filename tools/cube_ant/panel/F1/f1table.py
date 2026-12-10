# -*- coding: utf-8 -*-
"""Таблица расчётов ветки F1 (markdown) по результатам FD и TD: размеры, K_стU в полосах, время решателя.
  python -B f1table.py"""
import json
import sys

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import fdlib as F  # noqa: E402

NOTE = {
    "S1_e2": "прежние размеры, гекса-сетка 20/20/30 (для сравнения)",
    "S1_e2_fd": "прежние размеры; мода центра шляпы ушла на 1,89 ГГц",
    "F1_a1_fd": "кольцо перемычки 1,7: мода центра шляпы 1,52 ГГц, B3 R 35...56 Ом, X -28...-52 Ом",
    "F1_a2_fd": "кольцо 2,6: мода центра шляпы 1,27 ГГц, B3 R 10...24 Ом (перебор)",
    "F1_a3_fd": "кольцо 1,7, островок 4,0: последовательная ёмкость ввода = C_f + C_ш",
    "F1_b1_fd": "производная по p8 (+0,8)",
    "F1_b2_fd": "производная по r_d (-0,5)",
    "F1_b3_fd": "производная по rp3 (+0,6)",
    "F1_b4_fd": "производная по g2 (+0,3)",
    "F1_b5_fd": "оптимум по двум ёмкостям (дробно-линейная модель + последовательная ёмкость)",
    "F1_c1_fd": "суррогат, доверительная область 1",
    "F1_c2_fd": "суррогат с углами допуска (r_jr +-0,03, то есть C_j +-1,5 %, g2 +-0,1)",
    "F1_c3_fd": "суррогат, доверительная область 0,35",
    "F1_d1_fd": "суррогат с углами допуска (r_jr +-0,04, то есть C_j +-1,9 %, g2 +-0,1)",
}


def row(nm, kind="FD"):
    Z = F.zg(nm)
    b = F.bands(Z)
    t = ""
    if kind == "FD":
        m = F.fdmeta(nm)
        if m:
            t = ("%.1f" % (m.get("t_solve_min") or 0)).replace(".", ",")
        tag = nm[:-3] if nm.endswith("_fd") else nm
        p = None
        try:
            mm = json.load(open(F.RUNS / tag / "metrics.json", encoding="utf-8"))
            p = mm["params"].get("x_p")
        except OSError:
            pass
    else:
        p = [23.307, 28.435, 2.925, 0.881, 14.162, 4.974]
    if nm == "S1_e2_fd":
        p = [23.307, 28.435, 2.925, 0.881, 14.162, 4.974]
    ps = "; ".join(("%.3f" % v).rstrip("0").rstrip(".").replace(".", ",") for v in p) if p else ""
    k8 = ("%.2f" % b["B8"]["kmax"]).replace(".", ",")
    k3 = ("%.2f" % b["B3"]["kmax"]).replace(".", ",")
    b15 = lambda d: "%d...%d" % (1000 * d[0], 1000 * d[1]) if d else "нет"  # noqa: E731
    return "| %s | %s | %s | %s | %s | %s / %s | %s | %s |" % (
        nm.replace("_fd", ""), kind, ps, k8, k3, b15(b["B8"]["b15"]), b15(b["B3"]["b15"]), t, NOTE.get(nm, ""))


if __name__ == "__main__":
    print("| Тег | Решатель | p8; r_d; r_i; r_jr; rp3; g2, мм | K_стU B8 | K_стU B3 | K_стU <= 1,5, МГц | Решатель, мин | Заметка |")
    print("|---|---|---|---|---|---|---|---|")
    print(row("S1_e2", "TD"))
    names = ["S1_e2_fd"] + sorted(d.name for d in F.FD.glob("F1_*_fd") if (d / "res.npz").exists()
                                  and not d.name.startswith("F1_t"))
    for nm in names:
        print(row(nm))

