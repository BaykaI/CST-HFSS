# =====================================================================================================================
# чертежи по ЕСКД (C:\WORK\gostlib\eskd.py): рамка ГОСТ 2.301, основная надпись ГОСТ 2.104 (форма 1), шрифт ГОСТ 2.304
# тип Б, масштабы ГОСТ 2.302, линии 2.303, изображения 2.305, штриховка 2.306, размеры 2.307, шероховатость 2.309,
# ТТ 2.316, общий вид 2.109/2.119, печатная плата 2.417. Каждый лист — отдельный документ со своим обозначением
# (форма 1, «Листов 1»); графы «Разраб./Пров./…», литера и организация — пустые (заполняет пользователь).
# Шрифт: размерные числа 3,5 (2,5 — при тесноте, второй проход), ТТ и таблицы 2,5, обозначения изображений 5.
# Каждый лист: PDF (общий) + PNG 110 dpi + DXF листа; раскладка и масштаб — автоматически (_sheet_auto).
# =====================================================================================================================
sys.path.insert(0, r"C:\WORK\gostlib")
import eskd as E  # noqa: E402

GOST_K = sorted({1.0 / s for s in E._SCALES_DN} | {1.0} | set(E._SCALES_UP), reverse=True)    # ряд ГОСТ 2.302
MAT_METAL = "АМг6 ГОСТ 4784-2019"
MAT_METAL_ALT = "Д16Т ГОСТ 4784-2019 или латунь ЛС59-1 ГОСТ 15527-2004"
RHO_METAL = 2.64e-3                                   # г/мм³, АМг6
RHO_CU = 8.93e-3
RHO_PCB = {"3003": 2.10e-3, "3006": 2.60e-3, "3010": 2.80e-3, "5880": 2.20e-3}               # FR4 — 1,85e-3
BOX = (24.0, 9.0, 411.0, 288.0)                       # поле A3 альбомного листа внутри рамки (отступ 4 мм)
STAMP = (230.0, 5.0, 415.0, 60.0)                     # основная надпись, форма 1
G26 = (20.0, 277.0, 92.0, 292.0)                      # графа 26
ROUGH = (360.0, 274.0, 415.0, 292.0)                  # «Ra … (√)» в правом верхнем углу


def kscales(kmax, kmin=0.05):
    """Масштабы ряда ГОСТ 2.302 от kmax вниз."""
    return [k for k in GOST_K if kmin - 1e-12 <= k <= kmax + 1e-12]


def pick_scale(w, h, W=330.0, H=170.0, kmax=10.0):
    """Наибольший масштаб ряда ГОСТ 2.302 (не крупнее kmax), при котором w × h мм модели помещается в W × H мм листа."""
    k = E.gost_scale(min(W / max(w, 1e-9), H / max(h, 1e-9), kmax))
    return k, E.scale_str(k)


def mass_str(g):
    """Масса, г -> строка в кг для основной надписи (2 значащие цифры, десятичная запятая); пусто, если неизвестна."""
    if not g or g != g or g <= 0:
        return ""
    kg = g / 1000.0
    nd = max(2, 1 - int(math.floor(math.log10(kg))))
    return ("%.*f" % (nd, kg)).rstrip("0").rstrip(".").replace(".", ",")


class View:
    """Вид на листе: (u, v) модели -> мм листа; (X0, Y0) — точка листа для (u0, v0). Шрифт размеров — S.dsize."""

    def __init__(self, S, k, X0, Y0, u0=0.0, v0=0.0):
        self.S, self.k, self.X0, self.Y0, self.u0, self.v0 = S, k, X0, Y0, u0, v0

    def P(self, u, v):
        return (self.X0 + (u - self.u0) * self.k, self.Y0 + (v - self.v0) * self.k)

    def poly(self, L, w=None, hatch=None, closed=True, fill=None):
        self.S.poly([self.P(*p) for p in L], w or E.LW_MAIN, closed=closed, hatch=hatch, fill=fill)

    def dim(self, p, q, off, s, orient="h", **kw):
        kw.setdefault("size", getattr(self.S, "dsize", E.S35))
        self.S.dim(self.P(*p), self.P(*q), off, s, orient, **kw)


def _lsize(S, s):
    """Шрифт надписи на полке выноски: как размерные числа; длинная надпись — 2,5."""
    return getattr(S, "dsize", E.S35) if len(s) <= 24 else E.S25


def clip_rect(L, x1, y1, x2, y2):
    """Сазерленд–Ходжмен: многоугольник L, обрезанный прямоугольником (для выносных элементов)."""
    pts = [tuple(p) for p in L]
    for edge in (lambda p: p[0] >= x1, lambda p: p[0] <= x2, lambda p: p[1] >= y1, lambda p: p[1] <= y2):
        out = []
        n = len(pts)
        for i in range(n):
            a, b = pts[i - 1], pts[i]
            ia, ib = edge(a), edge(b)
            if ib:
                if not ia:
                    out.append(_isect(a, b, edge, x1, y1, x2, y2))
                out.append(b)
            elif ia:
                out.append(_isect(a, b, edge, x1, y1, x2, y2))
        pts = out
        if not pts:
            break
    return np.array(pts)


def _isect(a, b, edge, x1, y1, x2, y2):
    # пересечение отрезка ab с границей окна, на которой edge меняет значение (бисекция — просто и надёжно)
    lo, hi = (a, b) if not edge(a) else (b, a)
    for _ in range(60):
        m = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
        if edge(m):
            hi = m
        else:
            lo = m
    return hi


