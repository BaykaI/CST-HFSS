# ================================================================ ПОЛИГОНЫ ЗЕМЛИ (оба слоя, две области)
def zone(points, netname, layer, prio=0):
    z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(net(netname)); z.Outline().NewOutline()
    for (x, y) in points:
        z.Outline().Append(mm(x), mm(y))
    z.SetLocalClearance(mm(0.3)); z.SetMinThickness(mm(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.3)); z.SetThermalReliefSpokeWidth(mm(0.4)); z.SetZoneName(netname + ("_F" if layer == F else "_B"))
    z.SetAssignedPriority(prio)
    try:
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    except Exception:
        pass
    board.Add(z)
S1 = [(0.5, 0.5), (XB - 2.5, 0.5), (XB - 2.5, H - 0.5), (0.5, H - 0.5)]
S2 = [(XB + 1.9, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (XB + 1.9, H - 0.5)]
for L in (F, B):
    zone(S1, "GND", L); zone(S2, "GND_ISO", L)
for fp in board.GetFootprints():
    fp.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_THERMAL)
PS.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_NONE)

# ================================================================ ШЕЛКОГРАФИЯ
text("BOAT GUARD v4", 9.0, 36.0, size=1.1); text("PM-Alarmer 2026-10", 9.0, 38.0, size=0.7, thick=0.12)
for i, nm in enumerate(["GND", "CLK", "DIO", "3V3", "RST"]):
    text(nm, J3P[i + 1][0], HY + 1.9, size=0.5, thick=0.1)
text("BAT+", 29.0, 5.6, size=0.5, thick=0.1); text("1S", 33.4, 4.0, size=0.5, thick=0.1)
text("RESET", 10.5, 31.4, size=0.7, thick=0.12)
text("RX", 13.0, 25.6, size=0.5, thick=0.1); text("TX", 17.4, 27.4, size=0.5, thick=0.1); text("GND", 12.7, 29.2, size=0.5, thick=0.1)
text("ШЛЕЙФ", 60.2, 44.2, size=0.8, thick=0.12); text("1", 59.0, 33.1, size=0.6, thick=0.1); text("GND", 62.3, 33.1, size=0.5, thick=0.1)
text("ИЗОЛЯЦИЯ", XB, 44.8, size=0.7, thick=0.12)
for ya, yb in [(1.0, 3.6), (27.0, 31.0)]:
    line(XB, ya, XB, yb, width=0.25)
text("LIS3DH", 50.0, 21.8, size=0.7, thick=0.12)
text("ANT", 5.0, 30.0, size=0.6, thick=0.1)
text("v4", 66.0, 8.0, layer=pcbnew.B_Cu, size=1.5, thick=0.3, mirror=True)

n_miter = miter_corners()
open(os.path.join(HERE, "miter_log.txt"), "w").write("miter corners: %d\n" % n_miter)
board.SetFileName(OUT)
pcbnew.SaveBoard(OUT, board)
print("saved", OUT)
