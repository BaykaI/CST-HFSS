"""Перечислить сервисы и характеристики устройства BLE через ESP32-S3 с MicroPython.
Использование: python ble_gatt_host.py COM8 c5:01:34:80:3f:6f [public|random]"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mp_run import run

port, mac = sys.argv[1], sys.argv[2].replace(":", "").lower()
atype = 1 if len(sys.argv) > 3 and sys.argv[3] == "random" else 0
here = os.path.dirname(os.path.abspath(__file__))
code = "ADDR_HEX = '%s'\nADDR_TYPE = %d\n" % (mac, atype) + open(os.path.join(here, "esp_gatt.py"), encoding="utf-8").read()
out, err = run(port, code, 90)


def pretty(m):
    h = m.group(1)
    b = bytes.fromhex(h)
    txt = "".join(chr(c) if 32 <= c < 127 else "." for c in b)
    return "val=%s  |%s|" % (h, txt)


print(re.sub(r"val=([0-9a-f]*)", pretty, out))
if err.strip():
    print("[stderr]", err)
