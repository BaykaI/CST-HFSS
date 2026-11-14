# -*- coding: utf-8 -*-
"""Презентация «Claude + CST: ИИ-ассистент в проектировании антенн» через автоматизацию PowerPoint (win32com).
python build_deck.py  ->  Claude_CST_антенны.pptx + png/slide_NN.png для проверки"""
import os
import sys
from pathlib import Path

import win32com.client

sys.stdout.reconfigure(encoding="utf-8")
D = Path(r"C:\WORK\pres_claude_cst")
IMG = D / "img_s"
OUT = D / "Claude_CST_антенны.pptx"
PNG = D / "png"
PNG.mkdir(exist_ok=True)

# палитра: медь (металл антенны) на тёмно-бирюзовом (поле)
DARK, TEAL, COPPER, TINT, GRAY, INK, WHITE, MINT = "102A35", "1B7F86", "C9783A", "EAF3F4", "4A5A63", "1A2328", "FFFFFF", "8FC9CC"
HEAD, BODY, MONO = "Cambria", "Calibri", "Consolas"
W, H = 960.0, 540.0
M = 36.0


def rgb(h):
    return int(h[0:2], 16) + int(h[2:4], 16) * 256 + int(h[4:6], 16) * 65536


app = win32com.client.Dispatch("PowerPoint.Application")
pres = app.Presentations.Add(0)
pres.PageSetup.SlideWidth, pres.PageSetup.SlideHeight = W, H
th = pres.SlideMaster.Theme
cs = th.ThemeColorScheme
for i, c in enumerate([INK, WHITE, DARK, TINT, TEAL, COPPER, "2E5E6E", MINT, "7A8C94", "D9A066", TEAL, "6B4E9B"], start=1):
    cs.Colors(i).RGB = rgb(c)
th.ThemeFontScheme.MajorFont(1).Name = HEAD
th.ThemeFontScheme.MinorFont(1).Name = BODY
LAY_TITLE_ONLY = pres.SlideMaster.CustomLayouts(6)


def new_slide(dark=False):
    s = pres.Slides.AddSlide(pres.Slides.Count + 1, LAY_TITLE_ONLY)
    s.FollowMasterBackground = 0
    s.Background.Fill.Solid()
    s.Background.Fill.ForeColor.RGB = rgb(DARK if dark else WHITE)
    return s


def title(s, text, dark=False, size=30):
    t = s.Shapes.Placeholders(1)
    t.Left, t.Top, t.Width, t.Height = M, 22, W - 2 * M, 52
    tr = t.TextFrame.TextRange
    tr.Text = text
    tr.Font.Name, tr.Font.Size, tr.Font.Bold = HEAD, size, True
    tr.Font.Color.RGB = rgb(WHITE if dark else DARK)
    tr.ParagraphFormat.Alignment = 1
    t.TextFrame.VerticalAnchor = 3
    t.TextFrame.MarginLeft = 0
    return t


def text(s, x, y, w, h, txt, size=15, color=INK, bold=False, font=BODY, align=1, name=None, anchor=1, italic=False):
    sh = s.Shapes.AddTextbox(1, x, y, w, h)
    tf = sh.TextFrame
    tf.WordWrap = True
    tf.AutoSize = 0
    tf.MarginLeft = tf.MarginRight = 0
    tf.MarginTop = tf.MarginBottom = 2
    tf.VerticalAnchor = anchor
    tr = tf.TextRange
    tr.Text = txt
    tr.Font.Name, tr.Font.Size, tr.Font.Bold, tr.Font.Italic = font, size, bold, italic
    tr.Font.Color.RGB = rgb(color)
    tr.ParagraphFormat.Alignment = align
    if name:
        sh.Name = name
    return sh


def bullets(s, x, y, w, h, items, size=15, color=INK, gap=6, name=None, bold_head=True):
    """items: строки; «Заголовок: текст» -> жирный заголовок до двоеточия."""
    sh = text(s, x, y, w, h, "\r".join(items), size=size, color=color, name=name)
    tr = sh.TextFrame.TextRange
    for i in range(1, tr.Paragraphs().Count + 1):
        p = tr.Paragraphs(i)
        p.ParagraphFormat.Bullet.Visible = True
        p.ParagraphFormat.Bullet.Character = 8226
        p.ParagraphFormat.Bullet.Font.Color.RGB = rgb(COPPER)
        p.ParagraphFormat.SpaceAfter = gap
        p.IndentLevel = 1
        if bold_head and ":" in p.Text and p.Text.index(":") < 48:
            p.Characters(1, p.Text.index(":") + 1).Font.Bold = True
    sh.TextFrame.Ruler.Levels(1).FirstMargin = 0
    sh.TextFrame.Ruler.Levels(1).LeftMargin = 14
    return sh


