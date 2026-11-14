# -*- coding: utf-8 -*-
"""Движок вёрстки плакатов: весь текст в кривых, единицы мм, проверка наездов."""
import json, math, os, subprocess
import matplotlib as mpl
mpl.rcParams['mathtext.fontset'] = 'stix'
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path

HERE = os.path.dirname(os.path.abspath(__file__))
FD = r'C:\Windows\Fonts'
FONTS = dict(r='segoeui.ttf', b='segoeuib.ttf', sb='seguisb.ttf', l='segoeuil.ttf',
             sl='segoeuisl.ttf', i='segoeuii.ttf', bl='seguibl.ttf', bi='segoeuiz.ttf')
_fp = {k: FontProperties(fname=os.path.join(FD, v)) for k, v in FONTS.items()}
_cache = {}
BASE = 100.0

# палитра
NAVY = '#0B1F4B'; DEEP = '#0D2E6E'; BLUE = '#1565C0'; BRIGHT = '#1E88E5'; CYAN = '#29B6F6'
ICE = '#E3F2FD'; PALE = '#F3F8FE'; INK = '#0F1E33'; GREY = '#4A5B70'; LINE = '#B5D2F0'
AMBER = '#FFA000'; RED = '#E53935'; GREEN = '#2E9E5B'; WHITE = '#FFFFFF'
LOGO_NAVY = '#1A223E'; LOGO_BLUE = '#3781C3'; LOGO_GREY = '#4D5665'


def _tp(t, font):
    key = (t, font)
    if key not in _cache:
        p = TextPath((0, 0), t, size=BASE, prop=_fp[font])
        if len(p.vertices):
            e = p.get_extents()
            ext = (e.x0, e.y0, e.x1, e.y1)
        else:
            ext = (0, 0, 0, 0)
        _cache[key] = (p, ext)
    return _cache[key]


def tw(t, size, font='r'):
    """Ширина строки с учётом пробелов по краям."""
    if '$' in t:
        e = _tp(t, font)[1]
        return (e[2]) * size / BASE
    a = _tp('|' + t + '|', font)[1]
    b = _tp('||', font)[1]
    return ((a[2] - a[0]) - (b[2] - b[0])) * size / BASE


def path_d(p, ox, oy, sc):
    out = []
    for v, c in p.iter_segments(curves=True, simplify=False):
        if c == Path.MOVETO:
            out.append('M%.2f %.2f' % (ox + v[0] * sc, oy - v[1] * sc))
        elif c == Path.LINETO:
            out.append('L%.2f %.2f' % (ox + v[0] * sc, oy - v[1] * sc))
        elif c == Path.CURVE3:
            out.append('Q%.2f %.2f %.2f %.2f' % (ox + v[0] * sc, oy - v[1] * sc, ox + v[2] * sc, oy - v[3] * sc))
        elif c == Path.CURVE4:
            out.append('C%.2f %.2f %.2f %.2f %.2f %.2f' % (ox + v[0] * sc, oy - v[1] * sc, ox + v[2] * sc,
                                                          oy - v[3] * sc, ox + v[4] * sc, oy - v[5] * sc))
        elif c == Path.CLOSEPOLY:
            out.append('Z')
    return ''.join(out)


