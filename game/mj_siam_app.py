# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""
mj_siam_app.py - runs the two-player Siamese game on its own page (an addition: the normal game screens are not touched).
"""
import json
from webshim import queue, threading, time

import numpy as np

import mj_engine as E
import mj_siam_page
import mj_siamese as S


def codes(L):
    N = E.TR.NAMES + ["JK"]
    return [N[t] for t in sorted(L)]


_FAMS = None
_FAMOF = None


def fam_list():
    """[(id, label)] in the book's own order (the same order as the rest of the game)."""
    global _FAMS
    if _FAMS is None:
        try:
            _FAMS = [(f[0], f[1]) for f in E.TR.family_order()]
        except Exception:
            _FAMS = []
    return _FAMS


def fam_map():
    """hand name -> id of the first book family that lists it"""
    global _FAMOF
    if _FAMOF is None:
        _FAMOF = {}
        try:
            for f in E.TR.family_order():
                for nm in f[4]:
                    _FAMOF.setdefault(nm, f[0])
        except Exception:
            pass
    return _FAMOF



class EP:
    """One person's end of the game: what they are being asked, their suggestions, their queue of taps."""

    def __init__(self):
        self.q = queue.Queue()
        self.waiting = None
        self.claim = None
        self.wins = []
        self.kongs = []
        self.pins = [None, None]
        self.pick = 0
        self.cache = {}
        self.auto = False
        self.msg = ""
        self.nextp = False
        self.frq = 0.0
        self.isf = False
        self.fadd = ""


