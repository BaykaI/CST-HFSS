# -*- coding: utf-8 -*-
"""Метрики квадратурного моста 3 дБ (мост Ланге) по матрице S четырёхполюсника 4x4.

Нумерация портов (задаётся построителем langelib, проверяется функцией check_roles):
  1  вход,
  2  прямой выход (соединён со входом по постоянному току),
  3  связанный выход (со стороны входа, опережает прямой на 90 градусов),
  4  развязанный.
Матрица S[k, i-1, j-1] = S_ij (выход i, вход j), нормировка 50 Ом.

Требования по умолчанию (REQ): полоса 10,7-14,5 ГГц, разбаланс амплитуд не больше +-0,5 дБ,
отклонение разности фаз от 90 градусов не больше +-5 градусов, K_стU входов не больше 1,3,
развязка не хуже 17 дБ (цель 20 дБ).
"""
import json
from pathlib import Path

import numpy as np

REQ = dict(f1=10.7, f2=14.5, f0=12.6, imb=0.5, dph=5.0, vswr=1.3, iso=17.0, iso_goal=20.0)


def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-12))


def vswr(g):
    g = np.minimum(np.abs(g), 0.999)
    return (1 + g) / (1 - g)


def wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def curves(f, S):
    """Кривые по частоте: разбаланс, разность фаз, K_стU, развязка, потери."""
    s11, s21, s31, s41 = S[:, 0, 0], S[:, 1, 0], S[:, 2, 0], S[:, 3, 0]
    c = dict(f=np.asarray(f, float))
    c["imb"] = db(s31) - db(s21)                       # связанный минус прямой, дБ
    c["dph"] = wrap(np.degrees(np.angle(s31 / s21)) - 90.0)   # отклонение разности фаз от 90 градусов
    c["vswr"] = np.stack([vswr(S[:, i, i]) for i in range(4)], axis=1)
    c["vmax"] = c["vswr"].max(axis=1)
    c["iso"] = -np.maximum(db(s41), db(S[:, 2, 1]))     # развязка: худшая из S41 и S32, дБ (положительная)
    psum = (np.abs(S[:, :, 0]) ** 2).sum(axis=1)       # мощность на всех портах при возбуждении порта 1
    c["loss"] = -10 * np.log10(np.maximum(psum, 1e-12))   # потери (тепло и излучение), дБ
    pall = (np.abs(S) ** 2).sum(axis=1)                # то же при возбуждении каждого из четырёх портов
    c["loss_all"] = (-10 * np.log10(np.maximum(pall, 1e-12))).max(axis=1)   # наибольшие потери по всем входам, дБ
    c["absorbed"] = 1.0 - psum                         # доля мощности, 1 - сумма
    c["split"] = -10 * np.log10(np.maximum(np.abs(s21) ** 2 + np.abs(s31) ** 2, 1e-12))   # недобор суммы выходов
    c["s21"], c["s31"], c["s41"], c["s11"] = db(s21), db(s31), db(s41), db(s11)
    return c


def _interval(f, ok, f0):
    """Наибольший непрерывный участок, где ok истинно; предпочтение участку, содержащему f0."""
    best = None
    i = 0
    n = len(f)
    while i < n:
        if ok[i]:
            j = i
            while j + 1 < n and ok[j + 1]:
                j += 1
            seg = (float(f[i]), float(f[j]))
            has = seg[0] <= f0 <= seg[1]
            key = (has, seg[1] - seg[0])
            if best is None or key > best[0]:
                best = (key, seg)
            i = j + 1
        else:
            i += 1
    if best is None:
        return None
    a, b = best[1]
    return dict(f1=a, f2=b, bw=b - a, rel=2 * (b - a) / (a + b) if a + b > 0 else 0.0, has_f0=bool(best[0][0]))


def check_roles(f, S, req=REQ):
    """Проверка назначения портов по результату расчёта."""
    k = int(np.argmin(np.abs(np.asarray(f) - req["f0"])))
    p = np.abs(S[k, :, 0]) ** 2
    ph = float(wrap(np.degrees(np.angle(S[k, 2, 0] / S[k, 1, 0]))))
    iso_port = int(np.argmin(p[1:])) + 2
    ok = (iso_port == 4) and (60.0 < ph < 120.0)
    return dict(ok=bool(ok), isolated_port=iso_port, phase_31_21_deg=ph,
                p21_dB=float(10 * np.log10(p[1])), p31_dB=float(10 * np.log10(p[2])),
                p41_dB=float(10 * np.log10(p[3])),
                note="порт 4 развязан, порт 3 опережает порт 2 на 90 град." if ok else "НАЗНАЧЕНИЕ ПОРТОВ НЕ ПОДТВЕРЖДЕНО")


