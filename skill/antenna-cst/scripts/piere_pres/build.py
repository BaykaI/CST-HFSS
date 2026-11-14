# -*- coding: utf-8 -*-
"""Презентация PIERE 2026 по статье Rusov et al. «Few-Element Dielectric Rod Antenna Array for Spacecraft Onboard Systems».
Шаблон: tpl/template.pptx (слайд 1 - титул, макет 2 - рабочие слайды с логотипом)."""
import copy, os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

D = os.path.dirname(os.path.abspath(__file__))
F = lambda n: os.path.join(D, "fig", n)
BURG, ORNG, BEIGE, INK, GREY, WHITE = (RGBColor(0x85, 0x1B, 0x33), RGBColor(0xCE, 0x74, 0x20), RGBColor(0xF4, 0xED, 0xE6),
                                       RGBColor(0x1E, 0x1E, 0x1E), RGBColor(0x5A, 0x55, 0x52), RGBColor(0xFF, 0xFF, 0xFF))

prs = Presentation(os.path.join(D, "tpl", "template.pptx"))
LAY = prs.slides[1].slide_layout
TITLE_SLIDE = prs.slides[0]


def text(sl, x, y, w, h, paras, size=16, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space=6, name=None):
    """paras: список строк или [(текст, {опции})] / списков прогонов [(текст, опции), ...]."""
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name: tb.name = name
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        if i: para.space_before = Pt(space)
        runs = p if isinstance(p, list) else [(p, {})] if isinstance(p, str) else [p]
        for t, o in runs:
            r = para.add_run(); r.text = t.replace("≤ ", "≤ ").replace("≥ ", "≥ ").replace(" = ", " = ")
            f = r.font; f.size = Pt(o.get("size", size)); f.bold = o.get("bold", bold); f.italic = o.get("italic", False)
            f.color.rgb = o.get("color", color)
            if o.get("sub"): r._r.get_or_add_rPr().set("baseline", "-25000")
    return tb


def box(sl, x, y, w, h, fill=BEIGE, line=None, shape=MSO_SHAPE.RECTANGLE, name=None):
    s = sl.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = fill
    if line: s.line.color.rgb = line; s.line.width = Pt(1.25)
    else: s.line.fill.background()
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: s.adjustments[0] = 0.06
    if name: s.name = name
    return s


