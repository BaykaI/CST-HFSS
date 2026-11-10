---
name: viv7kv-compact-vivaldi
description: "Compact HV Vivaldi 0.5–5 GHz for PPM0731 (7 kV, N connector), 4-element array, target at 10 m; C:\\WORK\\viv7kv. No resistors (HV); VSWR ≤1.5 from 0.5 GHz; size ≤350×350 (300×300 better, 250×250 ideal)"
metadata:
  node_type: memory
  type: project
  originSessionId: 840aaf6e-1a11-4b94-867e-2d0ce2a24745
  modified: 2026-10-17T18:29:00.745Z
---

Started 14.10.2026. Requirements:
- Band 0.5–5 GHz. In the model, the user wants VSWR ≤1.5 from 0.5 GHz.
- **Leaf envelope at most 350×350 mm, 300×300 is better, 250×250 is ideal** (said by the user 14.10).
- Array of 4 elements, each with its own Megaimpulse PPM0731. A 1:4 power divider for low-power tests comes later.
- Purpose: "sterilizing a field from bacteria", target at 10 m. Flagged to the user: radiated field there is 3 orders below published thresholds.

PPM0731 datasheet (photo from the user): 6–7 kV, positive, rise 120 ps typical (<200), FWHM 350 ps typical (<500), 10 kHz, jitter <20 ps RMS, N output. An unmatched load is allowed with a cable of 0.5 m or more.

**The antenna must be DC-isolated** (user, 16.10 21:13). The frame closes the core to the braid: core → tab → left leaf → left half-frame → crossbar soldered to the tube. Fix: a gap in the left crossbar bridged by a capacitor (v7lib params cdc pF, dcx, dcg, ldc nH; td7 probe U_разрыв_рамки; hvq skips U_* probes).

- DC sweep (lumped C in the crossbar gap): even 10 pF gives the same VSWR as a closed frame (1.86–1.88). Voltage on the capacitor at 7 kV is 0.23 kV for 10 pF, 0.07 kV for 30 pF, 0.02 kV for 100 pF; an open gap gets 6.9 kV and VSWR 2.0.
- The user called the film "sandwich" in an L-shaped housing "terribly bulky". Compact options: 2× HV MLCC 1812 C0G 47 pF (2–3 kV) across a 1.5 mm gap, either in the left side bar with a small PE clip (dcy mode) or at the tube inside the insert (dcx ≈ ro + 4.75, brass lug on the tube).
- **No soldered capacitors (chip/MLCC) — the user said 16.10 22:13.** The DC break must be structural.
  - Main option: open the frame at the tube (left crossbar ends 5 mm from the tube; cdc 0, dcx 7, dcg 5; PE rib of the insert in the gap, about 7 kV across it).
  - Fallback: a ~15 pF brass half-sleeve on the tube over PTFE film.
- Corner fix: the side-bar top stuck out past the rounded leaf back corner. Use wtop 16 so the bar top sits inside the leaf.
- 17.10 night results:
  - 220 open (DCO5): VSWR 1.94.
  - **N200_82aac6e9** (200×200 open frame, 194×182 metal): VSWR ≤2.05, mean 1.31, η ≥0.88, rE 6.16; air 0.90, tri 0.61, PE 2.78.
  - Same shape with the half-sleeve (hs 15 → ~17 pF, N200HS): VSWR ≤1.86–1.88, rE 6.10; film about 1.7 kV/mm.
  - A gap of 4/5/6 mm changes VSWR by ≤0.03.
  - The user asked how the gap is held. Answer: a PE rib of the insert body sits in the gap, plus a PE pin Ø3 through the crossbar (added in CAD).
