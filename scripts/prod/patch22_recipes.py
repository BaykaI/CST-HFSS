# -*- coding: utf-8 -*-
"""Рецепты вариантов модели. Каждый вариант = копия исходного проекта + добавленные пункты истории + параметры.
Исходная история разработчика не меняется, всё новое добавляется в конец History List (попадает и в .bas)."""

# ---- новые параметры производственной модели (все в мм / ГГц)
P_LOSS = dict(tand=0.02, tand_f=2.55, sig_cu=5.8e7)
P_MECH = dict(p_so=32.0, d_hole=3.2, d_clr=4.4, d_so=5.5, h_head=2.4, eps_ny=3.5, tand_ny=0.02,
              k_x=32.0, d_key=1.6, d_kclr=2.8)
# площадки ножек SMA: в Gerber от 0,25 до sma_e+sma_l от торца; в МОДЕЛИ - от sma_e (порт CST на торце не должен
# захватывать незаземлённые проводники: при sma_e=0,25 порт видел 3 Q-TEM моды и давал ложный КСВН ~4)
P_SMA = dict(sma_x=3.4, sma_w=2.2, sma_l=3.25, sma_e=1.5, via_d=0.6, via_y=2.5)

MAT_LOSS = '''With Material
     .Reset
     .Name "FR4_KB6160_niz"
     .Folder ""
     .FrqType "all"
     .Type "Normal"
     .SetMaterialUnit "GHz", "mm"
     .Epsilon "eps"
     .Mu "1"
     .Kappa "0"
     .TanD "tand"
     .TanDFreq "tand_f"
     .TanDGiven "True"
     .TanDModel "ConstTanD"
     .KappaM "0"
     .TanDM "0"
     .TanDMFreq "0"
     .TanDMGiven "False"
     .TanDMModel "ConstKappa"
     .DispModelEps "None"
     .DispModelMu "None"
     .Colour "1", "0.501961", "0.25098"
     .Wireframe "False"
     .Transparency "0"
     .Create
End With
With Material
     .Reset
     .Name "FR4_KB6160_verh"
     .Folder ""
     .FrqType "all"
     .Type "Normal"
     .SetMaterialUnit "GHz", "mm"
     .Epsilon "eps2"
     .Mu "1"
     .Kappa "0"
     .TanD "tand"
     .TanDFreq "tand_f"
     .TanDGiven "True"
     .TanDModel "ConstTanD"
     .KappaM "0"
     .TanDM "0"
     .TanDMFreq "0"
     .TanDMGiven "False"
     .TanDMModel "ConstKappa"
     .DispModelEps "None"
     .DispModelMu "None"
     .Colour "0", "1", "1"
     .Wireframe "False"
     .Transparency "0"
     .Create
End With
With Material
     .Reset
     .Name "Cu_med"
     .Folder ""
     .FrqType "all"
     .Type "Lossy metal"
     .SetMaterialUnit "GHz", "mm"
     .Mu "1.0"
     .Kappa "sig_cu"
     .Rho "8930.0"
     .Colour "1", "0.66", "0"
     .Wireframe "False"
     .Transparency "0"
     .Create
End With'''

CHG_LOSS = "\n".join(['Solid.ChangeMaterial "component1:solid6", "FR4_KB6160_niz"',
                      'Solid.ChangeMaterial "component1:solid1", "FR4_KB6160_verh"'] +
                     ['Solid.ChangeMaterial "component1:%s", "Cu_med"' % s for s in ("solid2", "solid3", "solid4", "solid8", "solid9", "solid10")])

MAT_NY = '''With Material
     .Reset
     .Name "Poliamid_PA6"
     .Folder ""
     .FrqType "all"
     .Type "Normal"
     .SetMaterialUnit "GHz", "mm"
     .Epsilon "eps_ny"
     .Mu "1"
     .Kappa "0"
     .TanD "tand_ny"
     .TanDFreq "tand_f"
     .TanDGiven "True"
     .TanDModel "ConstTanD"
     .DispModelEps "None"
     .DispModelMu "None"
     .Colour "0.85", "0.85", "0.75"
     .Wireframe "False"
     .Transparency "0"
     .Create
End With'''

MAT_BRASS = '''With Material
     .Reset
     .Name "Latun_brass"
     .Folder ""
     .FrqType "all"
     .Type "Lossy metal"
     .SetMaterialUnit "GHz", "mm"
     .Mu "1.0"
     .Kappa "1.5e7"
     .Rho "8500.0"
     .Colour "0.8", "0.7", "0.2"
     .Create
End With'''


