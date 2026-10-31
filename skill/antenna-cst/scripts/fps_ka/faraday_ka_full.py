# -*- coding: utf-8 -*-
"""Полная RF-модель фазовращателя по статье: стержень с проводящим покрытием (медь 3 мкм), обмотка
продольного намагничивания (соленоид — медная гильза 0,3 мм поверх изоляции 0,05 мм) и две П-образные
ферритовые скобы магнитопровода по ±x (толщина 0,6 мм, концы касаются стержня на ненамагниченных участках).
Всё в воздушной полости, снаружи PEC. Дизайн Faraday_Ka34_full в том же проекте; результаты в
results_faraday_ka/full/m*.json (тот же формат, что у голого стержня).
  faraday_ka_full.py build        — построить
  faraday_ka_full.py run 1,-1     — посчитать состояния
"""
import os
import sys

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_build as F

F.DESIGN = "Faraday_Ka34_full"
F.OUT = os.path.join(F.ROOT, "results_faraday_ka", "full")
os.makedirs(F.OUT, exist_ok=True)

G = dict(t_met=3e-3, gap=0.05, t_coil=0.3, t_yoke=0.6, c_yoke=0.3, R_air=2.3)   # мм


def build():
    hfss = F.build()                      # стержень, порты, подмагничивание, Setup1 + свип (в новом дизайне)
    md = hfss.modeler
    P = F.P
    hs, Lb, Lf = P["s"] / 2, P["Lb"], P["Lf"]
    Lt = 2 * Lb + Lf
    # --- металлизация боковой поверхности: конечная проводимость (медь) с толщиной плёнки
    side = []
    for o in ("buf1", "ferrite", "buf2"):
        side += [f.id for f in md[o].faces if abs(f.normal[2]) < 1e-3]
    hfss.assign_finite_conductivity(side, material="copper", thickness="%gum" % (G["t_met"] * 1e3), name="metallization")
    # --- неферромагнитный при СВЧ феррит скоб (ε 15, μ 1)
    if not hfss.materials.exists_material("fer_yoke"):
        m = hfss.materials.add_material("fer_yoke")
        m.permittivity = P["eps_f"]
        m.dielectric_loss_tangent = P["tgd_f"]
    # --- соленоид: медная гильза квадратного сечения над зазором
    a_in = hs + G["gap"]
    a_out = a_in + G["t_coil"]
    co = md.create_box([-a_out, -a_out, Lb], [2 * a_out, 2 * a_out, Lf], name="coil", material="copper")
    ci = md.create_box([-a_in, -a_in, Lb], [2 * a_in, 2 * a_in, Lf], name="coil_in", material="copper")
    md.subtract(co, [ci], keep_originals=False)
    # --- две П-скобы по ±x: продольный брус + две ножки, касающиеся стержня на буферах
    x1 = a_out + G["gap"]                 # внутренняя грань бруса
    x2 = x1 + G["t_yoke"]
    for sgn, nm in ((1, "yoke_p"), (-1, "yoke_n")):
        xs = lambda a, b: [min(sgn * a, sgn * b), abs(b - a)]
        bar = md.create_box([xs(x1, x2)[0], -hs, G["c_yoke"]], [xs(x1, x2)[1], 2 * hs, Lt - 2 * G["c_yoke"]],
                            name=nm, material="fer_yoke")
        l1 = md.create_box([xs(hs, x2)[0], -hs, G["c_yoke"]], [xs(hs, x2)[1], 2 * hs, Lb - 2 * G["c_yoke"]],
                           name=nm + "_l1", material="fer_yoke")
        l2 = md.create_box([xs(hs, x2)[0], -hs, Lb + Lf + G["c_yoke"]], [xs(hs, x2)[1], 2 * hs, Lb - 2 * G["c_yoke"]],
                           name=nm + "_l2", material="fer_yoke")
        md.unite([bar, l1, l2])
    # --- воздушная полость вокруг (снаружи PEC-фон), без стержня и обвязки
    R = G["R_air"]
    air = md.create_box([-R, -R, 0], [2 * R, 2 * R, Lt], name="air", material="vacuum")
    md.subtract(air, ["buf1", "ferrite", "buf2", "coil", "yoke_p", "yoke_n"], keep_originals=True)
    hfss.save_project()
    print("Построено:", F.DESIGN, "диаметр обвязки %.2f мм" % (2 * (x2 ** 2 + hs ** 2) ** 0.5))
    return hfss


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        build()
    elif cmd == "run":
        F.run([float(x) for x in sys.argv[2].split(",")])
