"""Generate the wbmp probe schematic (KiCad 10) from a netlist description.

Every connection is made with a short wire stub and a net label on the pin,
so the sheet stays readable and the netlist is exact by construction.
"""
import math
import os
import sys
import uuid as _uuid

from sexp import dump, find, flat_symbol, pins, q, unq

OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else 'out'
PROJECT = 'wbmp-board'
ROOT_UUID = str(_uuid.uuid5(_uuid.NAMESPACE_URL, 'wbmp-board-root'))

def uid(*k):
    return str(_uuid.uuid5(_uuid.NAMESPACE_URL, 'wbmp-board/' + '/'.join(map(str, k))))

F_R = 'Resistor_SMD:R_0603_1608Metric'
F_R1206 = 'Resistor_SMD:R_1206_3216Metric'
F_C = 'Capacitor_SMD:C_0603_1608Metric'
F_C10 = 'Capacitor_SMD:C_0805_2012Metric'

# (ref, lib, symbol, value, footprint, x, y, {pin_number: net or None for no-connect}, description)
parts = []

def part(ref, lib, sym, value, fp, x, y, nets, rot=0):
    parts.append(dict(ref=ref, lib=lib, sym=sym, value=value, fp=fp, x=x, y=y, nets=nets, rot=rot))

def R(ref, value, a, b, x, y, fp=F_R):
    part(ref, 'Device', 'R_Small', value, fp, x, y, {'1': a, '2': b})

def C(ref, value, a, b, x, y, fp=F_C):
    part(ref, 'Device', 'C_Small', value, fp, x, y, {'1': a, '2': b})

G = 'GND'
P3 = '+3V3'

# ---------------- USB-C input, ESD, 3.3 V regulator ----------------
part('J1', 'Connector', 'USB_C_Receptacle_USB2.0_16P', 'USB-C', 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12',
     38.1, 63.5, {'A1': G, 'B1': G, 'A12': G, 'B12': G, 'SH': G,
                  'A4': 'VBUS', 'A9': 'VBUS', 'B4': 'VBUS', 'B9': 'VBUS',
                  'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_DP', 'B6': 'USB_DP', 'A7': 'USB_DM', 'B7': 'USB_DM',
                  'A8': None, 'B8': None})
R('R1', '5.1k', 'CC1', G, 63.5, 50.8)
R('R2', '5.1k', 'CC2', G, 71.12, 50.8)
part('U2', 'Power_Protection', 'USBLC6-2SC6', 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6',
     83.82, 96.52, {'1': 'USB_DM', '6': 'USB_DM', '3': 'USB_DP', '4': 'USB_DP', '5': 'VBUS', '2': G})
part('U3', 'Regulator_Linear', 'AP2112K-3.3', 'AP2112K-3.3', 'Package_TO_SOT_SMD:SOT-23-5',
     101.6, 50.8, {'1': 'VBUS', '3': 'VBUS', '2': G, '5': '3V3_USB', '4': None})
C('C1', '1u', 'VBUS', G, 88.9, 50.8)
C('C2', '1u', '3V3_USB', G, 119.38, 50.8)
R('R3', '100k', '3V3_USB', G, 127.0, 50.8)

# ---------------- Power ORing: USB has priority over the target's 3.3 V ----------------
part('U4', 'Power_Management', 'LM66100DCK', 'LM66100DCK', 'Package_TO_SOT_SMD:SOT-363_SC-70-6',
     149.86, 50.8, {'1': '3V3_USB', '6': P3, '2': G, '3': G, '5': None, '4': None})
part('U5', 'Power_Management', 'LM66100DCK', 'LM66100DCK', 'Package_TO_SOT_SMD:SOT-363_SC-70-6',
     149.86, 76.2, {'1': 'VTREF', '6': P3, '2': G, '3': '3V3_USB', '5': None, '4': None})
C('C3', '10u', P3, G, 172.72, 50.8, F_C10)
C('C4', '100n', P3, G, 180.34, 50.8)

# ---------------- ESP32-S3-WROOM-1-N8 ----------------
esp = {'1': G, '40': G, '41': G, '2': P3, '3': 'EN',
       '13': 'USB_DM', '14': 'USB_DP', '27': 'BOOT',
       '39': 'SWCLK_M', '38': 'SWDIO_M', '6': 'NRST_M', '7': 'BOOT0_M',
       '9': 'SWO_M', '10': 'TXD_M', '11': 'RXD_M', '23': 'VTREF_S',
       '8': 'PWR_EN', '17': 'PWR_FLG', '4': 'SDA', '5': 'SCL', '31': 'LED_DIN'}
