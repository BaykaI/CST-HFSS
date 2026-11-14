# ================================================================ МОДУЛЬ LoRa-E5 (U1), повёрнут на 180°: RFIO к левому краю
MX, MY = 14.8, 11.0
U1 = custom_fp("U1", "LoRa-E5 (STM32WLE5JC)", MX, MY)
MOD = {}
def modpad(num, dx, dy, w, h, netname):
    x, y = MX + dx, MY + dy
    smd_pad(U1, num, x, y, w, h, netname); MOD[num] = (x, y)
# левая колонка (15..21) сверху вниз: RF, GND, NRST, PA3(своб.), PA2(своб.), PB10=INT1 (EXTI10), PA9=ISO_EN
for i, (num, nn) in enumerate([(15, "RF"), (16, "GND"), (17, "NRST"), (18, None), (19, None), (20, "INT1"), (21, "ISO_EN")]):
    modpad(num, -6.0, -3.75 + 1.25 * i, 2.0, 0.9, nn)
# нижний ряд (22..28) слева направо: GND, PA0(своб.), PB13=SCK, PB9=CS, PB14=MISO, PA10=MOSI, PB0 (не трогать)
for i, (num, nn) in enumerate([(22, "GND"), (23, None), (24, "SCK"), (25, "CS"), (26, "MISO"), (27, "MOSI"), (28, None)]):
    modpad(num, -3.75 + 1.25 * i, 6.0, 0.9, 2.0, nn)
# правая колонка (1..7) снизу вверх: VCC, GND, PA13, PA14, PB15(своб.), PA15=BUZ, PB4(своб.)
for i, (num, nn) in enumerate([(1, "3V3"), (2, "GND"), (3, "SWDIO"), (4, "SWCLK"), (5, None), (6, "BUZ"), (7, None)]):
    modpad(num, 6.0, 3.75 - 1.25 * i, 2.0, 0.9, nn)
# верхний ряд (8..14) справа налево: PB3=VBAT_SENSE, PB7=UART_RX, PB6=UART_TX, PB5=LED, PC1(своб.), PC0(своб.), GND
for i, (num, nn) in enumerate([(8, "VBAT_SENSE"), (9, "UART_RX"), (10, "UART_TX"), (11, "LED"), (12, None), (13, None), (14, "GND")]):
    modpad(num, 3.75 - 1.25 * i, -6.0, 0.9, 2.0, nn)
box(MX - 6, MY - 6, MX + 6, MY + 6, lw=0.2)
text("LoRa-E5", MX, MY - 1.0, size=1.2); text("STM32WLE5JC", MX, MY + 1.2, size=0.8, thick=0.12)
text("1", MX + 7.6, MY + 3.75, size=0.7, thick=0.12)
m = MOD
# земля модуля: переходные внутри контура модуля
for num, (vx, vy) in {16: (MX - 3.8, 8.5), 2: (MX + 4.6, 13.5), 14: (MX - 3.75, 7.4), 22: (MX - 3.75, 15.4)}.items():
    track([m[num], (vx, vy)], "GND", TRK); via(vx, vy, "GND")

# ================================================================ АНТЕННА (SMA с торца): фланец на плате x 0..6,4, резьба наружу
J1 = place("Connector_Coaxial", "SMA_Amphenol_132289_EdgeMount", "J1", 4.445, m[15][1], 180, "SMA", {1: "RF", 2: "GND"})
track([(4.445 + 2.54, m[15][1]), (m[15][0] - 1.0, m[15][1])], "RF", RF)

# ================================================================ РАЗЪЁМЫ: SWD 2×5 (J2), SWD 1×5 (J3), UART (J4)
HY = 1.6
J2 = place("Connector_PinHeader_1.27mm", "PinHeader_2x05_P1.27mm_Vertical_SMD", "J2", 29.8, 8.8, 0, "SWD 2x5",
           {1: "3V3", 2: "SWDIO", 3: "GND", 4: "SWCLK", 5: "GND", 9: "GND", 10: "NRST"})
