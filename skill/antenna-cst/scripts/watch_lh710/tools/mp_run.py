"""Выполнить файл с кодом на MicroPython через raw REPL и напечатать вывод.
Использование: python mp_run.py COM8 script.py [таймаут_с] [--reset]"""
import sys
import time
import serial


def run(port, code, timeout=30.0, reset=False):
    s = serial.Serial()
    s.port = port
    s.baudrate = 115200
    s.timeout = 0.1
    s.dtr = False
    s.rts = False
    s.open()
    if reset:
        s.rts = True
        time.sleep(0.15)
        s.rts = False
        time.sleep(2.5)
    s.write(b"\r\x03\x03")
    time.sleep(0.3)
    s.write(b"\x01")  # raw REPL
    time.sleep(0.3)
    s.reset_input_buffer()
    data = code.encode("utf-8")
    for i in range(0, len(data), 256):
        s.write(data[i:i + 256])
        time.sleep(0.02)
    s.write(b"\x04")
    buf = b""
    t0 = time.time()
    while time.time() - t0 < timeout:
        buf += s.read(4096)
        if buf.count(b"\x04") >= 2:
            break
    s.write(b"\x02")  # обратно в обычный REPL
    s.close()
    if buf.startswith(b"OK"):
        buf = buf[2:]
    parts = buf.split(b"\x04")
    out = parts[0].decode("utf-8", "replace")
    err = parts[1].decode("utf-8", "replace") if len(parts) > 1 else "(нет завершения, таймаут)"
    return out, err


if __name__ == "__main__":
    port, path = sys.argv[1], sys.argv[2]
    args = [a for a in sys.argv[3:] if not a.startswith("--")]
    tmo = float(args[0]) if args else 30.0
    out, err = run(port, open(path, encoding="utf-8").read(), tmo, "--reset" in sys.argv)
    sys.stdout.write(out)
    if err.strip():
        sys.stdout.write("\n[stderr]\n" + err + "\n")
