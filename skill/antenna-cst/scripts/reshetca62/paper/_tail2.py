# ------------------------------------------------------------------ литература: из файла-источника (REFS_SRC, по умолчанию - образец)
_rsrc = os.environ.get("REFS_SRC")
_rdoc = zipfile.ZipFile(_rsrc).read("word/document.xml").decode("utf-8") if _rsrc else doc
refs = re.findall(r'<w:p [^>]*>(?:(?!</w:p>).)*?<w:pStyle w:val="references"/>.*?</w:p>', _rdoc, re.S)
keep = [0, 1, 2, 3, 4, 7, 11, 12] if len(refs) > 8 and not _rsrc else list(range(len(refs)))
if len(keep) >= 7:                                     # порядок цитирования: Mailloux [6] раньше Reyes [7]
    keep[5], keep[6] = keep[6], keep[5]
body.append(P("5", "Список литературы"))
body += [refs[i] for i in keep]
body.append(P("references", "R. Storn, K. Price, «Дифференциальная эволюция — простая и эффективная эвристика глобальной оптимизации "
              "в непрерывных пространствах», J. Global Optim., т. 11, № 4, с. 341–359, 1997, doi: 10.1023/A:1008202821328."))
body.append(P("references", "D. Orlando, A. Farina, «Phase-only array transmit beamforming without iterative/numerical optimization "
              "methods», Front. Signal Process., т. 3, ст. 1244530, 2023, doi: 10.3389/frsip.2023.1244530."))
body.append(P("references", "L. Maman, S. Zach, A. Boag, «Phase-only beam shaping for transmitting array antennas in radar "
              "applications», arXiv:2407.05107, 2024."))

# ------------------------------------------------------------------ сборка document.xml
i_body = doc.index("<w:body>") + len("<w:body>")
i_abs = doc.index('<w:pStyle w:val="Abstract"/>')
i_abs = doc.rindex("<w:p ", 0, i_abs)
head = doc[i_body:i_abs]
title = "Сравнение расстановок элементов малогабаритной фазированной антенной решётки на основе диэлектрических стержневых излучателей"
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
if os.path.exists(OUTF):
    os.unlink(OUTF)
with zipfile.ZipFile(OUTF, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(WORK):
        for f in files:
            full = os.path.join(root, f)
            z.write(full, os.path.relpath(full, WORK).replace("\\", "/"))
print("рисунков", fig_n[0], "->", OUTF)