J2P = {n: padpos(J2, n) for n in range(1, 11)}
J3, J3P = header("J3", 23.2, HY, ["NRST", "SWDIO", "SWCLK", "GND", "3V3"], value="SWD 1x5")
track([J3P[4], (J3P[4][0], 3.0), (34.6, 3.0), (35.0, 2.6)], "GND", TRK, B); via(35.0, 2.6, "GND")
J4, J4P = header("J4", 15.5, HY, ["UART_TX", "UART_RX", "GND"], value="UART")
track([J4P[3], (J4P[3][0] + 1.0, 1.6), (J4P[3][0] + 1.0, 6.3)], "GND", TRK)

# ================================================================ КНОПКА СБРОСА, СВЕТОДИОД
SW1 = place("Button_Switch_SMD", "SW_Push_1P1T_NO_CK_KMR2", "SW1", 29.5, 15.0, 0, "RESET", {1: "NRST", 2: "GND"})
SW1.Reference().SetVisible(False)
R6 = r0603("R6", 12.1, 3.3, "LED_A", "LED", 0, "1k")           # 1 → светодиод, 2 → PB5
D2 = place("LED_SMD", "LED_0603_1608Metric", "D2", 9.0, 3.3, 0, "LED", {1: "GND", 2: "LED_A"})

# ================================================================ ЗУММЕР TMB12A03 + ключ
BZX, BZY = 29.6, 27.5
BZ = custom_fp("BZ1", "TMB12A03", BZX, BZY)
tht_pad(BZ, 1, BZX - 3.8, BZY, 1.7, 1.0, square=True, netname="3V3")
tht_pad(BZ, 2, BZX + 3.8, BZY, 1.7, 1.0, netname="BUZ_C")
circle(BZX, BZY, 6.0, width=0.2); text("+", BZX - 3.8, BZY - 2.2, size=0.9)
R5 = r0603("R5", 25.6, 33.65, "BUZ", "BUZ_B", 0, "1k")
Q4 = sot23("Q4", 29.0, 34.6, "BUZ_B", "GND", "BUZ_C", 0, "MMBT2222")        # 1 B, 2 E, 3 C

# ================================================================ ПИТАНИЕ: батарея → защита от переполюсовки → LDO 3,3 В
J5 = place("Connector_JST", "JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical", "J5", 9.0, 41.0, 0, "BAT 1S", {1: "VBAT_IN", 2: "GND"})
Q1 = sot23("Q1", 15.5, 41.0, "GND", "VBAT", "VBAT_IN", 180, "SI2301")          # 1 G, 2 S, 3 D
C1 = c0805("C1", 18.8, 41.0, "VBAT", "GND", 90, "10u")
if padpos(C1, 1)[1] > padpos(C1, 2)[1]:
    C1.SetOrientationDegrees(270)
U5 = sot23("U5", 22.0, 41.0, "GND", "3V3", "VBAT", 180, "MCP1700-3.3")        # 1 GND, 2 VOUT, 3 VIN
C2 = c0603("C2", 17.0, 38.2, "VBAT", "GND", 0, "1u")
C3 = c0603("C3", 25.0, 36.4, "3V3", "GND", 90, "1u")
if padpos(C3, 1)[1] > padpos(C3, 2)[1]:
    C3.SetOrientationDegrees(270)
R1 = r0603("R1", 14.0, 36.2, "VBAT", "VBAT_SENSE", 0, "1M")
R2 = r0603("R2", 17.0, 36.2, "VBAT_SENSE", "GND", 180, "1M")
C4 = c0603("C4", 17.0, 34.2, "VBAT_SENSE", "GND", 180, "100n")

# ================================================================ РАЗВЯЗАННОЕ ПИТАНИЕ: ключ, DC-DC B0305S, LDO
Q2 = sot23("Q2", 33.0, 36.0, "ISO_EN", "3V3", "3V3_SW", 0, "SI2301")          # 1 G, 2 S, 3 D (подтяжка затвора — внутренняя в МК)
PS = custom_fp("PS1", "B0305S-1WR3", XB, 36.0)
DCP = {}
for i, nn in enumerate(["GND", "3V3_SW", "GND_ISO", "5V_ISO"]):
    x = XB - 3.81 + 2.54 * i
    tht_pad(PS, i + 1, x, 36.0, 1.5, 0.8, square=(i == 0), netname=nn); DCP[nn] = (x, 36.0)