class Doc:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.defs, s.el, s.boxes = [], [], []
        s._gid = 0

    # ---------- низкий уровень
    def add(s, x):
        s.el.append(x)

    def uid(s, p='g'):
        s._gid += 1
        return '%s%d' % (p, s._gid)

    def lingrad(s, stops, x1=0, y1=0, x2=0, y2=1, units='objectBoundingBox'):
        i = s.uid('lg')
        st = ''.join('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (o, c, (rr[0] if rr else 1))
                     for (o, c, *rr) in stops)
        s.defs.append('<linearGradient id="%s" gradientUnits="%s" x1="%s" y1="%s" x2="%s" y2="%s">%s</linearGradient>'
                      % (i, units, x1, y1, x2, y2, st))
        return 'url(#%s)' % i

    def radgrad(s, stops, cx=0.5, cy=0.5, r=0.5, units='objectBoundingBox'):
        i = s.uid('rg')
        st = ''.join('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (o, c, (rr[0] if rr else 1))
                     for (o, c, *rr) in stops)
        s.defs.append('<radialGradient id="%s" gradientUnits="%s" cx="%s" cy="%s" r="%s">%s</radialGradient>'
                      % (i, units, cx, cy, r, st))
        return 'url(#%s)' % i

    @staticmethod
    def _st(fill=None, stroke=None, sw=None, op=None, dash=None, extra=''):
        a = ' fill="%s"' % (fill if fill else 'none')
        if stroke:
            a += ' stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"' % (stroke, sw or 1)
        if dash:
            a += ' stroke-dasharray="%s"' % dash
        if op is not None:
            a += ' opacity="%s"' % op
        return a + (' ' + extra if extra else '')

    def rect(s, x, y, w, h, r=0, **k):
        s.add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%.2f"%s/>' % (x, y, w, h, r, s._st(**k)))

    def circle(s, x, y, r, **k):
        s.add('<circle cx="%.2f" cy="%.2f" r="%.2f"%s/>' % (x, y, r, s._st(**k)))

    def ellipse(s, x, y, rx, ry, rot=0, **k):
        t = ' transform="rotate(%.2f %.2f %.2f)"' % (rot, x, y) if rot else ''
        s.add('<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f"%s%s/>' % (x, y, rx, ry, t, s._st(**k)))

    def line(s, x1, y1, x2, y2, stroke=INK, sw=1, **k):
        s.add('<path d="M%.2f %.2f L%.2f %.2f"%s/>' % (x1, y1, x2, y2, s._st(stroke=stroke, sw=sw, **k)))

    def path(s, d, **k):
        s.add('<path d="%s"%s/>' % (d, s._st(**k)))

    def poly(s, pts, close=True, **k):
        d = 'M' + ' L'.join('%.2f %.2f' % (x, y) for x, y in pts) + (' Z' if close else '')
        s.path(d, **k)

    def arrow(s, x1, y1, x2, y2, stroke=INK, sw=1.2, head=None, both=False, dash=None, op=None):
        head = head or sw * 4.5
        a = math.atan2(y2 - y1, x2 - x1)

        def hd(x, y, a):
            return [(x, y), (x - head * math.cos(a - 0.38), y - head * math.sin(a - 0.38)),
                    (x - head * math.cos(a + 0.38), y - head * math.sin(a + 0.38))]
        bx, by = x2 - head * 0.8 * math.cos(a), y2 - head * 0.8 * math.sin(a)
        ax, ay = (x1 + head * 0.8 * math.cos(a), y1 + head * 0.8 * math.sin(a)) if both else (x1, y1)
        s.line(ax, ay, bx, by, stroke=stroke, sw=sw, dash=dash, op=op)
        s.poly(hd(x2, y2, a), fill=stroke, op=op)
        if both:
            s.poly(hd(x1, y1, a + math.pi), fill=stroke, op=op)

    # ---------- текст
    def text(s, x, y, t, size, font='r', fill=INK, anchor='l', valign='base', check=True, op=None, rot=0):
        """Возвращает (x0,y0,x1,y1). y: базовая линия (или центр при valign='mid')."""
        p, e = _tp(t, font)
        sc = size / BASE
        w = tw(t, size, font)
        ox = x - (0 if anchor == 'l' else w / 2 if anchor == 'm' else w)
        if '$' in t and anchor != 'l':
            ox = x - ((e[0] + e[2]) / 2 * sc if anchor == 'm' else e[2] * sc)
        oy = y
        if valign == 'mid':
            oy = y + (e[1] + e[3]) / 2 * sc
        d = path_d(p, ox, oy, sc)
        tr = ' transform="rotate(%.2f %.2f %.2f)"' % (rot, x, y) if rot else ''
        s.add('<path d="%s" fill="%s"%s%s/>' % (d, fill, ' opacity="%s"' % op if op is not None else '', tr))
        bb = (ox + e[0] * sc, oy - e[3] * sc, ox + e[2] * sc, oy - e[1] * sc)
        if check and not rot:
            s.boxes.append((bb, t[:40]))
        return bb

    def fit(s, t, wmax, size, font='r'):
        w = tw(t, size, font)
        return size if w <= wmax else size * wmax / w

    def wrap(s, t, w, size, font='r'):
        lines = []
        for par in t.split('\n'):
            cur = ''
            for word in par.split(' '):
                trial = (cur + ' ' + word) if cur else word
                if tw(trial, size, font) <= w or not cur:
                    cur = trial
                else:
                    lines.append(cur)
                    cur = word
            lines.append(cur)
        return lines

    def para(s, x, y, w, t, size, font='r', fill=INK, lead=1.32, anchor='l'):
        """y: базовая линия первой строки. Возвращает y базовой линии после последней строки."""
        for ln in s.wrap(t, w, size, font):
            xx = x if anchor == 'l' else x + w / 2 if anchor == 'm' else x + w
            s.text(xx, y, ln, size, font, fill, anchor)
            y += size * lead
        return y

    def rich(s, x, y, parts, size, anchor='l'):
        """parts: [(text, font, fill)]; формулы в $...$ допускаются отдельными частями."""
        ws = [tw(t, size * (1.05 if '$' in t else 1), f) for t, f, c in parts]
        tot = sum(ws)
        cx = x - (0 if anchor == 'l' else tot / 2 if anchor == 'm' else tot)
        x0 = cx
        for (t, f, c), w in zip(parts, ws):
            if t.strip():
                s.text(cx, y, t, size * (1.05 if '$' in t else 1), f, c, check=False)
            cx += w
        s.boxes.append(((x0, y - size * 0.75, cx, y + size * 0.22), parts[0][0][:30]))
        return cx

    # ---------- логотип
    def logo(s, x, y, h, mono=None):
        L = json.load(open(os.path.join(HERE, 'logo_paths.json'), encoding='utf-8'))
        k = h / L['h']
        g = '<g transform="translate(%.2f %.2f) scale(%.5f)">' % (x, y, k)
        for name, col in (('navy', LOGO_NAVY), ('blue', LOGO_BLUE), ('grey', LOGO_GREY)):
            g += '<path fill-rule="evenodd" d="%s" fill="%s"/>' % (L[name], mono or col)
        s.add(g + '</g>')
        return L['w'] * k

    # ---------- проверка и вывод
    def check(s, margin=30):
        bad = []
        bx = s.boxes
        for i, (a, ta) in enumerate(bx):
            if a[0] < margin - 0.1 or a[2] > s.w - margin + 0.1 or a[1] < margin - 0.1 or a[3] > s.h - margin + 0.1:
                bad.append('ЗА ПОЛЕМ: %r %s' % (ta, [round(v, 1) for v in a]))
            for b, tb in bx[i + 1:]:
                e = 0.4
                if a[0] + e < b[2] and b[0] + e < a[2] and a[1] + e < b[3] and b[1] + e < a[3]:
                    bad.append('НАЕЗД: %r x %r' % (ta, tb))
        return bad

    def save(s, fn):
        svg = ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="%dmm" height="%dmm" '
               'viewBox="0 0 %d %d">\n<defs>%s</defs>\n%s\n</svg>\n' % (s.w, s.h, s.w, s.h, '\n'.join(s.defs), '\n'.join(s.el)))
        open(fn, 'w', encoding='utf-8').write(svg)
        return fn


CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'


def render(svg, png, w, h, scale=1.0, crop=None):
    """Растр для контроля через headless Chrome. crop=(x,y,w,h) в мм."""
    html = png + '.html'
    if crop:
        cx, cy, cw, ch = crop
        W, H = int(cw * scale), int(ch * scale)
        body = ('<div style="width:%dpx;height:%dpx;overflow:hidden;position:relative"><img src="file:///%s" '
                'style="position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx"></div>'
                % (W, H, svg.replace('\\', '/'), -cx * scale, -cy * scale, w * scale, h * scale))
    else:
        W, H = int(w * scale), int(h * scale)
        body = '<img src="file:///%s" style="width:%dpx;height:%dpx;display:block">' % (svg.replace('\\', '/'), W, H)
    open(html, 'w', encoding='utf-8').write('<html><body style="margin:0;background:#888">%s</body></html>' % body)
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    '--window-size=%d,%d' % (W, H), '--screenshot=' + png, 'file:///' + html.replace('\\', '/')],
                   capture_output=True, timeout=120)
    os.remove(html)


# ---------- общие элементы оформления
def card(d, x, y, w, h, num, title, sub=None, tsize=25):
    d.rect(x, y, w, h, 8, fill=WHITE, stroke=LINE, sw=1.2)
    hh = 44
    d.path('M%.2f %.2f h%.2f a8 8 0 0 1 8 8 v%.2f h%.2f v%.2f a8 8 0 0 1 8 -8 Z'
           % (x + 8, y, w - 16, hh - 8, -w, -(hh - 8)), fill=ICE)
    d.rect(x + 9, y + 7, 46, 30, 5, fill=BLUE)
    d.text(x + 32, y + 22, num, 22, 'b', WHITE, 'm', 'mid', check=False)
    bb = d.text(x + 68, y + 31, title, tsize, 'sb', NAVY)
    if sub:
        d.text(x + w - 14, y + 29, sub, 13.5, 'r', GREY, 'r')
    return y + hh


