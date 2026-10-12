# -*- coding: utf-8 -*-
"""spec для экспорта фазовращателей: корпус 11,8 x 9 мм (шаг решётки 12 x 10), разъём по x = 0."""
import json

MAT = '''With Material
.Reset
.Name "{n}"
.FrqType "all"
.Type "Normal"
.Epsilon "1"
.Mu "1"
.Colour "{c}"
.Create
End With'''


def brick(n, comp, mat, x, y, z):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n'
            '.Zrange "%s", "%s"\n.Create\nEnd With' % ((n, comp, mat) + tuple(x) + tuple(y) + tuple(z)))


def split_x0(L, X=5.9, Y=4.5):
    return "\n".join([
        'With Transform\n.Reset\n.Name "metal:housing"\n.Vector "0", "0", "0"\n.UsePickedPoints "False"\n.InvertPickedPoints "False"\n'
        '.MultipleObjects "True"\n.GroupObjects "False"\n.Repetitions "1"\n.MultipleSelection "False"\n.Destination ""\n.Material ""\n'
        '.Transform "Shape", "Translate"\nEnd With',
        brick("hl", "metal", "PEC", ("-%g" % (X + 1), "0"), ("-%g" % (Y + 1), "%g" % (Y + 1)), ("-1", "%s+1" % L)),
        brick("hr", "metal", "PEC", ("0", "%g" % (X + 1)), ("-%g" % (Y + 1), "%g" % (Y + 1)), ("-1", "%s+1" % L)),
        'Solid.Intersect "metal:housing", "metal:hl"', 'Solid.Intersect "metal:housing_1", "metal:hr"',
        'Solid.Rename "metal:housing", "housing_L"', 'Solid.Rename "metal:housing_1", "housing_R"'])


# ---------------- двухмодовый: феррит z 41,35..76,35; карман под скобы и катушку
L = "2*(Lin+Lh+L1+L2+Lq)+Lf"
z1, z2 = "Lin+Lh+L1+L2+Lq", "Lin+Lh+L1+L2+Lq+Lf"
post_dual = [
    brick("pocket", "metal", "PEC", ("-4.6", "4.6"), ("-2.2", "2.2"), (z1, z2)) + '\nSolid.Subtract "metal:housing", "metal:pocket"\n'
    'With Cylinder\n.Reset\n.Name "lead"\n.Component "metal"\n.Material "PEC"\n.OuterRadius "0.6"\n.InnerRadius "0"\n.Axis "y"\n'
    '.Yrange "0", "5"\n.Xcenter "-3.6"\n.Zcenter "(%s+%s)/2"\n.Segments "0"\n.Create\nEnd With\nSolid.Subtract "metal:housing", "metal:lead"' % (z1, z2),
    split_x0(L),
    MAT.format(n="yoke_fer", c="0.35 0.35 0.4".replace(" ", '", "')) + "\n" + MAT.format(n="coil_cu", c="0.85\", \"0.5\", \"0.2") + "\n" + "\n".join(
        [brick("yoke%s_back" % sd, "yoke", "yoke_fer", xb, ("-1.6", "1.6"), (z1, z2)) for sd, xb in (("L", ("-4.4", "-2.6")), ("R", ("2.6", "4.4")))] +
        [brick("yoke%s_pad%d" % (sd, k), "yoke", "yoke_fer", xp, ("-1.6", "1.6"), zz)
         for sd, xp in (("L", ("-2.6", "-1.6")), ("R", ("1.6", "2.6")))
         for k, zz in ((1, (z1, "(%s)+3" % z1)), (2, ("(%s)-3" % z2, z2)))] +
        ['Solid.Add "yoke:yokeL_back", "yoke:yokeL_pad1"', 'Solid.Add "yoke:yokeL_back", "yoke:yokeL_pad2"',
         'Solid.Add "yoke:yokeR_back", "yoke:yokeR_pad1"', 'Solid.Add "yoke:yokeR_back", "yoke:yokeR_pad2"',
         'Solid.Rename "yoke:yokeL_back", "yokeL"', 'Solid.Rename "yoke:yokeR_back", "yokeR"',
         brick("coil", "coil", "coil_cu", ("-2.5", "2.5"), ("-2.1", "2.1"), ("(%s)+3.5" % z1, "(%s)-3.5" % z2)),
         brick("coilhole", "coil", "coil_cu", ("-1.6", "1.6"), ("-1.6", "1.6"), ("(%s)+3" % z1, "(%s)-3" % z2)),
         'Solid.Subtract "coil:coil", "coil:coilhole"']),
]
spec = {"src": "PS_dual_final.cst", "tag": "ps_dual",
        "housing": {"outer": ["-5.9", "5.9", "-4.5", "4.5", "0", L], "cavity": ["-a/2", "a/2", "-b/2", "b/2", "0", L]},
        "post": post_dual,
        "groups": {"metal": ["PEC"], "ferrite": ["ferz"], "ceramic15": ["ferdiel"], "plate40": ["slotmat"],
                   "step1": ["d1"], "step2": ["d2"], "fill": ["fill"], "yoke": ["yoke_fer"], "coil": ["coil_cu"]},
        "views": [["persp", "Perspective", [], ""], ["cut", "Perspective", [], "y:0.5"], ["top", "Top", [], ""], ["front", "Front", [], ""]]}
json.dump(spec, open("spec/ps_dual.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- двойной тороид: провод управления в пазу вкладыша (в СВЧ-модели нет)
Lt = "2*Lin+2*(L1+L2)+Lf"
spec = {"src": "PS_twin_toroid2.cst", "tag": "ps_toroid",
        "housing": {"outer": ["-5.9", "5.9", "-4.5", "4.5", "0", Lt], "cavity": ["-a/2", "a/2", "-b/2", "b/2", "0", Lt]},
        "post": [split_x0(Lt)],
        "groups": {"metal": ["PEC"], "ferrite": ["fer"], "insert20": ["win"], "step1": ["tr1"], "step2": ["tr2"], "fill": ["fill"]},
        "views": [["persp", "Perspective", [], ""], ["cut", "Perspective", [], "y:0.5"], ["top", "Top", [], ""], ["front", "Front", [], ""]]}
json.dump(spec, open("spec/ps_toroid.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