box(XB - 5.8, 33.0, XB + 5.8, 39.0, lw=0.2); text("B0305S", XB, 31.9, size=0.9); text("1", XB - 5.0, 37.6, size=0.7, thick=0.12)
C5 = c0805("C5", 37.46, 40.6, "GND", "3V3_SW", 0, "4u7")
C6 = c0805("C6", 42.54, 40.6, "GND_ISO", "5V_ISO", 0, "4u7")
U6 = sot23("U6", 47.0, 36.0, "GND_ISO", "3V3_ISO", "5V_ISO", 180, "MCP1700-3.3")
C7 = c0603("C7", 46.0, 39.3, "5V_ISO", "GND_ISO", 0, "1u")
C8 = c0603("C8", 50.0, 36.0, "3V3_ISO", "GND_ISO", 90, "1u")
if padpos(C8, 1)[1] > padpos(C8, 2)[1]:
    C8.SetOrientationDegrees(270)

# ================================================================ ИЗОЛЯТОРЫ ADuM1201: 1 VDD1 2 VOA 3 VIB 4 GND1 | 5 GND2 6 VOB 7 VIA 8 VDD2
# U2: SCK→SCL; U3: INT1←, CS→; U4: MISO←, MOSI→
ADUM_ROWS = {"U2": 8.5, "U3": 16.8, "U4": 25.1}
ADUM_NETS = {
    "U2": {1: "3V3", 2: None, 3: "SCK", 4: "GND", 5: "GND_ISO", 6: "SCL_I", 7: "3V3_ISO", 8: "3V3_ISO"},
    "U3": {1: "3V3", 2: "INT1", 3: "CS", 4: "GND", 5: "GND_ISO", 6: "CS_I", 7: "INT1_I", 8: "3V3_ISO"},
    "U4": {1: "3V3", 2: "MISO", 3: "MOSI", 4: "GND", 5: "GND_ISO", 6: "SDA_I", 7: "SDO_I", 8: "3V3_ISO"},
}
ADUM, AP, CAPS1, CAPS2 = {}, {}, {}, {}
for i, (ref, y) in enumerate(ADUM_ROWS.items()):
    ADUM[ref] = place("Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm", ref, XB, y, 0, "ADuM1201", {k: v for k, v in ADUM_NETS[ref].items() if v})
    AP[ref] = {n: padpos(ADUM[ref], n) for n in range(1, 9)}
    CAPS1[ref] = c0603("C1%d" % (i + 1), 36.3, y - 4.1, "GND", "3V3", 90, "100n")          # вертикально: 1 сверху GND, 2 снизу 3V3
    CAPS2[ref] = c0603("C1%d" % (i + 4), 43.7, y - 4.1, "GND_ISO", "3V3_ISO", 90, "100n")   # 1 сверху GND_ISO, 2 снизу 3V3_ISO
    for cc in (CAPS1[ref], CAPS2[ref]):
        if padpos(cc, 1)[1] > padpos(cc, 2)[1]:
            cc.SetOrientationDegrees(270)
# земля: GND1 стороны 1 и GND2 стороны 2 через переходные, земля конденсаторов стороны 2 тоже
for ref, vy in [("U2", 11.2), ("U3", 19.4), ("U4", 27.8)]:
    track([AP[ref][5], (42.3, AP[ref][5][1] + 0.5), (42.3, vy)], "GND_ISO", TRK); via(42.3, vy, "GND_ISO")
track([AP["U4"][4], (36.9, AP["U4"][4][1]), (36.9, 27.8)], "GND", TRK); via(36.9, 27.8, "GND")
track([AP["U2"][4], (36.3, AP["U2"][4][1]), padpos(CAPS1["U3"], 1)], "GND", TRK)
track([AP["U3"][4], (36.3, AP["U3"][4][1]), padpos(CAPS1["U4"], 1)], "GND", TRK)
for ref, (vx, vy) in {"U2": (43.7, 2.6), "U3": (43.0, 11.3), "U4": (42.6, 20.4)}.items():
    track([padpos(CAPS2[ref], 1), (vx, padpos(CAPS2[ref], 1)[1]), (vx, vy)], "GND_ISO", TRK); via(vx, vy, "GND_ISO")

# ================================================================ ДАТЧИК LIS3DHTR (LGA-16)
LX, LY = 50.0, 15.0
U7 = place("Package_LGA", "LGA-16_3x3mm_P0.5mm", "U7", LX, LY, 0, "LIS3DHTR",
           {1: "3V3_ISO", 4: "SCL_I", 5: "GND_ISO", 6: "SDA_I", 7: "SDO_I", 8: "CS_I", 10: "GND_ISO", 11: "INT1_I", 12: "GND_ISO", 14: "3V3_ISO", 16: "ADC_N"})
