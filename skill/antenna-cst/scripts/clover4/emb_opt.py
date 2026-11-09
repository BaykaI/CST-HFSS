"""Настройка антенны k ВНУТРИ решётки (соседи пассивны, нагружены на 50 Ом; возбуждается только порт k).
usage: python emb_opt.py <k> <tag> vars=sc,Ly,... maxev=40 [vt= art= arw=] [A1=file.json A2=... — параметры антенн]
Журнал: runs/<tag>.jsonl/.log, лучший — runs/<tag>_best.json (параметры антенны k без суффикса)"""
import sys, os, json, time
sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from opt import *
import opt as O
import array4

k = int(sys.argv[1]); tag = sys.argv[2]
opts = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
files = {int(a[1]): v for a, v in opts.items() if a in ("A1", "A2", "A3", "A4")}
vars_ = opts.get("vars", "sc,Ly,Wx,Wy,rr,wf,kap").split(",")
maxev = int(opts.get("maxev", 40))
for kk in CW:
    if kk in opts:
        CW[kk] = float(opts[kk])
path = os.path.join(ROOT, f"clover_emb{k}_{tag}.cst")
logf = os.path.join(ROOT, "runs", tag + ".jsonl")
txt = open(os.path.join(ROOT, "runs", tag + ".log"), "a", encoding="utf-8")


def log(s):
    line = time.strftime("%H:%M:%S ") + s
    print(line, flush=True); txt.write(line + "\n"); txt.flush()


if files:
    array4.FILES.update(files)
if "msw" in opts:
    array4.MSW[k] = float(opts["msw"])
if opts.get("gpu", "0") == "1":
    os.environ["CST_HWACC_ALLOW_UNVERIFIED_HARDWARE"] = "1"
    array4.GPU[0] = True
Ps, zb = array4.load_params()
P = dict(Ps[k])
if os.path.exists(path):
    de, prj = open_prj(path)
else:
    de = cst.interface.DesignEnvironment.new(); de.set_quiet_mode(True)
    prj = array4.build(de, emb=k, path=path)
st = {"de": de, "prj": prj, "path": path}
S_KK = f"1D Results\\S-Parameters\\S{k},{k}"


def suff(Q):
    fix_dcab(Q)
    return {f"{a}_{k}": b for a, b in Q.items() if a not in array4.SHARED}


def evaluate_emb(Q):
    QS = suff(Q)
    QS["tsf_e"] = st.get("tsf", 0.7)
    set_params(st["prj"], QS)
    t0 = time.time()
    st["prj"].model3d.run_solver()
    dt = time.time() - t0
    pth = st["path"]
    f, s = read(pth, S_KK, QS)
    if O.PROBE_T is None:
        O.find_probe(pth)
    fe, eth = read(pth, O.PROBE_T, QS)
    _, eph = read(pth, O.PROBE_P, QS)
    m = metrics(k, f, s, fe, eth, eph)
    m["t"] = dt
    return m


best = [1e9]
cnt = [0]


def fun(x):
    Q = dict(P)
    for v, val in zip(vars_, x):
        lo, hi = LIMITS.get(v, (-1e9, 1e9))
        Q[v] = min(hi, max(lo, val))
    if "sc" in vars_:
        sc = min(1.6, max(0.6, x[vars_.index("sc")]))
        for kk in SCALED:
            Q[kk] = Q[kk] * sc
    Q.pop("sc", None)
    if Q.get("bal", 0) > 0 and abs(Q.get("abal", 240) - 45) < 1e-6:
        Q["db"] = Q["rr"] + Q["wr"] / 2 + Q["rbal"] + 0.6
    Q = {a: round(float(b), 4) for a, b in Q.items()}
    cnt[0] += 1
    ex = extent(Q)
    if ex > CW["half"]:   # медь вылезает из ячейки 100x100 (запас 3 мм) — штраф без расчёта
        log(f"#{cnt[0]} габарит {ex:.1f} мм > {CW['half']:.0f} — пропуск")
        return 50.0 + 20.0 * (ex - CW["half"])
    m = None
    for attempt in range(2):
        try:
            m = evaluate_emb(Q)
            break
        except Exception as e:
            log(f"#{cnt[0]} ОШИБКА (попытка {attempt + 1}) {str(e)[:300]}")
            # после сбоя TD портятся и DE, и файлы проекта: закрыть всё и собрать модель заново
            for a in ("prj", "de"):
                try:
                    st[a].close()
                except Exception:
                    pass
            st["n"] = st.get("n", 0) + 1
            st["path"] = os.path.join(ROOT, f"clover_emb{k}_{tag}_r{st['n']}.cst")
            st["de"] = cst.interface.DesignEnvironment.new(); st["de"].set_quiet_mode(True)
            st["prj"] = array4.build(st["de"], emb=k, path=st["path"])
            st["tsf"] = 0.6
    st["tsf"] = 0.7
    if m is None:
        return 1e3
    c = cost(k, m)
    with open(logf, "a") as fo:
        fo.write(json.dumps({"n": cnt[0], "P": Q, "c": c, "m": {a: b for a, b in m.items() if not a.startswith("_")}}) + "\n")
    log(f"#{cnt[0]} c={c:.3f} КСВН макс {m['vswr_max']:.2f} ср {m['vswr_mean']:.2f} КЭ макс {m.get('ar_max', -1):.1f} дБ "
        f"мин {m['minima']} ({m['t']:.0f} с) " + " ".join(f"{v}={Q.get(v, 0):.2f}" for v in vars_ if v != "sc"))
    if c < best[0]:
        best[0] = c
        json.dump(Q, open(os.path.join(ROOT, "runs", tag + "_best.json"), "w"), indent=1)
    return c


x0 = [1.0 if v == "sc" else P[v] for v in vars_]
steps = [(0.04 if v == "sc" else max(0.08 * abs(P[v]), 0.3) if v != "kap" else 10.0) for v in vars_]
log(f"старт: настройка А{k} в решётке, {dict(zip(vars_, x0))}")
nelder_mead(fun, x0, steps, maxev, log)
log(f"ГОТОВО лучший c={best[0]:.4f}")
st["prj"].save()
try:
    st["prj"].close(); st["de"].close()
except Exception:
    pass
