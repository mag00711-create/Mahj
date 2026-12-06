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


class SiamUI:
    """What the game calls on for the human player; also pushes the screen."""

    def __init__(self, app, practice=False):
        self.app = app
        self.q = queue.Queue()
        self.waiting = None
        self.claim = None
        self.wins = []
        self.kongs = []
        self.pins = [None, None]
        self.msg = ""
        self.pick = 0
        self.sg = None
        self.cache = {}
        self.quit = False
        self.last = None
        self.myface = 0
        self.auto = False
        self.nlast = 0

    # ---- the engine's hooks
    def banned(self):
        return []

    def log(self, m):
        self.msg = m
        self.push()

    def on_deal(self):
        self.last = None
        self.msg = "New hand: each of you plays two hands at once."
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
        self.msg = ("You throw " if p == 0 else self.sg.names[1] + " throws ") + tn
        self.push()
        self.pause(2.4 if self.auto else (0.8 if p else 0.2))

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
        self.waiting = None
        self.push()

    def pause_between(self):
        pass

    def pause(self, s):
        end = time.time() + s
        while time.time() < end:
            self.chk()
            time.sleep(0.05)

    def chk(self):
        if self.app.quit or self.quit or self.app.f.get("quit") or self.app.web.closed.is_set():
            raise E.Quit

    def get(self):
        while True:
            self.chk()
            try:
                return self.q.get(timeout=0.1)
            except queue.Empty:
                pass

    # ---- the human's turn
    def auto_turn(self, sg, kongs):
        b = sg.bots[0]
        b.arrange()
        wins = sg.find_win(0)
        if wins and b.accept_win(wins):
            return ("mahjong", wins[0][0])
        return b.turn(kongs)

    def s_turn(self, sg, kongs, wins):
        if self.auto:
            self.waiting = None
            self.push()
            return self.auto_turn(sg, kongs)
        self.waiting = "discard"
        self.kongs = codes(kongs)
        self.wins = [{"h": w[0], "name": E.TR.HANDS[w[1][0]][0], "page": E.TR.HANDS[w[1][0]][1]} for w in wins]
        self.claim = None
        self.msg = "Your turn: tap a tile to throw it away, or move tiles between your two hands."
        self.push()
        while True:
            a = self.get()
            if a[0] == "auto" and self.auto:
                self.waiting = None
                return self.auto_turn(sg, kongs)
            sgp = sg.pool(0)
            if a[0] == "discard" and a[1] in self.idx and self.idx[a[1]] in sgp:
                self.waiting = None
                return ("discard", self.idx[a[1]])
            if a[0] == "kong" and a[1] in self.idx and self.idx[a[1]] in kongs:
                self.waiting = None
                return ("kong", self.idx[a[1]])
            if a[0] == "mahjong":
                for w in wins:
                    if w[0] == a[1]:
                        self.waiting = None
                        return ("mahjong", w[0])

    def s_claim(self, sg, t, frm, o):
        if self.auto:
            a = sg.bots[0].claim(t, o)
            return (a[0], a[1]) if a else None
        self.waiting = "claim"
        slots = o["slots"]
        self.claim = {"tile": (E.TR.NAMES + ["JK"])[t], "pung": o["pung"], "kong": o["kong"], "slots": slots, "win": []}
        self.msg = ""
        self.push()
        while True:
            a = self.get()
            if a[0] == "auto" and self.auto:
                self.waiting, self.claim = None, None
                r = sg.bots[0].claim(t, o)
                return (r[0], r[1]) if r else None
            if a[0] == "pass":
                break
            if a[0] == "claim" and a[1] in ("pung", "kong") and o.get(a[1]) and a[2] in slots:
                self.waiting, self.claim = None, None
                return (a[1], a[2])
        self.waiting, self.claim = None, None
        self.push()
        return None

    def s_win_claim(self, sg, t, frm, wins):
        if self.auto:
            self.pick = 0
            return sg.bots[0].accept_win(wins)
        self.waiting = "claim"
        self.claim = {"tile": (E.TR.NAMES + ["JK"])[t], "pung": False, "kong": False, "slots": [],
                      "win": [{"i": i, "h": w[0], "name": E.TR.HANDS[w[1][0]][0], "page": E.TR.HANDS[w[1][0]][1]} for i, w in enumerate(wins)]}
        self.push()
        while True:
            a = self.get()
            if a[0] == "auto" and self.auto:
                self.waiting, self.claim = None, None
                self.pick = 0
                return sg.bots[0].accept_win(wins)
            if a[0] == "pass":
                self.waiting, self.claim = None, None
                self.push()
                return False
            if a[0] == "win" and 0 <= int(a[1]) < len(wins):
                self.pick = int(a[1])
                self.waiting, self.claim = None, None
                return True

    def s_pick_win(self, sg, wins):
        return wins[min(self.pick, len(wins) - 1)]

    # ---- coach: the best hands for one of my racks
    def coach(self, sg, h):
        key = (h, tuple(sorted(sg.rack[0][h])), tuple((s["type"], s["kind"]) for s in sg.sets[0][h]), self.pins[h])
        if key in self.cache:
            return self.cache[key]
        tb = E.TABLE
        v = np.clip(sg.vec_slot(0, h), 0, 4).astype(np.int8)
        valid = ((tb.wind == -1) | (tb.wind == sg.wind_of(0))) & tb.nc
        if sg.exposed_slot(0, h):
            valid &= tb.expo[tb.hand]
        em = sg.emask_slot(0, h)
        if em:
            valid &= (tb.pm & np.uint64(em)) == np.uint64(em)
        if self.pins[h] is not None:
            valid &= tb.hand == self.pins[h]
        need = np.maximum(tb.V - v[None, :], 0).sum(axis=1, dtype=np.int16)
        need = np.where(valid, need, 99)
        k = min(600, tb.n)
        sel = np.argpartition(need, k - 1)[:k]
        sel = sel[np.argsort(need[sel], kind="stable")]
        out, seen = [], set()
        N = E.TR.NAMES
        for r in sel:
            if need[r] >= 99:
                break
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
                        "tiles": tl, "desc": E.TR.HANDS[hi][4]})
            if len(out) >= 5:
                break
        if len(self.cache) > 60:
            self.cache.clear()
        self.cache[key] = out
        return out

    # ---- the screen
    def state(self):
        sg = self.sg
        N = E.TR.NAMES + ["JK"]
        if sg is None or (sg.hand_no == 0 and "problem" not in self.msg):
            return {"phase": "idle"}
        with sg.lk:
            def setl(L):
                return [{"t": [N[t] for t in s["tiles"]], "k": s["kind"], "c": bool(s["conc"])} for s in L]

            def donel(d):
                return None if d is None else {"name": E.TR.HANDS[d["hand"]][0], "page": E.TR.HANDS[d["hand"]][1], "tiles": [N[t] for t in d["tiles"]],
                                               "sets": setl(d["sets"])}
            st = {"phase": "over" if sg.over else "play", "me": sg.names[0], "opp": sg.names[1], "faces": sg.faces,
                  "wall": max(sg.wall_left(), 0), "turn": sg.turn, "dealer": sg.dealer, "hand_no": sg.hand_no,
                  "rack": [codes(sg.rack[0][0]), codes(sg.rack[0][1])],
                  "sets": [setl(sg.sets[0][0]), setl(sg.sets[0][1])],
                  "done": [donel(sg.done[0][0]), donel(sg.done[0][1])],
                  "osets": [setl(sg.sets[1][0]), setl(sg.sets[1][1])],
                  "odone": [donel(sg.done[1][0]), donel(sg.done[1][1])],
                  "ocount": [len(sg.rack[1][0]), len(sg.rack[1][1])],
                  "disc": [[[N[t], bool(c)] for t, c in sg.disc[p]] for p in (0, 1)],
                  "drawn": N[sg.drawn] if (sg.drawn is not None and sg.turn == 0 and self.waiting == "discard") else None,
                  "waiting": self.waiting, "claim": self.claim, "kongs": self.kongs if self.waiting == "discard" else [],
                  "wins": self.wins if self.waiting == "discard" else [], "msg": self.msg, "last": self.last,
                  "pins": self.pins, "auto": self.auto, "ofish": self.fishing(sg), "result": self.result_view(sg) if sg.over else None}
            try:
                st["coach"] = [self.coach(sg, h) if sg.done[0][h] is None else [] for h in (0, 1)]
            except Exception as e:
                print("coach problem:", e)
                st["coach"] = [[], []]
        return st

    def fishing(self, sg):
        """Is the opponent one tile away on a hand? (shown as a teaching aid, like the normal game)"""
        key = (tuple(sorted(sg.rack[1][0])), tuple(sorted(sg.rack[1][1])),
               tuple(tuple(sorted(s["type"] for s in sg.sets[1][h])) for h in (0, 1)), tuple(d is None for d in sg.done[1]))
        if getattr(self, "_fk", None) == key:
            return self._fv
        v = []
        for h in (0, 1):
            ok = False
            if sg.done[1][h] is None and sg.hand_no:
                try:
                    ok = sg.away(1, h) == 1
                except Exception:
                    ok = False
            v.append(ok)
        self._fk, self._fv = key, v
        return v

    def result_view(self, sg):
        r = sg.result or {}
        t = ""
        if r.get("kind") == "win":
            t = ("You finished both hands: you win!" if r["winner"] == 0 else sg.names[1] + " finished both hands and wins.")
        else:
            d = r.get("done", [0, 0])
            if r.get("why") == "more":
                t = f"The wall ran out. {'You' if r['winner'] == 0 else sg.names[1]} finished more hands ({d[0]} to {d[1]}) and win{'' if r['winner'] == 0 else 's'}."
            elif r.get("why") == "closer":
                a = r.get("away", [0, 0])
                t = (f"The wall ran out with one hand each. Your unfinished hand is {a[0]} tile{'s' if a[0] != 1 else ''} away, "
                     f"{sg.names[1]}'s is {a[1]}: {'you are closer and win!' if r['winner'] == 0 else sg.names[1] + ' is closer and wins.'}")
            else:
                t = "The wall ran out and neither of you is ahead: a friendly draw."
        return {"text": t, "winner": r.get("winner"), "kind": r.get("kind")}

    def push(self):
        try:
            self.app.web.evaluate("(a)=>window.SM&&window.SM(a)", self.state())
        except Exception as e:
            print("siam push problem:", e)

    idx = {}


