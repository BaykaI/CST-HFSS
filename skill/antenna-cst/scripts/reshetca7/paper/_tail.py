# ------------------------------------------------------------------ литература: из файла-источника (REFS_SRC, по умолчанию - образец)
_rsrc = os.environ.get("REFS_SRC")
_rdoc = zipfile.ZipFile(_rsrc).read("word/document.xml").decode("utf-8") if _rsrc else doc
refs = re.findall(r'<w:p [^>]*>(?:(?!</w:p>).)*?<w:pStyle w:val="references"/>.*?</w:p>', _rdoc, re.S)
body.append(P("5", "Список литературы"))
_R = lambda t: body.append(P("references", t))
_R("S. Kobayashi, R. Mittra, R. Lampe, «Dielectric tapered rod antennas for millimeter-wave applications», IEEE Trans. "
   "Antennas Propag., vol. 30, no. 1, pp. 54–58, 1982, doi: 10.1109/TAP.1982.1142758.")
_R("J. P. Pousi, D. V. Lioubtchenko, S. N. Dudorov, A. V. Räisänen, «High permittivity dielectric rod waveguide as an antenna "
   "array element for millimeter waves», IEEE Trans. Antennas Propag., vol. 58, no. 3, pp. 714–719, 2010, "
   "doi: 10.1109/TAP.2009.2039314.")
_R("R. Kazemi, A. E. Fathy, R. A. Sadeghzadeh, «Dielectric rod antenna array with substrate integrated waveguide planar feed "
   "network for wideband applications», IEEE Trans. Antennas Propag., vol. 60, no. 3, pp. 1312–1319, 2012, "
   "doi: 10.1109/TAP.2011.2182489.")
body += [refs[i] for i in (3, 4) if i < len(refs)]       # Самойленко и др.; Русов, Прохоренко — оригиналы на русском
_R("R. J. Mailloux, Phased Array Antenna Handbook, 3rd ed. Norwood, MA, USA: Artech House, 2018.")
_R("C. A. Balanis, Antenna Theory: Analysis and Design, 4th ed. Hoboken, NJ, USA: Wiley, 2016.")
_R("D. Orlando, A. Farina, «Phase-only array transmit beamforming without iterative/numerical optimization methods», "
   "Front. Signal Process., vol. 3, art. 1244530, 2023, doi: 10.3389/frsip.2023.1244530.")
_R("L. Maman, S. Zach, A. Boag, «Phase-only beam shaping for transmitting array antennas in radar applications», "
   "arXiv:2407.05107, 2024.")
_R("MathWorks, «Beam Spoiling for Uniform Rectangular Phased Array», Phased Array System Toolbox Documentation. [Электронный "
   "ресурс]. URL: https://www.mathworks.com/help/phased/ug/beam-spoiling-for-uniform-rectangular-phased-array.html")
_R("M. Y. Jin, «Beam broadening with large spoil factors», патент US 9620856 B2 (Raytheon Co.), 2017.")
_R("E. Sharp, «A triangular arrangement of planar-array elements that reduces the number needed», IRE Trans. Antennas "
   "Propag., vol. 9, no. 2, pp. 126–129, 1961.")
_R("T. Pavlidis, «Wide-scan patch antenna arrays in triangular lattice for K-/Ka-band 6G SATCOM», лиценциатская "
   "диссертация, Chalmers University of Technology, 2026. URL: https://research.chalmers.se/en/publication/551829")
_R("Y.-S. Kim, B.-S. Kang, B.-J. Ku, J.-M. Park, D.-S. Ahn, «Hexagonal array structure of dielectric rod to shape "
   "flat-topped element pattern», патент US 7167139 B2 (ETRI), 2007.")
_R("M. C. Viganò, G. Toso, G. Caille, C. Mangenot, I. E. Lager, «Sunflower array antenna with adjustable density taper», "
   "Int. J. Antennas Propag., vol. 2009, art. 624035, 2009, doi: 10.1155/2009/624035.")
_R("O. M. Bucci, S. Perna, D. Pinchera, «Synthesis of isophoric sparse arrays allowing zoomable beams and arbitrary coverage "
   "in satellite communications», IEEE Trans. Antennas Propag., vol. 63, no. 4, pp. 1445–1457, 2015.")
_R("Z. Xiao, T. He, P. Xia, X.-G. Xia, «Hierarchical codebook design for beamforming training in millimeter-wave "
   "communication», IEEE Trans. Wireless Commun., vol. 15, no. 5, pp. 3380–3392, 2016.")
_R("M. Brobston, J. C. Veihl, «Phased array antennas having switched elevation beamwidths and related methods», патент "
   "US 10916835 B2 (CommScope Technologies LLC), 2021.")

# ------------------------------------------------------------------ сборка document.xml
i_body = doc.index("<w:body>") + len("<w:body>")
i_abs = doc.index('<w:pStyle w:val="Abstract"/>')
i_abs = doc.rindex("<w:p ", 0, i_abs)
head = doc[i_body:i_abs]
title = "Сектор сканирования узкого и широкого лучей малогабаритной фазированной антенной решётки Ka-диапазона на диэлектрических стержневых излучателях"
head = re.sub(r'(<w:pStyle w:val="papertitle"/>.*?</w:pPr>).*?(</w:p>)', lambda m: m.group(1) + runs(title) + m.group(2), head, count=1, flags=re.S)
# хвост: если основной текст образца закрыт абзацем с разрывом раздела (колонки), берём этот абзац + конечный sectPr
i_last = doc.rindex("<w:sectPr")
k_sect = doc.rfind("<w:sectPr", 0, i_last)
if k_sect > i_abs:
    p0 = max(doc.rfind("<w:p ", 0, k_sect), doc.rfind("<w:p>", 0, k_sect))
    tail = doc[p0:]
else:
    tail = doc[i_last:]
new = doc[:i_body] + head + "".join(body) + tail
new = new.replace('<w:cols w:num="2" w:space="360"/>', '<w:cols w:space="720"/>')   # текст статьи в одну колонку (блок авторов — как в шаблоне)
open(os.path.join(WORK, "word", "document.xml"), "w", encoding="utf-8").write(new)
open(os.path.join(WORK, "word", "_rels", "document.xml.rels"), "w", encoding="utf-8").write(rels)
# свойства документа: заголовок
cp = os.path.join(WORK, "docProps", "core.xml")
if os.path.exists(cp):
    c = open(cp, encoding="utf-8").read()
    c = re.sub(r"<dc:title>.*?</dc:title>", "<dc:title>%s</dc:title>" % escape(title), c)
    open(cp, "w", encoding="utf-8").write(c)
# типы содержимого: рисунки - PNG (в образце могут быть только TIFF)
ct = os.path.join(WORK, "[Content_Types].xml")
_c = open(ct, encoding="utf-8").read()
if 'Extension="png"' not in _c:
    _c = _c.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1)
    open(ct, "w", encoding="utf-8").write(_c)
# подписи по-русски: нумерация рисунков и таблиц задаётся списком в numbering.xml
_np = os.path.join(WORK, "word", "numbering.xml")
_n = open(_np, encoding="utf-8").read().replace('w:val="Fig. %1."', 'w:val="Рис. %1."').replace('w:val="TABLE %1. "', 'w:val="Таблица %1. "')
open(_np, "w", encoding="utf-8").write(_n)
if os.path.exists(OUTF):
    os.unlink(OUTF)
with zipfile.ZipFile(OUTF, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(WORK):
        for f in files:
            full = os.path.join(root, f)
            z.write(full, os.path.relpath(full, WORK).replace("\\", "/"))
print("рисунков", fig_n[0], "->", OUTF)