def box(s, x, y, w, h, fill=TINT, line=None, radius=0.08, name=None, shape=5):
    sh = s.Shapes.AddShape(shape, x, y, w, h)
    sh.Fill.ForeColor.RGB = rgb(fill)
    if line:
        sh.Line.ForeColor.RGB = rgb(line)
        sh.Line.Weight = 1.25
    else:
        sh.Line.Visible = 0
    if shape == 5:
        sh.Adjustments.SetItem(1, radius)
    sh.Shadow.Visible = 0
    if name:
        sh.Name = name
    sh.TextFrame.TextRange.Text = ""
    return sh


def icon(s, x, y, glyph, d=34, fill=TEAL, color=WHITE, size=16):
    sh = s.Shapes.AddShape(9, x, y, d, d)
    sh.Fill.ForeColor.RGB = rgb(fill)
    sh.Line.Visible = 0
    sh.Shadow.Visible = 0
    tf = sh.TextFrame
    tf.MarginLeft = tf.MarginRight = tf.MarginTop = tf.MarginBottom = 0
    tr = tf.TextRange
    tr.Text = glyph
    tr.Font.Name, tr.Font.Size, tr.Font.Bold = BODY, size, True
    tr.Font.Color.RGB = rgb(color)
    tr.ParagraphFormat.Alignment = 2
    tf.VerticalAnchor = 3
    return sh


def pic(s, name, x, y, w=None, h=None, alt="", frame=True):
    from PIL import Image
    f = IMG / name
    iw, ih = Image.open(f).size
    if w is not None and h is not None:                      # вписать с сохранением пропорций, по центру
        k = min(w / iw, h / ih)
        pw, ph = iw * k, ih * k
        x, y = x + (w - pw) / 2, y + (h - ph) / 2
    elif w is not None:
        pw, ph = w, w * ih / iw
    else:
        pw, ph = h * iw / ih, h
    sh = s.Shapes.AddPicture(str(f), 0, -1, x, y, pw, ph)
    sh.AlternativeText = alt
    if frame:
        sh.Line.Visible = -1
        sh.Line.ForeColor.RGB = rgb("C9D6DA")
        sh.Line.Weight = 0.75
    return sh


def arrow(s, x1, y1, x2, y2, color=COPPER, w=2.0):
    ln = s.Shapes.AddLine(x1, y1, x2, y2)
    ln.Line.ForeColor.RGB = rgb(color)
    ln.Line.Weight = w
    ln.Line.EndArrowheadStyle = 2
    return ln


def notes(s, txt):
    s.NotesPage.Shapes.Placeholders(2).TextFrame.TextRange.Text = txt


def footer(s, txt, dark=False):
    text(s, M, H - 26, W - 2 * M, 16, txt, size=10, color=MINT if dark else "7A8C94", name="Источник")


# ===================================================================== 1. Титул
s = new_slide(dark=True)
title(s, "Claude + CST Studio Suite", dark=True, size=40).Top = 120
text(s, M, 178, 540, 70, "ИИ-ассистент в проектировании\nантенн и СВЧ-устройств", size=24, color=MINT, font=HEAD)
text(s, M, 262, 500, 60, "Опыт реальных проектов: от статьи и даташита до расчёта, оптимизации и КД\nсентябрь – октябрь 2026",
     size=15, color=WHITE)
text(s, M, 420, 500, 40, "Курс «Моделирование антенн и микроволновых устройств»", size=14, color=MINT, italic=True)
box(s, 590, 92, 334, 356, fill=WHITE, radius=0.05)
pic(s, "v12_view.png", 600, 102, 314, 336, alt="Наглядный чертёж высоковольтной антенны Вивальди 12 кВ", frame=False)
notes(s, "Тема: как языковая модель Claude работает с CST Studio Suite и что это даёт инженеру-антеннщику. "
         "Всё, что будет показано, — реальные проекты последних недель: антенны, волноводные узлы, документация. "
         "Справа — наглядный лист высоковольтной Вивальди, сделанной от статьи до комплекта КД.")

