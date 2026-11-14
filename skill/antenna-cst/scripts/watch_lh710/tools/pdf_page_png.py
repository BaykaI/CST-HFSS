"""Отрисовать страницы PDF в PNG.
Использование: python -I pdf_page_png.py <файл.pdf> <папка> <dpi> стр1 стр2 ...
Можно задать вырез: стр:x0,y0,x1,y1 в долях страницы (0..1)."""
import os
import sys
import fitz

path, outdir, dpi = sys.argv[1], sys.argv[2], int(sys.argv[3])
os.makedirs(outdir, exist_ok=True)
doc = fitz.open(path)
for spec in sys.argv[4:]:
    clip = None
    if ":" in spec:
        num, box = spec.split(":")
        x0, y0, x1, y1 = [float(v) for v in box.split(",")]
    else:
        num = spec
    page = doc[int(num) - 1]
    r = page.rect
    if ":" in spec:
        clip = fitz.Rect(r.x0 + x0 * r.width, r.y0 + y0 * r.height, r.x0 + x1 * r.width, r.y0 + y1 * r.height)
    pix = page.get_pixmap(dpi=dpi, clip=clip)
    out = os.path.join(outdir, "p%s.png" % num)
    pix.save(out)
    print(out, pix.width, pix.height)
