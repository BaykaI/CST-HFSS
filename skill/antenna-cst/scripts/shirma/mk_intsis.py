import numpy as np
from PIL import Image
im = Image.open('intsis_src.png').convert('RGBA')
bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
a = np.asarray(bg.convert('RGB')).astype(float)
yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
a[np.hypot(xx - a.shape[1] / 2, yy - a.shape[0] / 2) > 0.476 * a.shape[1]] = 255
L = a.mean(-1)
dark = a[L < L.min() + 12].mean(0)
print('navy', dark)
alpha = np.clip((250 - L) / (250 - L.min()), 0, 1)
box = (57, 271, 968, 728)
for name, col in (('intsis_navy.png', dark), ('intsis_white.png', (255, 255, 255))):
    o = np.zeros(a.shape[:2] + (4,), np.uint8)
    o[..., :3] = np.array(col).round().astype(np.uint8)
    o[..., 3] = (alpha * 255).round().astype(np.uint8)
    Image.fromarray(o, 'RGBA').crop(box).save(name, optimize=True)