- **17.10 05:00 FINAL N200H_a8bd7edb** (200×200, half-sleeve hs 15 ≈17 pF on PTFE 0.25; metal 193×182):
  - VSWR ≤1.82, mean 1.34, 81 % ≤1.5, η ≥0.92, rE 6.0 kV;
  - air 0.97, tri 0.66, PE 2.48 kV/mm.
  - **N180_1c69d908** (180×180, half-sleeve; 174×169): VSWR ≤2.01, η ≥0.89, rE 5.7.
  - PDFs: parts/Вивальди_7кВ_изготовление_и_сборка_<tag>.pdf (N200H 18 pages, N180, N200 open 17 pages); comparison in parts/img/size_compare.png.
  - Robustness: film 0.35 mm (≈12 pF) VSWR ≤1.81. A real 0.5 m cable to a 220 mm generator wall (cabtest.py, gp plate) gives VSWR ≤1.77, and 1.76 with 3 ferrites, so the cable does not spoil the match.
  - **17.10 the antenna input is an N jack.** Use a 4-hole flange N jack for RG-213 on a ~104 mm RG-213 piece inside the antenna.
    - The insert grows downward by a PE cup to Lbk 80, thickened to z ±13.5; the flange takes 4 nylon M3 screws.
    - Generator side: an N(m)–N(m) RG-213 cable ≥0.5 m; ferrites are optional and go on that cable.
    - Model N200N2 (nconn 1, Lbk 80, Lext 125): VSWR ≤1.81, the connector does not spoil the match. PDF: Вивальди_…_N200N2.pdf.
    - A UT-250 semi-rigid version (N200SR) gives VSWR 1.86 and is more compact, but the balun would have to be cut in the semi-rigid outer — rejected.
  - **17.10: the user rejected the film** ("looks unreliable").
    - Minimum capacitance at 200 is only 3 pF: VSWR 1.85 (6 pF → 1.89, 10 pF → 1.82); the open frame gives 2.05.
    - **FINAL N200T**: half-sleeve brass ½ tube Ø13×1, L 20, on a ½ PTFE tube 9×1 (1 mm wall), hs 20, df 1, ts 1 → ≈5 pF; N jack (base N200N2).
    - Result: VSWR ≤1.80, η ≥0.92, rE 6.0; about 0.95 kV/mm on the bushing.
    - Balun tube lengthened to 59 mm so the braid band stays below the half-sleeve. PDF: Вивальди_…_N200T.pdf.
  - **17.10 19:00: the housing will be 3D-printed**, and the bushing is printed from the same plastic.
    - Model N200P: eps_b 2.7, tand_b 0.01, bushing dfm 1.5 (eps 2.7 via df 1.1667), half-sleeve Ø14×1.
    - Result: VSWR ≤1.72, η ≥0.93, rE 5.68 (−5 % from tanδ losses); plastic 2.39 kV/mm, bushing 0.66 kV/mm.
    - No PLA. Prefer PP (low loss). Soldering order: right leaf first, then bushing + left leaf, then the core with a heat sink.
    - optfull got hv_pe. PDF: Вивальди_…_N200P.pdf (19 pages, 15 steps).
    - **FINAL N200P2_8ba9c5d3** (14 evals, optimum is flat): VSWR ≤1.70, mean 1.36, η ≥0.93, rE 5.74; air 0.93, tri 0.62, plastic 2.43, bushing 0.65. PDF: Вивальди_…_N200P2_8ba9c5d3.pdf.
  - Regenerate for any tag: mk_summary + export_geom (CST Python) → build_parts + make_sheets <tag> … make_pdf (system Python).
- 16.10 22:00: the user asked for 8 h autonomous work (until about 06:00 17.10) fighting both the antenna size and the DC-spacer size. Optimize with a closed frame (faster); verify the final design with the capacitor.

**Resistors and resistive loading are NOT allowed.** The user said so on 14.10: at 7 kV peak (about 1 MW on 50 Ω) they flash over. Only lossless solutions are allowed.

**Do not compare with the TEM horn 11×13×40.** The user said so on 15.10: our horn model (flat plates, lumped port, no taper) did not come out right, and the real horn's VSWR is better.

Tools in C:\WORK\viv7kv:
- v7lib: vivfeed full feed, frame wl/hl, watchdog, local-only acceleration.
- fullq: queue of the lean full model — no ferrites, cable 130 mm, margin 100 mm, about 3.5–6 min per run. It matches the full model.
- optfull: Nelder–Mead on the full model, with disk cache.
- td7: breakdown check with the PPM0731 pulse.
- rep7: comparison plots.
- p7: radiated pulse.
- v7fast: fast model, unreliable in details.

Ferrites have no effect in the model but triple the run time. Leave them out of the model and keep them in the product.