# ===================================================================== 2. Цифры
s = new_slide()
title(s, "Три недели работы в цифрах")
stats = [("≈ 4800", "расчётов CST"), ("8", "проектов: антенны,\nволноводные узлы, КД"), ("4514", "действий: код, расчёты,\nфайлы, поиск"),
         ("47 %", "сообщений инженера —\nнаправление и решения")]
for i, (big, small) in enumerate(stats):
    x = M + i * 222
    box(s, x, 92, 206, 118, fill=TINT, name="Карточка %d" % (i + 1))
    text(s, x + 14, 100, 180, 56, big, size=38, color=COPPER if i == 3 else DARK, bold=True, font=HEAD)
    text(s, x + 14, 156, 180, 48, small, size=13, color=GRAY)
text(s, M, 232, 420, 24, "Расчётов CST по проектам", size=16, bold=True, color=DARK)
runs = [("Печатный диполь GSM", 3248), ("Патч 2,4 ГГц RHCP", 708), ("Вивальди и фазовращатели", 471),
        ("Проверка чужих антенн", 182), ("Волноводный тройник", 135), ("Производственные архивы", 85)]
x0, y0, bw = M + 190, 266, 470
for i, (nm, v) in enumerate(runs):
    y = y0 + i * 34
    text(s, M, y + 2, 180, 22, nm, size=13, color=INK, align=3)
    b = box(s, x0, y + 4, max(4, bw * v / 3248), 20, fill=TEAL if i else DARK, radius=0.15, name="Столбец %s" % nm)
    text(s, x0 + bw * v / 3248 + 8, y + 2, 80, 22, "%d" % v, size=13, color=INK, bold=True)
box(s, 744, 232, 180, 236, fill=DARK, radius=0.06)
text(s, 758, 244, 156, 210, "Из 351 сообщения инженера:\n\n79 — направление работы\n43 — инженерные решения\n50 — исправление ошибок ИИ\n\n"
     "Остальное — подтверждения и вопросы", size=13, color=WHITE)
footer(s, "Источник: журнал диалога 17.09–07.10.2026; активной работы 154 ч, из них с инженером 83 ч")
notes(s, "Это не демонстрация, а статистика реальной работы за три недели. Около 4800 расчётов CST выполнено без ручного "
         "нажатия кнопок. Важная цифра — 47 %: почти половина сообщений инженера задаёт направление, принимает решения "
         "или исправляет ошибки модели. ИИ ускоряет работу, но не заменяет инженера.")

# ===================================================================== 3. Как устроено
s = new_slide()
title(s, "Как Claude работает с CST")
nodes = [("Инженер", "ТЗ, даташиты, фото,\nстатьи, решения", DARK, WHITE),
         ("Claude", "рассуждение, план,\nкод на Python", COPPER, WHITE),
         ("CST Python API", "cst.interface — проект\nи история VBA;\ncst.results — S, поля", TEAL, WHITE),
         ("Решатели CST", "временная и частотная\nобласти, электростатика", "2E5E6E", WHITE)]
bx, by, bw_, bh = M, 120, 196, 120
for i, (hd, sub, fc, tc) in enumerate(nodes):
    x = bx + i * 228
    box(s, x, by, bw_, bh, fill=fc, radius=0.08, name="Узел %s" % hd)
    text(s, x + 12, by + 12, bw_ - 24, 28, hd, size=18, bold=True, color=tc, font=HEAD)
    text(s, x + 12, by + 44, bw_ - 24, 70, sub, size=13, color=tc)
    if i < 3:
        arrow(s, x + bw_ + 4, by + bh / 2, x + 224, by + bh / 2)
box(s, M + 228, 312, 424, 92, fill=TINT, radius=0.08, name="Обработка")
text(s, M + 242, 320, 400, 26, "Обработка и проверка", size=17, bold=True, color=DARK, font=HEAD)
text(s, M + 242, 348, 400, 50, "numpy / matplotlib: КСВН, импульс, КПД, пробой;\nсравнение с литературой и физическими оценками", size=13, color=INK)
arrow(s, M + 3 * 228 + bw_ / 2, by + bh + 4, M + 228 + 424 + 6, 356)
arrow(s, M + 228 - 4, 356, M + 1 * 228 + bw_ / 2 - 120, by + bh + 6)
box(s, M + 3 * 228 - 30, 432, 226, 64, fill=WHITE, line=COPPER, radius=0.1, name="Выход")
text(s, M + 3 * 228 - 18, 440, 204, 50, "Отчёт, КД по ЕСКД,\nSTEP, макрос CST, паспорт", size=13, color=INK)
arrow(s, M + 228 + 424, 380, M + 3 * 228 - 34, 462)
text(s, M, 432, 380, 70, "Инструменты: терминал, файлы, поиск по литературе, фоновые серии расчётов, "
     "память о правилах заказчика", size=13, color=GRAY, italic=True)
