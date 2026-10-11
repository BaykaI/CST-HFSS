import ezdxf, glob, collections
for f in sorted(glob.glob('*.dxf')):
    d=ezdxf.readfile(f); msp=d.modelspace()
    c=collections.Counter((e.dxf.layer,e.dxftype()) for e in msp)
    print(f, d.dxfversion, d.header.get('$INSUNITS'), [l.dxf.name for l in d.layers])
    for k,v in sorted(c.items()): print('   ',k,v)
    for e in msp:
        if e.dxftype() in ('TEXT','MTEXT'): print('    T:', e.dxf.layer, (e.dxf.text if e.dxftype()=='TEXT' else e.text)[:80])
    xs=[];ys=[]
    for e in msp.query('CIRCLE'): xs.append((round(e.dxf.center.x,3),round(e.dxf.center.y,3),round(2*e.dxf.radius,3),e.dxf.layer))
    print('   circles', xs[:20])
