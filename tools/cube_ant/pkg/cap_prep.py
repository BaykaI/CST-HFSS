# -*- coding: utf-8 -*-
r"""Подготовка runs\ для пакета исполнения под колпаком (серия C24, c24\retune.py) из расчётов FD.

    set PYTHONIOENCODING=utf-8
    python -B cap_prep.py <FD номинала> <тег пакета> <p8,r_d,r_i,r_jr,rp3> <префикс допусков> [<префикс допусков колпака>] [--force]

1. fd2runs.py <FD номинала> <тег пакета> --film (стек под нижней платой как у FS_c3_fd).
2. В params добавляются ключи, которые c24\retune.build выбрасывает (_H, _film, _fs, _geo, _lv, x_names, x_p, x_tol),
   из fs.make для той же меди (стойки, стек), и описание номинала. Штыри и xb (колпак, юбка, воротник) - из расчёта.
3. Допуски fs.TOLS_FS: fdcheck\<префикс>_<суф>_fd (или _fdb, если первый расчёт без ДН) -> runs\<тег пакета>_<суф>
   с описанием «проверка <тег пакета>: <подпись>», ключи стоек из fs.make варианта-допуска.
4. Допуски колпака, юбки и воротника CAP_TOLS: fdcheck\<префикс колпака>_<суф>_fd -> runs\<тег пакета>_<суф>, медь номинала.
Расхождение сетки, стоек или меди между fs.make и расчётом - ошибка (код 1)."""
import copy
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
for p in (ROOT, ROOT / "c24", ROOT / "fdretune", ROOT / "panel" / "F1", ROOT / "panel" / "S1", ROOT / "pkg"):
    sys.path.insert(0, str(p))
import fs                     # noqa: E402
import stands as ST           # noqa: E402

PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
KEYS = ("_H", "_film", "_fs", "_geo", "_lv", "x_names", "x_p", "x_tol")
G2 = 5.052


def fd2runs(fd, tag, *extra):
    r = subprocess.run([PY, "-B", str(ROOT / "pkg" / "fd2runs.py"), fd, tag, *extra], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=dict(__import__("os").environ, PYTHONIOENCODING="utf-8"))
    last = (r.stdout.strip().splitlines() or ["?"])[-1]
    print("  fd2runs %s -> %s: %s" % (fd, tag, last))
    if r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-2000:])
        raise SystemExit(1)


def make(p5, dev=None):
    V = fs.load_vars()
    V["_NOM"] = copy.deepcopy(V["FS_c3"])
    V["_NOM"]["p"] = list(p5) + [G2]
    if dev is None:
        return fs.make("_NOM", V)
    V["_TOL"] = {"tol_of": "_NOM", "dev": dev, "tol": str(dev), "desc": "допуск"}
    return fs.make("_TOL", V)


def patch(tag, F, desc, strict=True):
    f = ROOT / "runs" / tag / "metrics.json"
    M = json.loads(f.read_text(encoding="utf-8"))
    P = M["params"]
    bad = []
    for k in ("sheets", "slabs"):
        if json.dumps(P.get(k), sort_keys=True) != json.dumps(F.get(k), sort_keys=True):
            bad.append(k)
    pos = lambda L: [(round(a["x"], 4), round(a["y"], 4), round(a["h1"], 4), round(a["h2"], 4)) for a in L]
    if pos(P["pins"]) != pos(F["pins"]):
        bad.append("pins (положения)")
    if bad:
        raise SystemExit("%s: расчёт и fs.make расходятся: %s" % (tag, bad))
    for k in KEYS:
        if k in F:
            P[k] = F[k]
    P["desc"] = desc
    f.write_text(json.dumps(M, ensure_ascii=False, indent=1), encoding="utf-8")
    pr = ST.problems(P)
    print("  %s: исполнение %s, стойки %s" % (tag, ST.exe(P), "без замечаний" if not pr else pr))
    if pr and strict:
        raise SystemExit(1)


CAP_TOLS = [("pe24", "ε PETG 2,4 (колпак и юбка)"), ("pe28", "ε PETG 2,8 (колпак и юбка)"),
            ("dx15", "колпак с юбкой сдвинуты на 1,5 мм"), ("g7", "зазор воротника до боковых граней 7 мм"),
            ("g13", "зазор воротника до боковых граней 13 мм"),
            ("zf03", "воротник без контакта с гранью (зазор 0,3 мм под фланцем)"),
            ("hb16", "торцы упоров колпака ниже на 0,2 мм (бамперы сжаты сильнее)"),
            ("hb20", "торцы упоров колпака выше на 0,2 мм (бамперы сжаты слабее)"),
            ("pu5", "ε бамперов 5 (tgδ 0,05)"),
            ("sk16", "ε стенки юбки 1,6 (заполнение меньше 50 %)"),
            ("sk20", "ε стенки юбки 2,0 (заполнение больше 50 %)")]


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    force = ["--force"] if "--force" in sys.argv else []
    fd, tag, p5, pre = a[0], a[1], [float(x) for x in a[2].split(",")], a[3]
    fd2runs(fd, tag, "--film", *force)
    F = make(p5)
    P_ = json.loads((ROOT / "runs" / tag / "metrics.json").read_text(encoding="utf-8"))["params"]
    sk50 = any(it.get("g") == "skirt" and it["mat"]["eps"] < 2.2 for it in P_.get("xb") or [])
    desc = ("номинал: покупные стойки М3 14 и 5 мм из полиамида ПА66 (ε 3,4, tgδ 0,03), медь 18 мкм на всех платах, "
            "полиимид 0,1 под нижней платой (эквивалентный слой), штыри диска на радиусе %s, штыри шляпы ⌀2; под "
            "колпаком PETG 124×124×37 с юбкой 250×250×20%s%s%s" % (
                ("%g" % p5[4]).replace(".", ","), " (заполнение 50 %, ε 1,8)" if sk50 else "",
                ", воротник 80 мм на ящике" if ST.col_on(P_) else ", без воротника",
                "; колпак прижимает антенну 4 упорами PETG ⌀10 через бамперы ПУ ⌀10×3, рамка на грани"
                if ST.stops_on(P_) else ""))
    patch(tag, F, desc)
    for suf, dev, lab in fs.TOLS_FS:
        src = next((n for n in ("%s_%s_fd" % (pre, suf), "%s_%s_fdb" % (pre, suf))
                    if (ROOT / "fdcheck" / n / "ff.npz").exists()), None)
        if not src:
            print("  допуск %s: расчёта нет" % suf)
            continue
        t = "%s_%s" % (tag, suf)
        fd2runs(src, t, "--no-project", "--desc", "проверка %s: %s" % (tag, lab), *force)
        patch(t, make(p5, dev), "проверка %s: %s" % (tag, lab), strict=False)
    if len(a) > 4:
        for suf, lab in CAP_TOLS:
            src = next((n for n in ("%s_%s_fd" % (a[4], suf), "%s_%s_fdb" % (a[4], suf))
                        if (ROOT / "fdcheck" / n / "ff.npz").exists()), None)
            if not src:
                print("  допуск колпака %s: расчёта нет" % suf)
                continue
            t = "%s_%s" % (tag, suf)
            fd2runs(src, t, "--no-project", "--desc", "проверка %s: %s" % (tag, lab), *force)
            patch(t, F, "проверка %s: %s" % (tag, lab), strict=False)


if __name__ == "__main__":
    main()