LP = {n: padpos(U7, n) for n in range(1, 17)}
C9 = c0603("C9", 50.75, 11.3, "3V3_ISO", "GND_ISO", 0, "100n")
C10 = c0603("C10", 53.9, 11.3, "3V3_ISO", "GND_ISO", 0, "1u")
track([padpos(C9, 2), (padpos(C9, 2)[0], 12.5)], "GND_ISO", TRK); via(padpos(C9, 2)[0], 12.5, "GND_ISO")
# земля датчика: явные дорожки к переходным
track([LP[5], (LP[5][0], 17.4), (48.4, 17.4), (48.4, 17.8)], "GND_ISO", TRK); via(48.4, 17.8, "GND_ISO")
track([LP[12], (52.2, LP[12][1]), (52.2, 13.6)], "GND_ISO", TRK); via(52.2, 13.6, "GND_ISO")
track([LP[10], (52.6, LP[10][1]), (52.6, 16.6)], "GND_ISO", TRK); via(52.6, 16.6, "GND_ISO")

# ================================================================ ЗАЩИТА ШЛЕЙФА (узел ADC_N на шине x=57.8)
NX = 57.8
R7 = r0603("R7", 56.0, 9.0, "3V3_ISO", "ADC_N", 0, "330k")
C18 = c0603("C18", 57.0, 11.4, "GND_ISO", "ADC_N", 0, "100n")
D4 = sot23("D4", 56.0, 15.8, "GND_ISO", "3V3_ISO", "ADC_N", 0, "BAT54S")        # 1 A1→GND, 2 K2→3V3, 3 общий = узел
Z1 = sot23("Z1", 61.5, 12.0, "GND_ISO", None, "3V3_ISO", 0, "BZX84C3V6")        # 1 анод→GND, 3 катод→3V3
RA = place("Resistor_SMD", "R_2512_6332Metric", "RA", 62.0, 21.0, 0, "47k 1W", {1: "ADC_N", 2: "N_MID"})
RB = place("Resistor_SMD", "R_2512_6332Metric", "RB", 62.0, 26.5, 0, "47k 1W", {1: "JX1", 2: "N_MID"})
D3 = place("Diode_SMD", "D_SMB", "D3", 62.0, 32.0, 0, "SMBJ33CA", {1: "JX1", 2: "GND_ISO"})
JX = place("TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", "JX", 57.5, 40.5, 0, "ШЛЕЙФ", {1: "JX1", 2: "GND_ISO"})

