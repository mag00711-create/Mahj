# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""Online play: the host's table manager (Hub), the guest's table mirror (Guest) and the lobby page."""
import json, os, re, zlib
import webshim
from webshim import threading, time
from pathlib import Path

import mj_engine as E
import mj_net

PROTO = 1
NAME_FILE = Path(__file__).resolve().parent / "online.json"


def load_name(default="Player"):
    """The one name: whoever is playing on this computer (chosen on the welcome screen)."""
    try:
        d = json.loads((Path(__file__).resolve().parent / "players.json").read_text(encoding="utf-8"))
        return clean_name(d.get("cur", "")) or default
    except Exception:
        return default


def save_name(n):
    pass


FRIENDS_FILE = Path(__file__).resolve().parent / "friends.json"


def load_friends():
    try:
        v = json.loads(FRIENDS_FILE.read_text(encoding="utf-8"))
        return [str(x) for x in v if x][:40]
    except Exception:
        return []


def save_friends(v):
    try:
        FRIENDS_FILE.write_text(json.dumps(v[:40]), encoding="utf-8")
    except Exception:
        pass


def clean_name(n, default="Player"):
    n = re.sub(r"[<>&\"'`\\]", "", str(n or "")).strip()[:16]
    return n or default


def rules_lines(noaids, timer):
    return ["Everyone plays the same rules: a discard can be claimed for a pung or kong (chows are built from your own tiles), and you win with any hand from the Players' Companion.",
            "Hints: " + ("OFF for everyone" if noaids else "on") + " (the host can change this at any time).",
            "Time to claim a discard: " + ("no limit, the game waits for everyone." if not timer else f"{timer} seconds.")]


def face_for(name):
    return zlib.crc32(name.encode("utf-8")) % 999983 + 1


# ---------------------------------------------------------------- the table as one player sees it
def _fish(g, p):
    try:
        return E.fish_flag(g, p)
    except Exception:
        return False


def view_for(g, seat):
    """Everything this player may know, with the seats turned so that they sit at 0."""
    r = lambda i: (seat + i) % 4
    rot = lambda p: None if p is None else (p - seat) % 4
    res = g.result
    v = {
        "names": [g.names[r(i)] for i in range(4)], "faces": [g.faces[r(i)] for i in range(4)],
        "dealer": rot(g.dealer), "turn": rot(g.turn), "hand_no": g.hand_no,
        "wall": g.wall_left() if g.wall else 0, "over": bool(g.over),
        "hand": sorted(g.conc[seat]), "cn": [len(g.conc[r(i)]) for i in range(4)],
        "sets": [[{"tiles": list(s["tiles"]), "kind": s["kind"], "conc": bool(s["conc"]), "type": s["type"],
                   "from": rot(s["from"])} for s in g.sets[r(i)]] for i in range(4)],
        "disc": [[[t, bool(c)] for t, c in g.disc[r(i)]] for i in range(4)],
        "live": None if g.live is None else [g.live[0], rot(g.live[1])],
        "drawn": g.drawn if g.turn == seat else None,
        "fish": [bool(_fish(g, r(i))) if i > 0 else False for i in range(4)],
    }
    if res and g.over:
        rv = {"kind": res["kind"]}
        if res["kind"] == "win":
            w = res["winner"]
            rv.update(winner=rot(w), hands=list(res["hands"]), self_draw=bool(res["self_draw"]),
                      tile=res.get("tile"), frm=rot(res.get("from")))
            v["wconc"] = sorted(g.conc[w])
        v["result"] = rv
    return v


def apply_view(g, v):
    """Make the guest's own Game object look like the table in v (the guest never runs the game itself)."""
    g.names, g.faces = list(v["names"]), list(v["faces"])
    g.fishv = list(v.get("fish") or [False] * 4)
    g.dealer, g.turn, g.hand_no = v["dealer"], v["turn"], v["hand_no"]
    g.conc = [[0] * n for n in v["cn"]]
    g.conc[0] = list(v["hand"])
    res = v.get("result")
    if res and res.get("kind") == "win" and "wconc" in v:
        g.conc[res["winner"]] = list(v["wconc"])
    g.sets = [[{"tiles": list(s["tiles"]), "kind": s["kind"], "conc": s["conc"], "type": s["type"], "from": s["from"]}
               for s in row] for row in v["sets"]]
    g.disc = [[[t, c] for t, c in row] for row in v["disc"]]
    g.live = None if v["live"] is None else (v["live"][0], v["live"][1])
    g.drawn = v["drawn"]
    g.wall, g.wpos = [0] * (max(0, v["wall"]) + g.DEAD), 0
    g.over = v["over"]
    if res:
        if res["kind"] == "win":
            g.result = {"kind": "win", "winner": res["winner"], "hands": res["hands"], "self_draw": res["self_draw"],
                        "from": res["frm"], "tile": res["tile"]}
        else:
            g.result = {"kind": "draw"}
    else:
        g.result = None
    g.humans, g.bots = {0}, [None] * 4


# ---------------------------------------------------------------- host side
class Slot:
    def __init__(self, token, link, code):
        self.token, self.link, self.code = token, link, code
        self.id = token.hex()
        self.face = 0
        self.name, self.state, self.seat = "", "invited", None     # invited, connecting, linked, seated, dropped, rejected, failed
        self.auto = True           # this friend's Hints switch (their own choice)
        self.autolock = False      # this friend's Auto lock switch
        self.ready = False
        self.want = None           # the seat they had before, if they are coming back
        self.last_seat = None
        self.dropped = False
        self.created = time.time()
        self.born = time.time()
        self.cands = []
        self.note = ""


