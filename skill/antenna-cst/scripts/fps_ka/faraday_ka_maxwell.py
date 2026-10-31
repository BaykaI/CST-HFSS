# -*- coding: utf-8 -*-
"""Магнитная цепь фазовращателя в Maxwell 3D (магнитостатика), отдельный проект и отдельная копия AEDT.
Геометрия как в faraday_ka_full.py: стержень 1,45×1,45 мм (феррит), соленоид (гильза 0,3 мм, ток NI
азимутальный через сечение-лист), две П-скобы по ±x.
Случаи:
  coil_yoke / coil_bare — обмотка NI ампер-витков, феррит линейный μr = MU_FER, скобы есть / нет
                          → поле H вдоль оси стержня (эффективность намагничивания);
  rem_yoke / rem_bare   — остаточное состояние: стержень = жёсткий магнит Br = 4πMr, без тока,
                          → размагничивающее поле Hd в стержне (память: Hd должно быть ≪ Hc феррита).
Выход: results_faraday_ka/maxwell/<case>_Hz.txt (z, Hz вдоль оси), summary.json, FIG3_maxwell.png.
"""
import json
import os
import sys

import numpy as np
from ansys.aedt.core import Maxwell3d

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F

PROJ = os.path.join(F.ROOT, "Faraday_PS_Ka34_magnet.aedt")
OUT = os.path.join(F.ROOT, "results_faraday_ka", "maxwell")
os.makedirs(OUT, exist_ok=True)
P = F.P
G = dict(gap=0.05, t_coil=0.3, t_yoke=0.6, c_yoke=0.3)
NI = float(os.environ.get("FPS_NI", "10"))          # ампер-витков
MU_FER = 30.0                                        # начальная μ литиевого феррита (линейная модель)
MU0 = 4e-7 * np.pi
BR = P["M4pi"] * 1e-4                                # 4πMr, Тл
OE = 1000 / (4 * np.pi)                              # А/м в 1 Э


def geometry(m, with_yoke, remanent):
    md = m.modeler
    md.model_units = "mm"
    hs, Lb, Lf = P["s"] / 2, P["Lb"], P["Lf"]
    Lt = 2 * Lb + Lf
    mats = m.materials
    soft = mats.add_material("fer_soft"); soft.permeability = MU_FER
    mag = mats.add_material("fer_mag"); mag.permeability = 1.0
    mag.set_magnetic_coercivity(-BR / MU0, 0, 0, 1)   # жёсткий магнит, M вдоль +z
    loop = remanent == "loop"                           # скобы тоже намагничены (замкнутый контур потока)
    for nm, v in (("fer_mag_mz", (0, 0, -1)), ("fer_mag_px", (1, 0, 0)), ("fer_mag_mx", (-1, 0, 0))):
        mm = mats.add_material(nm); mm.permeability = 1.0
        mm.set_magnetic_coercivity(-BR / MU0, *v)
    md.create_box([-hs, -hs, 0], [2 * hs, 2 * hs, Lb], name="buf1", material="fer_soft")
    md.create_box([-hs, -hs, Lb], [2 * hs, 2 * hs, Lf], name="ferrite", material="fer_mag" if remanent else "fer_soft")
    md.create_box([-hs, -hs, Lb + Lf], [2 * hs, 2 * hs, Lb], name="buf2", material="fer_soft")
    a_in = hs + G["gap"]; a_out = a_in + G["t_coil"]
    if not remanent:
        co = md.create_box([-a_out, -a_out, Lb], [2 * a_out, 2 * a_out, Lf], name="coil", material="copper")
        ci = md.create_box([-a_in, -a_in, Lb], [2 * a_in, 2 * a_in, Lf], name="coil_in", material="copper")
        md.subtract(co, [ci], keep_originals=False)
        # сечение гильзы плоскостью y = 0 → два листа; на листе со стороны +x задаём ток NI (азимутальный)
        md.section("coil", "XZ")
        sheets = md.separate_bodies("coil_Section1")
        sheets = sheets if isinstance(sheets, list) else md.get_objects_in_group("Sheets")
        sh = [n for n in sheets if md[n].bounding_box[0] > 0][0]
        m.assign_current(sh, amplitude="%gA" % NI, solid=True, name="NI")
    if with_yoke:
        x1 = a_out + G["gap"]; x2 = x1 + G["t_yoke"]
        for sgn, nm in ((1, "yoke_p"), (-1, "yoke_n")):
            xs = lambda a, b: [min(sgn * a, sgn * b), abs(b - a)]
            # поток: стержень +z → верхние ножки наружу (±x) → брус −z → нижние ножки к стержню (∓x)
            mb, m2, m1 = (("fer_mag_mz", "fer_mag_px" if sgn > 0 else "fer_mag_mx",
                           "fer_mag_mx" if sgn > 0 else "fer_mag_px") if loop else ("fer_soft",) * 3)
            xl = x1 if loop else x2          # отдельные ножки не должны пересекать брус
            parts = [md.create_box([xs(x1, x2)[0], -hs, G["c_yoke"]], [xs(x1, x2)[1], 2 * hs, Lt - 2 * G["c_yoke"]],
                                   name=nm, material=mb),
                     md.create_box([xs(hs, xl)[0], -hs, G["c_yoke"]], [xs(hs, xl)[1], 2 * hs, Lb - 2 * G["c_yoke"]],
                                   name=nm + "_l1", material=m1),
                     md.create_box([xs(hs, xl)[0], -hs, Lb + Lf + G["c_yoke"]], [xs(hs, xl)[1], 2 * hs, Lb - 2 * G["c_yoke"]],
                                   name=nm + "_l2", material=m2)]
            if not loop:
                md.unite(parts)
    m.modeler.create_region([300, 300, 300, 300, 100, 100])   # % — окружение
    return Lt


