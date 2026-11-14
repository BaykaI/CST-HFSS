import pcbnew, sys, os
sys.stdout.reconfigure(encoding='utf-8')
LIB=r"C:\Program Files\KiCad\10.0\share\kicad\footprints"
for f in sys.argv[1:]:
    lib,name=f.split(':')
    fp=pcbnew.FootprintLoad(os.path.join(LIB,lib+'.pretty'),name)
    if fp is None: print('NONE',f); continue
    bb=fp.GetBoundingBox(False)
    cy=fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else bb
    print(f, 'crtyd %.2f..%.2f x %.2f..%.2f'%(cy.GetLeft()/1e6,cy.GetRight()/1e6,cy.GetTop()/1e6,cy.GetBottom()/1e6))
    print('   ',' '.join('%s(%.2f,%.2f %.2fx%.2f%s)'%(p.GetNumber(),p.GetPosition().x/1e6,p.GetPosition().y/1e6,p.GetSize().x/1e6,p.GetSize().y/1e6,'T' if p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH else '') for p in fp.Pads()))