class Hub:
    """Stands between the game engine and the people at the table. With nobody online it simply passes everything to the app."""

    def __init__(self, app):
        object.__setattr__(self, "app", app)
        self.node = None
        self.status = "idle"            # idle, starting, ready, nonet
        self.slots = []
        self.chat = []
        self.noaids = False
        self.gone = set()               # seats whose person dropped out (a computer plays them now)
        self.wait_seat = None
        self.wait_name = ""
        self.last_meta = 0
        self.timer = 0                  # seconds a person may think about a claim (0 = no limit)
        self.canwin = {}
        self.ans = {}
        self.frqs = {}
        self.fdone = set()
        self.dbots = {}
        self.aid = 0
        self.name = load_name()
        self.myface = 0
        self.lock = threading.RLock()
        self.th = None
        self.run = False
        self._plast = 0

    def __getattr__(self, n):
        if n == "app":
            raise AttributeError(n)
        return getattr(self.app, n)

    # ---- the network side
    def start_node(self):
        if self.status in ("starting", "ready"):
            return
        self.status = "starting"
        self.push()

        def go():
            try:
                self.node = mj_net.Node(stun=not os.environ.get('MJ_NOSTUN'))
                self.status = "ready" if self.node.public else "lan"
            except Exception as e:
                print("online start failed:", e)
                self.status = "nonet"
            self.push()
        go()
        if not self.run:
            self.run = True
            webshim.NETTICKS.append(self.pump)

    def host_name(self):
        return clean_name(self.name)

    def invite(self, name="", want=None):
        if not self.node:
            return None
        tok = mj_net.new_token()
        lk = self.node.add(tok, [])
        code = ""          # the page is still preparing it; the pump fills it in
        sl = Slot(tok, lk, code)
        sl.name, sl.want = name, want
        with self.lock:
            self.slots = [s for s in self.slots if s.state not in ("failed", "rejected")]
            self.slots.append(sl)
        self.push()
        return sl.id

    def slot(self, sid):
        for s in self.slots:
            if s.id == sid:
                return s
        return None

    def reply(self, sid, code):
        sl = self.slot(sid)
        d = mj_net.decode(code)
        if not sl:
            return "No such invitation."
        if not d or d["kind"] != 2 or d["token"] != sl.token:
            return "That reply code does not match this invitation. Check you pasted the reply to this one."
        sl.link.cands = d["cands"]
        sl.cands = d["cands"]
        sl.name = clean_name(d["name"])
        if sl.state == "invited":                 # the friend's hello can already have arrived: don't step backwards
            sl.state = "connecting"
        sl.created = time.time()
        sl.link.created = time.time()
        self.push()
        return ""

    def retry(self, sid):
        """Same invitation, same codes: start reaching for the friend again. (A fresh code only if the old one has expired.)"""
        sl = self.slot(sid)
        if not sl or not self.node:
            return None
        if time.time() - sl.born > 840 or not sl.cands:
            return self.reinvite(sid) if sl.cands else None
        self.node.remove(sl.token)
        sl.link = self.node.add(sl.token, sl.cands)
        sl.link.created = time.time()
        sl.state, sl.dropped, sl.note = "connecting", False, ""
        self.push()
        return sl.id

    def friends(self):
        busy = {x.name.lower() for x in self.slots if x.state in ("invited", "connecting", "linked", "seated") and x.name}
        return [f for f in load_friends() if f.lower() not in busy]

    def friend_add(self, name):
        name = clean_name(name, "")
        if not name or name.lower() == self.host_name().lower():
            return
        fl = [f for f in load_friends() if f.lower() != name.lower()]
        save_friends([name] + fl)

    def frq(self, frm, to):
        """Two people at the table each press the other's friend box: both add each other."""
        frm, to = str(frm), str(to)
        if not frm or not to or frm == to:
            return
        names = [self.host_name()] + [s.name for s in self.seated().values()]
        if frm not in names or to not in names:
            return
        now = time.time()
        key = frozenset((frm, to))
        if key in self.fdone:
            return
        self.frqs[(frm, to)] = now
        if now - self.frqs.get((to, frm), 0) < 90:
            self.fdone.add(key)
            for me, other in ((frm, to), (to, frm)):
                if me == self.host_name():
                    self.friend_add(other)
                else:
                    for s in self.seated().values():
                        if s.name == me and s.link.up():
                            s.link.send({"t": "fadd", "name": other})
        self.send_meta()
        self.push()

    def fr_for(self, me):
        now = time.time()
        out = {}
        names = [self.host_name()] + [s.name for s in self.seated().values()]
        for x in names:
            if x == me:
                continue
            if frozenset((me, x)) in self.fdone:
                out[x] = "done"
            elif now - self.frqs.get((me, x), 0) < 90:
                out[x] = "asked"
            elif now - self.frqs.get((x, me), 0) < 90:
                out[x] = "got"
            else:
                out[x] = ""
        return out

    def friend_del(self, name):
        save_friends([f for f in load_friends() if f.lower() != str(name).lower()])

    def finish(self):
        """Stop online play and go back to a table of our own with computer opponents."""
        self.reset_seats()
        for x in list(self.slots):
            try:
                self.node.remove(x.token)
            except Exception:
                pass
        self.slots = []
        self.chat = []
        self.noaids = False
        self.app.g.names[0] = "You"
        self.push()

    def reinvite(self, sid):
        """A friend who dropped out: a fresh invitation for them, name already filled in, same seat if it is free."""
        old = self.slot(sid)
        if not old:
            return None
        if old.seat is not None:
            self.drop_seat(old.seat)                       # their seat goes back to the computer until they return
            old.last_seat, old.seat = old.seat, None
        nm, want = old.name, old.last_seat if old.last_seat is not None else old.want
        self.node.remove(old.token)
        if old in self.slots:
            self.slots.remove(old)
        return self.invite(nm, want)

    def cancel(self, sid):
        sl = self.slot(sid)
        if sl:
            self.node.remove(sl.token)
            sl.dropped = True
            if sl.seat is None:
                self.slots.remove(sl)
        self.push()

    def players(self):
        return [{"id": s.id, "name": s.name or "", "state": s.state, "code": s.code if s.state == "invited" else "",
                 "rtt": None if s.link.rtt is None else int(s.link.rtt * 1000), "seat": s.seat,
                 "back": bool(s.seat is not None or s.want is not None or s.last_seat is not None), "retry": False} for s in self.slots]

    def info(self):
        return {"role": "host", "status": self.status, "name": self.name, "slots": self.players(), "noaids": self.noaids,
                "timer": self.timer, "lan": self.status == "lan", "active": self.active(), "friends": self.friends()}

    def push(self):
        try:
            self.app.online_push()
        except Exception as e:
            print("online push:", e)

    def pump(self):
        last = self._plast
        for _once in (1,):
            if not (self.run and not self.app.quit):
                return False
            changed = False
            for s in list(self.slots):
                lk = s.link
                if not s.code and lk.local:
                    s.code = mj_net.encode(1, s.token, lk.local, self.host_name())
                    changed = True
                if lk.error and not s.dropped and s.state == "invited":
                    s.state, s.dropped, s.note = "failed", True, lk.error
                    changed = True
                for m in lk.recv():
                    t = m.get("t")
                    if t == "hello":
                        if m.get("proto") != PROTO or m.get("ver") != self.app._version():
                            lk.send({"t": "reject", "why": "Your game is a different version from the host's (yours: %s, host: %s). Install the same Setup file as the host, then try again." % (m.get("ver"), self.app._version())})
                            s.state, s.note = "rejected", "different version"
                        else:
                            s.name = clean_name(m.get("name"), s.name or "Player")
                            try:
                                fv = int(m.get("face") or 0)
                                s.face = fv if 10000000 <= fv < 10000100 else 0
                            except Exception:
                                s.face = 0
                            s.auto = bool(m.get("aids", m.get("auto", True)))
                            s.autolock = bool(m.get("autolock"))
                            s.state = "linked" if s.state != "seated" else "seated"
                            lk.send({"t": "welcome", "host": self.host_name(), "noaids": self.noaids, "rules": rules_lines(self.noaids, self.timer)})
                            self.friend_add(s.name)
                            self.add_chat("", f"{s.name} has joined.", "s")
                        changed = True
                    elif t == "chat":
                        self.add_chat(s.name, str(m.get("x", ""))[:200], "c", m.get("to") or None)
                    elif t == "frq":
                        self.frq(s.name, str(m.get("to", "")))
                    elif t == "set":
                        na, nl = bool(m.get("aids")), bool(m.get("auto"))
                        if s.state in ("seated", "linked"):
                            if na != s.auto:
                                self.add_chat("", f"{s.name} turned their own Hints {'on' if na else 'off'}.", "s")
                            if nl != s.autolock:
                                self.add_chat("", f"{s.name} turned their own Auto lock {'on' if nl else 'off'}.", "s")
                        s.auto, s.autolock = na, nl
                        self.send_meta()
                    elif t == "ready":
                        s.ready = True
                        self.send_meta()
                    elif t == "ans":
                        e = self.ans.get(m.get("id"))
                        if e:
                            e[1] = m.get("a")
                            e[0].set()
                    elif t == "leave":
                        lk.state = "down"
                    elif t == "sact":
                        cb = getattr(self.app, "siam_net", None)
                        if cb:
                            cb(s, m.get("a"))
                if lk.state == "down" and not s.dropped and s.state != "failed":
                    if s.state in ("linked", "seated"):
                        self.add_chat("", f"{s.name} lost the connection." + (" A computer player takes the seat." if s.seat else ""), "s")
                    s.dropped = True
                    s.state = "dropped" if s.state in ("linked", "seated") else "failed"
                    if s.state == "failed":
                        s.note = "nopath"
                    changed = True
                if s.state == "invited":
                    if time.time() - s.created > 900:
                        s.state, s.dropped = "failed", True
                        self.node.remove(s.token)
                        changed = True
                    else:
                        lk.created = time.time()          # an unanswered invitation waits; it only starts the clock when the reply arrives
            if changed or time.time() - last > 1.0:
                last = self._plast = time.time()
                self.push()
            if changed or time.time() - self.last_meta > 2.0:
                self.send_meta()

    # ---- chat
    def humans(self):
        return [self.host_name()] + [s.name for s in self.seated().values() if s.name]

    def add_chat(self, who, text, kind="c", to=None):
        line = {"n": who, "x": text, "k": kind}
        if to:
            if to not in self.humans() or to == who:
                return
            line["to"] = to                              # a private message: only the sender and the receiver ever get it
        self.chat.append(line)
        self.chat = self.chat[-60:]
        for s in self.slots:
            if s.link.up() and s.state in ("linked", "seated"):
                if to and s.name not in (who, to):
                    continue
                s.link.send({"t": "chat", **line})
        try:
            self.app.emit()
        except Exception:
            pass

    # ---- seating
    def seated(self):
        return {s.seat: s for s in self.slots if s.seat is not None and not s.dropped}

    def online(self):
        return bool(self.seated())

    def active(self):
        """An online table is showing: people seated, or a dropped friend's seat still played by the computer."""
        return bool(self.seated()) or bool(self.gone) or any(x.state == "linked" and not x.dropped for x in self.slots)

    def seat_info(self):
        app, out = self.app, []
        sm = self.seated()
        for p in range(4):
            if p == 0:
                out.append({"tag": None, "aids": bool(app.set["hint"]) and not self.noaids, "auto": bool(app.set["autolock"]), "ms": None})
            elif p in sm:
                s = sm[p]
                out.append({"tag": None, "aids": bool(s.auto) and not self.noaids, "auto": bool(s.autolock),
                            "ms": None if s.link.rtt is None else int(s.link.rtt * 1000)})
            elif p in self.gone:
                out.append({"tag": "gone"})
            else:
                out.append({"tag": "computer"})
        return out

    def ready_list(self):
        return [{"n": s.name, "r": bool(s.ready)} for s in self.seated().values()]

    def meta_for(self, seat):
        info = self.seat_info()
        rot = [dict(info[(seat + i) % 4]) for i in range(4)]
        sl = self.seated().get(seat)
        hostix = (0 - seat) % 4
        if sl is not None and sl.link.rtt is not None and rot[hostix].get("ms") is None:
            rot[hostix]["ms"] = int(sl.link.rtt * 1000)         # how fast the host is for this friend
        wt = self.wait_name if (self.wait_seat is not None and self.wait_seat != seat) else ""
        return {"t": "meta", "info": rot, "ready": self.ready_list(), "wait": wt, "noaids": self.noaids,
                "humans": self.humans(), "demo": bool(self.app.demo), "fr": self.fr_for(sl.name if sl else ""), "me": sl.name if sl else "", "rules": rules_lines(self.noaids, self.timer)}

    def send_meta(self):
        self.last_meta = time.time()
        for seat, s in self.seated().items():
            if s.link.up():
                s.link.send(self.meta_for(seat))

    def set_aids(self, on):
        """The host's master switch: Hints on or off for everybody, at any time."""
        on = bool(on)
        if self.noaids == (not on):
            return
        self.noaids = not on
        self.add_chat("", "The host has turned the hints " + ("on" if on else "off") + " for everyone.", "s")
        self.send_meta()
        self.push()

    def own_setting(self, k, v):
        """The host changed their own Hints or Auto lock switch."""
        if self.active():
            self.add_chat("", f"{self.host_name()} turned their own {'Hints' if k == 'hint' else 'Auto lock'} {'on' if int(v) else 'off'}.", "s")
            self.send_meta()

    def drop_seat(self, seat):
        g = self.app.g
        g.humans.discard(seat)
        if g.bots[seat] is None:
            g.bots[seat] = E.Bot(g, seat, g.skill)
            g.bots[seat].new_hand()
        self.gone.add(seat)

    def before_hand(self):
        """Called before each deal: seat new guests, hand empty seats back to the computer."""
        g = self.app.g
        g.names[0] = self.host_name() if any(x.state in ("linked", "seated") and not x.dropped for x in self.slots) else "You"
        if self.myface:
            g.faces[0] = self.myface
        for s in list(self.slots):
            if s.seat is not None and s.dropped:
                self.drop_seat(s.seat)
                s.last_seat, s.seat = s.seat, None
        for s in self.slots:
            s.ready = False
            if s.seat is None and s.state in ("linked",) and s.link.up() and not s.dropped:
                free = [p for p in (1, 2, 3) if p not in g.humans]
                if not free:
                    continue
                p = s.want if s.want in free else free[0]
                self.gone.discard(p)
                g.humans.add(p)
                g.bots[p] = None
                nm, k = s.name, 2
                while nm in g.names:
                    nm = f"{s.name} {k}"
                    k += 1
                g.names[p], g.faces[p] = nm, (s.face or face_for(s.name))
                s.seat, s.state = p, "seated"
        for p in (1, 2, 3):
            if p not in g.humans and g.bots[p] is None:
                g.bots[p] = E.Bot(g, p, g.skill)
        g.names[0] = self.host_name() if self.active() else "You"
        self.send_meta()
        self.push()

    def reset_seats(self):
        for s in self.slots:
            if s.seat is not None:
                self.drop_seat(s.seat)
                s.seat = None
        self.gone = set()

    # ---- events to every guest, then the host's own hook
    def ev(self, name, *args):
        g = self.app.g
        for seat, s in self.seated().items():
            if s.link.up():
                s.link.send({"t": "ev", "e": name, "a": list(args), "v": view_for(g, seat), "noaids": self.noaids})

    def _rot(self, seat, p):
        return None if p is None else (p - seat) % 4

    def ev_p(self, name, *args):
        """Events that mention a seat number: rotate it for each guest."""
        g = self.app.g
        for seat, s in self.seated().items():
            if s.link.up():
                a = [self._rot(seat, args[0])] + list(args[1:]) if args and isinstance(args[0], int) else list(args)
                s.link.send({"t": "ev", "e": name, "a": a, "v": view_for(g, seat), "noaids": self.noaids})

    def on_deal(self):
        self.canwin = {}
        self.ev("deal")
        return self.app.on_deal()

    def on_draw(self, p):
        self.ev_p("draw", p)
        return self.app.on_draw(p)

    def on_discard(self, p, t):
        self.ev_p("discard", p, t)
        return self.app.on_discard(p, t)

    def on_claim(self, q, kind):
        self.ev_p("claim", q, kind)
        return self.app.on_claim(q, kind)

    def on_kong(self, p):
        self.ev_p("kong", p)
        return self.app.on_kong(p)

    def on_over(self):
        g = self.app.g
        for x in self.slots:
            x.ready = False
        self.ev("over")
        self.send_meta()
        r = g.result
        if r and r["kind"] == "win":
            self.add_chat("", f"{g.names[r['winner']]} went Mah Jong!", "s")
        elif r:
            self.add_chat("", "The wall ran out: a drawn hand.", "s")
        return self.app.on_over()

    def online_flag(self):
        return self.online()

    # ---- asking a remote person
    def rpc(self, sl, msg, timeout=None, demo_ok=False):
        self.aid += 1
        i = self.aid
        msg["id"] = i
        ent = [threading.Event(), None]
        self.ans[i] = ent
        sl.link.send(msg)
        t0 = time.time()
        while True:
            self.app.chk()
            if ent[0].wait(0.1):
                self.ans.pop(i, None)
                return ent[1]
            if demo_ok and self.app.demo:
                self.ans.pop(i, None)
                return "demo"
            if sl.link.state == "down" or sl.dropped:
                self.ans.pop(i, None)
                return None
            if timeout and time.time() - t0 > timeout:
                self.ans.pop(i, None)
                return "timeout"

    def set_canwin(self, v, seat=0):
        if seat == 0:
            return self.app.set_canwin(v)
        self.canwin[seat] = v

    def auto_win(self, seat=0):
        if seat == 0:
            return self.app.auto_win()
        s = self.seated().get(seat)
        return bool(s and s.auto and not self.noaids)

    def _waiting(self, seat, on=True):
        g = self.app.g
        if seat != 0:
            self.app.msg = f"Waiting for {g.names[seat]}..." if on else ""
            self.app.emit()
        self._announce(seat, on)

    def _announce(self, seat, on):
        """Tell everyone else who the table is waiting for."""
        if not self.online():
            return
        self.wait_seat = seat if on else None
        self.wait_name = f"Waiting for {self.app.g.names[seat]}..." if on else ""
        self.send_meta()

    def _dbot(self, g, seat):
        b = self.dbots.get(seat)
        if b is None or getattr(b, "hn", None) != g.hand_no:
            b = E.Bot(g, seat, "Hard")
            b.new_hand()
            b.hn = g.hand_no
            self.dbots[seat] = b
        b.rows = None
        return b

    def demo_turn(self, g, opts, seat):
        self.app._auto_pause(max(0.5, self.app.tt() * 1.5))
        try:
            if self.canwin.get(seat):
                wins = E.winning_hands(g.vec(seat), g.wind_of(seat), g.emask(seat), g.any_exposed(seat), False)
                if wins:
                    return ("mahjong", wins)
            act = self._dbot(g, seat).turn(opts)
            if act and act[0] == "kong" and act[1] in opts:
                return ("kong", act[1])
            if act and act[0] == "discard" and act[1] in g.conc[seat]:
                return ("discard", act[1])
        except E.Quit:
            raise
        except Exception:
            pass
        return ("discard", g.conc[seat][-1])

    def human_turn(self, g, opts, seat=0):
        if seat != 0 and self.app.demo:
            return self.demo_turn(g, opts, seat)
        if seat == 0:
            self._announce(0, True)
            try:
                return self.app.human_turn(g, opts)
            finally:
                self._announce(0, False)
        while True:
            s = self.seated().get(seat)
            if not s:
                self.drop_seat(seat)
                return g.bots[seat].turn(opts)
            self._waiting(seat)
            a = self.rpc(s, {"t": "turn", "opts": list(opts), "wins": bool(self.canwin.get(seat)), "v": view_for(g, seat)}, None, True)
            if a == "demo":
                self._waiting(seat, False)
                return self.demo_turn(g, opts, seat)
            if a is None:
                self.drop_seat(seat)
                self._waiting(seat, False)
                return g.bots[seat].turn(opts)
            try:
                kind = a[0]
                if kind == "discard" and a[1] in g.conc[seat]:
                    self._waiting(seat, False)
                    return ("discard", a[1])
                if kind == "kong" and a[1] in opts:
                    self._waiting(seat, False)
                    return ("kong", a[1])
                if kind == "mahjong":
                    wins = E.winning_hands(g.vec(seat), g.wind_of(seat), g.emask(seat), g.any_exposed(seat), False)
                    if wins:
                        self._waiting(seat, False)
                        return ("mahjong", wins)
            except Exception:
                pass

    # ---- goulash (three swaps after a drawn hand): every person picks their own three tiles
    def manual_swaps(self):
        return self.online()

    def goulash_pick(self, g, step, p, partner):
        if self.app.demo:
            return g.pick_swap(p)
        if p == 0 and not self.online():
            return g.pick_swap(0)
        if p == 0:
            self._announce(0, True)
            try:
                return self.app.goulash_pick(g, step, 0, partner)
            finally:
                self._announce(0, False)
        s = self.seated().get(p)
        if not s:
            self.drop_seat(p)
            return g.pick_swap(p)
        self._waiting(p)
        a = self.rpc(s, {"t": "swap", "step": step, "partner": self._rot(p, partner), "v": view_for(g, p)})
        self._waiting(p, False)
        if a is None or a == "timeout":
            self.drop_seat(p)
            return g.pick_swap(p)
        try:
            return [int(x) for x in a]
        except Exception:
            return g.pick_swap(p)

    def on_swap(self, g, step, partner, picks, got):
        for seat, s in self.seated().items():
            if s.link.up():
                s.link.send({"t": "ev", "e": "swap", "a": [step, g.swap_rel(seat, partner[seat]), g.names[partner[seat]], list(picks[seat]), list(got[seat])],
                             "v": view_for(g, seat), "noaids": self.noaids})
        return self.app.on_swap(g, step, partner, picks, got)

    def on_goulash_done(self):
        self.ev("gdone")
        return self.app.on_goulash_done()

    def human_win_claim(self, g, t, frm, seat=0):
        if seat != 0 and self.app.demo:
            return self.demo_win(g, t, seat)
        if seat == 0:
            if self.app.auto_win():
                return self.app.human_win_claim(g, t, frm)
            self._announce(0, True)
            try:
                return self.app.human_win_claim(g, t, frm)
            finally:
                self._announce(0, False)
        s = self.seated().get(seat)
        if not s:
            self.drop_seat(seat)
            return False
        self._waiting(seat)
        a = self.rpc(s, {"t": "wincl", "tile": t, "frm": self._rot(seat, frm)}, self.timer or None, True)
        self._waiting(seat, False)
        if a == "demo":
            return self.demo_win(g, t, seat)
        if a is None:
            self.drop_seat(seat)
            return False
        return a is True or a == "win"

    def demo_win(self, g, t, seat):
        self.app._auto_pause(max(0.4, self.app.tt()))
        return True

    def demo_claim(self, g, t, o, seat):
        self.app._auto_pause(max(0.4, self.app.tt()))
        try:
            ans = self._dbot(g, seat)._claim(t, o)
        except E.Quit:
            raise
        except Exception:
            ans = None
        return ans if ans in ("pung", "kong") and o.get(ans) else "pass"

    def human_claim(self, g, t, frm, o, wins, seat=0):
        if seat != 0 and self.app.demo:
            return self.demo_claim(g, t, o, seat)
        if seat == 0:
            self._announce(0, True)
            try:
                return self.app.human_claim(g, t, frm, o, wins)
            finally:
                self._announce(0, False)
        s = self.seated().get(seat)
        if not s:
            self.drop_seat(seat)
            return "pass"
        self._waiting(seat)
        a = self.rpc(s, {"t": "claim", "tile": t, "frm": self._rot(seat, frm), "pung": bool(o["pung"]), "kong": bool(o["kong"])}, self.timer or None, True)
        self._waiting(seat, False)
        if a == "demo":
            return self.demo_claim(g, t, o, seat)
        if a is None:
            self.drop_seat(seat)
            return "pass"
        return a if a in ("pung", "kong") and o.get(a) else "pass"

    def close(self):
        self.run = False
        for s in self.slots:
            try:
                s.link.send({"t": "bye"})
            except Exception:
                pass
        time.sleep(0.15)
        if self.node:
            self.node.close()