def header(d, title, sub, tsize=70):
    W = d.w
    g = d.lingrad([(0, '#071537'), (1, '#12408F')], 0, 0, 1, 1)
    d.rect(0, 0, W, 215, fill=g)
    # декоративные дуги
    cid = d.uid('cp')
    d.defs.append('<clipPath id="%s"><rect x="0" y="0" width="%d" height="215"/></clipPath>' % (cid, W))
    d.add('<g clip-path="url(#%s)">' % cid)
    for i, r in enumerate((150, 210, 270, 330)):
        d.circle(W - 60, 30, r, stroke=CYAN, sw=1.2, op=0.16 - i * 0.03)
    d.add('</g>')
    ts = d.fit(title, W - 110, tsize, 'b')
    d.text(45, 118, title, ts, 'b', WHITE)
    d.rect(47, 140, 150, 4.5, 2, fill=CYAN)
    d.para(46, 180, W - 100, sub, d.fit(sub, W - 100, 22.5, 'sl'), 'sl', '#D6E9FF')


def footer(d, y=1765, h=100, dark=False):
    """Слева место спонсора, справа шильдик лаборатории."""
    W = d.w
    pw = (W - 80 - 20) / 2
    x1, x2 = 40, 40 + pw + 20
    bg = WHITE
    st = '#8FB8E8' if dark else LINE
    # шильдик лаборатории
    d.rect(x2, y, pw, h, 9, fill=bg, stroke=st, sw=1.4)
    lw = d.logo(x2 + 14, y + 9, h - 18)
    tx = x2 + 14 + lw + 14
    wt = pw - (tx - x2) - 12
    d.text(tx, y + 27, 'ЛАБОРАТОРИЯ', d.fit('ЛАБОРАТОРИЯ', wt, 13.5, 'sb'), 'sb', LOGO_BLUE)
    t = 'Проектирование радиоэлектронных систем и устройств'
    ls = ['Проектирование', 'радиоэлектронных', 'систем и устройств']
    sz = min(17.5, min(d.fit(l, wt, 17.5, 'b') for l in ls))
    yy = y + 27 + sz * 1.12 + (3 - len(ls)) * sz * 0.3
    for ln in ls:
        d.text(tx, yy, ln, sz, 'b', LOGO_NAVY)
        yy += sz * 1.15
    # место спонсора
    d.rect(x1, y, pw, h, 9, fill=bg, stroke=st, sw=1.4)
    d.text(x1 + 16, y + 27, 'ГЛАВНЫЙ СПОНСОР', d.fit('ГЛАВНЫЙ СПОНСОР', pw * 0.42, 13.5, 'sb'), 'sb', LOGO_BLUE)
    d.text(x1 + 16, y + 62, 'ООО «Интсис»', 26, 'b', LOGO_NAVY)
    # логотип спонсора (растр 1000 px, на шильдике около 270 dpi)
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


def axes(d, x, y, w, h, xr, yr, xt, yt, xl=None, yl=None, fs=12, xfmt='%g', yfmt='%g', grid='#D5E3F3', col=INK):
    """Оси графика. Возвращает функции преобразования X(v), Y(v)."""
    X = lambda v: x + (v - xr[0]) / (xr[1] - xr[0]) * w
    Y = lambda v: y + h - (v - yr[0]) / (yr[1] - yr[0]) * h
    d.rect(x, y, w, h, fill=WHITE)
    for v in xt:
        d.line(X(v), y, X(v), y + h, stroke=grid, sw=0.6)
        d.text(X(v), y + h + fs * 1.15, (xfmt % v).replace('.', ',').replace('-', '−'), fs, 'r', col, 'm')
    for v in yt:
        d.line(x, Y(v), x + w, Y(v), stroke=grid, sw=0.6)
        d.text(x - fs * 0.45, Y(v), (yfmt % v).replace('.', ',').replace('-', '−'), fs, 'r', col, 'r', 'mid')
    d.rect(x, y, w, h, stroke=col, sw=1)
    if xl:
        d.text(x + w / 2, y + h + fs * 2.55, xl, fs * 1.05, 'sb', col, 'm')
    if yl:
        d.text(x - fs * 3.6, y + h / 2, yl, fs * 1.05, 'sb', col, 'm', rot=-90, check=False)
    return X, Y


