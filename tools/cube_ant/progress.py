# -*- coding: utf-8 -*-
"""Сводка хода разведки антенны на кубе: по приставкам тегов число готовых, упавших, стоящих в очереди вариантов
и лучший вариант по наибольшему из K_стU в B8 и B3. Только чтение файлов (runs/, claims/, q.json, qopt.json).
  python progress.py [приставка1,приставка2,...]"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
PREF = (sys.argv[1].split(",") if len(sys.argv) > 1 else ["PH_", "PI_", "PC_"])


def fnum(v, nd=2):
    try:
        return ("%." + str(nd) + "f") % float(v)
    except (TypeError, ValueError):
        return "?"


def queued():
    tags = []
    for name in ("q.json", "qopt.json"):
        p = ROOT / name
        try:
            tags += [j[0] for j in json.load(open(p, encoding="utf-8"))] if p.exists() else []
        except Exception:
            pass
    return tags


NAMES = {"PH_": "Печатная шляпа на верхней плате", "PI_": "Печатная IFA у кромки грани",
         "PC_": "Печатная площадка связи и печатная согласующая цепь",
         "NT_": "Шляпа на всю грань со щелями под B3", "T2_": "Два яруса на одном штыре",
         "LB_": "Шляпа B8 и резонатор B3 у ввода",
         "TR_": "Шляпа с малой шляпой B3 за щелью с ловушками",
         "T3_": "Два яруса с заземлением центра в B3",
         "F7_": "Два яруса, 17 мм, двойная настройка",
         "F9_": "Два яруса, выше, одиночная настройка",
         "R3_": "Куб 300: два яруса, запас для серии",
         "L3_": "Куб 300: два яруса, наименьшая высота",
         "M3_": "Куб 300: две ветви на одном вводе",
         "S1_": "Куб 300, односторонние платы: запас", "S2_": "Куб 300, односторонние платы: наименьшая высота",
         "U1_": "Устойчивый B3: сильные LC-перемычки", "U2_": "Устойчивый B3: две ветви ввода",
         "U3_": "Устойчивый B3: подстроечная гребёнка",
         "D1_": "Двусторонний двойник лучшего одностороннего",
         "F1_": "Перенастройка по частотному решателю (сборки проектов)",
         "G1_": "Квадратные зазоры с линиями сетки внутри"}
STATE = ROOT / "topo" / "_drawn.json"


def h_full(m):
    """Полная высота над гранью: верх металла (h_ant) или верх самой высокой платы, если она выше металла."""
    p = m.get("params") or {}
    h = float(m.get("h_ant") or 99)
    zt = float(p.get("g_air", 0) or 0) + float(p.get("t_p", 1.5) or 0)
    for s in p.get("slabs") or []:
        try:
            h = max(h, zt + float(s["h"]) + float(s["t"]))
        except (KeyError, TypeError, ValueError):
            pass
    return h


def draw_new(tag, m):
    """Рисунок топологии для нового лучшего варианта (один раз на тег); возвращает путь или None."""
    try:
        st = json.load(open(STATE, encoding="utf-8")) if STATE.exists() else {}
    except Exception:
        st = {}
    mt = (ROOT / "runs" / tag / "metrics.json").stat().st_mtime
    if st.get(tag) == mt:
        return None
    try:
        import topo
        pr = tag.split("_")[0] + "_"
        desc = (m.get("params") or {}).get("desc")
        ttl = NAMES.get(pr, "Вариант") + (": " + desc if desc else "") + ", высота %s мм" % fnum(h_full(m), 1)
        p = topo.draw(tag, ROOT / "topo", ttl.replace(".", ","))
    except Exception as e:
        return "ошибка рисунка %s: %r" % (tag, e)
    st[tag] = mt
    STATE.parent.mkdir(exist_ok=True)
    json.dump(st, open(STATE, "w", encoding="utf-8"))
    return str(p)


qtags = queued()
out = [time.strftime("%H:%M") + " ход разведки"]
pics = []
for pr in PREF:
    done, err, best = [], [], None
    for d in sorted((ROOT / "runs").glob(pr + "*")):
        if (d / "metrics.json").exists():
            try:
                m = json.load(open(d / "metrics.json", encoding="utf-8"))
            except Exception:
                continue
            done.append(((d / "metrics.json").stat().st_mtime, d.name))
            K = m.get("K") or {}
            k8, k3 = K.get("B8"), K.get("B3")
            if k8 is None or k3 is None:
                continue
            import math
            Qd = m.get("Q") or {}
            qmax = max(float(Qd.get("B8") or 1e9), float(Qd.get("B3") or 1e9))
            # самый перспективный: наименьшая высота среди вариантов с Q ≤ 12,6 в обеих полосах (хватает одного
            # печатного резонатора согласования), иначе наименьшая из двух Q; при равенстве - лучший K_стU
            kk = math.log(max(k8, 1.0)) + math.log(max(k3, 1.0))
            ok15 = 0 if max(k8, k3) <= 1.5 else 1
            score = (ok15, 0, round(h_full(m), 1), kk) if ok15 == 0 else (
                (1, 0, round(h_full(m), 1), qmax, kk) if qmax <= 12.6 else (1, 1, qmax, kk, 0))
            if best is None or score < best[0]:
                best = (score, d.name, m)
        elif (d / "error.txt").exists():
            err.append(d.name)
    wait = [t for t in qtags if t.startswith(pr) and not (ROOT / "runs" / t / "metrics.json").exists()
            and not (ROOT / "runs" / t / "error.txt").exists()]
    run = [t for t in wait if (ROOT / "claims" / t).exists()]
    s = "%s: готово %d, ошибок %d, считается %d, в очереди %d" % (pr, len(done), len(err), len(run), len(wait) - len(run))
    if best:
        sc, tag, m = best
        Q = m.get("Q") or {}
        eff = m.get("eff") or {}
        e8 = (eff.get("0.920") or [None, None])[1]
        e3 = (eff.get("1.795") or [None, None])[1]
        s += "; лучший %s: h %s мм (с платой), K_стU %s / %s, Q %s / %s, КПД полн %s / %s %%" % (
            tag, fnum(h_full(m), 1), fnum((m.get("K") or {}).get("B8")), fnum((m.get("K") or {}).get("B3")),
            fnum(Q.get("B8"), 1), fnum(Q.get("B3"), 1),
            fnum(100 * e8 if e8 is not None else None, 0), fnum(100 * e3 if e3 is not None else None, 0))
    if done:
        s += "; последний %s (%s)" % (max(done)[1], time.strftime("%H:%M", time.localtime(max(done)[0])))
    out.append(s)
    if best and "--pics" in sys.argv:
        p = draw_new(best[1], best[2])
        if p:
            pics.append(p)
txt = "\n".join(out).replace(".", ",")
if pics:
    txt += "\nНОВЫЕ РИСУНКИ: " + " | ".join(pics)
print(txt, flush=True)
