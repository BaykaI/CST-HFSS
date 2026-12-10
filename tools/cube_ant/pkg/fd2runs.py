# -*- coding: utf-8 -*-
r"""Расчёт частотным решателем (fdcheck) -> папка расчёта runs\<тег> в формате cubelib для генераторов пакета.

    set PYTHONIOENCODING=utf-8
    "C:\Program Files\CST Studio Suite 2026\Python\python.exe" -B fd2runs.py <имя FD> <новый тег> [ключи]

<имя FD>     папка расчёта C:\WORK\cube_ant\fdcheck\<имя FD> (res.npz, metrics.json, info.json и проект <тег>.cst с
             папкой результатов, как их оставляет fdcheck.py run)
<новый тег>  папка C:\WORK\cube_ant\runs\<новый тег> (латиница, цифры, _ . -), её читают gen_pcb, gen_cst, gen_drw, gen_doc
             и сборщик make_package_cube.py
Ключи
  --src ТЕГ      тег проекта сборки в runs, из которого fdcheck копировал проект (по умолчанию tag из info.json);
                 из его metrics.json берутся params и высоты
  --force        заменить папку runs\<новый тег>, если её раньше сделал этот скрипт (чужую папку не трогает никогда)
  --no-project   не копировать проект (для проверочных расчётов: gen_doc нужны только metrics.json и s11.npz)
  --no-ff        не выгружать ДН, даже если в проекте есть результаты мониторов дальнего поля
  --ff-own       выгрузить ДН своим экземпляром CST, даже если готовый fdcheck\<имя FD>\ff.npz есть
  --desc ТЕКСТ   заменить params.desc, например «проверка <тег номинала>: eps 4,3», чтобы gen_doc сам нашёл допуск
  --film [JSON]  записать в params реальный стек под нижней платой (ключ film, pkg\set_film.py), если расчёт задал
                 нижнюю плату и прокладку одним эквивалентным слоем; без значения полиимид 0,1 (ε 3,4, tgδ 0,004) под
                 FR4 0,5 (ε 4,4, tgδ 0,02), JSON меняет отдельные числа, например --film "{\"t\": 0.075}". Описание
                 сверяется с моделью (set_film.problems), не сходится - ошибка. Ключ film проекта сборки переносится
                 сам. Похоже на слой без описания (в _geo плата и зазор, в params g_air = 0) - предупреждение.

Что получается в runs\<новый тег>\ (как у cubelib.run во временной области):
  metrics.json  ключи временной области, где это возможно: params (из проекта сборки, dry = 0), mesh и ff_freqs модели,
                h_ant, z_top, footprint, K, Kedge, Kc, fmin, Kmin, band15, band20, Z, Zp, Q, Klim, Rpk, res (функция
                cubelib.s_metrics), pk = 1, s2max, cells (тетраэдров после адаптации), t_min (время решателя), eff
                (КПД: по ДН, если она есть, иначе по балансу мощности на частотах адаптации), ff (метрики ДН
                cubelib.ff_metrics, если ДН есть) и сверх того "solver": "FD" и "fd" (настройки и ход расчёта, сверки);
                если ДН нет, "ff_missing": true и "ff_note" с причиной
  s11.npz       f, s11, s11_cst, Z, Zp, Q, K как в cubelib.run (S1,1 частотного решателя не масштабируется, s11 = s11_cst)
  ff.npz        только если в проекте есть результаты мониторов дальнего поля (fdcheck.py run --ff 1): готовая выгрузка
                fdcheck\<имя FD>\ff.npz (те же функции cubelib, сверяются сетка углов ff_dth, ff_dph из params и
                частоты), а если её нет или она не та, своя выгрузка cubelib.export_ff своим экземпляром CST
  <новый тег>.cst и папка <новый тег>  копия проекта с результатами (без *.lok), её берёт gen_cst в 02_CST
  fd2runs.txt   отчёт сверок
Решатель не запускается. CST открывается своим экземпляром только для выгрузки ДН и закрывается по своему PID.
fdcheck.py и папка fdcheck\<имя FD> только читаются (размер и время записи проекта проверяются до и после).
Сверки (код выхода 1, если не прошли): история проекта до шагов fdcheck совпадает построчно с cubelib.build(params);
частоты и S1,1 проекта совпадают с res.npz; K_стU в s11.npz совпадает с res.npz; K_стU в полосах, на краях и в
серединах в metrics.json совпадает с metrics.json fdcheck; баланс мощности согласован с |S1,1|.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:                                          # noqa: BLE001
    pass

HERE = Path(__file__).resolve().parent                     # C:\WORK\cube_ant\pkg
ROOT = HERE.parent
RUNS = ROOT / "runs"
FDROOT = ROOT / "fdcheck"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
import cubelib as L  # noqa: E402
import set_film as SF  # noqa: E402  реальный стек под нижней платой (params.film), cubelib его не знает

FD_CAP = "fdcheck:"                                        # подписи шагов, которые fdcheck.py дописывает в историю
TAG_RE = r"[A-Za-z0-9_.\-]+"


def stamp(p):
    st = Path(p).stat()
    return [st.st_size, st.st_mtime]


def read_history(hp):
    """ModelHistory.json проекта -> [{cap, code, hidden}] (как gen_cst.read_history)."""
    H = json.loads(Path(hp).read_text(encoding="utf-8"))["history"]
    return [dict(cap=h["caption"], code=[x.rstrip("\r") for x in (h["code"] if isinstance(h["code"], list)
                                                                  else str(h["code"]).splitlines())],
                 hidden=bool(h.get("hidden"))) for h in H]


class _Rec:
    """Подставной проект: шаги, которые cubelib.build отдал бы CST (как в gen_cst)."""

    def __init__(self):
        self.steps = []
        rec = self

        class _H:
            def add_to_history(self, cap, code):
                rec.steps.append((str(cap), str(code)))

        self.model3d = _H()


def build_steps(Q, mesh, ffl):
    r = _Rec()
    L.build(r, Q, mesh, ffl)
    out = []
    for c, s in r.steps:
        lines = [x.rstrip("\r") for x in s.split("\n")]
        while lines and not lines[-1].strip():
            lines.pop()
        out.append(dict(cap=c, code=lines))
    return out


def compare_steps(a, b):
    """Шаги построчно (пустые строки и хвостовые пробелы не в счёт) -> список различий."""
    def norm(x):
        return [s.rstrip() for s in x if s.strip()]
    diffs = []
    if [s["cap"] for s in a] != [s["cap"] for s in b]:
        diffs.append("состав шагов: по params %s, в проекте %s" % ([s["cap"] for s in a], [s["cap"] for s in b]))
    for x, y in zip(a, b):
        p, r = norm(x["code"]), norm(y["code"])
        if p != r:
            i = next((j for j, (u, v) in enumerate(zip(p, r)) if u != v), min(len(p), len(r)))
            diffs.append("шаг %r, строка %d: по params %r, в проекте %r" % (
                x["cap"], i + 1, p[i] if i < len(p) else None, r[i] if i < len(r) else None))
    return diffs


def fix_prj_id(prj, name):
    """Model.prj копии: в «Modeler Unique ID» имя файла проекта заменяется новым (остальное без изменений)."""
    if not prj.exists():
        return
    raw = prj.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    txt = raw.decode("utf-8-sig")
    new = re.sub(r'("Modeler Unique ID"\s*:\s*"\d+:)[^?:"]*\.cst\?', lambda m_: m_.group(1) + name.lower() + ".cst?",
                 txt, count=1)
    if new != txt:
        json.loads(new)
        prj.write_bytes((b"\xef\xbb\xbf" if bom else b"") + new.encode("utf-8"))


def pid_alive(pid):
    try:
        r = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid, "/NH", "/FO", "CSV"], capture_output=True, text=True,
                           timeout=30)
        return ('"%d"' % pid) in r.stdout
    except Exception:                                      # noqa: BLE001
        return False


# ------------------------------------------------------------------ результаты проекта (только чтение)
def read_project(prj_path):
    """S1,1 (как записал CST, без масштаба) и мощности на точках поля частотного решателя."""
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()

    def get(tp):
        it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
        return np.array(it.get_xdata(), float), np.array([complex(z) for z in it.get_ydata()])

    f, s = get("1D Results\\S-Parameters\\S1,1")
    pw = {}
    base = "1D Results\\Power\\Excitation [1]\\"
    for key, nm in (("acc", "Power Accepted"), ("stim", "Power Stimulated"), ("out", "Power Outgoing all Ports"),
                    ("diel", "Loss in Dielectrics"), ("metal", "Loss in Metals")):
        try:
            x, y = get(base + nm)
            pw[key] = (x, y.real)
        except Exception:                                  # noqa: BLE001
            pass
    tree = list(m3.get_tree_items())
    return f, s, pw, tree


def power_eff(pw, f, s11, ffl):
    """КПД по балансу мощности на частотах ДН, если там есть точка поля: излучательный (P_прин - потери) / P_прин,
    полный (P_прин - потери) / P_подв. Потери в металле и диэлектрике. Плюс сверка P_отр / P_подв с |S1,1|^2."""
    need = ("acc", "stim", "diel", "metal")
    if not all(k in pw for k in need):
        return {}, None, "в проекте нет мощностей (%s)" % ", ".join(k for k in need if k not in pw)
    x = pw["acc"][0]
    eff = {}
    for fr in ffl:
        i = int(np.argmin(np.abs(x - fr)))
        if abs(x[i] - fr) > 1e-6:
            continue
        acc, stim = pw["acc"][1][i], pw["stim"][1][i]
        loss = 0.0
        for k in ("diel", "metal"):
            xk, yk = pw[k]
            j = int(np.argmin(np.abs(xk - fr)))
            if abs(xk[j] - fr) > 1e-6:
                loss = None
                break
            loss += yk[j]
        if loss is None or acc <= 0 or stim <= 0:
            continue
        eff["%.3f" % fr] = [float((acc - loss) / acc), float((acc - loss) / stim)]
    chk = None
    if "out" in pw:                                        # P_отр / P_подв против |S1,1|^2 в точках поля
        xo, po = pw["out"]
        st = np.interp(xo, pw["stim"][0], pw["stim"][1])
        g2 = np.abs(np.interp(xo, f, s11.real) + 1j * np.interp(xo, f, s11.imag)) ** 2
        sel = g2 > 1e-4
        if sel.any():
            chk = float(np.max(np.abs(po[sel] / st[sel] - g2[sel])))
    return eff, chk, ""


def ff_results(res_dir, ffl):
    """Файлы результатов мониторов дальнего поля в папке Result: {частота: [файлы]}."""
    out = {}
    if res_dir.is_dir():
        names = [p.name for p in res_dir.iterdir() if p.suffix.lower() == ".ffm"]
        for fr in ffl:
            nm = L.ff_name(fr)
            hit = [n for n in names if n.lower().startswith(nm.lower() + "_") or n.lower().startswith(nm.lower() + ".")]
            if hit:
                out[fr] = hit
    return out


def export_ff_own_cst(prj_path, d, ffl, dth, dph, log):
    """Выгрузка ДН cubelib.export_ff в своём экземпляре CST (тихий режим), проект не сохраняется, CST закрывается
    по своему PID."""
    import cst.interface as ci
    de = ci.DesignEnvironment()
    pid = de.pid()
    (d / "_my_cst_pid.txt").write_text(str(pid), encoding="utf-8")
    log("  свой CST для выгрузки ДН: PID %d" % pid)
    prj = None
    try:
        de.set_quiet_mode(True)
        prj = de.open_project(str(prj_path))
        return L.export_ff(prj, d, ffl, dth, dph)
    finally:
        if prj is not None:
            try:
                prj.close()
            except Exception:                              # noqa: BLE001
                pass
        try:
            if de.is_connected():
                de.close()
        except Exception:                                  # noqa: BLE001
            pass
        for _ in range(60):
            if not pid_alive(pid):
                break
            time.sleep(1)
        if pid_alive(pid):
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
            time.sleep(3)
        log("  свой CST закрыт (PID %d): %s" % (pid, "да" if not pid_alive(pid) else "НЕТ"))
        for lok in d.rglob("*.lok"):
            try:
                lok.unlink()
            except OSError:
                pass
        try:
            (d / "_my_cst_pid.txt").unlink()
        except OSError:
            pass


# ------------------------------------------------------------------ главная
def main(argv=None):
    ap = argparse.ArgumentParser(description="FD (fdcheck) -> runs\\<тег> в формате cubelib")
    ap.add_argument("name")
    ap.add_argument("tag")
    ap.add_argument("--src", default=None)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-project", action="store_true")
    ap.add_argument("--no-ff", action="store_true")
    ap.add_argument("--ff-own", action="store_true")
    ap.add_argument("--desc", default=None)
    ap.add_argument("--film", nargs="?", const="{}", default=None)
    a = ap.parse_args(argv)
    if not re.fullmatch(TAG_RE, a.tag):
        raise SystemExit("тег только из латиницы, цифр, _ . -")
    rep = []

    def log(s):
        print(s, flush=True)
        rep.append(s)
    errors, warns = [], []
    fdd = FDROOT / a.name
    for f in ("info.json", "res.npz", "metrics.json"):
        if not (fdd / f).is_file():
            raise SystemExit("нет %s (расчёт не закончен или папка не та)" % (fdd / f))
    info = json.loads((fdd / "info.json").read_text(encoding="utf-8"))
    fm = json.loads((fdd / "metrics.json").read_text(encoding="utf-8"))
    if "ok=1" not in str(fm.get("solver", "")):
        raise SystemExit("решатель fdcheck не закончил расчёт: %r" % fm.get("solver"))
    src = a.src or info.get("tag")
    prj_src = fdd / (Path(info.get("project", "")).name or (str(info.get("tag")) + ".cst"))
    if not prj_src.is_file():
        cands = sorted(fdd.glob("*.cst"))
        if len(cands) != 1:
            raise SystemExit("в %s нет проекта .cst (или их несколько)" % fdd)
        prj_src = cands[0]
    prj_dir = prj_src.with_suffix("")
    if not prj_dir.is_dir():
        raise SystemExit("нет папки проекта %s" % prj_dir)
    if any(prj_dir.rglob("*.lok")):
        warns.append("в проекте FD есть файлы блокировки: проект открыт в CST?")
    st0 = (stamp(prj_src), stamp(fdd / "res.npz"))
    log("fd2runs %s -> runs\\%s (проект сборки %s), %s" % (a.name, a.tag, src, time.strftime("%d.%m.%Y %H:%M")))

    # ---- params проекта сборки
    sp = RUNS / src / "metrics.json"
    if not sp.is_file():
        raise SystemExit("нет %s" % sp)
    sm = json.loads(sp.read_text(encoding="utf-8"))
    if sm.get("error"):
        raise SystemExit("проект сборки %s с ошибкой" % src)
    Q, mesh, ffl, warn0, geo = L.prepare(SF.for_cubelib(sm["params"]))
    Q["dry"] = 0                                           # у этого тега есть результаты (частотного решателя)
    if a.desc is not None:
        Q["desc"] = a.desc
    fdesc = sm["params"].get(SF.KEY)                       # реальный стек под нижней платой (params.film)
    if a.film is not None:
        try:
            fdesc = dict(SF.DEF, **json.loads(a.film or "{}"))
        except Exception as e:                             # noqa: BLE001
            raise SystemExit("--film: не JSON (%r)" % e)
    if fdesc is not None:
        Q[SF.KEY] = fdesc
        for p_ in SF.problems(Q):
            errors.append("params.film не сходится с моделью: %s" % p_)
        if not SF.problems(Q):
            log("  реальный стек под нижней платой (params.film): %s" % SF.describe(SF.info(Q)))
    else:
        g_ = Q.get("_geo") or {}
        if (float(Q.get("g_air") or 0) < 1e-9 and float(g_.get("g_air") or 0) > 1e-9 and g_.get("tp") is not None
                and abs(float(g_["tp"]) + float(g_["g_air"]) - float(Q["t_p"])) < 1e-6):
            warns.append("в params g_air = 0 и нижняя плата %s мм, а в _geo плата %s мм на зазоре %s мм: похоже, плата "
                         "и плёнка посчитаны одним слоем, описать стек ключом --film или утилитой set_film.py" % (
                             Q["t_p"], g_["tp"], g_["g_air"]))
    if sm.get("h_ant") is not None and abs(float(sm["h_ant"]) - geo["h_ant"]) > 1e-6:
        errors.append("высота антенны по params %s, в проекте сборки %s" % (geo["h_ant"], sm["h_ant"]))
    if sm.get("mesh") and dict(sm["mesh"]) != dict(mesh):
        errors.append("сетка params %s не как в проекте сборки %s" % (mesh, sm["mesh"]))

    # ---- история проекта FD: шаги до fdcheck = cubelib.build(params)
    hist = [h for h in read_history(prj_dir / "Model" / "3D" / "ModelHistory.json") if not h["hidden"]]
    i0 = next((i for i, h in enumerate(hist) if h["cap"].startswith(FD_CAP)), len(hist))
    td, fdh = hist[:i0], hist[i0:]
    dd = compare_steps(build_steps(SF.for_cubelib(Q), mesh, ffl), td)
    if dd:
        errors.append("история проекта FD до шагов fdcheck не как cubelib.build(params %s): %s" % (src, dd[:3]))
    else:
        log("  история проекта до шагов fdcheck совпадает построчно с cubelib.build(params): %d шагов" % len(td))
    caps = [h["cap"] for h in fdh]
    # fdcheck без --ff 1 удаляет мониторы дальнего поля; с --ff 1 удаляет и тут же задаёт заново (шаг farfield monitors)
    ff_recreated = FD_CAP + " farfield monitors" in caps
    ff_deleted = any("delete farfield" in c for c in caps) and not ff_recreated
    sym_steps = any("symmetry" in c for c in caps)
    if sym_steps != bool(info.get("sym")):
        warns.append("плоскости симметрии: в info.json %s, в истории %s" % (info.get("sym"), sym_steps))
    if ff_recreated and [round(float(x), 3) for x in (info.get("ff_freqs") or [])] != [round(x, 3) for x in ffl]:
        warns.append("частоты мониторов расчёта FD %s не как в params %s" % (info.get("ff_freqs"), ffl))
    log("  шаги fdcheck: %s" % ", ".join(caps))

    # ---- папка runs\<тег>
    out = RUNS / a.tag
    if out.exists():
        old = None
        try:
            old = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
        except Exception:                                  # noqa: BLE001
            pass
        if not (a.force and old and old.get("solver") == "FD" and isinstance(old.get("fd"), dict)):
            raise SystemExit("папка %s уже есть%s" % (out, "" if a.force else " (--force заменит её, если её сделал "
                                                                               "fd2runs)"))
        shutil.rmtree(out)
    if errors:
        for e in errors:
            print("ОШИБКА: " + e)
        return 1
    out.mkdir(parents=True)
    prj_read = prj_src
    if not a.no_project:
        dst = out / (a.tag + ".cst")
        shutil.copy2(prj_src, dst)
        shutil.copytree(prj_dir, out / a.tag, ignore=shutil.ignore_patterns("*.lok"))
        fix_prj_id(out / a.tag / "Model" / "Model.prj", a.tag)
        prj_read = dst
        n_files = sum(1 for p in (out / a.tag).rglob("*") if p.is_file())
        size = sum(p.stat().st_size for p in (out / a.tag).rglob("*") if p.is_file()) + dst.stat().st_size
        log("  проект скопирован: %s и папка %s, %d файлов, %.1f МБ" % (dst.name, a.tag, n_files, size / 2 ** 20))

    # ---- S1,1 и мощности из проекта
    f, s11, pw, tree = read_project(prj_read)
    z = np.load(fdd / "res.npz")
    f0, s0, k0 = np.asarray(z["f"], float), np.asarray(z["s11"], complex), np.asarray(z["K"], float)
    chk = {}
    if len(f0) != len(f) or np.max(np.abs(f0 - f)) > 1e-9:
        errors.append("частоты проекта не как в res.npz")
    else:
        chk["s11_vs_res"] = float(np.max(np.abs(s11 - s0)))
        if chk["s11_vs_res"] > 1e-9:
            errors.append("S1,1 проекта отличается от res.npz на %.2e" % chk["s11_vs_res"])
    sm_, K, Zp, Z, q = L.s_metrics(f, s11, Q)
    if len(f0) == len(f):
        chk["K_vs_res"] = float(np.max(np.abs(K - k0)))
        if chk["K_vs_res"] > 1e-9:
            errors.append("K_стU s11.npz отличается от res.npz на %.2e" % chk["K_vs_res"])
    mf = fm.get("metrics") or {}
    dmax = 0.0
    for b, (fa, fb) in L.BANDS.items():
        r = mf.get(b) or {}
        pairs = [("K", sm_["K"][b], r.get("kmax")), ("Kedge %.3f" % fa, sm_["Kedge"]["%.3f" % fa], (r.get("kedge") or [None])[0]),
                 ("Kedge %.3f" % fb, sm_["Kedge"]["%.3f" % fb], (r.get("kedge") or [None, None])[1]),
                 ("Kc", sm_["Kc"]["%.3f" % L.FC[b]], r.get("kc"))]
        for what, mine, theirs in pairs:
            if theirs is None:
                continue
            d_ = abs(float(mine) - float(theirs))
            dmax = max(dmax, d_)
            if d_ > 6e-5:                                  # fdcheck округляет до 4 знаков
                errors.append("%s %s: metrics.json %.5f, fdcheck %.5f" % (b, what, mine, theirs))
    chk["metrics_vs_fdcheck"] = dmax
    log("  K_стU: B8 %.4f (края %.4f / %.4f), B3 %.4f (края %.4f / %.4f); по res.npz fdcheck B8 %s, B3 %s" % (
        sm_["K"]["B8"], sm_["Kedge"]["0.880"], sm_["Kedge"]["0.960"], sm_["K"]["B3"], sm_["Kedge"]["1.710"],
        sm_["Kedge"]["1.880"], (mf.get("B8") or {}).get("kmax"), (mf.get("B3") or {}).get("kmax")))
    log("  сверка с res.npz: S1,1 %.1e, K_стU %.1e, метрики полос с fdcheck %.1e" % (
        chk.get("s11_vs_res", float("nan")), chk.get("K_vs_res", float("nan")), dmax))

    # ---- КПД по балансу мощности
    eff_p, pchk, why = power_eff(pw, f, s11, ffl)
    chk["power_vs_s11"] = pchk
    if pchk is not None and pchk > 1e-3:
        warns.append("баланс мощности не согласован с |S1,1|^2: %.2e" % pchk)
    if eff_p:
        log("  КПД по балансу мощности (излучательный / полный, %%): %s" % ", ".join(
            "%d МГц %.1f/%.1f" % (round(1000 * float(k)), 100 * v[0], 100 * v[1]) for k, v in sorted(eff_p.items())))
    else:
        warns.append("КПД по балансу мощности не посчитан: %s" % (why or "нет точек поля на частотах ДН"))

    # ---- ДН: готовая выгрузка fdcheck --ff 1 (fdcheck\<имя>\ff.npz, функции cubelib) или своя выгрузка из проекта
    ffs = ff_results(prj_read.with_suffix("") / "Result", ffl)
    ff_have = bool(ffs) and not ff_deleted
    F = None
    ff_note = None
    ff_src = None
    if ff_deleted:
        ff_note = "мониторы дальнего поля удалены перед расчётом частотным решателем (шаг fdcheck), ДН не считалась"
    elif not ffs:
        ff_note = "в папке результатов проекта нет файлов мониторов дальнего поля (.ffm)"
    elif a.no_ff:
        ff_note = "ДН не выгружалась (ключ --no-ff)"
    else:
        th0, ph0 = L.ff_grid(Q["ff_dth"], Q["ff_dph"])
        zf = fdd / "ff.npz"
        if zf.is_file() and not fm.get("ff_err") and not a.ff_own:
            try:                                           # та же сетка углов и те же частоты, что у cubelib
                z_ = np.load(zf)
                fr_ = [round(float(x), 3) for x in z_["freqs"]]
                sh = (len(th0), len(ph0))
                if (fr_ == [round(x, 3) for x in ffl] and np.allclose(z_["th"], th0) and np.allclose(z_["ph"], ph0)
                        and all(np.asarray(z_[k]).shape == (len(ffl),) + sh for k in ("Et", "Ep", "G"))):
                    th, ph = np.asarray(z_["th"], float), np.asarray(z_["ph"], float)
                    F = {fr: dict(Et=np.asarray(z_["Et"][i]), Ep=np.asarray(z_["Ep"][i]), G=np.asarray(z_["G"][i], float),
                                  rad=float(z_["rad"][i]), tot=float(z_["tot"][i])) for i, fr in enumerate(ffl)}
                    ff_src = "выгрузка fdcheck (ff.npz)"
                else:
                    warns.append("ff.npz расчёта FD не на сетке и частотах params, выгружаю сам")
            except Exception as e:                         # noqa: BLE001
                warns.append("ff.npz расчёта FD не прочитан (%r), выгружаю сам" % e)
        if F is None and a.no_project:
            ff_note = "ДН не выгружалась (ключ --no-project, проект не копировался, готового ff.npz нет)"
        elif F is None:
            try:
                th, ph, F = export_ff_own_cst(prj_read, out, ffl, Q["ff_dth"], Q["ff_dph"], log)
                ff_src = "своя выгрузка из проекта (cubelib.export_ff)"
            except Exception as e:                         # noqa: BLE001
                F = None
                ff_note = "ДН не выгружена: %r" % e
                warns.append(ff_note[:300])
    if ff_have and len(ffs) != len(ffl):
        warns.append("результаты дальнего поля есть не на всех частотах: %s" % sorted(ffs))

    # ---- metrics.json
    lg = fm.get("log") or {}
    summ = lg.get("summary") or {}
    passes = lg.get("passes") or []
    last = {}
    for p_ in passes:
        last["%.3f" % float(p_.get("f", 0))] = dict(pass_=p_.get("pass_"), cells=p_.get("cells"), dof=p_.get("dof"),
                                                    dS=p_.get("dS"))
    mm = re.search(r"cells=(\d+)", str(fm.get("solver", "")))
    cells = int(mm.group(1)) if mm else (max((p_.get("cells") or 0) for p_ in passes) if passes else None)
    mm0 = re.search(r"cells=(\d+)", str(info.get("mesh0", "")))
    fdinfo = dict(src_fd=a.name, src_tag=src, project_tag=prj_src.stem,
                  date=str(info.get("started", ""))[:10], started=info.get("started"),
                  sym=bool(info.get("sym")), dS=info.get("dS"), checks=info.get("checks"), minp=info.get("minp"),
                  maxp=info.get("maxp"), adapt=info.get("adapt"), f1=info.get("f1"), f2=info.get("f2"),
                  cpw=info.get("cpw"), cpb=info.get("cpb"), threads=info.get("threads"), bc=info.get("bc"),
                  cells0=int(mm0.group(1)) if mm0 else None, cells=cells,
                  dof=max((p_.get("dof") or 0) for p_ in passes) if passes else None,
                  n_passes=max((p_.get("pass_") or 0) for p_ in passes) if passes else None,
                  last_pass=last, t_solve_min=fm.get("t_solve_min"), peak_mem_gb=summ.get("peak_mem_gb"),
                  sweep_samples=summ.get("sweep_samples"), solver_s=summ.get("solver_s"),
                  sweep_converged=any("satisfied" in s_ for s_ in summ.get("conv_lines") or []),
                  adapt_converged=bool(last) and all(v.get("dS") is not None and info.get("dS") is not None and
                                                     float(v["dS"]) <= float(info["dS"]) for v in last.values()),
                  hist=caps, ff_deleted=ff_deleted, orig_unchanged=fm.get("orig_unchanged"),
                  project_copied=not a.no_project, checks_fd2runs=chk)
    sb = (f >= 0.8) & (f <= 2.0)
    m = dict(tag=a.tag, params=Q, mesh=mesh, ff_freqs=ffl, warn=list(warn0), **geo)
    m.update(solver="FD", t_min=fm.get("t_solve_min"), cells=cells, pk=1.0,
             s2max=float((np.abs(s11[sb]) ** 2).max()) if sb.any() else None,
             log=dict(cells=cells, solver_s=summ.get("solver_s"), warnings=(lg.get("warnings") or [])[:10]),
             fd=fdinfo)
    m.update(sm_)
    m["fd"]["ff_recreated"] = ff_recreated
    if F is not None:
        m["ff"] = {"%.3f" % fr: L.ff_metrics(th, ph, F[fr]) for fr in ffl}
        m["eff"] = {"%.3f" % fr: [F[fr]["rad"], F[fr]["tot"]] for fr in ffl}
        m["eff_src"] = "ff"
        m["fd"]["ff_src"] = ff_src
        if eff_p:                                          # КПД по ДН против баланса мощности
            m["fd"]["eff_power"] = eff_p
            de_ = [abs(m["eff"][k][j] - eff_p[k][j]) for k in eff_p if k in m["eff"] for j in (0, 1)]
            chk["eff_ff_vs_power"] = max(de_) if de_ else None
            if de_ and max(de_) > 5e-3:
                warns.append("КПД по ДН и по балансу мощности расходятся до %.3f" % max(de_))
        if fm.get("ff"):                                   # метрики ДН против посчитанных fdcheck теми же функциями
            dfm = 0.0
            for k, v in m["ff"].items():
                for kk, vv in (fm["ff"].get(k) or {}).items():
                    if isinstance(vv, (int, float)) and isinstance(v.get(kk), (int, float)):
                        dfm = max(dfm, abs(float(vv) - float(v[kk])))
            chk["ff_vs_fdcheck"] = dfm
            if dfm > 1e-6:
                warns.append("метрики ДН не как в metrics.json fdcheck: до %.2e" % dfm)
        np.savez(out / "ff.npz", th=th, ph=ph, freqs=np.array(ffl),
                 Et=np.array([F[fr]["Et"] for fr in ffl]), Ep=np.array([F[fr]["Ep"] for fr in ffl]),
                 G=np.array([F[fr]["G"] for fr in ffl]), rad=np.array([F[fr]["rad"] for fr in ffl]),
                 tot=np.array([F[fr]["tot"] for fr in ffl]))
        log("  ДН: %s, %d частот, сетка %g° по θ и %g° по φ, ff.npz; КПД по ДН и по балансу мощности расходятся до %s" % (
            ff_src, len(ffl), Q["ff_dth"], Q["ff_dph"], ("%.1e" % chk["eff_ff_vs_power"])
            if chk.get("eff_ff_vs_power") is not None else "-"))
    else:
        m["ff_missing"] = True
        m["ff_note"] = ff_note
        if eff_p:
            m["eff"] = eff_p
            m["eff_src"] = "power"
        log("  ДН нет: %s; ff.npz не создан" % ff_note)
    np.savez(out / "s11.npz", f=f, s11=s11, s11_cst=s11, Z=Z, Zp=Zp, Q=q, K=K)
    L._write_json(out / "metrics.json", m)

    # ---- итог
    st1 = (stamp(prj_src), stamp(fdd / "res.npz"))
    if st1 != st0:
        errors.append("проект или res.npz в %s изменились во время работы" % fdd)
    z2 = np.load(out / "s11.npz")
    m2 = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
    if float(np.max(np.abs(np.asarray(z2["K"]) - k0))) > 1e-9 or abs(m2["K"]["B8"] - sm_["K"]["B8"]) > 1e-12:
        errors.append("s11.npz или metrics.json записаны не так")
    log("  s11.npz: %d точек %.3f-%.3f ГГц; metrics.json: K B8 %.4f, B3 %.4f, полосы K_стU ≤ 1,5 %s / %s, "
        "Q %.1f / %.1f, тетраэдров %s" % (len(f), f[0], f[-1], m["K"]["B8"], m["K"]["B3"], m["band15"]["B8"],
                                          m["band15"]["B3"], m["Q"]["B8"], m["Q"]["B3"], cells))
    for w in warns:
        log("  ПРЕДУПРЕЖДЕНИЕ: " + w)
    for e in errors:
        log("  ОШИБКА: " + e)
    log("  итог: %s" % ("ошибок нет" if not errors else "ошибок %d" % len(errors)))
    (out / "fd2runs.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
