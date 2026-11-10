"""Оптимизация клевера k Нелдером–Мидом прямо по CST 2024.
usage: python opt.py <k> <tag> [start.json] [vars=Lx,Ly,...] [maxev=120] [ff=0]
Журнал: runs/<tag>.jsonl (параметры, метрики, стоимость), лучший — runs/<tag>_best.json"""
import sys, os, json, math, time
sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from crun import *

PROBE_T = None
PROBE_P = None


def find_probe(path):
    global PROBE_T, PROBE_P
    items = tree_items(path)
    th = [t for t in items if "Probes" in t and "Farfield" in t and "(Theta)" in t]
    ph = [t for t in items if "Probes" in t and "Farfield" in t and "(Phi)" in t]
    PROBE_T, PROBE_P = (th[0] if th else None), (ph[0] if ph else None)
    return items


def evaluate(k, prj, path, P):
    set_params(prj, P)
    try:
        dt = solve(prj)
    except RuntimeError as e:   # сбой сетки (PBA, порт, неустойчивость) — один повтор со сдвинутой сеткой
        msg = str(e)
        if "unstable" in msg:
            raise
        elif any(s in msg for s in ("distance model", "port meshing")):
            P["lpw"] = float(P.get("lpw", 20.0)) + 2.0
            set_params(prj, P)
            dt = solve(prj)
        else:
            raise
    f, s = read(path, S11, P)
    if PROBE_T is None:
        find_probe(path)
    fe = eth = eph = None
    if PROBE_T and PROBE_P:
        fe, eth = read(path, PROBE_T, P)
        _, eph = read(path, PROBE_P, P)
    m = metrics(k, f, s, fe, eth, eph)
    m["t"] = dt
    return m


CW = {"vt": 1.40, "art": 2.0, "arw": 0.6, "half": 47.0}   # порог КСВН, порог и вес КЭ, полуразмер ячейки с запасом


def extent(P):
    """Максимальное |x|,|y| меди лепестков относительно центра антенны (та же формула, что в clover.leaf_points)."""
    NSl = 28
    mx = 0.0
    for L, W, a0 in ((P["Lx"], P["Wx"], 0), (P["Ly"], P["Wy"], 90), (P["Lx"], P["Wx"], 180), (P["Ly"], P["Wy"], 270)):
        ang = math.radians(P["rot"] - P.get("brot", 0.0) + a0)   # в осях платы (плата может быть повёрнута на brot)
        for i in range(NSl + 1):
            s = (1 - math.cos(math.pi * i / NSl)) / 2
            e = math.sqrt(max(0.0, 1 - (2 * s - 1) ** 2))
            hw = P["w0"] / 2 * (1 - s) + W / 2 * e
            b = math.radians(P["kap"]) * s * s
            R = P["rr"] + L * s
            for sg in (1, -1):
                x = R * math.cos(b) - sg * hw * math.sin(b)
                y = R * math.sin(b) + sg * hw * math.cos(b)
                X = x * math.cos(ang) - y * math.sin(ang)
                Y = x * math.sin(ang) + y * math.cos(ang)
                mx = max(mx, abs(X), abs(Y))
    return mx


def cost(k, m):
    a = ANT[k]
    c = 10 * max(0.0, m["vswr_max"] - CW["vt"]) + (m["vswr_mean"] - 1.0)
    # минимумы КСВН (< 1,7) вне полосы, но в окне +-0,7 ширины полосы вокруг неё — штраф (правило пользователя)
    Bw = a["f2"] - a["f1"]
    for fm, v in m["minima"]:
        if v < 1.7 and not (a["f1"] <= fm <= a["f2"]) and a["f1"] - 0.7 * Bw <= fm <= a["f2"] + 0.7 * Bw:
            c += 4 * (1.7 - v)
    if not any(a["f1"] <= fm <= a["f2"] for fm, v in m["minima"]):
        c += 1.0
    if "gmin" in m:   # глобальный минимум КСВН в окне +-0,7 полосы должен быть внутри полосы
        B = a["f2"] - a["f1"]; fg = m["gmin"][0]
        d = max(a["f1"] - fg, fg - a["f2"], 0.0) / B
        c += 3.0 * d + (0.5 if d > 0 else 0.0)
    if "ar_max" in m:
        c += CW["arw"] * max(0.0, m["ar_max"] - CW["art"]) + 0.15 * m["ar_mean"]
        if m["rhcp_dominant"] < 0.99:
            c += 5 * (1 - m["rhcp_dominant"])
    return c