# ================================================================ ТРАССИРОВКА, сторона 1
VX = MX + 7.9                  # колонка переходных у правого столбца модуля (22.7)
XS = MX - 7.4                  # вертикаль стыков слева от модуля (7.4)
TX3 = 23.7                     # магистраль 3V3 сверху
NRST_Y = 2.8                   # магистраль NRST по B над модулем
# --- NRST: pad17 → слева вниз → via (6.9,12.8) → B x=7.4 вверх → y=2.8 → J3.1; ветка B x=21.2 вниз → y=13 → via → SW1, J2.10
track([(m[17][0] - 1.0, m[17][1]), (XS, m[17][1]), (XS, 12.8), (6.9, 12.8)], "NRST"); via(6.9, 12.8, "NRST")
track([(6.9, 12.8), (XS, 12.3), (XS, NRST_Y), (J3P[1][0], NRST_Y), J3P[1]], "NRST", layer=B)
track([(21.2, NRST_Y), (21.2, 13.0), (26.4, 13.0), (26.4, padpos(SW1, 1)[1])], "NRST", layer=B); via(26.4, padpos(SW1, 1)[1], "NRST")
track([(26.4, padpos(SW1, 1)[1]), (padpos(SW1, 1)[0] + 4.1, padpos(SW1, 1)[1]), (J2P[10][0], padpos(SW1, 1)[1]), J2P[10]], "NRST")
# --- SWDIO: via → B x=21.8 вверх → y=3.9 → J3.2; от J3.2 сверху y=2.9 → x=33.6 → J2.2
track([(m[3][0] + 1.0, m[3][1]), (VX, m[3][1])], "SWDIO"); via(VX, m[3][1], "SWDIO")
track([(VX, m[3][1]), (21.8, m[3][1]), (21.8, 3.9), (J3P[2][0], 3.9), J3P[2]], "SWDIO", layer=B)
track([J3P[2], (J3P[2][0], 2.9), (33.6, 2.9), (33.6, J2P[2][1]), (J2P[2][0] + 1.0, J2P[2][1])], "SWDIO")
# --- SWCLK: via → B x=25.4 → y=5.3 → x=34.4 → via → J2.4; ответвление по B вниз в J3.3
track([(m[4][0] + 1.0, m[4][1]), (VX, m[4][1])], "SWCLK"); via(VX, m[4][1], "SWCLK")
track([(VX, m[4][1]), (25.4, m[4][1]), (25.4, 5.3), (34.4, 5.3), (34.4, J2P[4][1])], "SWCLK", layer=B); via(34.4, J2P[4][1], "SWCLK")
track([(J3P[3][0], 5.3), J3P[3]], "SWCLK", layer=B)
track([(34.4, J2P[4][1]), (J2P[4][0] + 1.0, J2P[4][1])], "SWCLK")
# --- UART (верхний ряд) → J4; VBAT_SENSE (PB3) → via → B вниз → via → сверху вниз x=20.4 → C4
track([(m[10][0], m[10][1] - 1.0), (m[10][0], 3.5), (J4P[1][0], 3.5), J4P[1]], "UART_TX")
track([(m[9][0], m[9][1] - 1.0), (m[9][0], 3.2), (J4P[2][0], 3.2), J4P[2]], "UART_RX")
track([(m[8][0], m[8][1] - 1.0), (m[8][0], 3.5), (20.4, 3.5)], "VBAT_SENSE"); via(20.4, 3.5, "VBAT_SENSE")
track([(20.4, 3.5), (20.4, 18.2)], "VBAT_SENSE", layer=B); via(20.4, 18.2, "VBAT_SENSE")
track([(20.4, 18.2), (20.4, padpos(C4, 1)[1]), padpos(C4, 1)], "VBAT_SENSE")
track([padpos(C4, 1), (padpos(C4, 1)[0], padpos(R2, 1)[1]), padpos(R2, 1)], "VBAT_SENSE")
track([padpos(R2, 1), (padpos(R2, 1)[0], 35.2), (padpos(R1, 2)[0], 35.2), padpos(R1, 2)], "VBAT_SENSE")
# --- LED: pad11 → R6 → D2 (всё сверху слева)
track([(m[11][0], m[11][1] - 1.0), (m[11][0], 3.3), padpos(R6, 2)], "LED")
track([padpos(R6, 1), padpos(D2, 2)], "LED_A")
# --- зуммер: pad6 (PA15) → сверху x=25.4 → R5 → Q4; Q4.C → BZ1.2
track([(m[6][0] + 1.0, m[6][1]), (24.45, m[6][1]), (24.45, padpos(R5, 1)[1]), padpos(R5, 1)], "BUZ")
track([padpos(R5, 2), padpos(Q4, 1)], "BUZ_B")
track([padpos(Q4, 3), (padpos(Q4, 3)[0], 31.0), (BZX + 3.8, 31.0), (BZX + 3.8, BZY)], "BUZ_C")
# --- батарея
track([padpos(J5, 1), (padpos(J5, 1)[0], 39.6), (13.6, 39.6), (13.6, 41.0), padpos(Q1, 3)], "VBAT_IN", PWR)
track([padpos(Q1, 2), (padpos(Q1, 2)[0], 39.4), (padpos(U5, 3)[0], 39.4), padpos(U5, 3)], "VBAT", PWR)
track([(padpos(C1, 1)[0], 39.4), padpos(C1, 1)], "VBAT", TRK)
track([padpos(Q1, 2), (padpos(C2, 1)[0], padpos(Q1, 2)[1]), padpos(C2, 1)], "VBAT", TRK)
track([padpos(C2, 1), (padpos(C2, 1)[0], 37.4), (padpos(R1, 1)[0], 37.4), padpos(R1, 1)], "VBAT", TRK)
# --- 3V3: LDO → магистраль сверху x=23.4 до y=9.4, B-прыжок под BUZ, сверху к J2.1; стыки: VCC модуля, C3, зуммер
track([padpos(U5, 2), (padpos(U5, 2)[0], 38.4), (TX3, 38.4), (TX3, 9.4)], "3V3", PWR); via(TX3, 9.4, "3V3")
track([(TX3, m[1][1]), (m[1][0] + 1.0, m[1][1])], "3V3", PWR)
track([(TX3, padpos(C3, 1)[1]), padpos(C3, 1)], "3V3", TRK)
via(TX3, BZY, "3V3"); track([(TX3, BZY), (BZX - 3.8, BZY)], "3V3", PWR, B)
track([(TX3, 9.4), (TX3, 7.6)], "3V3", TRK, B); via(TX3, 7.6, "3V3")
track([(TX3, 7.6), (TX3, 4.3), (J2P[1][0], 4.3), J2P[1]], "3V3", TRK)
# 3V3 по B: via на магистрали (23.4,36) → Q2.S через via (33,39.6) → J3.5 через x=36 и y=0.9 → ADuM VDD1 через via (35.3, y)
via(TX3, 36.0, "3V3")
track([(TX3, 36.0), (31.0, 36.0), (31.0, 39.6), (33.0, 39.6)], "3V3", PWR, B); via(33.0, 39.6, "3V3")
track([(33.0, 39.6), (padpos(Q2, 2)[0], 39.6), padpos(Q2, 2)], "3V3", PWR)
track([(33.0, 39.6), (35.0, 39.6), (35.0, 29.0), (36.0, 29.0), (36.0, 0.9), (J3P[5][0], 0.9), J3P[5]], "3V3", TRK, B)
for ref, y in ADUM_ROWS.items():
    yv = 22.6 if ref == "U4" else y - 3.325
    via(35.3, yv, "3V3"); track([(36.0, yv), (35.3, yv)], "3V3", TRK, B)
    track([(35.3, yv), (padpos(CAPS1[ref], 2)[0], yv), padpos(CAPS1[ref], 2)], "3V3", TRK)
    track([padpos(CAPS1[ref], 2), (AP[ref][1][0] - 0.9, AP[ref][1][1]), AP[ref][1]], "3V3", TRK)
