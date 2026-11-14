#!/usr/bin/env python3
"""wbmp host tool: flash STM32 over Wi-Fi through the wbmp probe (GDB RSP).

    python wbmp.py find
    python wbmp.py info
    python wbmp.py flash firmware.elf|.hex|.bin [--addr 0x08000000] [--no-verify] [--halt]
    python wbmp.py erase
    python wbmp.py reset [--halt]
    python wbmp.py read 0x08000000 0x1000 dump.bin
    python wbmp.py mon "speed 0"
    python wbmp.py watch build/firmware.elf   (re-flash automatically after every build)
    python wbmp.py ota ../target/wbmp-ota.bin   (update the probe itself over Wi-Fi)

The probe is found by UDP broadcast unless --host is given (or WBMP_HOST is set).
Only the standard library is used.
"""
import argparse
import os
import re
import socket
import struct
import sys
import time
import xml.etree.ElementTree as ET

GDB_PORT = 2345
DISCOVERY_PORT = 2346


# ---------------------------------------------------------------- discovery

def find_probes(timeout=1.5):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    s.settimeout(0.3)
    found = {}
    t_end = time.time() + timeout
    while time.time() < t_end:
        try:
            s.sendto(b"wbmp?", ("255.255.255.255", DISCOVERY_PORT))
        except OSError:
            pass
        try:
            while True:
                data, addr = s.recvfrom(128)
                parts = data.decode(errors="replace").split()
                if len(parts) >= 3 and parts[0] == "wbmp":
                    found[parts[1]] = int(parts[2])
        except socket.timeout:
            pass
    return found or scan_subnets()


