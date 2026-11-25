# -*- coding: utf-8 -*-
"""
Квазистатический синтез моста Ланге на микрополоске (FR4, Ku 10,7-14,5 ГГц).

Состав
  1. Формулы Оу (W. P. Ou, 1975) и Прессера (A. Presser, 1978) для гребёнки из N пальцев.
  2. Одиночный микрополосок (Хаммерстад-Йенсен) и пара связанных линий
     (Киршнинг-Янсен, статика) с поправкой на толщину меди (Янсен).
  3. Сеточный (конечные разности) расчёт погонных ёмкостей N проводников конечной
     толщины на подложке. Даёт эквивалентные чётную и нечётную моды гребёнки без
     допущения «связаны только соседи».
  4. Синтез (w, s) под Z0 = 50 Ом и заданную связь, таблицы, потери, пределы по h.

Запуск
  python synth.py test     проверки на известных точках
  python synth.py table    расчёт таблиц, запись synth.json
  python synth.py md       запись synth.md по synth.json
"""
import sys, os, json, math, time
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.optimize import root, brentq
from scipy.special import ellipk

C0 = 299792458.0
ETA0 = 376.730313668
MU0 = 4e-7 * math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
F0 = 12.6e9
FLO, FHI = 10.7e9, 14.5e9


# ----------------------------------------------------------------------------
# 1. Гребёнка из N пальцев. Формулы Оу и Прессера
# ----------------------------------------------------------------------------
def ou_forward(Z0e, Z0o, N):
    """Пара соседних линий (Z0e, Z0o) -> эквивалентный мост из N пальцев.
    Вывод. Для пары C11 = Ye/v, C12 = (Yo - Ye)/(2v). Внутренний палец гребёнки
    имеет ёмкость на землю C20 = C11^2/(C11 + C12) (приближение Оу), связаны только
    соседи. Две группы по N/2 пальцев:
      Yee = Ye*((N-1)*Ye + Yo)/(Ye + Yo),  Yoe = Yo*((N-1)*Yo + Ye)/(Ye + Yo).
    Z0 = 1/sqrt(Yee*Yoe), k = (Yoe - Yee)/(Yoe + Yee)."""
    Ye, Yo = 1.0 / Z0e, 1.0 / Z0o
    Yee = Ye * ((N - 1) * Ye + Yo) / (Ye + Yo)
    Yoe = Yo * ((N - 1) * Yo + Ye) / (Ye + Yo)
    return 1.0 / math.sqrt(Yee * Yoe), (Yoe - Yee) / (Yoe + Yee), 1.0 / Yee, 1.0 / Yoe


def presser(Z0, k, N):
    """Обратные формулы Прессера. k по напряжению. Возвращает (Z0e, Z0o) пары."""
    q = math.sqrt(k * k + (1 - k * k) * (N - 1) ** 2)
    Z0o = Z0 * math.sqrt((1 - k) / (1 + k)) * (N - 1) * (1 + q) / ((k + q) + (N - 1) * (1 - k))
    Z0e = Z0o * (k + q) / ((N - 1) * (1 - k))
    return Z0e, Z0o


def k_of_db(c_db):
    return 10 ** (-abs(c_db) / 20.0)


# ----------------------------------------------------------------------------
# 2. Замкнутые формулы
# ----------------------------------------------------------------------------
def hj_single(u, er, th=0.0):
    """Хаммерстад-Йенсен. u = w/h, th = t/h. Возвращает (Z, eps_eff)."""
    def z01(x):
        f = 6 + (2 * math.pi - 6) * math.exp(-(30.666 / x) ** 0.7528)
        return ETA0 / (2 * math.pi) * math.log(f / x + math.sqrt(1 + (2 / x) ** 2))

    def ee(x, e):
        a = 1 + math.log((x ** 4 + (x / 52) ** 2) / (x ** 4 + 0.432)) / 49 + math.log(1 + (x / 18.1) ** 3) / 18.7
        b = 0.564 * ((e - 0.9) / (e + 3)) ** 0.053
        return (e + 1) / 2 + (e - 1) / 2 * (1 + 10 / x) ** (-a * b)

    if th > 0:
        du1 = th / math.pi * math.log(1 + 4 * math.e / (th / math.tanh(math.sqrt(6.517 * u)) ** 2))
        dur = 0.5 * (1 + 1 / math.cosh(math.sqrt(er - 1))) * du1
        u1, ur = u + du1, u + dur
    else:
        u1 = ur = u
    e = ee(ur, er)
    Z = z01(ur) / math.sqrt(e)
    eeff = e * (z01(u1) / z01(ur)) ** 2
    return Z, eeff


def w50(h, er, t=0.0, Z0=50.0):
    f = lambda u: hj_single(u, er, t / h)[0] - Z0
    u = brentq(f, 0.02, 20)
    return u * h, hj_single(u, er, t / h)[1]


