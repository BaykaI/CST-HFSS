# -*- coding: utf-8 -*-
r"""Реальный стек под нижней платой (ключ params "film") для генераторов пакета антенны B8 + B3 на ящике (cube_ant).

cubelib не даёт задать диэлектрик ниже верха нижней платы, поэтому нижняя плата FR4 и прокладка из полиимида под
ней считаются одним эквивалентным слоем: t_p = t_board + t, g_air = 0, eps и tand слоя по последовательному
соединению слоёв (та же ёмкость на единицу площади, это точно для поля, нормального к плате):
    eps  = (t_board + t) / (t_board / eps_board + t / eps_film)
    tand = (t_board / eps_board * tand_board + t / eps_film * tand_film) / (t_board / eps_board + t / eps_film)
Чтобы пакет изготавливал не слой 0,6 мм, а плату и прокладку, в params записывается реальный стек:
    "film": {"t": 0.1, "eps": 3.4, "tand": 0.004, "merged": true, "t_board": 0.5, "eps_board": 4.4, "tand_board": 0.02}
t, eps, tand - прокладка (поз. 10 сборочного чертежа), t_board, eps_board, tand_board - FR4 нижней платы,
merged = true - в модели они одним слоем (другого вида генераторы не знают). Необязательный ключ "mat" - материал
прокладки словом (по умолчанию «полиимид»).
По этому описанию gen_pcb, gen_drw и gen_doc изготавливают нижнюю плату t_board и прокладку t, gen_cst строит модель
как посчитано (один слой) и объясняет это в README, make_package_cube сверяет. cubelib.prepare ключа film не знает:
его убирает for_cubelib(P).

Утилита для готовой папки расчёта:
    "C:\Program Files\CST Studio Suite 2026\Python\python.exe" -B set_film.py <тег> [ключи]
Ключи    --t 0.1 --eps 3.4 --tand 0.004 --t-board 0.5 --eps-board 4.4 --tand-board 0.02   стек (по умолчанию эти)
         --check    только сверить описание (заданное ключами или уже записанное) с моделью, файл не меняется
         --remove   убрать ключ film
Пишет только params.film в runs\<тег>\metrics.json (остальное побайтно как было), копия прежнего файла в
pkg\work\<тег>\set_film\metrics_<дата_время>.json, запись о правке runs\<тег>\set_film.txt. Описание сверяется с
моделью (problems): g_air = 0, t_p = t_board + t, eps и tand слоя по формулам (до округления расчёта), у плат шляпы и
диска свои eps и tand в slabs (иначе cubelib дал бы им ε слоя). Если не сходится, файл не меняется, код выхода 1.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent                    # C:\WORK\cube_ant\pkg
ROOT = HERE.parent
RUNS = ROOT / "runs"
KEY = "film"
DEF = dict(t=0.1, eps=3.4, tand=0.004, merged=True, t_board=0.5, eps_board=4.4, tand_board=0.02)
NUM = ("t", "eps", "tand", "t_board", "eps_board", "tand_board")
MAT = "полиимид"
TOL_T, TOL_EPS, TOL_TAND = 1e-6, 5e-4, 5e-5               # мм; ε и tgδ слоя до округления build_fr (4 и 5 знаков)


def equivalent(t_board, eps_board, tand_board, t, eps, tand):
    """Один слой с той же ёмкостью на единицу площади, что у платы и прокладки подряд: (t, ε, tgδ)."""
    s = t_board / eps_board + t / eps
    return t_board + t, (t_board + t) / s, (t_board / eps_board * tand_board + t / eps * tand) / s


def normalize(f):
    """Описание film (dict) -> dict с числами и merged; ошибка описания - ValueError."""
    if not isinstance(f, dict):
        raise ValueError("params.film должен быть словарём, а не %r" % type(f).__name__)
    miss = [k for k in NUM + ("merged",) if k not in f]
    if miss:
        raise ValueError("в params.film нет %s" % ", ".join(miss))
    extra = [k for k in f if k not in NUM + ("merged", "mat")]
    if extra:
        raise ValueError("в params.film неизвестные ключи %s" % ", ".join(sorted(extra)))
    out = {k: float(f[k]) for k in NUM}
    for k in NUM:
        if not out[k] > 0 and not (k.startswith("tand") and out[k] == 0):
            raise ValueError("params.film.%s должно быть больше 0, а не %r" % (k, f[k]))
    out["merged"] = bool(f["merged"])
    out["mat"] = str(f.get("mat") or MAT)
    return out


def problems(P, f=None):
    """Чем описание film (f или P["film"]) не сходится с моделью params P: [] если сходится."""
    try:
        F = normalize(P.get(KEY) if f is None else f)
    except ValueError as e:
        return [str(e)]
    out = []
    if not F["merged"]:
        out.append("film.merged = false генераторы не знают: в cubelib нет отдельного слоя под нижней платой, а воздух "
                   "g_air под ней описывается без ключа film")
        return out
    tp, ga = float(P.get("t_p", 0)), float(P.get("g_air", 0) or 0)
    eps, tand = float(P.get("eps", 0)), float(P.get("tand", 0))
    t_eq, e_eq, d_eq = equivalent(F["t_board"], F["eps_board"], F["tand_board"], F["t"], F["eps"], F["tand"])
    if abs(ga) > TOL_T:
        out.append("в модели воздух под нижней платой g_air = %g, а слой плёнки описан как часть платы" % ga)
    if abs(tp - t_eq) > TOL_T:
        out.append("толщина нижней платы в модели t_p = %g, а плата и плёнка дают %g" % (tp, t_eq))
    if abs(eps - e_eq) > TOL_EPS:
        out.append("ε нижней платы в модели %g, по плате и плёнке %.5f" % (eps, e_eq))
    if abs(tand - d_eq) > TOL_TAND:
        out.append("tgδ нижней платы в модели %g, по плате и плёнке %.6f" % (tand, d_eq))
    for k, s in enumerate(P.get("slabs") or []):
        if "eps" not in s or "tand" not in s:
            out.append("у платы slabs[%d] нет своих eps и tand, cubelib дал ей ε и tgδ нижнего слоя" % k)
    return out


def info(P):
    """Описание реального стека или None, если ключа film нет: числа film, эквивалентный слой (t_eq, eps_eq, tand_eq),
    значения модели (t_p, g_air, eps, tand) и problems (пусто, если описание сходится с моделью)."""
    if not P or P.get(KEY) in (None, {}, False):
        return None
    try:
        F = normalize(P[KEY])
    except ValueError as e:
        return dict(problems=[str(e)])
    F["t_eq"], F["eps_eq"], F["tand_eq"] = equivalent(F["t_board"], F["eps_board"], F["tand_board"], F["t"], F["eps"],
                                                      F["tand"])
    F["model"] = dict(t_p=float(P.get("t_p", 0)), g_air=float(P.get("g_air", 0) or 0), eps=float(P.get("eps", 0)),
                      tand=float(P.get("tand", 0)))
    F["problems"] = problems(P, P[KEY])
    return F


def for_cubelib(P):
    """params без ключа film (cubelib.prepare отвергает незнакомые ключи)."""
    return {k: v for k, v in P.items() if k != KEY}


def describe(F, lang="ru"):
    """Короткая строка стека для журналов: «FR4 0,5 (ε 4,4) + полиимид 0,1 (ε 3,4) = слой 0,6, ε 4,1944»."""
    g = (lambda v: ("%.4f" % v).rstrip("0").rstrip(".").replace(".", ",")) if lang == "ru" else \
        (lambda v: ("%.4f" % v).rstrip("0").rstrip("."))
    return "FR4 %s (ε %s, tgδ %s) + %s %s (ε %s, tgδ %s) = слой %s, ε %s, tgδ %s" % (
        g(F["t_board"]), g(F["eps_board"]), g(F["tand_board"]), F.get("mat", MAT), g(F["t"]), g(F["eps"]),
        g(F["tand"]), g(F["t_eq"]), g(F["eps_eq"]), ("%.5f" % F["tand_eq"]).replace(".", ","))


# ------------------------------------------------------------------ утилита
def _dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1)  # как cubelib._write_json


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:                                      # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description="описание реального стека под нижней платой (params.film)")
    ap.add_argument("tag")
    for k in NUM:
        ap.add_argument("--" + k.replace("_", "-"), type=float, default=None, dest=k)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--remove", action="store_true")
    a = ap.parse_args(argv)
    mp = RUNS / a.tag / "metrics.json"
    if not mp.is_file():
        print("нет %s" % mp)
        return 2
    raw = mp.read_text(encoding="utf-8")
    m = json.loads(raw)
    P = m.get("params")
    if not isinstance(P, dict):
        print("в %s нет params" % mp)
        return 2
    old = P.get(KEY)
    given = any(getattr(a, k) is not None for k in NUM)
    if a.remove:
        new = None
    elif a.check and not given and old is not None:
        new = old
    else:
        new = dict(DEF)
        for k in NUM:
            if getattr(a, k) is not None:
                new[k] = getattr(a, k)
    print("set_film %s: %s" % (a.tag, mp))
    if new is not None:
        pr = problems(P, new)
        F = info(dict(P, **{KEY: new}))
        if F and "t_eq" in F:
            print("  стек: %s" % describe(F))
        print("  модель: t_p %s, g_air %s, ε %s, tgδ %s; платы шляпы и диска %s" % (
            P.get("t_p"), P.get("g_air"), P.get("eps"), P.get("tand"),
            ", ".join("ε %s tgδ %s" % (s.get("eps", "-"), s.get("tand", "-")) for s in P.get("slabs") or [])))
        for p in pr:
            print("  НЕ СХОДИТСЯ: " + p)
        if pr:
            print("  файл не изменён")
            return 1
        print("  описание сходится с моделью")
    if a.check:
        return 0
    if new == old:
        print("  ключ %s уже такой, файл не изменён" % KEY)
        return 0
    same_fmt = _dump(m) == raw
    P2 = dict(P)
    if new is None:
        P2.pop(KEY, None)
    else:
        P2[KEY] = new
    m["params"] = P2
    bak = HERE / "work" / a.tag / "set_film"
    bak.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    (bak / ("metrics_%s.json" % stamp)).write_text(raw, encoding="utf-8")
    tmp = Path(str(mp) + ".tmp")
    tmp.write_text(_dump(m), encoding="utf-8")
    os.replace(tmp, mp)
    m2 = json.loads(mp.read_text(encoding="utf-8"))
    chk = {k: v for k, v in m2.items() if k != "params"} == {k: v for k, v in json.loads(raw).items() if k != "params"}
    chk = chk and {k: v for k, v in m2["params"].items() if k != KEY} == {k: v for k, v in P.items() if k != KEY}
    rec = ["%s set_film.py: %s params.film в metrics.json" % (time.strftime("%d.%m.%Y %H:%M"),
                                                              "убран" if new is None else "записан"),
           "  было: %s" % (json.dumps(old, ensure_ascii=False) if old is not None else "нет"),
           "  стало: %s" % (json.dumps(new, ensure_ascii=False) if new is not None else "нет")]
    if new is not None:
        rec.append("  стек: %s" % describe(info(dict(P, **{KEY: new}))))
        rec.append("  сверка с моделью: g_air 0, t_p = t_board + t, ε и tgδ слоя по последовательному соединению, "
                   "у плат шляпы и диска свои ε и tgδ: сходится")
    rec.append("  остальные ключи metrics.json не изменились: %s; запись в том же формате, что прежде: %s" % (
        "да" if chk else "НЕТ", "да" if same_fmt else "нет (прежний файл был записан иначе)"))
    rec.append("  копия прежнего файла: %s" % (bak / ("metrics_%s.json" % stamp)))
    with open(RUNS / a.tag / "set_film.txt", "a", encoding="utf-8") as fh:
        fh.write("\n".join(rec) + "\n")
    print("\n".join("  " + s for s in rec[1:]))
    return 0 if chk else 1


if __name__ == "__main__":
    sys.exit(main())
