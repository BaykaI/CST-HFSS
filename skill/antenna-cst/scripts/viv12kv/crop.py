# Вырезка фрагментов страниц высокого разрешения (координаты в пикселях исходника)
import sys
from PIL import Image
src, x0, y0, x1, y1, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
im = Image.open(src)
print("размер страницы", im.size)
im.crop((x0, y0, x1, y1)).save(out)
print("сохранено", out)
