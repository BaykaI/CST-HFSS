"""Обзор эфира BLE через ESP32-S3 с MicroPython. Разбирает объявления в читаемый вид.
Использование: python ble_scan_host.py COM8 [секунд]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mp_run import run

AD = {0x01: "flags", 0x02: "uuid16", 0x03: "uuid16", 0x06: "uuid128", 0x07: "uuid128", 0x08: "name",
      0x09: "name", 0x0A: "txpwr", 0x16: "svcdata16", 0x19: "appearance", 0xFF: "mfg"}


def parse(adv):
    out = []
    i = 0
    while i + 1 < len(adv):
        n = adv[i]
        if n == 0 or i + 1 + n > len(adv):
            break
        t, v = adv[i + 1], adv[i + 2:i + 1 + n]
        name = AD.get(t, "ad%02x" % t)
        if name == "name":
            out.append("name=%r" % v.decode("utf-8", "replace"))
        elif name == "uuid16":
            out.append("uuid16=" + ",".join("%04x" % int.from_bytes(v[j:j + 2], "little") for j in range(0, len(v), 2)))
        elif name == "uuid128":
            out.append("uuid128=" + ",".join(v[j:j + 16][::-1].hex() for j in range(0, len(v), 16)))
        elif name == "mfg":
            out.append("mfg[%04x]=%s" % (int.from_bytes(v[:2], "little"), v[2:].hex()))
        else:
            out.append("%s=%s" % (name, v.hex()))
        i += 1 + n
    return out


port = sys.argv[1]
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 8
code = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "esp_scan.py"), encoding="utf-8").read()
code = "SCAN_MS = %d\n" % int(secs * 1000) + code
out, err = run(port, code, secs + 15, reset="--reset" in sys.argv)
for line in out.splitlines():
    if line.startswith("DEV "):
        _, addr, atype, rssi, *advs = line.split()
        mac = ":".join(addr[i:i + 2] for i in range(0, 12, 2))
        print("%s  %s  rssi %s" % (mac, "public" if atype == "0" else "random", rssi))
        for a in advs:
            t, h = a.split("=")
            print("      [%s] %s" % ({"0": "ADV_IND", "1": "DIRECT", "2": "SCAN_IND", "3": "NONCONN", "4": "SCAN_RSP"}.get(t, t),
                                      "  ".join(parse(bytes.fromhex(h)))))
    else:
        print(line)
if err.strip():
    print("[stderr]", err)
