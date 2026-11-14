# -*- coding: utf-8 -*-
"""Интерактивный 3D-просмотр стенда (three.js) с подписями деталей -> mech\\stand2\\Стенд_просмотр.html"""
import base64
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\diel\cst")
ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]
from mech_view import read_stl  # noqa: E402

D = Path(ARGS[0]) if ARGS else Path(r"C:\WORK\diel\cst\mech\stand2")
TAG = ARGS[1] if len(ARGS) > 1 else "Стенд_16x8_сборка"
names = [l.split("|")[0] for l in (D / (TAG + "_тела.txt")).read_text(encoding="cp1251").splitlines() if l.strip()]

POS = {  # номер позиции: (название, кол-во, изготовление, назначение, цвет)
    1: ("Основание", "1", "Д16Т, фрезеровка",
        "Плита 110×207×12 мм. Несёт порт 1 и две опоры вала эксцентрика. Силу прижима не воспринимает.", "#8a929c"),
    2: ("Порт 1 неподвижный", "1", "печать AlSi10Mg + ЭЭО канала",
        "Переходник от фланца КВП1 к измерительному торцу. КВП1 прикручен сзади один раз штатными винтами М4. "
        "Передний торец притёрт: это плоскость калибровки. Канал 16×8 прошит электроэрозией. В плиту ввёрнуты обе направляющие.",
        "#b7bfca"),
    3: ("Штифт круглый Ø4", "1", "покупной, DIN 6325",
        "Задаёт положение вставки поперёк оси. Выступает из торца порта 1 на 2,5 мм.", "#3c4149"),
    4: ("Штифт срезанный Ø4", "1", "покупной, лыски шлифовать",
        "С двумя лысками: держит только поворот вставки вокруг оси. Вместе с круглым штифтом даёт базирование без натяга.",
        "#3c4149"),
    5: ("Вставка-держатель 15 мм", "2–3", "печать AlSi10Mg + ЭЭО канала",
        "Цельная, без швов. Канал 16,00×8,00 ±0,005 мм. На торцах контактный поясок 1,5 мм вокруг канала, остальное занижено "
        "на 0,03 мм. Сверху ручка. По тому же чертежу: Line2 21,7 мм и сплошной Reflect для калибровки LRL.", "#d3dae3"),
    6: ("Образец", "—", "печать филаментом, шлифовка",
        "Брусок 15,95×8×14,97 мм. Вдвигается в канал до упорной плиты и встаёт вровень с торцом порта 1. "
        "По b — скользящая посадка, зазор измеряется и учитывается поправкой.", "#e8862a"),
    7: ("Порт 2 подвижный", "1", "печать AlSi10Mg + ЭЭО канала",
        "Такой же переходник к КВП2, но ездит по направляющим. Штифтов нет. Снизу зуб, за который эксцентрик отводит порт.",
        "#b7bfca"),
    8: ("Втулки скольжения", "2", "полиацеталь",
        "Зазор на валу около 0,1 мм: порт 2 сам выравнивается по торцу вставки.", "#2a2c31"),
    9: ("Направляющие Ø12", "2", "покупной шлифованный вал",
        "Ввёрнуты в порт 1, на другом конце держат заднюю плиту. Сила прижима замыкается через них на уровне оси канала.",
        "#6c737d"),
    10: ("Пружины сжатия", "2", "покупные, ≈200 Н каждая",
         "Давят на порт 2, тот — на вставку и порт 1. Усилие одно и то же при каждом закрытии, от руки не зависит.",
         "#56616f"),
    11: ("Задняя плита", "1", "печать AlSi10Mg",
         "Упор пружин. Закреплена на направляющих стопорными винтами М5; для Line2 переставляется на 6,7 мм.", "#aab2bd"),
    12: ("Эксцентрик с рукояткой", "1", "сталь",
         "Поворот рукоятки отводит порт 2 на 11 мм для смены вставки. В рабочем положении кулачок не касается порта: "
         "прижим только от пружин.", "#4a5058"),
    13: ("КВП1 (покупной)", "1", "имеется",
         "Условная модель: фланец 16×8 по ГОСТ 13317-89 (□35, канавка Ø24/30), разъём на широкой стенке. Не дорабатывается.",
         "#c4a160"),
    14: ("КВП2 (покупной)", "1", "имеется",
         "То же. Едет вместе с портом 2, при смене вставки отходит на 11 мм.", "#c4a160"),
    15: ("Винты М4×12", "8", "покупные, ISO 4762",
         "Крепят фланцы КВП к портам по штатным отверстиям 25×26. Ставятся один раз.", "#353940"),
}
V3 = "stand3" in str(ARGS[0] if ARGS else "")
if V3:
    POS[1] = ("Основание", "1", "Д16Т, фрезеровка",
              "Плита 110×213×12 мм. Несёт порт 1, опоры вала эксцентрика, станцию заправки, мотор и блок управления. "
              "Под вставкой — ложемент: две опоры на 0,2 мм ниже рабочего положения (накладка — фторопластовая лента). "
              "Вставка ставится на них и попадает на штифты без прицеливания. Силу прижима основание не несёт.", "#8a929c")
    POS[6] = ("Образец", "—", "печать филаментом, шлифовка",
              "Брусок 15,95×8×14,85 мм — на 0,15 мм короче вставки, поэтому никогда не выступает и не несёт усилие прижима; "
              "его положение внутри вставки на результат не влияет (обработка по S21S12−S11S22). На узкой грани — полоска "
              "фторопластовой ленты 0,05 мм: трением держит образец, чтобы он не выпал и не заехал в порт. У узкой стенки "
              "поля нет, влияние полоски ~10⁻⁶ по ε′.", "#e8862a")
    POS[12] = ("Вал с кулачком", "1", "сталь",
               "Поворот на 180° отводит порт 2 на 11 мм за зуб. В рабочем положении кулачок не касается порта: прижим "
               "только от пружин. Вращает мотор-редуктор.", "#4a5058")
    POS[16] = ("Мотор-редуктор 12 В", "1", "покупной, червячный (класс 5840-31ZY, 10 об/мин, ≥5 Н·м)",
               "Поворачивает вал кулачка на 180° за ~3 с. Нужный момент ≈3 Н·м (≈490 Н × 5,5 мм с трением). Червяк "
               "самотормозящий: держит открытое положение без тока. Пропало питание — стенд остаётся как был, прижим "
               "по-прежнему даёт пружина. Стоит на кронштейне сбоку основания.", "#59606a")
    POS[17] = ("Концевики", "2", "покупные микропереключатели",
               "Положения «открыто» и «закрыто»: останавливают мотор и подтверждают скрипту, что стенд закрыт, прежде "
               "чем снимать S-параметры.", "#2a2c31")
    POS[18] = ("Станция заправки", "1", "печать AlSi10Mg, верх притёрт",
               "Площадка с теми же двумя штифтами, что на порту 1. Вставка стоит в ней вертикально; образец опускается "
               "под своим весом до плоского упора и встаёт вровень с торцом — без упорной плиты и толкания. Здесь же "
               "ждёт запасная вставка со следующим образцом.", "#9aa4b1")
    POS[19] = ("Блок управления", "1", "корпус + ESP32-S3 + драйвер мотора",
               "Кнопки «Открыть» и «Закрыть» и USB к компьютеру. Скрипт измерения может сам открыть стенд, дождаться "
               "замены, закрыть, проверить концевик, снять .s2p в S2VNA и посчитать ε′, tgδ.", "#2f3338")
    POS[20] = ("Держатель кабеля", "1", "печать AlSi10Mg",
               "Фиксирует кабель над разъёмом КВП2. Кабель едет вместе с портом 2, и его изгиб при каждом закрытии "
               "одинаковый — меньше разброс фазы.", "#aab2bd")