class SiamUI:
    """What the game calls on for the human players; also pushes the screens (seat 0 here, seat 1 over the link)."""

    def __init__(self, app, practice=False):
        self.app = app
        self.ep = [EP(), EP()]
        self.demo = False
        self.msg = ""
        self.mk = None
        self.dmv = None
        self.sg = None
        self.quit = False
        self.last = None
        self.myface = 0
        self.nlast = 0
        self.chat = []             # (who, name, text) for the two players' chat
        self.online = False        # a friend plays seat 1 over the link
        self.slot1 = None          # the friend's slot while they are at the table
        self.rf = 0
        self.sent = ""
        self.running = False

    # ---- the engine's hooks
    def banned(self):
        return []

    @property
    def auto(self):
        return self.ep[0].auto or self.demo

    def isauto(self, p):
        if self.demo and not (self.online and 1 in self.sg.humans):
            self.demo = False
        return bool(self.demo or (self.ep[p].auto and p == 0))

    def set_demo(self, on):
        on = bool(on) and self.online and self.sg is not None and 1 in self.sg.humans
        if on == self.demo:
            return
        self.demo = on
        for e in self.ep:
            e.q.put(("auto",))
        self.push()

    def log(self, m):
        self.msg, self.mk = m, None
        self.push()

    def on_deal(self):
        self.last = None
        self.msg, self.mk = "", None
        for e in self.ep:
            e.nextp = False
        self.push()
        self.pause(0.6)

    def on_draw(self, p):
        self.push()
        if self.auto:
            self.pause(1.0)

    def on_discard(self, p, t):
        self.nlast += 1
        tn = (E.TR.NAMES + ["JK"])[t]
        self.last = {"tile": tn, "by": p, "n": self.nlast}
        self.mk, self.dmv = "d", (p, tn)
        self.push()
        self.pause(2.4 if self.auto else (0.8 if (p and not self.online) else (0.5 if self.online else 0.2)))

    def on_claim(self, q, kind):
        self.push()
        self.pause(2.2 if self.auto else 0.8)

    def on_kong(self, p):
        self.push()
        self.pause(1.6 if self.auto else 0.6)

    def on_done(self, p):
        self.push()
        self.pause(3.0 if self.auto else 1.2)

    def on_over(self):
        for e in self.ep:
            e.waiting = None
        self.push()

    def msg_for(self, p):
        e = self.ep[p]
        if e.msg:
            return e.msg
        if self.mk == "d" and self.dmv:
            q, tn = self.dmv
            return ("You throw " if q == p else self.sg.names[q] + " throws ") + tn
        return self.msg

    # ---- the friend at seat 1
    def remote_up(self):
        s = self.slot1
        try:
            return bool(s is not None and not s.dropped and s.link.up())
        except Exception:
            return False

    def refresh(self, sg):
        """Called by the game each turn: notice a friend leaving (the computer takes over) or coming back."""
        if not self.online:
            return
        s = self.slot1
        if s is not None and not self.remote_up():
            nm = sg.names[1]
            sg.humans.discard(1)
            s.last_seat, s.seat = 1, None
            self.slot1 = None
            self.ep[1].waiting, self.ep[1].claim, self.ep[1].msg = None, None, ""
            sg.names[1] = nm + " (computer)"
            self.msg, self.mk = f"{nm} left the game. A computer player now plays their two hands.", None
            self.push()
        if self.slot1 is None:
            hub = self.app.hub
            for s in hub.slots:
                try:
                    ok = s.state in ("linked", "seated") and not s.dropped and s.link.up()
                except Exception:
                    ok = False
                if ok:
                    import mj_online
                    nm = s.name or "Friend"
                    if nm == sg.names[0]:
                        nm += " 2"
                    back = sg.names[1].endswith("(computer)") or sg.hand_no > 0
                    sg.names[1] = nm
                    sg.faces[1] = s.face or mj_online.face_for(nm)
                    s.seat, s.state = 1, "seated"
                    self.slot1 = s
                    self.ep[1] = EP()
                    sg.humans.add(1)
                    self.sent = ""
                    try:
                        s.link.send({"t": "siam", "on": 1})
                    except Exception:
                        pass
                    if back and sg.hand_no > 0:
                        self.msg, self.mk = f"{nm} has joined and takes over their two hands.", None
                    self.push()
                    break

    def pause_between(self):
        pass

    def pause(self, s):
        end = time.time() + s
        while time.time() < end:
            self.chk()
            time.sleep(0.05)
        if self.online:
            self.refresh(self.sg)

    def chk(self):
        if self.app.quit or self.quit or self.app.f.get("quit") or self.app.web.closed.is_set():
            raise E.Quit

    def get(self, p=0):
        while True:
            self.chk()
            if self.online:
                if p == 1 and not self.remote_up():
                    return ("drop",)
                if time.time() - self.rf > 1.0:
                    self.rf = time.time()
                    self.refresh(self.sg)
                    if p == 1 and not self.remote_up():
                        return ("drop",)
            try:
                return self.ep[p].q.get(timeout=0.1)
            except queue.Empty:
                pass

    # ---- the human's turn (p = which person is being asked)
    def auto_turn(self, sg, kongs, p=0):
        b = sg.bots[p]
        b.arrange()
        wins = sg.find_win(p)
        if wins and b.accept_win(wins):
            return ("mahjong", wins[0][0])
        return b.turn(kongs)

    def s_turn(self, sg, kongs, wins, p=0):
        ep = self.ep[p]
        if self.isauto(p):
            ep.waiting = None
            self.push()
            return self.auto_turn(sg, kongs, p)
        ep.waiting = "discard"
        ep.kongs = codes(kongs)
        ep.wins = [{"h": w[0], "name": E.TR.HANDS[w[1][0]][0], "page": E.TR.HANDS[w[1][0]][1]} for w in wins]
        ep.claim = None
        ep.msg = "Your turn: tap a tile to throw it away, or move tiles between your two hands."
        self.push()
        try:
            while True:
                a = self.get(p)
                if a[0] == "drop":
                    ep.waiting = None
                    return self.auto_turn(sg, kongs, p)
                if a[0] == "auto" and self.isauto(p):
                    ep.waiting = None
                    return self.auto_turn(sg, kongs, p)
                sgp = sg.pool(p)
                if a[0] == "discard" and a[1] in self.idx and self.idx[a[1]] in sgp:
                    ep.waiting = None
                    return ("discard", self.idx[a[1]])
                if a[0] == "kong" and a[1] in self.idx and self.idx[a[1]] in kongs:
                    ep.waiting = None
                    return ("kong", self.idx[a[1]])
                if a[0] == "mahjong":
                    for w in wins:
                        if w[0] == a[1]:
                            ep.waiting = None
                            return ("mahjong", w[0])
        finally:
            ep.msg = ""

    def s_claim(self, sg, t, frm, o, p=0):
        ep = self.ep[p]
        if self.isauto(p):
            a = sg.bots[p].claim(t, o)
            return (a[0], a[1]) if a else None
        ep.waiting = "claim"
        slots = o["slots"]
        ep.claim = {"tile": (E.TR.NAMES + ["JK"])[t], "pung": o["pung"], "kong": o["kong"], "slots": slots, "win": []}
        ep.msg = ""
        self.push()
        while True:
            a = self.get(p)
            if a[0] == "drop":
                ep.waiting, ep.claim = None, None
                r = sg.bots[p].claim(t, o)
                return (r[0], r[1]) if r else None
            if a[0] == "auto" and self.isauto(p):
                ep.waiting, ep.claim = None, None
                r = sg.bots[p].claim(t, o)
                return (r[0], r[1]) if r else None
            if a[0] == "pass":
                break
            if a[0] == "claim" and a[1] in ("pung", "kong") and o.get(a[1]) and a[2] in slots:
                ep.waiting, ep.claim = None, None
                return (a[1], a[2])
        ep.waiting, ep.claim = None, None
        self.push()
        return None

    def s_win_claim(self, sg, t, frm, wins, p=0):
        ep = self.ep[p]
        if self.isauto(p):
            ep.pick = 0
            return sg.bots[p].accept_win(wins)
        ep.waiting = "claim"
        ep.claim = {"tile": (E.TR.NAMES + ["JK"])[t], "pung": False, "kong": False, "slots": [],
                    "win": [{"i": i, "h": w[0], "name": E.TR.HANDS[w[1][0]][0], "page": E.TR.HANDS[w[1][0]][1]} for i, w in enumerate(wins)]}
        self.push()
        while True:
            a = self.get(p)
            if a[0] == "drop":
                ep.waiting, ep.claim = None, None
                ep.pick = 0
                return sg.bots[p].accept_win(wins)
            if a[0] == "auto" and self.isauto(p):
                ep.waiting, ep.claim = None, None
                ep.pick = 0
                return sg.bots[p].accept_win(wins)
            if a[0] == "pass":
                ep.waiting, ep.claim = None, None
                self.push()
                return False
            if a[0] == "win" and 0 <= int(a[1]) < len(wins):
                ep.pick = int(a[1])
                ep.waiting, ep.claim = None, None
                return True

    def s_pick_win(self, sg, wins, p=0):
        return wins[min(self.ep[p].pick, len(wins) - 1)]

    # ---- coach: the best hands for one of my racks
    def coach(self, sg, h, p=0):
        ep = self.ep[p]
        key = (h, tuple(sorted(sg.rack[p][h])), tuple((s["type"], s["kind"]) for s in sg.sets[p][h]), ep.pins[h], sg.wind_of(p))
        if key in ep.cache:
            return ep.cache[key]
        tb = E.TABLE
        v = np.clip(sg.vec_slot(p, h), 0, 4).astype(np.int8)
        valid = ((tb.wind == -1) | (tb.wind == sg.wind_of(p))) & tb.nc
        if sg.exposed_slot(p, h):
            valid &= tb.expo[tb.hand]
        em = sg.emask_slot(p, h)
        if em:
            valid &= (tb.pm & np.uint64(em)) == np.uint64(em)
        if ep.pins[h] is not None:
            valid &= tb.hand == ep.pins[h]
        need = np.maximum(tb.V - v[None, :], 0).sum(axis=1, dtype=np.int16)
        need = np.where(valid, need, 99)
        idx = np.nonzero(need < 99)[0]
        sel = idx[np.argsort(need[idx], kind="stable")]
        out, seen = [], set()
        N = E.TR.NAMES
        famof = fam_map()
        for r in sel:
            hi = int(tb.hand[r])
            if hi in seen:
                continue
            seen.add(hi)
            miss = np.maximum(tb.V[r] - v, 0)
            tl = []
            for t in range(34):
                c = int(tb.V[r][t])
                for k in range(c):
                    tl.append([N[t], 1 if k >= c - int(miss[t]) else 0])      # 1 = still needed
            out.append({"i": hi, "name": E.TR.HANDS[hi][0], "page": E.TR.HANDS[hi][1], "away": int(need[r]),
                        "tiles": tl, "desc": E.TR.HANDS[hi][4], "f": famof.get(E.TR.HANDS[hi][0], "")})
            if len(out) >= 200:
                break
        if len(ep.cache) > 60:
            ep.cache.clear()
        ep.cache[key] = out
        return out

    # ---- the screen (as seen by person p: p is "me", the other seat is "opp")
    def state(self, p=0):
        sg = self.sg
        o = 1 - p
        ep = self.ep[p]
        N = E.TR.NAMES + ["JK"]
        if sg is None or (sg.hand_no == 0 and "problem" not in self.msg):
            return {"phase": "idle"}
        rel = lambda x: 0 if x == p else 1
        with sg.lk:
            def setl(L):
                return [{"t": [N[t] for t in s["tiles"]], "k": s["kind"], "c": bool(s["conc"])} for s in L]

            def donel(d):
                return None if d is None else {"name": E.TR.HANDS[d["hand"]][0], "page": E.TR.HANDS[d["hand"]][1], "tiles": [N[t] for t in d["tiles"]],
                                               "sets": setl(d["sets"])}
            last = None
            if self.last:
                last = dict(self.last)
                last["by"] = rel(last["by"])
            st = {"phase": "over" if sg.over else "play", "me": sg.names[p], "opp": sg.names[o], "faces": [sg.faces[p], sg.faces[o]],
                  "wall": max(sg.wall_left(), 0), "turn": rel(sg.turn), "dealer": rel(sg.dealer), "hand_no": sg.hand_no,
                  "rack": [codes(sg.rack[p][0]), codes(sg.rack[p][1])],
                  "sets": [setl(sg.sets[p][0]), setl(sg.sets[p][1])],
                  "done": [donel(sg.done[p][0]), donel(sg.done[p][1])],
                  "osets": [setl(sg.sets[o][0]), setl(sg.sets[o][1])],
                  "odone": [donel(sg.done[o][0]), donel(sg.done[o][1])],
                  "ocount": [len(sg.rack[o][0]), len(sg.rack[o][1])],
                  "disc": [[[N[t], bool(c)] for t, c in sg.disc[q]] for q in (p, o)],
                  "drawn": N[sg.drawn] if (sg.drawn is not None and sg.turn == p and ep.waiting == "discard") else None,
                  "waiting": ep.waiting, "claim": ep.claim, "kongs": ep.kongs if ep.waiting == "discard" else [],
                  "wins": ep.wins if ep.waiting == "discard" else [], "msg": self.msg_for(p), "last": last, "fams": fam_list(),
                  "pins": ep.pins, "auto": ep.auto, "demo": bool(self.demo), "ofish": self.fishing(sg, o), "result": self.result_view(sg, p) if sg.over else None,
                  "online": self.online, "guest": p == 1, "chat": [[n, t, 1 if q == p else 0] for q, n, t in self.chat[-40:]], "nextp": [self.ep[p].nextp, self.ep[o].nextp],
                  "fr": {"ok": bool(self.online and 1 in sg.humans and not ep.isf), "name": sg.names[o], "got": bool(time.time() - self.ep[o].frq < 8 and not ep.isf), "fadd": ep.fadd}}
            try:
                st["coach"] = [self.coach(sg, h, p) if sg.done[p][h] is None else [] for h in (0, 1)]
            except Exception as e:
                print("coach problem:", e)
                st["coach"] = [[], []]
        return st

    def fishing(self, sg, o=1):
        """Is that player one tile away on a hand? (shown as a teaching aid, like the normal game)"""
        key = (o, tuple(sorted(sg.rack[o][0])), tuple(sorted(sg.rack[o][1])),
               tuple(tuple(sorted(s["type"] for s in sg.sets[o][h])) for h in (0, 1)), tuple(d is None for d in sg.done[o]))
        c = self.__dict__.setdefault("_fc", {})
        if c.get(o, (None,))[0] == key:
            return c[o][1]
        v = []
        for h in (0, 1):
            ok = False
            if sg.done[o][h] is None and sg.hand_no:
                try:
                    ok = sg.away(o, h) == 1
                except Exception:
                    ok = False
            v.append(ok)
        c[o] = (key, v)
        return v

    def result_view(self, sg, p=0):
        o = 1 - p
        r = sg.result or {}
        w = r.get("winner")
        t = ""
        if r.get("kind") == "win":
            t = ("You finished both hands: you win!" if w == p else sg.names[o] + " finished both hands and wins.")
        else:
            d = r.get("done", [0, 0])
            if r.get("why") == "more":
                t = f"The wall ran out. {'You' if w == p else sg.names[o]} finished more hands ({d[p]} to {d[o]}) and win{'' if w == p else 's'}."
            elif r.get("why") == "closer":
                a = r.get("away", [0, 0])
                t = (f"The wall ran out with one hand each. Your unfinished hand is {a[p]} tile{'s' if a[p] != 1 else ''} away, "
                     f"{sg.names[o]}'s is {a[o]}: {'you are closer and win!' if w == p else sg.names[o] + ' is closer and wins.'}")
            else:
                t = "The wall ran out and neither of you is ahead: a friendly draw."
        return {"text": t, "winner": None if w is None else (0 if w == p else 1), "kind": r.get("kind")}

    def push(self):
        app = self.app
        try:
            if app.role != "guest" and app.view == "siam":
                app.web.evaluate("(a)=>window.SM&&window.SM(a)", self.state(0))
        except Exception as e:
            print("siam push problem:", e)
        self.push_remote()

    def push_remote(self, force=False):
        if not (self.online and self.slot1 and self.remote_up()):
            return
        try:
            st = self.state(1)
            js = json.dumps(st, separators=(",", ":"))
            if force or js != self.sent:
                self.sent = js
                self.slot1.link.send({"t": "sst", "s": st})
        except Exception as e:
            print("siam remote push problem:", e)

    idx = {}