def nelder_mead(fun, x0, steps, maxev, log):
    n = len(x0)
    pts = [list(x0)]
    for i in range(n):
        x = list(x0)
        x[i] += steps[i]
        pts.append(x)
    vals = [fun(p) for p in pts]
    nev = len(vals)
    while nev < maxev:
        order = sorted(range(n + 1), key=lambda i: vals[i])
        pts = [pts[i] for i in order]
        vals = [vals[i] for i in order]
        log(f"итерация: лучший {vals[0]:.4f}, худший {vals[-1]:.4f}, вычислений {nev}")
        if vals[-1] - vals[0] < 1e-3:
            break
        cen = [sum(p[j] for p in pts[:-1]) / n for j in range(n)]
        xr = [cen[j] + (cen[j] - pts[-1][j]) for j in range(n)]
        fr = fun(xr); nev += 1
        if fr < vals[0]:
            xe = [cen[j] + 2 * (cen[j] - pts[-1][j]) for j in range(n)]
            fe = fun(xe); nev += 1
            if fe < fr:
                pts[-1], vals[-1] = xe, fe
            else:
                pts[-1], vals[-1] = xr, fr
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            if fr < vals[-1]:
                xc = [cen[j] + 0.5 * (xr[j] - cen[j]) for j in range(n)]
            else:
                xc = [cen[j] + 0.5 * (pts[-1][j] - cen[j]) for j in range(n)]
            fc = fun(xc); nev += 1
            if fc < min(fr, vals[-1]):
                pts[-1], vals[-1] = xc, fc
            else:
                for i in range(1, n + 1):
                    pts[i] = [pts[0][j] + 0.5 * (pts[i][j] - pts[0][j]) for j in range(n)]
                    vals[i] = fun(pts[i]); nev += 1
    i = min(range(n + 1), key=lambda i: vals[i])
    return pts[i], vals[i]


# пределы переменных (доли/мм)
SCALED = ("Lx", "Ly", "Wx", "Wy", "rr", "wr")
LIMITS = {"Lx": (5, 80), "Ly": (5, 80), "Wx": (2, 50), "Wy": (2, 50), "rr": (2.2, 20), "wr": (0.3, 4),
          "hr": (5, 90), "kap": (-60, 60), "w0": (0.5, 6), "wf": (0.5, 8), "rtop": (0.6, 5.6), "rpad": (1.45, 5.6), "cs": (0.6, 2.6), "cw": (0.4, 3.0), "cwi": (0.2, 1.0)}