def kj_coupled(u, g, er, th=0.0):
    """Киршнинг-Янсен (1984), статика. u = w/h, g = s/h, th = t/h.
    Толщина меди учтена приближённо, см. ниже.
    Область точности формул 0,1 <= u <= 10, 0,1 <= g <= 10.
    Возвращает (Z0e, Z0o, eps_e, eps_o)."""
    def core(u, g):
        ZL, e0 = hj_single(u, er)
        v = u * (20 + g * g) / (10 + g * g) + g * math.exp(-g)
        ae = 1 + math.log((v ** 4 + (v / 52) ** 2) / (v ** 4 + 0.432)) / 49 + math.log(1 + (v / 18.1) ** 3) / 18.7
        be = 0.564 * ((er - 0.9) / (er + 3)) ** 0.053
        ee = 0.5 * (er + 1) + 0.5 * (er - 1) * (1 + 10 / v) ** (-ae * be)
        ao = 0.7287 * (e0 - 0.5 * (er + 1)) * (1 - math.exp(-0.179 * u))
        bo = 0.747 * er / (0.15 + er)
        co = bo - (bo - 0.207) * math.exp(-0.414 * u)
        do = 0.593 + 0.694 * math.exp(-0.562 * u)
        eo = (0.5 * (er + 1) + ao - e0) * math.exp(-co * g ** do) + e0
        Q1 = 0.8695 * u ** 0.194
        Q2 = 1 + 0.7519 * g + 0.189 * g ** 2.31
        Q3 = 0.1975 + (16.6 + (8.4 / g) ** 6) ** (-0.387) + math.log(g ** 10 / (1 + (g / 3.4) ** 10)) / 241
        Q4 = 2 * Q1 / Q2 / (math.exp(-g) * u ** Q3 + (2 - math.exp(-g)) * u ** (-Q3))
        Ze = ZL * math.sqrt(e0 / ee) / (1 - ZL / ETA0 * math.sqrt(e0) * Q4)
        Q5 = 1.794 + 1.14 * math.log(1 + 0.638 / (g + 0.517 * g ** 2.43))
        Q6 = 0.2305 + math.log(g ** 10 / (1 + (g / 5.8) ** 10)) / 281.3 + math.log(1 + 0.598 * g ** 1.154) / 5.1
        Q7 = (10 + 190 * g * g) / (1 + 82.3 * g ** 3)
        Q8 = math.exp(-6.5 - 0.95 * math.log(g) - (g / 0.15) ** 5)
        Q9 = math.log(Q7) * (Q8 + 1 / 16.5)
        Q10 = (Q2 * Q4 - Q5 * math.exp(math.log(u) * Q6 * u ** (-Q9))) / Q2
        Zo = ZL * math.sqrt(e0 / eo) / (1 - ZL / ETA0 * math.sqrt(e0) * Q10)
        return Ze, Zo, ee, eo

    if th <= 0:
        return core(u, g)
    # Толщина меди. Поправка Янсена (уширение) годится при s >> 2t, а у моста Ланге
    # на печатной плате s около 2t...3t, поэтому здесь физическая модель:
    # внешние кромки по Хаммерстаду-Йенсену (половина уширения одиночной линии),
    # между торцами соседних проводников плоский конденсатор в воздухе eps0*t/s,
    # в нечётной моде он входит с весом 2.
    Z1, _ = hj_single(u, er)
    f = lambda x: hj_single(x, er)[0] - hj_single(u, er, th)[0]
    try:
        du = brentq(f, u, u + 3 * th + 0.5) - u
    except ValueError:
        du = 0.0
    Ze, Zo, ee, eo = core(u + 0.5 * du, g)
    co_d = ETA0 * math.sqrt(eo) / Zo + 2 * th / g
    co_a = ETA0 / (Zo * math.sqrt(eo)) + 2 * th / g
    return Ze, ETA0 / math.sqrt(co_d * co_a), ee, co_d / co_a


def kj_inverse(Z0e, Z0o, er, th_abs=0.0, h=1.0, x0=(0.3, 0.2)):
    """(Z0e, Z0o) -> (w, s) по Киршнингу-Янсену. th_abs и h в одних единицах."""
    def fun(p):
        u, g = math.exp(p[0]), math.exp(p[1])
        try:
            Ze, Zo, _, _ = kj_coupled(u, g, er, th_abs / h)
        except (ValueError, OverflowError, ZeroDivisionError):
            return [1e3, 1e3]
        if not (math.isfinite(Ze) and math.isfinite(Zo)):
            return [1e3, 1e3]
        return [Ze / Z0e - 1, Zo / Z0o - 1]
    best = None
    for st in (x0, (0.1, 0.1), (0.05, 0.05), (0.5, 0.3), (0.2, 0.05)):
        sol = root(fun, [math.log(st[0]), math.log(st[1])], method='hybr')
        r = max(abs(v) for v in fun(sol.x))
        if r < 1e-6:
            best = sol.x
            break
    if best is None:
        return None
    return math.exp(best[0]) * h, math.exp(best[1]) * h


def kobayashi_eeff(f, u, h, er, e0):
    """Дисперсия одиночной линии по Кобаяси (1988). h в метрах."""
    fk = C0 * math.atan(er * math.sqrt((e0 - 1) / (er - e0))) / (2 * math.pi * h * math.sqrt(er - e0))
    f50 = fk / (0.75 + (0.75 - 0.332 / er ** 1.73) * u)
    m0 = 1 + 1 / (1 + math.sqrt(u)) + 0.32 * (1 / (1 + math.sqrt(u))) ** 3
    mc = 1 + 1.4 / (1 + u) * (0.15 - 0.235 * math.exp(-0.45 * f / f50)) if u <= 0.7 else 1.0
    m = min(m0 * mc, 2.32)
    return er - (er - e0) / (1 + (f / f50) ** m)


def stripline_coupled_exact(w, s, b, er):
    """Точное решение Кона для связанных полосковых линий нулевой толщины."""
    ke = math.tanh(math.pi * w / (2 * b)) * math.tanh(math.pi * (w + s) / (2 * b))
    ko = math.tanh(math.pi * w / (2 * b)) / math.tanh(math.pi * (w + s) / (2 * b))
    K = lambda k: ellipk(k * k)
    Ze = 30 * math.pi / math.sqrt(er) * K(math.sqrt(1 - ke * ke)) / K(ke)
    Zo = 30 * math.pi / math.sqrt(er) * K(math.sqrt(1 - ko * ko)) / K(ko)
    return Ze, Zo