def init_idx():
    N = E.TR.NAMES + ["JK"]
    SiamUI.idx = {c: i for i, c in enumerate(N)}


# ------------------------------------------------------------------ page actions
def handle(app, act="", a=None, b=None, *x):
    """From the page on this device."""
    ui = app.siam
    if ui is None:
        return
    act = str(act)
    if app.role == "guest":
        if act == "back":
            ui.quit = True
        elif act == "lobby":
            app.show_lobby()
        elif act == "settings":
            app.go_game(ready=True, siamset=True)
        elif act in ("ready", "discard", "kong", "mahjong", "claim", "win", "pass", "next", "arr", "pin", "chat", "frq"):
            try:
                gs = app.guest
                if gs and gs.link and gs.link.up():
                    aa = a if isinstance(a, (str, int, float)) or a is None else list(a)
                    bb = b if isinstance(b, (str, int, float)) or b is None else list(b)
                    gs.link.send({"t": "sact", "a": [act, aa, bb]})
            except Exception as e:
                print("siam guest send problem:", e)
        return
    if act == "lobby":
        app.lobby_on = True
        app.show_lobby()
        return
    if act == "settings":
        app.go_game(ready=True, siamset=True)
        return
    if act == "demo":
        ui.set_demo(int(a or 0))
        return
    if act == "tourdone":
        app.tour_mark("s", "done")
        return
    do(app, ui, 0, act, a, b)


