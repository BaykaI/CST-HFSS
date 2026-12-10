# -*- coding: utf-8 -*-
"""Таблица расчётов ветки FZ по файлам fdcheck/<имя>/res.npz и metrics.json (K_стU, края, минимумы, полосы, резонансы,
время, сетка), markdown в fz_table.md и рисунок K_стU номинала и допусков fz_K.png.
  python -B fz_table.py"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import fdlib as F  # noqa: E402

OUT = Path(r"C:\WORK\cube_ant\fdretune")
FDD = Path(r"C:\WORK\cube_ant\fdcheck")
ROWS = [
    ("FR_pirp_fd", "прежний финалист FR_pirp, медь 35 мкм (для сравнения)"),
    ("FZ_c18_fd", "номинал FZ_c18: медь 18 мкм, четверть модели, с ДН"),
    ("FZ_c18_full", "номинал, полная модель без симметрии, dS 0,02"),
    ("FZ_c18_tr_fd", "под подрезку: кольцо перемычки +0,1 по радиусу (окно тоже), до подрезки"),
    ("FZ_c18_et_fd", "подтрав 0,05 по всем кромкам меди"),
    ("FZ_c18_e47_fd", "ε FR4 4,7 (полиимид 3,4)"),
    ("FZ_c18_ga05_fd", "воздух 0,05 под прокладкой нижней платы"),
    ("FZ_c18_e43a_fd", "ε FR4 4,3 (полиимид 3,4), адаптация на 1,70 вместо 1,71 ГГц"),
    ("FZ_c18_et20_fd", "подтрав 0,02 по всем кромкам меди (сверх задания)"),
    ("FZ_c18_t84_fd", "платы шляпы и диска 0,84"),
    ("FZ_c18_t69_fd", "платы шляпы и диска 0,69"),
    ("FZ_c18_g2p_fd", "зазор диска +0,2"),
    ("FZ_c18_trn_fd", "плата под подрезку после подрезки: по три выемки 1 x 0,2 на каждом кольце"),
]


RUNS_TAG = {"FZ_c18_fd": "FZ_c18_fd", "FZ_c18_full": "FZ_c18_full", "FZ_c18_tr_fd": "FZ_c18_trim",
            "FZ_c18_et_fd": "FZ_c18_fd_et", "FZ_c18_e47_fd": "FZ_c18_fd_e47", "FZ_c18_ga05_fd": "FZ_c18_fd_ga05",
            "FZ_c18_e43a_fd": "FZ_c18_fd_e43", "FZ_c18_et20_fd": "FZ_c18_fd_et20",
            "FZ_c18_t84_fd": "FZ_c18_fd_t84", "FZ_c18_t69_fd": "FZ_c18_fd_t69",
            "FZ_c18_g2p_fd": "FZ_c18_fd_g2p", "FZ_c18_trn_fd": "FZ_c18_trim_cut"}


def eff_txt(name):
    """КПД излучения в B3 (1710, 1795, 1880 МГц) по runs\\<тег>\\metrics.json (по ДН или балансу мощности), %."""
    t = RUNS_TAG.get(name)
    p = Path(r"C:\WORK\cube_ant\runs") / (t or "-") / "metrics.json"
    if not t or not p.exists():
        m = json.load(open(FDD / name / "metrics.json", encoding="utf-8"))
        e = m.get("eff")
    else:
        e = json.load(open(p, encoding="utf-8")).get("eff")
    if not e:
        return "-"
    return " / ".join(("%.0f" % (100 * e[k][0])) for k in ("1.710", "1.795", "1.880") if k in e)


def nf(v, n=2):
    return ("%.*f" % (n, v)).replace(".", ",")


def row(name, desc):
    p = FDD / name / "res.npz"
    if not p.exists():
        return None
    Z = F.zg(name)
    b = F.bands(Z)
    m = json.load(open(FDD / name / "metrics.json", encoding="utf-8"))
    if not str(m.get("solver", "")).startswith("ok=1"):
        desc += " (сбой: решатель не закончил, %s)" % m.get("solver")
    lg = m.get("log", {})
    ps = lg.get("passes", [])
    r, pk = F.res_list(Z)
    hat = [x for x in r if 1.40 <= x[0] <= 1.62 and x[2] == "пар"]
    ser = [x for x in r if 1.68 <= x[0] <= 1.80 and x[2] == "посл"]

    def band(nm):
        d = b[nm]
        mins = "; ".join("%s на %.0f" % (nf(v), 1000 * f) for f, v in d["mins"]) or "нет"
        b15 = (m.get("metrics", {}).get(nm) or {}).get("band15")      # границы с интерполяцией (fdcheck)
        bb = "%.0f...%.0f" % (1000 * b15[0], 1000 * b15[1]) if b15 else "нет"
        return "%s (%s / %s)" % (nf(d["kmax"]), nf(d["e1"]), nf(d["e2"])), mins, bb

    k8, m8, b8 = band("B8")
    k3, m3, b3 = band("B3")
    eff = m.get("eff") or {}
    return dict(name=name, desc=desc, k8=k8, m8=m8, b8=b8, k3=k3, m3=m3, b3=b3,
                hat="%.4f" % hat[0][0] if hat else "-", ser="%.4f" % ser[0][0] if ser else "-",
                t=m.get("t_solve_min") or 0, cells=ps[-1].get("cells") if ps else None,
                mem=lg.get("summary", {}).get("peak_mem_gb"), npass=max([q.get("pass_", 0) for q in ps] or [0]),
                kmax8=b["B8"]["kmax"], kmax3=b["B3"]["kmax"],
                eff=", ".join("%s" % nf(100 * eff[k][0], 0) for k in sorted(eff)) if eff else "")


def main():
    out = ["| Расчёт FD | Что | K_стU B8 (края) | Минимумы B8 | K_стU B3 (края) | Минимумы B3 | K_стU ≤ 1,5, МГц |"
           " Мода центра шляпы, ГГц | КПД изл. 1710 / 1795 / 1880, % | Решатель, мин | Тетраэдров | Память, ГБ |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    rows = []
    for name, desc in ROWS:
        R = row(name, desc)
        if R is None:
            out.append("| %s | %s | не посчитан | | | | | | | | | |" % (name, desc))
            continue
        rows.append(R)
        out.append("| %s | %s | %s | %s | %s | %s | %s / %s | %s | %s | %s | %s | %s |" % (
            R["name"], R["desc"], R["k8"], R["m8"], R["k3"], R["m3"], R["b8"], R["b3"], R["hat"].replace(".", ","),
            eff_txt(name), nf(R["t"], 1), "{:,}".format(R["cells"]).replace(",", " ") if R["cells"] else "-",
            nf(R["mem"], 1) if R["mem"] else "-"))
    txt = "\n".join(out)
    (OUT / "fz_table.md").write_text(txt + "\n", encoding="utf-8")
    print(txt)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axs = plt.subplots(1, 2, figsize=(13, 4.8))
        for ax, (a, c) in zip(axs, (F.B8, F.B3)):
            for R in rows:
                Z = F.zg(R["name"])
                k = F.kv(Z)
                st = dict(lw=2.4, color="k") if R["name"] == "FZ_c18_fd" else dict(lw=1.2)
                if R["name"] == "FR_pirp_fd":
                    st = dict(lw=1.2, color="0.6", ls="--")
                if R["name"] == "FZ_c18_full":
                    st = dict(lw=1.4, color="r", ls=":")
                import re
                lab = re.sub(r"\b[A-Z][A-Za-z0-9]*_[A-Za-z0-9_]+\b", "", R["desc"])      # без тегов вариантов
                lab = re.sub(r"\s+,", ",", re.sub(r"\s{2,}", " ", lab)).replace("(сверх задания)", "").strip(" ,:")
                lab = lab.replace("номинал: медь 18 мкм, четверть модели, с ДН", "номинал, четверть модели")
                ax.plot(1000 * F.FG, k, label=lab[:62], **st)
            ax.axvspan(1000 * a, 1000 * c, color="0.92")
            ax.axhline(1.5, color="k", lw=0.8, ls="--")
            ax.set_xlim(1000 * a - 60, 1000 * c + 60)
            ax.set_ylim(1.0, 2.6)
            ax.set_xlabel("f, МГц")
            ax.set_ylabel("$K_{\\mathrm{стU}}$")
            ax.grid(alpha=0.3)
        axs[1].legend(fontsize=7, loc="upper right")
        fig.tight_layout()
        fig.savefig(OUT / "fz_K.png", dpi=130)
    except Exception as e:  # noqa: BLE001
        print("рисунок не построен:", e)


if __name__ == "__main__":
    main()