def apply_dims(V, dims):
    """Размеры и выноски вида (координаты модели вида (u, v)):
      (p, q, off, текст | None, 'h' | 'v')   — размер; текст None -> измеренная длина; '%s' в тексте -> длина;
          off: число — отступ размерной линии от крайней точки, мм листа (знак = сторона);
               ('at', c, d) — размерная линия на уровне модели c (v для 'h', u для 'v') + d мм листа (цепочки размеров)
      dict(leader=(u, v), dx=мм, dy=мм, text='...')  — выноска с полкой (шрифт 3,5; длинный текст — 2,5)."""
    for it in dims:
        if isinstance(it, dict):
            tip = V.P(*it["leader"])
            dx, dy = it.get("dx", 15), it.get("dy", 15)
            V.S.leader(tip, (tip[0] + dx, tip[1] + dy), it["text"], ha="left" if dx >= 0 else "right",
                       size=it.get("size", _lsize(V.S, it["text"])))
            continue
        p, q, off, s, o = it
        L = abs(q[0] - p[0]) if o == "h" else abs(q[1] - p[1])
        if s is None:
            s = fm(L)
        elif "%s" in s:
            s = s % fm(L)
        if isinstance(off, (tuple, list)):
            i = 1 if o == "h" else 0
            lvl = (V.P(0, off[1])[1] if o == "h" else V.P(off[1], 0)[0]) + off[2]
            a, b = V.P(*p)[i], V.P(*q)[i]
            off = lvl - max(a, b) if lvl > max(a, b) else lvl - min(a, b)
        V.dim(p, q, off, s, o)


def draw_check(S, pdf, png, logl, dxf=True):
    """check() листа -> лог; подложка под надписями (штриховку под размерными числами прерывают — ГОСТ 2.307);
    DXF листа (мм листа) рядом с PNG; лист -> PDF и PNG 110 dpi."""
    bad = S.check()
    logl.append("%s: %s" % (Path(png).name, "наездов нет" if not bad else "НАЕЗДЫ: " + "; ".join(bad[:8])))
    for t in S.texts:
        t.set_bbox(dict(boxstyle="square,pad=0.08", fc="white", ec="none"))
        t.set_zorder(4)
    if dxf:
        S.to_dxf(Path(png).with_suffix(".dxf"))
    S.save(pdf, png, dpi=110)
    return bad


# ---------------------------------------------------------------------------------------------------- раскладка листа
def _mark(S):
    ax = S.ax
    return (len(ax.lines), len(ax.patches), len(ax.texts))


def _bbox_since(S, n0):
    """Габарит (мм листа) всего, что нарисовано после метки n0 = _mark(S): линии, фигуры, тексты."""
    from matplotlib.patches import Circle, Ellipse, Polygon
    ax = S.ax
    xs, ys = [], []
    for ln in ax.lines[n0[0]:]:
        d = np.asarray(ln.get_xydata(), float)
        xs += list(d[:, 0])
        ys += list(d[:, 1])
    for p in ax.patches[n0[1]:]:
        if isinstance(p, Circle):
            (cx, cy), r = p.center, p.radius
            xs += [cx - r, cx + r]
            ys += [cy - r, cy + r]
        elif isinstance(p, Ellipse):
            (cx, cy), a, b = p.center, p.width / 2, p.height / 2
            xs += [cx - a, cx + a]
            ys += [cy - b, cy + b]
        elif isinstance(p, Polygon):
            d = np.asarray(p.get_xy(), float)
            xs += list(d[:, 0])
            ys += list(d[:, 1])
    txt = ax.texts[n0[2]:]
    if txt:
        r = S.fig.canvas.get_renderer()
        inv = ax.transData.inverted()
        for t in txt:
            bb = t.get_window_extent(r)
            (x0, y0), (x1, y1) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
            xs += [x0, x1]
            ys += [y0, y1]
    return (min(xs), min(ys), max(xs), max(ys))


def _measure(fn, k, ds):
    """Габарит изображения fn(S, k, X0, Y0) относительно (X0, Y0) = (0, 0) — на черновом листе."""
    S = E.Sheet("A3")
    S.dsize = ds
    n0 = _mark(S)
    fn(S, k, 0.0, 0.0)
    bb = _bbox_since(S, n0)
    E.plt.close(S.fig)
    return bb


class _Lay:
    """Раскладка прямоугольников изображений в поле листа BOX в обход занятых зон (основная надпись, ТТ, таблицы):
    первое свободное место сверху-слева, затем каждое изображение — на середину своего свободного промежутка."""

    def __init__(self, fixed, box=BOX):
        self.box, self.fixed, self.items = box, [tuple(b) for b in fixed], []

    def ok(self, r, gap, skip=None):
        b0 = self.box
        if r[0] < b0[0] - 1e-6 or r[1] < b0[1] - 1e-6 or r[2] > b0[2] + 1e-6 or r[3] > b0[3] + 1e-6:
            return False
        for j, b in enumerate(self.fixed + self.items):
            if j - len(self.fixed) == skip:
                continue
            if r[0] < b[2] + gap and b[0] < r[2] + gap and r[1] < b[3] + gap and b[1] < r[3] + gap:
                return False
        return True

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

    def center(self, gap=7.0, passes=2):
        for _ in range(passes):
            for j in range(len(self.items)):
                for ax in (0, 1):
                    r = self.items[j]
                    sh = (lambda t, r=r: (r[0] + t, r[1], r[2] + t, r[3])) if ax == 0 else \
                         (lambda t, r=r: (r[0], r[1] + t, r[2], r[3] + t))
                    lo = hi = 0.0
                    while lo < 400 and self.ok(sh(-(lo + 1)), gap, j):
                        lo += 1
                    while hi < 400 and self.ok(sh(hi + 1), gap, j):
                        hi += 1
                    self.items[j] = sh((hi - lo) / 2)


def _tt_lines(items, width, size=E.S25):
    nch = max(20, int(width / E.cw(size) * 0.97))
    return sum(len(textwrap.wrap("%d. %s" % (i, s), nch, subsequent_indent="    ")) for i, s in enumerate(items, 1))