# --- ключ развязанного питания: PA9 (pad21) → via (7.0,15.6) → B x=7.4 вниз → y=33.4 → via (32.06,33.4) → Q2.G
track([(m[21][0] - 1.0, m[21][1]), (7.5, m[21][1]), (7.5, 15.6), (7.0, 15.6)], "ISO_EN"); via(7.0, 15.6, "ISO_EN")
track([(7.0, 15.6), (XS, 15.6), (XS, 33.4), (padpos(Q2, 1)[0], 33.4)], "ISO_EN", layer=B)
via(padpos(Q2, 1)[0], 33.4, "ISO_EN"); track([(padpos(Q2, 1)[0], 33.4), padpos(Q2, 1)], "ISO_EN")
track([padpos(Q2, 3), (34.6, padpos(Q2, 3)[1]), (34.6, 34.2), (DCP["3V3_SW"][0], 34.2), DCP["3V3_SW"]], "3V3_SW", PWR)
track([DCP["3V3_SW"], (DCP["3V3_SW"][0], 40.6), padpos(C5, 2)], "3V3_SW", PWR)
track([DCP["GND"], (DCP["GND"][0], 40.6), padpos(C5, 1)], "GND", PWR)
# --- INT1: PB10 (pad20) → via (6.8,14.2) → B x=8.0 → y=20.0 → x=33.0 → U3.2
track([(m[20][0] - 1.0, m[20][1]), (XS, m[20][1]), (XS, 14.2), (6.8, 14.2)], "INT1"); via(6.8, 14.2, "INT1")
def to_adum(nn, ref, pin, xv, yh):
    yp = AP[ref][pin][1]
    track([(xv, yh), (xv, yp)], nn, layer=B); via(xv, yp, nn)
    track([(xv, yp), (AP[ref][pin][0] - 0.9, yp), AP[ref][pin]], nn)
