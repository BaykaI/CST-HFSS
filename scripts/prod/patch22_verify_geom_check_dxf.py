# -*- coding: utf-8 -*-
import ezdxf, os, collections
D = r"C:\Users\Константин\Desktop\Антенны в продакшн\Patch_Uslot_2.2-2.9GHz_KB6160\03_Чертежи"
for f in sorted(os.listdir(D)):
    if not f.endswith('.dxf'): continue
    doc = ezdxf.readfile(os.path.join(D, f)); msp = doc.modelspace()
    print('#####', f, 'units', doc.header.get('$INSUNITS'), 'layers', [l.dxf.name for l in doc.layers])
    by = collections.defaultdict(list)
    for e in msp: by[(e.dxf.layer, e.dxftype())].append(e)
    for (L, t), es in sorted(by.items()):
        print(' ', L, t, len(es))
        for e in es[:40]:
            if t == 'CIRCLE': print('     C c=(%.4f,%.4f) D=%.4f' % (e.dxf.center.x, e.dxf.center.y, 2 * e.dxf.radius))
            elif t == 'LWPOLYLINE':
                pts = list(e.get_points('xy')); xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                print('     PL n=%d closed=%s x[%.4f..%.4f] y[%.4f..%.4f]' % (len(pts), e.closed, min(xs), max(xs), min(ys), max(ys)))
            elif t == 'LINE': print('     L (%.3f,%.3f)-(%.3f,%.3f)' % (e.dxf.start.x, e.dxf.start.y, e.dxf.end.x, e.dxf.end.y))
            elif t in ('TEXT', 'MTEXT'): print('     T', (e.dxf.text if t == 'TEXT' else e.text)[:60])
            elif t == 'HATCH': print('     H paths', len(e.paths))
            else: print('    ', t)