def cyl(name, mat, r, z0, z1, xc, yc):
    return ('With Cylinder\n     .Reset\n     .Name "%s"\n     .Component "component1"\n     .Material "%s"\n'
            '     .OuterRadius "%s"\n     .InnerRadius "0.0"\n     .Axis "z"\n     .Zrange "%s", "%s"\n'
            '     .Xcenter "%s"\n     .Ycenter "%s"\n     .Segments "0"\n     .Create\nEnd With' % (name, mat, r, z0, z1, xc, yc))


def brick(name, mat, x0, x1, y0, y1, z0, z1):
    return ('With Brick\n     .Reset\n     .Name "%s"\n     .Component "component1"\n     .Material "%s"\n'
            '     .Xrange "%s", "%s"\n     .Yrange "%s", "%s"\n     .Zrange "%s", "%s"\n     .Create\nEnd With' % (name, mat, x0, x1, y0, y1, z0, z1))


CORN = [("1", "p_so", "p_so"), ("2", "-p_so", "p_so"), ("3", "-p_so", "-p_so"), ("4", "p_so", "-p_so")]


def hist_mech(mat="Poliamid_PA6"):
    """Отверстия под стойки М3 (обе платы) + вырезы в земле, стойки 8 мм (h2), винты и головки; ключ D1,6 в (k_x; 0)."""
    H = []
    for i, x, y in CORN:
        H.append(("define cylinder: component1:hole%s" % i, cyl("hole" + i, "Vacuum", "d_hole/2", "-t", "h1+h2+h3+t", x, y)))
        H.append(("boolean subtract shapes: component1:solid6, component1:hole%s" % i,
                  'Solid.Subtract "component1:solid6", "component1:hole%s"' % i))
        # после вычитания hole исчезает - строим заново для верхней платы
        H.append(("define cylinder: component1:holeB%s" % i, cyl("holeB" + i, "Vacuum", "d_hole/2", "-t", "h1+h2+h3+t", x, y)))
        H.append(("boolean subtract shapes: component1:solid1, component1:holeB%s" % i,
                  'Solid.Subtract "component1:solid1", "component1:holeB%s"' % i))
        H.append(("define cylinder: component1:clr%s" % i, cyl("clr" + i, "Vacuum", "d_clr/2", "-t", "0", x, y)))
        H.append(("boolean subtract shapes: component1:solid3, component1:clr%s" % i,
                  'Solid.Subtract "component1:solid3", "component1:clr%s"' % i))
        H.append(("define cylinder: component1:stoika%s" % i, cyl("stoika" + i, mat, "d_so/2", "h1", "h1+h2", x, y)))
        H.append(("define cylinder: component1:vintA%s" % i, cyl("vintA" + i, mat, "d_hole/2", "-t", "h1", x, y)))
        H.append(("define cylinder: component1:vintB%s" % i, cyl("vintB" + i, mat, "d_hole/2", "h1+h2", "h1+h2+h3", x, y)))
        H.append(("define cylinder: component1:golovkaA%s" % i, cyl("golovkaA" + i, mat, "d_so/2", "-t-h_head", "-t", x, y)))
        H.append(("define cylinder: component1:golovkaB%s" % i, cyl("golovkaB" + i, mat, "d_so/2", "h1+h2+h3", "h1+h2+h3+h_head", x, y)))
    # ключ: отверстие D1,6 в обеих платах в точке (k_x; 0), вырез в земле D2,8
    H.append(("define cylinder: component1:keyA", cyl("keyA", "Vacuum", "d_key/2", "-t", "h1+h2+h3+t", "k_x", "0")))
    H.append(("boolean subtract shapes: component1:solid6, component1:keyA", 'Solid.Subtract "component1:solid6", "component1:keyA"'))
    H.append(("define cylinder: component1:keyB", cyl("keyB", "Vacuum", "d_key/2", "-t", "h1+h2+h3+t", "k_x", "0")))
    H.append(("boolean subtract shapes: component1:solid1, component1:keyB", 'Solid.Subtract "component1:solid1", "component1:keyB"'))
    H.append(("define cylinder: component1:keyC", cyl("keyC", "Vacuum", "d_kclr/2", "-t", "0", "k_x", "0")))
    H.append(("boolean subtract shapes: component1:solid3, component1:keyC", 'Solid.Subtract "component1:solid3", "component1:keyC"'))
    return H