def badge(sl, x, y, label, d=0.46, fill=BURG, size=16):
    s = box(sl, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    tf = s.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r = p.add_run(); r.text = label
    r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = WHITE
    return s


def pic(sl, path, x, y, w=None, h=None, name=None):
    p = sl.shapes.add_picture(path, Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)
    if name: p.name = name
    return p


def caption(sl, x, y, w, t):
    return text(sl, x, y, w, 0.3, [t], size=12, color=GREY, align=PP_ALIGN.CENTER)


def slide(title, sub, notes=""):
    sl = prs.slides.add_slide(LAY)
    for ph in sl.placeholders:
        if ph.placeholder_format.type == 3: ph.text = title          # ctrTitle
        elif ph.placeholder_format.idx == 1: ph.text = sub; ph.left, ph.top, ph.width, ph.height = Emu(371475), Emu(1040507), Inches(11.9), Emu(332399)
    if notes: sl.notes_slide.notes_text_frame.text = notes
    return sl


def bullets(sl, x, y, w, items, size=16, gap=10, mark=BURG):
    """Пункты с квадратным маркером цвета BURG (мотив логотипа)."""
    yy = y
    out = []
    for it in items:
        head, body = it if isinstance(it, tuple) else (None, it)
        box(sl, x, yy + 0.09, 0.13, 0.13, fill=mark)
        paras = [[(head + " ", {"bold": True}), (body, {})]] if head else [body]
        n = max(1, -(-int(len((head or "") + body) * size * 0.5 / 72 * 100) // int((w - 0.3) * 100)))
        h = n * size * 1.25 / 72
        out.append(text(sl, x + 0.3, yy, w - 0.3, h, paras, size=size))
        yy += h + gap / 72
    return yy


def stat(sl, x, y, w, big, small, big_size=40, fill=BEIGE, col=BURG, h=1.55):
    box(sl, x, y, w, h, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(sl, x + 0.2, y + 0.15, w - 0.4, 0.75, [big], size=big_size, bold=True, color=col)
    text(sl, x + 0.2, y + 0.15 + big_size / 72 * 1.15, w - 0.4, h - 0.3 - big_size / 72, [small], size=14,
         color=(WHITE if fill == BURG else INK))


# ---------------------------------------------------------------- 1. Титул
s = TITLE_SLIDE
for sh in list(s.shapes):
    if sh.has_text_frame and sh.text_frame.text.strip() == "Place for image":
        sh._element.getparent().remove(sh._element)
for ph in s.placeholders:
    if ph.placeholder_format.type == 3:
        tf = ph.text_frame; tf.text = ""
        r = tf.paragraphs[0].add_run(); r.text = "FEW-ELEMENT DIELECTRIC ROD ANTENNA ARRAY FOR SPACECRAFT ONBOARD SYSTEMS"
        r.font.size = Pt(30); r.font.bold = True
        ph.top = Inches(2.35); ph.height = Inches(2.6); ph.width = Inches(5.9)
    elif ph.placeholder_format.idx == 1:
        ph.top = Inches(5.25); ph.width = Inches(5.9); ph.height = Inches(1.5)
        tf = ph.text_frame; tf.text = ""
        for i, t in enumerate(("Yu. S. Rusov, O. E. Smirnov,", "D. R. Russo, K. D. Solomonov")):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); r = p.add_run(); r.text = t; r.font.size = Pt(18)
            p.space_before = Pt(0)
        p = tf.add_paragraph(); r = p.add_run(); r.text = "Bauman Moscow State Technical University, Moscow, Russia"
        r.font.size = Pt(14); r.font.color.rgb = GREY
# картинка в бордовой рамке (рамка шаблона 6,67;0,49 6,21×6,42)
pic(s, F("cover.png"), 6.67 + 0.25, 0.49 + 0.25, 6.21 - 0.5, 6.42 - 0.5, name="Cover image")
s.notes_slide.notes_text_frame.text = ("Good afternoon. Our talk presents a rapid prototyping method for millimeter-wave dielectric rod "
                                       "antennas and its use in a 20-element phased array for a spacecraft onboard antenna system.")

# ---------------------------------------------------------------- 2. Мотивация
s = slide("Motivation", "Onboard antennas of small spacecraft",
          "Small spacecraft impose severe limits on mass, size and power. Printed low-gain radiators and deployable reflectors "
          "are the two common answers; a few-element dielectric rod array sits between them.")
text(s, 0.41, 1.85, 12.4, 0.45, ["Stringent requirements: mass and overall dimensions, power efficiency, radiation-pattern accuracy [4]–[6]"],
     size=16, color=GREY)
cols = [("Printed low-gain radiators [7]", ["Compact and light", "Low gain", "No beam steering"], BEIGE, INK),
        ("Few-element dielectric rod array", ["Moderate gain, 12–13 dB per element", "Electronic beam steering",
                                              "Low-cost additive manufacturing"], BURG, WHITE),
        ("Deployable reflectors [8]", ["High gain", "Stowed for launch, deployed in orbit", "Complex mechanics"], BEIGE, INK)]
order = [0, 2, 1]
for k, (hd, items, fill, col) in enumerate(cols):
    x = 0.41 + k * 4.2
    box(s, x, 2.55, 3.95, 3.9, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, name="Card %d" % (k + 1))
    text(s, x + 0.3, 2.8, 3.4, 0.9, [hd], size=20, bold=True, color=col)
    yy = 3.85
    for it in items:
        box(s, x + 0.3, yy + 0.09, 0.13, 0.13, fill=(WHITE if fill == BURG else BURG))
        text(s, x + 0.6, yy, 3.1, 0.6, [it], size=16, color=col); yy += 0.7
text(s, 0.41, 6.65, 12.4, 0.4, [[("This work: ", {"bold": True, "color": BURG}),
                                  ("the intermediate solution, combining moderate gain with electronic beam steering", {})]], size=16)

# ---------------------------------------------------------------- 3. Методика
s = slide("Prototyping methodology", "Analytical estimation – simulation – fabrication – measurement",
          "Four stages. The key point is the feedback: the measured geometry and dielectric parameters go back into the "
          "full-wave model, so manufacturing errors are separated from material uncertainty. The whole cycle fits in one working day.")
steps = [("Analytical estimation", "Material ε, tan δ; length, diameters, taper shape; matching elements; first gain estimate"),
         ("Full-wave simulation", "Parametric 3-D model; ranges from step 1; VSWR minimized over the band"),
         ("Additive manufacturing", "FDM / SLA prototype; measured dimensions put back into the model"),
         ("Measurement", "VSWR, matching bandwidth and gain with the real waveguide feed")]
W, G, Y = 2.85, 0.33, 2.2
for k, (hd, body) in enumerate(steps):
    x = 0.41 + k * (W + G)
    box(s, x, Y, W, 2.75, fill=BEIGE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, name="Step %d" % (k + 1))
    badge(s, x + 0.25, Y + 0.25, str(k + 1))
    text(s, x + 0.25, Y + 0.85, W - 0.5, 0.7, [hd], size=18, bold=True)
    text(s, x + 0.25, Y + 1.55, W - 0.5, 1.2, [body], size=14, color=GREY)
    if k < 3:
        a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + W + 0.04), Inches(Y + 1.2), Inches(G - 0.08), Inches(0.35))
        a.fill.solid(); a.fill.fore_color.rgb = ORNG; a.line.fill.background()
# обратная связь 4 → 2
x2 = 0.41 + 1 * (W + G) + W / 2; x4 = 0.41 + 3 * (W + G) + W / 2; yb = Y + 2.75
for (ax, ay, aw, ah) in [(x4 - 0.03, yb, 0.06, 0.45), (x2 - 0.03, yb + 0.39, x4 - x2 + 0.06, 0.06)]:
    box(s, ax, ay, aw, ah, fill=ORNG)
tri = s.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(x2 - 0.14), Inches(yb + 0.02), Inches(0.28), Inches(0.25))
tri.fill.solid(); tri.fill.fore_color.rgb = ORNG; tri.line.fill.background()
box(s, x2 - 0.03, yb + 0.25, 0.06, 0.2, fill=ORNG)
text(s, x2 + 0.3, yb + 0.55, x4 - x2 - 0.6, 0.4, ["Target not met: refine the model with measured geometry, ε and tan δ"],
     size=14, color=ORNG, bold=True, align=PP_ALIGN.CENTER)