def metrics(f, S, req=REQ):
    f = np.asarray(f, float)
    c = curves(f, S)
    b = (f >= req["f1"] - 1e-9) & (f <= req["f2"] + 1e-9)
    m = {}
    m["imb_min"], m["imb_max"] = float(c["imb"][b].min()), float(c["imb"][b].max())
    m["imb_abs"] = float(np.abs(c["imb"][b]).max())
    m["dph_min"], m["dph_max"] = float(c["dph"][b].min()), float(c["dph"][b].max())
    m["dph_abs"] = float(np.abs(c["dph"][b]).max())
    m["vswr_ports"] = [float(c["vswr"][b, i].max()) for i in range(4)]
    m["vswr_max"] = float(c["vmax"][b].max())
    m["iso_min"] = float(c["iso"][b].min())
    m["iso41_min"] = float((-c["s41"][b]).min())
    m["loss_max"], m["loss_mean"] = float(c["loss"][b].max()), float(c["loss"][b].mean())
    m["loss_f0"] = float(np.interp(req["f0"], f, c["loss"]))
    m["loss_all_max"] = float(c["loss_all"][b].max())   # наибольшие потери при возбуждении любого входа
    m["absorbed_max"] = float(c["absorbed"][b].max())
    m["s21_f0"], m["s31_f0"] = float(np.interp(req["f0"], f, c["s21"])), float(np.interp(req["f0"], f, c["s31"]))
    m["s21_min"], m["s31_min"] = float(c["s21"][b].min()), float(c["s31"][b].min())
    # точка равного деления и наибольшая связь
    k = int(np.argmax(c["s31"]))
    m["f_cpl_max"], m["cpl_max"] = float(f[k]), float(c["s31"][k])
    m["imb_at_cplmax"] = float(c["imb"][k])
    # минимумы K_стU входа: должны стоять внутри рабочей полосы
    v = c["vswr"][:, 0]
    kk = [i for i in range(1, len(f) - 1) if v[i] < v[i - 1] and v[i] <= v[i + 1]]
    m["vswr1_minima"] = [dict(f=float(f[i]), v=float(v[i]), inside=bool(req["f1"] <= f[i] <= req["f2"])) for i in kk]
    m["vswr1_global_min_f"] = float(f[int(np.argmin(v))])
    m["vswr1_min_inside"] = bool(req["f1"] <= m["vswr1_global_min_f"] <= req["f2"])
    # полосы
    ok_q = (np.abs(c["imb"]) <= req["imb"]) & (np.abs(c["dph"]) <= req["dph"])
    ok_all = ok_q & (c["vmax"] <= req["vswr"]) & (c["iso"] >= req["iso"])
    m["band_quad"] = _interval(f, ok_q, req["f0"])       # по разбалансу и фазе
    m["band_all"] = _interval(f, ok_all, req["f0"])      # по всем требованиям
    m["pass"] = dict(imb=bool(m["imb_abs"] <= req["imb"]), dph=bool(m["dph_abs"] <= req["dph"]),
                     vswr=bool(m["vswr_max"] <= req["vswr"]), iso=bool(m["iso_min"] >= req["iso"]))
    m["pass_all"] = bool(all(m["pass"].values()))
    m["roles"] = check_roles(f, S, req)
    m["goal"] = goal(m, req)
    return m


def goal(m, req=REQ):
    """Целевая функция (меньше лучше). Все слагаемые приведены к своим пределам: 1,0 = на пределе.
    J = наибольшее из приведённых + 0,25 среднего + штраф за минимум K_стU вне полосы."""
    g_lim = (req["vswr"] - 1) / (req["vswr"] + 1)
    g = (m["vswr_max"] - 1) / (m["vswr_max"] + 1)
    parts = [m["imb_abs"] / req["imb"], m["dph_abs"] / req["dph"], g / g_lim,
             10 ** ((req["iso_goal"] - m["iso_min"]) / 20.0)]
    j = max(parts) + 0.25 * float(np.mean(parts))
    if not m.get("vswr1_min_inside", True):
        j += 0.2
    return float(j)


def summary(m):
    """Строка итогов: результат рядом с требованием."""
    bq = m.get("band_quad") or {}
    s = ("разбаланс от %+.2f до %+.2f дБ (предел ±0.5), фаза от %+.1f до %+.1f° (предел ±5), K_стU ≤ %.2f (предел 1.3), "
         "развязка ≥ %.1f дБ (требование 17-20), потери ≤ %.2f дБ, полоса по ±0.5 дБ и ±5° %s, цель %.3f"
         % (m["imb_min"], m["imb_max"], m["dph_min"], m["dph_max"], m["vswr_max"], m["iso_min"], m["loss_max"],
            ("%.2f-%.2f ГГц (%.0f %%)" % (bq["f1"], bq["f2"], 100 * bq["rel"])) if bq else "нет", m["goal"]))
    return s.replace(".", ",")


def write_snp(path, f, S, z0=50.0, comment=""):
    """Touchstone v1: ГГц, S, Re/Im, R 50. Для 4 портов матрица по строкам."""
    n = S.shape[1]
    lines = ["! " + ln for ln in comment.splitlines() if ln.strip()]
    lines.append("# GHz S RI R %g" % z0)
    for k in range(len(f)):
        for i in range(n):
            row = " ".join("%.9e %.9e" % (S[k, i, j].real, S[k, i, j].imag) for j in range(n))
            lines.append(("%.6f " % f[k] if i == 0 else "    ") + row)
    # строки пояснений в UTF-8 (раньше писались в ASCII и кириллица превращалась в знаки вопроса)
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_snp(path):
    """Чтение touchstone, записанного write_snp (или любого RI-файла в ГГц)."""
    path = Path(path)
    n = int(path.suffix[2:-1])
    vals = []
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        ln = ln.split("!")[0].strip()
        if not ln or ln.startswith("#"):
            continue
        vals += [float(x) for x in ln.split()]
    a = np.array(vals).reshape(-1, 1 + 2 * n * n)
    f = a[:, 0]
    S = (a[:, 1::2] + 1j * a[:, 2::2]).reshape(-1, n, n)
    return f, S


if __name__ == "__main__":
    import sys
    f, S = read_snp(sys.argv[1])
    m = metrics(f, S)
    print(summary(m))
    print(json.dumps(m, indent=1, ensure_ascii=False))
