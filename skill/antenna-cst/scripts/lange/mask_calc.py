# -*- coding: utf-8 -*-
"""Маска над гребёнкой: размеры с маской и чувствительность. Пишет results/synth_mask.json."""
import sys, os, json
import synth as S
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, 'results', 'synth_real.json'), encoding='utf-8'))
out = []
MK = (3.5, 25e-6)
for h in (0.51, 0.71, 0.764, 0.964):
    b = [d for d in R['synth'] if d['N'] == 4 and abs(d['h_mm'] - h) < 1e-9][0]
    w2, s2, r, ok = S.design_fdm(4, h * 1e-3, 45e-6, 4.35, 2.9, x0=(b['w_mm'] * 0.85e-3, b['s_mm'] * 1.3e-3), mask=MK)
    L = S.quarter_len(r['epse'], r['epso'])
    m = S.band_metrics(r['Ze'], r['Zo'], r['epse'], r['epso'], L)
    d = {'N': 4, 'h_mm': h, 't_um': 45, 'er': 4.35, 'mask_eps': 3.5, 'mask_um': 25, 'ok': bool(ok), 'w_mm': w2 * 1e3, 's_mm': s2 * 1e3,
         'eps_e': r['epse'], 'eps_o': r['epso'], 'L_mm': L * 1e3, 'ideal': m, 'W_mm': 4 * w2 * 1e3 + 3 * s2 * 1e3}
    # без маски при этих же размерах
    r0 = S.fdm_rich(4, b['w_mm'] * 1e-3, b['s_mm'] * 1e-3, h * 1e-3, 45e-6, 4.35, mask=MK)
    d['mask_on_unmasked_design'] = {'Z0': r0['Z0'], 'CdB': r0['CdB']}
    tol = []
    for name, dw, mk in (('номинал', 0, MK), ('палец -30 мкм, зазор +30 мкм', -30e-6, MK), ('палец +30 мкм, зазор -30 мкм', 30e-6, MK),
                         ('ε маски 3,0', 0, (3.0, 25e-6)), ('ε маски 4,0', 0, (4.0, 25e-6)),
                         ('маска 10 мкм над медью', 0, (3.5, 10e-6)), ('маска 40 мкм над медью', 0, (3.5, 40e-6)),
                         ('маски нет', 0, None)):
        rr = S.fdm_rich(4, w2 + dw, s2 - dw, h * 1e-3, 45e-6, 4.35, mask=mk)
        mm = S.band_metrics(rr['Ze'], rr['Zo'], rr['epse'], rr['epso'], L)
        tol.append({'name': name, 'Z0': rr['Z0'], 'CdB': rr['CdB'], 'imb_min': mm['imb_min_dB'], 'imb_max': mm['imb_max_dB'],
                    'S11': mm['S11_max_dB'], 'iso': mm['iso_min_dB']})
    d['tol'] = tol
    out.append(d)
    print(h, round(w2 * 1e3, 4), round(s2 * 1e3, 4), ok, round(L * 1e3, 3), [(t['name'], round(t['Z0'], 1), round(t['CdB'], 2)) for t in tol], flush=True)
json.dump(out, open(os.path.join(HERE, 'results', 'synth_mask.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
