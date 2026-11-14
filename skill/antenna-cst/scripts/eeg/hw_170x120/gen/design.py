# -*- coding: utf-8 -*-
"""ЭЭГ/ЭМГ плата на 4 × ADS1299: описание схемы (единственный источник правды для схемы, BOM и проверок).

Каждая деталь: лист, позиционное обозначение, символ библиотеки KiCad, номинал, посадка, координаты на листе,
словарь {номер вывода: цепь или None (не подключён)}, признак DNP, MPN и примечание для BOM.
Решения и расчёты — docs/decisions.md и docs/schematic_notes.md.
"""

SHEETS = [
    # (ключ, имя листа, файл)
    ('power', 'Питание', 'power.kicad_sch'),
    ('mcu', 'ESP32-S3, IMU, триггер, индикация', 'mcu.kicad_sch'),
    ('adc1', 'ADS1299 N1 (ведущий), bias, опора', 'adc1.kicad_sch'),
    ('adc2', 'ADS1299 N2', 'adc2.kicad_sch'),
    ('adc3', 'ADS1299 N3 (этап 2, DNP)', 'adc3.kicad_sch'),
    ('adc4', 'ADS1299 N4 (этап 2, DNP)', 'adc4.kicad_sch'),
]

F_R = 'Resistor_SMD:R_0603_1608Metric'
F_C = 'Capacitor_SMD:C_0603_1608Metric'
F_C0805 = 'Capacitor_SMD:C_0805_2012Metric'
F_C1206 = 'Capacitor_SMD:C_1206_3216Metric'
F_R0805 = 'Resistor_SMD:R_0805_2012Metric'
F_TP = 'TestPoint:TestPoint_Pad_D1.0mm'

G = 'GND'

parts = []
texts = []          # (лист, x, y, текст, размер)


def part(sheet, ref, lib, sym, value, fp, x, y, nets, rot=0, dnp=False, mpn='', note='', bom=True, opt=False):
    # opt=True — перемычка выбора варианта: не ставится ни на каком этапе
    parts.append(dict(sheet=sheet, ref=ref, lib=lib, sym=sym, value=value, fp=fp, x=x, y=y, nets=nets,
                      rot=rot, dnp=dnp or opt, mpn=mpn, note=note, bom=bom, opt=opt))


def R(sheet, ref, value, a, b, x, y, dnp=False, mpn='', note='', fp=F_R, rot=0, opt=False):
    part(sheet, ref, 'Device', 'R_Small', value, fp, x, y, {'1': a, '2': b}, rot=rot, dnp=dnp, mpn=mpn, note=note, opt=opt)


def C(sheet, ref, value, a, b, x, y, dnp=False, mpn='', note='', fp=F_C, rot=0):
    part(sheet, ref, 'Device', 'C_Small', value, fp, x, y, {'1': a, '2': b}, rot=rot, dnp=dnp, mpn=mpn, note=note)


def TP(sheet, ref, net, x, y):
    part(sheet, ref, 'Connector', 'TestPoint', net, F_TP, x, y, {'1': net}, bom=False)


def text(sheet, x, y, s, size=1.8):
    texts.append((sheet, x, y, s, size))


