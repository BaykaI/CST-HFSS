#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
stand.py - стенд смены образца 16x8: блок управления (ESP32-C3) + ВАЦ Планар S5243 (S2VNA, SCPI по TCP)
+ расчёт ε', tgδ (dielectric-waveguide/nrw_waveguide.py).

Команды:
  python stand.py state                     состояние блока (CLOSED/OPEN/MID/MOVING/FAULT ...)
  python stand.py open | close | stop | reset
  python stand.py jog 300                   наладка: поворот на 300 мс вперёд (-300 - назад)
  python stand.py sweep имя                 закрыть, снять развёртку, сохранить data\\имя.s2p
  python stand.py measure имя --L 14.85 [--d 7.995 --eps0 2.7 --empty data\\пусто.s2p]
                                            то же + расчёт ε', tgδ, строка в журнале data\\журнал.csv
  python stand.py session --L 14.85 --empty data\\пусто.s2p
                                            серия: открыть -> заложить образец -> Enter -> закрыть -> снять ->
                                            посчитать; пустая пластина-близнец до и после серии
  python stand.py check ref.s2p new.s2p     контроль стыка: дрейф |S21|, фазы, функция потерь
  python stand.py verify файл.s2p --std thru|short|l8|l4|line [--h 6.731]
                                            проверка калибровки по пластине-мере, снятой как объект:
                                            thru - пустая 15, short - сплошная, l8/l4 - КЗ двойная λ/8 / λ/4
                                            (--h - фактическая глубина кармана), line - 21,7

Калибровка (Калибровка_стенда.txt): TRL на пластинах (прямое 15 = 50,03 пс, КЗ сплошная, линия 21,7 = 72,38 пс),
плоскости отсчёта - торцы портов -> расчёт с --cal faces (по умолчанию).

Связь:
  блок   --port COM5 (иначе ищется по USB VID Espressif 303A); 115200, строки ASCII
  ВАЦ    --vna 127.0.0.1:5025 - в S2VNA включить: Система -> Настройка -> Сетевое управление -> Socket, порт 5025.
         Файл .s2p пишет сама программа S2VNA (MMEM:STOR:SNP); если она на другом ПК - --vna-dir путь
         к папке data, как его видит тот ПК (общая папка).