notes(s, "Claude не нажимает кнопки в интерфейсе. Он пишет код на Python, который через официальный API CST создаёт проект, "
         "строит геометрию записями истории (те же команды VBA, что пишет сам CST), запускает решатель и читает результаты. "
         "Обработку — КСВН, форму импульса, КПД — делает своими скриптами и сверяет с физикой. На выходе не только графики, "
         "но и документация.")

# ===================================================================== 4. Цикл
s = new_slide()
title(s, "Цикл проектирования с ИИ")
steps = [("1", "Постановка", "ТЗ, даташит, статья;\nуточняющие вопросы"),
         ("2", "Модель", "параметрическая модель\nкодом, своя на каждый\nвариант"),
         ("3", "Расчёт", "серии по одному\nрешателю, контроль\nвремени, сторож"),
         ("4", "Диагностика", "карты полей и токов,\nпроверка гипотез\nпо одной"),
         ("5", "Оптимизация", "Нелдер–Мид на быстрой\nмодели, решение —\nпо полной"),
         ("6", "Документация", "отчёт, КД, архив,\nмакрос для CST 2024")]
for i, (n, hd, sub) in enumerate(steps):
    x = M + i * 150
    icon(s, x + 52, 112, n, d=40, fill=COPPER if i in (3,) else TEAL, size=18)
    if i < 5:
        arrow(s, x + 96, 132, x + 198, 132, color="9FB3BB", w=1.5)
    text(s, x, 164, 140, 26, hd, size=17, bold=True, color=DARK, align=2, font=HEAD)
    text(s, x, 194, 140, 80, sub, size=13, color=GRAY, align=2)
box(s, M, 300, W - 2 * M, 176, fill=TINT, radius=0.04, name="Пример цикла")
text(s, M + 18, 312, 600, 26, "Пример: одна ночь автономной работы", size=17, bold=True, color=DARK, font=HEAD)
bullets(s, M + 18, 344, 560, 130, ["Перебор размеров: 13 вариантов за 1 ч, выделены 3 сильных рычага",
                                    "Оптимизация: 40 вариантов на размер, около 4 мин каждый",
                                    "Сбой сессии в 02:30 — результаты сохранены на диске, утром продолжено с того же места"],
        size=14)
for k, (v, lab) in enumerate([("77", "вариантов\nза ночь"), ("0", "ручных\nнажатий")]):
    xx = M + 640 + k * 130
    text(s, xx, 330, 120, 60, v, size=44, bold=True, color=COPPER, font=HEAD, align=2)
    text(s, xx, 392, 120, 44, lab, size=13, color=GRAY, align=2)
notes(s, "Цикл тот же, что у инженера, но шаги 2–5 выполняются автоматически и параллельно с другими делами. "
         "Ключевой шаг — диагностика: когда оптимизация упирается, нужно понять физику, а не перебирать дальше. "
         "Ночные серии расчётов и кэш на диске позволяют не терять работу даже при сбоях.")

# ===================================================================== 5. Модель — это код
s = new_slide()
title(s, "Модель — это код, а не клики")
box(s, M, 92, 520, 300, fill=DARK, radius=0.03, name="Код")
code = ('prj = de.new_mws()\n'
        'H = prj.model3d.add_to_history\n\n'
        '# лапа Вивальди: контур по формуле, лист t\n'
        'H("arm R", extrude_pts("armR", "PEC", outline(P), "-t/2", "t"))\n'
        'H("port",  coax_port(r_in=1.03, r_out=3.62))   # RG-213\n\n'
        '# расчёт во временной области\n'
        'ok = Solver.Start\n\n'
        '# результат -> импульс генератора PPM0731\n'
        'f, s11 = item(m3, "1D Results\\\\S-Parameters\\\\S1,1")\n'
        'rE = pulse_field(probe("E-Farfield (90 90)"), ppm0731)')