text(s, 0.41, 6.45, 12.4, 0.6, [[("Result: ", {"bold": True, "color": BURG}),
                                  ("a reproducible model–prototype–measurement cycle within a single working day; "
                                   "fabrication errors separated from dielectric-property uncertainty", {})]], size=16)

# ---------------------------------------------------------------- 4. Технология печати
s = slide("Additive manufacturing", "Choice of technology and material characterization",
          "SLA is accurate but resin permittivity varies with composition and curing. FDM filaments are more reproducible, "
          "but porosity, anisotropy, roughness and moisture affect the effective properties. Test specimens from the same "
          "filament batch can be measured with a VNA.")
cards = [("SLA – stereolithography", [("+", "High dimensional accuracy"), ("+", "Little post-processing"),
                                      ("–", "ε of photopolymer resins depends on composition, pigments, fillers, curing [14]")]),
         ("FDM – fused deposition modeling", [("+", "Thermoplastic filaments: reproducible nominal ε"),
                                              ("–", "Porosity, extrusion-path anisotropy, roughness, moisture absorption [15]")]),
         ("Dielectric characterization", [("→", "Test specimens from the same filament batch and print settings"),
                                          ("→", "Waveguide method with a vector network analyzer [15]"),
                                          ("→", "Measured ε and tan δ go into the model")])]
