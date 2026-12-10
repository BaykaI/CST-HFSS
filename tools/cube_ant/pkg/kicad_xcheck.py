# -*- coding: utf-8 -*-
"""Перекрёстная проверка плат в KiCad 10 (запускается питоном KiCad из gen_pcb.py).

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I kicad_xcheck.py <pcb_geom.json> <папка>

По pcb_geom.json (его пишет gen_pcb.py) строит для каждой платы <ключ>.kicad_pcb: контур на Edge.Cuts, основная медь
зоной F.Cu с вырезами (окна кругами из 720 точек), кольца и островки площадками своей цепи, все отверстия
неметаллизированными площадками (паяемые с медью ⌀ штыря + 0,6 в цепи меди, непаяемые без меди). Координаты модели,
ось y KiCad смотрит вниз, поэтому y пишется со знаком минус (в Gerber KiCad ось y снова вверх, файлы KiCad получаются
в координатах модели). Правила (.kicad_pro, .kicad_dru), заливку зон, DRC и выгрузку Gerber и сверловки делает
kicad-cli в gen_pcb.py.
"""
import json
import math
import sys
from pathlib import Path

import pcbnew
from pcbnew import FromMM, VECTOR2I

NSEG = 720


def P(x, y):
    return VECTOR2I(FromMM(x), FromMM(-y))


def circ_pts(x, y, r, n=NSEG):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def shape_pts(s):
    if s["k"] == "rect":
        return [(s["x1"], s["y1"]), (s["x2"], s["y1"]), (s["x2"], s["y2"]), (s["x1"], s["y2"])]
    if s["k"] == "circ":
        return circ_pts(s["x"], s["y"], s["r"])
    return [tuple(p) for p in s["pts"]]


def san(s):
    return "".join(c if c.isalnum() else "_" for c in s).upper()


def build(bd, out):
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(2)
    nets = {}

    def net(name):
        if name not in nets:
            n = pcbnew.NETINFO_ITEM(board, name)
            board.Add(n)
            nets[name] = n
        return nets[name]
    ol = bd["outline"]
    if ol["k"] == "rect":
        sh = pcbnew.PCB_SHAPE(board)
        sh.SetShape(pcbnew.SHAPE_T_RECT)
        sh.SetStart(P(ol["x1"], ol["y2"]))
        sh.SetEnd(P(ol["x2"], ol["y1"]))
    elif ol["k"] == "circ":
        sh = pcbnew.PCB_SHAPE(board)
        sh.SetShape(pcbnew.SHAPE_T_CIRCLE)
        sh.SetStart(P(ol["x"], ol["y"]))
        sh.SetEnd(P(ol["x"] + ol["r"], ol["y"]))
    else:
        sh = pcbnew.PCB_SHAPE(board)
        sh.SetShape(pcbnew.SHAPE_T_POLY)
        sh.SetPolyPoints([P(x, y) for x, y in ol["pts"]])
    sh.SetLayer(pcbnew.Edge_Cuts)
    sh.SetWidth(FromMM(0.1))
    board.Add(sh)
    pads_done = set()
    holes = bd["holes"]
    # медь: группы. Группа из одного круга, внутри которого паяемое отверстие, становится площадкой отверстия.
    padgroups = {}
    for g in bd["copper"]:
        nm = san(g["name"].split(":")[-1])
        if not g["cut"] and len(g["add"]) == 1 and g["add"][0]["k"] == "circ" and g["add"][0]["ri"] == 0:
            c = g["add"][0]
            hs = [h for h in holes if h["solder"] and math.hypot(h["x"] - c["x"], h["y"] - c["y"]) < 1e-6]
            if len(hs) == 1:
                padgroups[g["name"]] = (c, nm)
                continue
        z = pcbnew.ZONE(board)
        z.SetLayer(pcbnew.F_Cu)
        z.SetNet(net(nm))
        ps = z.Outline()
        for a in g["add"][:1]:
            ps.NewOutline()
            for x, y in shape_pts(a):
                ps.Append(FromMM(x), FromMM(-y), 0, -1)
            for c in g["cut"]:
                hi = ps.NewHole(0)
                for x, y in shape_pts(c):
                    ps.Append(FromMM(x), FromMM(-y), 0, hi)
        if len(g["add"]) > 1:
            raise SystemExit("группа %s из нескольких фигур: перекрёстная проверка KiCad не поддерживает" % g["name"])
        z.SetLocalClearance(FromMM(0.15))
        z.SetMinThickness(FromMM(0.15))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetAssignedPriority(0)
        z.SetZoneName(nm)
        try:
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
        except Exception:
            pass
        board.Add(z)
    # отверстия
    for k, h in enumerate(holes):
        fp = pcbnew.FOOTPRINT(board)
        fp.SetReference("H%d" % (k + 1))
        fp.SetValue(h["role"])
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetPosition(P(h["x"], h["y"]))
        board.Add(fp)
        pd = pcbnew.PAD(fp)
        pd.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
        pd.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        pd.SetDrillSize(VECTOR2I(FromMM(h["d"]), FromMM(h["d"])))
        ls = pcbnew.LSET()
        if h["solder"]:
            if h["group"] in padgroups:
                c, nm = padgroups[h["group"]]
                dpad = 2 * c["r"]
            else:
                nm = san(h["group"].split(":")[-1])
                dpad = h["pin_d"] + 0.6
            pd.SetSize(VECTOR2I(FromMM(dpad), FromMM(dpad)))
            ls.AddLayer(pcbnew.F_Cu)
            pd.SetLayerSet(ls)
            pd.SetPosition(P(h["x"], h["y"]))
            fp.Add(pd)
            pd.SetNet(net(nm))
        else:
            pd.SetSize(VECTOR2I(FromMM(h["d"]), FromMM(h["d"])))
            pd.SetLayerSet(ls)
            pd.SetPosition(P(h["x"], h["y"]))
            fp.Add(pd)
        pd.SetNumber("1")
        pads_done.add(k)
    pcbnew.SaveBoard(str(out), board)
    return len(nets), len(holes)


if __name__ == "__main__":
    gj = json.load(open(sys.argv[1], encoding="utf-8"))
    od = Path(sys.argv[2])
    od.mkdir(parents=True, exist_ok=True)
    for bd in gj["boards"]:
        out = od / ("%s.kicad_pcb" % bd["key"])
        n, h = build(bd, out)
        print("%s: %d цепей, %d отверстий -> %s" % (bd["key"], n, h, out.name), flush=True)
