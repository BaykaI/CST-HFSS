# -*- coding: utf-8 -*-
"""3D-просмотр стенда v5.2 (без токарки): детали v5 (порты, пластина, образец, КВП, крепёж) + новые CadQuery
(основание, задняя стойка, вал D с кулачком, флажок, держатель датчиков, кронштейн, мотор, направляющие с кольцами).
-> mech\\stand5\\Стенд_просмотр.html (тот же файл, что публиковался для v5)."""
import base64
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\diel\cst")
sys.argv = sys.argv[:1]
from mech_view import read_stl  # noqa: E402
import plastic5 as P  # noqa: E402

D = Path(r"C:\WORK\diel\cst\mech\stand5")
names = [l.split("|")[0] for l in (D / "Стенд_16x8_v5_тела.txt").read_text(encoding="cp1251").splitlines() if l.strip()]
KEEP = {3, 4, 5, 6, 13, 14, 15, 16, 17, 18}         # тела v5, которые остаются как есть

POS = {
    1: ("Основание", "1", "Д16Т, фрезеровка",
        "Плита 193×110 мм с опорами вала (Ø8H8, вал вращается прямо в них со смазкой). Несёт порт 1 (4×М5 + 2 штифта), "
        "заднюю стойку, держатель датчиков (слева, М3) и кронштейн мотора (справа, М4). В силовую цепь пружин не входит.",
        "#8a929c"),
    2: ("Порт 1 неподвижный", "1", "Д16Т, фрезеровка + ЭЭО",
        "Переходник от фланца КВП1 к измерительному торцу (бобышка 26×18, плоскостность 0,002). Канал 16×8 и два "
        "отверстия Ø12P7 под направляющие прошиты ЭЭО в одной установке; валы входят с натягом - ось канала и база "
        "пластины совпадают с точностью ~0,01 мм.", "#b7bfca"),
    3: ("Вставка-пластина 15 мм", "2–3", "Д16Т, фрезеровка + ЭЭО",
        "Пластина 96×49×15 с окном 16×8. Базируется кинематически: левый вал - призма 90°, правый - плоский паз. "
        "Смещение канала ≤ 0,025 мм (иначе в образце запирается TE20). Торцы плоские. Так же сделаны линия 21,7 и "
        "отражающая мера.", "#d3dae3"),
    4: ("Образец", "—", "печать филаментом, шлифовка",
        "16,00×8×14,85 мм. Положение внутри пластины на результат не влияет (метод S21S12−S11S22), определяется по "
        "фазам S11/S22.", "#e8862a"),
    5: ("Порт 2 подвижный", "1", "Д16Т, фрезеровка + ЭЭО",
        "Едет по направляющим на втулках; снизу зуб со вставкой из шпонки 10×8 - за неё кулачок отводит порт на 10 мм.",
        "#b7bfca"),
    6: ("Втулки бронзографитовые", "2", "покупные 12×16×12",
        "Запрессованы в порт 2, отверстия пройдены ЭЭО вместе с каналом; правая - овальная 12,4 по x.", "#b98a52"),
    7: ("Направляющие Ø12 + кольца", "2 + 4", "вал линейный L160, кольца DIN 705",
        "Покупной закалённый вал без обработки концов: в порт 1 с натягом, спереди и сзади разрезные установочные кольца. "
        "Через них замыкается сила пружин, на них висит пластина.", "#6c737d"),
    8: ("Пружины сжатия", "2", "покупные 3×21×100",
        "≈200 Н каждая на длине 68 мм; длину выставляет заднее кольцо.", "#56616f"),
    9: ("Задняя стойка", "1", "Д16Т, фрезеровка", "Упор пружин; к основанию 2×М5. Отверстия Ø12,5 свободные.", "#aab2bd"),
    10: ("Вал D Ø8 + кулачок", "1 + 1", "вал покупной, кулачок сталь 45 (ЭЭО)",
         "С-образный кулачок Ø18, эксцентриситет 5,5, на лыске вала (винт М4). Поворот на 180° через низ отводит порт 2 на "
         "10 мм; в «закрыто» до вставки зуба 1 мм - прижим только от пружин.", "#4a5058"),
    11: ("Мотор-редуктор, муфта, кронштейн", "1", "покупные + кронштейн Д16Т",
         "Червячный 5840-31ZY 12 В через муфту Ольдгема 8-8 L25; кронштейн к правой грани основания. Во время развёртки "
         "ВАЦ драйвер спит.", "#59606a"),
    12: ("Датчики положения", "2 + флажок", "A3144 в держателе Д16Т, флажок Д16Т с магнитом",
         "Флажок Ø24 на левом конце вала, магнит Ø3×2: в «закрыто» он против датчика, ближнего к порту 2, в «открыто» - "
         "против второго.", "#2a2c31"),
    13: ("Блок управления", "1", "ESP32-C3 + DRV8871, корпус печать",
         "Кнопки «Открыть/Закрыть», USB к компьютеру, радио не включается.", "#2f3338"),
    14: ("КВП1 (покупной)", "1", "имеется", "Фланец 16×8 ГОСТ 13317-89; выставляется калибром 15,96×7,96.", "#c4a160"),
    15: ("КВП2 (покупной)", "1", "имеется", "Едет вместе с портом 2.", "#c4a160"),
    16: ("Винты М4×12", "8", "ISO 4762", "Крепят фланцы КВП к портам.", "#353940"),
    17: ("Винты М5×16", "6", "ISO 4762", "Снизу через основание: 4 - порт 1, 2 - задняя стойка.", "#353940"),
    18: ("Штифты Ø5×16", "2", "ISO 8734", "Повторяемая установка порта 1 на основание.", "#353940"),
}
MOVE = {5, 6, 15}
EX = {1: (0, -35, 0), 2: (0, 0, -35), 3: (0, 50, 0), 4: (0, 50, -40), 5: (0, 0, 40), 6: (0, 0, 40), 7: ("sx", 0, 0),
      9: (0, 0, 95), 10: (0, -25, 0), 11: (45, 0, 0), 12: (-35, 0, 0), 13: (-30, 0, -25), 14: (0, 0, -75), 15: (0, 0, 85),
      17: (0, -45, 0), 18: (0, -45, 0)}


