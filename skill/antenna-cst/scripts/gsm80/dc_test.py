# -*- coding: utf-8 -*-
import json, sys, time
sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
P = dict(gl.SLEEVE, **json.load(open(gl.ROOT / "base_mu21a.json", encoding="utf-8")))
de = gl.start_de()
try:
    m = gl.run_design(de, P, "dctest1", keep=True, dc=True)
    print("OK", m["solver"], m["vswr1"], m["vswr2"])
except Exception as e:
    print("FAIL", repr(e)[:400])
finally:
    de.close()
