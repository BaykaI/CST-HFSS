---
name: reshetca2-ka-rod-array
description: "User's Ka 34 GHz 20-rod 'plus' array reshetca2 (Rusov element): found bugs, fixes, pitch/layout study 11.10.2026 — results in C:\\Users\\koste\\HFSS\\reshetca2_review"
metadata:
  node_type: memory
  type: project
  originSessionId: 94dbf1ad-94b1-4897-aa85-ba8c8a00ed0b
  modified: 2026-10-11T16:52:09.512Z
---

User sent `Downloads\reshetca2.cst` (no results): 20 ABS rods (ε 2.4) in round guides ⌀5.8→⌀7.2, "plus" 6×6 minus 2×2 corners,
pitch 8 mm, taper 0.943/0.726/0.347, 32–35 GHz, element = Rusov article rod with tip ⌀1.
Bugs found: (1) TE11 port polarization not fixed → random per port/run (cross-pol, D_co 9 dBi instead of 22);
(2) plate material Vacuum + tubes not joined → open annular slot r 3.15–3.6 at the ⌀5.8/⌀7.2 step → active VSWR spikes to 3.5
at 33.3/34.9 GHz (closing it: 1.5); (3) lossless ABS; (4) mesh 8/λ (12 is converged).
Study (CST, mesh 12, ABS tgδ 0.0055, plate, symmetry x mag / y el, ports only in 1st quadrant): plus pitch 7.8…10 — D 22.2→24.2,
SLL −11 at d 10; filled layouts beat the plus: 5×5 d8 (39.7 mm) D 23.3–23.6 (+1 dB, −31 % area), 21-el 5×5−corners same size
≈ plus D with lower SLL, 6×6−corners (32) in plus footprint +2 dB, 4×4 d9 (34.7 mm) = plus D but SLL −13. Element retuned
(sleeve 17.28, stub ⌀2.23×2.59, protrusion 1.38): active VSWR ≤ 1.20–1.26 in 33–35 GHz. Rods 28→40 mm: only +0.2–0.5 dB.
Article (Downloads\XLLL_FINAL_Few_Element_Dielectric_Rod_Antenna_Array_for_Spacecraft_ref21.docx) is a PHASED array: scan
±20° (E-plane 20°: 13°, SLL −15; 20°+20°: 15°, −13). My first study was broadside only — scanning check (11.10): at d 8 every
layout gets a grating lobe at θ ≈ −45…−50° when scanned 20°: SLL −8…−12 at 34–35 GHz (plus E20 −14.4/−13.7/−8.8,
H20 −11/−10.6/−8.6, diag −11/−10/−8). Slim element (rod ⌀5.8 in ⌀5.8 guide, inner cone 24 mm) allows d 6.5: 6×6−4 in 38.8 mm
D 22.7–23.2 broadside, but at 20° a lobe at θ ≈ 56–62° (slow wave of the rod layer) −10…−12 remains; rod 16 mm keeps D,
lobe moves to ~67°, same level. Clean ±20° needs d ≈ 5.5 mm → thinner feed guide (dielectric-filled) — not done.
Modernised-article page (Russian, interactive comparison of layouts A: d 8 E1 / B: d 6.5 slim S, all 4 beam cases):
https://claude.ai/artifact/PA4RVB32nsky8xmgMZP43Q — sources in reshetca2_review\article (page_src.html + data.json + text.json, build.py).
Open question to user: real construction = metal plate or separate sleeves? Tools and data: `scripts/reshetca2/` (README there).
Related: [[cst-python-quirks]], [[antenna-library-overview]] (Rod_ABS_34GHz_статья).
