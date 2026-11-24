# -*- coding: utf-8 -*-
"""cell.metrics для XD: формулы двухпортовой раскладки применены к портам 1 и 2 (обе линии щели A)."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
for tag in sys.argv[1:]:
    z, m = post.load(tag); f = z["f"]
    s11, s22, s12, s21 = (post.g(z, 1, 1), post.g(z, 2, 2), post.g(z, 1, 2), post.g(z, 2, 1))
    gR = (s11 - s22) / 2 - 1j * (s12 + s21) / 2
    gL = (s11 - s22) / 2 + 1j * (s12 + s21) / 2
    rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5); al = (f >= 10.7) & (f <= 14.5)
    o, _ = post.analyze(tag)
    print("%s: по формулам cell.metrics из портов 1 и 2: vA %.3f vB %.3f vR_rx %.3f vL_tx %.3f | в metrics.json: vA %.3f vB %.3f vR_rx %.3f vL_tx %.3f | post (полное, без цепи): приём R %.3f, передача L %.3f; линейные каналы A %.3f, B %.3f" % (
        tag, post.vs(s11)[al].max(), post.vs(s22)[al].max(), post.vs(gR)[rx].max(), post.vs(gL)[tx].max(),
        m["vA"], m["vB"], m["vR_rx"], m["vL_tx"], post.vs(o["eR"])[rx].max(), post.vs(o["eL"])[tx].max(),
        post.vs(o["s11"])[rx | tx].max(), post.vs(o["s22"])[rx | tx].max()))
