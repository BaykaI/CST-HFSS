# -*- coding: utf-8 -*-
"""Доводка финалиста FR_pirp (приставка FZ_): медь 18 мкм, допуски, вариант под подрезку. Все расчёты FD через fdq.py.
Варианты описаны в fz_vars.json (тег -> p, t_cu, eps, t_b, dg2, etch, air, desc). Генератор S1, f1gen, etchP и cubelib
не правятся: словарь P через panel/F1/f1gen.make, подтрав через устойчивость/etchP.etch_P, плёнка как в build_fr.post
("pi"), но с eps нижней платы из варианта и с настоящим воздухом под платой (g_air).
  python -B fz.py build ТЕГ [ТЕГ ...]                 сборка без расчёта своим CST (claims/<тег>), закрытие по своему PID
  python -B fz.py chain ТЕГ:ИМЯ[:ключи,через,запятую] ...   цепочка FD через fdq.py, итоги в журнал_FZ.log
  python -B fz.py show ТЕГ                            словарь P варианта (печать, без сборки)"""
import atexit
import copy
import ctypes
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
OUT = ROOT / "fdretune"
JL = OUT / "журнал_FZ.log"
VARS_F = OUT / "fz_vars.json"
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "panel" / "F1"))
sys.path.insert(0, str(ROOT / "panel" / "S1"))
sys.path.insert(0, str(ROOT / "устойчивость"))

# плёнка под нижней платой: FR4 0,5 + полиимид 0,1 (eps 3,4, tgd 0,004) одним эквивалентным слоем 0,6 мм с той же
# ёмкостью на единицу площади (поле в слое почти нормально к плате), воздух под ним - настоящим слоем g_air
D_FR, T_FR = 0.5, 0.02
D_PI, E_PI, T_PI = 0.1, 3.4, 0.004


def log(s):
    s = time.strftime("%d.%m %H:%M:%S ") + s
    print(s, flush=True)
    for _ in range(20):
        try:
            with open(JL, "a", encoding="utf-8") as fh:
                fh.write(s + "\n")
            return
        except OSError:
            time.sleep(0.5)


def film(P, eps_fr4=4.4, air=0.0):
    s = D_FR / eps_fr4 + D_PI / E_PI
    P["g_air"] = round(float(air), 4)
    P["t_p"] = D_FR + D_PI
    P["eps"] = round((D_FR + D_PI) / s, 4)
    P["tand"] = round((D_FR / eps_fr4 * T_FR + D_PI / E_PI * T_PI) / s, 5)
    for it in P["slabs"]:                      # платы шляпы и диска FR4 eps_fr4 / 0,02
        it["eps"], it["tand"] = float(eps_fr4), T_FR
    s_all = s + float(air) / 1.0
    P["_film"] = dict(model="FR4 нижней платы и полиимид одним эквивалентным слоем t_p, воздух под ним слоем g_air",
                      t_board=D_FR, eps_board=float(eps_fr4), tand_board=T_FR, t_film=D_PI, eps_film=E_PI,
                      tand_film=T_PI, air=float(air), eps_eq=P["eps"], tand_eq=P["tand"],
                      eps_eff_all=round((D_FR + D_PI + float(air)) / s_all, 4))
    return P


def notches(P, depth=0.2, length=1.0, where=("out", "up", "down")):
    """Подрезка колец перемычек: прямоугольные выемки length x depth по наружной кромке каждого кольца (вырезы в
    группе кольца, окно в меди шляпы не меняется). Положения зеркальны по x = 0 и y = 0 (четверть модели верна):
    out - по оси x наружу от центра антенны, up/down - по +-y."""
    rings = [s for s in P["sheets"] if str(s.get("g", "")).startswith("jr") and not s.get("cut")]
    add = []
    for s in rings:
        x, y, r = s["circ"]
        sx = 1.0 if x >= 0 else -1.0
        h = length / 2
        for w in where:
            if w == "out":
                xa, xb = sorted([x + sx * (r - depth), x + sx * (r + 0.05)])
                add.append(dict(rect=[round(xa, 4), round(xb, 4), round(y - h, 4), round(y + h, 4)], g=s["g"], cut=1))
            else:
                sy = 1.0 if w == "up" else -1.0
                ya, yb = sorted([y + sy * (r - depth), y + sy * (r + 0.05)])
                add.append(dict(rect=[round(x - h, 4), round(x + h, 4), round(ya, 4), round(yb, 4)], g=s["g"], cut=1))
    P["sheets"] = P["sheets"] + add
    return P


