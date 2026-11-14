"""Показать свойства и выводы символа из библиотеки KiCad (.kicad_sym).
Использование: python kicad_sym_pins.py <библиотека> <имя символа>"""
import re
import sys

lib, name = sys.argv[1], sys.argv[2]
text = open(lib, encoding="utf-8").read()
start = text.find('(symbol "%s"' % name)
if start < 0:
    sys.exit("symbol not found")
depth = 0
end = start
for i in range(start, len(text)):
    c = text[i]
    if c == "(":
        depth += 1
    elif c == ")":
        depth -= 1
        if depth == 0:
            end = i + 1
            break
blk = text[start:end]
for key in ("Footprint", "Datasheet", "Description"):
    m = re.search(r'\(property "%s" "([^"]*)"' % key, blk)
    print("%s: %s" % (key, m.group(1) if m else "-"))
pins = re.findall(r'\(pin (\w+) \w+.*?\(name "([^"]*)".*?\(number "([^"]*)"', blk, re.S)
pins.sort(key=lambda p: (not p[2].isdigit(), int(p[2]) if p[2].isdigit() else 0, p[2]))
print("pins:", len(pins))
for typ, pname, num in pins:
    print("%3s  %-28s %s" % (num, pname, typ))
