# -*- coding: utf-8 -*-
"""Технологичный вариант (сухая сборка): 2D электростатика сечения горловины при 12 кВ.
Сравнение: G8 (шина R3 на листе 3 мм) и ТК (лист 3 мм с полным скруглением R1,5, без шины), зазор 3 мм,
вкладыш ПЭ |x| <= Wb, |z| <= Tb. Выводит Z0, максимум поля в ПЭ и нормальное поле на поверхности лапы в ПЭ
вдоль грани (оно задаёт допустимый воздушный зазор ПЭ-металл), поле в воздухе у торца щёчки вкладыша.
Критерий зазора: слой воздуха t в ПЭ с нормальным полем En не разряжается, если eps*En*t < Vb(t) (Пашен, воздух 1 атм).
python es2d_tk.py"""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\viv12kv")
import es2d as S

sys.stdout.reconfigure(encoding="utf-8")
U = 12000.0
EPS = 2.3
XE, T = 1.5, 3.0


def paschen(t_mm):
    """Пробивное напряжение воздуха 1 атм, зазор t мм (A=15, B=365, gamma=0,01)."""
    pd = 760.0 * t_mm / 10.0
    den = np.log(15.0 * pd) - np.log(np.log(1 + 1 / 0.01))
    return np.where(den > 0.3, 365.0 * pd / np.maximum(den, 0.3), 1e9)


def en_allowed(t_mm):
    return paschen(t_mm) / (EPS * t_mm) / 1000.0      # кВ/мм в ПЭ


def case(name, bus, Wb=20.0, Tb=8.0):
    x = S.graded(Wb + 6, 0.025, 420.0)
    z = S.graded(Tb + 3, 0.025, 420.0)

    def metal(X, Z):
        m = S.rounded_rect(X, Z, XE + (3.0 - T / 2 if bus else 0.0), 320.0, -T / 2, T / 2, T / 2)
        if bus:
            m |= (X - (XE + 3.0)) ** 2 + Z ** 2 <= 9.0
        return m

    cond = lambda X, Z: np.where(metal(X, Z), U / 2, np.nan)
    eps_fn = lambda X, Z: np.where((np.abs(X) <= Wb) & (np.abs(Z) <= Tb), EPS, 1.0)
    r = S.line(x, z, cond, eps_fn, U)
    Xc, Zc = np.meshgrid(r["xc"], r["zc"], indexing="ij")
    E = r["E"] / 1000.0                                      # кВ/мм
    inm = metal(Xc, Zc)
    pe = (r["eps"] > 1.5) & ~inm
    air = (r["eps"] < 1.5) & ~inm
    # ячейки ПЭ, касающиеся металла (сосед по x или z - металл)
    nb = np.zeros_like(inm)
    nb[1:, :] |= inm[:-1, :]; nb[:-1, :] |= inm[1:, :]; nb[:, 1:] |= inm[:, :-1]; nb[:, :-1] |= inm[:, 1:]
    surf = pe & nb
    out = dict(name=name, Z0=float(r["Z0"]), eeff=float(r["eeff"]), Emax_pe=float(E[pe].max()),
               Emax_air=float(E[air].max()))
    k = np.unravel_index(np.argmax(np.where(pe, E, 0)), E.shape)
    out["Emax_pe_at"] = (float(Xc[k]), float(Zc[k]))
    # нормальное поле на верхней грани лапы (z = T/2) в ПЭ по x
    prof = []
    for xv in (2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 18.0, 19.5):
        m = surf & (np.abs(Xc - xv) < 0.3) & (Zc > 0.3)
        if m.any():
            prof.append((xv, float(E[m].max())))
    out["En_face"] = prof
    # воздух у торца щёчки: x в (Wb, Wb+1), у грани лапы
    m = air & (Xc > Wb) & (Xc < Wb + 1.0) & (Zc < T / 2 + 1.0)
    out["E_air_cheek_end"] = float(E[m].max()) if m.any() else None
    # воздух у наружной поверхности вкладыша (z = Tb..Tb+0,3) над щелью
    m = air & (Zc > Tb) & (Zc < Tb + 0.3) & (Xc < Wb)
    out["E_air_top"] = float(E[m].max()) if m.any() else None
    # где нужна посадка с натягом: доля поверхности ПЭ-металл с En выше допустимого для зазоров 0,02/0,05/0,1 мм
    for tg in (0.02, 0.05, 0.1, 0.2):
        lim = float(en_allowed(np.array(tg)))
        xs_ = Xc[surf & (E > lim)]
        out["need_t%.2f" % tg] = dict(En_lim=round(lim, 2), x_upto=float(xs_.max()) if xs_.size else None)
    return out


if __name__ == "__main__":
    for tg in (0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0):
        print("зазор %.2f мм: Vb %.0f В, допустимое En в ПЭ %.2f кВ/мм" % (tg, paschen(np.array(tg)), en_allowed(np.array(tg))))
    res = [case("G8_шина_R3", True), case("ТК_лист_R1,5", False), case("ТК_лист_R1,5_щёчки30", False, Wb=30.0)]
    for o in res:
        print(json.dumps(o, ensure_ascii=False))
    (S.__dict__.get("ROOT") or None)
    open(r"C:\WORK\viv12kv\runs\es2d_tk.json", "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