for n in ['12', '15', '16', '18', '19', '20', '21', '22', '24', '25', '26', '28', '29', '30',
          '32', '33', '34', '35', '36', '37']:
    esp[n] = None
part('U1', 'RF_Module', 'ESP32-S3-WROOM-1', 'ESP32-S3-WROOM-1-N8', 'RF_Module:ESP32-S3-WROOM-1',
     144.78, 139.7, esp)
R('R4', '10k', P3, 'EN', 93.98, 127.0)
C('C5', '1u', 'EN', G, 101.6, 127.0)
part('SW1', 'Switch', 'SW_Push', 'RESET', 'Button_Switch_SMD:SW_SPST_PTS810', 99.06, 137.16, {'1': 'EN', '2': G})
part('SW2', 'Switch', 'SW_Push', 'BOOT', 'Button_Switch_SMD:SW_SPST_PTS810', 99.06, 152.4, {'1': 'BOOT', '2': G})
R('R5', '10k', P3, 'BOOT', 93.98, 162.56)

# Status LED
part('D1', 'LED', 'WS2812B-2020', 'WS2812B-2020', 'LED_SMD:LED_WS2812B-2020_PLCC4_2.0x2.0mm',
     99.06, 190.5, {'4': P3, '2': G, '3': 'LED_DIN', '1': None})
C('C6', '100n', P3, G, 114.3, 190.5)

# ---------------- Target power: switch, shunt, INA219 ----------------
part('U6', 'Power_Management', 'AP2171W', 'AP2171W', 'Package_TO_SOT_SMD:SOT-23-5',
     228.6, 50.8, {'5': P3, '2': G, '4': 'PWR_EN', '1': 'TPWR_SW', '3': 'PWR_FLG'})
R('R6', '100k', 'PWR_EN', G, 208.28, 68.58)
R('R7', '10k', P3, 'PWR_FLG', 215.9, 68.58)
C('C7', '1u', P3, G, 208.28, 40.64)
C('C8', '1u', 'TPWR_SW', G, 251.46, 40.64)
R('R8', '0.1', 'TPWR_SW', 'TPWR', 259.08, 50.8, F_R1206)
part('U7', 'Sensor_Energy', 'INA219AxDCN', 'INA219AIDCN', 'Package_TO_SOT_SMD:SOT-23-8',
     251.46, 99.06, {'1': 'TPWR_SW', '2': 'TPWR', '3': G, '4': P3, '5': 'SCL', '6': 'SDA', '7': G, '8': G})
C('C9', '100n', P3, G, 274.32, 99.06)
R('R9', '4.7k', P3, 'SDA', 220.98, 81.28)
R('R10', '4.7k', P3, 'SCL', 228.6, 81.28)

# ---------------- Target connector with series resistors ----------------
part('J2', 'Connector_Generic', 'Conn_01x10', 'TARGET', 'Connector_PinHeader_2.54mm:PinHeader_1x10_P2.54mm_Vertical',
     271.78, 152.4, {'1': G, '2': 'VTREF', '3': 'TPWR', '4': 'SWCLK', '5': 'SWDIO', '6': 'NRST',
                     '7': 'SWO', '8': 'TXD', '9': 'RXD', '10': 'BOOT0'})
series = [('R11', 'SWCLK_M', 'SWCLK'), ('R12', 'SWDIO_M', 'SWDIO'), ('R13', 'NRST_M', 'NRST'),
          ('R14', 'SWO_M', 'SWO'), ('R15', 'TXD_M', 'TXD'), ('R16', 'RXD_M', 'RXD'), ('R17', 'BOOT0_M', 'BOOT0')]
for i, (ref, a, b) in enumerate(series):
    R(ref, '33', a, b, 205.74 + 7.62 * i, 132.08)
R('R18', '1k', 'VTREF', 'VTREF_S', 205.74, 152.4)

# Power flags (power inputs without an on-sheet driver)
for i, net in enumerate(['VBUS', G, 'VTREF']):
    part('#FLG0%d' % (i + 1), 'power', 'PWR_FLAG', 'PWR_FLAG', '', 38.1 + 10.16 * i, 104.14, {'1': net})

# ======================================================================

def rot(x, y, deg):
    r = math.radians(deg)
    return (x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r))

items = []      # top-level schematic items
used = {}       # lib_id -> flattened symbol

