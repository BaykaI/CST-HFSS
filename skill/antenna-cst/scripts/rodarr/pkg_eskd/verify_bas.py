# -*- coding: utf-8 -*-
"""Проверка макросов .bas пакетов: пустой проект CST 2024 -> макрос -> число тел и суммарный объём против исходной модели.
  python verify_bas.py <file.bas> <info.json> [...пары]"""
import json
import os
import sys
import tempfile

sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries")
import cst.interface as ci  # noqa: E402

pairs = list(zip(sys.argv[1::2], sys.argv[2::2]))
old = set(ci.running_design_environments())
de = ci.DesignEnvironment.new()
de.set_quiet_mode(True)
print("pid", sorted(set(ci.running_design_environments()) - old), flush=True)
TMP = os.path.join(tempfile.gettempdir(), "verify_bas_out.txt")
for bas, inf in pairs:
    prj = de.new_mws()
    code = open(bas, encoding="cp1251").read()
    try:
        prj.model3d._execute_vba_code(code, timeout=3600)
        prj.model3d._execute_vba_code(
            'Sub Main\nDim i As Long, v As Double\nv = 0\nFor i = 0 To Solid.GetNumberOfShapes - 1\n'
            'v = v + Solid.GetVolume(Solid.GetNameOfShapeFromIndex(i))\nNext i\n'
            'Open "%s" For Output As #1\nPrint #1, CStr(Solid.GetNumberOfShapes) & "|" & CStr(v)\nClose #1\nEnd Sub' % TMP, timeout=600)
        n, v = open(TMP).read().strip().split("|")
        ref = json.load(open(inf, encoding="utf-8"))["shapes_model"]
        nr, vr = len(ref), sum(s["vol"] for s in ref)
        ok = int(n) == nr and abs(float(v.replace(",", ".")) - vr) < 1e-3 * vr
        print("%s: тел %s (модель %d), объём %.2f (модель %.2f) -> %s" % (os.path.basename(bas), n, nr, float(v.replace(",", ".")), vr,
                                                                       "OK" if ok else "РАСХОЖДЕНИЕ"), flush=True)
    except Exception as e:  # noqa: BLE001
        print("%s: ОШИБКА %s" % (os.path.basename(bas), e), flush=True)
    prj.close()
de.close()
