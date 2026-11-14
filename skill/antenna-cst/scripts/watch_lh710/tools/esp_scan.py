# Код для MicroPython на ESP32-S3: активный обзор эфира BLE, вывод сырых объявлений.
import bluetooth, time, sys
from binascii import hexlify

print(sys.implementation.version, sys.platform)
ble = bluetooth.BLE()
ble.active(True)
seen = {}


def irq(ev, data):
    if ev == 5:  # _IRQ_SCAN_RESULT
        addr_type, addr, adv_type, rssi, adv = data
        k = bytes(addr)
        e = seen.get(k)
        if e is None:
            e = seen[k] = [addr_type, rssi, {}]
        if rssi > e[1]:
            e[1] = rssi
        e[2][adv_type] = bytes(adv)


ble.irq(irq)
ble.gap_scan(SCAN_MS, 30000, 30000, True)
time.sleep_ms(SCAN_MS + 500)
ble.gap_scan(None)
for k, e in sorted(seen.items(), key=lambda kv: -kv[1][1]):
    print("DEV", hexlify(k).decode(), e[0], e[1],
          " ".join("%d=%s" % (t, hexlify(d).decode()) for t, d in e[2].items()))
print("END", len(seen))
