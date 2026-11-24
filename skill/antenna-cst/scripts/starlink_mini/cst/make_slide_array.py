# -*- coding: utf-8 -*-
"""Пятый слайд об элементе: решётка целиком (геометрия модели CST). Вставляется после el-section,
номера страниц следующих слайдов сдвигаются по месту в порядке колоды."""
import json
import re
from pathlib import Path

R = Path(r"C:\Users\D9F8~1\AppData\Local\Temp\claude\63df8f45dbcefcb2\60edc6c9-0ab0-4a22-b16b-e7eb14b7022b"
         r"\scratchpad\artifact-files\ad5e07ff-37fb-4cfe-bb6b-794fe80f33ff\project")
S = R / "slides"
FULL = "/_blob/0c46afaa952972c53badbe0ac64057a0"
CORNER = "/_blob/9cbd84f268fe8d8649c80bc95ba1cc7d"


def panel(i, k, text):
    return ('<div class="panel in" style="--i:%d;flex:1;padding:14px 24px"><p class="k">%s</p>'
            '<p class="small" style="color:#16233A;margin-top:6px">%s</p></div>\n' % (i, k, text))


idx = json.loads((R / "deck.json").read_text(encoding="utf-8"))
order = [o for o in idx["order"] if o != "el-array"]
k = order.index("el-section") + 1
order[k:k] = ["el-array"]
pn = order.index("el-array") + 1

s = ('<section id="el-array">\n<div class="tbar"><h2>Решётка целиком: 473 элемента</h2></div>\n'
     '<div class="tline"></div><div class="tline2"></div>\n')
s += ('<div style="position:absolute;left:128px;top:188px;width:1040px;height:560px">'
      '<img src="%s" alt="Модель всей решётки: 473 круглых элемента в треугольной сетке на прямоугольной плате" '
      'style="position:absolute;left:0;top:0;width:1040px;height:560px;object-fit:contain"></div>\n' % FULL)
s += ('<div style="position:absolute;left:1200px;top:210px;width:592px;height:400px">'
      '<img src="%s" alt="Угол решётки крупно: семь элементов, у каждого тёмная прокладка, нижняя пластина с кольцевой сеткой '
      'и верхняя пластина с прорезями" style="position:absolute;left:0;top:0;width:592px;height:400px;object-fit:contain"></div>\n'
      % CORNER)
s += '<p class="note" style="position:absolute;left:128px;top:752px;width:1040px">Вся решётка, соты и обтекатель сняты</p>\n'
s += '<p class="note" style="position:absolute;left:1200px;top:620px;width:592px">Угол решётки крупно: прокладки, пластины, кольцевая сетка</p>\n'
s += '<div class="row" style="position:absolute;left:128px;top:806px;width:1664px;gap:28px">\n'
s += panel(1, "01 · Сетка", "Треугольная, шаг 12,3 мм, раскрыв 271 × 213 мм по центрам. В самом Mini по прошивке 571 элемент с шагом около 11,5 мм.")
s += panel(2, "02 · Полная модель", "Решётка считается в CST целиком во временной области: около 16 млн ячеек, у каждого элемента свои входы.")
s += panel(3, "03 · Что это даёт", "Диаграмму направленности и согласование каждого элемента с учётом краёв и взаимной связи при любом положении луча.")
s += '</div>\n'
s += ('<div class="pn"><p>%d</p></div>\n<aside>Элемент с предыдущих слайдов размножен по точкам сетки, получилась модель всей '
      'решётки: 473 элемента в треугольной сетке с шагом 12,3 мм, габарит по центрам элементов 270,6 на 213,0 мм. '
      'Сетка восстановлена по кадрам разборки терминала и патенту. По данным прошивки в Mini 571 элемент, что отвечает '
      'шагу около 11,5 мм, это расхождение уже отмечено на слайде про сетку.\n\n'
      'На рисунках соты, плёнки и обтекатель сняты, чтобы были видны пластины. Справа угол решётки: у каждого элемента '
      'тёмная шайба-прокладка, нижняя пластина с кольцевой сеткой и верхняя пластина с прорезями.\n\n'
      'Ячейка Флоке с предыдущих слайдов отвечает бесконечной решётке. Полная модель нужна, чтобы увидеть края: '
      'крайние элементы согласованы иначе, чем средние, а диаграмма направленности получается с настоящими боковыми '
      'лепестками. Решётка считается временным решателем на видеокарте, около 16 млн ячеек сетки, возбуждение всех '
      'элементов одновременное с заданным набегом фазы.\n\n'
      'Изображения построены по геометрии, выгруженной из проекта CST.</aside>\n</section>\n' % pn)
assert "—" not in s
(S / "el-array.html").write_text(s, encoding="utf-8", newline="\n")
idx["order"] = order
(R / "deck.json").write_text(json.dumps(idx, ensure_ascii=False), encoding="utf-8", newline="\n")
changed = ["el-array"]
for pos, sid in enumerate(order, 1):
    f = S / (sid + ".html")
    if sid == "el-array" or not f.exists():
        continue
    t = f.read_text(encoding="utf-8")
    m = re.search(r'<div class="pn"><p>(\d+)</p></div>', t)
    if m and int(m.group(1)) != pos:
        f.write_text(t.replace(m.group(0), '<div class="pn"><p>%d</p></div>' % pos), encoding="utf-8", newline="\n")
        changed.append(sid)
print(json.dumps({"pn": pn, "changed": changed, "order": order}, ensure_ascii=False))
