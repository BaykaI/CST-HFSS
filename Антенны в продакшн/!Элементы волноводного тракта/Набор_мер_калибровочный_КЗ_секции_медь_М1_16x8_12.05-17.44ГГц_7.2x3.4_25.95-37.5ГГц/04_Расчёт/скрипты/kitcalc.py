# -*- coding: utf-8 -*-
"""Калибровочный набор мер (КЗ + секции) для волноводов ГОСТ 16×8 и 7,2×3,4: длины, фазы, задержки, бюджет допусков.
Длина волны в волноводе выбрана по сечению: λg0 - среднее 1/λg на краях стандартной полосы (svv-tech.ru/flangesgost),
так фаза смещённого КЗ симметрична относительно номинала по всей полосе (λ/8: 90° в центре, ~61…119° на краях)."""
import json
import math
from pathlib import Path

C0 = 299.792458          # мм·ГГц
ROOT = Path(r"C:\WORK\calkit")

# сечение: a, b, полоса ГОСТ (ГГц), фланец ГОСТ 13317-89 (A ∥ a, A1 ∥ b, отверстие, контур, фаска), допуски окна ГОСТ
WG = {
    "16x8": dict(name="16×8", a=16.0, b=8.0, f1=12.05, f2=17.44, A=25.0, A1=26.0, d=4.5, W=35.0, ch=2.5,
                 gost="черт. 31, табл. 6 (окно табл. 2: a 16,0+0,04; b 8,00+0,04)", pos_gost=0.1, bolt="Ø4,4−0,03 (М4)",
                 wnd_tol="+0,010", R=0.10, Lsc=7.0),
    "72x34": dict(name="7,2×3,4", a=7.2, b=3.4, f1=25.95, f2=37.50, A=16.0, A1=17.0, d=3.5, W=26.0, ch=2.0,
                  gost="черт. 28, табл. 3 (окно табл. 2: ±0,015)", pos_gost=0.05, bolt="Ø3,4 −0,03/−0,06 (М3)",
                  wnd_tol="±0,005", R=0.08, Lsc=7.0),
}
FRAC = [("λ/8", 1 / 8, "-01"), ("λ/4", 1 / 4, "-02")]          # λ/2 исключена (пометки пользователя 13.10)


def fc(a):
    return C0 / (2 * a)


def lam_g(f, a):
    l0 = C0 / f
    return l0 / math.sqrt(1 - (l0 / (2 * a)) ** 2)


def f_of_lg(lg, a):
    return C0 * math.sqrt(1 / lg ** 2 + 1 / (2 * a) ** 2)


def kit(key):
    w = WG[key]
    a = w["a"]
    lg1, lg2 = lam_g(w["f1"], a), lam_g(w["f2"], a)
    lg0 = 2 / (1 / lg1 + 1 / lg2)
    f0 = f_of_lg(lg0, a)
    out = dict(w, key=key, fc=fc(a), lg1=lg1, lg2=lg2, lg0=lg0, f0=f0, sec=[])
    for lab, k, suf in FRAC:
        L = round(k * lg0, 3)
        ph = lambda f: 720 * L / lam_g(f, a)                      # сдвиг фазы отражения смещённого КЗ, град
        tl = lambda f: 360 * L / lam_g(f, a)                      # электрическая длина отрезка (для TRL Line), град
        out["sec"].append(dict(lab=lab, k=k, suf=suf, L=L, delay_ps=L / C0 * 1000,
                               refl=[ph(w["f1"]), ph(f0), ph(w["f2"])], line=[tl(w["f1"]), tl(f0), tl(w["f2"])]))
    return out


def budget(k):
    """Бюджет допусков: влияние отклонений на фазу/модуль отражения мер (наихудший край полосы)."""
    a, b, lg2, lg1 = k["a"], k["b"], k["lg2"], k["lg1"]
    L4 = [s for s in k["sec"] if s["lab"] == "λ/4"][0]["L"]
    rows = []
    dL = 0.005
    rows.append(("Длина секции ΔL = ±%.3f мм" % dL, "±%.2f° фазы смещённого КЗ (f2)" % (720 * dL / lg2)))
    da = 0.010 if a > 10 else 0.005
    # dφ/da = 180·L·λg·Δa / a³ (из 1/λg = sqrt(1/λ0² − 1/4a²))
    g_a = (1 / a + lg1 ** 2 / (4 * a ** 3)) * da / 2              # Z_pv ∝ (b/a)·λg -> Γ = Δln Z / 2
    rows.append(("Размер a: Δa = %.3f мм (λ/4)" % da, "%.2f° фазы (f1); скачок Z на стыке |Γ| %.4f (%.0f дБ)" %
                 (180 * L4 * lg1 * da / a ** 3, g_a, 20 * math.log10(g_a))))
    db = 0.010 if a > 10 else 0.005
    rows.append(("Размер b: Δb = %.3f мм" % db, "|Γ| ≈ Δb/2b = %.4f (%.0f дБ)" % (db / (2 * b), 20 * math.log10(db / (2 * b)))))
    R = k["R"]
    dfc = 4 * R ** 2 * (1 - math.pi / 4) / (a * b)
    x = (k["fc"] / k["f0"]) ** 2
    rows.append(("Радиус в углах окна R = %.2f мм" % R, "Δfc/fc = %.1e → %.3f° на λ/4 (f0)" % (dfc, 180 * x / (1 - x) * dfc)))
    rows.append(("Смещение окна 0,02 мм (позиция)", "|Γ| < 0,002 (−54 дБ) на стыке, без изменения фазы"))
    rows.append(("Зазор в стыке 2 мкм (плоскостность)", "фаза < 0,1°, потери < 0,005 дБ (контакт по всей площади)"))
    return rows


def main():
    res = {k: kit(k) for k in WG}
    for k, r in res.items():
        r["budget"] = budget(r)
        print("%s: fc %.3f ГГц, полоса %.2f–%.2f, λg %.3f…%.3f, λg0 %.3f мм на f0 = %.3f ГГц"
              % (r["name"], r["fc"], r["f1"], r["f2"], r["lg1"], r["lg2"], r["lg0"], r["f0"]))
        for s in r["sec"]:
            print("  %-4s L = %7.3f мм  задержка %6.3f пс  отражение %5.1f / %5.1f / %5.1f°   линия %5.1f / %5.1f / %5.1f°"
                  % (s["lab"], s["L"], s["delay_ps"], *s["refl"], *s["line"]))
        for a_, b_ in r["budget"]:
            print("   ", a_, "→", b_)
    (ROOT / "kit.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    main()
