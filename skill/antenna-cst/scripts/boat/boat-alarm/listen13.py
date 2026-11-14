"""Слушаем узел Meshtastic на COM13 и пишем всё принятое в файл. Только приём."""
import sys, time, datetime as dt, base64
from pubsub import pub
import meshtastic.serial_interface

PORT = sys.argv[1] if len(sys.argv) > 1 else "COM13"
SECS = int(sys.argv[2]) if len(sys.argv) > 2 else 120
LOG = open(sys.argv[3] if len(sys.argv) > 3 else "listen13.log", "a", encoding="utf-8", buffering=1)

def log(*a):
    LOG.write(dt.datetime.now().strftime("%H:%M:%S ") + " ".join(map(str, a)) + "\n")

def on_rx(packet, interface):
    frm = packet.get("from", 0)
    d = packet.get("decoded", {}) or {}
    port = d.get("portnum")
    text = d.get("text", "")
    enc = packet.get("encrypted")
    u = (interface.nodesByNum.get(frm, {}) or {}).get("user", {}) or {}
    log(f"RX from !{frm:08x} ({u.get('longName','?')}) port={port} id={packet.get('id')} snr={packet.get('rxSnr')} rssi={packet.get('rxRssi')} "
        f"hopStart={packet.get('hopStart')} hopLimit={packet.get('hopLimit')} ch={packet.get('channel')} "
        f"{'TEXT: ' + text if text else ''}{' ENC len=' + str(len(base64.b64decode(enc)) if isinstance(enc, str) else len(enc)) if enc else ''}")
    if port == "NODEINFO_APP":
        log("   nodeinfo:", d.get("user"))

pub.subscribe(on_rx, "meshtastic.receive")
i = meshtastic.serial_interface.SerialInterface(PORT)
i.localNode.waitForConfig()
log(f"== LISTEN {PORT} {SECS}s, my node !{i.myInfo.my_node_num:08x}")
t0 = time.time()
while time.time() - t0 < SECS:
    time.sleep(1)
log("== DONE")
i.close()
