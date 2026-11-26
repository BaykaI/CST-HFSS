import json, sys, re
from pathlib import Path
rows = json.load(open(Path(__file__).with_name("all.json"), encoding="utf-8"))
expr = sys.argv[1] if len(sys.argv) > 1 else "True"
key = sys.argv[2] if len(sys.argv) > 2 else "-r['w14']"
N = int(sys.argv[3]) if len(sys.argv) > 3 else 40
sel = [r for r in rows if eval(expr, {"re": re}, dict(r=r))]
sel.sort(key=lambda r: eval(key, {}, dict(r=r)))
print(len(sel))
for r in sel[:N]:
    print("%-22s K14 %3.0f K2 %3.0f Kmax %.2f | КЭ %5.2f wE %3.0f | фаза %s отн %s | G %s | %s" % (r["tag"], r["w14"], r["w20"], r["kmax"], r["e245"], r["we"],
        "%4.0f" % r["ph"] if r["ph"] is not None else "  - ", "%.2f" % r["ra"] if r["ra"] else "-", "%.1f" % r["G"] if r["G"] else "-", r["br"]))