def fmt(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

def prop(name, value, x, y, hide=False, ang=0):
    p = ['property', q(name), q(value), ['at', fmt(x), fmt(y), str(ang)]]
    if hide:
        p.append(['hide', 'yes'])
    p.append(['effects', ['font', ['size', '1.27', '1.27']]])
    return p

missing = []
for p in parts:
    lib_id = p['lib'] + ':' + p['sym']
    if lib_id not in used:
        used[lib_id] = flat_symbol(p['lib'], p['sym'])
    sym_pins = pins(p['lib'], p['sym'])
    known = {sp['num'] for sp in sym_pins}
    for n in p['nets']:
        if n not in known:
            missing.append((p['ref'], n))
    X, Y = p['x'], p['y']
    ys = [sp['y'] for sp in sym_pins] or [0]
    top, bot = Y - max(ys) - 2.54, Y - min(ys) + 2.54
    is_power = p['ref'].startswith('#')
    s = ['symbol', ['lib_id', q(lib_id)], ['at', fmt(X), fmt(Y), str(p['rot'])], ['unit', '1'],
         ['exclude_from_sim', 'no'], ['in_bom', 'no' if is_power else 'yes'], ['on_board', 'no' if is_power else 'yes'],
         ['dnp', 'no'], ['uuid', q(uid('sym', p['ref']))],
         prop('Reference', p['ref'], X + 2.54, top, hide=is_power),
         prop('Value', p['value'], X + 2.54, bot),
         prop('Footprint', p['fp'], X, Y, hide=True),
         prop('Datasheet', '', X, Y, hide=True)]
    for sp in sym_pins:
        s.append(['pin', q(sp['num']), ['uuid', q(uid('pin', p['ref'], sp['num']))]])
    s.append(['instances', ['project', q(PROJECT), ['path', q('/' + ROOT_UUID),
                                                     ['reference', q(p['ref'])], ['unit', '1']]]])
    items.append(s)
    # Connections: stub + label (or no-connect flag) on every pin we listed.
    for sp in sym_pins:
        if sp['num'] not in p['nets']:
            if sp['type'] not in ('no_connect',) and not is_power:
                missing.append((p['ref'], 'unlisted pin ' + sp['num'] + ' ' + sp['name']))
            continue
        net = p['nets'][sp['num']]
        px, py = rot(sp['x'], sp['y'], p['rot'])
        ax, ay = X + px, Y - py
        out = (sp['a'] + p['rot'] + 180) % 360
        if net is None:
            items.append(['no_connect', ['at', fmt(ax), fmt(ay)], ['uuid', q(uid('nc', p['ref'], sp['num']))]])
            continue
        dx, dy = round(math.cos(math.radians(out))), -round(math.sin(math.radians(out)))
        L = 2.54
        bx, by = ax + dx * L, ay + dy * L
        items.append(['wire', ['pts', ['xy', fmt(ax), fmt(ay)], ['xy', fmt(bx), fmt(by)]],
                      ['stroke', ['width', '0'], ['type', 'solid']], ['uuid', q(uid('w', p['ref'], sp['num']))]])
        just = 'right bottom' if out in (180, 270) else 'left bottom'
        items.append(['label', q(net), ['at', fmt(bx), fmt(by), str(out)],
                      ['effects', ['font', ['size', '1.27', '1.27']], ['justify'] + just.split()],
                      ['uuid', q(uid('l', p['ref'], sp['num']))]])

if missing:
    print('PROBLEMS:', missing)
    sys.exit(1)

title = ['title_block', ['title', q('wbmp — wireless SWD probe (ESP32-S3)')], ['date', q('2026-10-01')],
         ['rev', q('A')], ['comment', '1', q('Native USB for flashing/console; SWD on IO1/IO2; see HARDWARE.md')]]
sch = ['kicad_sch', ['version', '20260101'], ['generator', q('eeschema')], ['generator_version', q('10.0')],
       ['uuid', q(ROOT_UUID)], ['paper', q('A3')], title,
       ['lib_symbols'] + list(used.values())] + items + [
    ['sheet_instances', ['path', q('/'), ['page', q('1')]]], ['embedded_fonts', 'no']]

os.makedirs(OUT_DIR, exist_ok=True)
with open(os.path.join(OUT_DIR, PROJECT + '.kicad_sch'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(dump(sch) + '\n')
pro = os.path.join(OUT_DIR, PROJECT + '.kicad_pro')
if not os.path.exists(pro):
    with open(pro, 'w', encoding='utf-8') as f:
        f.write('{\n  "meta": {"filename": "%s.kicad_pro", "version": 3},\n  "sheets": [["%s", "Root"]]\n}\n' % (PROJECT, ROOT_UUID))
print('ok:', len(parts), 'parts,', len(used), 'library symbols')