text(s, M + 18, 106, 490, 280, code, size=13, color="D8E8EA", font=MONO)
bullets(s, 586, 100, 338, 330, ["Вариант = строка параметров: форма, размеры, материалы, сетка",
                                 "История проекта воспроизводима: тот же расчёт через месяц, макрос для CST 2024",
                                 "Оптимизатор сам гоняет CST: кэш вариантов, повтор при сбое, сторож зависаний",
                                 "Обработка своими скриптами: импульс генератора по даташиту, КПД, поля пробоя"],
        size=15, gap=10)
notes(s, "Главное отличие от ручной работы: модель описана кодом. Любой вариант — это набор параметров, который можно "
         "пересчитать, сравнить, передать коллеге. Код на слайде упрощён, но структура реальная: построение геометрии "
         "записями истории, расчёт, чтение S11 и пересчёт на реальный импульс генератора.")

# ===================================================================== 6. Кейс 1
s = new_slide()
title(s, "Кейс 1. ВВ-антенна Вивальди 12 кВ: от статьи до КД")
pic(s, "v12_view.png", M, 88, 430, 330, alt="Наглядный лист: общий вид антенны Вивальди 12 кВ")
pic(s, "v12_vswr.png", 488, 352, 436, 160, alt="КСВН: антенна из статьи и улучшенный вариант G8")
text(s, M, 430, 430, 40, "Наглядный лист комплекта; справа внизу — КСВН статьи и улучшенного варианта", size=12, color=GRAY, italic=True)
bullets(s, 488, 88, 436, 260, ["Статья: в формулах перепутаны оси, контур восстановлен по рисунку",
                                "Диагноз: горло статьи около 69 Ом против 80–100 у антенны — отсюда КСВН до 3,7",
                                "Решение: горло в изоляторе из ПЭ, ввод кабеля с балуном и ферритами",
                                "Пробой проверен импульсом: электростатика занижала поле вдоль щели в 1,7–4,7 раза",
                                "Выход: КД по ЕСКД, наглядные листы, отчёт ГОСТ 7.32, макрос CST"],
        size=15, gap=10)
notes(s, "Первый кейс: пользователь прислал препринт статьи. Claude восстановил геометрию, нашёл ошибку в формулах "
         "авторов, объяснил, почему у них плохое согласование, и предложил конструкцию с изолятором. "
         "Важный урок: пробой надо проверять расчётом во времени с реальным импульсом — статика сильно занижает поле.")

# ===================================================================== 7. Кейс 2
s = new_slide()
title(s, "Кейс 2. Компактная антенна под генератор 7 кВ")
chips = [("Даташит", "фото листа PPM0731\n→ модель импульса"), ("Вивальди 350×350", "КСВН ≤ 1,8,\nполе 9 кВ на 1 м"),
         ("Упор в физику", "рябь от раскрыва;\nрезисторы запрещены"), ("Литература", "Кошелев (ИСЭ СО РАН),\nWang & Xie (XJTU)"),
         ("Комб. антенна", "150 мм, КСВН ≤ 1,62\nна 0,5–5 ГГц")]
for i, (hd, sub) in enumerate(chips):
    x = M + i * 180
    box(s, x, 88, 168, 82, fill=COPPER if i == 4 else (DARK if i == 2 else TINT), radius=0.12, name="Этап %d" % (i + 1))
    c1 = WHITE if i in (2, 4) else DARK
    c2 = WHITE if i in (2, 4) else GRAY
    text(s, x + 10, 94, 150, 22, hd, size=15, bold=True, color=c1, font=HEAD)
    text(s, x + 10, 118, 150, 48, sub, size=12, color=c2)
    if i < 4:
        arrow(s, x + 170, 129, x + 178, 129, w=1.5)
pic(s, "viv_geom.png", M, 186, 220, 300, alt="Плоская Вивальди 350×350 с вводом")
pic(s, "ca_geom.png", 272, 186, 652, 284, alt="Комбинированная антенна: ТЕМ-рупор с профилем Клопфенштейна и магнитный виток")
text(s, M, 492, W - 2 * M, 22, "Слева: плоская Вивальди 350×350. Справа: комбинированная антенна — ТЕМ-рупор с плавным переходом "
     "сопротивления и магнитный виток, вдвое короче", size=12, color=GRAY, italic=True)
