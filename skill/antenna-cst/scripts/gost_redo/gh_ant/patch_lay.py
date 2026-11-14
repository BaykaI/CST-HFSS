p = r"C:\WORK\gh_ant\ghpkg.py"
s = open(p, encoding="utf-8").read()
i0 = s.index("class _Lay:")
i1 = s.index("def _tt_wrap(")
new = '''class _Lay:
    """Раскладка прямоугольников изображений в поле листа BOX в обход занятых зон (основная надпись, графа 26, ТТ,
    таблицы). Порядок попыток: все изображения в ряд под графой 26; столбцом слева; первое свободное место сверху-слева.
    Ряд/столбец центрируются группой (выравнивание сохраняется), иначе каждое — на середину своего промежутка."""
    TOP = 270.0                                   # верх ряда/столбца: ниже графы 26

    def __init__(self, fixed, box=BOX):
        self.box, self.fixed, self.items = box, [tuple(b) for b in fixed], []

    def ok(self, r, gap, skip=()):
        b0 = self.box
        if r[0] < b0[0] - 1e-6 or r[1] < b0[1] - 1e-6 or r[2] > b0[2] + 1e-6 or r[3] > b0[3] + 1e-6:
            return False
        for j, b in enumerate(self.fixed + self.items):
            if j - len(self.fixed) in skip:
                continue
            if r[0] < b[2] + gap and b[0] < r[2] + gap and r[1] < b[3] + gap and b[1] < r[3] + gap:
                return False
        return True

    def arrange(self, boxes, gap=7.0):
        sizes = [(b[2] - b[0], b[3] - b[1]) for b in boxes]
        for mode in ("row", "col"):
            self.items = []
            x, y = self.box[0], self.TOP
            good = True
            for w, h in sizes:
                r = (x, y - h, x + w, y) if mode == "row" else (self.box[0], y - h, self.box[0] + w, y)
                if not self.ok(r, gap):
                    good = False
                    break
                self.items.append(r)
                if mode == "row":
                    x = r[2] + gap
                else:
                    y = r[1] - gap
            if good:
                self.center_group(gap)
                return True
        self.items = []
        if all(self.place(w, h, gap) for w, h in sizes):
            self.center(gap)
            return True
        return False

    def place(self, w, h, gap=7.0, step=2.0):
        x0, y0, x1, y1 = self.box
        y = y1
        while y - h >= y0 - 1e-6:
            x = x0
            while x + w <= x1 + 1e-6:
                r = (x, y - h, x + w, y)
                if self.ok(r, gap):
                    self.items.append(r)
                    return True
                x += step
            y -= step
        return False

    def _free(self, j, ax, gap, skip):
        r = self.items[j]
        sh = (lambda t: (r[0] + t, r[1], r[2] + t, r[3])) if ax == 0 else (lambda t: (r[0], r[1] + t, r[2], r[3] + t))
        lo = hi = 0.0
        while lo < 400 and self.ok(sh(-(lo + 1)), gap, skip):
            lo += 1
        while hi < 400 and self.ok(sh(hi + 1), gap, skip):
            hi += 1
        return lo, hi

    def _shift(self, j, ax, t):
        r = self.items[j]
        self.items[j] = (r[0] + t, r[1], r[2] + t, r[3]) if ax == 0 else (r[0], r[1] + t, r[2], r[3] + t)

    def center_group(self, gap=7.0):
        idx = tuple(range(len(self.items)))
        for ax in (0, 1):
            fr = [self._free(j, ax, gap, idx) for j in idx]
            lo, hi = min(f[0] for f in fr), min(f[1] for f in fr)
            for j in idx:
                self._shift(j, ax, (hi - lo) / 2)

    def center(self, gap=7.0, passes=2):
        for _ in range(passes):
            for j in range(len(self.items)):
                for ax in (0, 1):
                    lo, hi = self._free(j, ax, gap, (j,))
                    self._shift(j, ax, (hi - lo) / 2)


'''
s = s[:i0] + new + s[i1:]
old = '''            L = _Lay(fixed + list(fixed_extra))
            if not all(L.place(b[2] - b[0], b[3] - b[1]) for b in boxes):
                continue
            L.center()
'''
assert old in s
s = s.replace(old, '''            L = _Lay(fixed + list(fixed_extra))
            if not L.arrange(boxes):
                continue
''')
open(p, "w", encoding="utf-8").write(s)
print("ok")
