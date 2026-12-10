# -*- coding: utf-8 -*-
"""Серия V: просторный колпак PETG (внутри 120x120 до z 35, стенка 2) + воротник 80; вариант с юбкой PETG 20 мм от r 80
до 125 на дне 2 мм (одна печатная деталь 250x250 с колпаком). Только окружение, медь задаётся retune.py."""
import sys, copy
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
from gen_a import collar
from gen_s import cap, PETG


def skirt3(t, rin, out=125.0, ci=62.0, floor=2.0, m=PETG):
    return [{"brick": [-out, out, -out, out, 0.0, floor], "g": "floor", "mat": m},
            {"brick": [-ci, ci, -ci, ci, -0.01, floor + 0.01], "g": "floor", "mat": m, "cut": 1},
            {"brick": [-out, out, -out, out, floor, t], "g": "skirt", "mat": m},
            {"brick": [-rin, rin, -rin, rin, floor - 0.01, t + 0.01], "g": "skirt", "mat": m, "cut": 1}]


def XB_C35COL():
    return cap(ci=60.0, zin=35.0) + collar(80)


def XB_C35SK():
    return cap(ci=60.0, zin=35.0) + skirt3(20.0, 80.0) + collar(80)


def stops(r=3.0, z1=17.5, z2=35.0, at=46.0, m=PETG):
    """Упоры прижима (вариант крепления б): 4 цилиндра PETG от крыши колпака (z 35) до верха головок винтов стоек 14
    (z 17,5) над стойками (±46, ±46). Отдельная группа: вырез колпака их не съедает, в изделии печатаются с колпаком."""
    return [{"cyl": [sx * at, sy * at, r, 0.0, z1, z2], "g": "stop", "mat": m} for sx in (-1, 1) for sy in (-1, 1)]


def XB_C35ST(r=3.0, m=PETG):
    return cap(ci=60.0, zin=35.0, m=m) + stops(r=r, m=m) + skirt3(20.0, 80.0, m=m) + collar(80)


PU = {"eps": 3.5, "tand": 0.05}      # полиуретан самоклеящегося бампера (оценка с запасом по потерям)


def stops_b(r=4.0, hb=1.8, z1=17.5, z2=35.0, at=46.0, m=PETG, mpu=None):
    """Упоры с покупным бампером ⌀8: бампер (полиуретан, сжатый до hb) на головке винта стойки 14, выше упор PETG."""
    J = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            J.append({"cyl": [sx * at, sy * at, r, 0.0, z1 + hb, z2], "g": "stop", "mat": m})
            J.append({"cyl": [sx * at, sy * at, r, 0.0, z1, z1 + hb], "g": "bump%d%d" % ((sx + 1) // 2, (sy + 1) // 2),
                      "mat": mpu or PU})
    return J


def shift_xy(items, dx):
    """Сдвиг тел по x на dx (brick и cyl)."""
    out = copy.deepcopy(items)
    for it in out:
        if "brick" in it:
            it["brick"][0] += dx; it["brick"][1] += dx
        else:
            it["cyl"][0] += dx
    return out


def XB_C35SB(m=PETG, dx=0.0, g=10.0, zf=0.0, hb=1.8, mpu=None, z1=17.5):
    """Колпак с упорами и бамперами + юбка + воротник; допуски: m (PETG), dx (сдвиг колпака с юбкой и упорами),
    g (зазор воротника), zf (воротник без контакта), hb (сжатие бампера = положение торца упора), mpu (бампер)."""
    body = cap(ci=60.0, zin=35.0, m=m) + stops_b(m=m, hb=hb, mpu=mpu, z1=z1) + skirt3(20.0, 80.0, m=m)
    return shift_xy(body, dx) + collar(80, g=g, zf=zf)


def frame(win=50.3, out=59.8, h=2.0, m=PETG):
    """Рамка установки PETG на грани вокруг нижней платы (окно 100,6, наружу 119,6 в колпак 120): стенки колпака
    центрируют рамку, рамка - антенну под упоры."""
    return [{"brick": [-out, out, -out, out, 0.0, h], "g": "frame", "mat": m},
            {"brick": [-win, win, -win, win, -0.01, h + 0.01], "g": "frame", "mat": m, "cut": 1}]


def XB_C35SF(m=PETG, dx=0.0, g=10.0, zf=0.0, hb=1.9, mpu=None, z1=17.5, fr=True, col=True, msk=None):
    """Исполнение после проверки 09.12: упоры ⌀10, торец 19,4, бамперы ⌀10×3 (в модели от головки 17,5 до 19,4),
    рамка установки. Допуски как XB_C35SB."""
    sk = skirt3(20.0, 80.0, m=m)
    if msk:                                  # юбка с неполным заполнением: стенка 18 мм с ε msk, дно 2 мм сплошное
        sk = [dict(it, mat=msk) if it["g"] == "skirt" else it for it in sk]
    body = cap(ci=60.0, zin=35.0, m=m) + stops_b(r=5.0, m=m, hb=hb, mpu=mpu, z1=z1) + sk
    return shift_xy(body, dx) + (frame(m=m) if fr else []) + (collar(80, g=g, zf=zf) if col else [])


PETG50 = {"eps": 1.8, "tand": 0.006}        # заполнение около 50 % (оценка, как в серии S)


def XB_C35SH(**kw):
    """Без воротника, юбка 50 % заполнения (09.12)."""
    kw.setdefault("msk", PETG50)
    return XB_C35SF(col=False, **kw)


def XB_C35SN(**kw):
    """Без воротника (09.12: у заказчика только платы, печать и покупные детали)."""
    return XB_C35SF(col=False, **kw)