def remote_act(app, slot, a):
    """From the friend's page, over the link."""
    ui = app.siam
    if ui is None or not ui.online or slot is not ui.slot1:
        return
    try:
        act, x, y = (list(a) + [None, None])[:3]
        if act in ("ready", "discard", "kong", "mahjong", "claim", "win", "pass", "next", "arr", "pin", "chat", "frq"):
            do(app, ui, 1, str(act), x, y)
    except E.Quit:
        raise
    except Exception as e:
        print("siam remote action problem:", e)


def do(app, ui, p, act, a, b):
    sg = ui.sg
    ep = ui.ep[p]
    if ui.demo and act in ("discard", "kong", "mahjong", "claim", "win", "pass", "arr", "pin"):
        return
    try:
        if act == "ready":
            if p == 0:
                ui.push()
            else:
                ui.push_remote(True)
        elif act in ("discard", "kong"):
            ep.q.put((act, str(a)))
        elif act == "mahjong":
            ep.q.put(("mahjong", int(a)))
        elif act == "claim":
            ep.q.put(("claim", str(a), int(b)))
        elif act == "win":
            ep.q.put(("win", int(a)))
        elif act == "chat":
            t = str(a or "").strip()[:200]
            if t and ui.online:
                ui.chat.append((p, sg.names[p], t))
                ui.chat = ui.chat[-60:]
                ui.push()
        elif act == "frq":
            o = ui.ep[1 - p]
            if ui.online and not ep.isf and sg is not None and 1 in sg.humans:
                if time.time() - o.frq < 8:
                    ep.isf = o.isf = True
                    ep.fadd, o.fadd = sg.names[1 - p], sg.names[p]
                    try:
                        app.hub.friend_add(sg.names[1])
                    except Exception as e:
                        print("friend add problem:", e)
                else:
                    ep.frq = time.time()
                ui.push()
        elif act == "pass":
            ep.q.put(("pass",))
        elif act == "next":
            ep.q.put(("next",))
        elif act == "arr" and sg is not None:
            ids = SiamUI.idx
            A = [ids[c] for c in (a or []) if c in ids]
            B = [ids[c] for c in (b or []) if c in ids]
            sg.set_arrangement(p, A, B)
            ui.push()
        elif act == "pin":
            h = int(a)
            ep.pins[h] = None if (b is None or int(b) < 0) else int(b)
            ui.push()
        elif act == "auto" and p == 0 and not ui.online:
            ep.auto = not ep.auto
            ep.q.put(("auto",))
            ui.push()
        elif act == "go" and p == 0:
            app.f["siam_go"] = True
        elif act == "back" and p == 0:
            ui.quit = True
    except E.Quit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        print("siam action problem:", e)


