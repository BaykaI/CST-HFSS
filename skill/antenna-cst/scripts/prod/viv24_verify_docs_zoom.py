import fitz
from pathlib import Path
out = Path(r"C:\WORK\prod\viv24\verify_docs")
d = fitz.open(r"C:\WORK\prod\viv24\pkg\Vivaldi_2.4GHz_91x171\03_Чертежи\Чертежи_Vivaldi_2.4GHz_91x171.pdf")
import sys
pg, x0,y0,x1,y1, name, dpi = int(sys.argv[1]), *map(float, sys.argv[2:6]), sys.argv[6], int(sys.argv[7])
p = d[pg-1]
clip = fitz.Rect(x0,y0,x1,y1)
pix = p.get_pixmap(dpi=dpi, clip=clip)
pix.save(str(out / name))