def _blocks(tt, table, rough, opt):
    """Занятые зоны и функция, рисующая ТТ и таблицу. opt 'a' — ТТ над таблицей/основной надписью (ГОСТ 2.316),
    'b' — ТТ в свободном поле слева внизу (таблица — над основной надписью)."""
    fixed = [STAMP, G26] + ([ROUGH] if rough else [])
    y_tab = STAMP[3] + 5
    tab_rect = None
    if table:
        n = len(table["rows"]) + 1
        h = table.get("h", 7)
        tab_top = y_tab + n * h
        tab_rect = (STAMP[0], STAMP[3], STAMP[2], tab_top + (8 if table.get("title") else 1))
        fixed.append(tab_rect)
    base = tab_rect[3] + 4 if tab_rect else STAMP[3] + 5
    if opt == "a":
        x, w, y = STAMP[0] + 4, 180.0, base
        top = y + 5 * _tt_lines(tt, w) + 9 if tt else base
        if top > BOX[3] - 40:
            return None, None
        if tt:
            fixed.append((STAMP[0], base - 4, STAMP[2], top))
    else:
        if not tt:
            return None, None
        x, w, y = 26.0, 198.0, 12.0
        top = y + 5 * _tt_lines(tt, w) + 9
        if top > 150:
            return None, None
        fixed.append((BOX[0], BOX[1], 226.0, top))

    def put(S):
        if table:
            S.table(STAMP[0], tab_top, table["cols"], table["rows"], table["widths"], h=table.get("h", 7),
                    title=table.get("title"))
        if tt:
            S.tnotes(tt, x=x, y=y, width=w)
    return fixed, put


def _sheet_auto(title, code, material, mass, items, tt, ks, table=None, rough=None, ds=E.S35, fixed_extra=()):
    """Лист A3 с основной надписью формы 1: подбор масштаба (первый из ks, при котором всё помещается) и раскладка
    изображений items = [fn(S, k, X0, Y0)]; ТТ над основной надписью или в свободном поле. -> (S, k) | (None, None)."""
    for k in ks:
        boxes = [_measure(fn, k, ds) for fn in items]
        for opt in ("a", "b"):
            fixed, put = _blocks(tt, table, rough, opt)
            if fixed is None:
                continue
            L = _Lay(fixed + list(fixed_extra))
            if not all(L.place(b[2] - b[0], b[3] - b[1]) for b in boxes):
                continue
            L.center()
            S = E.Sheet("A3", title=title, code=code, material=material, scale=E.scale_str(k), mass=mass,
                        sheet="", sheets="1")
            S.dsize = ds
            put(S)
            for fn, b, r in zip(items, boxes, L.items):
                fn(S, k, r[0] - b[0], r[1] - b[1])
            if rough:
                E.gen_rough(S, rough)
            return S, k
    return None, None


def _best_sheet(build, variants):
    """build(v) -> (S, k); первый вариант без наездов (check() пуст), иначе — с наименьшим числом замечаний."""
    best = None
    for v in variants:
        S, k = build(v)
        if S is None:
            continue
        bad = S.check()
        if not bad:
            if best:
                E.plt.close(best[0].fig)
            return S, k, v
        if best is None or len(bad) < best[3]:
            if best:
                E.plt.close(best[0].fig)
            best = (S, k, v, len(bad))
        else:
            E.plt.close(S.fig)
    if best is None:
        raise RuntimeError("изображения не помещаются на лист A3")
    return best[:3]


def _ellipse(S, c, a, b, n=72, lw=E.LW_THIN):
    t = np.linspace(0, 2 * np.pi, n + 1)
    pts = np.c_[c[0] + a * np.cos(t), c[1] + b * np.sin(t)]
    for p, q in zip(pts[:-1], pts[1:]):
        S.line(tuple(p), tuple(q), lw)


def _detail_mark(S, c, a, b, letter, ang=45.0, L=8.0):
    """Выносной элемент ГОСТ 2.305 на основном изображении: тонкий овал вокруг места, линия-выноска, буква на полке."""
    _ellipse(S, c, a, b)
    t = math.radians(ang)
    sx, sy = (1 if math.cos(t) >= 0 else -1), (1 if math.sin(t) >= 0 else -1)
    p0 = (c[0] + a * math.cos(t), c[1] + b * math.sin(t))
    p1 = (p0[0] + sx * L * 0.7, p0[1] + sy * L * 0.7)
    p2 = (p1[0] + sx * 7, p1[1])
    S.line(p0, p1, E.LW_THIN)
    S.line(p1, p2, E.LW_THIN)
    S.text((p1[0] + p2[0]) / 2, p1[1] + 0.8, letter, va="bottom", size=E.S50)


def _wavy(p, q, amp=0.6, per=7.0):
    p, q = np.asarray(p, float), np.asarray(q, float)
    L = float(np.linalg.norm(q - p))
    n = max(6, int(L / 0.4))
    t = np.linspace(0, 1, n + 1)
    d = (q - p) / max(L, 1e-9)
    nr = np.array([-d[1], d[0]])
    return p + np.outer(t * L, d) + np.outer(amp * np.sin(2 * np.pi * t * L / per), nr)


def _wavy_frame(S, n0, X0, Y0, w, h, inside_fn, amp=0.6):
    """Граница выносного элемента — сплошная волнистая линия (ГОСТ 2.303) по прямоугольнику (X0, Y0, w, h) листа:
    изображение, нарисованное после метки n0, обрезается по ней; линия рисуется только там, где inside_fn(точка листа)
    (сечение предмета), а не по пустому полю."""
    from matplotlib.path import Path as MPath
    corners = [(X0, Y0), (X0 + w, Y0), (X0 + w, Y0 + h), (X0, Y0 + h)]
    edges = [_wavy(corners[i], corners[(i + 1) % 4], amp) for i in range(4)]
    path = MPath(np.vstack(edges))
    ax = S.ax
    for art in ax.lines[n0[0]:] + ax.patches[n0[1]:]:
        art.set_clip_path(path, ax.transData)
    for e in edges:
        m = np.array([bool(inside_fn(tuple(pt))) for pt in e])
        for i in range(len(e) - 1):
            if m[i] and m[i + 1]:
                S.line(tuple(e[i]), tuple(e[i + 1]), E.LW_THIN)