def hist_sma():
    """Площадки ножек земли торцевого SMA на верхнем слое нижней платы + переходы D0,6 на землю."""
    H = []
    for nm, s in (("L", "-"), ("R", "")):
        H.append(("define brick: component1:sma_pad%s" % nm,
                  brick("sma_pad" + nm, "Cu_med", *(("-(sma_x+sma_w/2)", "-(sma_x-sma_w/2)") if s else ("sma_x-sma_w/2", "sma_x+sma_w/2")),
                        "-d_Y/2+sma_e", "-d_Y/2+sma_e+sma_l", "h1", "h1+t_")))
        H.append(("define cylinder: component1:sma_via%s" % nm,
                  cyl("sma_via" + nm, "Cu_med", "via_d/2", "0", "h1", "%ssma_x" % s, "-d_Y/2+via_y")))
        H.append(("boolean insert shapes: component1:solid6, component1:sma_via%s" % nm,
                  'Solid.Insert "component1:solid6", "component1:sma_via%s"' % nm))
    return H


def hist_pin32():
    """Проверка штыря D3,2 (пруток) вместо D3,16 модели: добавить цилиндр r=1,6 и объединить со штырём."""
    return [("define cylinder: component1:pin32", cyl("pin32", "Cu_med", "1.6", "-t", "h1+h2+h3+t", "0", "0")),
            ("boolean add shapes: component1:solid4, component1:pin32", 'Solid.Add "component1:solid4", "component1:pin32"')]


MESH_FINE = '''With MeshSettings
     .SetMeshType "Hex"
     .Set "Version", 1%
     .Set "StepsPerWaveNear", "30"
     .Set "StepsPerWaveFar", "30"
     .Set "WavelengthRefinementSameAsNear", "1"
     .Set "StepsPerBoxNear", "30"
     .Set "StepsPerBoxFar", "1"
End With'''


FF_LIST = [round(2.1 + 0.05 * i, 3) for i in range(19)]
FF_MON = "\n".join('With Monitor\n     .Reset\n     .Name "farfield (f=%g)"\n     .Domain "Frequency"\n     .FieldType "Farfield"\n'
                   '     .MonitorValue "%g"\n     .ExportFarfieldSource "False"\n     .UseSubvolume "False"\n     .Create\nEnd With' % (f, f)
                   for f in FF_LIST)


def recipe(tag):
    """-> (новые параметры, пункты истории, переопределения параметров, флаги выгрузки)"""
    newp, H, over = {}, [], {}
    full = dict(ff=True, cuts=True, img=True)
    base = tag.split("__")[0]
    if base != "asis":
        H += [("define farfield monitors: 2.10-3.00 GHz step 0.05", FF_MON)]
    if base == "asisffd":
        base = "asis"
    if base in ("loss", "so", "prod", "prodm"):
        newp.update(P_LOSS)
        H += [("define material: FR4_KB6160 (eps, tand) and copper 5.8e7", MAT_LOSS),
              ("change material: lossy FR4 and copper instead of PEC", CHG_LOSS)]
    if base in ("so", "prod"):
        newp.update(P_MECH)
        H += [("define material: Poliamid_PA6", MAT_NY)] + hist_mech()
    if base == "prodm":
        newp.update(P_MECH)
        H += [("define material: Latun_brass", MAT_BRASS)] + hist_mech("Latun_brass")
    if base in ("prod", "prodm"):
        newp.update(P_SMA)
        H += hist_sma()
    if base == "asisfine":
        H += [("set mesh properties: 30 steps per wavelength (convergence check)", MESH_FINE)]
    # допуски/проверки поверх производственной модели: prod__e42, prod__h2_78, prod__t135, prod__pin32, prod__fine
    for mod in tag.split("__")[1:]:
        full = dict(ff=False, cuts=False, img=False)
        if mod.startswith("e"):
            over["eps"] = over["eps2"] = float(mod[1:]) / 10
        elif mod.startswith("h2_"):
            over["h2"] = float(mod[3:]) / 10
        elif mod.startswith("ta"):
            over["h1"] = float(mod[2:]) / 100
        elif mod.startswith("tb"):
            over["h3"] = float(mod[2:]) / 100
        elif mod.startswith("t"):
            over["h1"] = over["h3"] = float(mod[1:]) / 100
        elif mod == "pin32":
            H += hist_pin32()
        elif mod == "fine":
            H += [("set mesh properties: 30 steps per wavelength (convergence check)", MESH_FINE)]
            full = dict(ff=True, cuts=False, img=False)
    return newp, H, over, full
