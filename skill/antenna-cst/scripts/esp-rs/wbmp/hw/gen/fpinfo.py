"""Print footprint sizes (courtyard) for placement planning. Run with KiCad's python."""
import pcbnew

FP = 'C:/Program Files/KiCad/10.0/share/kicad/footprints/'
names = [
    'RF_Module:ESP32-S3-WROOM-1', 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12',
    'Connector_PinHeader_2.54mm:PinHeader_1x10_P2.54mm_Vertical', 'Package_TO_SOT_SMD:SOT-23-5',
    'Package_TO_SOT_SMD:SOT-23-6', 'Package_TO_SOT_SMD:SOT-23-8', 'Package_TO_SOT_SMD:SOT-363_SC-70-6',
    'LED_SMD:LED_WS2812B-2020_PLCC4_2.0x2.0mm', 'Button_Switch_SMD:SW_SPST_PTS810',
    'Resistor_SMD:R_0603_1608Metric', 'Resistor_SMD:R_1206_3216Metric', 'Capacitor_SMD:C_0805_2012Metric',
]
for n in names:
    lib, name = n.split(':')
    fp = pcbnew.FootprintLoad(FP + lib + '.pretty', name)
    if fp is None:
        print('MISSING', n)
        continue
    bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox(False)
    mm = pcbnew.ToMM
    pads = fp.Pads()
    print('%-60s court %.2f x %.2f  (x %.2f..%.2f, y %.2f..%.2f)  pads %d' % (
        n, mm(bb.GetWidth()), mm(bb.GetHeight()), mm(bb.GetX()), mm(bb.GetRight()), mm(bb.GetY()), mm(bb.GetBottom()), len(pads)))
    if 'WROOM' in n or 'USB_C' in n:
        for p in pads:
            pos = p.GetPosition()
            print('    pad %-4s at (%.2f, %.2f) size %.2f x %.2f %s' % (p.GetNumber(), mm(pos.x), mm(pos.y), mm(p.GetSizeX()), mm(p.GetSizeY()),
                  'TH' if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else ('NPTH' if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH else 'SMD')))
    if 'WROOM' in n:
        for z in fp.Zones():
            b = z.GetBoundingBox()
            print('    zone keepout=%s  x %.2f..%.2f y %.2f..%.2f' % (z.GetIsRuleArea(), mm(b.GetX()), mm(b.GetRight()), mm(b.GetY()), mm(b.GetBottom())))
