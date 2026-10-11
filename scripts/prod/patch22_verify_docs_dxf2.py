import ezdxf
for f in [r'GSM_B8B3_dipol_128x60/03_Чертежи/GSM_B8B3_dipol_128x60.dxf', r'package_air/03_Чертежи/A_GND.dxf']:
    d=ezdxf.readfile(f)
    print(f,[l.dxf.name for l in d.layers])
    for e in d.modelspace().query('TEXT MTEXT'): print('  ',e.dxf.layer, (e.dxf.text if e.dxftype()=='TEXT' else e.text)[:100])