# ----------------------------------------------------------------------------
# 3. Сеточный квазистатический расчёт гребёнки
# ----------------------------------------------------------------------------
def _geom(d0, L, r=1.3, dmax=None):
    d, tot, cur = [], 0.0, d0
    while tot < L * (1 - 1e-12):
        c = cur if dmax is None else min(cur, dmax)
        d.append(c)
        tot += c
        cur *= r
    d = np.array(d)
    return d * (L / tot)


def _graded(n, L, a=0.7):
    i = np.arange(n + 1) / n
    x = L * ((1 - a) * i + a * 0.5 * (1 - np.cos(np.pi * i)))
    return np.diff(x)


def fdm_modes(N, w, s, h, t, er, dens=1.0, cover=None, er_above=1.0, loss=False, mask=None):
    """N проводников шириной w с зазором s и толщиной t на подложке h, er.
    Пальцы соединены через один (группы A и B). Возвращает эквивалентные
    чётную и нечётную моды пары групп.
    cover: высота экрана над подложкой (для проверки на полосковой линии).
    mask: (eps, толщина над медью). Слой маски считается ровным: заполняет зазоры
    между пальцами и лежит поверх меди.
    Единицы длины любые, одинаковые. Если loss=True, длины в метрах."""
    nw = max(4, int(round(12 * dens)))
    ns = max(4, int(round(12 * dens)))
    nt = max(2, int(round(6 * dens))) if t > 0 else 0
    W = N * w + (N - 1) * s
    d0 = 0.037 * min(w, s) / dens
    side = 10 * h + 1.5 * W
    top = (cover - t) if cover is not None else 10 * h + 1.5 * W

    rg = 1 + 0.3 / dens
    dxl = _geom(d0, side, rg)[::-1]
    parts = [dxl]
    il, ir = [], []
    pos = len(dxl)
    for k in range(N):
        il.append(pos)
        parts.append(_graded(nw, w))
        pos += nw
        ir.append(pos)
        if k < N - 1:
            parts.append(_graded(ns, s))
            pos += ns
    parts.append(_geom(d0, side, rg))
    dx = np.concatenate(parts)
    dys = _geom(d0, h, rg, dmax=h / (8 * dens))[::-1]
    jh = len(dys)
    yparts = [dys]
    if nt:
        yparts.append(_graded(nt, t, a=0.5))
    jt = jh + nt
    jm = jt
    if mask is not None:
        nm = max(2, int(round(4 * dens)))
        yparts.append(_graded(nm, mask[1], a=0.3))
        jm = jt + nm
        top = top - mask[1]
    yparts.append(_geom(d0, top, rg))
    dy = np.concatenate(yparts)
    nx, ny = len(dx), len(dy)
    nn = (nx + 1) * (ny + 1)
    idx = np.arange(nn).reshape(nx + 1, ny + 1)

    dmask = np.zeros((nx + 1, ny + 1), bool)
    dmask[0, :] = dmask[-1, :] = True
    dmask[:, 0] = dmask[:, -1] = True
    fing = []
    for k in range(N):
        m = np.zeros((nx + 1, ny + 1), bool)
        m[il[k]:ir[k] + 1, jh:jt + 1] = True
        fing.append(m)
        dmask |= m
    free = ~dmask.ravel()
    sign = np.array([1.0 if k % 2 == 0 else -1.0 for k in range(N)])
    Ve = np.zeros((nx + 1, ny + 1))
    Vo = np.zeros((nx + 1, ny + 1))
    for k in range(N):
        Ve[fing[k]] = 1.0
        Vo[fing[k]] = sign[k]
    V = np.stack([Ve.ravel(), Vo.ravel()], axis=1)

    # длины поверхности, приходящиеся на узел (для потерь в металле)
    if loss:
        slen = np.zeros((nx + 1, ny + 1))
        dxn = np.zeros(nx + 1)
        dxn[1:-1] = 0.5 * (dx[:-1] + dx[1:])
        slen[1:-1, 0] = dxn[1:-1]
        for k in range(N):
            a, b = il[k], ir[k]
            lx = np.zeros(b - a + 1)
            lx[1:] += 0.5 * dx[a:b]
            lx[:-1] += 0.5 * dx[a:b]
            if nt:
                ly = np.zeros(jt - jh + 1)
                ly[1:] += 0.5 * dy[jh:jt]
                ly[:-1] += 0.5 * dy[jh:jt]
                slen[a:b + 1, jh] += lx
                slen[a:b + 1, jt] += lx
                slen[a, jh:jt + 1] += ly
                slen[b, jh:jt + 1] += ly
            else:
                slen[a:b + 1, jh] += 2 * lx

    def solve(eps_sub, eps_top):
        eps = np.full((nx, ny), eps_top, float)
        eps[:, :jh] = eps_sub
        if mask is not None and eps_sub != 1.0:
            eps[:, jh:jm] = mask[0]
        e_dy = eps * dy[None, :]
        cx = np.zeros((nx, ny + 1))
        cx[:, 1:] += e_dy
        cx[:, :-1] += e_dy
        cx /= (2 * dx[:, None])
        e_dx = eps * dx[:, None]
        cy = np.zeros((nx + 1, ny))
        cy[1:, :] += e_dx
        cy[:-1, :] += e_dx
        cy /= (2 * dy[None, :])
        n1x, n2x = idx[:-1, :].ravel(), idx[1:, :].ravel()
        n1y, n2y = idx[:, :-1].ravel(), idx[:, 1:].ravel()
        cxr, cyr = cx.ravel(), cy.ravel()
        rows = np.concatenate([n1x, n2x, n1x, n2x, n1y, n2y, n1y, n2y])
        cols = np.concatenate([n2x, n1x, n1x, n2x, n2y, n1y, n1y, n2y])
        vals = np.concatenate([-cxr, -cxr, cxr, cxr, -cyr, -cyr, cyr, cyr])
        A = sparse.csr_matrix((vals, (rows, cols)), shape=(nn, nn))
        Aff = A[free][:, free].tocsc()
        rhs = -(A[free][:, ~free] @ V[~free])
        lu = splu(Aff)
        phi = V.copy()
        phi[free] = lu.solve(rhs)
        q = A @ phi
        return q.reshape(nx + 1, ny + 1, 2)

    out = {}
    qd = solve(er, er_above)
    qa = solve(1.0, 1.0)
    grpA = np.zeros((nx + 1, ny + 1), bool)
    for k in range(0, N, 2):
        grpA |= fing[k]
    res = {}
    for m, name in ((0, 'e'), (1, 'o')):
        Cd = qd[:, :, m][grpA].sum()
        Ca = qa[:, :, m][grpA].sum()
        res['Z' + name] = ETA0 / math.sqrt(Cd * Ca)
        res['eps' + name] = Cd / Ca
        if loss:
            qq = qa[:, :, m]
            msk = slen > 0
            S = float((qq[msk] ** 2 / slen[msk]).sum())
            # alpha_c = Rs*G/Z, G в 1/м
            res['G' + name] = S / (4 * Ca * Ca)
            # доля потерь в земляном слое
            mg = np.zeros_like(msk)
            mg[:, 0] = True
            res['Gg' + name] = float((qq[mg & msk] ** 2 / slen[mg & msk]).sum()) / (4 * Ca * Ca)
    res['Z0'] = math.sqrt(res['Ze'] * res['Zo'])
    res['k'] = (res['Ze'] - res['Zo']) / (res['Ze'] + res['Zo'])
    res['CdB'] = -20 * math.log10(res['k']) if res['k'] > 1e-9 else 999.0
    res['nodes'] = nn
    return res


