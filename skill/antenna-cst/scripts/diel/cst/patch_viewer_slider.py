# -*- coding: utf-8 -*-
"""make_viewer52.py: бегунок хода порта 2 (кинематика кулачка), кнопки - кулачок, затем подъём пластины."""
from pathlib import Path

p = Path(r"C:\WORK\diel\cst\make_viewer52.py")
s = p.read_text(encoding="utf-8")
lines = [l for l in s.splitlines() if not l.startswith("STP = Path(")]
s = "\n".join(lines) + "\n"

JS = r'''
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
'''
o = 'out = D / "Стенд_просмотр.html"'
assert o in s
s = s.replace(o, JS + o)
s = s.replace('print("ok", round(out.stat().st_size / 1024), "KB", "rotation.x = -Math.PI" in H, "p.cam){ ecc" in H)',
              'print("ok", round(out.stat().st_size / 1024), "KB", "rotation.x = -th" in H, "syncStroke(); }" in H, '
              '"disp = Math.max" in H, "const len = 68 - disp" in H)')
p.write_text(s, encoding="utf-8")
print("patched")