def make(tag, V=None):
    import etchP
    import f1gen as G
    V = V or json.load(open(VARS_F, encoding="utf-8"))
    v = V[tag]
    kw = {}
    if v.get("t_b"):
        kw.update(t_hb=float(v["t_b"]), t_db=float(v["t_b"]))
    if v.get("dg2"):
        kw["dg2"] = float(v["dg2"])
    if v.get("dg1"):
        kw["dg1"] = float(v["dg1"])
    eps = float(v.get("eps", 4.4))
    if abs(eps - 4.4) > 1e-9:
        kw["eps"] = eps
    P, _ = G.make(v["p"], desc=v["desc"], **kw)
    if v.get("etch"):
        P = etchP.etch_P(P, float(v["etch"]))
    P = film(P, eps, float(v.get("air", 0.0)))
    if v.get("notch"):
        P = notches(P, **v["notch"])
    P["t_cu"] = float(v.get("t_cu", 0.018))
    P["x_tol"] = tag
    P["dry"] = 1
    return P


def claim(tag):
    try:
        fd = os.open(str(ROOT / "claims" / tag), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, ("fdretune fz %s" % time.strftime("%H:%M:%S")).encode())
        os.close(fd)
        return True
    except FileExistsError:
        return False


def build(tags):
    import cubelib as L
    k32 = ctypes.windll.kernel32
    k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00004000)
    V = json.load(open(VARS_F, encoding="utf-8"))
    de, pid = None, None
    try:
        for tag in tags:
            d = ROOT / "runs" / tag
            if (d / "metrics.json").exists():
                log("сборка %s: уже есть" % tag)
                continue
            if not claim(tag):
                log("сборка %s: тег захвачен, пропуск" % tag)
                continue
            P = make(tag, V)
            (OUT / ("P_%s.json" % tag)).write_text(json.dumps(P, ensure_ascii=False), encoding="utf-8")
            if de is None:
                import cst.interface as ci
                de = ci.DesignEnvironment()
                de.set_quiet_mode(True)
                pid = de.pid()
                (OUT / ("_my_cst_pid_fz_%d.txt" % os.getpid())).write_text(str(pid))
                atexit.register(lambda: de.close() if de.is_connected() else None)
            t0 = time.time()
            try:
                m = L.run(de, P, tag, log=lambda *a: None)
                log("сборка %s своим CST (PID %s): %.1f мин, %s" % (tag, pid, (time.time() - t0) / 60, L.line(m)))
            except Exception as e:
                d.mkdir(parents=True, exist_ok=True)
                (d / "error.txt").write_text(repr(e)[:3000], encoding="utf-8")
                log("сборка %s: ОШИБКА %r" % (tag, e))
    finally:
        if de is not None:
            try:
                de.close()
            except Exception:
                pass
            time.sleep(3)
            out = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid, "/NH"], capture_output=True, text=True,
                                 encoding="cp866", errors="replace").stdout
            if str(pid) in out:
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
            log("свой CST сборки закрыт (PID %s)" % pid)


def summary(out):
    mp = ROOT / "fdcheck" / out / "metrics.json"
    if not mp.exists():
        return "нет metrics.json"
    m = json.load(open(mp, encoding="utf-8"))
    mm = m.get("metrics", {})
    lg = m.get("log", {}).get("summary", {})
    p = m.get("log", {}).get("passes", [])
    s = ("K_стU B8 %.3f (края %s, мин %s), B3 %.3f (края %s, мин %s), K<=1,5 %s / %s, решатель %.1f мин, тетраэдров %s,"
         " память %s ГБ" % (mm["B8"]["kmax"], mm["B8"]["kedge"], mm["B8"]["mins"], mm["B3"]["kmax"], mm["B3"]["kedge"],
                           mm["B3"]["mins"], mm["B8"]["band15"], mm["B3"]["band15"], m.get("t_solve_min", 0) or 0,
                           p[-1].get("cells") if p else "?", lg.get("peak_mem_gb")))
    if m.get("eff"):
        s += ", КПД изл/полн %s" % ", ".join("%s %.3f/%.3f" % (k, v[0], v[1]) for k, v in m["eff"].items())
    if m.get("ff_err"):
        s += ", ДН не выгружена: %s" % m["ff_err"][:150]
    return s