track([(6.8, 14.2), (8.0, 14.2), (8.0, 20.0), (33.0, 20.0)], "INT1", layer=B); to_adum("INT1", "U3", 2, 33.0, 20.0)
# --- пучок: SCK/CS/MISO/MOSI сверху вниз до своей высоты, via, B вправо, вертикаль к ряду ADuM, via, сверху в вывод
for num, nn, ref, pin, xv, yh in [(24, "SCK", "U2", 3, 34.4, 20.7), (25, "CS", "U3", 3, 35.1, 21.4),
                                   (26, "MISO", "U4", 2, 33.7, 22.1), (27, "MOSI", "U4", 3, 33.0, 22.8)]:
    track([(m[num][0], m[num][1] + 1.0), (m[num][0], yh)], nn); via(m[num][0], yh, nn)
    track([(m[num][0], yh), (xv, yh)], nn, layer=B)
    to_adum(nn, ref, pin, xv, yh)
# сшивающие переходные земли
for gx, gy in [(1.0, 1.0), (1.0, 14.0), (1.0, 22.0), (1.0, 33.0), (3.0, 30.0), (10.0, 25.0), (16.0, 24.5), (27.2, 18.4), (31.0, 29.0), (33.6, 10.0), (14.0, 44.6), (28.0, 44.6), (36.5, 44.6), (18.5, 7.4)]:
    via(gx, gy, "GND")
for gx, gy in [(66.0, 12.0), (66.0, 30.0), (45.0, 44.0), (60.0, 6.0), (47.0, 28.0), (52.0, 30.0), (70.0, 20.0), (56.0, 44.6), (68.0, 36.0), (56.3, 13.3), (53.0, 8.6)]:
    via(gx, gy, "GND_ISO")

# ================================================================ ТРАССИРОВКА, сторона 2
VI = 55.0                      # B-магистраль 3V3_ISO
track([DCP["5V_ISO"], (DCP["5V_ISO"][0], 40.6), padpos(C6, 2)], "5V_ISO", PWR)
track([DCP["GND_ISO"], (DCP["GND_ISO"][0], 40.6), padpos(C6, 1)], "GND_ISO", PWR)
track([padpos(C6, 1), (42.6, 40.6), (42.6, 39.0)], "GND_ISO", TRK); via(42.6, 39.0, "GND_ISO")
track([DCP["5V_ISO"], padpos(U6, 3)], "5V_ISO", PWR)
track([padpos(U6, 3), (padpos(U6, 3)[0], 38.5), (padpos(C7, 1)[0], 38.5), padpos(C7, 1)], "5V_ISO", TRK)
track([padpos(U6, 2), (padpos(C8, 1)[0], padpos(U6, 2)[1]), padpos(C8, 1)], "3V3_ISO", PWR)
track([padpos(U6, 2), (49.0, padpos(U6, 2)[1]), (49.0, 34.2)], "3V3_ISO", PWR); via(49.0, 34.2, "3V3_ISO")
track([(49.0, 34.2), (VI, 34.2), (VI, 5.4), (45.0, 5.4)], "3V3_ISO", PWR, B)
# ADuM VDD2: U2, U3 по цепочке x=44.6; U4 отдельно по y=21.5
track([(45.0, 5.4), (44.6, 5.4), (44.6, ADUM_ROWS["U3"] - 3.325)], "3V3_ISO", TRK, B)
track([(VI, 21.5), (44.6, 21.5)], "3V3_ISO", TRK, B)
for ref, y in ADUM_ROWS.items():
    yv = 21.5 if ref == "U4" else y - 3.325
    via(44.6, yv, "3V3_ISO")
    track([(44.6, yv), (padpos(CAPS2[ref], 2)[0], yv), padpos(CAPS2[ref], 2)], "3V3_ISO", TRK)
    track([padpos(CAPS2[ref], 2), (AP[ref][8][0] + 0.9, AP[ref][8][1]), AP[ref][8]], "3V3_ISO", TRK)