def run_case(case):
    with_yoke = case.endswith("yoke") or case.endswith("loop")
    remanent = "loop" if case == "rem_loop" else case.startswith("rem")
    m = Maxwell3d(project=PROJ, design=case, solution_type="Magnetostatic", version="2024.2",
                  non_graphical=False, new_desktop=False, close_on_exit=False, remove_lock=True)
    if m.modeler.object_names:
        m.modeler.delete(m.modeler.object_names)
    Lt = geometry(m, with_yoke, remanent)
    st = m.create_setup("Setup1")
    st.props["MaximumPasses"] = 12
    st.props["PercentError"] = 0.5
    st.update()
    m.save_project()
    ok = m.analyze_setup("Setup1", cores=8, use_auto_settings=False)
    print(case, "решено:", ok, flush=True)
    # Hz вдоль оси стержня
    fn = os.path.join(OUT, case + "_Hz.fld")
    zz = np.arange(0, Lt + 1e-9, 0.25)
    try:
        m.post.export_field_file_on_grid("H", solution="Setup1 : LastAdaptive", file_name=fn, grid_type="Cartesian",
                                         grid_start=[0, 0, 0], grid_stop=[0, 0, Lt], grid_step=[1, 1, 0.25],
                                         is_vector=True)
    except Exception as e:
        print("ExportOnGrid не удался (%s), экспорт по точкам" % e, flush=True)
        m.post.export_field_file(quantity="H", solution="Setup1 : LastAdaptive", output_file=fn,
                                 sample_points=[[0, 0, float(z)] for z in zz])
    z, Hz = [], []
    for line in open(fn, encoding="utf-8", errors="ignore"):
        t = line.replace(",", " ").split()
        if len(t) >= 6:
            try:
                z.append(float(t[2])); Hz.append(float(t[5]))
            except ValueError:
                pass
    z, Hz = np.array(z), np.array(Hz)
    if z.max() < 1:          # ExportOnGrid пишет координаты в метрах
        z = z * 1e3
    np.savetxt(os.path.join(OUT, case + "_Hz.txt"), np.c_[z, Hz / OE], header="z, мм ; Hz на оси, Э")
    sel = (z >= P["Lb"] + 1) & (z <= P["Lb"] + P["Lf"] - 1)     # внутри намагниченного участка
    res = dict(case=case, NI=NI if not remanent else 0, Hz_mean_Oe=float(Hz[sel].mean() / OE),
               Hz_min_Oe=float(Hz[sel].min() / OE), Hz_max_Oe=float(Hz[sel].max() / OE))
    print(res, flush=True)
    m.save_project()
    return res


if __name__ == "__main__":
    cases = sys.argv[1].split(",") if len(sys.argv) > 1 else ["coil_yoke", "coil_bare", "rem_yoke", "rem_bare"]
    # отдельная копия AEDT, чтобы не мешать HFSS; сессия живёт в этом процессе до конца
    first = Maxwell3d(project=PROJ, design=cases[0], solution_type="Magnetostatic", version="2024.2",
                      non_graphical=False, new_desktop=True, close_on_exit=False, remove_lock=True)
    out = {}
    for c in cases:
        out[c] = run_case(c)
    sp = os.path.join(OUT, "summary.json")
    old = json.load(open(sp)) if os.path.exists(sp) else {}
    old.update(out)
    json.dump(old, open(sp, "w"), indent=1)
    print("готово:", json.dumps(out, ensure_ascii=False))
    first.release_desktop(close_projects=False, close_desktop=False)
