# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""webnet.py - the web version's stand-in for mj_net.py.

The desktop game connects computers with raw UDP packets, which a web page is not allowed to send. A web page can
open a WebRTC "data channel" instead, so this file offers the same calls the online code already uses (Node, Link,
encode, decode, new_token) but hands the real work to the page (rtc.js).

The invite code and reply code are still swapped by hand, exactly as before. Inside each code is what the two
browsers need to find each other: a short password, a fingerprint, and the network addresses seen from outside.
"""
import ipaddress
import json
import os
import struct
import time
import zlib

import webshim

PROTO = 1
_ALPHA = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"        # no 0/O/1/I so codes survive being read out
_links = {}                                          # id -> Link
_next_id = [1]


def new_token():
    return os.urandom(8)


# ---------------------------------------------------------------- invite / reply codes
def _pack(kind, token, s, name=""):
    fp = bytes.fromhex(s["f"])
    if len(fp) != 32:
        raise ValueError("unsupported fingerprint")
    b = bytes([PROTO, kind]) + token + bytes([1 if s.get("s") == "passive" else 0]) + fp
    for k in ("m", "u", "p"):
        v = str(s.get(k, "")).encode("ascii")
        b += bytes([len(v)]) + v
    cs = list(s.get("c") or [])[:6]
    b += bytes([len(cs)])
    for ip, port, typ in cs:
        a = ipaddress.ip_address(ip)
        b += bytes([(2 if a.version == 6 else 0) | (1 if typ == "srflx" else 0)]) + a.packed + struct.pack("!H", int(port))
    nm = name.encode("utf-8")[:20]
    b += bytes([len(nm)]) + nm
    b += struct.pack("!H", zlib.crc32(b) & 0xFFFF)
    return b


def encode(kind, token, s, name=""):
    raw = _pack(kind, token, s, name)
    n = int.from_bytes(raw, "big")
    out = ""
    for _ in range((len(raw) * 8 + 4) // 5):
        out = _ALPHA[n & 31] + out
        n >>= 5
    out = "%03d" % len(raw) + out
    return "-".join(out[i:i + 5] for i in range(0, len(out), 5))


def decode(code):
    s = "".join(ch for ch in str(code).upper() if ch.isalnum())
    try:
        ln = int(s[:3])
        body = s[3:]
        n = 0
        for ch in body:
            n = (n << 5) | _ALPHA.index(ch)
        raw = n.to_bytes(ln, "big") if n.bit_length() <= ln * 8 else None
        if raw is None or len(raw) < 20:
            return None
        crc = struct.unpack("!H", raw[-2:])[0]
        if (zlib.crc32(raw[:-2]) & 0xFFFF) != crc:
            return None
        proto, kind = raw[0], raw[1]
        token = raw[2:10]
        flags = raw[10]
        fp = raw[11:43].hex()
        i = 43
        parts = []
        for _ in range(3):
            n_ = raw[i]
            parts.append(raw[i + 1:i + 1 + n_].decode("ascii"))
            i += 1 + n_
        k = raw[i]
        i += 1
        cands = []
        for _ in range(k):
            f = raw[i]
            i += 1
            size = 16 if f & 2 else 4
            ip = str(ipaddress.ip_address(raw[i:i + size]))
            i += size
            port = struct.unpack("!H", raw[i:i + 2])[0]
            i += 2
            cands.append([ip, port, "srflx" if f & 1 else "host"])
        nl = raw[i]
        name = raw[i + 1:i + 1 + nl].decode("utf-8", "replace")
        st = {"f": fp, "m": parts[0], "u": parts[1], "p": parts[2], "c": cands, "s": "passive" if flags & 1 else "active"}
        return {"proto": proto, "kind": kind, "token": token, "cands": st, "name": name}
    except Exception:
        return None


# ---------------------------------------------------------------- one other computer
class Link:
    """One peer. Messages are python dicts (JSON); delivery is reliable and in order (the data channel does that)."""

    def __init__(self, node, token, cands):
        self.node, self.token = node, token
        self.id = _next_id[0]
        _next_id[0] += 1
        self.role = "answer" if cands else "offer"
        self._cands = cands if cands else []
        self._accepted = False
        self.addr = None
        self.state = "punching"            # punching -> up -> down
        self.inbox = []
        self.local = None                  # what the page found out about itself (turned into a code by the caller)
        self.error = ""
        self.last_heard = time.time()
        self.created = time.time()
        self.name = ""
        self.meta = {}
        self.rtt = None
        _links[self.id] = self
        webshim.post({"t": "rtc", "op": self.role, "id": self.id, "offer": cands if cands else None})

    # the other side's reply code arrives by being assigned here (same line the desktop game uses)
    @property
    def cands(self):
        return self._cands

    @cands.setter
    def cands(self, v):
        self._cands = v
        if self.role == "offer" and isinstance(v, dict) and not self._accepted:
            self._accepted = True
            webshim.post({"t": "rtc", "op": "accept", "id": self.id, "answer": v})

    def send(self, obj):
        if self.state == "down":
            return
        webshim.post({"t": "rtc", "op": "send", "id": self.id, "s": json.dumps(obj, separators=(",", ":"))})

    def recv(self):
        out, self.inbox = self.inbox, []
        return out

    def up(self):
        return self.state == "up"

    def close(self):
        if self.state != "down" or self.id in _links:
            webshim.post({"t": "rtc", "op": "close", "id": self.id})
        self.state = "down"
        _links.pop(self.id, None)

    def pending(self):
        return 0


class Node:
    """Keeps the list of links. (The desktop version owns a UDP socket here; the page owns the connections now.)"""

    def __init__(self, port=0, bind="", stun=True, drop=0.0):
        self.links = {}
        self.public = ("web", 0)
        self.guessed = False
        self.local = ("web", 0)
        self.port = 0

    def candidates(self):
        return []

    def add(self, token, cands):
        lk = Link(self, token, cands)
        self.links[token] = lk
        return lk

    def remove(self, token):
        lk = self.links.pop(token, None)
        if lk:
            lk.close()

    def wake(self):
        pass

    def close(self):
        for t in list(self.links):
            self.remove(t)


def on_event(m):
    """What the page says happened to a link."""
    lk = _links.get(m.get("id"))
    if lk is None:
        return
    ev = m.get("ev")
    now = time.time()
    if ev == "local":
        lk.local = m.get("d")
    elif ev == "up":
        lk.state = "up"
        lk.last_heard = now
    elif ev == "msg":
        lk.last_heard = now
        try:
            lk.inbox.append(json.loads(m.get("s") or ""))
        except Exception:
            pass
    elif ev == "rtt":
        lk.rtt = max(0.0, float(m.get("ms") or 0) / 1000.0)
    elif ev in ("down", "error"):
        lk.error = m.get("why") or ""
        lk.state = "down"


webshim.RTC = on_event
