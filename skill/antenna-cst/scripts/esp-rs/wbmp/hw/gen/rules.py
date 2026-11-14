"""Design rules for wbmp-board (JLCPCB 2-layer standard capabilities).

pcbnew's BOARD.Save() rewrites the .kicad_pro with defaults, so call
apply() after every save.
"""
import copy
import json

CLEARANCE = 0.15      # 0.65 mm pitch SOT-23-8 / SOT-363 need < 0.2
TRACK = 0.2
POWER_TRACK = 0.3
VIA_D, VIA_DRILL = 0.6, 0.3
POWER_NETS = ['VBUS', '3V3_USB', '+3V3', 'VTREF', 'TPWR', 'TPWR_SW']


def apply(pro_path):
    d = json.load(open(pro_path, encoding='utf-8'))
    r = d['board']['design_settings']['rules']
    r.update({'min_clearance': CLEARANCE, 'min_track_width': 0.15, 'min_through_hole_diameter': 0.3,
              'min_via_diameter': 0.5, 'min_hole_clearance': 0.25, 'min_copper_edge_clearance': 0.3})
    ns = d['net_settings']
    dflt = next(c for c in ns['classes'] if c['name'] == 'Default')
    dflt.update({'clearance': CLEARANCE, 'track_width': TRACK, 'via_diameter': VIA_D, 'via_drill': VIA_DRILL})
    pw = copy.deepcopy(dflt)
    pw.update({'name': 'Power', 'track_width': POWER_TRACK, 'priority': 0})
    ns['classes'] = [dflt, pw]
    ns['netclass_patterns'] = [{'netclass': 'Power', 'pattern': n} for n in POWER_NETS]
    json.dump(d, open(pro_path, 'w', encoding='utf-8'), indent=2)