def polyline_d(pts):
    return 'M' + ' L'.join('%.2f %.2f' % p for p in pts)


def dish(d, cx, cy, r, ang=0, col=BLUE, col2=NAVY, mount=True, mh=None):
    """Зеркальная антенна. (cx, cy): вершина зеркала, ang: направление луча, град (0 вправо, -90 вверх)."""
    if mount:
        mh = mh or r * 1.4
        d.poly([(cx - r * 0.13, cy), (cx + r * 0.13, cy), (cx + r * 0.4, cy + mh), (cx - r * 0.4, cy + mh)], fill=col2)
        d.rect(cx - r * 0.62, cy + mh - r * 0.07, r * 1.24, r * 0.15, r * 0.05, fill=col2)
    d.add('<g transform="translate(%.2f %.2f) rotate(%.2f)">' % (cx, cy, ang))
    d.line(r * 0.42, -r * 0.9, r * 1.05, 0, stroke=col2, sw=max(r * 0.04, 0.8))
    d.line(r * 0.42, r * 0.9, r * 1.05, 0, stroke=col2, sw=max(r * 0.04, 0.8))
    d.path('M%.2f %.2f Q%.2f 0 %.2f %.2f Q%.2f 0 %.2f %.2f Z' % (r * 0.5, -r, -r * 0.56, r * 0.5, r, r * 0.2, r * 0.5, -r),
           fill=col)
    d.circle(r * 1.07, 0, r * 0.1, fill=col2)
    d.add('</g>')
    if mount:
        d.circle(cx, cy, r * 0.16, fill=col2)


def waves(d, cx, cy, r0, n, dr, ang=0, spread=30, col=CYAN, sw=1.6, fade=True):
    """Дуги излучения от точки (cx, cy) в направлении ang."""
    for i in range(n):
        r = r0 + i * dr
        a1, a2 = math.radians(ang - spread), math.radians(ang + spread)
        d.path('M%.2f %.2f A%.2f %.2f 0 0 1 %.2f %.2f' % (cx + r * math.cos(a1), cy + r * math.sin(a1), r, r,
                                                         cx + r * math.cos(a2), cy + r * math.sin(a2)),
               stroke=col, sw=sw, op=(1 - i / (n + 0.5)) if fade else 1)


def fnum(v, nd=1):
    return (('%.' + str(nd) + 'f') % v).replace('.', ',').replace('-', '−')


# ======================= вторая редакция оформления (переопределяет функции выше)
import base64 as _b64
from PIL import Image as _PILImage


def card(d, x, y, w, h, num, title, sub=None, tsize=25):
    d.rect(x, y, w, h, 8, fill=WHITE, stroke=LINE, sw=1.2)
    d.rect(x + 12, y + 9, 40, 28, 5, fill=BLUE)
    d.text(x + 32, y + 23, num, 20, 'b', WHITE, 'm', 'mid', check=False)
    d.text(x + 64, y + 32, title, tsize, 'sb', NAVY)
    if sub:
        d.text(x + w - 14, y + 30, sub, 13.5, 'r', GREY, 'r')
    d.line(x + 12, y + 44, x + w - 12, y + 44, stroke=LINE, sw=1)
    return y + 44


def _logo(d, x, y, h, cols):
    L = json.load(open(os.path.join(HERE, 'logo_paths.json'), encoding='utf-8'))
    k = h / L['h']
    g = '<g transform="translate(%.2f %.2f) scale(%.5f)">' % (x, y, k)
    for name, col in zip(('navy', 'blue', 'grey'), cols):
        g += '<path fill-rule="evenodd" d="%s" fill="%s"/>' % (L[name], col)
    d.add(g + '</g>')
    return L['w'] * k


