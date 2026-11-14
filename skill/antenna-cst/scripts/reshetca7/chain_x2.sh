#!/bin/bash
# второй проход: 12 лучших крестов по первому проходу (лучшее из симметричного и полного, даже если не прошло итог)
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2 NIT=100
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
until grep -q "КРЕСТЫ ГОТОВО" logs/x_done.txt 2>/dev/null; do sleep 60; done
python - <<'PY' > queue_x2.txt
import json, glob, os
r = []
for f in glob.glob("итог/xopt_pp_*.json"):
    d = json.load(open(f, encoding="utf-8")).get("20", {})
    w = max([v["W"] for v in d.values() if v] or [0])
    r.append((w, os.path.basename(f)[5:-5]))
for w, p in sorted(r, reverse=True)[:12]:
    print(p)
PY
: > logs/x2_done.txt
cat queue_x2.txt | tr -d '\r' | xargs -P 4 -I{} sh -c "\"$PY\" cross_refine.py {} 20 >> logs/x2_{}.txt 2>&1; echo \$(date +%H:%M) {} >> logs/x2_done.txt"
echo "ВТОРОЙ ПРОХОД ГОТОВ" >> logs/x2_done.txt
