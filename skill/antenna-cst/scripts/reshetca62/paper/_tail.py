# ------------------------------------------------------------------ литература: из примера, выбранные ссылки
refs = re.findall(r'<w:p [^>]*>(?:(?!</w:p>).)*?<w:pStyle w:val="references"/>.*?</w:p>', doc, re.S)
keep = [0, 1, 2, 3, 4, 7, 11, 12]          # Kobayashi, Pousi, Kazemi, Самойленко, Русов–Прохоренко, Reyes, Mailloux, Balanis
body.append(P("5", "Список литературы"))
body += [refs[i] for i in keep]

# ------------------------------------------------------------------ сборка document.xml
i_body = doc.index("<w:body>") + len("<w:body>")
i_abs = doc.index('<w:pStyle w:val="Abstract"/>')
i_abs = doc.rindex("<w:p ", 0, i_abs)
head = doc[i_body:i_abs]
title = "Сравнение расстановок элементов малогабаритной фазированной антенной решётки на основе диэлектрических стержневых излучателей"
head = re.sub(r'(<w:pStyle w:val="papertitle"/>.*?</w:pPr>).*?(</w:p>)', lambda m: m.group(1) + runs(title) + m.group(2), head, count=1, flags=re.S)
tail = doc[doc.rindex("<w:sectPr"):]
new = doc[:i_body] + head + "".join(body) + tail
open(os.path.join(WORK, "word", "document.xml"), "w", encoding="utf-8").write(new)
open(os.path.join(WORK, "word", "_rels", "document.xml.rels"), "w", encoding="utf-8").write(rels)
# свойства документа: заголовок
cp = os.path.join(WORK, "docProps", "core.xml")
if os.path.exists(cp):
    c = open(cp, encoding="utf-8").read()
    c = re.sub(r"<dc:title>.*?</dc:title>", "<dc:title>%s</dc:title>" % escape(title), c)
    open(cp, "w", encoding="utf-8").write(c)
if os.path.exists(OUTF):
    os.unlink(OUTF)
with zipfile.ZipFile(OUTF, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(WORK):
        for f in files:
            full = os.path.join(root, f)
            z.write(full, os.path.relpath(full, WORK).replace("\\", "/"))
print("рисунков", fig_n[0], "->", OUTF)
