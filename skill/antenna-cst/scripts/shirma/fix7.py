import numpy as np
from PIL import Image
im = Image.open('intsis_src.png').convert('RGBA')
bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
a = np.asarray(bg.convert('RGB')).copy()
yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
a[np.hypot(xx - a.shape[1] / 2, yy - a.shape[0] / 2) > 0.476 * a.shape[1]] = 255   # убрать тонкую окружность по краю
Image.fromarray(a).crop((57, 271, 968, 728)).save('intsis.png', optimize=True)