def readme_drawings(d, product, sheets, std, extra=(), addition=()):
    """README.txt папки 03_Чертежи: список листов, стандарты ЕСКД, прочие файлы, дополнение (наглядные рисунки)."""
    L = ["Чертежи — %s" % product, "",
         "Оформлено по ЕСКД: рамка ГОСТ 2.301 (формат A3), основная надпись ГОСТ 2.104 (форма 1), шрифт ГОСТ 2.304 "
         "тип Б (размерные числа 3,5 мм, ТТ и таблицы 2,5 мм), масштабы ГОСТ 2.302, линии ГОСТ 2.303, изображения "
         "ГОСТ 2.305, штриховка ГОСТ 2.306, размеры ГОСТ 2.307, технические требования ГОСТ 2.316%s." % std,
         "Каждый лист — отдельный документ со своим обозначением (форма 1, «Листов 1»). Графы «Разраб.», «Пров.», "
         "«Т.контр.», «Н.контр.», «Утв.», литера и организация не заполнены — заполняются при оформлении.", "",
         "Листы (PDF — все листы; PNG 110 dpi и DXF каждого листа — в мм листа, слои CONTOUR/TEXT/HOLES):"]
    for fn, code, title, fmt, sc in sheets:
        L.append("  %s — %s «%s», %s, М %s" % (fn, code, title.replace("\n", " "), fmt, sc))
    if extra:
        L += ["", "Прочие файлы (не чертежи):"] + ["  " + x for x in extra]
    L += ["", "Дополнение (наглядные изображения без рамки, не документы ЕСКД):"] + \
         ["  " + x for x in (addition or ["04_Характеристики\\Модель_*.png — виды модели CST."])]
    readme(Path(d) / "README.txt", "\n".join(L))


# ---------------------------------------------------------------------------------------------------- печатная плата
def _pcb_info(A, G):
    """Материал, масса, класс точности, допуски, покрытие — для основной надписи и ТТ (ГОСТ 2.417)."""
    mod = A["mod"]
    mat = A.get("pcb_material_ru", "FR4")
    fr4 = "FR4" in mat.upper().replace("-", "")
    key = next((kk for kk in RHO_PCB if kk in mat), None)
    rho = RHO_PCB.get(key, 1.85e-3)
    T, tcu = G["T"], (G["tcu"] or 0.035)
    holes = [(x, y, dv, True) for x, y, dv, _ in G["vias"]] + \
            [(x, y, dv, False) for x, y, dv in G["holes"]
             if not any(math.hypot(x - v[0], y - v[1]) < dv for v in G["vias"])]
    area = abs(parea(G["outline"])) - sum(math.pi * dv * dv / 4 for _, _, dv, _ in holes)
    cu = sum(c[3] for c in G["check"] if c[3] == c[3])
    order = getattr(mod, "order_note", None)
    try:
        otxt = order(G) if order else ""
    except Exception:
        otxt = ""
    tol = A.get("tol_ru") or ("±0,02 мм" if "±0,02" in otxt else "±0,05 мм")
    if A.get("coat_ru"):
        coat = A["coat_ru"]
    elif "OSP" in otxt:
        coat = ("Покрытие открытой меди — иммерсионное серебро или OSP; иммерсионное золото (ENIG) допускается; "
                "горячее лужение (HASL) не применять.")
    elif "HASL не применять" in otxt or A["f0"] > 10:
        coat = ("Покрытие открытой меди — иммерсионное золото (ENIG) или иммерсионное серебро; горячее лужение (HASL) "
                "не применять.")
    else:
        coat = "Покрытие открытой меди — иммерсионное золото (ENIG) или горячее лужение (HASL)."
    base = ("Стеклотекстолит " + mat) if fr4 else (mat if mat.startswith("Rogers") else "Rogers " + mat)
    return dict(mat=mat, base=base, T=T, tcu=tcu, holes=holes, mass=area * T * rho + cu * tcu * RHO_CU, tol=tol,
                cls=4 if "0,02" in tol else 3, coat=coat, has_bot=bool(G["layers"]["bot"]),
                edge=any(_touch(L, G) for lay in ("top", "bot") for o in G["layers"][lay] for L, _ in o["loops"]))


def _pcb_copper(V, G, lay, tr=lambda L: L, hatch="////"):
    """Проводящий рисунок слоя — штриховкой, вырезы — белым поверх."""
    for o in G["layers"][lay]:
        for L, dd in o["loops"]:
            if dd % 2 == 0:
                V.poly(tr(L), E.LW_MAIN, hatch=hatch)
    for o in G["layers"][lay]:
        for L, dd in o["loops"]:
            if dd % 2 == 1:
                V.poly(tr(L), E.LW_MAIN, fill="white")


def _pcb_vias(V, G, tr=lambda L: L):
    """Металлизированные отверстия — окружности поверх меди."""
    t = np.linspace(0, 2 * np.pi, 25)[:-1]
    for x, y, dv, _ in G["vias"]:
        c = tr(np.c_[x + dv / 2 * np.cos(t), y + dv / 2 * np.sin(t)])
        if len(c) >= 3:
            V.poly(c, E.LW_THIN, fill="white")