parts = []
for i, full in enumerate(names):
    comp, body = full.split(":")
    pos = int(comp[:2])
    item = dict(i=i, pos=pos, body=body.replace("_", " ").replace("O4", "Ø4").replace("O12", "Ø12"))
    if pos == 10:                                  # пружины строятся в браузере
        x = -36.0 if body.endswith("1") else 36.0
        item.update(spring=True, x=x)
    else:
        t = read_stl(D / "stl" / ("%02d.stl" % i)).astype(np.float32)
        item["b64"] = base64.b64encode(t.reshape(-1).tobytes()).decode()
        c = t.reshape(-1, 3)
        item["cx"] = float(c[:, 0].mean())
    if pos == 15:
        item["kvp"] = 2 if "_2_" in body else 1
    if "запас" in comp:
        item["spare"] = True
    parts.append(item)

info = {k: dict(name=v[0], qty=v[1], make=v[2], text=v[3], color=v[4]) for k, v in POS.items()}
data = json.dumps(dict(parts=parts, pos=info), ensure_ascii=False)

HTML = r"""<title>Стенд смены образца 16×8</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Golos+Text:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap">
<style>
/* Лист-паспорт оснастки: слева 3D-вид с управлением, справа позиции спецификации; на телефоне — одна колонка */
:root{
  --bg:#eef1f4; --panel:#ffffff; --ink:#1c2128; --muted:#5b6573; --line:#d6dce4;
  --accent:#d9731f; --accent-soft:#fbe8d6; --view:#e3e8ee;
  --f-body:"Golos Text",system-ui,"Segoe UI",sans-serif; --f-mono:"JetBrains Mono",ui-monospace,Consolas,monospace;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --bg:#14181d; --panel:#1b2027; --ink:#e6eaef; --muted:#9aa5b3; --line:#2c333d;
  --accent:#f0913f; --accent-soft:#3a2a1c; --view:#10141a; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#14181d; --panel:#1b2027; --ink:#e6eaef; --muted:#9aa5b3; --line:#2c333d;
  --accent:#f0913f; --accent-soft:#3a2a1c; --view:#10141a; color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font-family:var(--f-body);font-size:15px;line-height:1.5;margin:0}
.wrap{max-width:1400px;margin:0 auto;padding-inline:16px;padding-block:20px 32px;display:grid;gap:16px}
header h1{font-size:1.55rem;font-weight:700;margin:0;text-wrap:balance;letter-spacing:-.01em}
header p{margin:.35rem 0 0;color:var(--muted);max-width:75ch}
.main{display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:16px;align-items:start}
@media (max-width:980px){.main{grid-template-columns:minmax(0,1fr)}}
.stage{background:var(--view);border:1px solid var(--line);border-radius:10px;overflow:hidden;position:relative;min-width:0}
#cv{display:block;width:100%;height:min(68vh,640px);min-height:380px;cursor:grab}
.tip{position:absolute;pointer-events:none;background:var(--panel);color:var(--ink);border:1px solid var(--line);
  border-radius:6px;padding:3px 8px;font-size:.82rem;white-space:nowrap;transform:translate(10px,-120%)}
.bar{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;padding:10px 12px;border-top:1px solid var(--line);background:var(--panel)}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden}
.seg button{font:inherit;font-size:.88rem;border:0;background:transparent;color:var(--ink);padding:6px 12px;cursor:pointer}
.seg button[aria-pressed="true"]{background:var(--accent);color:#fff}
.seg button:focus-visible,.chk input:focus-visible,input[type=range]:focus-visible,.item:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.ctl{display:flex;align-items:center;gap:8px;font-size:.88rem;color:var(--muted)}
.ctl input[type=range]{width:130px;accent-color:var(--accent)}
.chk{display:flex;align-items:center;gap:6px;font-size:.88rem;color:var(--muted);cursor:pointer}
.chk input{accent-color:var(--accent)}
aside{display:grid;gap:12px;min-width:0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.card h2{font-size:.78rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin:0 0 8px;font-weight:600}
#sel h3{margin:0;font-size:1.12rem;font-weight:600}
#sel .meta{font-family:var(--f-mono);font-size:.78rem;color:var(--muted);margin:.2rem 0 .5rem}
#sel p{margin:0}
.list{display:grid;gap:2px;max-height:430px;overflow:auto}
.item{display:grid;grid-template-columns:2.2rem minmax(0,1fr) auto;gap:8px;align-items:center;padding:6px 8px;border-radius:6px;cursor:pointer;border:0;background:transparent;color:inherit;font:inherit;text-align:left}
.item:hover{background:var(--bg)}
.item.on{background:var(--accent-soft)}
.num{font-family:var(--f-mono);font-size:.8rem;color:var(--muted);font-variant-numeric:tabular-nums}
.sw{width:12px;height:12px;border-radius:3px;border:1px solid var(--line)}
.steps{margin:0;padding-left:1.2rem;display:grid;gap:4px}
.steps li::marker{color:var(--accent);font-family:var(--f-mono)}
.note{font-size:.84rem;color:var(--muted);margin:0}
</style>

<div class="wrap">
  <header>
    <h1>Стенд смены образца 16×8</h1>
    <p>Измерение ε′ и tgδ филаментов в волноводе 16×8 мм, 12–17,5 ГГц, на покупных КВП с фланцем ГОСТ 13317-89.
    Образец стоит в цельной вставке между двумя портами; прижим дают пружины, рукоятка только открывает.
    Нажмите на деталь в 3D или в списке, чтобы увидеть, зачем она нужна.</p>
  </header>
  <div class="main">
    <section class="stage" aria-label="3D-модель стенда">
      <canvas id="cv"></canvas>
      <div class="tip" id="tip" hidden></div>
      <div class="bar">
        <div class="seg" role="group" aria-label="Положение">
          <button id="b-closed" aria-pressed="true">Измерение</button>
          <button id="b-open" aria-pressed="false">Смена образца</button>
        </div>
        <label class="ctl" for="explode">Разнести <input id="explode" type="range" min="0" max="1" step="0.01" value="0"></label>
        <label class="chk" for="cut"><input id="cut" type="checkbox"> Разрез по оси</label>
        <label class="chk" for="kvp"><input id="kvp" type="checkbox" checked> КВП</label>
      </div>
    </section>
    <aside>
      <div class="card" id="sel" aria-live="polite">
        <h2>Деталь</h2>
        <h3 id="s-name">Вставка-держатель 15 мм</h3>
        <div class="meta" id="s-meta"></div>
        <p id="s-text"></p>
      </div>
      <div class="card">
        <h2>Позиции</h2>
        <div class="list" id="list"></div>
      </div>
      <div class="card">
        <h2>Смена образца, ≈15 с</h2>
        <ol class="steps">
          <li>Рукоятку эксцентрика вниз: порт 2 с КВП2 отходит на 11 мм.</li>
          <li>Вставку сдвинуть со штифтов и поднять за ручку.</li>
          <li>Толкателем выдавить образец, новый вдвинуть до упорной плиты.</li>
          <li>Вставку на штифты, рукоятку вверх: пружины прижимают.</li>
        </ol>
        <p class="note" style="margin-top:8px">С двумя вставками следующий образец готовится, пока идёт измерение.</p>
      </div>
    </aside>
  </div>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>
const DATA = __DATA__;
(function(){
const cv = document.getElementById('cv');
const renderer = new THREE.WebGLRenderer({canvas: cv, antialias: true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.localClippingEnabled = true;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, 1, 1, 3000);
camera.position.set(-230, 150, -170);
const controls = new THREE.OrbitControls(camera, cv);
controls.target.set(0, -5, 25);
controls.enableDamping = true;
scene.add(new THREE.HemisphereLight(0xffffff, 0x8090a0, 0.75));
const sun = new THREE.DirectionalLight(0xffffff, 0.75); sun.position.set(-150, 250, -100); scene.add(sun);
const fill = new THREE.DirectionalLight(0xffffff, 0.3); fill.position.set(200, 80, 250); scene.add(fill);
const clip = new THREE.Plane(new THREE.Vector3(1, 0, 0), 0.01);

function themeColor(){ return getComputedStyle(document.documentElement).getPropertyValue('--view').trim() || '#e3e8ee'; }
function applyTheme(){ scene.background = new THREE.Color(themeColor()); }
applyTheme();
try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', applyTheme); } catch(e) {}
new MutationObserver(applyTheme).observe(document.documentElement, {attributes: true, attributeFilter: ['data-theme']});

function decode(b64){ const s = atob(b64); const u = new Uint8Array(s.length); for (let i=0;i<s.length;i++) u[i]=s.charCodeAt(i); return new Float32Array(u.buffer); }
function springGeom(len){
  const turns = 11, R = 9.5, pts = [];
  for (let k=0;k<=turns*24;k++){ const a = k/24*2*Math.PI; pts.push(new THREE.Vector3(R*Math.cos(a), R*Math.sin(a), k/(turns*24)*len)); }
  return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), turns*48, 1.5, 8, false);
}
const meshes = [];
const ecc = new THREE.Group(); ecc.position.set(0, -32, 18.5); scene.add(ecc);   // ось эксцентрика
for (const p of DATA.parts){
  const info = DATA.pos[p.pos];
  const mat = new THREE.MeshStandardMaterial({color: info.color, metalness: p.pos===6||p.pos===8?0.0:0.35, roughness: 0.55,
                                              side: THREE.DoubleSide, clippingPlanes: []});
  let geo, m;
  if (p.spring){ geo = springGeom(68); m = new THREE.Mesh(geo, mat); m.position.set(p.x, 0, 35); }
  else { geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(decode(p.b64), 3)); geo.computeVertexNormals(); m = new THREE.Mesh(geo, mat); }
  m.userData = {p, base: m.position.clone()};
  if (p.pos === 12){ m.position.set(0, 32, -18.5); m.userData.base = m.position.clone(); ecc.add(m); } else scene.add(m);
  meshes.push(m);
}
// положение «открыто»: что сдвигается
function openOffset(p){
  if ([7,8,14,20].includes(p.pos) || (p.pos===15 && p.kvp===2)) return new THREE.Vector3(0,0,11);
  if ((p.pos===5 || p.pos===6) && !p.spare) return new THREE.Vector3(0,32,4);
  return new THREE.Vector3();
}
function explodeOffset(p){
  const sx = (p.x || p.cx || 0) < 0 ? -1 : 1;
  if (p.spare) return new THREE.Vector3(10, p.pos===6 ? 70 : 35, -20);
  switch(p.pos){
    case 16: return new THREE.Vector3(45,0,0);
    case 17: return new THREE.Vector3(45,25,0);
    case 18: return new THREE.Vector3(10,0,-20);
    case 19: return new THREE.Vector3(-30,0,-25);
    case 20: return new THREE.Vector3(0,35,40);
    case 1: return new THREE.Vector3(0,-35,0);
    case 2: case 3: case 4: return new THREE.Vector3(0,0,-35);
    case 13: return new THREE.Vector3(0,0,-75);
    case 15: return new THREE.Vector3(0,0,p.kvp===1?-58:95);
    case 5: return new THREE.Vector3(0,45,0);
    case 6: return new THREE.Vector3(0,45,-32);
    case 7: case 8: return new THREE.Vector3(0,0,40);
    case 14: return new THREE.Vector3(0,0,80);
    case 9: return new THREE.Vector3(sx*28,0,0);
    case 10: return new THREE.Vector3(sx*28,0,48);
    case 11: return new THREE.Vector3(0,0,90);
    case 12: return new THREE.Vector3(0,-30,0);
  }
  return new THREE.Vector3();
}
let openT = 0, openGoal = 0, expl = 0, selPos = 5, hoverPos = null;
function layout(){
  for (const m of meshes){
    const p = m.userData.p;
    const off = openOffset(p).multiplyScalar(openT).add(explodeOffset(p).multiplyScalar(expl));
    if (p.pos === 10){ const len = 68 - 11*openT; m.geometry.dispose(); m.geometry = springGeom(len);
      m.position.set(p.x + off.x, off.y, 35 + 11*openT + (off.z - 11*openT*0)); }
    else if (p.pos === 12){ ecc.position.set(off.x, -32 + off.y, 18.5 + off.z); ecc.rotation.x = Math.PI*openT; }
    else m.position.copy(m.userData.base).add(off);
  }
}
function paint(){
  for (const m of meshes){
    const pos = m.userData.p.pos, on = pos === selPos, hv = pos === hoverPos;
    m.material.emissive = new THREE.Color(on ? 0xd9731f : (hv ? 0x6688aa : 0x000000));
    m.material.emissiveIntensity = on ? 0.55 : (hv ? 0.35 : 0);
  }
}
// список позиций
const list = document.getElementById('list');
for (const k of Object.keys(DATA.pos).map(Number)){
  const it = DATA.pos[k];
  const b = document.createElement('button'); b.className = 'item'; b.id = 'pos-' + k; b.type = 'button';
  b.innerHTML = '<span class="num">' + String(k).padStart(2,'0') + '</span><span>' + it.name +
    '</span><span class="sw" style="background:' + it.color + '"></span>';
  b.addEventListener('click', () => select(k));
  list.appendChild(b);
}
function select(k){
  selPos = k; const it = DATA.pos[k];
  document.getElementById('s-name').textContent = String(k).padStart(2,'0') + ' · ' + it.name;
  document.getElementById('s-meta').textContent = 'кол-во ' + it.qty + ' · ' + it.make;
  document.getElementById('s-text').textContent = it.text;
  document.querySelectorAll('.item').forEach(e => e.classList.toggle('on', e.id === 'pos-' + k));
  paint();
}
// управление
const bC = document.getElementById('b-closed'), bO = document.getElementById('b-open');
function setOpen(v){ openGoal = v ? 1 : 0; bC.setAttribute('aria-pressed', String(!v)); bO.setAttribute('aria-pressed', String(v)); }
bC.addEventListener('click', () => setOpen(false)); bO.addEventListener('click', () => setOpen(true));
document.getElementById('explode').addEventListener('input', e => { expl = +e.target.value; layout(); });
document.getElementById('cut').addEventListener('change', e => { for (const m of meshes) m.material.clippingPlanes = e.target.checked ? [clip] : []; });
document.getElementById('kvp').addEventListener('change', e => { for (const m of meshes) if ([13,14,15].includes(m.userData.p.pos)) m.visible = e.target.checked; });
// наведение и выбор в 3D
const ray = new THREE.Raycaster(), mouse = new THREE.Vector2(), tip = document.getElementById('tip');
function pick(ev){
  const r = cv.getBoundingClientRect(); mouse.x = (ev.clientX - r.left)/r.width*2-1; mouse.y = -(ev.clientY - r.top)/r.height*2+1;
  ray.setFromCamera(mouse, camera);
  const hits = ray.intersectObjects(meshes.filter(m => m.visible), false);
  for (const h of hits){ if (!document.getElementById('cut').checked || h.point.x >= -0.01) return {pos: h.object.userData.p.pos, x: ev.clientX - r.left, y: ev.clientY - r.top}; }
  return null;
}
let down = null;
cv.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
cv.addEventListener('pointerup', e => { if (down && Math.hypot(e.clientX-down[0], e.clientY-down[1]) < 5){ const h = pick(e); if (h) select(h.pos); } down = null; });
cv.addEventListener('pointermove', e => {
  const h = pick(e); hoverPos = h ? h.pos : null; paint();
  if (h){ tip.hidden = false; tip.textContent = String(h.pos).padStart(2,'0') + ' · ' + DATA.pos[h.pos].name; tip.style.left = h.x + 'px'; tip.style.top = h.y + 'px'; }
  else tip.hidden = true;
});
cv.addEventListener('pointerleave', () => { tip.hidden = true; hoverPos = null; paint(); });
function resize(){ const w = cv.clientWidth, h = cv.clientHeight; renderer.setSize(w, h, false); camera.aspect = w/h; camera.updateProjectionMatrix(); }
window.addEventListener('resize', resize);
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
function tick(){
  if (Math.abs(openT - openGoal) > 1e-3){ openT = reduce ? openGoal : openT + (openGoal - openT)*0.12; layout(); }
  controls.update(); renderer.render(scene, camera); requestAnimationFrame(tick);
}
resize(); layout(); select(5); tick();
})();
</script>
"""
if V3:
    HTML = HTML.replace("Образец стоит в цельной вставке между двумя портами; прижим дают пружины, рукоятка только открывает.",
                        "Образец стоит в цельной вставке между двумя портами; прижим дают пружины, мотор только открывает. "
                        "Вставка заправляется в станции на основании, пока другая стоит на измерении.")
    HTML = HTML.replace("<li>Рукоятку эксцентрика вниз: порт 2 с КВП2 отходит на 11 мм.</li>",
                        "<li>Кнопка «Открыть» (или скрипт): мотор поворачивает кулачок, порт 2 с КВП2 отходит на 11 мм.</li>")
    HTML = HTML.replace("<li>Вставку сдвинуть со штифтов и поднять за ручку.</li>",
                        "<li>Вставку снять со штифтов за ручку и поставить в станцию заправки; оттуда взять запасную с новым образцом.</li>")
    HTML = HTML.replace("<li>Толкателем выдавить образец, новый вдвинуть до упорной плиты.</li>",
                        "<li>Поставить вставку на ложемент и надвинуть на штифты порта 1.</li>")
    HTML = HTML.replace("<li>Вставку на штифты, рукоятку вверх: пружины прижимают.</li>",
                        "<li>«Закрыть»: пружины прижимают, концевик подтверждает, скрипт снимает .s2p и считает ε′, tgδ.</li>")
    HTML = HTML.replace("С двумя вставками следующий образец готовится, пока идёт измерение.",
                        "В станции образец опускается в вертикальную вставку под своим весом и встаёт вровень с торцом.")
    HTML = HTML.replace("camera.position.set(-230, 150, -170);", "camera.position.set(-250, 170, -200);")
out = D / "Стенд_просмотр.html"
out.write_text(HTML.replace("__DATA__", data), encoding="utf-8")
print(out, round(out.stat().st_size / 1024), "КБ")