# ---------------------------------------------------------------- guest side
class Guest:
    """The other computers at the table: they mirror what the host sends and answer the host's questions."""

    def __init__(self, app):
        self.app = app
        self.node = None
        self.link = None
        self.status = "idle"      # idle, starting, joining, connected, rejected, lost
        self.msg = ""
        self.host = ""
        self.reply = ""
        self.q = []
        self.cv = threading.Condition()
        self.dead = False
        self.hello = False
        self.th = None
        self.worker = None
        self._busy = False
        self.noaids = False
        self.name = ""
        self.rules = []
        self.t0 = time.time()
        self.tj = time.time()
        self.d = None

    def info(self):
        return {"role": "guest", "status": self.status, "host": self.host, "reply": self.reply, "msg": self.msg,
                "waited": int(time.time() - self.tj)}

    def push(self):
        try:
            self.app.online_push()
        except Exception as e:
            print("online push:", e)

    def join(self, code, name):
        d = mj_net.decode(code)
        if not d or d["kind"] != 1:
            return "That does not look like an invitation code. Copy the whole code, including the dashes."
        if d["proto"] != PROTO:
            return "That invitation comes from a different version of the game. Both of you need the same Setup file."
        self.host = d["name"]
        self.d = d
        self.t0 = self.tj = time.time()
        self.name = clean_name(name)
        self.status, self.msg = "starting", "Getting ready..."
        self.push()

        def go():
            try:
                self.node = mj_net.Node(stun=not os.environ.get('MJ_NOSTUN'))
                self.link = self.node.add(d["token"], d["cands"])
                self.reply = ""
                self.status, self.msg = "starting", "Getting ready..."
            except Exception as e:
                self.status, self.msg = "lost", f"Could not start the connection: {e}"
            self.push()
            webshim.NETTICKS.append(self.pump)
            webshim.WORKS.append(self.work)
        go()
        return ""

    def pump(self):
        for _once in (1,):
            if self.dead or self.app.quit:
                return False
            lk = self.link
            if not lk:
                continue
            if lk.local and not self.reply:
                try:
                    self.reply = mj_net.encode(2, self.d["token"], lk.local, self.name)
                    self.status, self.msg = "joining", "Send the reply code to the host and wait."
                except Exception as e:
                    self.status, self.msg = "lost", f"Could not make the reply code: {e}"
                self.t0 = self.tj = time.time()
                self.push()
            if lk.error and self.status in ("starting", "joining"):
                self.status, self.msg = "lost", lk.error
                self.push()
            if lk.state == "punching" and time.time() - self.t0 < 900:
                lk.created = time.time()                  # keep trying while the host gets round to pasting the reply
                if self.status == "joining" and int(time.time() * 20) % 20 == 0:
                    self.push()                           # lets the lobby show the 15-second reply-code step
            if lk.up() and not self.hello:
                self.hello = True
                lk.send({"t": "hello", "proto": PROTO, "ver": self.app._version(), "name": self.name, "face": getattr(self.app.hub, "myface", 0),
                                "aids": bool(self.app.set["hint"]), "autolock": bool(self.app.set["autolock"])})
            for m in lk.recv():
                t = m.get("t")
                if t == "welcome":
                    self.status, self.msg, self.host = "connected", "Connected. Waiting for the host to deal.", m.get("host") or self.host
                    self.noaids = bool(m.get("noaids"))
                    self.rules = list(m.get("rules") or [])
                    self.send_set()
                    self.push()
                elif t == "meta":
                    self.noaids = bool(m.get("noaids"))
                    self.rules = list(m.get("rules") or self.rules)
                    self.app.meta = m
                    self.app.emit()
                elif t == "reject":
                    self.status, self.msg = "rejected", m.get("why", "The host would not let you in.")
                    self.push()
                elif t == "chat":
                    self.app.add_chat(m.get("n", ""), m.get("x", ""), m.get("k", "c"), m.get("to"))
                elif t == "fadd":
                    self.app.friend_got(m.get("name", ""))
                elif t == "sst":
                    self.app.siam_guest_state(m.get("s"))
                elif t == "siam":
                    self.app.siam_guest_cmd(m)
                elif t == "bye":
                    self.lose("The host ended the game.")
                    return
                elif t in ("ev", "turn", "wincl", "claim", "swap"):
                    with self.cv:
                        self.q.append(m)
                        self.cv.notify()
            if lk.state == "down" and self.status not in ("idle", "rejected"):
                self.lose("The connection to the host was lost.")
                return

    def lose(self, why):
        if self.dead:
            return
        self.status, self.msg = "lost", why
        self.close(keep=True)
        self.app.net_lost(why)

    def work(self):
        if self.dead or self.app.quit:
            return False
        if self._busy:
            return None
        self._busy = True
        try:
            self._work_all()
        finally:
            self._busy = False

    def _work_all(self):
        while self.q and not self.dead and not self.app.quit:
            with self.cv:
                m = self.q.pop(0)
            try:
                self.handle(m)
            except E.Quit:
                return
            except Exception:
                import traceback
                traceback.print_exc()

    def handle(self, m):
        app, g = self.app, self.app.g
        t = m["t"]
        if t != "ev" and "v" in m:
            apply_view(g, m["v"])
        if t == "ev":
            self.noaids = bool(m.get("noaids"))
            apply_view(g, m["v"])
            e, a = m["e"], m["a"]
            if e == "deal":
                app.net_deal()
            elif e == "draw":
                app.on_draw(a[0])
            elif e == "discard":
                app.on_discard(a[0], a[1])
            elif e == "claim":
                app.on_claim(a[0], a[1])
            elif e == "kong":
                app.on_kong(a[0])
            elif e == "swap":
                app.note_swap(a[0], a[1], a[2], a[3], a[4], False)
            elif e == "gdone":
                app.on_goulash_done()
            elif e == "over":
                app.net_over()
        elif t == "turn":
            app.set_canwin(bool(m.get("wins")))
            r = app.human_turn(g, list(m.get("opts", [])))
            app.set_canwin(False)
            self.answer(m["id"], [r[0], r[1]] if r[0] != "mahjong" else ["mahjong"])
        elif t == "swap":
            self.answer(m["id"], app.goulash_pick(g, m["step"], 0, m["partner"]))
        elif t == "wincl":
            self.answer(m["id"], bool(app.human_win_claim(g, m["tile"], m["frm"])))
        elif t == "claim":
            self.answer(m["id"], app.human_claim(g, m["tile"], m["frm"], {"pung": m["pung"], "kong": m["kong"]}, []))

    def answer(self, i, a):
        if self.link and self.link.up():
            self.link.send({"t": "ans", "id": i, "a": a})

    def send_chat(self, text, to=None):
        if self.link and self.link.up():
            self.link.send({"t": "chat", "x": str(text)[:200], "to": to or ""})

    def send_set(self):
        if self.link and self.link.up():
            self.link.send({"t": "set", "aids": bool(self.app.set["hint"]), "auto": bool(self.app.set["autolock"])})

    def send_ready(self):
        if self.link and self.link.up():
            self.link.send({"t": "ready"})

    def retry(self):
        """Start reaching for the host again with the same codes."""
        if not (self.node and self.d) or self.dead:
            return
        self.node.remove(self.d["token"])
        self.link = self.node.add(self.d["token"], self.d["cands"])
        self.hello = False
        self.status, self.msg = "joining", "Trying again..."
        self.t0 = self.tj = time.time()
        self.push()

    def close(self, keep=False):
        self.dead = True
        try:
            if self.link:
                self.link.send({"t": "leave"})
                time.sleep(0.15)
            if self.node:
                self.node.close()
        except Exception:
            pass
        with self.cv:
            self.cv.notify_all()