Findings:
- The low-frequency ripple is reflection from the aperture.
- Effective lossless levers: a short PE insert in the slot (Lb about 25–30 mm), fast slot opening (R·L about 9–13), a large tip fillet ft (60–90).
- No effect: frame, balun, wider base xa, block cross-section.
- A full PE slab improves VSWR but halves rE — rejected.

Night of 14→15.10 (lean full model):
- 350×350 (C350_96f1aa35): VSWR ≤1.65 on 0.5–5 GHz, 78 % of the band ≤1.5, rE 8.84 kV.
- 300×300 (D300_c181c281): VSWR ≤1.77, 70 % ≤1.5, rE 8.65 kV.
- Breakdown at 7 kV: air at the slot edges about 3.0 kV/mm (norm ≤3, ≤4 for sub-ns), PE 2.3–2.7 kV/mm.

15.10 results:
- A compact 50 mm feed behind the leaves changes the low end, so optimize with it from the start.
- Leaves 350×300 + 50 mm feed (envelope about 350×350, G350_1cc741e4): VSWR ≤1.79 on 0.5–5 GHz, 71 % ≤1.5, rE 8.95 kV. Radiation efficiency 0.975–1.0, total efficiency 0.93–0.98.
- VSWR 1.5 over the whole band is not reachable with this topology within 350×350 (limit about 1.7–1.8).
- Average power is only 2.6–3.2 W (0.26 mJ × 10 kHz), so the antenna does not heat up. The generator itself draws about 55 W.

15.10 16:05 the user asked for 16 h of autonomous work: reduce the size while keeping normal efficiency including mismatch. If progress stalls, go to literature and new approaches. Candidate: Koshelev's combined antenna.

**15.10 breakthrough — Koshelev / XJTU combined antenna (ca2.py):**
- Structure: TEM horn whose electrode follows a Klopfenstein impedance profile from 50 Ω to about 130 Ω, curved by height h(y). The magnetic dipole is a loop: a top strip about 40 mm wide from the aperture edge back, plus a rear wall down to the base. Under the apex sits a PE insert: g about 3 mm, width computed for PE, Lpe 30–40 mm. **This insert cured the 3–5 GHz band.**
- Literature: Wang & Xie, IEEE TAP 2017 (Klopfenstein CA); AMEREM 2018 — 18×7.5×15 cm, f_low 382 MHz.
- With the real RG-213 feed from below (coax=1):
  - CX180 (L180 × W104 × H150): VSWR ≤1.75 on 0.5–5 GHz, total efficiency ≥0.92, rE 5.64 kV.
  - CX150: VSWR 2.33 only at 0.5 GHz.
  - CX130: 2.75 at 0.5 GHz.
- rE is lower than the Vivaldi (8.95 kV at 350×350) — that is the price of the small aperture. Mass from 1 mm sheet is about 0.2 kg.
- User priorities: compact, **light** (that is why the horn was rejected), manufacturable (PCB / milled sheet / 3D-printed plastic), **no vacuum**.
- Tools: optca.py (script = ca2.py), mkcfg_ca.py, tdca.py (breakdown), geomca.py (3D view), chain_cx.sh.

16.10: **the user rejected bending** — "nearly unrealistic to make". Only flat parts are allowed: PCB, milled plate, 3D-printed plastic. A combined antenna with a flat electrode gives only rE 3.5 kV, so it is dropped.

**Final result (flat Vivaldi + flat frame in the same plane; the leaves and frame are one flat part, plus a PE insert and solder):**
- **K220F_d0b529f1** — envelope 220×220 including the feed:
  - VSWR ≤1.73 on 0.5–5 GHz; mismatch efficiency ≥0.93, total ≥0.91;
  - rE 6.6 kV at 7 kV;
  - air at the edges ≤3.0 kV/mm, PE 2.1 kV/mm;
  - metal 0.20 kg in 3 mm AMg3.
- J250F_175b4853 (250×250 + frame): VSWR ≤1.92, rE 7.4 kV.
- K220 without frame: VSWR 2.22.
- The frame was optimized jointly with the shape: in optfull, hl ranges 20–44.

