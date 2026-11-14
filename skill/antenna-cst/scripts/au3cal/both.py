# -*- coding: utf-8 -*-
"""both.py [секунд] [0|1|2] — одновременно плата CC и DM3068. Без диапазона плата остаётся как есть."""
import sys, time, queue, statistics, threading, pyvisa
import sys as _s; _s.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r'C:\Git\PM-CC\pc_app')
from cc_link import CCLink, Sample, find_ports, is_board_port, RANGE_SHORT
from cc_calibrate import raw_current
secs = float(sys.argv[1]) if len(sys.argv) > 1 else 5.0
rng = int(sys.argv[2]) if len(sys.argv) > 2 else None
rm = pyvisa.ResourceManager('@py')
d = rm.open_resource('USB0::6833::3220::DM3O264101560::0::INSTR'); d.timeout = 10000
d.read_termination = d.write_termination = '\n'
d.write('*CLS'); d.write(':MEASure:CURRent:DC AUTO'); d.write(':RATE:CURRent:DC M'); time.sleep(1.0)
link = CCLink([p.device for p in find_ports() if is_board_port(p)][0]); link.open()
if rng is not None:
    link.set_range(rng)
time.sleep(1.2)
while not link.messages.empty(): link.messages.get_nowait()
board, ref, stop = [], [], threading.Event()
def reader():
    while not stop.is_set():
        try: m = link.messages.get(timeout=0.1)
        except queue.Empty: continue
        if isinstance(m, Sample) and m.valid: board.append((m.current_a, m.vpwr_v, m.range_id, raw_current(m.code, m.range_id)))
threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < secs:
    try: ref.append(float(d.query(':MEAS:CURR:DC?')))
    except Exception as e: print('dmm:', e); time.sleep(0.5)
stop.set()
if rng is not None:
    link.set_range(2); time.sleep(0.3)
link.close()
ib = statistics.mean(b[0] for b in board); vb = statistics.mean(b[1] for b in board); raw = statistics.mean(b[3] for b in board)
rngs = [RANGE_SHORT[r] for r in sorted({b[2] for b in board})]
print(f'плата : {ib*1e3:.4f} мА (кал.)  {raw*1e3:.4f} мА (по номиналам)  ±{statistics.pstdev(b[0] for b in board)*1e6:.1f} мкА  {len(board)} выб. {rngs}  Vpwr {vb:.2f} В')
if ref:
    ir = statistics.mean(ref)
    print(f'DM3068: {ir*1e3:.4f} мА  ±{statistics.pstdev(ref)*1e6:.1f} мкА  {len(ref)} отсч.  предел {d.query(":MEAS:CURR:DC:RANG?").strip()}')
    if abs(ir) > 1e-6:
        print(f'плата-эталон = {(ib-ir)*1e6:+.1f} мкА ({(ib-ir)/ir*100:+.3f} %)   кал./эталон {ib/ir:.5f}   ном./эталон {raw/ir:.5f}   R петли {vb/abs(ir):.1f} Ом')
d.close()