def chain(specs):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    for spec in specs:
        if (OUT / "_fz_stop").exists():
            log("цепочка: найден _fz_stop, %s и дальше не считаются" % spec)
            break
        parts = spec.split(":")
        tag, out = parts[0], parts[1]
        extra = []
        if len(parts) > 2 and parts[2]:          # ключи через запятую, а если в значении есть запятые - через ;
            extra = parts[2].split(";") if ";" in parts[2] else parts[2].split(",")
        prj = ROOT / "runs" / tag / (tag + ".cst")
        t0 = time.time()
        while not ((ROOT / "runs" / tag / "metrics.json").exists() and prj.exists()):
            if time.time() - t0 > 1200:
                log("%s: проект не собран за 20 мин, пропуск" % tag)
                break
            time.sleep(10)
        else:
            if "--sym" not in extra:
                extra = ["--sym", "1"] + extra
            args = [PY, "-B", str(ROOT / "fdcheck" / "fdq.py"), "run", tag, "--out", out] + extra
            log("FD %s -> %s %s: в очередь" % (tag, out, " ".join(extra)))
            t1 = time.time()
            with open(OUT / ("_fz_%s.txt" % out), "w", encoding="utf-8") as fo:
                rc = subprocess.call(args, env=env, stdout=fo, stderr=subprocess.STDOUT)
            log("FD %s -> %s: код %d, всего %.1f мин (с ожиданием замка), %s" % (tag, out, rc, (time.time() - t1) / 60,
                                                                               summary(out)))


TOLS = [  # суффикс, изменения варианта, описание отклонения (подпись допуска для gen_doc)
    ("et", dict(etch=0.05), "подтрав 0,05 по контуру меди"),
    ("e47", dict(eps=4.7), "eps 4,7"),
    ("ga05", dict(air=0.05), "воздух 0,05 мм под прокладкой нижней платы"),
    ("e43", dict(eps=4.3), "eps 4,3"),
    ("t84", dict(t_b=0.84), "платы шляпы и диска 0,84"),
    ("t69", dict(t_b=0.69), "платы шляпы и диска 0,69"),
    ("g2p", dict(dg2=0.2), "зазор диска +0,2"),
]


def conv(name, tag, desc=None, project=True, force=False):
    """Перевод расчёта FD в runs\\<tag> (pkg\\fd2runs.py), итог в журнал."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    args = [PY, "-B", str(ROOT / "pkg" / "fd2runs.py"), name, tag]
    if not project:
        args.append("--no-project")
    if desc:
        args += ["--desc", desc]
    if force:
        args.append("--force")
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    (OUT / ("_conv_%s.txt" % tag)).write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    tail = [x for x in r.stdout.splitlines() if "итог" in x or "K_стU" in x or "ОШИБ" in x or "сверк" in x.lower()]
    log("перевод %s -> runs\\%s (%s): код %d; %s" % (name, tag, desc or "описание сборки", r.returncode,
                                                     " | ".join(x.strip() for x in tail[-6:])))
    return r.returncode


def addtol(nom):
    """Варианты допусков и подрезки к номиналу nom в fz_vars.json: nom_<суффикс> и nom_tr (кольцо +0,1)."""
    V = json.load(open(VARS_F, encoding="utf-8"))
    v0 = V[nom]
    for suf, ch, desc in TOLS:
        v = copy.deepcopy(v0)
        v.update(ch)
        v["desc"] = "допуск %s: %s" % (nom, desc)
        v["tol"] = desc
        V["%s_%s" % (nom, suf)] = v
    v = copy.deepcopy(v0)
    v["p"] = list(v0["p"])
    v["p"][3] = round(v0["p"][3] + 0.1, 4)
    v["desc"] = "%s под подрезку: кольцо перемычки больше на 0,1 по радиусу (окно тоже, зазор 0,3), до подрезки" % nom
    V["%s_tr" % nom] = v
    VARS_F.write_text(json.dumps(V, ensure_ascii=False, indent=1), encoding="utf-8")
    print("добавлено:", ", ".join(k for k in V if k.startswith(nom + "_")))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "addtol":
        addtol(sys.argv[2])
    if cmd == "conv":          # conv ИМЯ_FD ТЕГ [описание] [--no-project] [--force]
        a = [x for x in sys.argv[2:] if not x.startswith("--")]
        sys.exit(conv(a[0], a[1], a[2] if len(a) > 2 else None, "--no-project" not in sys.argv,
                      "--force" in sys.argv))
    if cmd == "build":
        build(sys.argv[2:])
    elif cmd == "chain":
        chain(sys.argv[2:])
    elif cmd == "show":
        print(json.dumps(make(sys.argv[2]), ensure_ascii=False, indent=1))
    elif cmd == "sum":
        for o in sys.argv[2:]:
            print(o, summary(o))