def fdm_rich(N, w, s, h, t, er, dens=1.5, loss=False, **kw):
    """Экстраполяция Ричардсона по двум сеткам (шаг сетки и шаг вдвое мельче).
    Погрешность сеточного решения здесь первого порядка по шагу (особенности поля
    на рёбрах), поэтому X = 2*X(мелкая) - X(грубая)."""
    a = fdm_modes(N, w, s, h, t, er, dens=dens, loss=loss, **kw)
    b = fdm_modes(N, w, s, h, t, er, dens=2 * dens, loss=loss, **kw)
    res = {}
    for key in b:
        if key in ('nodes', 'Z0', 'k', 'CdB'):
            continue
        res[key] = 2 * b[key] - a[key]
    res['Z0'] = math.sqrt(res['Ze'] * res['Zo'])
    res['k'] = (res['Ze'] - res['Zo']) / (res['Ze'] + res['Zo'])
    res['CdB'] = -20 * math.log10(res['k']) if res['k'] > 1e-9 else 999.0
    res['nodes'] = b['nodes']
    return res


def design_fdm(N, h, t, er, c_db, Z0=50.0, x0=None, dens=1.5, **kw):
    """Синтез (w, s) гребёнки из N пальцев сеточным расчётом."""
    if x0 is None:
        x0 = (0.1 * h, 0.08 * h)
    cache = {}

    def fun(p):
        w, s = math.exp(p[0]), math.exp(p[1])
        r = fdm_rich(N, w, s, h, t, er, dens=dens, **kw)
        cache['last'] = (w, s, r)
        return [r['Z0'] / Z0 - 1, (r['CdB'] - c_db) / 3.0]

    sol = root(fun, [math.log(x0[0]), math.log(x0[1])], method='hybr',
               options={'xtol': 1e-4, 'eps': 1e-2})
    w, s = math.exp(sol.x[0]), math.exp(sol.x[1])
    r = fdm_rich(N, w, s, h, t, er, dens=dens, **kw)
    ok = abs(r['Z0'] / Z0 - 1) < 2e-3 and abs(r['CdB'] - c_db) < 0.01
    return w, s, r, ok


def design_fixed_gap(N, h, t, er, s, Z0=50.0):
    """При заданном зазоре подобрать w под Z0. Возвращает (w, моды)."""
    f = lambda lw: fdm_rich(N, math.exp(lw), s, h, t, er)['Z0'] - Z0
    lo, hi = math.log(0.005 * h), math.log(3 * h)
    try:
        lw = brentq(f, lo, hi, xtol=2e-3)
    except ValueError:
        return None, None
    w = math.exp(lw)
    return w, fdm_rich(N, w, s, h, t, er)


