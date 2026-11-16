# -*- coding: utf-8 -*-
"""Воздушный патч КП 2,45 ГГц: стойки 6 мм вместо 5 (вопрос пользователя 16.11). Мелкая сетка, SMA + кабель как в итоге."""
import json, sys
sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl
P0 = json.load(open(r"C:\WORK\patch24\thick_fr4\final_air.json", encoding="utf-8"))
de = pl.start_de()
for ga in [float(x) for x in sys.argv[1].split(",")]:
    P = dict(P0)
    P["ga"] = ga
    P["h"] = P["hb"] + ga + P["td"]
    tag = "ga%g_fine" % ga
    m = pl.run_design(de, P, tag, mesh=pl.MESH_FINE)
    print(pl.summary_line(tag, m), flush=True)
    json.dump({k: m[k] for k in ("vswr_max", "vswr_at", "f_vswr_min", "ell_min_cone", "ell_broadside", "hpbw",
                                  "grhcp_bs_dbi", "eff_tot")}, open(pl.ROOT / ("res_%s.json" % tag), "w"), indent=1)
