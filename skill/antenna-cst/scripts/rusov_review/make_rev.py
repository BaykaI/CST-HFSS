# -*- coding: utf-8 -*-
"""Вставки по рецензии в копию ENG-версии; новый текст выделен жёлтым, [в скобках] — что заполнить авторам."""
import copy, docx
from docx.enum.text import WD_COLOR_INDEX
d = docx.Document("src_ENG.docx")
P = d.paragraphs
A = [  # после п. 19 (Preliminary Analytical Estimation)
"For a tapered dielectric rod, the first-order sizing follows the surface-wave (end-fire) antenna theory [1], [19]. "
"The rod length L is chosen from the Hansen–Woodyard condition for the maximum directivity of an end-fire radiator,",
"(πL/λ0)(ξav − 1) = π/2,                                                            (1)",
"where λ0 is the free-space wavelength and ξav = c/vav is the slowing factor of the HE11 surface wave averaged along the rod. "
"The taper profile provides this average value: at the feed the diameter is close to the waveguide diameter, so the field is tightly "
"bound to the rod, and towards the tip the diameter decreases until the wave is loosely bound and radiates. "
"If (1) is satisfied, the directivity is estimated as",
"D0 ≈ kD L/λ0,  kD ≈ 7…8.                                                         (2)",
"Dielectric losses are estimated through the attenuation constant of the guided wave (for ξ ≈ 1)",
"α = 27.3 ε tanδ Kα/λ0  [dB/m],                                                   (3)",
"where Kα is the fraction of the guided power propagating inside the rod. The radiation efficiency is η = exp(−2αL) "
"(α in Np/m), and the gain is G0 = ηD0.",
]
B = [  # после п. 44 (gain, conducting-screen)
"The measurements were performed [in an anechoic chamber / on a laboratory bench with absorber-covered surroundings] "
"using a [type] vector network analyzer calibrated at the waveguide flange [calibration kit, method]. "
"In the conducting-screen method, the antenna radiates towards a flat metal screen of [A × B] mm placed normal to the rod axis "
"at a distance d. The wave reflected by the screen adds an oscillating component to the input reflection coefficient, whose "
"amplitude is |Γs| = Gλ0/(8πd), so that",
"G = 8πd|Γs|/λ0.                                                                    (4)",
"The screen was moved over d = [d1…d2] mm, so the antenna–image separation 2d exceeded the far-field distance 2L²/λ0 = 70 mm. "
"Since |Γs| is taken as the half-swing of the oscillation versus d, stationary reflections (antenna mismatch, flange, residual "
"directivity error of the calibration, fixed surroundings) do not enter (4). With the screen removed, the background reflection "
"level was [−X] dB, i.e. [Y] dB below |Γs|.",
"The contributions to the gain uncertainty are: the screen position error δd = ±[0.1] mm, giving 4.34δd/d ≈ ±[0.01] dB; "
"the screen tilt δθ = ±[0.5]°, which shifts the reflected beam by 2δθ and reduces |Γs| by less than 0.01 dB for the estimated "
"half-power beamwidth of about 40°; the finite size and conductivity of the screen, [≤ 0.1] dB; the analyzer uncertainty of |Γs| "
"at the [−25] dB level, ±[0.2] dB; the scatter over 20 screen positions, s = [ ] dB, with the standard error s/√20 = [ ] dB. "
"The combined expanded uncertainty (k = 2) is ±[0.4] dB, which is comparable to the 0.39 dB difference between the measured "
"and simulated gain.",
]
C = [  # после п. 36 (ABS, ε, tanδ) — числа примера из ручного расчёта
"For the design example at 34 GHz (λ0 = 8.817 mm), L = 17.6 mm = 1.996λ0 and Kα = 0.526 give D0 = 15.97 by (2) with kD = 8, "
"α = 21.5 dB/m by (3), η = 0.917, and G0 = 14.64 (11.65 dB). The rod diameter decreases linearly from 0.816λ0 at the "
"waveguide aperture to 0.227λ0 at the tip (Fig. 1).",
]
def insert_after(p, texts):
    cur = p
    for t in texts:
        e = copy.deepcopy(p._p)
        for r in list(e):
            if r.tag.endswith('}r') or r.tag.endswith('}hyperlink'): e.remove(r)
        cur._p.addnext(e)
        np_ = docx.text.paragraph.Paragraph(e, p._parent)
        run = np_.add_run(t); run.font.highlight_color = WD_COLOR_INDEX.YELLOW
        if t.lstrip().startswith(("(πL", "D0 ≈", "α = 27", "G = 8π")):
            np_.paragraph_format.first_line_indent = 0
        cur = np_
p19, p36, p44 = P[19], P[36], P[44]
assert p19.text.startswith("If necessary, matching") and p36.text.startswith("Acrylonitrile") and p44.text.startswith("The antenna gain was")
insert_after(p44, B); insert_after(p36, C); insert_after(p19, A)
d.save("Rusov_ENG_rev1.docx"); print("ok")