# ----------------------------------------------------------------------------
# 4. Отклик идеального моста по чётной и нечётной модам, потери
# ----------------------------------------------------------------------------
def coupler_resp(f, Ze, Zo, ee, eo, L, ae=0.0, ao=0.0, Z0=50.0):
    """Четырёхполюсник связанных линий. ae, ao в Нп/м на частоте f (массивы или числа).
    Возвращает S11, S21 (прямой), S31 (связанный), S41 (развязанный)."""
    f = np.atleast_1d(np.asarray(f, float))
    k0 = 2 * np.pi * f / C0
    out = []
    for Z, e, a in ((Ze, ee, ae), (Zo, eo, ao)):
        g = a + 1j * k0 * np.sqrt(e)
        ch, sh = np.cosh(g * L), np.sinh(g * L)
        den = 2 * ch + (Z / Z0 + Z0 / Z) * sh
        out.append(((Z / Z0 - Z0 / Z) * sh / den, 2 / den))
    (Ge, Te), (Go, To) = out
    return (Ge + Go) / 2, (Te + To) / 2, (Ge - Go) / 2, (Te - To) / 2


def band_metrics(Ze, Zo, ee, eo, L, loss_fun=None, Z0=50.0):
    f = np.linspace(FLO, FHI, 77)
    if loss_fun is None:
        ae = ao = 0.0
    else:
        ae, ao = loss_fun(f)
    S11, S21, S31, S41 = coupler_resp(f, Ze, Zo, ee, eo, L, ae, ao, Z0)
    db = lambda x: 20 * np.log10(np.abs(x) + 1e-30)
    imb = db(S31) - db(S21)
    ph = np.degrees(np.angle(S31 / S21))
    i0 = int(np.argmin(np.abs(f - F0)))
    return {
        'imb_min_dB': float(imb.min()), 'imb_max_dB': float(imb.max()),
        'ph_dev_deg': float(np.max(np.abs(np.abs(ph) - 90))),
        'S11_max_dB': float(db(S11).max()), 'iso_min_dB': float(-db(S41).max()),
        'loss_f0_dB': float(-10 * np.log10(np.abs(S21[i0]) ** 2 + np.abs(S31[i0]) ** 2)),
        'loss_max_dB': float((-10 * np.log10(np.abs(S21) ** 2 + np.abs(S31) ** 2)).max()),
        'S31_f0_dB': float(db(S31)[i0]), 'S21_f0_dB': float(db(S21)[i0]),
    }


def rs_copper(f, sigma=5.8e7):
    return math.sqrt(math.pi * f * MU0 / sigma)


def alpha_d(f, er, eeff, tand):
    """Потери в диэлектрике, Нп/м."""
    return math.pi * f / C0 * er / math.sqrt(eeff) * (eeff - 1) / (er - 1) * tand


NP2DB = 8.685889638


def quarter_len(ee, eo, f0=F0):
    return C0 / (4 * f0 * 0.5 * (math.sqrt(ee) + math.sqrt(eo)))


def case_full(N, h_mm, t_um, er, c_db, x0=None):
    """Полный расчёт одного сочетания. Размеры на выходе в мм."""
    h, t = h_mm * 1e-3, t_um * 1e-6
    w, s, r, ok = design_fdm(N, h, t, er, c_db, x0=x0)
    rl = fdm_rich(N, w, s, h, t, er, loss=True)
    L = quarter_len(r['epse'], r['epso'])
    d = {'N': N, 'h_mm': h_mm, 't_um': t_um, 'er': er, 'C_dB': c_db, 'ok': bool(ok),
         'w_mm': w * 1e3, 's_mm': s * 1e3, 'W_mm': (N * w + (N - 1) * s) * 1e3,
         'L_mm': L * 1e3, 'Zee': r['Ze'], 'Zoe': r['Zo'], 'eps_e': r['epse'], 'eps_o': r['epso'],
         'Z0': r['Z0'], 'CdB_calc': r['CdB'], 'Ge': rl['Ge'], 'Go': rl['Go'],
         'Gge': rl['Gge'], 'Ggo': rl['Ggo']}
    w5, e5 = w50(h, er, t)
    d['w50_mm'] = w5 * 1e3
    d['eps50'] = e5
    # идеальный отклик без потерь
    d['ideal'] = band_metrics(r['Ze'], r['Zo'], r['epse'], r['epso'], L)
    # потери
    d['loss'] = {}
    for tand in (0.02, 0.025, 0.03):
        for kr in (1.0, 2.0):
            def lf(f, tand=tand, kr=kr):
                rs = np.sqrt(np.pi * f * MU0 / 5.8e7) * kr
                ae = rs * rl['Ge'] / r['Ze'] + np.pi * f / C0 * er / math.sqrt(r['epse']) * (r['epse'] - 1) / (er - 1) * tand
                ao = rs * rl['Go'] / r['Zo'] + np.pi * f / C0 * er / math.sqrt(r['epso']) * (r['epso'] - 1) / (er - 1) * tand
                return ae, ao
            m = band_metrics(r['Ze'], r['Zo'], r['epse'], r['epso'], L, lf)
            d['loss']['tand%.3f_kr%.0f' % (tand, kr)] = {'loss_f0_dB': m['loss_f0_dB'], 'loss_max_dB': m['loss_max_dB']}
    rs = rs_copper(F0)
    d['alpha_c_e_dBmm'] = rs * rl['Ge'] / r['Ze'] * NP2DB * 1e-3
    d['alpha_c_o_dBmm'] = rs * rl['Go'] / r['Zo'] * NP2DB * 1e-3
    d['alpha_d_e_dBmm_tand002'] = alpha_d(F0, er, r['epse'], 0.02) * NP2DB * 1e-3
    d['alpha_d_o_dBmm_tand002'] = alpha_d(F0, er, r['epso'], 0.02) * NP2DB * 1e-3
    return d


