# -*- coding: utf-8 -*-
"""Очередь «расчёт + пробой»: для каждого варианта td7 (полная облегчённая модель с датчиками E, импульс 7 кВ),
затем p7 (поле на оси) и сводка: КСВН, rE, максимум поля в воздухе / тройных точках / ПЭ.
python hvq.py <jobs.json>;  jobs: [[tag, {"base": tag0, ...изменения}], ...]"""
import json
import subprocess
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
D = Path(r"C:\WORK\viv7kv")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
ENV = {**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}
sys.path.insert(0, str(D))
import fullq  # noqa: E402


def hv_classify(tag):
    """Максимумы пикового |E| (кВ/мм, импульс паспорта) по реальной среде датчика: воздух, тройные точки, ПЭ."""
    import numpy as np
    sys.path.insert(0, str(D))
    import v7lib as L
    V, F = L.V, L.F
    j = json.load(open(D / "runs" / tag / "td7.json", encoding="utf-8"))
    P = dict(F.FBASE)
    P.update(json.load(open(D / (tag + ".json"), encoding="utf-8")))
    rs, ys = float(P.get("rsl", 0)), float(P.get("ysl", 0))
    r0 = P["t"] / 2 + 0.02
    out = dict(air=(0.0, ""), tri=(0.0, ""), pe=(0.0, ""))
    for nm, x, y, z in j["pts"]:
        if nm.startswith("U_"):             # справочные (напряжение на разрыве рамки) - не в нормы пробоя
            continue
        e = j["E"][nm]["typ"]
        xc = float(V.xs_curve(np.array([max(y, 0)]), P)[0]) + r0
        inblk = abs(x) <= P["Wb"] and abs(z) <= P["Tb"] and -P["Lbk"] <= y <= P["Lb"]
        inkant = rs > 0 and y <= ys and np.hypot(abs(x) - xc, z) <= rs
        ytg = float(P.get("ytg", 0))
        intg = ytg > P["Lb"] and P["Lb"] - 1 <= y <= ytg and abs(x) <= xc + rs - r0 + 1e-6 and \
            abs(z) <= float(P.get("tzg", rs or 3.5))
        k = "pe" if (inblk or inkant or intg) else ("tri" if ("тройная" in nm or "торец" in nm) else "air")
        if e > out[k][0]:
            out[k] = (e, nm)
    return out


def hv_summary(tag):
    j = json.load(open(D / "runs" / tag / "td7.json", encoding="utf-8"))
    E = {k: v["typ"] for k, v in j["E"].items()}
    air = {k: v for k, v in E.items() if ("воздух" in k or "кромка" in k) and "ПЭ" not in k and "у_кромки" not in k and "тройная" not in k}
    tri = {k: v for k, v in E.items() if "тройная" in k}
    pe = {k: v for k, v in E.items() if "ПЭ" in k or "у_кромки" in k or "ножка" in k}
    f = lambda d: "%.2f (%s)" % (max(d.values()), max(d, key=d.get)) if d else "-"
    return "воздух %s | тройная %s | ПЭ %s" % (f(air), f(tri), f(pe))


if __name__ == "__main__":
    jobs = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for tag, Pj in jobs:
        rd = D / "runs" / tag
        if not (rd / "td7.json").exists():
            P = fullq.params(Pj)
            (D / (tag + ".json")).write_text(json.dumps(P, ensure_ascii=False, indent=0), encoding="utf-8")
            t0 = time.time()
            with open(D / "logs" / ("HV_" + tag + ".txt"), "w", encoding="utf-8") as fh:
                subprocess.run([PY, str(D / "td7.py"), tag, str(D / (tag + ".json")), "7000"], stdout=fh,
                               stderr=subprocess.STDOUT, env=ENV)
            with open(D / "logs" / (tag + "_p7.txt"), "w", encoding="utf-8") as fh:
                subprocess.run([PY, str(D / "p7.py"), tag], stdout=fh, stderr=subprocess.STDOUT, env=ENV)
            dt = (time.time() - t0) / 60
        else:
            dt = 0.0
        try:
            print(fullq.line(tag)[:250] + "  [%.1f мин]" % dt, flush=True)
            print("    " + hv_summary(tag), flush=True)
        except Exception as e:
            print("ОШИБКА %s: %r" % (tag, e), flush=True)
    print("ГОТОВО", flush=True)