LOBBY_HTML = r"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{box-sizing:border-box}body{margin:0;background:#0f2a1a;color:#eaf5ec;font-family:Segoe UI,Arial,sans-serif;font-size:16px}
#w{max-width:760px;margin:0 auto;padding:22px 18px 60px}
h1{font-size:28px;margin:4px 0 6px}h2{font-size:18px;margin:18px 0 6px;color:#ffd54a}
p,.sm{color:#b9d3bf;line-height:1.45}.sm{font-size:13px}
button{font:inherit;background:#2b3d31;color:#fff;border:1px solid #6b8a76;border-radius:9px;padding:8px 16px;cursor:pointer}
button:hover{background:#3b5a46;border-color:#ffd54a}button:disabled{opacity:.45;cursor:default}
button.go{background:#19e04a;color:#03210b;border-color:#8dffab;font-weight:800;font-size:18px;padding:10px 30px}
button.big{display:block;width:100%;text-align:left;margin:8px 0;padding:14px 18px}button.big b{display:block;font-size:19px}button.big span{font-size:13px;color:#b9d3bf}
input,textarea,select{font:inherit;background:#14211a;color:#fff;border:1px solid #4d6a57;border-radius:8px;padding:8px 10px}
textarea{width:100%;height:64px;font-family:Consolas,monospace;font-size:15px;resize:none}
.card{background:#16301f;border:1px solid #2f5a3d;border-radius:12px;padding:12px 14px;margin:10px 0}
.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.row>*{margin:3px 0}
.ok{color:#7dff9b}.bad{color:#ff8a80}.warn{color:#ffd54a}
#msg{min-height:20px;margin:8px 0}
.pill{display:inline-block;border-radius:10px;padding:1px 9px;font-size:13px;background:#244a31;margin-left:6px}
</style><div id="w"><div id="top"></div><div id="body"></div><div id="foot"></div></div>
<script>
var S=@@STATE@@,LAST={};
function $(i){return document.getElementById(i);}
function esc(t){return String(t==null?'':t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function net(a,b,c){if(window.py_net){return py_net(a,b===undefined?'':b,c===undefined?'':c);}}
var PRESS=0,DEALT=0;document.addEventListener('pointerdown',function(){PRESS=Date.now();},true);['pointerup','pointercancel'].forEach(function(n){document.addEventListener(n,function(){setTimeout(function(){PRESS=0;},150);},true);});
function dealGo(){if(Date.now()-DEALT<4000){return;}DEALT=Date.now();net('start');}
function setR(id,h){if(PRESS&&Date.now()-PRESS<2500){return;}if(LAST[id]!==h){LAST[id]=h;$(id).innerHTML=h;}}
function copy(id){var e=$(id);e.focus();e.select();try{if(navigator.clipboard){navigator.clipboard.writeText(e.value);}else{document.execCommand('copy');}}catch(x){document.execCommand('copy');}var b=$(id+'b');if(b){b.textContent='Copied';setTimeout(function(){b.textContent='Copy';},1500);}}
function nm(){var e=$('nm');return e?e.value.trim():'';}
function saveName(){net('name',nm());}
var RULES='<div class="card sm"><b>Rules at this table.</b> The hands are the ones in the book. A thrown tile can only be taken for a pung, a kong or Mah Jong (no chows). There is no scoring: the first player to go out wins the hand. If two people want the same tile, Mah Jong beats a pung or kong. The host runs the game on their computer and each guest sees only their own tiles. Everyone needs the same version of the game.</div>';
function renderChoose(){
 setR('top','<h1>Play online with friends</h1><p>One of you hosts the game and the others join, by swapping short codes over WhatsApp, Facebook or Instagram. You need at least two people, and up to four can play. Empty seats are filled by computer players.</p>');
 if(!$('nm')){setR('body','<div class="card"><div class="row"><b>Your name:</b> <b>'+esc(S.name)+'</b><input id="nm" type="hidden" value="'+esc(S.name)+'"> <span class="sm">Friends will see this at the table.</span></div></div>'+
  '<button class="big" onclick="saveName();net(\'host\')"><b>Host a game</b><span>Your computer runs the game and you invite your friends</span></button>'+
  '<button class="big" onclick="saveName();net(\'join\')"><b>Join a friend\'s game</b><span>Your friend gives you an invitation code</span></button>');}
 setR('foot','<div id="msg" class="bad">'+esc(S.msg)+'</div><button onclick="net(\'back\')">&larr; Back to the game</button>');
}
function slotHtml(s,i){
 var h='<div class="card"><div class="row"><b>'+(s.name?esc(s.name):'Friend '+(i+1))+'</b>';
 var st=s.state;
 if(st==='invited'){h+='<span class="pill">invitation sent</span></div><p class="sm">1. Copy this code and send it to your friend (WhatsApp, Facebook, Instagram...).</p>'+
   '<textarea id="c'+i+'" readonly onclick="this.select()">'+esc(s.code)+'</textarea><div class="row"><button id="c'+i+'b" onclick="copy(\'c'+i+'\')">Copy</button></div>'+
   '<p class="sm">2. Your friend replies with a code of their own. Paste it here:</p><textarea id="r'+i+'" placeholder="Paste your friend\'s reply code here"></textarea>'+
   '<div class="row"><button onclick="net(\'reply\',\''+s.id+'\',$(\'r'+i+'\').value)">Connect</button><button onclick="net(\'cancel\',\''+s.id+'\')">Cancel</button></div><p class="sm">The codes stop working after a few minutes, so do this while your friend is at their computer.</p>';}
 else if(st==='connecting'){h+='<span class="pill warn">connecting...</span></div><p class="sm">Trying to reach '+esc(s.name)+'. This can take up to 45 seconds.</p><div class="row"><button onclick="net(\'cancel\',\''+s.id+'\')">Cancel</button></div>';}
 else if(st==='linked'||st==='seated'){h+='<span class="pill ok">connected'+(s.rtt!=null?' ('+s.rtt+' ms)':'')+'</span></div><div class="row"><span class="sm">'+(s.rtt!=null&&s.rtt>400?'Slow connection: the game may feel laggy.':'Connection is good.')+(st==='seated'?' Sitting at the table.':' Will be seated at the next deal.')+'</span><button onclick="net(\'kick\',\''+s.id+'\')">Remove</button></div>';}
 else if(st==='rejected'){h+='<span class="pill bad">not allowed in</span></div><p class="bad sm">That player has a different version of the game, so they cannot join. They need to install the same Setup file as you.</p><div class="row"><button onclick="net(\'cancel\',\''+s.id+'\')">Clear</button></div>';}
 else if(st==='dropped'){h+='<span class="pill bad">lost connection</span></div><p class="sm">A computer player has taken their seat. They can rejoin with a new invitation.</p><div class="row"><button onclick="net(\'cancel\',\''+s.id+'\')">Clear</button></div>';}
 else{h+='<span class="pill bad">did not connect</span></div><p class="sm">The connection could not be made. Try a new invitation. If it keeps failing, ask your friend to check that the game is allowed through their firewall. A free helper such as Tailscale or ZeroTier (which put you both on one private network) also works, but is not needed in most homes.</p><div class="row"><button onclick="net(\'cancel\',\''+s.id+'\')">Clear</button></div>';}
 return h+'</div>';
}
function renderHost(){
 var H=S.host,n=0,live=0,i;
 var net_=H.status==='starting'?'<span class="warn">Getting your connection ready...</span>':H.status==='nonet'?'<span class="bad">Could not start online play on this computer.</span>':H.status==='lan'?'<span class="warn">Could not find your public internet address, so only friends on your own home network can join.</span>':'<span class="ok">Your connection is ready.</span>';
 var h='<div class="card"><div class="row"><b>Your name:</b> <b>'+esc(S.name)+'</b><input id="nm" type="hidden" value="'+esc(S.name)+'"></div><div style="margin-top:6px">'+net_+'</div></div>';
 for(i=0;i<H.slots.length;i++){h+=slotHtml(H.slots[i],i);if(H.slots[i].state==='linked'||H.slots[i].state==='seated'){live++;}if(H.slots[i].state!=='failed'&&H.slots[i].state!=='rejected'&&H.slots[i].state!=='dropped'){n++;}}
 if(H.status!=='starting'&&H.status!=='nonet'&&n<3){h+='<div class="row"><button onclick="net(\'invite\')">+ Invite a friend</button></div>';}
 if(!$('nm')||LAST.hostkey!==H.status+'|'+H.slots.length+'|'+H.slots.map(function(s){return s.id+s.state+(s.rtt!=null?'p':'');}).join(',')){
   var focus=document.activeElement&&document.activeElement.id,vals={};['nm'].concat(H.slots.map(function(s,k){return 'r'+k;})).forEach(function(id){if($(id)){vals[id]=$(id).value;}});
   $('body').innerHTML=h;LAST.hostkey=H.status+'|'+H.slots.length+'|'+H.slots.map(function(s){return s.id+s.state+(s.rtt!=null?'p':'');}).join(',');
   for(var k in vals){if($(k)){$(k).value=vals[k];}}if(focus&&$(focus)){$(focus).focus();}
 }
 var ready=live>0;
 setR('top','<h1>Host a game</h1><div class="row dealtop"><button class="go" '+(ready?'':'disabled')+' onclick="dealGo()">'+(Date.now()-DEALT<8000?'Dealing...':(S.inplay?'Back to the game':(S.siam?'Start Siamese':'Deal')))+'</button></div>'+(ready?'':'<p class="sm">You need at least one friend connected before you can deal.</p>'));
 setR('foot','<div class="card"><div class="row"><label><input type="checkbox" '+(H.noaids?'':'checked')+' onchange="net(\'aids\',this.checked?1:0)"> Hints for everyone</label>'+
  '<span class="sm">(hints, locked sets and auto-declare; each player can still turn their own off)</span></div>'+
  '<div class="row"><label>Time to claim a tile: <select onchange="net(\'timer\',this.value)"><option value="0"'+(H.timer==0?' selected':'')+'>wait for everyone</option><option value="10"'+(H.timer==10?' selected':'')+'>10 seconds</option><option value="20"'+(H.timer==20?' selected':'')+'>20 seconds</option><option value="30"'+(H.timer==30?' selected':'')+'>30 seconds</option></select></label></div></div>'+RULES+
  '<div id="msg" class="bad">'+esc(S.msg)+'</div><div class="row"><button onclick="net(\'choose\')">&larr; Back</button><button onclick="net(\'back\')">Back to the game</button></div>');
}
function renderJoin(){
 var G=S.guest;
 setR('top','<h1>Join a friend\'s game</h1>');
 if(!G){
  if(!$('nm')||LAST.jk!=='in'){LAST.jk='in';$('body').innerHTML='<div class="card"><div class="row"><b>Your name:</b> <b>'+esc(S.name)+'</b><input id="nm" type="hidden" value="'+esc(S.name)+'"></div></div><div class="card"><p class="sm">Paste the invitation code your friend sent you:</p><textarea id="ic" placeholder="Invitation code"></textarea><div class="row"><button class="go" style="font-size:16px;padding:8px 22px" onclick="saveName();net(\'gjoin\',nm(),$(\'ic\').value)">Join</button></div></div>';}
  setR('foot','<div id="msg" class="bad">'+esc(S.msg)+'</div>'+RULES+'<button onclick="net(\'choose\')">&larr; Back</button>');
  return;}
 LAST.jk='';
 var h='<div class="card"><b>Game hosted by '+esc(G.host)+'</b>';
 if(G.status==='starting'){h+='<p class="warn">Getting ready...</p>';}
 else if(G.status==='joining'){h+='<p>Now send this reply code back to '+esc(G.host)+' and keep this window open.</p><textarea id="rc" readonly onclick="this.select()">'+esc(G.reply)+'</textarea><div class="row"><button id="rcb" onclick="copy(\'rc\')">Copy</button></div><p class="sm warn">Connecting... waiting for '+esc(G.host)+' to paste your reply code.</p>';}
 else if(G.status==='rejected'){h+='<p class="bad">'+esc(G.msg)+'</p>';}
 else if(G.status==='lost'){h+='<p class="bad">'+esc(G.msg)+'</p>';}
 else{h+='<p class="ok">'+esc(G.msg)+'</p>';}
 h+='</div>';
 setR('body',h);
 setR('foot','<button onclick="net(\'leave\')">Cancel</button>');
}
window.O_update=function(st){S=st;render();};
function render(){if(S.lobby==='host'){renderHost();}else if(S.lobby==='join'){renderJoin();}else{renderChoose();}}
var LM='';
(function(){var o=window.O_update;window.O_update=function(st){if(st.lobby!==LM){LM=st.lobby;LAST={};$('body').innerHTML='';}o(st);};})();
LM=S.lobby;render();
</script>"""


# ---------------------------------------------------------------- the lobby page
LOBBY_HTML = r"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Play online</title>
<style>
html,body{margin:0;height:100%;background:#0e1f15;color:#eaf3ec;font-family:Segoe UI,Arial,sans-serif}
#w{max-width:720px;margin:0 auto;padding:22px 18px 40px}
h1{font-size:26px;margin:0 0 4px;color:#ffd54a}
.sub{color:#9fb3a5;font-size:14px;margin-bottom:16px}
.card{background:#16301f;border:1px solid #2f5a3f;border-radius:12px;padding:14px 16px;margin:12px 0}
.card h3{margin:0 0 8px;font-size:16px;color:#cfe8d6}
button{font:inherit;cursor:pointer;border-radius:9px;border:1px solid #4d6a57;background:#24402e;color:#fff;padding:8px 14px}
button:hover{background:#2f5a3f;border-color:#ffd54a}
button.big.flash{animation:bgflash 1s ease-in-out infinite}
button.big small.cn{display:block;font-size:12px;font-weight:600;color:#000;margin-top:2px}
@keyframes bgflash{0%,100%{box-shadow:0 0 6px #19e04a88}50%{box-shadow:0 0 22px 4px #39ff6a;filter:brightness(1.35)}}
button.big{background:#19e04a;color:#03210b;border-color:#8dffab;font-weight:800;font-size:17px;padding:10px 26px}
button.big:hover{background:#3df06a}
button.sm{padding:5px 10px;font-size:13px}
button.lnk{background:none;border:0;color:#9fd3a8;text-decoration:underline;padding:4px}
input,textarea,select{font:inherit;background:#0f2017;color:#fff;border:1px solid #4d6a57;border-radius:8px;padding:8px 10px;box-sizing:border-box}
textarea{width:100%;height:64px;resize:none;font-family:Consolas,monospace;font-size:14px}
input.w{width:100%}
.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:6px 0}
.st{font-size:14px;color:#cfe8d6}.ok{color:#7dff9c}.bad{color:#ff9a8a}.warn{color:#ffd54a}
.msg{background:#3b2f0a;border:1px solid #ffd54a;color:#ffe9a6;border-radius:10px;padding:8px 12px;margin:10px 0}
.pl{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:6px 0;border-top:1px solid #244a33}
.pl:first-of-type{border-top:0}
small{color:#9fb3a5}
ol{margin:6px 0 0 18px;padding:0;color:#cfe8d6;font-size:14px;line-height:1.5}
</style>
<div id="w"></div>
<script>
var S=@@STATE@@,$=function(i){return document.getElementById(i);};
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function net(a,b,c){if(window.py_net){return py_net(a,b===undefined?'':b,c===undefined?'':c);}}
function copy(id){var e=$(id);if(!e){return;}e.focus();e.select();var ok=false;
 try{if(navigator.clipboard){navigator.clipboard.writeText(e.value);ok=true;}}catch(x){}
 if(!ok){try{document.execCommand('copy');}catch(x){}}
 var b=$(id+'b');if(b){b.textContent='Copied';setTimeout(function(){b.textContent='Copy';},1500);}}
function nameBox(){return '<div class="card"><div class="row">Playing as <b>'+esc(S.name)+'</b><input id="nm" type="hidden" value="'+esc(S.name)+'"></div><small>Friends see this name at the table. To change it, use "Not you? Switch player" on the welcome screen.</small></div>';}
function head(t,s){return (t?'<h1>'+t+'</h1>':'')+'<div class="sub">'+s+'</div>'+(S.msg?'<div class="msg">'+esc(S.msg)+'</div>':'');}
var STN={invited:'Waiting for you to send the code',connecting:'Connecting...',linked:'Connected: will sit in at the next hand',seated:'At the table',dropped:'Lost the connection',failed:'Could not connect',rejected:'Needs the same version'};
function msgFor(name,code){return 'Hi'+(name?' '+name:'')+'! Come and play Mah Jong with me. In the game choose "Play online with friends", then "Join a game", and paste this whole code:\n\n'+code;}
function copyMsg(id,name){var c=$('c'+id);if(!c){return;}var t=$('mt');t.value=msgFor(name,c.value);t.focus();t.select();var ok=false;
 try{if(navigator.clipboard){navigator.clipboard.writeText(t.value);ok=true;}}catch(x){}
 if(!ok){try{document.execCommand('copy');}catch(x){}}
 var b=$('m'+id+'b');if(b){b.textContent='Copied';setTimeout(function(){b.textContent='Copy message';},1500);}}
var FAILTXT='No connection was made. Make a new invitation and try again, sending the reply back as soon as you have it. If it keeps failing, one of you may be on a phone hotspot, a work or school network, or another network that blocks direct connections: try a different network.';
function hostView(){
 var h=S.host,t=head('Host a game','Your computer runs the game. Friends see only their own tiles.');
 if(h.status==='starting'){return t+'<div class="card st">Getting ready...</div>';}
 if(h.status==='nonet'){return t+'<div class="card"><span class="bad">Could not open the network.</span><br><small>Check that this computer is online. If a firewall window appeared, choose Allow.</small></div><button onclick="net(\'choose\')">Back</button>';}
 t+='@@DEALROW@@'+nameBox();
 if(h.lan){t+='<div class="msg">Your internet address could not be found, so only friends on the same network (same house) can join. For friends elsewhere you can use a free tool such as Tailscale or ZeroTier to link the computers, then invite as normal.</div>';}
 t+='<textarea id="mt" style="position:absolute;left:-9999px;top:0;width:10px;height:10px" tabindex="-1"></textarea>';
 t+='<div class="card"><h3>Players</h3><div class="pl"><span><b>'+esc(S.name||'You')+'</b> (host)</span><span class="ok">Here</span></div>';
 h.slots.forEach(function(s){
  if(s.state==='invited'){
   t+='<div class="pl" style="display:block"><div class="st">Invitation'+(s.name?' for <b>'+esc(s.name)+'</b>':'')+' <small>(good for about 15 minutes; keep this page open)</small></div><ol><li>Copy the message (or just the code) and send it to your friend by WhatsApp, Facebook, Instagram or email.</li><li>They paste the code into their game. Their game then shows a reply code, which they send back to you.</li><li>Paste their reply code in the box below and press Connect. They should appear within a few seconds.</li></ol>'+
    '<textarea id="c'+s.id+'" readonly>'+esc(s.code||'Preparing the invitation...')+'</textarea><div class="row"><button class="sm" id="c'+s.id+'b" onclick="copy(\'c'+s.id+'\')">Copy code</button><button class="sm" id="m'+s.id+'b" onclick="copyMsg(\''+s.id+'\',\''+esc(s.name||'').replace(/\'/g,'')+'\')">Copy message</button><button class="sm lnk" onclick="net(\'cancel\',\''+s.id+'\')">Cancel</button></div>'+
    '<div class="row"><input id="r'+s.id+'" class="w" placeholder="Paste your friend\'s reply code here" style="flex:1"><button class="sm" onclick="net(\'reply\',\''+s.id+'\',$(\'r'+s.id+'\').value)">Connect</button></div></div>';
  }else{
   var cls=(s.state==='linked'||s.state==='seated')?'ok':(s.state==='connecting'?'warn':'bad');
   var btns='';
   if(s.state==='failed'){btns=(s.retry?'<button class="sm" onclick="net(\'retry\',\''+s.id+'\')">Try again</button> ':'')+'<button class="sm" onclick="net(\'kick\',\''+s.id+'\')">Clear</button>';}
   else if(s.state==='dropped'){btns=(s.back?'<button class="sm" onclick="net(\'reinvite\',\''+s.id+'\')">Re-invite</button> ':'')+'<button class="sm" onclick="net(\'kick\',\''+s.id+'\')">Clear</button>';}
   else if(s.state==='rejected'){btns='<button class="sm" onclick="net(\'kick\',\''+s.id+'\')">Clear</button>';}
   else{btns='<button class="sm" onclick="net(\'kick\',\''+s.id+'\')">Remove</button>';}
   t+='<div class="pl"><span><b>'+esc(s.name||'Friend')+'</b></span><span class="'+cls+'">'+esc(STN[s.state]||s.state)+(s.rtt!=null&&(s.state==='linked'||s.state==='seated')?' ('+s.rtt+' ms)':'')+'</span><span>'+btns+'</span></div>';
   if(s.state==='failed'){t+='<small class="bad" style="display:block;margin:0 0 6px">'+FAILTXT+'</small>';}
  }});
 var free=h.slots.filter(function(s){return s.state!=='failed'&&s.state!=='dropped'&&s.state!=='rejected';}).length<3;
 if(free){t+='<div class="row"><button onclick="net(\'invite\')">+ Invite a friend</button></div>';}
 t+='<small>Seats not taken by people are played by the computer. Up to 3 friends.</small></div>';
 if(h.friends&&h.friends.length&&free){t+='<div class="card"><h3>Your friends</h3><small>Friends who have joined you before. Choosing one makes an invitation with their name on it and a ready-to-send message.</small><div class="row" style="margin-top:8px">'+h.friends.map(function(f){return '<span style="display:inline-flex;gap:2px"><button class="sm" onclick="net(\'invitef\',this.getAttribute(\'data-n\'))" data-n="'+esc(f)+'">Invite '+esc(f)+'</button><button class="sm lnk" title="Forget '+esc(f)+'" onclick="net(\'unfriend\',this.getAttribute(\'data-n\'))" data-n="'+esc(f)+'">x</button></span>';}).join('')+'</div></div>';}
 t+='<div class="card"><h3>Table rules</h3><div class="st">Everyone plays the same rules: a discard can be claimed for a pung or kong (chows are built from your own tiles), and you win with any hand from the Players\' Companion.</div>'+
  '<div class="row"><label><input type="checkbox" id="aid" '+(h.noaids?'':'checked')+' onchange="net(\'aids\',this.checked?1:0)"> Hints on for everyone</label></div><small>You can change this at any time during the game from the Chat box.</small>'+
  '<div class="row"><label>Time to claim a discard: <select id="tm" onchange="net(\'timer\',this.value)">'+[[0,'No limit (wait for everyone)'],[10,'10 seconds'],[20,'20 seconds'],[30,'30 seconds']].map(function(o){return '<option value="'+o[0]+'"'+(h.timer==o[0]?' selected':'')+'>'+o[1]+'</option>';}).join('')+'</select></label></div></div>';
 var act=h.slots.filter(function(s){return s.state!=='failed'&&s.state!=='dropped'&&s.state!=='rejected';}),lnk=act.filter(function(s){return s.state==='linked'||s.state==='seated';}),flash=!S.inplay&&lnk.length>0;
 t=t.replace('@@DEALROW@@','<div class="row dealtop"><button class="big'+(flash?' flash':'')+'" onclick="dealGo()">'+(Date.now()-DEALT<8000?'Dealing...':(S.inplay?'Back to the game':(S.siam?'Start Siamese':'Deal the cards')))+(flash?'<small class="cn">'+(lnk.length===act.length?'All players are now connected':lnk.length+' of '+act.length+' connected, others still joining')+'</small>':'')+'</button><button class="lnk" onclick="net(\'back\')">Back to the game screen</button>'+(h.active?'<button class="lnk" onclick="net(\'finish\')">Stop online play</button>':'')+'</div>');
 return t;}
function joinView(){
 var g=S.guest,t=head('Join a game','Use the invitation code your friend sent you.');
 if(!g||g.status==='rejected'||(g.status==='lost'&&!g.reply)){
  t+=nameBox()+'<div class="card"><h3>Invitation code</h3><textarea id="inv" placeholder="Paste the invitation code here"></textarea>'+
   (g&&g.msg?'<div class="msg">'+esc(g.msg)+'</div>':'')+
   '<div class="row"><button class="big" onclick="net(\'gjoin\',$(\'nm\').value,$(\'inv\').value)">Join</button><button class="lnk" onclick="net(\'choose\')">Back</button></div></div>';
  return t;}
 var w=g.waited||0,showrep=g.reply&&g.status!=='connected';
 t+='<div class="card"><h3>Connecting to '+esc(g.host||'the host')+'</h3>';
 if(g.status==='connected'){t+='<div class="st ok">'+esc(g.msg||'Connected.')+'</div>';}
 else if(!showrep){t+='<div class="st warn">Connecting... this usually takes a few seconds.</div>';}
 else{t+='<div class="msg">Almost there. Send this reply code to '+esc(g.host||'the host')+' (the same chat as the invitation) and keep this page open. When they paste it, you will be connected.</div><textarea id="rep" readonly>'+esc(g.reply)+'</textarea><div class="row"><button class="sm" id="repb" onclick="copy(\'rep\')">Copy</button></div>';
  if(w>=60){t+='<small class="bad" style="display:block;margin-top:6px">Still nothing. If the host sees "Could not connect", ask them for a new invitation and start again. If it keeps failing, one of you may be on a phone hotspot, a work or school network, or another network that blocks direct connections: try a different network.</small>';}}
 if(g.status!=='connected'&&g.status!=='joining'){t+='<div class="st warn">'+esc(g.msg||'')+'</div>';}
 t+='<div class="row">'+(S.siam&&S.inplay?'<button class="big" onclick="net(\'back\')">Back to the game</button>':'')+'<button class="sm" onclick="net(\'leave\')">'+(S.siam&&S.inplay?'Leave game':'Cancel')+'</button></div></div>';
 return t;}
function chooseView(){
 return head(S.siam?'':'Play online with up to 4 friends','')+nameBox()+
 '<div class="card"><div class="row"><button class="big" onclick="net(\'name\',$(\'nm\').value);net(\'host\')">Host a game</button><button class="big" style="background:#ffd54a;border-color:#ffe48a" onclick="net(\'name\',$(\'nm\').value);net(\'join\')">Join a game</button></div>'+
 '<small>Hosting: your computer runs the table. Joining: paste the invitation code a friend sent you.</small></div><div class="row"><button class="lnk" onclick="net(\'back\')">'+(S.siam?'Back to the menu':'Back to the game screen')+'</button></div>';}
var PRESS=0,DEALT=0;document.addEventListener('pointerdown',function(){PRESS=Date.now();},true);['pointerup','pointercancel'].forEach(function(n){document.addEventListener(n,function(){setTimeout(function(){PRESS=0;},150);},true);});
function dealGo(){if(Date.now()-DEALT<4000){return;}DEALT=Date.now();net('start');}
function render(){
 if(PRESS&&Date.now()-PRESS<2500){return;}
 var keep={},ae=document.activeElement,aid=ae&&ae.id,ss=null,se=null;
 Array.prototype.forEach.call(document.querySelectorAll('input[type=text],input:not([type]),textarea'),function(e){if(e.id&&!e.readOnly){keep[e.id]=e.value;}});
 if(ae&&ae.selectionStart!==undefined){ss=ae.selectionStart;se=ae.selectionEnd;}
 var nh=S.lobby==='host'?hostView():(S.lobby==='join'||S.lobby==='lost'?joinView():chooseView());
 if(nh===window.LASTW&&$('w').firstChild){return;}
 window.LASTW=nh;var kp=['roomcard','joincard'].map(function(i){var e=$(i);if(e&&e.parentNode){e.parentNode.removeChild(e);}return e;}).filter(Boolean);$('w').innerHTML=nh;kp.forEach(function(e){var f=$('w').querySelector('.card');if(f&&f.nextSibling){$('w').insertBefore(e,f.nextSibling);}else{$('w').appendChild(e);}});
 for(var k in keep){var e=$(k);if(e&&!(k==='nm')){e.value=keep[k];}else if(e&&k==='nm'&&document.activeElement===null){}}
 if(keep.nm!==undefined&&$('nm')&&aid==='nm'){$('nm').value=keep.nm;}
 if(aid&&$(aid)){$(aid).focus();try{$(aid).setSelectionRange(ss,se);}catch(x){}}}
window.O_update=function(s){S=s;render();};
render();
</script>"""