def tris(w):
    s = w.val() if hasattr(w, "val") else w
    v, f = s.tessellate(0.03, 0.2)
    V = np.array([(p.x, p.y, p.z) for p in v], np.float32)
    return V[np.array(f)].reshape(-1)


parts = []


def add(pos, body, arr, cam=False, spring=False, x=0.0):
    t = arr.reshape(-1, 3) if arr is not None else None
    cx = float(t[:, 0].mean()) if t is not None else x
    sx = -28 if cx < 0 else 28
    it = dict(pos=pos, body=body)
    if spring:
        it.update(spring=True, x=x)
    else:
        it["b64"] = base64.b64encode(arr.astype(np.float32).tobytes()).decode()
    op = (0, 0, 10) if (pos in MOVE or (pos == 16 and "_2_" in body)) else ((0, 40, 0) if pos in (3, 4) else (0, 0, 0))
    if pos == 16:
        ex = (0, 0, -58 if "_1_" in body else 95)
    elif pos == 12 and cam:
        ex = EX[10]                                   # флажок вращается вместе с валом (общая группа)
    else:
        ex = tuple(sx if v == "sx" else v for v in EX.get(pos, (0, 0, 0)))
    it.update(open=op, ex=ex, cam=cam, kvp=pos in (14, 15, 16))
    parts.append(it)


for i, full in enumerate(names):
    comp, body = full.split(":")
    pos = int(comp[:2])
    if pos in KEEP:
        add(pos, body, read_stl(D / "stl" / ("%02d.stl" % i)).astype(np.float32).reshape(-1))
add(1, "Основание", tris(P.base()))
p1 = P.port1_v52(P.load("02_Порт1_неподвижный.stp")[0])
add(2, "Порт1_неподвижный", tris(p1))
for k, sx in enumerate((-36, 36), 1):
    add(7, "Направляющая_%d" % k, tris(P.rod(sx)))
    add(8, "Пружина_%d" % k, None, spring=True, x=float(sx))
for k, c in enumerate(P.collars(), 1):
    add(7, "Кольцо_%d" % k, tris(c))
add(9, "Задняя_стойка", tris(P.rear()))
add(10, "Вал_D8", tris(P.shaft()), cam=True)
add(10, "Кулачок", tris(P.cam()), cam=True)
add(11, "Кронштейн", tris(P.motor_bracket()))
add(11, "Муфта", tris(P.coupling_dummy()))
add(11, "Мотор-редуктор", tris(P.motor_dummy()))
add(12, "Держатель", tris(P.sensor_holder()))
add(12, "Флажок", tris(P.flag()), cam=True)
for z in (P.cz + P.RMAG, P.cz - P.RMAG):
    add(12, "A3144", tris(P.box(-69.8, -68, P.cy - 1.6, P.cy + 1.6, z - 2.0, z + 2.0)))

