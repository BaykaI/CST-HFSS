import numpy as np, base64, io
from PIL import Image
im = Image.open('intsis_src.png').convert('RGBA')
bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
a = np.asarray(bg.convert('L')).astype(float)
ys, xs = np.where(a < 235)
# отбросить тонкую окружность по краю: берём только центральную область
m = (np.hypot(xs - im.size[0] / 2, ys - im.size[1] / 2) < 0.485 * im.size[0])
xs, ys = xs[m], ys[m]
box = (int(xs.min()) - 6, int(ys.min()) - 6, int(xs.max()) + 7, int(ys.max()) + 7)
print(im.size, box)
cr = bg.convert('RGB').crop(box); cr.save('intsis.png', optimize=True)
print(cr.size)
p = open('lib.py', encoding='utf-8').read()
a0 = p.index("    bx = x1 + pw * 0.56"); b0 = p.index("def axes(")
new = '''    # логотип спонсора (растр 1000 px, на шильдике около 270 dpi)
    import base64
    from PIL import Image as _I
    lf = os.path.join(HERE, 'intsis.png')
    iw, ih = _I.open(lf).size
    lh = h - 14
    lw_ = lh * iw / ih
    lx = x1 + pw - 12 - lw_
    b64 = base64.b64encode(open(lf, 'rb').read()).decode()
    d.add('<image x="%.2f" y="%.2f" width="%.2f" height="%.2f" preserveAspectRatio="xMidYMid meet" '
          'href="data:image/png;base64,%s"/>' % (lx, y + 7, lw_, lh, b64))
    if x1 + 16 + tw('ООО «Интсис»', 26, 'b') > lx - 6:
        print('ВНИМАНИЕ: текст спонсора задевает логотип')


'''
p = p[:a0] + new + p[b0:]
open('lib.py', 'w', encoding='utf-8').write(p)
