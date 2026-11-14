# -*- coding: utf-8 -*-
import json, sys
from collections import Counter
d = json.load(open(sys.argv[1], encoding="utf-8"))
v = d.get("violations", []); u = d.get("unconnected_items", [])
print("violations", len(v), "unconnected", len(u))
print(Counter(x["type"] for x in v))
lim = int(sys.argv[2]) if len(sys.argv) > 2 else 40
for x in v[:lim]:
    items = [(i.get("description", "")[:55], i.get("pos")) for i in x.get("items", [])][:2]
    print(x["severity"], x["type"], "|", items)
for x in u[:lim]:
    print("UNC", [(i.get("description", "")[:55], i.get("pos")) for i in x.get("items", [])])