for k, (hd, items) in enumerate(cards):
    x = 0.41 + k * 4.2
    fill, col = (BURG, WHITE) if k == 2 else (BEIGE, INK)
    box(s, x, 1.95, 3.95, 4.95, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, name="Card %d" % (k + 1))
    text(s, x + 0.3, 2.2, 3.4, 0.8, [hd], size=20, bold=True, color=col)
    yy = 3.15
    for m, it in items:
        mc = WHITE if k == 2 else (BURG if m == "+" else ORNG)
        text(s, x + 0.3, yy, 0.35, 0.4, [m], size=20, bold=True, color=mc)
        n = len(it) // 30 + 1
        text(s, x + 0.7, yy + 0.03, 3.0, 0.3 * n, [it], size=15, color=col); yy += 0.3 * n + 0.35

# ---------------------------------------------------------------- 5. Излучатель
s = slide("Ka-band dielectric rod radiator", "Design example: conical ABS rod fed through a waveguide transition",
          "Dimensions are given in wavelengths at the centre frequency. ABS with eps 2.4 and tan delta 0.0055 from Q-band "
          "measurements. The initial geometry from the analytical estimate was refined by parametric simulation.")
pic(s, F("f1.png"), 0.41, 2.45, w=7.4, name="Fig. 1")
caption(s, 0.41, 2.45 + 7.4 * 558 / 1132 + 0.1, 7.4, "Cross-section of the dielectric rod radiator")
x = 8.25
stat(s, x, 2.0, 2.2, "ABS", "rod material", big_size=32, h=1.35)
stat(s, x + 2.4, 2.0, 2.2, "ε = 2.4", "tan δ = 0.0055 [13]", big_size=32, h=1.35)
bullets(s, x, 3.7, 4.65, [("Taper", "2λ long, tip ⌀0.227λ"),
                         ("Feed", "brass circular waveguide with a rectangular-to-circular transition"),
                         ("Optimization", "geometry refined to minimize reflection over the band, with manufacturing "
                                          "and assembly constraints")], size=16)

# ---------------------------------------------------------------- 6. Изготовление
s = slide("Prototype fabrication", "FDM printing of ABS and assembly with the waveguide feed",
          "Filament dried, 0.2 mm nozzle, solid concentric infill with extrusion along the rod axis to reduce porosity "
          "and anisotropy, then fine abrasive finishing. Actual rod and transition dimensions were measured and used in the model.")
steps = [("Filament dried", "before printing"), ("Nozzle 0.2 mm", "solid concentric infill"),
         ("Extrusion along the rod axis", "less porosity and anisotropy"), ("Fine abrasive finishing", "after printing"),
         ("Dimensions measured", "and introduced into the model, together with the transition")]
yy = 1.95
for k, (hd, body) in enumerate(steps):
    badge(s, 0.41, yy, str(k + 1), d=0.42, size=14)
    text(s, 1.0, yy - 0.02, 5.0, 0.8, [[(hd, {"bold": True})], body], size=16, space=0)
    yy += 0.95
pic(s, F("f2.png"), 6.25, 2.95, w=6.65, name="Fig. 2")
caption(s, 6.25, 2.95 + 6.65 * 547 / 1262 + 0.15, 6.65, "Printed radiator with a waveguide transition")

# ---------------------------------------------------------------- 7. КСВН
s = slide("Input matching", "VSWR of the radiator: 1 – simulation, 2 – measurement",
          "The resonance position and the overall shape are reproduced. The small frequency shift comes from deviations in "
          "the cone dimensions and in the dielectric properties. At VSWR not above 1.2 the relative bandwidth is at least 7 percent.")
