"""Поиск по PDF: показать страницы с ключевыми словами.
Использование: python -I pdf_find.py <файл.pdf> [--max N] [--pages a-b] слово1 слово2 ...
Без слов печатает число страниц и оглавление."""
import sys
import fitz

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
args = sys.argv[1:]
path = args.pop(0)
limit = 3000
pages = None
keys = []
while args:
    a = args.pop(0)
    if a == "--max":
        limit = int(args.pop(0))
    elif a == "--pages":
        lo, hi = args.pop(0).split("-")
        pages = (int(lo), int(hi))
    else:
        keys.append(a.lower())

doc = fitz.open(path)
print("pages:", doc.page_count)
if not keys and pages is None:
    for lvl, title, pno in doc.get_toc():
        print("%s%s  ... %d" % ("  " * (lvl - 1), title, pno))
    sys.exit()
for i, page in enumerate(doc):
    n = i + 1
    if pages and not (pages[0] <= n <= pages[1]):
        continue
    t = page.get_text()
    if not keys or all(k in t.lower() for k in keys):
        print("===== page %d (%d chars)" % (n, len(t)))
        print(t[:limit])