# ----------------------------------------------------------------------------
# 5. Пределы по толщине подложки
# ----------------------------------------------------------------------------
def substrate_limits(h_mm, er, f=FHI, t_um=35):
    h = h_mm * 1e-3
    w5, e5 = w50(h, er, t_um * 1e-6)
    lam0 = C0 / f
    f_te1 = C0 / (4 * h * math.sqrt(er - 1))
    f_tm0 = C0 * math.atan(er) / (math.pi * h * math.sqrt(2 * (er - 1)))
    f_tr = C0 / (math.sqrt(er) * (2 * w5 + 0.8 * h))
    ef = kobayashi_eeff(f, w5 / h, h, er, e5)
    F = (ef + 1) / ef - (ef - 1) ** 2 / (2 * ef ** 1.5) * math.log((math.sqrt(ef) + 1) / (math.sqrt(ef) - 1))
    prad = 60 * (2 * math.pi * h / lam0) ** 2 * F / 50.0
    return {'h_mm': h_mm, 'er': er, 'w50_mm': w5 * 1e3, 'eps50_static': e5, 'eps50_f': ef,
            'disp_pct': (math.sqrt(ef / e5) - 1) * 100, 'h_over_lam_d': h * math.sqrt(er) / lam0,
            'f_TE1_GHz': f_te1 / 1e9, 'f_TM0_GHz': f_tm0 / 1e9, 'f_transv_GHz': f_tr / 1e9,
            'open_rad_frac': prad,
            'L4_mm': C0 / (4 * F0 * math.sqrt(e5)) * 1e3}


# ----------------------------------------------------------------------------
# Проверки
# ----------------------------------------------------------------------------
def run_tests():
    P = print
    P('== 1. Прессер, N = 4, 3 дБ, 50 Ом (ожидается около 176 и 52,6 Ом)')
    k3 = 1 / math.sqrt(2)
    for N in (2, 4, 6, 8):
        Ze, Zo = presser(50, k3, N)
        Z0, k, Zee, Zoe = ou_forward(Ze, Zo, N)
        P('  N=%d  Z0e=%.2f  Z0o=%.2f   обратно по Оу: Z0=%.4f  C=%.4f дБ  (экв. Zee=%.1f Zoe=%.2f)'
          % (N, Ze, Zo, Z0, -20 * math.log10(k), Zee, Zoe))
    P('== 2. Одиночная линия. Хаммерстад-Йенсен против сетки (t = 0)')
    for er, u in ((9.9, 0.95), (4.4, 1.91), (2.2, 3.08), (4.3, 0.2), (9.9, 0.1)):
        Z, e = hj_single(u, er)
        r = fdm_rich(1, u, u, 1.0, 0.0, er)  # N=1: одна линия, «зазор» не используется
        P('  er=%.1f u=%.2f  ХЙ: Z=%.2f e=%.3f   сетка: Z=%.2f e=%.3f   разница Z %.2f %%'
          % (er, u, Z, e, r['Ze'], r['epse'], (r['Ze'] / Z - 1) * 100))
    P('== 3. Связанные полосковые линии. Точное решение Кона против сетки')
    for w, s in ((0.5, 0.1), (0.2, 0.05), (0.1, 0.05), (0.07, 0.03)):
        Ze, Zo = stripline_coupled_exact(w, s, 1.0, 4.3)
        r = fdm_modes(2, w, s, 0.5, 0.0, 4.3, cover=0.5, er_above=4.3, dens=3.0)
        P('  w/b=%.2f s/b=%.2f  Кон: Ze=%.2f Zo=%.2f   одна сетка: Ze=%.2f Zo=%.2f  (%.2f %%, %.2f %%)'
          % (w, s, Ze, Zo, r['Ze'], r['Zo'], (r['Ze'] / Ze - 1) * 100, (r['Zo'] / Zo - 1) * 100))
        r = fdm_rich(2, w, s, 0.5, 0.0, 4.3, cover=0.5, er_above=4.3)
        P('  %s с экстраполяцией: Ze=%.2f Zo=%.2f  (%.2f %%, %.2f %%)'
          % (' ' * 44, r['Ze'], r['Zo'], (r['Ze'] / Ze - 1) * 100, (r['Zo'] / Zo - 1) * 100))
    P('== 4. Пара микрополосков. Киршнинг-Янсен против сетки (t = 0)')
    for er, u, g in ((9.9, 1.0, 0.2), (9.9, 0.5, 0.1), (9.9, 0.2, 0.1), (9.9, 0.1, 0.07),
                     (4.3, 1.0, 0.1), (4.3, 0.3, 0.1), (4.3, 0.1, 0.05), (4.3, 0.06, 0.04)):
        a = kj_coupled(u, g, er)
        r = fdm_rich(2, u, g, 1.0, 0.0, er)
        P('  er=%.1f u=%.2f g=%.2f  КЯ: Ze=%.1f Zo=%.1f ee=%.2f eo=%.2f   сетка: Ze=%.1f Zo=%.1f ee=%.2f eo=%.2f'
          % (er, u, g, a[0], a[1], a[2], a[3], r['Ze'], r['Zo'], r['epse'], r['epso']))
    P('== 5. Мост Ланге на оксиде алюминия er 9,9, N = 4, 3 дБ (ожидается w/h 0,07-0,11, s/h 0,05-0,08)')
    Ze, Zo = presser(50, k3, 4)
    ws = kj_inverse(Ze, Zo, 9.9)
    P('  Прессер + Киршнинг-Янсен: w/h=%.4f s/h=%.4f' % ws)

    def f2(p):
        r = fdm_rich(2, math.exp(p[0]), math.exp(p[1]), 1.0, 0.0, 9.9)
        return [r['Ze'] / Ze - 1, r['Zo'] / Zo - 1]
    sol = root(f2, [math.log(ws[0]), math.log(ws[1])], options={'xtol': 1e-4, 'eps': 1e-2})
    P('  Прессер + сетка (пара):   w/h=%.4f s/h=%.4f' % (math.exp(sol.x[0]), math.exp(sol.x[1])))
    w, s, r, ok = design_fdm(4, 1.0, 0.0, 9.9, 3.0103, x0=ws)
    P('  сетка, вся гребёнка:      w/h=%.4f s/h=%.4f  (Zee=%.1f Zoe=%.2f ee=%.2f eo=%.2f) ok=%s'
      % (w, s, r['Ze'], r['Zo'], r['epse'], r['epso'], ok))
    w, s, r, ok = design_fdm(4, 0.635, 0.005, 9.9, 3.0103, x0=(ws[0] * 0.635, ws[1] * 0.635))
    P('  то же, h=0,635 мм, t=5 мкм: w=%.1f мкм s=%.1f мкм' % (w * 1e3, s * 1e3))
    P('== 6. Сходимость сетки на рабочем случае FR4 (er 4,35, h 0,8, t 35 мкм, N 4, w 0,1, s 0,1)')
    for dens in (1.0, 2.0, 4.0, 6.0, -1.5, -2.0):
        t0 = time.time()
        r = fdm_modes(4, 0.1, 0.1, 0.8, 0.035, 4.35, dens=dens) if dens > 0 else fdm_rich(4, 0.1, 0.1, 0.8, 0.035, 4.35, dens=-dens)
        P('  плотность %.1f (минус значит экстраполяция): Zee=%.2f Zoe=%.2f ee=%.3f eo=%.3f Z0=%.2f C=%.3f дБ  узлов %d  %.2f с'
          % (dens, r['Ze'], r['Zo'], r['epse'], r['epso'], r['Z0'], r['CdB'], r['nodes'], time.time() - t0))
    P('== 7. Толщина меди. Киршнинг-Янсен с торцевым конденсатором против сетки (er 4,35, h 1,0)')
    for w, s, t in ((0.15, 0.1, 0.035), (0.1, 0.1, 0.035), (0.1, 0.075, 0.05)):
        a = kj_coupled(w, s, 4.35, t)
        r = fdm_rich(2, w, s, 1.0, t, 4.35)
        P('  w=%.3f s=%.3f t=%.3f  КЯ: Ze=%.1f Zo=%.1f   сетка: Ze=%.1f Zo=%.1f ee=%.2f eo=%.2f'
          % (w, s, t, a[0], a[1], r['Ze'], r['Zo'], r['epse'], r['epso']))