notes(s, "Второй кейс — текущая работа. Требования: 0,5–5 ГГц, 7 кВ, компактно, легко, технологично. Вивальди дала хорошее "
         "поле, но в 350 мм. Оптимизация упёрлась в отражение от раскрыва; резисторы для гашения при 7 кВ нельзя. "
         "Тогда Claude пошёл в литературу и нашёл комбинированные антенны Кошелева и работы Сианьского университета: "
         "в 150 мм КСВН не хуже 1,62 во всей полосе. Решение о технологии (без гибки) — за заказчиком.")

# ===================================================================== 8. Диагностика
s = new_slide()
title(s, "Диагностика вместо перебора")
pic(s, "hmap.png", M, 90, 470, 290, alt="Карта поверхностного тока по лапам Вивальди на 0,7 и 1,2 ГГц")
text(s, M, 388, 470, 40, "Поверхностный ток по лапам на 0,7 и 1,2 ГГц (дБ от максимума)", size=12, color=GRAY, italic=True)
steps2 = [("Симптом", "8 вариантов подряд — пик КСВН 2,5 на 0,7 ГГц при любой форме щели"),
          ("Гипотезы", "основание лап, длина балуна, вкладыш ПЭ — проверены по одной, по 5 мин"),
          ("Карта токов", "входное сопротивление «качается» с периодом двойного пробега по длине антенны"),
          ("Вывод", "отражение от раскрыва: формой не лечится — нужна другая топология")]
for i, (hd, sub) in enumerate(steps2):
    y = 92 + i * 100
    icon(s, 530, y, str(i + 1), d=34, fill=COPPER if i == 3 else TEAL)
    text(s, 576, y - 2, 350, 24, hd, size=16, bold=True, color=DARK, font=HEAD)
    text(s, 576, y + 24, 350, 60, sub, size=14, color=INK)
notes(s, "Типичная ловушка автоматизации — бесконечный перебор. Здесь оптимизатор восемь раз подряд упирался в один и тот же "
         "пик. Вместо продолжения Claude остановил расчёт, построил карту токов и проверил гипотезы по одной. "
         "Вывод о физической причине сэкономил часы бессмысленных расчётов.")

# ===================================================================== 9. Быстрая и полная модель
s = new_slide()
title(s, "Быстрая модель для поиска, полная — для решений")
cols = [("Быстрая модель", TINT, DARK, ["Идеальный балун, четверть модели", "0,5 мин на вариант", "Поле на 1 м: 9,3 кВ",
                                        "Для перебора размеров и формы"]),
        ("Полная модель", DARK, WHITE, ["Кабель RG-213, балун, вкладыш ПЭ", "14 мин → 3,7 мин после облегчения",
                                        "Поле на 1 м: 7,6 кВ", "Для выбора варианта и выводов"])]
for i, (hd, fc, tc, items) in enumerate(cols):
    x = M + i * 300
    box(s, x, 92, 284, 230, fill=fc, radius=0.05, name=hd)
    text(s, x + 18, 104, 250, 30, hd, size=20, bold=True, color=tc, font=HEAD)
    b = bullets(s, x + 18, 146, 250, 170, items, size=15, color=tc, gap=12, bold_head=False)
box(s, 664, 92, 260, 360, fill=WHITE, line=COPPER, radius=0.05, name="Урок")
text(s, 682, 104, 226, 30, "Урок", size=20, bold=True, color=COPPER, font=HEAD)
text(s, 682, 136, 226, 56, "+22 %", size=40, bold=True, color=COPPER, font=HEAD)
text(s, 682, 196, 226, 250, "Быстрая модель завысила поле на 22 % и исказила КСВН внизу полосы: полоски-продолжения лап "
     "до порта сами стали частью антенны.\n\nПоэтому выбор всегда подтверждается расчётом с реальным вводом.",
     size=14, color=INK)
text(s, M, 340, 600, 110, "Ускорение без потери точности: ферриты в модели ничего не меняли, но утраивали время; "
     "запас вокруг антенны и длина кабеля урезаны после сверки — расхождение КСВН ≤ 0,04", size=14, color=GRAY, italic=True)
notes(s, "Методический момент для курса. Быстрая модель нужна, чтобы перебирать сотни вариантов, но верить ей в деталях нельзя: "
         "здесь она завысила поле на 22 %. Решения принимаются по полной модели. Полную модель тоже можно ускорить, "
         "если сначала проверить, какие её элементы не влияют на результат.")