class Grid:
    """Раскладка мелких деталей по сетке на листе."""
    def __init__(self, x0, y0, dx, dy, ncol):
        self.x0, self.y0, self.dx, self.dy, self.ncol, self.i = x0, y0, dx, dy, ncol, 0

    def __call__(self):
        x = self.x0 + (self.i % self.ncol) * self.dx
        y = self.y0 + (self.i // self.ncol) * self.dy
        self.i += 1
        return x, y

    def newline(self):
        if self.i % self.ncol:
            self.i += self.ncol - self.i % self.ncol


# Типовые MPN (сверка наличия — в BOM)
MPN = {
    '100n': 'CL10B104KB8NNNC (X7R 50 В)',
    '1u': 'CL10B105KO8NNNC (X7R 16 В)',
    '4.7u': 'CL21A475KAQNNNE (X5R 25 В, 0805)',
    '10u': 'CL21A106KAYNNNE (X5R 25 В, 0805)',
    '22u': 'CL31A226KAHNNNE (X5R 25 В, 1206)',
    '100u': 'CL31A107MQHNNNE (X5R 6,3 В, 1206)',
    '1n': 'CL10C102FB8NNNC (C0G 1 %, 50 В)',
    '10n': 'CL10C103JB8NNNC (C0G 50 В)',
    '47p': 'CL10C470JB8NNNC (C0G 50 В)',
    '1.5n': 'CL10C152JB8NNNC (C0G 50 В)',
    '330p': 'CL10C331JB8NNNC (C0G 50 В)',
    '4.99k': 'RC0603FR-074K99L (1 %)',
}

# =====================================================================================================
# Питание: 5 В с отладки -> 6,4 В (TPS61040) -> LC -> LT3042 -> AVDD 5,0 В; 5 В -> TPS7A20 -> DVDD 3,3 В
# =====================================================================================================
S = 'power'
text(S, 20, 20, 'Питание. Вход 5 В — вывод 5Vin отладочной платы ESP32-S3 (при питании отладки от USB на нём 5 В — проверено); резервный ввод J8.', 2.2)
text(S, 20, 26, 'AVDD 5,0 В: повышающий TPS61040 (PFM, пачки ~40–70 кГц при 20–35 мА) -> LC-фильтр -> LT3042 (PSRR 76 дБ на 1 МГц).', 1.8)
text(S, 20, 31, 'DVDD 3,3 В — отдельный малошумящий TPS7A20 от входа 5 В. AVSS = DGND = GND (однополярное питание, земля общая).', 1.8)

part(S, 'FB1', 'Device', 'FerriteBead_Small', '220R@100MHz 2A', 'Inductor_SMD:L_0805_2012Metric', 40, 70,
     {'1': '+5V_DK', '2': '+5V'}, rot=90, mpn='BLM21PG221SN1D', note='входной фильтр')
C(S, 'C501', '22u', '+5V', G, 55, 75, mpn=MPN['22u'], fp=F_C1206)
part(S, 'J8', 'Connector_Generic', 'Conn_01x02', '5V резерв', 'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',
     25, 110, {'1': '+5V_DK', '2': G}, mpn='штыри 1×2 (2,54)', note='резервный ввод 5 В в обход отладки')
# входной LC перед преобразователем: 10 мкГн + 1 Ом (демпфирование) + 22 мкФ, f0 ≈ 11 кГц
part(S, 'L3', 'Device', 'L_Small', '10uH', 'Inductor_SMD:L_1210_3225Metric', 50, 45,
     {'1': '+5V', '2': '+5V_L'}, rot=90, mpn='LQH32CN100K53L (300 мА, 0,3 Ом)', note='входной фильтр преобразователя')
R(S, 'R506', '1R', '+5V_L', '+5V_BST', 68, 45, rot=90, mpn='RC0805FR-071RL', fp='Resistor_SMD:R_0805_2012Metric',
  note='демпфирование входного LC')
C(S, 'C502', '100n', '+5V', G, 65, 75, mpn=MPN['100n'])
# повышающий преобразователь
part(S, 'L1', 'Device', 'L_Small', '10uH', 'Inductor_SMD:L_Taiyo-Yuden_NR-30xx', 95, 60,
     {'1': '+5V_BST', '2': 'SW_BST'}, rot=90, mpn='VLS3015ET-100M (экранир., Isat 0,7 А)')
part(S, 'U5', 'Regulator_Switching', 'TPS61040DBV', 'TPS61040DBVR', 'Package_TO_SOT_SMD:SOT-23-5', 110, 85,
     {'5': '+5V_BST', '4': '+5V_BST', '2': G, '1': 'SW_BST', '3': 'FB_BST'}, mpn='TPS61040DBVR')
C(S, 'C503', '22u', '+5V_BST', G, 80, 75, mpn=MPN['22u'], fp=F_C1206, note='местный запас на импульсы 0,4 А')
part(S, 'D1', 'Device', 'D_Schottky_Small', 'B5819W', 'Diode_SMD:D_SOD-123', 130, 60,
     {'2': 'SW_BST', '1': '+6V4'}, rot=180, mpn='B5819W-TP')
R(S, 'R501', '100k', '+6V4', 'FB_BST', 145, 85, mpn='RC0603FR-07100KL', note='Vout = 1,233·(1+100k/24k) = 6,37 В')
R(S, 'R502', '24k', 'FB_BST', G, 145, 110, mpn='RC0603FR-0724KL')
C(S, 'C504', '470p', '+6V4', 'FB_BST', 155, 85, mpn='CL10C471JB8NNNC (C0G 50 В)', note='Cff = 1/(2π·fs/20·R1), fs ≈ 40–70 кГц')
C(S, 'C505', '10u', '+6V4', G, 168, 75, mpn=MPN['10u'], fp=F_C0805)
C(S, 'C506', '10u', '+6V4', G, 178, 75, mpn=MPN['10u'], fp=F_C0805)
# LC-фильтр после преобразователя (R503 демпфирует резонанс 16 кГц)
part(S, 'L2', 'Device', 'L_Small', '10uH', 'Inductor_SMD:L_1210_3225Metric', 195, 60,
     {'1': '+6V4', '2': '+6V4_L'}, rot=90, mpn='LQH32CN100K53L (300 мА, 0,3 Ом)')
R(S, 'R503', '1R', '+6V4_L', '+6V4F', 228, 60, rot=90, mpn='RC0603FR-071RL', note='демпфирование LC')
C(S, 'C507', '10u', '+6V4F', G, 245, 75, mpn=MPN['10u'], fp=F_C0805)
# малошумящий LDO AVDD
part(S, 'U6', 'Regulator_Linear', 'LT3042xMSE', 'LT3042EMSE', 'Package_SO:MSOP-10-1EP_3x3mm_P0.5mm_EP1.68x1.88mm',
     280, 90, {'1': '+6V4F', '2': '+6V4F', '3': '+6V4F', '4': None, '5': G, '6': '+6V4F', '7': 'SET_A',
               '8': G, '9': 'AVDD', '10': 'AVDD', '11': G},
     mpn='LT3042EMSE#PBF', note='EN/UV, PGFB -> IN (PG и быстрый старт не нужны), ILIM -> GND (внутр. ~200 мА)')
R(S, 'R504', '49.9k 0.1%', 'SET_A', G, 262, 120, mpn='RT0603BRD0749K9L', note='AVDD = 100 мкА · 49,9 кОм = 4,99 В')
C(S, 'C508', '4.7u', 'SET_A', G, 274, 120, mpn=MPN['4.7u'], fp=F_C0805, note='шум и PSRR на НЧ; старт ~1 с')
C(S, 'C509', '22u', 'AVDD', G, 310, 75, mpn=MPN['22u'], fp=F_C1206, note='≥4,7 мкФ эффективных при 5 В, ESR < 50 мОм')
C(S, 'C510', '100n', 'AVDD', G, 322, 75, mpn=MPN['100n'])
# DVDD
part(S, 'U7', 'Regulator_Linear', 'TPS7A20xxxDBV', 'TPS7A2033PDBVR', 'Package_TO_SOT_SMD:SOT-23-5', 110, 165,
     {'1': '+5V', '3': '+5V', '2': G, '4': None, '5': 'DVDD'}, mpn='TPS7A2033PDBVR')
C(S, 'C511', '1u', '+5V', G, 85, 170, mpn=MPN['1u'])
C(S, 'C512', '1u', 'DVDD', G, 135, 170, mpn=MPN['1u'])
C(S, 'C513', '10u', 'DVDD', G, 145, 170, mpn=MPN['10u'], fp=F_C0805)
# индикатор питания
R(S, 'R505', '2.2k', '+5V', 'LED_PWR', 180, 160, mpn='RC0603FR-072K2L')
part(S, 'D2', 'Device', 'LED_Small', 'зелёный', 'LED_SMD:LED_0603_1608Metric', 180, 180,
     {'2': 'LED_PWR', '1': G}, rot=270, mpn='KT-0603G', note='питание')
for i, net in enumerate(['+5V', '+6V4', '+6V4F', 'AVDD', 'DVDD', G, G]):
    TP(S, 'TP%d' % (501 + i), net, 220 + 12 * i, 160)
for i, net in enumerate([G, '+5V_DK', '+5V', '+5V_BST', '+6V4', '+6V4_L', '+6V4F', '+3V3']):
    part(S, '#FLG%d' % (501 + i), 'power', 'PWR_FLAG', 'PWR_FLAG', '', 40 + 12 * i, 225, {'1': net}, bom=False)

# =====================================================================================================
# ESP32-S3 (отладочная плата в гнёздах), IMU, оптоврод триггера, индикация, подтяжки шины ADS
# =====================================================================================================
S = 'mcu'
text(S, 20, 20, 'Отладочная плата ESP32-S3 (клон DevKitC-1 N16R8) в двух гнёздах 1×22, ряды через 25,4 мм. Вид сверху, антенна вверх.', 2.0)
text(S, 20, 26, 'Не занимать: IO35–37 (PSRAM), IO19/20 (USB), IO0/3/45/46 (стяжки). Последовательные 47 Ом — у гнёзд (крутизна фронтов).', 1.8)
text(S, 20, 31, 'Подтяжки шины — на стороне ADS: CS к DVDD (не выбран), START/RESET/PWDN/SCLK/DIN к земле (входы низкие до старта), DOUT к земле (пустое место читается как 0x00).', 1.8)
left = {1: '+3V3', 2: '+3V3', 3: None, 4: 'PWDN_N', 5: 'RESET_N', 6: 'START_E', 7: 'DRDY_N', 8: 'CLK_EN', 9: None,
        10: None, 11: None, 12: 'CS4_E', 13: None, 14: None, 15: 'CS2_E', 16: 'CS1_E', 17: 'MOSI_E', 18: 'SCLK_E',
        19: 'MISO_E', 20: 'CS3_E', 21: '+5V_DK', 22: G}
right = {1: G, 2: None, 3: None, 4: 'IMU_SDA', 5: 'IMU_SCL', 6: 'IMU_INT', 7: 'TRIG', 8: 'LED_LINK', 9: 'LED_REC',
         10: None, 11: None, 12: None, 13: None, 14: None, 15: None, 16: None, 17: None, 18: None, 19: None, 20: None,
         21: G, 22: G}
part(S, 'J5', 'Connector_Generic', 'Conn_01x22', 'ESP32-S3 левый ряд', 'Connector_PinSocket_2.54mm:PinSocket_1x22_P2.54mm_Vertical',
     70, 110, {str(k): v for k, v in left.items()}, mpn='гнездо PBS-22 (2,54)', note='3V3,3V3,RST,4,5,6,7,15,16,17,18,8,3,46,9,10,11,12,13,14,5Vin,GND')
part(S, 'J6', 'Connector_Generic', 'Conn_01x22', 'ESP32-S3 правый ряд', 'Connector_PinSocket_2.54mm:PinSocket_1x22_P2.54mm_Vertical',
     140, 110, {str(k): v for k, v in right.items()}, rot=0, mpn='гнездо PBS-22 (2,54)', note='GND,TX,RX,1,2,42,41,40,39,38,37,36,35,0,45,48,47,21,20,19,GND,GND')
LNAMES = ['3V3', '3V3', 'RST', 'IO4', 'IO5', 'IO6', 'IO7', 'IO15', 'IO16', 'IO17', 'IO18', 'IO8', 'IO3', 'IO46', 'IO9',
          'IO10', 'IO11', 'IO12', 'IO13', 'IO14', '5Vin', 'GND']
RNAMES = ['GND', 'TX', 'RX', 'IO1', 'IO2', 'IO42', 'IO41', 'IO40', 'IO39', 'IO38', 'IO37', 'IO36', 'IO35', 'IO0', 'IO45',
          'IO48', 'IO47', 'IO21', 'IO20', 'IO19', 'GND', 'GND']
for i in range(22):
    text(S, 72.5, 110 - 26.67 + 2.54 * i + 0.6, LNAMES[i], 1.2)
    text(S, 142.5, 110 - 26.67 + 2.54 * i + 0.6, RNAMES[i], 1.2)
C(S, 'C601', '100u', '+3V3', G, 40, 165, mpn=MPN['100u'], fp=F_C1206, note='запас для AMS1117 отладки при старте Wi-Fi')
C(S, 'C602', '100n', '+3V3', G, 50, 165, mpn=MPN['100n'])
C(S, 'C603', '22u', '+5V_DK', G, 60, 165, mpn=MPN['22u'], fp=F_C1206)
g = Grid(180, 60, 9, 34, 10)
for ref, a, b in [('R601', 'SCLK_E', 'SCLK'), ('R602', 'MOSI_E', 'MOSI'), ('R603', 'MISO_E', 'MISO'),
                  ('R604', 'CS1_E', 'CS1_N'), ('R605', 'CS2_E', 'CS2_N'), ('R606', 'CS3_E', 'CS3_N'),
                  ('R607', 'CS4_E', 'CS4_N'), ('R608', 'START_E', 'START')]:
    R(S, ref, '47R', a, b, *g(), mpn='RC0603FR-0747RL')
g.newline()
n = 609
for net in ['CS1_N', 'CS2_N', 'CS3_N', 'CS4_N']:
    R(S, 'R%d' % n, '10k', 'DVDD', net, *g(), mpn='RC0603FR-0710KL'); n += 1
for net in ['START', 'RESET_N', 'PWDN_N', 'SCLK', 'MOSI', 'MISO']:
    R(S, 'R%d' % n, '100k', net, G, *g(), mpn='RC0603FR-07100KL'); n += 1
R(S, 'R625', '10k', 'CLK_EN', G, *g(), mpn='RC0603FR-0710KL', note='генератор выключен, пока прошивка не включит (после AVDD)')
g.newline()
# IMU
part(S, 'U8', 'Sensor_Motion', 'LSM6DS3', 'LSM6DSOTR', 'Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y', 300, 200,
     {'1': G, '2': G, '3': G, '4': 'IMU_INT', '5': '+3V3', '6': G, '7': G, '8': '+3V3', '9': None, '10': None,
      '11': None, '12': '+3V3', '13': 'IMU_SCL', '14': 'IMU_SDA'}, mpn='LSM6DSOTR', note='символ LSM6DS3 (цоколёвка LGA-14 совпадает); I2C 0x6A (SA0=0), CS=1 -> I2C; выв. 10/11 (OCS_Aux, SDO_Aux) свободны')
C(S, 'C604', '100n', '+3V3', G, 340, 190, mpn=MPN['100n'])
C(S, 'C605', '100n', '+3V3', G, 350, 190, mpn=MPN['100n'])
C(S, 'C606', '10u', '+3V3', G, 360, 190, mpn=MPN['10u'], fp=F_C0805)
R(S, 'R619', '4.7k', '+3V3', 'IMU_SDA', 340, 225, mpn='RC0603FR-074K7L')
R(S, 'R620', '4.7k', '+3V3', 'IMU_SCL', 350, 225, mpn='RC0603FR-074K7L')
# триггер: оптрон, вход изолирован от платы
part(S, 'J7', 'Connector_Generic', 'Conn_01x02', 'ТРИГГЕР', 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal',
     190, 200, {'1': 'TRIG_IN', '2': 'TRIG_RET'}, rot=180, mpn='клеммник 5,08 мм, 2 конт.', note='1 = +, 2 = −; ТТЛ 3,3–12 В')
R(S, 'R621', '1.5k', 'TRIG_IN', 'TRIG_A', 210, 185, rot=90, mpn='RC0805FR-071K5L', fp='Resistor_SMD:R_0805_2012Metric',
  note='3,3 В -> 1,4 мА, 5 В -> 2,5 мА, 12 В -> 7 мА (78 мВт)')
part(S, 'D3', 'Device', 'D_Small', '1N4148W', 'Diode_SMD:D_SOD-123', 222, 205, {'1': 'TRIG_A', '2': 'TRIG_RET'},
     rot=90, mpn='1N4148W', note='защита светодиода оптрона от обратной полярности')
part(S, 'U9', 'Isolator', 'EL817', 'LTV-817S', 'Package_DIP:SMDIP-4_W9.53mm', 245, 200,
     {'1': 'TRIG_A', '2': 'TRIG_RET', '3': G, '4': 'TRIG'}, mpn='LTV-817S-TA1-B (аналог EL817S1)')
R(S, 'R622', '4.7k', '+3V3', 'TRIG', 265, 185, mpn='RC0603FR-074K7L')
# индикация
R(S, 'R623', '1k', 'LED_LINK', 'LED_LINK_A', 300, 100, mpn='RC0603FR-071KL')
part(S, 'D4', 'Device', 'LED_Small', 'жёлтый', 'LED_SMD:LED_0603_1608Metric', 300, 125, {'2': 'LED_LINK_A', '1': G},
     rot=270, mpn='KT-0603Y', note='связь (IO40)')
R(S, 'R624', '1k', 'LED_REC', 'LED_REC_A', 315, 100, mpn='RC0603FR-071KL')
part(S, 'D5', 'Device', 'LED_Small', 'красный', 'LED_SMD:LED_0603_1608Metric', 315, 125, {'2': 'LED_REC_A', '1': G},
     rot=270, mpn='KT-0603R', note='запись (IO39)')
for i in range(4):
    part(S, 'H%d' % (i + 1), 'Mechanical', 'MountingHole', 'M3', 'MountingHole:MountingHole_3.2mm_M3',
         340 + 10 * i, 100, {}, bom=False)
for i, net in enumerate(['+3V3', '+5V_DK', 'SCLK', 'MOSI', 'MISO', 'START', 'ADS_CLK', 'DRDY_N', 'TRIG', 'CLK_EN', G]):
    TP(S, 'TP%d' % (601 + i), net, 180 + 11 * i, 150)


# =====================================================================================================
# ADS1299 ×4: входные фильтры, развязка, разъём электродов. Лист k.
# =====================================================================================================
def adc_sheet(k):
    S = 'adc%d' % k
    dnp = k >= 3
    p = 'A%d_' % k
    master = k == 1
    text(S, 20, 18, 'ADS1299 N%d%s. Разъём IDC 2×10: нечётные 1..15 = IN1P..IN8P, чётные 2..16 = IN1N..IN8N, 17 = REF (SRB1), 18 = BIAS, 19–20 = экран (не земля пациента).'
         % (k, ' — формирует bias, DRDY берётся с него' if master else (' — этап 2, вся страница DNP' if dnp else '')), 2.0)
    text(S, 20, 24, 'Входной фильтр: 4,99 кОм + 1 нФ C0G 1 % на землю на каждом IN+, IN− и на опоре (топология ADS1299EEG-FE; 1 нФ вместо 4,7 нФ — запас устойчивости петли bias при 32–64 входах).', 1.7)
    text(S, 20, 29, 'ЭЭГ (MISC1.SRB1=1): INxN отключены от PGA (рис. 18), канал = IN+ против SRB1, у IN+ и опоры одинаковые RC. ЭМГ: пары IN+/IN−. Такт — общий генератор 2,048 МГц, CLKSEL=0 у всех.', 1.7)
    # разъём электродов
    jn = {}
    for ch in range(1, 9):
        jn[str(2 * ch - 1)] = p + 'J%dP' % ch
        jn[str(2 * ch)] = p + 'J%dN' % ch
    jn['17'] = p + 'REF_J'
    jn['18'] = p + 'BIAS_J'
    jn['19'] = G
    jn['20'] = G
    part(S, 'J%d' % k, 'Connector_Generic', 'Conn_02x10_Odd_Even', 'ЭЛЕКТРОДЫ %d–%d' % (8 * k - 7, 8 * k),
         'Connector_IDC:IDC-Header_2x10_P2.54mm_Vertical', 45, 110, jn, dnp=dnp, mpn='вилка IDC 2×10 с ключом (BH-20 / DS1013-20S)')
    # защита от ESD у разъёма: 18 линий (16 входов, REF, BIAS) -> 5 сборок по 4 линии
    lines = [jn[str(i)] for i in range(1, 19)]
    for a in range(5):
        ch4 = lines[4 * a:4 * a + 4] + [G] * 4          # у пятой сборки свободные каналы 3–4 — на землю
        part(S, 'D%d' % (k * 100 + a + 1), 'Power_Protection', 'TPD4E05U06DQA', 'TPD4E05U06', 'Package_SON:USON-10_2.5x1.0mm_P0.5mm',
             30 + 50 * a, 205, {'1': ch4[0], '2': ch4[1], '4': ch4[2], '5': ch4[3], '3': G, '8': G,
                                '10': ch4[0], '9': ch4[1], '7': ch4[2], '6': ch4[3]},
             dnp=dnp, mpn='TPD4E05U06DQAR',
             note='ESD у разъёма, до 4,99 кОм; утечка ≤10 нА (тип. доли нА); выв. 6/7/9/10 (NC) — сквозная трассировка')
    # входные фильтры: по каналу RP, RN, CP, CN
    g = Grid(85, 50, 8.5, 34, 12)
    for ch in range(1, 9):
        b = k * 100 + (ch - 1) * 4
        R(S, 'R%d' % (b + 1), '4.99k', p + 'J%dP' % ch, p + 'IN%dP' % ch, *g(), dnp=dnp, mpn=MPN['4.99k'])
        R(S, 'R%d' % (b + 2), '4.99k', p + 'J%dN' % ch, p + 'IN%dN' % ch, *g(), dnp=dnp, mpn=MPN['4.99k'])
        C(S, 'C%d' % (b + 1), '1n', p + 'IN%dP' % ch, G, *g(), dnp=dnp, mpn=MPN['1n'], note='IN+ на землю')
        C(S, 'C%d' % (b + 2), '1n', p + 'IN%dN' % ch, G, *g(), dnp=dnp, mpn=MPN['1n'], note='IN− на землю')
    # микросхема
    u = {}
    for ch in range(1, 9):
        u[str(17 - 2 * ch)] = p + 'IN%dN' % ch      # IN1N=15 ... IN8N=1
        u[str(18 - 2 * ch)] = p + 'IN%dP' % ch      # IN1P=16 ... IN8P=2
    u.update({'17': 'SRB1', '18': None,
              '19': 'AVDD', '21': 'AVDD', '22': 'AVDD', '56': 'AVDD', '59': 'AVDD', '54': 'AVDD',
              '20': G, '23': G, '32': G, '57': G, '58': G, '53': G, '33': G, '49': G, '51': G, '31': G, '41': G,
              '24': p + 'VREFP', '25': G, '26': p + 'VCAP4', '28': p + 'VCAP1', '30': p + 'VCAP2', '55': p + 'VCAP3',
              '27': None, '29': None, '64': None,
              '34': 'MOSI', '35': 'PWDN_N', '36': 'RESET_N', '37': 'ADS_CLK', '38': 'START',
              '39': 'CS%d_N' % k, '40': 'SCLK', '43': 'MISO', '47': 'DRDY_N' if master else p + 'DRDY_N',
              '42': G, '44': G, '45': G, '46': G,          # GPIO1–4 на DGND (SBAS499C п. 9.3.2.3)
              '48': 'DVDD', '50': 'DVDD', '52': p + 'CLKSEL',
              '60': None, '61': 'BIASINV' if master else None, '62': None,
              '63': p + 'BIASOUT' if master else None})
    part(S, 'U%d' % k, 'Analog_ADC', 'ADS1299', 'ADS1299IPAGR', 'Package_QFP:TQFP-64_10x10mm_P0.5mm', 235, 135, u,
         dnp=dnp, mpn='ADS1299IPAGR', note='BIASREF и BIASIN свободны (BIASREF_INT=1), SRB2 свободен, DAISY_IN, RESV1 и GPIO1–4 на землю (GPIO не переводить в выходы)')
    # развязка по таблице выводов и рис. 77 (однополярное питание) + 10 мкФ на питание каждого чипа
    g = Grid(290, 50, 8.5, 34, 13)
    c = k * 100 + 40
    dec = [('100n', 'AVDD', 'выв. 19/21/22'), ('1u', 'AVDD', 'выв. 19/21/22'), ('100n', 'AVDD', 'выв. 56'),
           ('1u', 'AVDD', 'выв. 59–58: питание накачки, 1 мкФ по таблице выводов'),
           ('10u', 'AVDD', 'объём на чип'), ('100n', 'AVDD', 'AVDD1 выв. 54 (к AVSS1 53)'), ('1u', 'AVDD', 'AVDD1'),
           ('100n', 'DVDD', 'выв. 48/50'), ('1u', 'DVDD', 'выв. 48/50'),
           ('22u', p + 'VREFP', 'VREFP–VREFN: ≥10 мкФ эффективных при 4,5 В'), ('100n', p + 'VREFP', 'VREFP–VREFN'),
           ('100u', p + 'VCAP1', 'VCAP1 100 мкФ (при вибрации — тантал того же размера)'), ('1u', p + 'VCAP2', 'VCAP2'),
           ('1u', p + 'VCAP3', 'VCAP3'), ('100n', p + 'VCAP3', 'VCAP3'), ('1u', p + 'VCAP4', 'VCAP4')]
    for i, (val, net, note) in enumerate(dec):
        fp = F_C1206 if val in ('100u', '22u') else (F_C0805 if val == '10u' else F_C)
        C(S, 'C%d' % (c + i + 1), val, net, G, *g(), dnp=dnp, mpn=MPN[val], fp=fp, note=note)
    g.newline()
    r = k * 100 + 60
    R(S, 'R%d' % (r + 1), '10k', p + 'CLKSEL', G, *g(), dnp=dnp, mpn='RC0603FR-0710KL',
      note='CLKSEL=0: внешний такт 2,048 МГц от Y1')
    if master:
        R(S, 'R%d' % (r + 2), '0R', p + 'BIASOUT', 'BIAS_DRV', *g(), mpn='RC0805JR-070RL', fp=F_R0805,
          note='перемычка: отключение bias от разъёмов; на плате — мостик над линией SRB1')
    R(S, 'R%d' % (r + 3), '100k', 'BIAS_DRV', p + 'BIAS_J', *g(), dnp=dnp, mpn='RC0805FR-07100KL', fp=F_R0805,
      note='ток электрода bias ≤ 5 В / 100 кОм = 50 мкА при любой неисправности; 0805 — мостик над SRB1')
    R(S, 'R%d' % (r + 5), '4.99k', p + 'REF_J', 'SRB1', *g(), dnp=dnp, mpn='RC0805FR-074K99L', fp=F_R0805,
      note='опорный электрод этого разъёма -> SRB1 (такой же RC, как у входов; 1 нФ общий — C181)')
    if not master:
        R(S, 'R%d' % (r + 4), '100k', 'DVDD', p + 'DRDY_N', *g(), dnp=dnp, mpn='RC0603FR-07100KL', note='DRDY не используется')
    g.newline()
    if master:
        # обратная связь bias 392 кОм ‖ 10 нФ (как ADS1299EEG-FE R8/C20); BIASINV всех чипов объединены (рис. 39)
        R(S, 'R180', '392k', p + 'BIASOUT', 'BIASINV', *g(), mpn='RC0603FR-07392KL', note='RF bias')
        C(S, 'C180', '10n', p + 'BIASOUT', 'BIASINV', *g(), mpn=MPN['10n'], note='CF bias')
        # опора: свой 4,99 кОм у каждого разъёма (R165…R465) и один 1 нФ на общей SRB1 — как RC входов IN+
        C(S, 'C181', '1n', 'SRB1', G, *g(), mpn=MPN['1n'], note='как у входов IN+')
        # общий генератор 2,048 МГц: включается прошивкой после установления AVDD (SBAS499C п. 11.1)
        part(S, 'Y1', 'Oscillator', 'ASE-xxxMHz', '2.048MHz', 'Oscillator:Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm', 300, 232,
             {'1': 'CLK_EN', '2': G, '3': 'OSC_OUT', '4': 'DVDD'}, mpn='SX3M2.048M20F30TNN (3225, 3,3 В, EN)',
             note='генератор 2,048 МГц КМОП с выводом EN; при EN=0 выход в Z')
        C(S, 'C182', '100n', 'DVDD', G, *g(), mpn=MPN['100n'], note='питание Y1')
        R(S, 'R182', '33R', 'OSC_OUT', 'ADS_CLK', *g(), mpn='RC0603FR-0733RL', note='последовательный на выходе генератора')
        R(S, 'R183', '100k', 'ADS_CLK', G, *g(), mpn='RC0603FR-07100KL', note='такт не висит, пока генератор выключен')
        text(S, 20, 255, 'Bias только от N1 (у N2–N4 PD_BIAS=0, BIASINV/BIASOUT свободны): обратная связь 392 кОм ‖ 10 нФ, в BIAS_SENS — входы N1 (до 8).', 1.6)
        text(S, 20, 260, 'Электрод bias — только на одном переходнике. Токи lead-off — только 6 или 24 нА. Контакты 19–20 разъёмов — экран кабеля, не земля пациента.', 1.6)
    # тестовые точки по ТЗ: AVDD, AVSS, DVDD, VREFP, DRDY, CS
    tps = ['AVDD', G, 'DVDD', p + 'VREFP', 'DRDY_N' if master else p + 'DRDY_N', 'CS%d_N' % k]
    for i, net in enumerate(tps):
        TP(S, 'TP%d' % (k * 100 + i + 1), net, 290 + 11 * i, 200)


for _k in range(1, 5):
    adc_sheet(_k)