pic(s, F("f3.png"), 0.41, 1.85, h=5.3, name="Fig. 3")
x = 8.0
stat(s, x, 1.95, 4.9, "≥ 7 %", "relative impedance-matching bandwidth at VSWR ≤ 1.2", big_size=48, fill=BURG, col=WHITE, h=1.75)
bullets(s, x, 4.05, 4.9, [("Agreement:", "resonance position and response shape reproduced"),
                         ("Small frequency shift:", "cone dimensions and dielectric properties of the printed material")], size=16)

# ---------------------------------------------------------------- 8. КУ
s = slide("Antenna gain", "Conducting-screen method [16]",
          "Three independent values: analytical 11.65, full-wave 12.46, measured 12.85 dB averaged over 20 screen positions. "
          "The spread does not exceed 1.2 dB. These are results for a single prototype, so repeatability is not yet characterized.")
vals = [("11.65 dB", "Analytical estimate", "approximate calculation with dielectric losses"),
        ("12.46 dB", "Full-wave model", "parameterized geometry, specified dielectric properties"),
        ("12.85 dB", "Experiment", "planar conducting screen, averaged over 20 positions")]
for k, (v, hd, body) in enumerate(vals):
    x = 0.41 + k * 4.2
    fill, col = (BURG, WHITE) if k == 2 else (BEIGE, INK)
    box(s, x, 1.95, 3.95, 2.45, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, name="Gain %d" % (k + 1))
    text(s, x + 0.3, 2.15, 3.4, 0.8, [v], size=44, bold=True, color=(WHITE if k == 2 else BURG))
    text(s, x + 0.3, 3.05, 3.4, 1.3, [[(hd, {"bold": True})], body], size=16, color=col, space=2)
text(s, 0.41, 4.7, 4.0, 1.0, ["≤ 1.2 dB"], size=54, bold=True, color=ORNG)
text(s, 0.41, 5.65, 4.0, 0.5, ["discrepancy between all three methods"], size=16)
text(s, 4.61, 4.75, 8.3, 0.4, ["Residual deviation is attributed to:"], size=16, bold=True)
bullets(s, 4.61, 5.2, 4.1, ["finite size and conductivity of the screen", "residual calibration errors in the feed path",
                           "screen-alignment accuracy"], size=15, gap=4)
bullets(s, 8.81, 5.2, 4.1, ["fabrication tolerances", "dielectric-property uncertainty of the printed material"], size=15, gap=4)

# ---------------------------------------------------------------- 9. Решётка
s = slide("Antenna array model", "Cross-shaped few-element phased array, N = 20",
          "Two orthogonal linear subarrays on a regular grid, isolated waveguide channels, spacing 0.9 lambda. "
          "Cosine-on-a-pedestal amplitude with edge parameter 0.3. Phase shifters can be controlled by pulse duration [18].")
pic(s, F("f4.png"), 0.41, 1.85, h=5.3, name="Fig. 4")
x = 7.6
stat(s, x, 1.95, 2.55, "N = 20", "radiators in a cross", big_size=34, h=1.4)
stat(s, x + 2.75, 1.95, 2.55, "d = 0.9λ", "element spacing [17]", big_size=34, h=1.4)
bullets(s, x, 3.65, 5.3, [("Layout:", "two orthogonal linear subarrays – 2-D steering with fewer elements than a full planar array"),
                         ("Feed:", "isolated waveguide channels"),
                         ("Amplitude:", "cosine on a pedestal, Δ = 0.3 [19]"),
                         ("Beam steering:", "phase shifters controlled by pulse duration [18]")], size=16, gap=8)

# ---------------------------------------------------------------- 10. ДН
s = slide("Radiation patterns", "Simulated array patterns at the centre frequency",
          "Unscanned: 12 degree beam, sidelobes at least 21 dB down. Scan to 20 degrees in the E-plane: 13 degrees and about "
          "-15 dB. Scan by 20 degrees in both coordinates: 15 degrees, -13 dB and a distorted main lobe.")
