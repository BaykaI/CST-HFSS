# -*- coding: utf-8 -*-
"""Правки по замечаниям проверяющего: неполная матрица временного решателя, потери по всем входам."""
import io
p = r"C:/WORK/lange/langelib.py"
s = io.open(p, encoding="utf-8").read()

def rep(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:60])
    return s.replace(a, b)

s = rep(s, "    return M, bool(have.all())\n", "    return M, bool(have.all()), have\n")
s = rep(s, "    M, complete = to_matrix(f, S)\n    m = lm.metrics(f, M)\n",
        "    M, complete, have = to_matrix(f, S)\n    m = lm.metrics(f, M)\n"
        "    note = \"\"\n"
        "    if not complete:\n"
        "        # временной решатель с одним возбуждённым портом: часть матрицы неизвестна. Нули в файле не измерены и не\n"
        "        # посчитаны, поэтому K_стU таких входов и потери при их возбуждении из метрик убраны.\n"
        "        miss = [\"S%d%d\" % (i + 1, j + 1) for i in range(4) for j in range(4) if not have[i, j]]\n"
        "        note = (\"\nВНИМАНИЕ: НЕПОЛНАЯ МАТРИЦА. Посчитано возбуждение только части портов, остальное дополнено по симметрии \"\n"
        "                \"поворота и взаимности. Элементы %s НЕ ПОСЧИТАНЫ и записаны нулями. Файл не является моделью \"\n"
        "                \"четырёхполюсника, матрица непассивна, K_стU этих входов по нему не определять\" % \", \".join(miss))\n"
        "        m[\"vswr_ports\"] = [v if have[i, i] else None for i, v in enumerate(m[\"vswr_ports\"])]\n"
        "        m[\"vswr_max\"] = max(v for v in m[\"vswr_ports\"] if v is not None)\n"
        "        m[\"pass\"][\"vswr\"] = bool(m[\"vswr_max\"] <= lm.REQ[\"vswr\"])\n"
        "        m[\"loss_all_max\"] = None\n"
        "        m[\"missing\"] = miss\n")
s = rep(s, "                 % (tag, mesh))\n", "                 % (tag, mesh) + note)\n")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)

p = r"C:/WORK/lange/langemetrics.py"
s = io.open(p, encoding="utf-8").read()
s = rep(s, "    c[\"absorbed\"] = 1.0 - psum ",
        "    pall = (np.abs(S) ** 2).sum(axis=1)                # то же при возбуждении каждого из четырёх портов\n"
        "    c[\"loss_all\"] = (-10 * np.log10(np.maximum(pall, 1e-12))).max(axis=1)   # наибольшие потери по всем входам, дБ\n"
        "    c[\"absorbed\"] = 1.0 - psum ")
s = rep(s, "    m[\"loss_f0\"] = float(np.interp(req[\"f0\"], f, c[\"loss\"]))\n",
        "    m[\"loss_f0\"] = float(np.interp(req[\"f0\"], f, c[\"loss\"]))\n"
        "    m[\"loss_all_max\"] = float(c[\"loss_all\"][b].max())   # наибольшие потери при возбуждении любого входа\n")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