def drawings_pcb(A, G, P, d, logl, product):
    """Плата (ГОСТ 2.417). Документ <code>-00 «Плата антенны»: главный вид (слой Top), разрез А–А (толщина), вид Б
    (слой Bot), габариты, таблица отверстий, ТТ (материал, фольга, класс точности ГОСТ Р 53429, допуски, покрытие, маска,
    маркировка). Документ <code>-01 «Топология верхнего слоя»: рисунок Top с размерами из параметров (плагин
    dims_pcb(P, G)), выносной элемент (detail_pcb(P, G)) с волнистой границей. DXF слоёв меди и контура 1:1."""
    from matplotlib.backends.backend_pdf import PdfPages
    mod = A["mod"]
    ol = G["outline"]
    Wb, Hb = float(ol[:, 0].max()), float(ol[:, 1].max())
    code = A.get("code", "GH-" + A["id"].upper()[:12])
    I = _pcb_info(A, G)
    mat3 = "%s, %s мм" % (I["base"], fm(I["T"], 3))
    massS = mass_str(I["mass"])
    pdf = PdfPages(d / ("Чертежи_%s.pdf" % A["latin"]))
    draw_v = A.get("draw_vias")
    has_bot = I["has_bot"]
    sheets = []

    # ---- документ -00: плата
    def main00(S, k, X0, Y0):
        V = View(S, k, X0, Y0)
        V.poly(ol)
        _pcb_copper(V, G, "top")
        if draw_v:
            _pcb_vias(V, G)
        xl, yb, xr, yt = X0, Y0, X0 + Wb * k, Y0 + Hb * k
        yc = (yb + yt) / 2
        E.cutmark(S, (xl - 10, yc), (1, 0), "А", (0, 1))
        E.cutmark(S, (xr + 10, yc), (-1, 0), "А", (0, 1))
        S.dim((xl, yb), (xr, yb), -10, fm(Wb), "h", size=S.dsize)
        S.dim((xl, yb), (xl, yt), -20, fm(Hb), "v", size=S.dsize)
        th = I["T"] * k
        ys = yt + 17
        if th < 2.0:                     # узкое сечение — зачернить (ГОСТ 2.306, п. 7)
            S.poly([(xl, ys), (xr, ys), (xr, ys + th), (xl, ys + th)], E.LW_THIN, fill="k")
        else:                            # неметалл — сетка (ГОСТ 2.306)
            S.poly([(xl, ys), (xr, ys), (xr, ys + th), (xl, ys + th)], E.LW_MAIN, hatch="xx")
        S.dim((xr, ys), (xr, ys + th), 8, fm(I["T"], 3), "v", size=S.dsize)
        E.view_label(S, (xl + xr) / 2, ys + th + 8.5, "А–А")
        if has_bot:                      # направление взгляда для вида Б — на нижнюю сторону платы
            xa = xl + 0.72 * (xr - xl)
            S.line((xa, ys - 11), (xa, ys - 0.7), E.LW_THIN, track=False)
            S.arrow((xa, ys - 0.7), (0, 1), L=3.5, Wd=1.3)
            S.text(xa + 4.5, ys - 6.5, "Б", size=E.S50)

    def viewB(S, k, X0, Y0):
        V = View(S, k, X0, Y0)
        tr = lambda L: np.c_[Wb - L[:, 0], L[:, 1]]
        V.poly(tr(ol))
        _pcb_copper(V, G, "bot", tr)
        if draw_v:
            _pcb_vias(V, G, tr)
        E.view_label(S, X0 + Wb * k / 2, Y0 + Hb * k + 8, "Б")

    tt0 = ["Материал основания — %s толщиной %s мм; фольга медная %s мкм %s." % (
               I["mat"], fm(I["T"], 3), fm(I["tcu"] * 1000, 0),
               "с двух сторон" if has_bot else "(медь — только на верхней стороне, нижнюю фольгу стравить)"),
           "Класс точности %d по ГОСТ Р 53429-2009." % I["cls"],
           "Предельные отклонения размеров: проводящего рисунка %s, контура платы ±0,1 мм." % I["tol"],
           "Проводящий рисунок показан штриховкой. Размеры рисунка верхнего слоя — по документу %s-01 и файлам "
           "Gerber (папка 01_Gerber); начало координат — левый нижний угол платы на главном виде." % code]
    if I["edge"]:
        tt0.append("Медь доходит до края платы — фрезеровать контур без отступа меди от края; заусенцы удалить.")
    if I["holes"]:
        tt0.append("Отверстия — по таблице; металлизация отверстий — медь не менее 20 мкм.")
    tt0.append(I["coat"] + " Паяльную маску и маркировку не наносить (сдвигают настройку антенны).")
    table0 = None
    if I["holes"]:
        grp = {}
        for _, _, dv, pl in I["holes"]:
            grp[(round(dv, 3), pl)] = grp.get((round(dv, 3), pl), 0) + 1
        table0 = dict(cols=["Диаметр отверстия, мм", "Металлизация", "Кол."],
                      rows=[["⌀" + fm(dv, 3), "есть" if pl else "нет", str(n)] for (dv, pl), n in sorted(grp.items())],
                      widths=[60, 40, 25], title="Таблица отверстий")
    items0 = [main00] + ([viewB] if has_bot else [])
    k00 = min(10.0, max(pick_scale(2 * Wb, Hb, 300, 150)[0], pick_scale(Wb, Hb, 180, 150)[0]))
    title0 = "Плата антенны\n%s" % product

    def build0(v):
        return _sheet_auto(title0, code + "-00", mat3, massS, items0, tt0, kscales(k00), table=table0, ds=v["ds"])
    S, k, _ = _best_sheet(build0, [dict(ds=E.S35), dict(ds=E.S25)])
    draw_check(S, pdf, d / "Лист1_Общий_вид.png", logl)
    sheets.append(("Лист1_Общий_вид", code + "-00", title0, "A3", E.scale_str(k)))

    # ---- документ -01: топология верхнего слоя
    det = mod.detail_pcb(P, G) if hasattr(mod, "detail_pcb") else None
    k01 = pick_scale(Wb, Hb, (220 if det else 330) - 60, 175)[0]          # не крупнее прежнего (размеры плагина)

    def main01(v):
        def fn(S, k, X0, Y0):
            V = View(S, k, X0, Y0)
            V.poly(ol)
            _pcb_copper(V, G, "top")
            if draw_v:
                _pcb_vias(V, G)
            if hasattr(mod, "dims_pcb"):
                apply_dims(V, mod.dims_pcb(P, G))
            if det:
                x1, y1, x2, y2 = det["win"]
                c = V.P((x1 + x2) / 2, (y1 + y2) / 2)
                _detail_mark(S, c, (x2 - x1) * k / 2 * 1.42, (y2 - y1) * k / 2 * 1.42, det.get("label", "А"),
                             v["ang"])
        return fn

    def detail(S, k, X0, Y0):
        x1, y1, x2, y2 = det["win"]
        a_, b_ = det.get("scale", (5, 1))
        kd = E.gost_scale(a_ / b_)
        Vd = View(S, kd, X0, Y0, x1, y1)
        e = 0.7 / kd                                   # запас под волнистую границу, мм модели
        clip = lambda L: clip_rect(L, x1 - e, y1 - e, x2 + e, y2 + e)
        n0 = _mark(S)
        # det['layers'] (необяз.): [("top"|"bot", "hatch"|"outline"), ...]; по умолчанию — верхний слой штриховкой.
        for lay, sty in det.get("layers", [("top", "hatch")]):
            for o in G["layers"][lay]:
                for L, dd in o["loops"]:
                    c = clip(L)
                    if len(c) >= 3 and dd % 2 == 0:
                        if sty == "outline":
                            Vd.poly(c, E.LW_THIN)
                        else:
                            Vd.poly(c, E.LW_MAIN, hatch="////" if lay == "top" else "\\\\\\\\")
            if det.get("holes", False):          # вырезы в меди (нечётная глубина) — белым поверх (напр. щель)
                for o in G["layers"][lay]:
                    for L, dd in o["loops"]:
                        c = clip(L)
                        if len(c) >= 3 and dd % 2 == 1:
                            Vd.poly(c, E.LW_THIN if sty == "outline" else E.LW_MAIN,
                                    fill=None if sty == "outline" else "white")
        if draw_v:
            _pcb_vias(Vd, G, clip)
        c = clip(ol)
        if len(c) >= 3:
            Vd.poly(c, E.LW_MAIN)
        _wavy_frame(S, n0, X0, Y0, (x2 - x1) * kd, (y2 - y1) * kd,
                    lambda pt: inside(((pt[0] - X0) / kd + x1, (pt[1] - Y0) / kd + y1), ol))
        apply_dims(Vd, det.get("dims", []))
        bb = _bbox_since(S, n0)
        E.view_label(S, X0 + (x2 - x1) * kd / 2, bb[3] + 6, det.get("label", "А"), E.scale_str(kd))

    tt1 = list(getattr(mod, "notes_pcb", lambda P, G: [])(P, G)) + [
        "Размеры в мм по параметрам проекта CST; начало координат — левый нижний угол платы.",
        "Неуказанные предельные отклонения размеров проводящего рисунка %s." % I["tol"],
        "Проводящий рисунок показан штриховкой. Остальные технические требования — по документу %s-00." % code]
    title1 = "Плата антенны\nТопология верхнего слоя"

    def build1(v):
        its = [main01(v)] + ([detail] if det else [])
        return _sheet_auto(title1, code + "-01", mat3, massS, its, tt1, kscales(k01), ds=v["ds"])
    var = [dict(ds=ds, ang=ang) for ds in (E.S35, E.S25) for ang in ((45, 135, -45, -135) if det else (45,))]
    S, k, _ = _best_sheet(build1, var)
    draw_check(S, pdf, d / "Лист2_Топология.png", logl)
    sheets.append(("Лист2_Топология", code + "-01", title1, "A3", E.scale_str(k)))
    pdf.close()
    extra = []
    if not A.get("_redraw"):             # перерисовка листов не трогает DXF 1:1 для станка
        import ezdxf
        doc = ezdxf.new("R2010")
        for nm, cc in (("OUTLINE", 7), ("TOP", 1), ("BOT", 5), ("HOLES", 3)):
            doc.layers.add(nm, color=cc)
        msp = doc.modelspace()
        msp.add_lwpolyline([tuple(p) for p in ol], close=True, dxfattribs={"layer": "OUTLINE"})
        for lay, ln in (("top", "TOP"), ("bot", "BOT")):
            for o in G["layers"][lay]:
                for L, dd in o["loops"]:
                    msp.add_lwpolyline([tuple(p) for p in L], close=True, dxfattribs={"layer": ln})
        for x, y, dd, _ in G["vias"]:
            msp.add_circle((x, y), dd / 2, dxfattribs={"layer": "HOLES"})
        doc.saveas(str(d / ("Плата_%s_1-1.dxf" % A["latin"])))
    extra.append("Плата_%s_1-1.dxf — контур платы и медь слоёв 1:1 (мм модели, начало — левый нижний угол платы; "
                 "слои OUTLINE/TOP/BOT/HOLES) — для завода/станка." % A["latin"])
    readme_drawings(d, product, sheets, ", печатная плата — ГОСТ 2.417 (класс точности по ГОСТ Р 53429-2009)", extra,
                    ["04_Характеристики\\Модель_*.png — виды модели CST;",
                     "01_Gerber\\<плата>\\preview.png — превью слоёв Gerber."])
    return sheets


