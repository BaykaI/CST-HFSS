# -*- coding: utf-8 -*-
"""Производственные дополнения к исходной модели (пункты истории CST, всё параметрически):
  - площадки металлизированных отверстий штыря (низ платы А в антиплощадке, низ платы Б);
  - стойки между платами (4 шт. по углам): винт М2,5 + втулка D5 x h2 + головка + гайка; нейлон или металл;
    отверстия в обеих платах, вырез меди земли вокруг отверстий;
  - площадки земли под ножки торцевого SMA на верхнем слое платы А + переходные отверстия на землю.
Новые параметры (StoreParameter до добавления пунктов истории): см. EXTRA_PARAMS."""

EXTRA_PARAMS = dict(
    tdFR4=0.02,        # tg потерь FR4 KB-6160 на 5,5 ГГц
    sigCu=5.8e7,       # проводимость меди, См/м
    so_x=14.0,         # центры стоек: (+-so_x; +-so_x) от центра платы
    so_d=2.7,          # отверстие под винт М2,5 в платах (= модель тела винта)
    so_sl=5.0,         # наружный диаметр втулки-стойки (НЕ so_D: имена параметров CST без учёта регистра, so_D затирал so_d)
    so_cl=0.3,         # вырез меди земли вокруг отверстия стойки (на сторону)
    so_hd=4.5,         # головка винта D
    so_hh=1.7,         # высота головки
    so_nd=5.0,         # гайка (шестигранник 5 под ключ ~ цилиндр D5)
    so_nh=2.0,         # высота гайки
    eps_so=3.2,        # полиамид (нейлон)
    td_so=0.02,
    sma_g=1.5,         # зазор площадки земли SMA до края линии (выбор: 1,0 -> КСВН 1,32; 1,5 -> 1,26; 2,0 -> 1,26)
    sma_w=3.0,         # ширина площадки земли SMA (по x)
    sma_l=3.0,         # длина площадки (по y от торца)
    sma_e=1.5,         # начало площадок SMA от торца (ближе - площадки попадают в 3 ячейки порта, CST: "Port mode solver setup failed")
    sma_v=0.6,         # переходные отверстия площадок D
)


def _cyl(name, comp, mat, r, z1, z2, xc, yc):
    return ('With Cylinder\n  .Reset\n  .Name "%s"\n  .Component "%s"\n  .Material "%s"\n  .OuterRadius "%s"\n  .InnerRadius "0.0"\n'
            '  .Axis "z"\n  .Zrange "%s", "%s"\n  .Xcenter "%s"\n  .Ycenter "%s"\n  .Segments "0"\n  .Create\nEnd With'
            % (name, comp, mat, r, z1, z2, xc, yc))


def _brick(name, comp, mat, x1, x2, y1, y2, z1, z2):
    return ('With Brick\n  .Reset\n  .Name "%s"\n  .Component "%s"\n  .Material "%s"\n  .Xrange "%s", "%s"\n  .Yrange "%s", "%s"\n'
            '  .Zrange "%s", "%s"\n  .Create\nEnd With' % (name, comp, mat, x1, x2, y1, y2, z1, z2))


def pads_history(metal="Cu_lossy"):
    """Площадки металлизированных отверстий под штырь: низ платы А (внутри антиплощадки d4) и низ платы Б."""
    return [("define cylinder: component1:padA_bot",
             _cyl("padA_bot", "component1", metal, "d_T/2", "-t", "0", "0", "0")),
            ("define cylinder: component1:padB_bot",
             _cyl("padB_bot", "component1", metal, "d_T/2", "h1+h2-t", "h1+h2", "0", "0"))]


NYLON = ('With Material\n  .Reset\n  .Name "Nylon_PA6"\n  .Folder ""\n  .FrqType "all"\n  .Type "Normal"\n  .SetMaterialUnit "GHz", "mm"\n'
         '  .Epsilon "eps_so"\n  .Mu "1.0"\n  .TanD "td_so"\n  .TanDFreq "5.5"\n  .TanDGiven "True"\n  .TanDModel "ConstTanD"\n'
         '  .Colour "0.95", "0.95", "0.85"\n  .Wireframe "False"\n  .Transparency "0"\n  .Create\nEnd With')