# ----------------------------------------------------------------------------
# Таблицы
# ----------------------------------------------------------------------------
H_SET = (0.5, 0.8, 1.0, 1.5, 2.0)
T_SET = (35, 50)
N_SET = (4, 6, 8)
ER_SET = (4.2, 4.35, 4.5)
C_SET = (3.0103, 2.9, 2.8)


def log_progress(msg):
    try:
        with open(os.path.join(HERE, 'progress.log'), 'a', encoding='utf-8') as fh:
            fh.write('%s %s\n' % (time.strftime('%H:%M'), msg))
    except OSError:
        pass


def _group_run(args):
    er, c = args
    res = []
    prev = {}
    for N in N_SET:
        for t in T_SET:
            for h in H_SET:
                x0 = None
                if (N, t) in prev:
                    x0 = (prev[(N, t)][0] * h * 1e-3, prev[(N, t)][1] * h * 1e-3)
                try:
                    d = case_full(N, h, t, er, c, x0=x0)
                except Exception as e:  # noqa
                    d = {'N': N, 'h_mm': h, 't_um': t, 'er': er, 'C_dB': c, 'ok': False, 'error': repr(e)}
                if d.get('ok'):
                    prev[(N, t)] = (d['w_mm'] / h, d['s_mm'] / h)
                    Ze, Zo = presser(50, k_of_db(c), N)
                    a = kj_inverse(Ze, Zo, er, t * 1e-3, h, x0=(d['w_mm'] / h, d['s_mm'] / h))
                    d['kj_w_mm'], d['kj_s_mm'] = (a if a else (None, None))
                res.append(d)
    return res


def _gap_run(args):
    s_mm, N = args
    er = 4.35
    res = []
    for t in T_SET:
        for h in H_SET:
            w, r = design_fixed_gap(N, h * 1e-3, t * 1e-6, er, s_mm * 1e-3)
            if w is None:
                res.append({'s_mm': s_mm, 'N': N, 't_um': t, 'h_mm': h, 'er': er, 'ok': False})
                continue
            L = quarter_len(r['epse'], r['epso'])
            res.append({'s_mm': s_mm, 'N': N, 't_um': t, 'h_mm': h, 'er': er, 'ok': True,
                        'w_mm': w * 1e3, 'CdB': r['CdB'], 'Zee': r['Ze'], 'Zoe': r['Zo'],
                        'eps_e': r['epse'], 'eps_o': r['epso'], 'L_mm': L * 1e3,
                        'W_mm': (N * w + (N - 1) * s_mm * 1e-3) * 1e3})
    return res