16.10 afternoon — kant + breakdown inside the objective (optfull: hv, hv_air 2.5, hv_tri 1.0; td7 runs probes on every variant; hvq.hv_classify sorts each probe by the medium it actually sits in).
- **FINAL KE220_0587b7b7:** 220×220 + frame + PE kant ⌀7 to y≈105.
  - VSWR ≤1.77 on 0.5–5 GHz, mean 1.29;
  - rE 6.57 kV;
  - at 7 kV: air ≤2.05 kV/mm, triple point 0.73, PE 2.51.
- Kant lessons:
  - Thin kants that do not close the narrow part of the slot leave a thin air layer with field up to 4.3 kV/mm. In the narrow part the plastic must fill the whole gap: extend the insert as a tongue along the slot, then use separate kants.
  - The insensitive points: tolerances (εr 2.25–2.4, xe ±0.05, Lb ±3) keep VSWR ≤1.91.
  - Ferrites change nothing.
  - 2 mm leaves are acceptable (air 2.85).
- 16.10 evening, KE220 tolerances (chain_A): VSWR 1.74–1.86, rE 6.45–6.59, but air rose to 3.1–3.3 (xe+0.05, ysl−10, ferrites, Lb+3). It is always at probe щель_y40_центр: the ⌀7 kants overlap below y≈35 and leave a 0.3 mm air gap at y≈40.
- **Tongue fix** (v7lib build_v7r, params ytg and tzg = PE plate 2·rsl thick that fills the slot from Lb to ytg and wraps the edges; td7/hvq know it): TG70 drops air to 1.18, TG90 to 1.08, triple point 0.74. VSWR gets worse (TG70 1.90@1.23 GHz, TG90 1.82). Optimization T220 has ytg as a variable (optfull LIM ytg 45–120, clipped to ≤ ysl−5), then N200.
- 16.10 evening: part pictures and an assembly comic in C:\WORK\viv7kv\parts.
  - Pipeline: export_geom.py (CST Python) → geom_<tag>.json → build_parts.py (system Python 3.12: CadQuery 2.8 + VTK 9.6) → stl → render.py (offscreen VTK) → make_sheets.py → img/00–08 and comic_1/2.
  - Decomposition: 2 mirror leaves with frame halves; tube; insert body z −8…+5 with the tongue rib; lid z +5…+8; kants (U-part on 70–105, upper shelf on 30–70); gel joints; 4 PA6 M4 screws.
  - Pitfalls:
    - matplotlib with Calibri drops ASCII glyphs; use Arial and Ø instead of ⌀.
    - CadQuery union with a swept rim fails in clean(); use clean=False.
    - VTK projection after Finalize returns 0; use the composite matrix.
- Pair coupling (arr2.py; x = side by side in the leaf plane, center spacing): x250 gives −12.6 dB at 0.5 GHz, −16 at 0.7, below −24 above 1 GHz; VSWR 1.82. A pair run takes about 8 min.

Presentation for the course: C:\WORK\pres_claude_cst — PowerPoint via win32com (build_deck.py), 15 slides.

Related: [[viv12kv-hv-vivaldi]], [[feedback-watch-runtime]].

**10.11.2026 производственный пакет** «Антенны в продакшн\Вивальди\Вивальди_ВВ_7кВ_компактная_200x200_вход_N_корпус_PP_0.5-5ГГц», шифры МГТУ.464656.481 (СБ) и детали 482–489 (блок 481–499 в ПРАВИЛА_КД.md). Генераторы C:\WORK\viv7kv\pkg (build_parts7.py, check_asm.py с попарными пересечениями, проверкой сдвигом по сборке и подсчётом тел, drawings_gost7/simple7, make_package7). Две независимые проверки: исходный build_parts давал непересобираемую крышку, воздушные каналы в горле (гнёзда по острому контуру при кромке R1,5) и серп под срезом трубки; теперь гнёзда = вычитание реальных деталей, пересечения 0. Модель посчитана с пластиком eps 2,7 tg 0,01, в КД PP: контрольный пересчёт N200P2_PP (eps 2,25) подготовлен в pkg\N200P2_PP_как_посчитать.txt (с доп. датчиком у угла перемычки, зазор 1,8 мм, оценка до ~3 кВ/мм), ещё не запущен.
