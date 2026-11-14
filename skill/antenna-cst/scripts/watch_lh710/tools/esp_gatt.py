# Код для MicroPython на ESP32-S3: подключиться к устройству BLE, перечислить сервисы
# и характеристики, прочитать читаемые значения. Только чтение.
import bluetooth, time
from binascii import hexlify, unhexlify

ADDR = unhexlify(ADDR_HEX)
ble = bluetooth.BLE()
ble.active(True)
st = {"conn": None, "done": False, "svcs": [], "chars": [], "val": None, "status": None, "disc": False}


def irq(ev, d):
    if ev == 7:  # connect
        st["conn"] = d[0]
    elif ev == 8:  # disconnect
        st["disc"] = True
        st["done"] = True
    elif ev == 9:  # service result
        st["svcs"].append((d[1], d[2], str(d[3])))
    elif ev == 10:
        st["done"] = True
    elif ev == 11:  # characteristic result: conn, end_handle, value_handle, props, uuid
        st["chars"].append((d[2], d[3], str(d[4])))
    elif ev == 12:
        st["done"] = True
    elif ev == 15:  # read result
        st["val"] = bytes(d[2])
    elif ev == 16:  # read done
        st["status"] = d[2]
        st["done"] = True
    elif ev == 21:  # mtu
        print("MTU", d[1])


def wait(ms):
    t0 = time.ticks_ms()
    while not st["done"] and time.ticks_diff(time.ticks_ms(), t0) < ms:
        time.sleep_ms(10)
    ok = st["done"]
    st["done"] = False
    return ok


ble.irq(irq)
ble.gap_connect(ADDR_TYPE, ADDR, 5000)
t0 = time.ticks_ms()
while st["conn"] is None and time.ticks_diff(time.ticks_ms(), t0) < 8000:
    time.sleep_ms(20)
if st["conn"] is None:
    print("CONNECT FAILED")
else:
    c = st["conn"]
    print("CONNECTED", c)
    time.sleep_ms(300)
    ble.gattc_discover_services(c)
    wait(8000)
    for s, e, u in st["svcs"]:
        if st["disc"]:
            break
        print("SVC", s, e, u)
        st["chars"] = []
        ble.gattc_discover_characteristics(c, s, e)
        wait(8000)
        for vh, props, cu in st["chars"]:
            line = "  CHR h=%d props=0x%02x %s" % (vh, props, cu)
            if props & 0x02 and not st["disc"]:
                st["val"] = None
                st["status"] = None
                try:
                    ble.gattc_read(c, vh)
                    wait(3000)
                    if st["val"] is not None:
                        line += " val=" + hexlify(st["val"]).decode()
                    else:
                        line += " read_status=%s" % st["status"]
                except Exception as ex:
                    line += " read_err=%r" % ex
            print(line)
    if not st["disc"]:
        ble.gap_disconnect(c)
        wait(2000)
    print("DISCONNECTED" if st["disc"] else "END")