def wait_next(ui, sg):
    """Between hands: carry on when every person at the table has pressed Next hand."""
    end = time.time() + 6
    for e in ui.ep:
        e.nextp = False
    ui.push()
    while True:
        ui.chk()
        ui.refresh(sg)
        humans = [p for p in (0, 1) if p in sg.humans]
        if (ui.demo or (ui.ep[0].auto and not ui.online)) and time.time() > end:
            return
        for p in humans:
            try:
                a = ui.ep[p].q.get(timeout=0.1)
            except queue.Empty:
                continue
            if a[0] == "next" and not ui.ep[p].nextp:
                ui.ep[p].nextp = True
                ui.push()
        if humans and all(ui.ep[p].nextp for p in humans):
            return


def game_thread(app, ui):
    try:
        sg = ui.sg
        ui.running = True
        while not (app.quit or ui.quit):
            res = sg.play_hand()
            ui.push()
            wait_next(ui, sg)
            if res and res.get("winner") is not None and res["winner"] != sg.dealer:
                sg.dealer = res["winner"]
    except E.Quit:
        pass
    except Exception:
        import traceback
        traceback.print_exc()
        ui.msg = "Sorry, the game hit a problem: " + traceback.format_exc()[-400:]
        ui.sg.over = True
        ui.push()
    ui.running = False


