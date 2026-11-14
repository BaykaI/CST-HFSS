"""Build wbmp-board.kicad_pcb: footprints from the netlist, placement, outline.

Run with KiCad's python:  "C:/Program Files/KiCad/10.0/bin/python.exe" gen/layout.py
(from the hw folder). Routing is done by gen/route.py afterwards.
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sexp import find, parse, unq  # noqa: E402
import rules  # noqa: E402

FPDIR = 'C:/Program Files/KiCad/10.0/share/kicad/footprints/'
HW = os.path.dirname(HERE)
NET = os.path.join(HW, 'wbmp-board.net')
OUT = os.path.join(HW, 'wbmp-board.kicad_pcb')

# Board outline (mm, KiCad page coordinates).
X0, Y0, W, H = 100.0, 100.0, 34.0, 62.0

# ref: (x, y, rotation_deg)   rotation is KiCad's (counter-clockwise on screen)
PLACE = {
    # ESP32-S3-WROOM-1: antenna flush with the top edge.
    'U1': (117.0, 112.75, 0),
    # Left strip beside the module: 3V3 decoupling, EN RC, RESET.
    'C4': (104.0, 107.4, 0), 'R4': (104.0, 109.5, 0), 'C5': (104.0, 111.6, 0),
    'SW1': (103.2, 116.4, 90), 'C3': (104.0, 121.8, 0),
    # Right strip: status LED, BOOT button.
    'C6': (130.6, 107.4, 0), 'D1': (130.6, 110.4, 0), 'R5': (130.6, 113.6, 0),
    'SW2': (130.8, 119.2, 90),
    # USB-C on the left edge, ESD, regulator, power ORing.
    'J1': (104.3, 136.0, 270),
    'R1': (110.6, 143.4, 90), 'R2': (112.6, 143.4, 90),
    'U2': (112.2, 128.6, 0),
    'C1': (117.2, 128.9, 0), 'U3': (115.4, 134.2, 0), 'C2': (115.4, 137.8, 0), 'R3': (115.4, 140.1, 0),
    'U4': (120.4, 131.2, 0), 'U5': (120.4, 135.6, 0),
    # Target power: switch, shunt, INA219, pull-ups.
    'C7': (126.0, 128.8, 0), 'U6': (130.4, 131.2, 0), 'R6': (126.0, 133.6, 0), 'R7': (126.0, 135.6, 0),
    'C8': (130.4, 135.0, 0), 'R8': (130.4, 138.2, 0),
    'U7': (126.4, 141.6, 0), 'C9': (130.8, 142.2, 0), 'R9': (121.4, 140.0, 0), 'R10': (121.4, 142.0, 0),
    # Series resistors right above their header pins.
    'R17': (105.57, 152.6, 90), 'R16': (108.11, 152.6, 90), 'R15': (110.65, 152.6, 90), 'R14': (113.19, 152.6, 90),
    'R13': (115.73, 152.6, 90), 'R12': (118.27, 152.6, 90), 'R11': (120.81, 152.6, 90), 'R18': (125.89, 152.6, 90),
    # Target header along the bottom edge, pin 1 (GND) on the right.
    'J2': (128.43, 158.5, 270),
}


def load_netlist():
    n = parse(open(NET, encoding='utf-8').read())
    comps = {}
    for c in find(find(n, 'components')[0], 'comp'):
        ref = unq(find(c, 'ref')[0][1])
        comps[ref] = dict(value=unq(find(c, 'value')[0][1]), fp=unq(find(c, 'footprint')[0][1]))
    nets = {}
    for net in find(find(n, 'nets')[0], 'net'):
        name = unq(find(net, 'name')[0][1]).lstrip('/')
        for node in find(net, 'node'):
            nets.setdefault(unq(find(node, 'ref')[0][1]), {})[unq(find(node, 'pin')[0][1])] = name
    return comps, nets


def mm(v):
    return pcbnew.FromMM(v)


def build():
    comps, pin_nets = load_netlist()
    board = pcbnew.BOARD()
    ds = board.GetDesignSettings()
    board.SetCopperLayerCount(2)
    ds.SetBoardThickness(mm(1.6))

    netinfo = {}
    for ref, pins_ in pin_nets.items():
        for net in pins_.values():
            if net not in netinfo and not net.startswith('unconnected'):
                ni = pcbnew.NETINFO_ITEM(board, net)
                board.Add(ni)
                netinfo[net] = ni

    for ref, c in sorted(comps.items()):
        if ref not in PLACE:
            raise SystemExit('no placement for ' + ref)
        lib, name = c['fp'].split(':')
        fp = pcbnew.FootprintLoad(FPDIR + lib + '.pretty', name)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(c['value'])
        x, y, rot = PLACE[ref]
        fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        fp.SetOrientationDegrees(rot)
        board.Add(fp)
        if ref == 'U1':
            # The module footprint's 0.2 mm thermal vias need an extra-cost
            # drill; replace them with 0.3 mm vias in the exposed pad.
            for pad in list(fp.Pads()):
                if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and pad.GetDrillSizeX() < mm(0.3):
                    fp.Remove(pad)
        if ref == 'U7':
            # SOT-23-8 at 0.65 mm pitch: the footprint's own 0.2 mm clearance
            # cannot be met between its pads; use the board rules (0.15 mm).
            fp.SetLocalClearance(None)
            for pad in fp.Pads():
                pad.SetLocalClearance(None)
        for pad in fp.Pads():
            net = pin_nets.get(ref, {}).get(pad.GetNumber())
            if net and net in netinfo:
                pad.SetNet(netinfo[net])

    # Silkscreen: front reference designators off (they collide on a board
    # this dense; F.Fab keeps them for assembly drawings); module outline
    # segments beyond the board edge removed; a useful legend on the back.
    for fp in board.GetFootprints():
        fp.Reference().SetVisible(False)
        for g in list(fp.GraphicalItems()):
            if g.GetLayer() == pcbnew.F_SilkS and g.GetBoundingBox().GetY() < mm(Y0 + 0.2):
                fp.Remove(g)

    def back_text(txt, x, y, size=0.8, angle=0):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(txt)
        t.SetLayer(pcbnew.B_SilkS)
        t.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        t.SetTextThickness(mm(size * 0.15))
        t.SetMirrored(True)
        t.SetTextAngleDegrees(angle)
        board.Add(t)

    jx, jy, _ = PLACE['J2']
    for k, name in enumerate(['GND', 'VTREF', 'TPWR', 'SWCLK', 'SWDIO', 'NRST', 'SWO', 'TXD', 'RXD', 'BOOT0']):
        back_text(name, jx - 2.54 * k, jy - 3.4, 0.8, 90)
    back_text('RESET', PLACE['SW1'][0], PLACE['SW1'][1] + 3.6, 0.8)
    back_text('BOOT', PLACE['SW2'][0], PLACE['SW2'][1] + 3.6, 0.8)
    back_text('wbmp rev A', X0 + W / 2, Y0 + 9.0, 1.2)
    back_text('USB', PLACE['J1'][0], PLACE['J1'][1] - 5.6, 0.8)

    # GND vias in the module's exposed pad (centre at module + (-1.5, 2.46)).
    ux, uy, _ = PLACE['U1']
    for dx, dy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0), (0.0, 0.0)):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(mm(ux - 1.5 + dx), mm(uy + 2.46 + dy)))
        v.SetWidth(mm(0.6))
        v.SetDrill(mm(0.3))
        v.SetNet(netinfo['GND'])
        board.Add(v)

    # Outline
    pts = [(X0, Y0), (X0 + W, Y0), (X0 + W, Y0 + H), (X0, Y0 + H)]
    for i in range(4):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        a, b = pts[i], pts[(i + 1) % 4]
        s.SetStart(pcbnew.VECTOR2I(mm(a[0]), mm(a[1])))
        s.SetEnd(pcbnew.VECTOR2I(mm(b[0]), mm(b[1])))
        board.Add(s)

    board.Save(OUT)
    rules.apply(OUT.replace('.kicad_pcb', '.kicad_pro'))
    return board


if __name__ == '__main__':
    b = build()
    # Report pads of the connectors to check orientations.
    for fp in b.GetFootprints():
        if fp.GetReference() in ('J1', 'J2'):
            for p in sorted(fp.Pads(), key=lambda p: p.GetNumber()):
                pos = p.GetPosition()
                print(fp.GetReference(), p.GetNumber(), round(pcbnew.ToMM(pos.x), 2), round(pcbnew.ToMM(pos.y), 2))
    print('saved', OUT)