track([AP["U2"][8], AP["U2"][7]], "3V3_ISO", TRK)
# датчик: C9/C10 → VDD(14); VDD_IO(1) от магистрали через via (47.0,14.3)
via(52.6, 12.6, "3V3_ISO"); track([(VI, 12.6), (52.6, 12.6)], "3V3_ISO", TRK, B)
track([(52.6, 12.6), (padpos(C10, 1)[0], 12.6), padpos(C10, 1), (padpos(C10, 1)[0], 10.4), (padpos(C9, 1)[0], 10.4), padpos(C9, 1)], "3V3_ISO", TRK)
track([padpos(C9, 1), (padpos(C9, 1)[0], 12.2), (LP[14][0], 12.2), LP[14]], "3V3_ISO", TRK)
via(47.0, 14.3, "3V3_ISO"); track([(VI, 14.3), (47.0, 14.3)], "3V3_ISO", TRK, B)
track([(47.0, 14.3), (47.0, LP[1][1]), LP[1]], "3V3_ISO", TRK)
# защита: 3V3_ISO → R7.1, D4.2, Z1.3
via(54.3, 9.0, "3V3_ISO"); track([(VI, 9.0), (54.3, 9.0)], "3V3_ISO", TRK, B); track([(54.3, 9.0), padpos(R7, 1)], "3V3_ISO")
via(54.0, padpos(D4, 2)[1], "3V3_ISO"); track([(VI, padpos(D4, 2)[1]), (54.0, padpos(D4, 2)[1])], "3V3_ISO", TRK, B); track([(54.0, padpos(D4, 2)[1]), padpos(D4, 2)], "3V3_ISO")
via(61.0, 10.0, "3V3_ISO"); track([(VI, 10.0), (61.0, 10.0)], "3V3_ISO", TRK, B); track([(61.0, 10.0), (padpos(Z1, 3)[0], 10.0), padpos(Z1, 3)], "3V3_ISO")
# узел ADC_N: шина x=57.8; датчик pad16 → вверх → y=7.4 → шина
track([padpos(R7, 2), (NX, padpos(R7, 2)[1]), (NX, padpos(RA, 1)[1]), padpos(RA, 1)], "ADC_N", TRK)
track([padpos(C18, 2), (NX, padpos(C18, 2)[1])], "ADC_N", TRK)
track([padpos(D4, 3), (NX, padpos(D4, 3)[1])], "ADC_N", TRK)
track([LP[16], (LP[16][0], 13.2), (48.4, 13.2), (48.4, 7.4), (NX, 7.4), (NX, padpos(R7, 2)[1])], "ADC_N", TRK)
track([padpos(RA, 2), (padpos(RA, 2)[0], padpos(RB, 2)[1]), padpos(RB, 2)], "N_MID", TRK)
track([padpos(RB, 1), (padpos(RB, 1)[0], padpos(D3, 1)[1]), padpos(D3, 1)], "JX1", PWR)
track([padpos(D3, 1), (padpos(D3, 1)[0], 36.5), (padpos(JX, 1)[0], 36.5), padpos(JX, 1)], "JX1", PWR)
# SPI на датчик: SCL ← U2.6 (сверху); CS ← U3.6 (B-прыжок); INT1 → U3.7 (B под датчиком); SDA ← U4.6 (сверху); SDO → U4.7 (B-прыжок)
track([AP["U2"][6], (46.2, AP["U2"][6][1]), (46.2, LP[4][1]), LP[4]], "SCL_I", TRK)
track([AP["U3"][6], (44.1, AP["U3"][6][1])], "CS_I", TRK); via(44.1, AP["U3"][6][1], "CS_I")
track([(44.1, AP["U3"][6][1]), (44.1, 19.0), (51.4, 19.0)], "CS_I", TRK, B); via(51.4, 19.0, "CS_I")
track([(51.4, 19.0), (LP[8][0], 19.0), LP[8]], "CS_I", TRK)
track([AP["U3"][7], (43.9, AP["U3"][7][1])], "INT1_I", TRK); via(43.9, AP["U3"][7][1], "INT1_I")
track([(43.9, AP["U3"][7][1]), (43.9, 15.4), (53.3, 15.4)], "INT1_I", TRK, B); via(53.3, 15.4, "INT1_I")
track([(53.3, 15.4), (53.3, LP[11][1]), LP[11]], "INT1_I", TRK)
track([AP["U4"][6], (47.0, AP["U4"][6][1]), (47.0, 21.0), (LP[6][0], 21.0), LP[6]], "SDA_I", TRK)
track([AP["U4"][7], (44.1, AP["U4"][7][1])], "SDO_I", TRK); via(44.1, AP["U4"][7][1], "SDO_I")
track([(44.1, AP["U4"][7][1]), (44.1, 22.6), (LP[7][0], 22.6)], "SDO_I", TRK, B); via(LP[7][0], 22.6, "SDO_I")
track([(LP[7][0], 22.6), LP[7]], "SDO_I", TRK)