def init_idx():
    N = E.TR.NAMES + ["JK"]
    SiamUI.idx = {c: i for i, c in enumerate(N)}


# ------------------------------------------------------------------ page actions
def handle(app, act="", a=None, b=None, *x):
    ui = app.siam
    if ui is None:
        return
    act = str(act)
    sg = ui.sg
    try:
        if act == "ready":
            ui.push()
        elif act in ("discard", "kong"):
            ui.q.put((act, str(a)))
        elif act == "mahjong":
            ui.q.put(("mahjong", int(a)))
        elif act == "claim":
            ui.q.put(("claim", str(a), int(b)))
        elif act == "win":
            ui.q.put(("win", int(a)))
        elif act == "pass":
            ui.q.put(("pass",))
        elif act == "next":
            ui.q.put(("next",))
        elif act == "arr" and sg is not None:
            ids = SiamUI.idx
            A = [ids[c] for c in (a or []) if c in ids]
            B = [ids[c] for c in (b or []) if c in ids]
            if sg.set_arrangement(0, A, B):
                ui.push()
            else:
                ui.push()
        elif act == "pin":
            h = int(a)
            ui.pins[h] = None if (b is None or int(b) < 0) else int(b)
            ui.push()
        elif act == "auto":
            ui.auto = not ui.auto
            ui.q.put(("auto",))
            ui.push()
        elif act == "go":
            app.f["siam_go"] = True
        elif act == "back":
            ui.quit = True
            app._restart_prog()
    except E.Quit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        print("siam action problem:", e)


def game_thread(app, ui):
    try:
        sg = ui.sg
        while not (app.quit or ui.quit):
            res = sg.play_hand()
            ui.push()
            end = time.time() + 6
            while True:
                if ui.auto and time.time() > end:
                    break
                try:
                    a = ui.q.get(timeout=0.2)
                except queue.Empty:
                    ui.chk()
                    continue
                if a[0] == "next":
                    break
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


def run(app, learn=False):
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
    app.web.set_content(mj_siam_page.page(learn))
    try:
        while learn and not app.f.get("siam_go"):          # the Learn screen: wait for "Start playing"
            if app.f["quit"] or app.web.closed.is_set():
                break
            time.sleep(0.1)
        if learn:
            app.web.set_content(mj_siam_page.page(False))
        game_thread(app, ui)                                # runs here (the browser version has no threads)
    except KeyboardInterrupt:
        pass
    app.shutdown()