def local_ipv4():
    ips = set()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        ips.add(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    return [ip for ip in ips if not ip.startswith(("127.", "169.254."))]


def scan_subnets(timeout=0.4):
    """Fallback when the firewall eats UDP replies: probe TCP :2345 on each local /24."""
    from concurrent.futures import ThreadPoolExecutor

    def probe(ip):
        try:
            with socket.create_connection((ip, GDB_PORT), timeout=timeout):
                return ip
        except OSError:
            return None

    hosts = []
    for ip in local_ipv4():
        base = ip.rsplit(".", 1)[0]
        hosts += ["%s.%d" % (base, i) for i in range(1, 255) if "%s.%d" % (base, i) != ip]
    with ThreadPoolExecutor(128) as ex:
        return {ip: GDB_PORT for ip in ex.map(probe, hosts) if ip}


# ---------------------------------------------------------------- RSP client

class RspError(Exception):
    pass


class Rsp:
    def __init__(self, host, port=GDB_PORT, timeout=30.0):
        self.sock = socket.create_connection((host, port), timeout=10)
        self.sock.settimeout(timeout)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.buf = b""
        self.noack = False
        self.packet_size = 0x400
        self.console = []
        feat = self.cmd(b"qSupported:multiprocess-;xmlRegisters=arm")
        m = re.search(rb"PacketSize=([0-9a-fA-F]+)", feat)
        if m:
            self.packet_size = int(m.group(1), 16)
        if b"QStartNoAckMode+" in feat and self.cmd(b"QStartNoAckMode") == b"OK":
            self.noack = True

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass

    def _byte(self):
        if not self.buf:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise RspError("connection closed by probe")
            self.buf = chunk
        b, self.buf = self.buf[0], self.buf[1:]
        return b

    @staticmethod
    def _escape(data):
        out = bytearray()
        for b in data:
            if b in (0x23, 0x24, 0x7D, 0x2A):
                out += bytes((0x7D, b ^ 0x20))
            else:
                out.append(b)
        return bytes(out)

    def send(self, payload):
        csum = sum(payload) & 0xFF
        frame = b"$" + payload + b"#%02x" % csum
        self.sock.sendall(frame)
        if not self.noack:
            while True:
                c = self._byte()
                if c == ord("+"):
                    break
                if c == ord("-"):
                    self.sock.sendall(frame)

    def recv(self):
        while True:
            while self._byte() != ord("$"):
                pass
            data = bytearray()
            while True:
                c = self._byte()
                if c == ord("#"):
                    break
                if c == 0x7D:
                    data.append(self._byte() ^ 0x20)
                else:
                    data.append(c)
            self._byte()
            self._byte()
            if not self.noack:
                self.sock.sendall(b"+")
            data = bytes(data)
            if data.startswith(b"O") and data != b"OK" and re.fullmatch(rb"O([0-9a-fA-F]{2})+", data):
                text = bytes.fromhex(data[1:].decode()).decode(errors="replace")
                self.console.append(text)
                continue
            return data

    def cmd(self, payload, raw=False):
        self.send(payload if raw else payload)
        return self.recv()

    def ok(self, payload, what):
        r = self.cmd(payload)
        if r != b"OK":
            raise RspError("%s failed: %r" % (what, r))

    def monitor(self, text):
        self.console = []
        r = self.cmd(b"qRcmd," + text.encode().hex().encode())
        if r != b"OK":
            raise RspError("monitor %s: %r" % (text, r))
        return "".join(self.console)

    def xfer(self, obj, annex=""):
        out = b""
        off = 0
        while True:
            r = self.cmd(b"qXfer:%s:read:%s:%x,%x" % (obj.encode(), annex.encode(), off, 0x800))
            if not r or r[:1] not in b"ml":
                raise RspError("qXfer %s: %r" % (obj, r))
            out += r[1:]
            off += len(r) - 1
            if r[:1] == b"l":
                return out

    def read_mem(self, addr, length):
        out = bytearray()
        step = max(64, self.packet_size // 2 - 16)
        while length:
            n = min(step, length)
            r = self.cmd(b"m%x,%x" % (addr, n))
            if r.startswith(b"E") and len(r) == 3:
                raise RspError("read @0x%08x: %r" % (addr, r))
            out += bytes.fromhex(r.decode())
            addr += n
            length -= n
        return bytes(out)

    def crc(self, addr, length):
        r = self.cmd(b"qCRC:%x,%x" % (addr, length))
        if not r.startswith(b"C"):
            raise RspError("qCRC: %r" % r)
        return int(r[1:], 16)


def gdb_crc32(data, crc=0xFFFFFFFF):
    for b in data:
        crc ^= b << 24
        for _ in range(8):
            crc = ((crc << 1) ^ 0x04C11DB7) & 0xFFFFFFFF if crc & 0x80000000 else (crc << 1) & 0xFFFFFFFF
    return crc


# ---------------------------------------------------------------- image loading

def load_elf(data):
    if data[4] != 1:
        raise ValueError("only 32-bit ELF supported")
    e = "<" if data[5] == 1 else ">"
    phoff, = struct.unpack_from(e + "I", data, 0x1C)
    phentsize, phnum = struct.unpack_from(e + "HH", data, 0x2A)
    segs = []
    for i in range(phnum):
        p_type, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_flags, p_align = struct.unpack_from(
            e + "8I", data, phoff + i * phentsize)
        if p_type == 1 and p_filesz:
            segs.append((p_paddr, data[p_offset:p_offset + p_filesz]))
    return segs


def load_hex(text):
    segs = {}
    base = 0
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith(":"):
            continue
        rec = bytes.fromhex(line[1:])
        n, addr, typ = rec[0], (rec[1] << 8) | rec[2], rec[3]
        payload = rec[4:4 + n]
        if typ == 0:
            segs[base + addr] = payload
        elif typ == 2:
            base = int.from_bytes(payload, "big") << 4
        elif typ == 4:
            base = int.from_bytes(payload, "big") << 16
        elif typ == 1:
            break
    out = []
    for a in sorted(segs):
        if out and out[-1][0] + len(out[-1][1]) == a:
            out[-1] = (out[-1][0], out[-1][1] + segs[a])
        else:
            out.append((a, segs[a]))
    return out


def load_image(path, addr):
    raw = open(path, "rb").read()
    if raw[:4] == b"\x7fELF":
        return load_elf(raw)
    if path.lower().endswith((".hex", ".ihex")):
        return load_hex(raw.decode())
    return [(addr, raw)]


def flash_blocks(memmap_xml):
    root = ET.fromstring(memmap_xml)
    blocks = []
    for m in root.findall("memory"):
        if m.get("type") != "flash":
            continue
        start, length = int(m.get("start"), 0), int(m.get("length"), 0)
        bs = int(m.find("property").text, 0)
        blocks += [(a, bs) for a in range(start, start + length, bs)]
    return blocks


# ---------------------------------------------------------------- commands

def resolve_host(args):
    """--host, $WBMP_HOST, wbmp.local (mDNS), then LAN discovery."""
    host = args.host or os.environ.get("WBMP_HOST")
    if host:
        return host
    try:
        return socket.gethostbyname("wbmp.local")
    except OSError:
        pass
    probes = find_probes()
    if not probes:
        sys.exit("probe not found (wbmp.local, UDP broadcast, LAN scan); use --host <ip>")
    return next(iter(probes))


def connect(args):
    host = args.host or os.environ.get("WBMP_HOST")
    port = GDB_PORT
    if not host:
        try:
            host = socket.gethostbyname("wbmp.local")
        except OSError:
            host = None
    if not host:
        probes = find_probes()
        if not probes:
            sys.exit("probe not found (no reply to UDP broadcast); use --host <ip>")
        host, port = next(iter(probes.items()))
        print("probe: %s:%d" % (host, port))
    r = Rsp(host, port)
    if args.speed is not None:
        r.monitor("speed %d" % args.speed)
    return r


def cmd_flash(args):
    segs = load_image(args.file, int(args.addr, 0))
    total = sum(len(d) for _, d in segs)
    r = connect(args)
    try:
        print(r.monitor("info").rstrip())
        blocks = flash_blocks(r.xfer("memory-map"))
        if not blocks:
            raise RspError("target has no programmable flash (unknown chip?)")
        to_erase = sorted({(a, s) for a, s in blocks for sa, d in segs if a < sa + len(d) and a + s > sa})
        lo, hi = blocks[0][0], blocks[-1][0] + blocks[-1][1]
        for a, d in segs:
            if a < lo or a + len(d) > hi:
                raise RspError("segment 0x%08x+%d is outside flash 0x%08x..0x%08x" % (a, len(d), lo, hi))
        t0 = time.time()
        print("erase: %d blocks, %d bytes" % (len(to_erase), sum(s for _, s in to_erase)))
        # Merge adjacent blocks to reduce round-trips.
        runs = []
        for a, s in to_erase:
            if runs and runs[-1][0] + runs[-1][1] == a:
                runs[-1][1] += s
            else:
                runs.append([a, s])
        for a, s in runs:
            r.ok(b"vFlashErase:%x,%x" % (a, s), "erase 0x%08x" % a)
        t1 = time.time()
        chunk = r.packet_size - 64
        done = 0
        for a, d in segs:
            off = 0
            while off < len(d):
                piece = d[off:off + chunk]
                # Shrink so the escaped packet fits.
                esc = Rsp._escape(piece)
                while len(esc) > chunk:
                    piece = piece[:len(piece) * 3 // 4]
                    esc = Rsp._escape(piece)
                r.ok(b"vFlashWrite:%x:" % (a + off) + esc, "write 0x%08x" % (a + off))
                off += len(piece)
                done += len(piece)
                sys.stdout.write("\rwrite: %d/%d bytes (%d%%)" % (done, total, done * 100 // total))
                sys.stdout.flush()
        r.ok(b"vFlashDone", "flash done")
        t2 = time.time()
        print("\rwrite: %d bytes in %.1f s (%.1f KiB/s), erase %.1f s" % (
            total, t2 - t1, total / 1024 / max(t2 - t1, 1e-3), t1 - t0))
        if not args.no_verify:
            for a, d in segs:
                got = r.crc(a, len(d))
                if got != gdb_crc32(d):
                    raise RspError("verify FAILED at 0x%08x (crc %08x != %08x)" % (a, got, gdb_crc32(d)))
            print("verify: OK (%.1f s)" % (time.time() - t2))
        print(r.monitor("reset halt" if args.halt else "reset").rstrip())
        if not args.halt:
            detach(r)
    finally:
        r.close()


def detach(r):
    try:
        r.send(b"D")
        r.recv()
    except (RspError, OSError):
        pass


def http_json(host, path, body=None, timeout=300):
    import json
    import urllib.request
    req = urllib.request.Request("http://%s%s" % (host, path), data=body, method="POST" if body is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def http_flash(host, path, bin_addr, run=True):
    """Flash through the web API (RAM loader, keeps a copy on the probe for the BOOT button)."""
    info = http_json(host, "/api/info", timeout=15)
    if not info.get("connected"):
        raise RspError("target not connected: %s" % info.get("error", "no power?"))
    if not info.get("supported"):
        raise RspError("no flash driver for %s" % info.get("chip"))
    lo, hi = info["flash_start"], info["flash_end"]
    segs = [(a, d) for a, d in load_image(path, bin_addr) if lo <= a < hi]
    if not segs:
        raise RspError("nothing to write into flash 0x%08x..0x%08x" % (lo, hi))
    start = min(a for a, _ in segs)
    end = max(a + len(d) for a, d in segs)
    if end > hi:
        raise RspError("image ends at 0x%08x, flash ends at 0x%08x" % (end, hi))
    img = bytearray(b"\xff" * (end - start))
    for a, d in segs:
        img[a - start:a - start + len(d)] = d
    t0 = time.time()
    r = http_json(host, "/api/flash?addr=0x%08x" % start, bytes(img))
    if not r.get("ok"):
        raise RspError(r.get("error") or "verify %s" % r.get("verify"))
    if run:
        rr = http_json(host, "/api/reset", b"")
        if not rr.get("ok"):
            raise RspError("reset: %s" % rr.get("error"))
    return len(img), start, time.time() - t0


def cmd_watch(args):
    host = resolve_host(args)
    bin_addr = int(args.addr, 0)
    print("watching %s -> http://%s (Ctrl+C to stop)" % (args.file, host))
    last = None
    while True:
        try:
            st = os.stat(args.file)
            sig = (st.st_mtime_ns, st.st_size)
        except OSError:
            sig = None
        if sig and sig != last:
            # Wait until the linker has finished writing the file.
            time.sleep(0.4)
            try:
                st2 = os.stat(args.file)
                if (st2.st_mtime_ns, st2.st_size) != sig:
                    continue
            except OSError:
                continue
            if last is not None or args.now:
                stamp = time.strftime("%H:%M:%S")
                try:
                    n, a, dt = http_flash(host, args.file, bin_addr, run=not args.halt)
                    print("[%s] flashed %d bytes @0x%08x in %.1f s" % (stamp, n, a, dt))
                except (RspError, OSError, ValueError) as e:
                    print("[%s] FAILED: %s" % (stamp, e))
            last = sig
        time.sleep(0.5)


def cmd_ota(args):
    import urllib.request
    import json
    host = args.host or os.environ.get("WBMP_HOST") or next(iter(find_probes()), None)
    if not host:
        sys.exit("probe not found; use --host <ip>")
    data = open(args.file, "rb").read()
    if data[:1] != b"\xe9":
        sys.exit("not an ESP app image (build with build.ps1 -Ota)")
    print("uploading %d bytes to http://%s/api/ota ..." % (len(data), host))
    req = urllib.request.Request("http://%s/api/ota" % host, data=data, method="POST",
                                 headers={"Content-Type": "application/octet-stream"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        r = json.loads(resp.read())
    if not r.get("ok"):
        sys.exit("OTA failed: %s" % r.get("error"))
    print("OK: %d bytes in %.1f s -> %s, probe is rebooting" % (r["bytes"], r["ms"] / 1000, r["slot"]))


def cmd_simple(args):
    r = connect(args)
    try:
        if args.cmd == "info":
            print(r.monitor("info").rstrip())
        elif args.cmd == "erase":
            print(r.monitor("erase_mass").rstrip())
        elif args.cmd == "reset":
            print(r.monitor("reset halt" if args.halt else "reset").rstrip())
        elif args.cmd == "mon":
            print(r.monitor(" ".join(args.text)).rstrip())
        elif args.cmd == "read":
            data = r.read_mem(int(args.addr, 0), int(args.length, 0))
            open(args.out, "wb").write(data)
            print("read %d bytes -> %s" % (len(data), args.out))
    finally:
        if not getattr(args, "halt", False) and args.cmd != "mon":
            detach(r)
        r.close()


def main():
    ap = argparse.ArgumentParser(description="wbmp wireless SWD probe tool")
    ap.add_argument("--host", help="probe IP (default: UDP discovery or $WBMP_HOST)")
    ap.add_argument("--speed", type=int, default=None,
                    help="SWD delay loops per half clock (probe default 2 = ~3.4 MHz; 0 = ~4.9 MHz; larger = slower)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("find", help="list probes on the LAN")
    p = sub.add_parser("flash", help="program .elf/.hex/.bin, verify, reset")
    p.add_argument("file")
    p.add_argument("--addr", default="0x08000000", help="load address for .bin")
    p.add_argument("--no-verify", action="store_true")
    p.add_argument("--halt", action="store_true", help="leave the core halted after reset")
    sub.add_parser("info", help="target information")
    sub.add_parser("erase", help="mass erase")
    p = sub.add_parser("reset")
    p.add_argument("--halt", action="store_true")
    p = sub.add_parser("read", help="dump memory")
    p.add_argument("addr")
    p.add_argument("length")
    p.add_argument("out")
    p = sub.add_parser("watch", help="re-flash automatically whenever the file changes")
    p.add_argument("file")
    p.add_argument("--addr", default="0x08000000", help="load address for .bin")
    p.add_argument("--now", action="store_true", help="also flash once at start")
    p.add_argument("--halt", action="store_true", help="do not start the program after flashing")
    p = sub.add_parser("ota", help="update the probe firmware over Wi-Fi")
    p.add_argument("file")
    p = sub.add_parser("mon", help="raw monitor command")
    p.add_argument("text", nargs="+")
    args = ap.parse_args()

    try:
        if args.cmd == "find":
            probes = find_probes()
            for h, p in probes.items():
                print("%s:%d" % (h, p))
            if not probes:
                print("no probes found")
        elif args.cmd == "flash":
            cmd_flash(args)
        elif args.cmd == "watch":
            try:
                cmd_watch(args)
            except KeyboardInterrupt:
                pass
        elif args.cmd == "ota":
            cmd_ota(args)
        else:
            cmd_simple(args)
    except (RspError, OSError, ValueError) as e:
        sys.exit("error: %s" % e)


if __name__ == "__main__":
    main()