# ---- меры калибровки: за стендом, в рабочем положении (ось канала по z), на уровне верха основания
import cadquery as cq  # noqa: E402
POS.update({
    19: ("Мера «прямое» (пустой держатель 15)", "1", "МГТУ.468541.172", "TRL Thru: линия 15 мм, в S2VNA задержка "
         "50,03 пс. Это тот же держатель, что для образцов, только пустой.", "#9fb8d6"),
    20: ("Мера КЗ (сплошная 15)", "1", "МГТУ.468541.172-02", "TRL Reflect: короткое замыкание в плоскости торца - сразу на "
         "оба порта, металл между ними развязывает порты.", "#c9a46a"),
    21: ("Мера «линия» 21,7", "1", "МГТУ.468541.172-01", "TRL Line: на 6,7 мм длиннее прямого, 60…119° по полосе 12-17,5 ГГц; "
         "задержка 72,38 пс. Единственная мера, при которой порт 2 сдвигается.", "#8fc5a0"),
    22: ("Мера КЗ двойная λ/8", "1", "МГТУ.468517.181", "Карманы 16×8 глубиной 3,363 с обеих сторон: смещённое КЗ на оба "
         "порта. Проверка калибровки (stand.py verify) и «Load» в запасном SOLT.", "#d48f8f"),
    23: ("Мера КЗ двойная λ/4 («ХХ»)", "1", "МГТУ.468517.181-01", "Карманы глубиной 6,725: на средней частоте отражает как "
         "холостой ход. Проверка калибровки и «Open» в запасном SOLT. Включите разрез - видны карманы и перегородка 1,55.",
         "#b39ad6"),
})
pl_ch = P.load("03_Вставка_пластина_15мм.stp")[0]
pl_sol = P.load("03b_Вставка_Reflect_15мм.stp")[0]
pl_line = P.load("03a_Вставка_Line2_21.7мм.stp")[0]


def oshort(h):
    w = cq.Workplane().add(pl_sol)
    for z0 in (0.0, 15.0 - h):
        w = w.cut(cq.Workplane("XY").box(16, 8, h, centered=(True, True, False)).edges("|Z").fillet(1.0).translate((0, 0, z0)))
    return w.val()


z0 = 150.0
for pos, sol, Lz in ((19, pl_ch, 15.0), (20, pl_sol, 15.0), (21, pl_line, 21.7), (22, oshort(3.363), 15.0),
                     (23, oshort(6.725), 15.0)):
    sol = sol.translate(cq.Vector(0, -22.0, z0))
    arr = tris(sol)
    parts.append(dict(pos=pos, body=POS[pos][0], b64=base64.b64encode(arr.astype(np.float32).tobytes()).decode(),
                      open=(0, 0, 0), ex=(0, 0, 12.0 * (pos - 18)), cam=False, kvp=False))
    z0 += Lz + 18.0

info = {k: dict(name=v[0], qty=v[1], make=v[2], text=v[3], color=v[4]) for k, v in POS.items()}
data = json.dumps(dict(parts=parts, pos=info), ensure_ascii=False)

H = Path(r"C:\WORK\diel\cst\_viewer_tpl.html").read_text(encoding="utf-8")
H = H.replace("Образец стоит в цельной вставке между двумя портами; прижим дают пружины, рукоятка только открывает.",
              "Версия 5.2 - без токарки: всё фрезеровкой и ЭЭО, остальное покупное. Образец стоит во вставке-пластине на "
              "направляющих (призма + плоскость) между двумя портами; прижим дают пружины, мотор только открывает.")
H = re.sub(r'<ol class="steps">.*?</ol>\s*<p class="note"[^>]*>.*?</p>',
           '<ol class="steps"><li>«Открыть»: мотор поворачивает кулачок через низ, порт 2 с КВП2 отходит на 10 мм.</li>'
           '<li>Пластину поднять за ушки — она просто снимается с направляющих.</li>'
           '<li>Опустить пластину с новым образцом: вырезы садятся на направляющие.</li>'
           '<li>«Закрыть»: пружины прижимают, датчик Холла подтверждает, stand.py снимает .s2p и считает ε′, tgδ.</li></ol>'
           '<p class="note" style="margin-top:8px">Флажок с магнитом слева на валу показывает положение кулачка. За стендом - пять пластин-мер для калибровки ВАЦ (TRL: прямое, КЗ, линия; проверка: КЗ λ/8 и λ/4).</p>', H, flags=re.S)
H = re.sub(r"function openOffset\(p\)\{.*?\n\}\nfunction explodeOffset\(p\)\{.*?\n\}\n",
           "function openOffset(p){ return new THREE.Vector3(p.open[0], p.open[1], p.open[2]); }\n"
           "function explodeOffset(p){ return new THREE.Vector3(p.ex[0], p.ex[1], p.ex[2]); }\n", H, flags=re.S)