Во время развёртки драйвер мотора спит (оба входа DRV8871 = 0), радио ESP32 не включается вовсе.
"""
import argparse
import csv
import datetime as dt
import os
import socket
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DW = HERE.parent / "dielectric-waveguide"
sys.path.insert(0, str(DW))
import nrw_waveguide as nw  # noqa: E402

A_MM, B_MM = 16.0, 8.0              # канал
L_PLATE = 15.0                      # пластина-держатель
F_LO, F_HI = 12e9, 17.5e9


# ------------------------------------------------------------------ блок управления
class Ctrl:
    def __init__(self, port=None, timeout=20.0):
        import serial
        from serial.tools import list_ports
        if not port:
            cand = [p.device for p in list_ports.comports() if p.vid == 0x303A]
            if not cand:
                raise SystemExit("Блок не найден по USB (VID 303A). Укажите --port COMx.")
            port = cand[0]
        self.s = serial.Serial(port, 115200, timeout=0.2)
        self.port = port
        self.timeout = timeout
        time.sleep(0.1)
        self.s.reset_input_buffer()

    def cmd(self, c, wait=None):
        """Отправить команду, вернуть первую строку ответа (события кнопок EV ... пропускаются)."""
        self.s.write((c + "\n").encode())
        t0 = time.time()
        lim = wait or 2.0
        while time.time() - t0 < lim:
            ln = self.s.readline().decode(errors="replace").strip()
            if not ln:
                continue
            if ln.startswith("EV "):
                print("  [кнопка]", ln[3:])
                continue
            return ln
        raise TimeoutError(f"нет ответа на {c!r} от блока ({self.port})")

    def move(self, c):
        r = self.cmd(c, wait=self.timeout)
        if not r.startswith("OK"):
            raise RuntimeError(f"{c}: {r}")
        return r

    def state(self):
        return self.cmd("STATE?")


# ------------------------------------------------------------------ ВАЦ (S2VNA)
class VNA:
    def __init__(self, addr="127.0.0.1:5025", timeout=60.0):
        host, port = addr.rsplit(":", 1)
        self.s = socket.create_connection((host, int(port)), timeout=timeout)
        self.buf = b""

    def w(self, c):
        self.s.sendall((c + "\n").encode())

    def q(self, c):
        self.w(c)
        while b"\n" not in self.buf:
            d = self.s.recv(65536)
            if not d:
                raise ConnectionError("ВАЦ закрыл соединение")
            self.buf += d
        ln, self.buf = self.buf.split(b"\n", 1)
        return ln.decode(errors="replace").strip()

    def idn(self):
        return self.q("*IDN?")

    def sweep_to_s2p(self, path_on_vna):
        """Одиночная развёртка по команде и запись Touchstone (2 порта, RI) средствами S2VNA."""
        self.w(":TRIG:SOUR BUS")
        self.w(":TRIG:SING")
        self.q("*OPC?")                       # ждём окончания развёртки
        self.w(":MMEM:STOR:SNP:TYPE:S2P 1,2")
        self.w(":MMEM:STOR:SNP:FORM RI")
        self.w(f':MMEM:STOR:SNP "{path_on_vna}"')
        self.q("*OPC?")
        err = self.q(":SYST:ERR?")
        if not err.startswith(("0", "+0")):
            raise RuntimeError(f"ВАЦ: {err}")


# ------------------------------------------------------------------ обработка
def check(ref, new, quiet=False):
    """Сравнение двух измерений пустой пластины: дрейф |S21| (дБ), фазы S21 (°), функция потерь (дБ)."""
    f1, S1 = nw.read_s2p(ref)
    f2, S2 = nw.read_s2p(new)
    if len(f1) != len(f2) or np.max(np.abs(f1 - f2)) > 1:
        raise SystemExit("разные частотные сетки")
    s1, s2 = S1[:, 1, 0], S2[:, 1, 0]
    dmag = 20 * np.log10(np.abs(s2) / np.abs(s1))
    dph = np.degrees(np.angle(s2 / s1))
    loss = -10 * np.log10(np.abs(S2[:, 0, 0]) ** 2 + np.abs(s2) ** 2)
    sel = (f1 >= F_LO) & (f1 <= F_HI)
    r = dict(dS21_dB=float(np.max(np.abs(dmag[sel]))), dphi_deg=float(np.max(np.abs(dph[sel]))),
             loss_dB=float(np.max(loss[sel])))
    ok = r["dS21_dB"] <= 0.003 and r["dphi_deg"] <= 0.05 and r["loss_dB"] <= 0.005
    if not quiet:
        print(f"дрейф |S21| {r['dS21_dB']:.4f} дБ (норма ≤ 0,003), фаза {r['dphi_deg']:.3f}° (≤ 0,05), "
              f"потери пустой {r['loss_dB']:.4f} дБ (≤ 0,005) -> {'НОРМА' if ok else 'ПРОВЕРИТЬ СТЫК'}")
    return r, ok


def position(f, S, a_mm=A_MM):
    """Положение образца в пластине по фазам S11/S22: L1 − L2 = (φ22 − φ11)/(2β0) (наклон по частоте)."""
    b0 = np.imag(nw.gamma_air(f, a_mm * 1e-3))
    dph = np.unwrap(np.angle(S[:, 1, 1]) - np.angle(S[:, 0, 0]))
    k = np.polyfit(2 * b0, dph, 1)[0]                 # наклон = L1 − L2 (м), без неоднозначности в полволны
    return k * 1e3


def verify(s2p, std, h=None, L=None):
    """Проверка калибровки: мера, снятая как объект, против своей модели (плоскости - торцы портов)."""
    f, S = nw.read_s2p(s2p)
    g0 = nw.gamma_air(f, A_MM * 1e-3)
    sel = (f >= F_LO) & (f <= F_HI)
    if std in ("thru", "line"):
        Lm = (L if L else (L_PLATE if std == "thru" else 21.7)) * 1e-3
        T = np.exp(-g0 * Lm)
        e_mag = np.abs(20 * np.log10(np.abs(S[:, 1, 0]) / np.abs(T)))
        e_ph = np.abs(np.degrees(np.angle(S[:, 1, 0] / T)))
        r = 20 * np.log10(np.maximum(np.abs(S[:, 0, 0]), np.abs(S[:, 1, 1])) + 1e-12)
        print(f"{std}: |S21| откл. ≤ {e_mag[sel].max():.3f} дБ, фаза ≤ {e_ph[sel].max():.2f}°, "
              f"остаточное отражение ≤ {r[sel].max():.1f} дБ  (хорошо: 0,02 дБ, 0,5°, −40 дБ)")
        return
    hh = 0.0 if std == "short" else (h if h else (3.363 if std == "l8" else 6.725))
    G = -np.exp(-2 * g0 * hh * 1e-3)
    for i, nm in ((0, "S11"), (1, "S22")):
        e_mag = np.abs(20 * np.log10(np.abs(S[:, i, i])))
        e_ph = np.abs(np.degrees(np.angle(S[:, i, i] / G)))
        print(f"{std} {nm}: |Г| откл. ≤ {e_mag[sel].max():.3f} дБ, фаза откл. ≤ {e_ph[sel].max():.2f}°  (хорошо: 0,05 дБ, 1°)")
    iso = 20 * np.log10(np.maximum(np.abs(S[:, 1, 0]), np.abs(S[:, 0, 1])) + 1e-15)
    print(f"{std}: развязка портов {-iso[sel].max():.0f} дБ (должно быть > 60)")


def process(s2p, L, d=None, eps0=None, empty=None, out=None, cal="faces"):
    """Расчёт: итерационный метод по S21S12 − S11S22, поправки на зазор и стенки.
    cal='thru0' - калибровка LRL с пустой пластиной как Thru нулевой длины (схема подстановки, паспорт п. 2):
                  плоскости отсчёта совпадают в середине пластины, L_air = −L (L1 = L2 = −L/2);
                  потери стенок пластины уже вычтены калибровкой, --empty почти ничего не меняет.
    cal='faces' - плоскости на торцах портов: L_air = L_пластины − L."""
    if cal == "thru0":
        L1, L2 = -L / 2, -L / 2
    else:
        L1, L2 = (L_PLATE - L) / 2, (L_PLATE - L) / 2
    args = [str(s2p), "--a", str(A_MM), "--L", str(L), "--L1", f"{L1:.6f}", "--L2", f"{L2:.6f}", "--noplot"]
    if d:
        args += ["--b", str(B_MM), "--d", str(d)]
    if eps0:
        args += ["--eps0", str(eps0)]
    if empty:
        args += ["--empty", str(empty), "--Lholder", str(L_PLATE)]
    if out:
        args += ["--out", str(out)]
    nw.main(args)
    base = str(out or str(s2p).rsplit(".", 1)[0])
    rows = list(csv.DictReader(open(base + "_eps.csv", encoding="utf-8")))
    f = np.array([float(r["f_GHz"]) for r in rows]) * 1e9
    e1 = np.array([float(r["eps1_iter"]) for r in rows])
    tg = np.array([float(r["tand_iter"]) for r in rows])
    sel = (f >= F_LO) & (f <= F_HI)
    n = sel.sum()
    idx = np.where(sel)[0][n // 20: n - n // 20]       # без 5 % краёв
    # выбросы запертых мод: точки, где tgδ выше медианы больше чем на 5 MAD
    med = np.median(tg[idx])
    mad = np.median(np.abs(tg[idx] - med)) + 1e-9
    good = idx[np.abs(tg[idx] - med) < 5 * 1.4826 * mad]
    fs, S = nw.read_s2p(s2p)
    pos = position(fs, S)
    res = dict(eps1=float(np.median(e1[good])), eps1_sd=float(np.std(e1[good])),
               tand=float(np.median(tg[good])), tand_sd=float(np.std(tg[good])),
               excluded=int(len(idx) - len(good)), L1_minus_L2_mm=float(pos))
    L1 = 0.5 * ((L_PLATE - L) + pos)                  # от торца порта 1 (плоскости симметричны в обеих схемах)
    print(f"ИТОГ: ε' = {res['eps1']:.4f} ± {res['eps1_sd']:.4f};  tgδ = {res['tand']:.5f} ± {res['tand_sd']:.5f}; "
          f"исключено выбросов {res['excluded']}; образец: L1 = {L1:.3f} мм от торца порта 1"
          + ("" if -0.02 <= L1 <= L_PLATE - L + 0.02 else "  <- ПРОВЕРЬТЕ ЗАКЛАДКУ"))
    return res


# ------------------------------------------------------------------ сценарии
def data_dir(a):
    p = Path(a.data)
    p.mkdir(parents=True, exist_ok=True)
    return p


def vna_path(a, local):
    if a.vna_dir:
        return a.vna_dir.rstrip("\\/") + "\\" + Path(local).name
    return str(Path(local).resolve())


def take(a, ctrl, vna, name):
    """Закрыть, выждать, снять развёртку. Возвращает путь к .s2p."""
    ctrl.move("CLOSE")
    st = ctrl.state()
    if st != "CLOSED":
        raise RuntimeError(f"после закрытия состояние {st}")
    time.sleep(a.settle)
    p = data_dir(a) / f"{name}.s2p"
    tmp = data_dir(a) / "_sweep.s2p"         # S2VNA пишет в латинское имя, переименовываем сами (кириллица в SCPI)
    if tmp.exists():
        tmp.unlink()
    vna.sweep_to_s2p(vna_path(a, tmp))
    for _ in range(100):                     # файл пишет S2VNA - дождаться появления
        if tmp.exists() and tmp.stat().st_size > 0:
            break
        time.sleep(0.1)
    else:
        raise RuntimeError(f"S2VNA не записал {tmp} (проверьте --vna-dir)")
    time.sleep(0.2)
    os.replace(tmp, p)
    print("снято:", p)
    return p


def journal(a, name, s2p, res):
    j = data_dir(a) / "журнал.csv"
    new = not j.exists()
    with open(j, "a", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        if new:
            w.writerow(["время", "образец", "файл", "L, мм", "d, мм", "ε'", "σε'", "tgδ", "σtgδ", "L1−L2, мм", "выбросы"])
        w.writerow([dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), name, Path(s2p).name, a.L, a.d or "",
                    f"{res['eps1']:.4f}", f"{res['eps1_sd']:.4f}", f"{res['tand']:.5f}", f"{res['tand_sd']:.5f}",
                    f"{res['L1_minus_L2_mm']:.3f}", res["excluded"]])


def session(a, ctrl, vna):
    stamp = dt.datetime.now().strftime("%m%d_%H%M")
    ref = None
    if a.empty:
        ref = Path(a.empty)
        print("Пустая пластина-близнец: положите её и нажмите Enter (контроль стыка в начале серии).")
        ctrl.move("OPEN")
        input()
        chk = take(a, ctrl, vna, f"пусто_{stamp}_начало")
        check(ref, chk)
    k = 0
    while True:
        ctrl.move("OPEN")
        name = input("\nОбразец (имя, пусто - конец серии): ").strip()
        if not name:
            break
        d = input(f"  d по b, мм [{a.d or 'без поправки'}]: ").strip()
        a_d = float(d.replace(",", ".")) if d else a.d
        input("  Заложите пластину с образцом и нажмите Enter...")
        p = take(a, ctrl, vna, f"{name}_{stamp}")
        b = argparse.Namespace(**vars(a))
        b.d = a_d
        res = process(p, a.L, a_d, a.eps0, a.empty, cal=a.cal)
        journal(b, name, p, res)
        k += 1
    if ref and k:
        print("Пустая пластина-близнец: положите её и нажмите Enter (контроль в конце серии).")
        input()
        chk = take(a, ctrl, vna, f"пусто_{stamp}_конец")
        check(ref, chk)
    ctrl.move("OPEN")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["state", "open", "close", "stop", "reset", "jog", "sweep", "measure",
                                   "session", "check", "process", "verify"])
    p.add_argument("--std", choices=["thru", "short", "l8", "l4", "line"], default="thru", help="мера для verify")
    p.add_argument("--h", type=float, default=None, help="фактическая глубина кармана меры КЗ, мм")
    p.add_argument("args", nargs="*")
    p.add_argument("--port", default=None, help="COM-порт блока")
    p.add_argument("--vna", default="127.0.0.1:5025", help="адрес:порт SCPI S2VNA")
    p.add_argument("--vna-dir", default=None, help="папка data, как её видит ПК с S2VNA")
    p.add_argument("--data", default=str(HERE / "data"))
    p.add_argument("--L", type=float, default=14.85, help="длина образца, мм")
    p.add_argument("--d", type=float, default=None, help="толщина образца по b, мм (поправка на зазор)")
    p.add_argument("--eps0", type=float, default=None)
    p.add_argument("--empty", default=None, help="s2p пустой пластины (поправка на стенки, эталон стыка)")
    p.add_argument("--cal", choices=["thru0", "faces"], default="faces",
                   help="faces - плоскости на торцах портов (по умолчанию, TRL на пластинах-мерах); thru0 - пустая пластина как Thru нулевой длины")
    p.add_argument("--settle", type=float, default=1.0, help="пауза после закрытия перед развёрткой, с")
    a = p.parse_args()

    if a.cmd == "verify":
        verify(a.args[0], a.std, a.h)
        return
    if a.cmd == "check":
        check(*a.args[:2])
        return
    if a.cmd == "process":
        res = process(Path(a.args[0]), a.L, a.d, a.eps0, a.empty, cal=a.cal)
        journal(a, Path(a.args[0]).stem, a.args[0], res)
        return

    ctrl = Ctrl(a.port)
    if a.cmd == "state":
        print(ctrl.cmd("*IDN?"), "|", ctrl.state(), "|", ctrl.cmd("SENS?"))
    elif a.cmd in ("open", "close"):
        print(ctrl.move(a.cmd.upper()))
    elif a.cmd in ("stop", "reset"):
        print(ctrl.cmd(a.cmd.upper()))
    elif a.cmd == "jog":
        print(ctrl.move(f"JOG {int(a.args[0])}"))
    else:
        vna = VNA(a.vna)
        print("ВАЦ:", vna.idn())
        if a.cmd == "sweep":
            take(a, ctrl, vna, a.args[0])
        elif a.cmd == "measure":
            s2p = take(a, ctrl, vna, a.args[0])
            res = process(s2p, a.L, a.d, a.eps0, a.empty, cal=a.cal)
            journal(a, a.args[0], s2p, res)
        elif a.cmd == "session":
            session(a, ctrl, vna)


if __name__ == "__main__":
    main()
