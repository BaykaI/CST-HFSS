# -*- coding: utf-8 -*-
"""Чтение тока с Rigol DM3068 по USB (pyvisa-py + WinUSB).
Запуск:  python dmm.py            — живые отсчёты раз в 0,5 с, Ctrl+C для выхода
         python dmm.py 10         — 10 отсчётов, в конце среднее и размах
         python dmm.py 10 log.csv — то же + дописать в CSV (время, мА)
"""
import sys, time, statistics, pyvisa

ADDR = 'USB0::6833::3220::DM3O264101560::0::INSTR'
RANGE_20MA = 2   # индексы DCI у DM3068: 0=200мкА 1=2мА 2=20мА 3=200мА 4=2А 5=10А

def open_dmm():
    rm = pyvisa.ResourceManager('@py')
    d = rm.open_resource(ADDR)
    d.timeout = 8000
    d.read_termination = d.write_termination = '\n'
    d.write(f':MEAS:CURR:DC {RANGE_20MA}')
    return d

def read_ma(d):
    return float(d.query(':MEAS:CURR:DC?')) * 1000.0

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    log = sys.argv[2] if len(sys.argv) > 2 else None
    d = open_dmm()
    vals = []
    try:
        i = 0
        while n == 0 or i < n:
            v = read_ma(d); i += 1; vals.append(v)
            print(f'{i:4d}: {v:+10.5f} mA', flush=True)
            if log:
                with open(log, 'a', encoding='utf-8') as f:
                    f.write(f'{time.strftime("%Y-%m-%d %H:%M:%S")};{v:.6f}\n')
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    if len(vals) > 1:
        print(f'mean {statistics.mean(vals):+.5f} mA  sd {statistics.stdev(vals):.5f}  '
              f'min {min(vals):+.5f}  max {max(vals):+.5f}')
    d.close()