# ---------------------------------------------------------------------------------------------------- металл
def _metal_geom(A):
    """Петли сечения тел плоскостью A['section'] в координатах (u, v) и габарит."""
    inf = info(A)
    nax, val, ua, va = A.get("section", (1, 0.0, 2, 0))
    sol = {n: s for n, s in inf["solids"].items() if n not in A.get("skip_solids", ())}
    loops = []
    for n, s in sol.items():
        if not is_metal(s["mat"], inf["materials"]) and not A.get("draw_dielectric", True):
            continue
        L, _ = slice_loops(stl_of(A, n), nax, val)
        keep = [kk for kk in range(3) if kk != nax]
        for lp in L:
            loops.append((n, np.c_[lp[:, keep.index(ua)], lp[:, keep.index(va)]]))
    # габариты — по точным габаритам тел CST (сечение STL хордовое и даёт размеры чуть меньше)
    bbs = np.array([s["bb"] for s in sol.values()])
    if A.get("bbox_stl"):      # «свободный» габарит CST у кривых поверхностей (линза) завышен — берём по вершинам STL
        sj = json.loads(W(A, "calc", "export", "stl.json").read_text(encoding="utf-8"))
        bbs = np.array([[sj[n]["bb"][i // 2 + 3 * (i % 2)] for i in range(6)] for n in sol])
    ext = (bbs[:, 2 * ua].min(), bbs[:, 2 * ua + 1].max(), bbs[:, 2 * va].min(), bbs[:, 2 * va + 1].max())
    return inf, sol, loops, ext


def metal_parts(A, inf, sol):
    """Составные части для общего вида: A['parts_ru'] = [dict(name, solids, mat, tip=(u, v), dxy=(dx, dy), qty)] или
    по телу на позицию (имя — из solid_names). mat: 'metal' | текст материала."""
    if A.get("parts_ru"):
        return [dict(p) for p in A["parts_ru"]]
    names = A.get("solid_names", {})
    out = []
    for n, s in sol.items():
        nm = names.get(n, n.split(":")[-1]).replace("_", " ")
        nm = re.sub(r"(\d)\.(\d)", r"\1,\2", nm)
        nm = re.sub(r"(\d)мм", r"\1 мм", nm)
        out.append(dict(name=nm, solids=[n], mat="metal" if is_metal(s["mat"], inf["materials"]) else s["mat"]))
    return out


def _interior(L):
    """Точка внутри петли, наиболее удалённая от её границы (для точки линии-выноски позиции)."""
    L = np.asarray(L, float)
    x0, y0 = L.min(0)
    x1, y1 = L.max(0)
    best, bd = L.mean(0), -1.0
    a, b = L, np.roll(L, -1, 0)
    ab = b - a
    ll = (ab ** 2).sum(1) + 1e-30
    for x in np.linspace(x0, x1, 41)[1:-1]:
        for y in np.linspace(y0, y1, 41)[1:-1]:
            if not inside((x, y), L):
                continue
            t = np.clip(((np.array([x, y]) - a) * ab).sum(1) / ll, 0, 1)
            dist = np.sqrt((((a + ab * t[:, None]) - [x, y]) ** 2).sum(1)).min()
            if dist > bd:
                best, bd = np.array([x, y]), dist
    return best


def _thin(L, k):
    """Ширина узкого сечения на листе (≈ 2·площадь/периметр) < 2 мм -> зачернить (ГОСТ 2.306, п. 7)."""
    L = np.asarray(L, float)
    per = np.sqrt(((np.roll(L, -1, 0) - L) ** 2).sum(1)).sum()
    return 2 * abs(parea(L)) / max(per, 1e-9) * k < 2.0


def _metal_hatches(A, inf, parts):
    """Штриховка по деталям (ГОСТ 2.306): металл — 45° с чередованием направления у смежных деталей, неметалл — сетка."""
    out, im = {}, 0
    for p in parts:
        if p["mat"] == "metal":
            h = ("////", "\\\\\\\\", "///", "\\\\\\")[im % 4]
            im += 1
        else:
            h = "xx"
        for n in p["solids"]:
            out[n] = h
    return out


def _metal_section(V, loops, hatch, k, solids=None):
    for n, L in loops:
        if solids is not None and n not in solids:
            continue
        if _thin(L, k):
            V.poly(L, E.LW_MAIN, fill="k")
        else:
            V.poly(L, E.LW_MAIN, hatch=hatch.get(n, "////"))


def _part_mass(p, sol):
    if p["mat"] != "metal" and not p.get("rho"):
        return None
    rho = p.get("rho") or RHO_METAL
    return sum(sol[n]["vol"] for n in p["solids"] if n in sol) * rho


def drawings_metal(A, P, d, logl, product):
    """Металл (сечение плоскостью A['section'] через ось излучения; по умолчанию y=0, u=z, v=x).
    Документ <code>-00 «Общий вид» (ГОСТ 2.109/2.119): разрез, габаритные размеры (справочные), номера позиций на полках
    выносок, таблица составных частей, ТТ. Документ <code>-01 «Разрез с размерами»: размеры тракта из параметров (плагин
    dims_metal(P)), шероховатость ГОСТ 2.309 (плагин rough_metal(P) -> [((u, v), dx, dy, 'Ra 1,6')]), ТТ (плагин
    tt_metal(P) — допуски/покрытие из паспорта)."""
    from matplotlib.backends.backend_pdf import PdfPages
    mod = A["mod"]
    inf, sol, loops, (umin, umax, vmin, vmax) = _metal_geom(A)
    parts = metal_parts(A, inf, sol)
    hatch = _metal_hatches(A, inf, parts)
    code = A.get("code", "GH-" + A["id"].upper()[:12])
    pdf = PdfPages(d / ("Чертежи_%s.pdf" % A["latin"]))
    pad = A.get("sheet_pad", (50, 60))          # запас под размеры при выборе масштаба, мм модели (u, v)
    kold = pick_scale(umax - umin + pad[0], vmax - vmin + pad[1], 330, 170)[0]
    all_metal = all(p["mat"] == "metal" for p in parts)
    masses = [_part_mass(p, sol) for p in parts]
    mtot = sum(m * p.get("qty", 1) for m, p in zip(masses, parts)) if all(m is not None for m in masses) else None
    cl_u = A.get("center_line", "v") == "u"
    sheets = []

    def axis(S, V, k):
        if cl_u:        # ось излучения вдоль v (разрез u = x, v = z): осевая — вертикаль u = 0
            S.center(V.P(0, vmin - 5 / k), V.P(0, vmax + 5 / k))
        else:
            S.center(V.P(umin - 5 / k, 0), V.P(umax + 5 / k, 0))

    # ---- документ -00: общий вид
    def main00(S, k, X0, Y0):
        V = View(S, k, X0, Y0, umin, vmin)
        _metal_section(V, loops, hatch, k)
        axis(S, V, k)
        V.dim((umin, vmin), (umax, vmin), -12, fm(umax - umin) + "*", "h")
        V.dim((umax, vmin), (umax, vmax), 12, A.get("overall_v_prefix", "") + fm(vmax - vmin) + "*", "v")
        # позиции (ГОСТ 2.109): точка на детали, полка с номером над изображением
        top = V.P(0, vmax)[1] + 10
        tips = []
        for i, p in enumerate(parts, 1):
            if p.get("tip"):
                t = V.P(*p["tip"])
            else:
                cand = [L for n, L in loops if n in p["solids"]]
                if not cand:
                    continue
                L = max(cand, key=lambda L: (np.mean(L[:, 1]) > (vmin + vmax) / 2, abs(parea(L))))
                t = V.P(*_interior(L))
            tips.append((i, t, p.get("dxy")))
        xs = -1e9
        for i, t, dxy in sorted(tips, key=lambda x: x[1][0]):
            if dxy:
                pos = (t[0] + dxy[0], t[1] + dxy[1])
            else:
                pos = (max(t[0] + 4, xs + 14), top)
                xs = pos[0]
            S.leader(t, pos, str(i), size=E.S50, arrow=False, dot=True)

    tt0 = ["* Размеры для справок."] + list(getattr(mod, "notes_metal", lambda P: [])(P)[:3]) + [
        A.get("hatch_note_ru", "Разрез плоскостью через ось излучения; металл — в модели идеальный проводник (PEC)."
              ).replace("точки", "сетка"),
        "Габариты в мм по модели CST; STEP/STL — папка 01_STEP_STL; размеры тракта — по документу %s-01." % code]
    rows = []
    for i, (p, m) in enumerate(zip(parts, masses), 1):
        rows.append([str(i), p["name"], str(p.get("qty", 1)), MAT_METAL if p["mat"] == "metal" else p["mat"],
                     mass_str(m) if m else "—"])
    table0 = dict(cols=["Поз.", "Наименование", "Кол.", "Материал", "Масса, кг"], rows=rows,
                  widths=[12, 70, 12, 68, 23], title="Составные части")
    title0 = "%s\nОбщий вид" % product

    def build0(v):
        return _sheet_auto(title0, code + "-00", "", mass_str(mtot), [main00], tt0, kscales(kold), table=table0,
                           ds=v["ds"])
    S, k, _ = _best_sheet(build0, [dict(ds=E.S35), dict(ds=E.S25)])
    draw_check(S, pdf, d / "Лист1_Общий_вид.png", logl)
    sheets.append(("Лист1_Общий_вид", code + "-00", title0, "A3", E.scale_str(k)))

    # ---- документ -01: разрез с размерами
    def main01(S, k, X0, Y0):
        V = View(S, k, X0, Y0, umin, vmin)
        _metal_section(V, loops, hatch, k)
        axis(S, V, k)
        if hasattr(mod, "dims_metal"):
            apply_dims(V, mod.dims_metal(P))
        for (uv, dx, dy, s) in getattr(mod, "rough_metal", lambda P: [])(P):
            t = V.P(*uv)
            E.rough(S, (t[0] + dx, t[1] + dy), s, tip=t)

    mats = "; ".join("%s — %s" % (p["name"], MAT_METAL if p["mat"] == "metal" else p["mat"]) for p in parts)
    tt1 = list(getattr(mod, "notes_metal2", lambda P: [])(P)) + [
        "Размеры в мм по параметрам и истории проекта CST.",
        "Внутренние размеры (тракт) — определяющие; толщина стенок — по технологии изготовления.",
        ("Допускается замена материала на %s." % MAT_METAL_ALT) if all_metal else
        ("Материал: %s; металл допускается заменить на %s." % (mats, MAT_METAL_ALT)),
        "Неуказанные предельные отклонения размеров: отверстий H14, валов h14, остальных ±IT14/2."] + \
        list(getattr(mod, "tt_metal", lambda P: [])(P))
    title1 = "%s\nРазрез с размерами" % product

    def build1(v):
        return _sheet_auto(title1, code + "-01", MAT_METAL if all_metal else "", mass_str(mtot) if all_metal else "",
                           [main01], tt1, kscales(kold), rough="Ra 3,2", ds=v["ds"])
    S, k, _ = _best_sheet(build1, [dict(ds=E.S35), dict(ds=E.S25)])
    draw_check(S, pdf, d / "Лист2_Разрез.png", logl)
    sheets.append(("Лист2_Разрез", code + "-01", title1, "A3", E.scale_str(k)))
    pdf.close()
    if not A.get("_redraw"):
        import ezdxf
        doc = ezdxf.new("R2010")
        doc.layers.add("SECTION", color=7)
        msp = doc.modelspace()
        for n, L in loops:
            msp.add_lwpolyline([tuple(p) for p in L], close=True, dxfattribs={"layer": "SECTION"})
        doc.saveas(str(d / ("Разрез_%s_1-1.dxf" % A["latin"])))
    readme_drawings(d, product, sheets, ", общий вид — ГОСТ 2.109/2.119, шероховатость — ГОСТ 2.309",
                    ["Разрез_%s_1-1.dxf — контуры сечения тел 1:1 (мм модели, слой SECTION) — не чертёж." % A["latin"]])
    return sheets