figs = [("f5.png", "Unscanned beam", "12°", "≤ −21 dB"), ("f6.png", "Scan 20° in the E-plane", "13°", "≈ −15 dB"),
        ("f7.png", "Scan 20° outside principal planes", "15°", "−13 dB")]
for k, (fn, hd, bw, sll) in enumerate(figs):
    x = 0.41 + k * 4.2; w = 3.95
    text(s, x, 1.9, w, 0.4, [hd], size=17, bold=True, color=BURG)
    pic(s, F(fn), x, 2.35, w=w, name="Fig. %d" % (5 + k))
    y2 = 2.35 + w * 974 / 1330 + 0.2
    box(s, x, y2, w, 1.25, fill=BEIGE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x + 0.25, y2 + 0.12, 1.7, 0.6, [bw], size=30, bold=True, color=BURG)
    text(s, x + 0.25, y2 + 0.72, 1.7, 0.4, ["HPBW"], size=13, color=GREY)
    text(s, x + 2.0, y2 + 0.12, 1.85, 0.6, [sll], size=30, bold=True, color=BURG)
    text(s, x + 2.0, y2 + 0.72, 1.85, 0.4, ["sidelobe level"], size=13, color=GREY)

# ---------------------------------------------------------------- 11. Ограничения
s = slide("Scan sector limits and outlook", "What limits the array and how to extend it",
          "Beyond 20 degrees grating lobes appear because of the 0.9 lambda spacing. A smaller spacing increases coupling, "
          "so geometry, spacing and amplitude must be optimized together; surrogate models keep the cycle short. The waveguide "
          "path quality also sets the aperture distribution.")
chain = ["Scan beyond 20° → grating lobes (d = 0.9λ)", "Smaller spacing → stronger mutual coupling between rods",
         "Active input impedance and embedded element pattern change",
         "Joint optimization: radiator, spacing, amplitude distribution",
         "Full-wave array simulation dominates the cost → surrogate-based optimization [20]"]
yy = 1.95
for k, t in enumerate(chain):
    fill, col = (BURG, WHITE) if k == len(chain) - 1 else (BEIGE, INK)
    box(s, 0.41, yy, 7.4, 0.72, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, 0.65, yy, 7.0, 0.72, [t], size=16, color=col, anchor=MSO_ANCHOR.MIDDLE, bold=(k == len(chain) - 1))
    if k < len(chain) - 1:
        a = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(3.95), Inches(yy + 0.74), Inches(0.32), Inches(0.24))
        a.fill.solid(); a.fill.fore_color.rgb = ORNG; a.line.fill.background()
    yy += 0.98
x = 8.25
text(s, x, 1.95, 4.65, 0.5, ["Onboard waveguide path"], size=20, bold=True, color=BURG)
bullets(s, x, 2.6, 4.65, ["Isolated channels feeding the elements form an onboard waveguide path",
                         "Its manufacturing quality directly sets the amplitude and phase distribution over the aperture",
                         "For induction-brazed paths: automated in-process monitoring of brazing stages [21]"], size=16, gap=10)

# ---------------------------------------------------------------- 12. Выводы
s = slide("Conclusion", "Additively manufactured rod radiators suit compact spacecraft phased arrays",
          "Summary of the four main numbers. Future work: repeatability over several prototypes, dielectric characterization of "
          "each filament batch, and optimization of the array geometry.")
res = [("≥ 7 %", "matching bandwidth at VSWR ≤ 1.2"), ("12.85 dB", "measured gain of the Ka-band radiator"),
       ("≤ 1.2 dB", "analysis – simulation – experiment"), ("12°", "array HPBW; SLL ≤ −21 dB; scan ≥ 20°")]
