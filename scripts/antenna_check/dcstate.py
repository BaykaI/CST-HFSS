# -*- coding: utf-8 -*-
import re
from pathlib import Path
log = Path(r"C:\ProgramData\CST AG\DC\36900\CSTDCMainController.log").read_text(errors="replace")
alive = {}
for line in log.splitlines():
    m = re.search(r"Added (\S+) to solver server list", line)
    if m: alive[m.group(1)] = line[:19]; continue
    m = re.search(r"(?:CST DC Solver Server )?(\S+?) (?:shutdown and will be removed|for a longer period\. Removed)", line)
    if m: alive.pop(m.group(1), None)
hosts = {}
for slot, t in alive.items():
    hosts.setdefault(slot.split(":")[0], []).append(t)
print("Активных слотов солвера: %d на %d узлах" % (len(alive), len(hosts)))
for h in sorted(hosts):
    print("   %-14s слотов: %d   (с %s)" % (h, len(hosts[h]), sorted(hosts[h])[0]))
