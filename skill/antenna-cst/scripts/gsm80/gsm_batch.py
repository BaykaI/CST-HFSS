# -*- coding: utf-8 -*-
import json, sys, time, traceback
sys.path.insert(0, r"C:\WORK\gsm80")
import gsm80lib as gl
designs = json.load(open(sys.argv[1], encoding="utf-8"))
de = gl.start_de(); print("CST pid", de.pid(), flush=True)
for tag, P in designs:
    t0 = time.time()
    try:
        m = gl.run_design(de, P, tag)
        print("%s: VSWR B8 %.2f (мин %.3f) | B3 %.2f (мин %.3f) | %s %.1f мин" % (tag, m["vswr1"], m["fmin1"], m["vswr2"], m["fmin2"], m["solver"], m["t_min"]), flush=True)
        with open(gl.ROOT / "all.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(dict(tag=tag, P=P, **{k: m[k] for k in ("vswr1", "vswr2", "fmin1", "fmin2")}), ensure_ascii=False) + "\n")
    except Exception as e:
        print("ОТКАЗ", tag, repr(e)[:300], flush=True); traceback.print_exc()
        if not de.is_connected(): de = gl.start_de()
print("DONE", flush=True)