for k, (v, t) in enumerate(res):
    x = 0.41 + k * 3.15
    fill, col = (BURG, WHITE) if k == 3 else (BEIGE, INK)
    box(s, x, 1.95, 2.95, 2.0, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, name="Result %d" % (k + 1))
    text(s, x + 0.25, 2.15, 2.5, 0.8, [v], size=32, bold=True, color=(WHITE if k == 3 else BURG))
    text(s, x + 0.25, 2.95, 2.5, 0.9, [t], size=15, color=col)
text(s, 0.41, 4.3, 6.0, 0.4, ["Done"], size=20, bold=True, color=BURG)
bullets(s, 0.41, 4.85, 6.0, ["Rapid prototyping method developed and verified experimentally",
                            "Cross-shaped 20-element phased array designed on this radiator"], size=16)
text(s, 6.9, 4.3, 6.0, 0.4, ["Next steps"], size=20, bold=True, color=ORNG)
bullets(s, 6.9, 4.85, 6.0, ["Manufacturing repeatability over several prototypes",
                           "Dielectric characterization of each filament batch",
                           "Optimization of the array geometry"], size=16, mark=ORNG)

# ---------------------------------------------------------------- 13. Спасибо (копия титула)
src = TITLE_SLIDE
s = prs.slides.add_slide(src.slide_layout)
for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
bg = src._element.find(qn("p:cSld")).find(qn("p:bg"))
s._element.find(qn("p:cSld")).insert(0, copy.deepcopy(bg))
tree = s.shapes._spTree
for el in src.shapes._spTree.iterchildren():
    if el.tag in (qn("p:sp"), qn("p:pic")):
        name = el.find(".//" + qn("p:cNvPr")).get("name")
        if name == "Cover image": continue
        e = copy.deepcopy(el)
        for blip in e.iter(qn("a:blip")):
            part = src.part.related_part(blip.get(qn("r:embed")))
            blip.set(qn("r:embed"), s.part.relate_to(part, RT.IMAGE))
        tree.append(e)
for ph in list(s.placeholders):
    if ph.placeholder_format.type == 3:
        ph.text_frame.text = ""; r = ph.text_frame.paragraphs[0].add_run(); r.text = "THANK YOU FOR YOUR ATTENTION"
        r.font.size = Pt(36); r.font.bold = True
        ph.top = Inches(2.35); ph.height = Inches(1.9)
    elif ph.placeholder_format.idx == 1:
        tf = ph.text_frame; tf.text = ""
        lines = [("Yu. S. Rusov", "rusovjus@bmstu.ru"), ("O. E. Smirnov", "smirnov.oe@bmstu.ru"),
                 ("D. R. Russo", "russo@bmstu.ru"), ("K. D. Solomonov", "solomonov.kd@bmstu.ru")]
        for i, (n, m) in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            r = p.add_run(); r.text = n + "  "; r.font.size = Pt(16); r.font.bold = True
            r = p.add_run(); r.text = m; r.font.size = Pt(16); r.font.color.rgb = GREY
            p.space_before = Pt(2)
        ph.top = Inches(4.3); ph.height = Inches(1.4); ph.width = Inches(5.9)
text(s, 0.41, 6.2, 5.9, 0.8, ["Supported by the Ministry of Science and Higher Education of the Russian Federation, "
                              "State Assignment, Project No. FSFN-2025-0016"], size=12, color=GREY)
pic(s, F("f2.png"), 6.67 + 0.25, 0.49 + (6.42 - 5.71 * 547 / 1262) / 2, w=5.71, name="Photo")
# белая подложка под фото
ph_ = s.shapes[-1]
wb = box(s, 6.92, 0.74, 5.71, 5.92, fill=WHITE, name="Photo background")
tree.remove(wb._element); tree.insert(list(tree).index(ph_._element), wb._element)

# убрать слайд 2 шаблона
sid = prs.slides._sldIdLst
el = sid[1]; prs.part.drop_rel(el.get(qn("r:id"))); sid.remove(el)

out = os.path.join(D, "PIERE2026_Rusov_DielectricRodArray.pptx")
prs.save(out)
print(out)
