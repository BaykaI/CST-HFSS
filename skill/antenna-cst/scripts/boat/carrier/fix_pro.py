# -*- coding: utf-8 -*-
"""Правит .kicad_pro, который pcbnew перезаписывает при сохранении: нормы под домашнее травление."""
import json, sys
p = sys.argv[1]
d = json.load(open(p, encoding="utf-8"))
ds = d.setdefault("board", {}).setdefault("design_settings", {})
rules = ds.setdefault("rules", {})
rules.update({"min_clearance": 0.6, "min_connection": 0.6, "min_copper_edge_clearance": 0.5,
              "min_hole_clearance": 0.5, "min_hole_to_hole": 0.5, "min_track_width": 0.6,
              "min_through_hole_diameter": 0.6, "min_via_diameter": 1.0, "min_via_annular_width": 0.3,
              "min_text_height": 0.8, "min_text_thickness": 0.1})
sev = ds.setdefault("rule_severities", {})
sev.update({"silk_overlap": "ignore", "silk_over_copper": "ignore", "text_height": "ignore",
            "footprint_type_mismatch": "ignore", "lib_footprint_issues": "ignore", "lib_footprint_mismatch": "ignore",
            "missing_courtyard": "ignore", "isolated_copper": "ignore", "copper_sliver": "warning"})
ds["track_widths"] = [0.6, 1.0]
ns = d.setdefault("net_settings", {})
classes = ns.setdefault("classes", [])
found = False
for c in classes:
    if c.get("name") == "Default":
        c.update({"clearance": 0.6, "track_width": 0.6, "via_diameter": 1.6, "via_drill": 0.9}); found = True
if not found:
    classes.append({"name": "Default", "clearance": 0.6, "track_width": 0.6, "via_diameter": 1.6, "via_drill": 0.9,
                    "bus_width": 12, "wire_width": 6, "line_style": 0, "diff_pair_gap": 0.6, "diff_pair_width": 0.6,
                    "diff_pair_via_gap": 0.6, "microvia_diameter": 1.0, "microvia_drill": 0.6,
                    "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)"})
json.dump(d, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("pro fixed")