def main():
    k = int(sys.argv[1]); tag = sys.argv[2]
    opts = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
    starts = [a for a in sys.argv[3:] if a.endswith(".json")]
    P = base_params(k)
    if starts:
        P.update(json.load(open(starts[0])))
    vars_ = opts.get("vars", "Lx,Ly,Wx,Wy,rr,wr,hr,kap").split(",")
    maxev = int(opts.get("maxev", 120))
    for kk in CW:
        if kk in opts:
            CW[kk] = float(opts[kk])
    os.makedirs(os.path.join(ROOT, "runs"), exist_ok=True)
    logf = os.path.join(ROOT, "runs", tag + ".jsonl")
    txt = open(os.path.join(ROOT, "runs", tag + ".log"), "a", encoding="utf-8")

    def log(s):
        line = time.strftime("%H:%M:%S ") + s
        print(line, flush=True); txt.write(line + "\n"); txt.flush()

    path = os.path.join(ROOT, f"clover_A{k}_{tag}.cst")
    if os.path.exists(path):
        de, prj = open_prj(path)
    else:
        de, prj, path = new_project(k, P, tag="_" + tag, ff=bool(int(opts.get("ff", 0))))
    find_probe(path) if os.path.exists(os.path.join(os.path.splitext(path)[0], "Result")) else None
    best = [1e9, None]
    cnt = [0]
    st = {"de": de, "prj": prj}

    def fun(x):
        Q = dict(P)
        for v, val in zip(vars_, x):
            lo, hi = LIMITS.get(v, (-1e9, 1e9))
            Q[v] = min(hi, max(lo, val))
        if "sc" in vars_:   # общий масштаб креста (лепестки + кольцо)
            sc = min(1.6, max(0.6, x[vars_.index("sc")]))
            for kk in SCALED:
                Q[kk] = Q[kk] * sc
            Q["sc_"] = sc
        Q.pop("sc", None)
        if Q.get("bal", 0) > 0 and abs(Q.get("abal", 240) - 45) < 1e-6:   # стержень вне кольца: зазор 0,6 мм до кольца
            Q["db"] = Q["rr"] + Q["wr"] / 2 + Q["rbal"] + 0.6
        Q = {kk: round(float(vv), 4) for kk, vv in Q.items()}
        cnt[0] += 1
        ex = extent(Q)
        if ex > CW["half"]:   # медь вылезает из ячейки 100x100 (запас 3 мм) — штраф без расчёта
            log(f"#{cnt[0]} габарит {ex:.1f} мм > {CW['half']:.0f} — пропуск")
            return 50.0 + 20.0 * (ex - CW["half"])
        m = None
        for attempt in range(2):   # после сбоя проект переоткрывается (иначе следующие расчёты тоже падают)
            try:
                m = evaluate(k, st["prj"], st.get("path", path), Q)
                break
            except Exception as e:
                log(f"#{cnt[0]} ОШИБКА (попытка {attempt + 1}) {str(e)[:300]}")
                # после сбоя TD-решателя портится сам процесс CST — закрываем окно целиком и открываем новое
                try:
                    st["prj"].close()
                except Exception:
                    pass
                try:
                    st["de"].close()
                except Exception:
                    pass
                lok = os.path.splitext(path)[0] + ".lok"
                if os.path.exists(lok):
                    try:
                        os.remove(lok)
                    except Exception:
                        pass
                # после сбоя портятся и файлы результатов проекта — собираем проект заново с нуля
                import shutil
                st["n"] = st.get("n", 0) + 1
                new_tag = f"_{tag}_r{st['n']}"
                Q["tsf"] = 0.5
                st["de"], st["prj"], newpath = new_project(k, Q, tag=new_tag, ff=bool(int(opts.get("ff", 0))))
                st["path"] = newpath
                globals()["PROBE_T"] = None
                if "unstable" in str(e):   # неустойчивая точка: повтор не помогает, только тратит время
                    break
        if m is None:
            return 1e3
        c = cost(k, m)
        with open(logf, "a") as fo:
            fo.write(json.dumps({"n": cnt[0], "P": Q, "c": c,
                                 "m": {a: b for a, b in m.items() if not a.startswith("_")}}) + "\n")
        log(f"#{cnt[0]} c={c:.3f} КСВН макс {m['vswr_max']:.2f} ср {m['vswr_mean']:.2f} "
            f"КЭ макс {m.get('ar_max', -1):.1f} дБ RHCP {m.get('rhcp_dominant', -1):.2f} мин {m['minima']} ({m['t']:.0f} с) "
            + " ".join(f"{v}={Q.get(v, Q.get('sc_', 0)):.2f}" for v in vars_))
        if c < best[0]:
            best[0], best[1] = c, Q
            json.dump(Q, open(os.path.join(ROOT, "runs", tag + "_best.json"), "w"), indent=1)
        return c

    P.pop("sc_", None)
    x0 = [P.get(v, 1.0) for v in vars_]
    steps = [(0.06 if v == "sc" else max(0.12 * abs(P[v]), 0.5) if v != "kap" else 15.0) for v in vars_]
    log(f"старт A{k} {tag}: {dict(zip(vars_, x0))}")
    xb, fb = nelder_mead(fun, x0, steps, maxev, log)
    log(f"ГОТОВО лучший c={best[0]:.4f}")
    st["prj"].save()
    try:   # закрыть своё окно CST
        st["prj"].close(); st["de"].close()
    except Exception:
        pass


if __name__ == "__main__":
    main()