# ===================================================================== 10. Галерея
s = new_slide()
title(s, "Что уже сделано вместе с Claude")
tiles = [("tee.png", "Двойной волноводный тройник 13,6–14,4 ГГц: КСВН ≤ 1,16 на всех портах"),
         ("fps.png", "Ферритовый фазовращатель Ku: 390°, S11 ≤ −25 дБ"),
         ("calkit_view.png", "Набор мер КНВ 16×8 и 7,2×3,4 из меди М1"),
         ("ava_meas.png", "Антиподная Вивальди 2,4 ГГц: расчёт и измерение КСВН"),
         ("v12_hv.png", "Поля пробоя в горловине ВВ-антенны 12 кВ"),
         ("array.png", "Восстановление решётки L/S/C по фото и STEP-файлам")]
tw, thh = 280, 168
for i, (f, cap) in enumerate(tiles):
    x = M + (i % 3) * (tw + 20)
    y = 86 + (i // 3) * (thh + 50)
    box(s, x, y, tw, thh, fill=TINT, radius=0.04)
    pic(s, f, x + 6, y + 6, tw - 12, thh - 12, alt=cap, frame=False)
    text(s, x, y + thh + 4, tw, 40, cap, size=12, color=INK)
notes(s, "Галерея других работ: волноводные узлы, фазовращатели, калибровочный набор, печатные антенны с измерением, "
         "восстановление антенной решётки по фотографиям и STEP-файлам. Везде одна схема: модель кодом, расчёт, проверка, "
         "документация.")

# ===================================================================== 11. КД
s = new_slide()
title(s, "Конструкторская документация из той же модели")
pic(s, "calkit_eskd.png", M, 88, 440, 312, alt="Чертёж по ЕСКД: секция волноводная 16×8")
pic(s, "calkit_view.png", 492, 88, 432, 306, alt="Наглядный лист: детали набора мер")
bullets(s, M, 412, 880, 100, ["ЕСКД: рамка и надпись ГОСТ 2.104, шрифт, шероховатость, допуски, обозначения по классификатору",
                               "Архив изделия: STEP, проект CST и макрос для CST 2024, DXF, графики, паспорт, наглядный чертёж"],
        size=15, gap=8)
notes(s, "Документация генерируется из тех же параметров, что и модель, поэтому размеры на чертеже совпадают с рассчитанными. "
         "Слева чертёж по ЕСКД, справа наглядный лист для сборщика. Правила оформления инженер задаёт один раз — "
         "дальше они соблюдаются во всех проектах.")

# ===================================================================== 12. Плюсы
s = new_slide()
title(s, "Что даёт ИИ инженеру-антеннщику")
pros = [("⏱", "Скорость и автономность", "ночные серии расчётов, десятки вариантов без участия человека"),
        ("↻", "Воспроизводимость", "каждый результат — скрипт и набор параметров"),
        ("✎", "Широта знаний", "статьи, патенты, даташиты, ГОСТ — по запросу и в контексте задачи"),
        ("⚡", "Инженерные проверки", "пробой, КПД с рассогласованием, нагрев, допуски"),
        ("▤", "Документация", "отчёты, КД по ЕСКД, производственные архивы"),
        ("✓", "Память о правилах", "«без резисторов», «без гибки», «без вакуума» — учитывается дальше")]
for i, (g, hd, sub) in enumerate(pros):
    x = M + (i % 3) * 300
    y = 96 + (i // 3) * 196
    box(s, x, y, 284, 176, fill=TINT, radius=0.06, name="Плюс %d" % (i + 1))
    icon(s, x + 18, y + 18, g, d=44, fill=TEAL if i % 2 == 0 else COPPER, size=20)
    text(s, x + 18, y + 72, 250, 28, hd, size=17, bold=True, color=DARK, font=HEAD)
    text(s, x + 18, y + 102, 250, 66, sub, size=14, color=INK)
notes(s, "Шесть главных плюсов. Самый заметный — скорость: расчёты идут ночью. Самый недооценённый — воспроизводимость: "
         "любой график можно пересчитать. И важно, что ИИ запоминает ограничения заказчика и дальше их соблюдает.")

# ===================================================================== 13. Риски
s = new_slide()
title(s, "Ограничения и риски")
risks = [("Ошибки модели ИИ", "≈ 150 эпизодов за три недели; самая дорогая — множитель ½ в пределе Густафссона, 4 дня"),
         ("Модель может «врать»", "упрощённые модели дают красивые, но неверные цифры — нужна сверка"),
         ("Сбои инструментов", "6,4 % вызовов; зависания решателя → сторож и повтор расчёта"),
         ("Ответственность", "цели, допущения и выбор варианта остаются за инженером")]
for i, (hd, sub) in enumerate(risks):
    y = 94 + i * 96
    icon(s, M, y + 4, "!", d=36, fill=COPPER, size=18)
    text(s, M + 52, y, 520, 26, hd, size=17, bold=True, color=DARK, font=HEAD)
    text(s, M + 52, y + 28, 520, 50, sub, size=14, color=INK)
box(s, 640, 94, 284, 360, fill=DARK, radius=0.05, name="Вмешательства")
text(s, 658, 108, 250, 70, "47 %", size=60, bold=True, color=COPPER, font=HEAD)
text(s, 658, 186, 250, 120, "сообщений инженера — направление, решения и исправление ошибок", size=16, color=WHITE)
text(s, 658, 316, 250, 120, "ИИ — сильный исполнитель и собеседник, но не главный конструктор", size=15, color=MINT, italic=True)
notes(s, "Честно о минусах. Ошибки бывают, и дорогие: одна неверная формула стоила четыре дня. Упрощённая модель может "
         "выглядеть убедительно и быть неверной. Поэтому инженер задаёт цели, проверяет физику и принимает решения.")

# ===================================================================== 14. Как работать
s = new_slide()
title(s, "Как работать с ИИ продуктивно")
tips = ["Ставьте требования числами и с приоритетами: полоса, КСВН, габарит, масса",
        "Давайте первичку: даташиты, фото, статьи, чертежи",
        "Требуйте физическую проверку и сравнение с литературой",
        "Разделяйте быструю модель для поиска и полную для решений",
        "Следите за временем расчёта: прогноз решателя в первые минуты",
        "Фиксируйте правила технологии и норм — ИИ их запомнит",
        "Подтверждайте результат измерением"]
for i, tp in enumerate(tips):
    y = 92 + i * 58
    icon(s, M, y, "✓", d=32, fill=TEAL, size=15)
    text(s, M + 48, y + 2, 520, 50, tp, size=16, color=INK)
pic(s, "ava_meas.png", 556, 150, 368, 220, alt="Сравнение расчётного и измеренного КСВН антиподной Вивальди")
text(s, 556, 346, 368, 40, "Расчёт и измерение антиподной Вивальди 2,4 ГГц", size=12, color=GRAY, italic=True)
notes(s, "Практические советы для тех, кто будет так работать. Главное: чёткие численные требования, первичные данные "
         "и проверка физики. И последний шаг всегда — измерение: справа пример, где расчёт сверен с измеренным КСВН.")

# ===================================================================== 15. Итог
s = new_slide(dark=True)
title(s, "Итог", dark=True, size=40).Top = 60
outs = [("Полный цикл", "от статьи и даташита до расчёта, оптимизации и КД"),
        ("Скорость", "автоматизация CST и ночные серии: десятки вариантов без ручного труда"),
        ("Качество", "пока инженер задаёт цели и проверяет физику")]
for i, (hd, sub) in enumerate(outs):
    y = 150 + i * 92
    icon(s, M, y, str(i + 1), d=42, fill=COPPER, size=18)
    text(s, M + 60, y - 2, 560, 30, hd, size=22, bold=True, color=WHITE, font=HEAD)
    text(s, M + 60, y + 30, 560, 40, sub, size=16, color=MINT)
box(s, 640, 110, 284, 214, fill=WHITE, radius=0.05)
pic(s, "v12_hv.png", 648, 118, 268, 198, alt="Поля пробоя в горловине высоковольтной антенны", frame=False)
text(s, 640, 400, 284, 60, "Вопросы?", size=36, bold=True, color=COPPER, font=HEAD, align=3)
notes(s, "Итог: ИИ-ассистент с доступом к CST закрывает полный цикл проектирования и резко ускоряет рутину. "
         "Качество результата определяется тем, насколько хорошо инженер ставит задачу и проверяет выводы. Спасибо, вопросы.")

# ===================================================================== сохранение и выгрузка картинок
if OUT.exists():
    OUT.unlink()
pres.SaveAs(str(OUT), 24)
for i in range(1, pres.Slides.Count + 1):
    pres.Slides(i).Export(str(PNG / ("slide_%02d.png" % i)), "PNG", 1600, 900)
pres.Close()
print("ok", OUT, "слайдов", i)