H = H.replace("if (p.pos === 10){ const len", "if (p.spring){ const len")
H = H.replace("else if (p.pos === 12){ ecc.position", "else if (p.cam){ ecc.position")
H = H.replace("if (p.pos === 12){ m.position.set(0, 32, -18.5)", "if (p.cam){ m.position.set(0, 32, -18.5)")
H = H.replace("ecc.rotation.x = Math.PI*openT;", "ecc.rotation.x = -Math.PI*openT;")      # через низ
H = H.replace("metalness: p.pos===6||p.pos===8?0.0:0.35", "metalness: p.pos===4||p.pos===6?0.0:0.35")
H = H.replace("if ([13,14,15].includes(m.userData.p.pos)) m.visible", "if (m.userData.p.kvp) m.visible")
H = H.replace("const len = 68 - 11*openT;", "const len = 68 - 10*openT;")
H = H.replace("m.position.set(p.x + off.x, off.y, 35 + 11*openT", "m.position.set(p.x + off.x, off.y, 35 + 10*openT")
H = H.replace("select(5); tick();", "select(10); tick();")
H = H.replace("camera.position.set(-230, 150, -170);", "camera.position.set(-330, 220, -150);")
H = H.replace("controls.target.set(0, -5, 25);", "controls.target.set(0, -10, 95);")
H = H.replace('<h3 id="s-name">Вставка-держатель 15 мм</h3>', '<h3 id="s-name">Вал D Ø8 + кулачок</h3>')

# ---- бегунок хода порта 2: θ кулачка 0…180°, ход = max(0; 4,5 − 5,5·cos θ) мм (контакт с вставкой зуба с θ ≈ 35°)
H = H.replace(
    '<label class="ctl" for="explode">',
    '<label class="ctl" for="stroke">Ход порта 2 <input id="stroke" type="range" min="0" max="180" step="1" value="0">'
    '</label><span id="stroke-val" class="note" style="min-width:15ch">0,0 мм · кулачок 0°</span>'
    '<label class="ctl" for="explode">')
H = H.replace(
    "const off = openOffset(p).multiplyScalar(openT).add(explodeOffset(p).multiplyScalar(expl));",
    "const th = Math.PI*Math.min(1, openT/0.6), lf = Math.max(0, (openT - 0.6)/0.4), "
    "disp = Math.max(0, 4.5 - 5.5*Math.cos(th));\n"
    "    const kk = p.open[2] !== 0 ? disp/10 : lf;\n"
    "    const off = openOffset(p).multiplyScalar(kk).add(explodeOffset(p).multiplyScalar(expl));")
H = H.replace("const len = 68 - 10*openT;", "const len = 68 - disp;")
H = H.replace("m.position.set(p.x + off.x, off.y, 35 + 10*openT", "m.position.set(p.x + off.x, off.y, 35 + disp")
H = H.replace("ecc.rotation.x = -Math.PI*openT;", "ecc.rotation.x = -th;")
H = H.replace(
    "document.getElementById('explode').addEventListener('input', e => { expl = +e.target.value; layout(); });",
    "document.getElementById('explode').addEventListener('input', e => { expl = +e.target.value; layout(); });\n"
    "const stroke = document.getElementById('stroke'), strokeVal = document.getElementById('stroke-val');\n"
    "function syncStroke(){ const th = 180*Math.min(1, openT/0.6), d = Math.max(0, 4.5 - 5.5*Math.cos(th*Math.PI/180));\n"
    "  stroke.value = Math.round(th); strokeVal.textContent = d.toFixed(1).replace('.', ',') + ' мм · кулачок ' + "
    "Math.round(th) + '°' + (openT > 0.6 ? ' · пластина поднята' : ''); }\n"
    "stroke.addEventListener('input', e => { openT = (+e.target.value)/180*0.6; openGoal = openT; "
    "bC.setAttribute('aria-pressed', String(openT === 0)); bO.setAttribute('aria-pressed', 'false'); layout(); syncStroke(); });")
H = H.replace("openT = reduce ? openGoal : openT + (openGoal - openT)*0.12; layout(); }",
              "openT = reduce ? openGoal : openT + (openGoal - openT)*0.12; layout(); syncStroke(); }")
out = D / "Стенд_просмотр.html"
out.write_text(H.replace("__DATA__", data), encoding="utf-8")
print("ok", round(out.stat().st_size / 1024), "KB", "rotation.x = -th" in H, "syncStroke(); }" in H, "disp = Math.max" in H, "const len = 68 - disp" in H)