def footer(d, y=1772, h=98, dark=False):
    """Симметричный блок: слева логотип спонсора, справа лаборатория. Без плашек."""
    W = d.w
    lc = '#2E6FC4' if dark else LINE
    cap = '#9FC4EE' if dark else '#7A8CA3'
    d.line(40, y, W - 40, y, stroke=lc, sw=1.2)
    d.line(W / 2, y + 18, W / 2, y + h - 6, stroke=lc, sw=1)
    hw = (W - 80) / 2
    c1, c2 = 40 + hw / 2, W / 2 + hw / 2
    top = y + 14
    lh = h - 16
    lf = os.path.join(HERE, 'intsis_white.png' if dark else 'intsis_navy.png')
    iw, ih = _PILImage.open(lf).size
    lw_ = lh * iw / ih
    b64 = _b64.b64encode(open(lf, 'rb').read()).decode()
    d.add('<image x="%.2f" y="%.2f" width="%.2f" height="%.2f" preserveAspectRatio="xMidYMid meet" '
          'href="data:image/png;base64,%s"/>' % (c1 - lw_ / 2, top, lw_, lh, b64))
    Lj = json.load(open(os.path.join(HERE, 'logo_paths.json'), encoding='utf-8'))
    pw = lh * Lj['w'] / Lj['h']
    ls = ['Проектирование', 'радиоэлектронных', 'систем и устройств']
    sz = lh * 0.215
    tmax = max(tw(l, sz, 'b') for l in ls)
    x0 = c2 - (pw + 14 + tmax) / 2
    cols = ('#FFFFFF', '#5CA8EE', '#A9BBD2') if dark else (LOGO_NAVY, LOGO_BLUE, LOGO_GREY)
    _logo(d, x0, top, lh, cols)
    yy = top + lh / 2 - sz * 0.72
    for l in ls:
        d.text(x0 + pw + 14, yy, l, sz, 'b', WHITE if dark else LOGO_NAVY)
        yy += sz * 1.18


def dish(d, cx, cy, r, ang=0, col=BLUE, col2=NAVY, mount=True, mh=None, rim='#E3F0FD'):
    """Зеркальная антенна в три четверти. (cx, cy): центр раскрыва, ang: направление луча, град."""
    a = math.radians(ang)
    if mount:
        mh = mh or r * 1.5
        bx, by = cx - 0.5 * r * math.cos(a), cy - 0.5 * r * math.sin(a)
        d.poly([(bx - r * 0.12, by), (bx + r * 0.12, by), (bx + r * 0.3, cy + mh), (bx - r * 0.3, cy + mh)], fill=col2)
        d.rect(bx - r * 0.6, cy + mh - r * 0.08, r * 1.2, r * 0.16, r * 0.06, fill=col2)
    d.add('<g transform="translate(%.2f %.2f) rotate(%.2f)">' % (cx, cy, ang))
    d.path('M0 %.2f Q%.2f 0 0 %.2f A%.2f %.2f 0 0 1 0 %.2f Z' % (-r, -r * 1.1, r, r * 0.3, r, -r), fill=col)
    d.ellipse(0, 0, r * 0.3, r, fill=rim, stroke=col, sw=max(r * 0.05, 1))
    for py in (-r * 0.96, r * 0.96):
        d.line(0, py, r * 0.86, 0, stroke=col2, sw=max(r * 0.035, 0.9))
    d.line(-r * 0.28, 0, r * 0.86, 0, stroke=col2, sw=max(r * 0.035, 0.9))
    d.circle(r * 0.88, 0, r * 0.09, fill=col2)
    d.add('</g>')
    if mount:
        d.circle(bx, by, r * 0.15, fill=col2)


def tile(d, x, y, w, h, title=None):
    d.rect(x, y, w, h, 6, stroke='#D5E3F3', sw=1)
    if title:
        d.rect(x, y + 10, 4, 20, 2, fill=CYAN)
        d.text(x + 13, y + 26, title, d.fit(title, w - 22, 14.5, 'sb'), 'sb', BLUE)


def ptable(d, x, y, widths, head, rows, rh=19, fs=12.5, hh=24, align=None, bold=(0,)):
    """Таблица без заливок: жирная шапка, тонкие разделители."""
    W_ = sum(widths)
    align = align or ['m'] * len(widths)
    xs = [x + sum(widths[:i]) for i in range(len(widths))]

    def cell(i, yy, t, font, fill):
        if '$' in t:
            font = 'r'
        ax = xs[i] + (8 if align[i] == 'l' else widths[i] / 2 if align[i] == 'm' else widths[i] - 8)
        d.text(ax, yy, t, d.fit(t, widths[i] - 10, fs, font), font, fill, align[i])
    for i, t in enumerate(head):
        cell(i, y + hh * 0.7, t, 'sb', BLUE)
    d.line(x, y + hh, x + W_, y + hh, stroke=BLUE, sw=1.6)
    yy = y + hh
    for r in rows:
        for i, t in enumerate(r):
            cell(i, yy + rh * 0.72, t, 'sb' if i in bold else 'r', NAVY if i in bold else INK)
        yy += rh
        d.line(x, yy, x + W_, yy, stroke='#D5E3F3', sw=0.8)
    return yy
