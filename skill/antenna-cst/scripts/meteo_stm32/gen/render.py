# -*- coding: utf-8 -*-
"""PNG платы для просмотра: kicad-cli -> SVG -> pymupdf. render.py плата.kicad_pcb выход.png [слои] [x1 y1 x2 y2]"""
import subprocess, sys, os, pymupdf
pcb, out = sys.argv[1], sys.argv[2]
layers = sys.argv[3] if len(sys.argv) > 3 else 'F.Cu,F.SilkS,F.CrtYd,Edge.Cuts,F.Fab'
svg = out[:-4] + '.svg'
subprocess.run([r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe", 'pcb', 'export', 'svg', '--layers', layers,
                '--mode-single', '--fit-page-to-board', '--exclude-drawing-sheet', '-o', svg, pcb], check=True, capture_output=True)
d = pymupdf.open(svg)
pg = d[0]
clip = None
if len(sys.argv) > 7:
    x1, y1, x2, y2 = map(float, sys.argv[4:8])
    r = pg.rect
    k = r.width / float(os.environ.get('BW', '120'))
    clip = pymupdf.Rect(x1 * k, y1 * k, x2 * k, y2 * k)
zoom = float(os.environ.get('ZOOM', '4'))
pg.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip).save(out)
print('ok', out)
