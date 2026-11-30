# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""Direct player-to-player connection for online play (standard library only).

How it connects without accounts or router changes:
  * each computer asks a public STUN server "what address do I look like from outside?" (UDP, nothing else is sent)
  * the two sides swap a short invite code and reply code (any chat app will do)
  * both then send small packets at each other, which makes their routers let the traffic through ("hole punching")
Messages are sent reliably (numbered, acknowledged, resent) in pieces small enough for any network.
"""
import base64, json, os, random, socket, struct, zlib
from webshim import threading, time

STUN = [("stun.l.google.com", 19302), ("stun1.l.google.com", 19302), ("stun.cloudflare.com", 3478),
        ("stun2.l.google.com", 19302)]
PROTO = 1
CHUNK = 900
RTO = 0.35
DEAD_AFTER = 18.0
_ALPHA = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"        # no 0/O/1/I so codes survive being read out


def stun_addr(sock, servers=STUN, timeout=1.2):
    """Our address as the outside world sees it, using this socket (so the router's mapping is the one we will use)."""
    for host, port in servers:
        try:
            ip = socket.gethostbyname(host)
        except OSError:
            continue
        tid = os.urandom(12)
        req = struct.pack("!HHI", 0x0001, 0, 0x2112A442) + tid
        old = sock.gettimeout()
        try:
            sock.settimeout(timeout)
            sock.sendto(req, (ip, port))
            end = time.time() + timeout
            while time.time() < end:
                try:
                    data, _ = sock.recvfrom(2048)
                except socket.timeout:
                    break
                if len(data) < 20 or data[8:20] != tid:
                    continue
                i = 20
                while i + 4 <= len(data):
                    at, al = struct.unpack("!HH", data[i:i + 4])
                    v = data[i + 4:i + 4 + al]
                    if at == 0x0020 and al >= 8 and v[1] == 1:        # XOR-MAPPED-ADDRESS, IPv4
                        port_ = struct.unpack("!H", v[2:4])[0] ^ 0x2112
                        ip_ = bytes(a ^ b for a, b in zip(v[4:8], struct.pack("!I", 0x2112A442)))
                        return socket.inet_ntoa(ip_), port_
                    if at == 0x0001 and al >= 8 and v[1] == 1:        # MAPPED-ADDRESS
                        return socket.inet_ntoa(v[4:8]), struct.unpack("!H", v[2:4])[0]
                    i += 4 + al + (-al % 4)
        except OSError:
            pass
        finally:
            try:
                sock.settimeout(old)
            except OSError:
                pass
    return None


def public_ip_http(timeout=3.0):
    """Fallback when no STUN answer comes back: ask a web page for our outside IP address."""
    import urllib.request
    for u in ("https://api.ipify.org", "https://ifconfig.me/ip", "https://icanhazip.com"):
        try:
            ip = urllib.request.urlopen(u, timeout=timeout).read().decode().strip()
            socket.inet_aton(ip)
            return ip
        except Exception:
            continue
    return None


def local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


# ---------------------------------------------------------------- invite / reply codes
def _pack(kind, token, cands, name=""):
    b = bytes([PROTO, kind]) + token + bytes([len(cands)])
    for ip, port in cands:
        b += socket.inet_aton(ip) + struct.pack("!H", port)
    nm = name.encode("utf-8")[:20]
    b += bytes([len(nm)]) + nm
    b += struct.pack("!H", zlib.crc32(b) & 0xFFFF)
    return b


def encode(kind, token, cands, name=""):
    raw = _pack(kind, token, cands, name)
    n = int.from_bytes(raw, "big")
    out = ""
    for _ in range((len(raw) * 8 + 4) // 5):
        out = _ALPHA[n & 31] + out
        n >>= 5
    out = "%02d" % len(raw) + out
    return "-".join(out[i:i + 5] for i in range(0, len(out), 5))


def decode(code):
    s = "".join(ch for ch in code.upper() if ch.isalnum())
    try:
        ln = int(s[:2])
        body = s[2:]
        n = 0
        for ch in body:
            n = (n << 5) | _ALPHA.index(ch)
        raw = n.to_bytes(ln, "big") if n.bit_length() <= ln * 8 else None
        if raw is None or len(raw) < 6:
            return None
        crc = struct.unpack("!H", raw[-2:])[0]
        if (zlib.crc32(raw[:-2]) & 0xFFFF) != crc:
            return None
        proto, kind = raw[0], raw[1]
        token = raw[2:10]
        k = raw[10]
        cands, i = [], 11
        for _ in range(k):
            cands.append((socket.inet_ntoa(raw[i:i + 4]), struct.unpack("!H", raw[i + 4:i + 6])[0]))
            i += 6
        nl = raw[i]
        name = raw[i + 1:i + 1 + nl].decode("utf-8", "replace")
        return {"proto": proto, "kind": kind, "token": token, "cands": cands, "name": name}
    except Exception:
        return None


# ---------------------------------------------------------------- a reliable link to one other computer
class Link:
    """One peer. Messages are python dicts (JSON); delivery is reliable and in order."""

    def __init__(self, node, token, cands):
        self.node, self.token, self.cands = node, token, list(cands)
        self.addr = None                   # the address that works, once found
        self.state = "punching"            # punching -> up -> down
        self.next_id = 1                   # outgoing message id
        self.out = {}                      # (msg, idx) -> [packet, last_sent, tries]
        self.in_next = 1
        self.in_parts = {}                 # msg -> {idx: bytes}, total
        self.in_ready = {}                 # msg -> payload awaiting order
        self.inbox = []
        self.last_heard = time.time()
        self.created = time.time()
        self.lock = threading.Lock()
        self.name = ""
        self.meta = {}
        self.rtt = None

    # ---- sending
    def send(self, obj):
        data = json.dumps(obj, separators=(",", ":")).encode("utf-8")
        data = (b"\x01" + zlib.compress(data, 6)) if len(data) > 200 else (b"\x00" + data)
        parts = [data[i:i + CHUNK] for i in range(0, len(data), CHUNK)] or [b""]
        with self.lock:
            mid = self.next_id
            self.next_id += 1
            for i, p in enumerate(parts):
                pkt = b"D" + self.token + struct.pack("!IHH", mid, i, len(parts)) + p
                self.out[(mid, i)] = [pkt, 0.0, 0]
        self.node.wake()

    def _raw(self, pkt, addr=None):
        for a in ([addr] if addr else (self.cands if self.addr is None else [self.addr])):
            self.node.sendto(pkt, a)

    # ---- the pump (called by the node's thread)
    def tick(self, now):
        if self.state == "down":
            return
        if self.state == "punching":
            if now - self.created > 45:
                self.state = "down"
                return
            if now - self.meta.get("hello", 0) > 0.25:
                self.meta["hello"] = now
                self._raw(b"H" + self.token + struct.pack("!d", now))
            return
        if now - self.last_heard > DEAD_AFTER:
            self.state = "down"
            return
        if now - self.meta.get("ka", 0) > 2.0:
            self.meta["ka"] = now
            self._raw(b"K" + self.token + struct.pack("!d", now))
        with self.lock:
            for k, v in list(self.out.items()):
                if now - v[1] >= RTO * min(1 + v[2] * 0.5, 4):
                    v[1] = now
                    v[2] += 1
                    self._raw(v[0])

    # ---- receiving
    def got(self, kind, body, addr, now):
        self.last_heard = now
        if kind == b"H":
            if self.state == "punching":
                self.addr = addr
                self.state = "up"
                self.meta["ka"] = 0
            self.node.sendto(b"A" + self.token + body, addr)         # "I hear you" (also finishes the other side's punch)
            return
        if kind == b"A":
            if self.state == "punching":
                self.addr = addr
                self.state = "up"
            try:
                self.rtt = max(0.0, time.time() - struct.unpack("!d", body[:8])[0])
            except Exception:
                pass
            return
        if self.state != "up":
            self.addr = addr
            self.state = "up"
        if kind == b"K":
            self.node.sendto(b"A" + self.token + body, addr)
            return
        if kind == b"X":                                             # ack: body = id, idx
            mid, idx = struct.unpack("!IH", body[:6])
            with self.lock:
                self.out.pop((mid, idx), None)
            return
        if kind == b"D":
            mid, idx, tot = struct.unpack("!IHH", body[:8])
            self.node.sendto(b"X" + self.token + struct.pack("!IH", mid, idx), addr)
            if mid < self.in_next:
                return
            ent = self.in_parts.setdefault(mid, {})
            ent[idx] = body[8:]
            if len(ent) == tot:
                payload = b"".join(ent[i] for i in range(tot))
                payload = zlib.decompress(payload[1:]) if payload[:1] == b"\x01" else payload[1:]
                del self.in_parts[mid]
                self.in_ready[mid] = payload
                while self.in_next in self.in_ready:
                    pl = self.in_ready.pop(self.in_next)
                    self.in_next += 1
                    try:
                        self.inbox.append(json.loads(pl.decode("utf-8")))
                    except Exception:
                        pass

    def recv(self):
        out, self.inbox = self.inbox, []
        return out

    def up(self):
        return self.state == "up"

    def close(self):
        if self.state == "up":
            try:
                for _ in range(3):
                    self._raw(b"Q" + self.token)
            except Exception:
                pass
        self.state = "down"

    def pending(self):
        with self.lock:
            return len(self.out)


class Node:
    """The one UDP socket of this computer plus the thread that runs all its links."""

    def __init__(self, port=0, bind="0.0.0.0", stun=True, drop=0.0):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((bind, port))
        self.port = self.sock.getsockname()[1]
        self.links = {}                  # token -> Link
        self.drop = drop                 # for tests: chance of losing a packet
        self.lock = threading.Lock()
        self.run = True
        self.ev = threading.Event()
        self.public = stun_addr(self.sock) if stun else None
        self.guessed = False
        if stun and not self.public:                 # no STUN answer: most routers keep our port number, so guess it
            ip = public_ip_http()
            if ip:
                self.public, self.guessed = (ip, self.port), True
        self.local = (local_ip(), self.port)
        self.sock.settimeout(0.05)
        self.th = threading.Thread(target=self._loop, daemon=True)
        self.th.start()

    def candidates(self):
        c = []
        if self.public:
            c.append(self.public)
        if self.local not in c:
            c.append(self.local)
        return c

    def sendto(self, pkt, addr):
        if self.drop and random.random() < self.drop:
            return
        try:
            self.sock.sendto(pkt, addr)
        except OSError:
            pass

    def wake(self):
        self.ev.set()

    def add(self, token, cands):
        lk = Link(self, token, cands)
        with self.lock:
            self.links[token] = lk
        return lk

    def remove(self, token):
        with self.lock:
            lk = self.links.pop(token, None)
        if lk:
            lk.close()

    def _loop(self):
        while self.run:
            try:
                data, addr = self.sock.recvfrom(4096)
                if self.drop and random.random() < self.drop:
                    data = None
            except socket.timeout:
                data = None
            except OSError:
                if not self.run:
                    return
                time.sleep(0.05)
                data = None
            now = time.time()
            if data and len(data) >= 9:
                kind, token, body = data[0:1], data[1:9], data[9:]
                with self.lock:
                    lk = self.links.get(token)
                if lk:
                    if kind == b"Q":
                        lk.state = "down"
                    else:
                        try:
                            lk.got(kind, body, addr, now)
                        except Exception:
                            pass
            with self.lock:
                links = list(self.links.values())
            for lk in links:
                try:
                    lk.tick(now)
                except Exception:
                    pass
            if self.ev.is_set():
                self.ev.clear()

    def close(self):
        self.run = False
        for t in list(self.links):
            self.remove(t)
        try:
            self.sock.close()
        except OSError:
            pass


def new_token():
    return os.urandom(8)
