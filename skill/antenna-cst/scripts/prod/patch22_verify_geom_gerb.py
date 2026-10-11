# -*- coding: utf-8 -*-
# независимый простой разбор RS-274X / Excellon -> PNG и численные данные
import re, sys, math, os
from PIL import Image, ImageDraw
ROOT = r"C:\Users\Константин\Desktop\Антенны в продакшн\Patch_Uslot_2.2-2.9GHz_KB6160\01_Gerber_Rezonit"
S = 20  # px/mm
def parse_gerber(path):
    txt = open(path, encoding='ascii').read()
    fs = re.search(r'%FSLAX(\d)(\d)Y(\d)(\d)\*%', txt); dec = int(fs.group(2))
    assert '%MOMM*%' in txt
    ap = {}
    for m in re.finditer(r'%ADD(\d+)C,([\d.]+)\*%', txt): ap[int(m.group(1))] = float(m.group(2))
    ops = []  # (polarity, kind, data)
    pol = 'D'; cur = None; region = None; x = y = 0.0; inreg = False
    for blk in re.findall(r'%[^%]*%|[^%*]+\*', txt):
        blk = blk.strip()
        if blk.startswith('%LP'): pol = blk[3]; continue
        if blk.startswith('%'): continue
        b = blk.rstrip('*')
        if b.startswith('G04'): continue
        if b == 'G36': inreg = True; region = []; continue
        if b == 'G37':
            ops.append((pol, 'reg', region)); inreg = False; continue
        m = re.match(r'^D(\d+)$', b)
        if m and int(m.group(1)) >= 10: cur = int(m.group(1)); continue
        m = re.match(r'^(?:G0?1)?(?:X(-?\d+))?(?:Y(-?\d+))?D0?([123])$', b)
        if m:
            if m.group(1): x = int(m.group(1)) / 10**dec
            if m.group(2): y = int(m.group(2)) / 10**dec
            d = int(m.group(3))
            if inreg:
                if d == 2: region.append([(x, y)])
                else: region[-1].append((x, y))
            else:
                if d == 3: ops.append((pol, 'flash', (x, y, ap[cur])))
                elif d == 1: ops.append((pol, 'line', (lx, ly, x, y, ap[cur])))
            lx, ly = x, y
            continue
        if b in ('G01', 'M02', 'G75', 'G74'): continue
        print('UNPARSED', path, b)
    return ops
def parse_drl(path):
    t = {}; cur = None; holes = []
    for l in open(path, encoding='ascii'):
        l = l.strip()
        m = re.match(r'^T(\d+)C([\d.]+)$', l)
        if m: t[int(m.group(1))] = float(m.group(2)); continue
        m = re.match(r'^T(\d+)$', l)
        if m: cur = int(m.group(1)); continue
        m = re.match(r'^X(-?[\d.]+)Y(-?[\d.]+)$', l)
        if m: holes.append((float(m.group(1)), float(m.group(2)), t[cur]))
    return holes
def render(ops, size, img=None, color=255):
    W = int(size * S) + 1
    if img is None: img = Image.new('L', (W, W), 0)
    dr = ImageDraw.Draw(img)
    P = lambda x, y: (x * S, (size - y) * S)
    for pol, k, d in ops:
        c = color if pol == 'D' else 0
        if k == 'reg':
            for cont in d: dr.polygon([P(*p) for p in cont], fill=c)
        elif k == 'flash':
            x, y, D = d; r = D / 2 * S; cx, cy = P(x, y); dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
        elif k == 'line':
            x1, y1, x2, y2, D = d; dr.line([P(x1, y1), P(x2, y2)], fill=c, width=max(1, int(D * S)))
    return img