def standoffs_history(kind="nylon", metal="Cu_lossy"):
    """4 стойки по углам. kind: nylon (винт, втулка, гайка - полиамид) или metal (латунь/сталь ~ металл)."""
    mat = "Nylon_PA6" if kind == "nylon" else metal
    out = []
    if kind == "nylon":
        out.append(("define material: Nylon_PA6", NYLON))
    out.append(("new component: standoffs", 'Component.New "standoffs"'))
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)), start=1):
        xc, yc = ("so_x" if sx > 0 else "-so_x"), ("so_x" if sy > 0 else "-so_x")
        code = "\n".join([
            _cyl("shankA%d" % i, "standoffs", mat, "so_d/2", "-t", "h1", xc, yc),
            _cyl("sleeve%d" % i, "standoffs", mat, "so_sl/2", "h1", "h1+h2", xc, yc),
            _cyl("shankB%d" % i, "standoffs", mat, "so_d/2", "h1+h2", "h1+h2+h3", xc, yc),
            _cyl("head%d" % i, "standoffs", mat, "so_hd/2", "h1+h2+h3", "h1+h2+h3+so_hh", xc, yc),
            _cyl("nut%d" % i, "standoffs", mat, "so_nd/2", "-t-so_nh", "-t", xc, yc),
            _cyl("clr%d" % i, "component1", "Vacuum", "so_d/2+so_cl", "-t", "0", xc, yc),
            'Solid.Subtract "component1:solid3", "component1:clr%d"' % i,
            'Solid.Insert "component1:solid6", "standoffs:shankA%d"' % i,
            'Solid.Insert "component1:solid1", "standoffs:shankB%d"' % i,
        ])
        out.append(("define standoff %d (%s)" % (i, kind), code))
    return out


def smapads_history(metal="Cu_lossy"):
    """Площадки земли под верхние ножки торцевого SMA (плата А, верх) + по 2 перехода D sma_v на землю."""
    y1, y2 = "-d_Y/2+sma_e", "-d_Y/2+sma_e+sma_l"
    g0, g1 = "w0/2+sma_g", "w0/2+sma_g+sma_w"
    code = [_brick("smapadR", "component1", metal, g0, g1, y1, y2, "h1", "h1+t_"),
            _brick("smapadL", "component1", metal, "-(%s)" % g1, "-(%s)" % g0, y1, y2, "h1", "h1+t_")]
    k = 0
    for sx in (1, -1):
        for yy in ("-d_Y/2+sma_e+0.8", "-d_Y/2+sma_e+sma_l-0.8"):
            k += 1
            xc = "%s(w0/2+sma_g+sma_w/2)" % ("" if sx > 0 else "-")
            code.append(_cyl("smavia%d" % k, "component1", metal, "sma_v/2", "-t", "h1", xc, yy))
    return [("define SMA ground pads and vias", "\n".join(code))]


def port_history(xh, zt):
    """Переопределить волноводный порт на торце: x = -xh..xh, z = 0..zt (выражения CST)."""
    return [("redefine port 1 (size check)",
             'Port.Delete "1"\nWith Port\n  .Reset\n  .PortNumber "1"\n  .Label ""\n  .Folder ""\n  .NumberOfModes "1"\n'
             '  .AdjustPolarization "False"\n  .PolarizationAngle "0.0"\n  .ReferencePlaneDistance "0"\n  .TextSize "50"\n'
             '  .TextMaxLimit "0"\n  .Coordinates "Free"\n  .Orientation "ymin"\n  .PortOnBound "False"\n  .ClipPickedPortToBound "False"\n'
             '  .Xrange "-(%s)", "%s"\n  .Yrange "-d_Y/2", "-d_Y/2"\n  .Zrange "0", "%s"\n  .XrangeAdd "0.0", "0.0"\n'
             '  .YrangeAdd "0.0", "0.0"\n  .ZrangeAdd "0.0", "0.0"\n  .SingleEnded "False"\n  .WaveguideMonitor "False"\n  .Create\nEnd With'
             % (xh, xh, zt))]


def fine_mesh_history(spw=20, spb=30):
    return [("set mesh properties (fine check)",
             'With MeshSettings\n  .SetMeshType "Hex"\n  .Set "StepsPerWaveNear", "%d"\n  .Set "StepsPerWaveFar", "%d"\n'
             '  .Set "StepsPerBoxNear", "%d"\n  .Set "StepsPerBoxFar", "1"\nEnd With' % (spw, spw, spb))]