def run_table():
    t_start = time.time()
    out = {'meta': {'f0_GHz': F0 / 1e9, 'band_GHz': [FLO / 1e9, FHI / 1e9], 'Z0': 50,
                    'method': 'сеточный квазистатический расчёт всей гребёнки, пальцы соединены через один'},
           'presser': [], 'analytic': [], 'synth': [], 'fixed_gap': [], 'limits': [], 'line50': []}
    # 1. Прессер
    for c in (3.0103, 2.9, 2.8, 2.7):
        for N in (2, 4, 6, 8):
            Ze, Zo = presser(50, k_of_db(c), N)
            out['presser'].append({'C_dB': c, 'N': N, 'Z0e': Ze, 'Z0o': Zo})
    # 5. пределы
    for er in ER_SET:
        for h in H_SET:
            out['limits'].append(substrate_limits(h, er))
    # линия 50 Ом, потери
    for h in H_SET:
        for t in T_SET:
            er = 4.35
            w5, e5 = w50(h * 1e-3, er, t * 1e-6)
            r = fdm_rich(1, w5, w5, h * 1e-3, t * 1e-6, er, loss=True)
            # для одной линии мощность вдвое меньше, чем у пары, отсюда множитель 2
            ac = 2 * rs_copper(F0) * r['Ge'] / r['Ze'] * NP2DB * 1e-2
            ad = alpha_d(F0, er, r['epse'], 0.02) * NP2DB * 1e-2
            out['line50'].append({'h_mm': h, 't_um': t, 'er': er, 'w50_mm': w5 * 1e3, 'Z_fdm': r['Ze'],
                                  'eps_fdm': r['epse'], 'eps_hj': e5,
                                  'alpha_c_dBcm': ac, 'alpha_d_dBcm_tand002': ad})
    # 3. синтез (три процесса, по группам eps и связи)
    import multiprocessing as mp
    groups = [(er, c) for er in ER_SET for c in C_SET]
    total = len(groups) * len(H_SET) * len(T_SET) * len(N_SET)
    done = 0
    with mp.Pool(3) as pool:
        for res in pool.imap_unordered(_group_run, groups):
            out['synth'].extend(res)
            done += len(res)
            el = time.time() - t_start
            log_progress('синтез: сеточный расчёт таблицы размеров, готово %d из %d сочетаний / CST не занят / осталось около %d мин'
                         % (done, total, int(el / done * (total - done) / 60) + 1))
            print('group done', done, total, round(el), flush=True)
            with open(os.path.join(HERE, 'synth.json'), 'w', encoding='utf-8') as fh:
                json.dump(out, fh, ensure_ascii=False, indent=1)
    out['synth'].sort(key=lambda d: (d['er'], -d['C_dB'], d['N'], d['t_um'], d['h_mm']))
    # достижимая связь при заданном зазоре
    with mp.Pool(3) as pool:
        for res in pool.imap(_gap_run, [(sg, N) for sg in (0.15, 0.1, 0.075) for N in N_SET]):
            out['fixed_gap'].extend(res)
            print('gap group done', len(out['fixed_gap']), flush=True)
    out['meta']['elapsed_s'] = time.time() - t_start
    with open(os.path.join(HERE, 'synth.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    log_progress('синтез: таблица размеров посчитана (%d сочетаний), числа в synth.json / CST не занят / осталось оформить synth.md, около 10 мин' % total)


H_REAL = (0.51, 0.71, 0.764, 0.964, 1.164, 1.464)
T_REAL = 45


def _real_run(args):
    N, h = args
    er = 4.35
    out = {}
    try:
        out['synth'] = case_full(N, h, T_REAL, er, 2.9)
    except Exception as e:  # noqa
        out['synth'] = {'N': N, 'h_mm': h, 't_um': T_REAL, 'er': er, 'C_dB': 2.9, 'ok': False, 'error': repr(e)}
    out['gap'] = []
    for s_mm in (0.125, 0.1, 0.075):
        w, r = design_fixed_gap(N, h * 1e-3, T_REAL * 1e-6, er, s_mm * 1e-3)
        if w is None:
            out['gap'].append({'s_mm': s_mm, 'N': N, 't_um': T_REAL, 'h_mm': h, 'er': er, 'ok': False})
        else:
            L = quarter_len(r['epse'], r['epso'])
            m = band_metrics(r['Ze'], r['Zo'], r['epse'], r['epso'], L)
            out['gap'].append({'s_mm': s_mm, 'N': N, 't_um': T_REAL, 'h_mm': h, 'er': er, 'ok': True,
                               'w_mm': w * 1e3, 'CdB': r['CdB'], 'Zee': r['Ze'], 'Zoe': r['Zo'],
                               'eps_e': r['epse'], 'eps_o': r['epso'], 'L_mm': L * 1e3,
                               'W_mm': (N * w + (N - 1) * s_mm * 1e-3) * 1e3, 'ideal': m})
    return out


def run_real():
    """Реальные толщины ядер завода и медь 45 мкм (фольга 18 после гальваники)."""
    import multiprocessing as mp
    res = {'synth': [], 'gap': [], 'limits': [substrate_limits(h, 4.35, t_um=T_REAL) for h in H_REAL]}
    with mp.Pool(3) as pool:
        for o in pool.imap(_real_run, [(N, h) for N in (4, 6) for h in H_REAL]):
            res['synth'].append(o['synth'])
            res['gap'].extend(o['gap'])
            print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in o['synth'].items() if not isinstance(v, dict)}, ensure_ascii=False), flush=True)
    with open(os.path.join(HERE, 'results', 'synth_real.json'), 'w', encoding='utf-8') as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'test'
    if cmd == 'test':
        run_tests()
    elif cmd == 'table':
        run_table()
    elif cmd == 'real':
        run_real()
    elif cmd == 'md':
        import synth_md
        synth_md.write_md()