def show_page(app, learn=False):
    app.lobby_on = False
    app.view = "siam"
    app.web.set_content(mj_siam_page.page(learn))


def run(app, learn=False, online=False, tour=False):
    init_idx()
    ui = SiamUI(app)
    app.siam = ui
    ui.sg = S.SGame(ui, skill=app.set.get("skill", "Average"))
    try:
        nm = app.TU.players_get()["cur"]
        if nm:
            ui.sg.names[0] = nm
    except Exception:
        pass
    ui.sg.humans = {0}
    app.view = "siam"
    try:
        if online:
            run_online(app, ui)
            if app.f["quit"] or app.web.closed.is_set():
                app.shutdown()
            return
        app.web.set_content(mj_siam_page.page(learn, tour))
        while learn and not app.f.get("siam_go"):          # the Learn screen: wait for "Start playing"
            if app.f["quit"] or app.web.closed.is_set() or ui.quit:
                break
            time.sleep(0.1)
        if learn and not ui.quit:
            app.web.set_content(mj_siam_page.page(False))
        if not ui.quit:
            game_thread(app, ui)                            # runs here (the browser version has no threads)
    except KeyboardInterrupt:
        pass
    if app.f["quit"] or app.web.closed.is_set():
        app.shutdown()


def run_online(app, ui):
    """Siamese with a friend: the usual invitation lobby first, then the game on the Siamese page."""
    app.siam_online = True
    app.lobby, app.lobby_msg = "choose", ""
    app.show_lobby()
    while not (app.f["quit"] or app.quit or app.web.closed.is_set() or ui.quit):
        if app.role == "guest":
            if app.f.get("siam_gstart"):
                app.f["siam_gstart"] = False
                ui.running = True
                show_page(app)
            time.sleep(0.1)
            continue
        if app.f.get("siam_start"):
            app.f["siam_start"] = False
            ui.online = True
            ui.sg = S.SGame(ui, skill=app.set.get("skill", "Average"))
            sg = ui.sg
            sg.names[0] = app.hub.host_name()
            sg.humans = {0}
            ui.slot1 = None
            ui.refresh(sg)
            if ui.slot1 is None:
                app.lobby_msg = "Your friend is not connected yet."
                app.show_lobby()
                continue
            show_page(app)
            game_thread(app, ui)
            return
        time.sleep(0.1)
