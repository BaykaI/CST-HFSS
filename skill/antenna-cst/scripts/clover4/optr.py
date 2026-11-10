"""Устойчивая к кабелю настройка: каждая точка считается с тремя длинами оплётки за разъёмом (xt), стоимость по худшему.
Кабель конечной длины Lc в свободном пространстве, порт на его торце (dport=1).
usage: python optr.py <k> <tag> start.json vars=... maxev=... [vt=]   (аргументы как у opt.py)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opt

XT = [float(x) for x in os.environ.get("XT", "0.6,40,80").split(",")]
_orig = opt.evaluate


def evaluate_robust(k, prj, path, P):
    ms = []
    for x in XT:
        Q = dict(P)
        Q.update(xt=x, dport=1.0)
        ms.append(_orig(k, prj, path, Q))
    mid = ms[len(ms) // 2]
    m = dict(mid)
    m["vswr_max"] = max(q["vswr_max"] for q in ms)
    m["vswr_mean"] = sum(q["vswr_mean"] for q in ms) / len(ms)
    if all("ar_max" in q for q in ms):
        m["ar_max"] = max(q["ar_max"] for q in ms)
        m["ar_mean"] = sum(q["ar_mean"] for q in ms) / len(ms)
        m["rhcp_dominant"] = min(q["rhcp_dominant"] for q in ms)
    # положение минимумов — по самому короткому кабелю (у длинных свои провалы от резонансов оплётки, это не антенна)
    m["gmin"] = ms[0]["gmin"]
    m["minima"] = ms[0]["minima"]
    m["t"] = sum(q["t"] for q in ms)
    m["xt_vswr"] = [round(q["vswr_max"], 3) for q in ms]
    return m


opt.evaluate = evaluate_robust
if __name__ == "__main__":
    opt.main()
