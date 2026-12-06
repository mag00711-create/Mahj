# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""
mj_siamese.py - two-player Siamese Mah Jong (an addition: nothing in the normal game uses this file).

Each of the two players plays TWO hands at once.  A player holds 27 tiles (28 on the move): they sit in two racks, called
hand 0 and hand 1 (A and B on the screen).  Tiles may be moved between your own two racks at any time; a pung or kong
you pick up belongs to the hand you choose.  There is one pile of discards per player.  Finishing a hand locks it; you
then keep playing the other one.  First to finish both hands wins.  If the wall runs out the player with more finished
hands wins, then the one whose unfinished hands are closer; otherwise it is a friendly draw.  There is no scoring.
"""
import random
from webshim import threading

import numpy as np

import mj_engine as E

TWO = (0, 1)


def N():
    return E.TR.NAMES + ["JK"]


# ------------------------------------------------------------------ one rack seen as a one-seat game (so the normal Bot can plan it)
class HandView:
    def __init__(self, sg, p, h):
        self.sg, self.p, self.h = sg, p, h
        self.rng = sg.rng
        self.bots = [None]
        self.names = sg.names
        self.hand_no = 0

    @property
    def conc(self):
        return [self.sg.rack[self.p][self.h]]

    def wind_of(self, _p=0):
        return self.sg.wind_of(self.p)

    def vec(self, _p=0, extra=None):
        return self.sg.vec_slot(self.p, self.h, extra)

    def jokers(self, _p=0):
        return 0

    def emask(self, _p=0):
        return self.sg.emask_slot(self.p, self.h)

    def any_exposed(self, _p=0):
        return self.sg.exposed_slot(self.p, self.h)

    def seen_for(self, _p=0):
        return self.sg.seen_for(self.p)


# ------------------------------------------------------------------ the game
class SGame:
    DEAD = 14

    def __init__(self, io, skill="Average", seed=None):
        self.io = io
        self.skill = skill
        self.rng = random.Random(seed)
        self.dealer = self.rng.randrange(2)
        self.names = ["You", self.rng.choice(E.NAMES_POOL)]
        self.faces = [self.rng.randrange(1, 10 ** 6) for _ in range(2)]
        if getattr(io, "myface", 0):
            self.faces[0] = io.myface
        self.humans = {0}
        self.hand_no = 0
        self.lk = threading.RLock()
        self.over = True
        self.rack = [[[], []], [[], []]]
        self.sets = [[[], []], [[], []]]
        self.done = [[None, None], [None, None]]
        self.disc = [[], []]
        self.wall, self.wpos = [], 0
        self.live = self.drawn = self.result = None
        self.turn = self.dealer
        self.bots = {0: SBot(self, 0, skill), 1: SBot(self, 1, skill)}

    # ---- helpers
    def wind_of(self, p):
        return 27 + (p - self.dealer) % 2

    def pool(self, p):
        return list(self.rack[p][0]) + list(self.rack[p][1])

    def live_slots(self, p):
        return [h for h in TWO if self.done[p][h] is None]

    def vec_slot(self, p, h, extra=None):
        v = np.zeros(34, np.int16)
        for t in self.rack[p][h]:
            v[t] += 1
        for s in self.sets[p][h]:
            v[s["type"]] += 3
        if extra is not None:
            v[extra] += 1
        return v

    def emask_slot(self, p, h):
        m = 0
        for s in self.sets[p][h]:
            m |= 1 << s["type"]
        return m

    def exposed_slot(self, p, h):
        return any(not s["conc"] for s in self.sets[p][h])

    def seen_for(self, p):
        v = np.zeros(34, np.int16)
        for q in TWO:
            for t, claimed in self.disc[q]:
                if not claimed:
                    v[t] += 1
            if q != p:
                for h in TWO:
                    for s in self.sets[q][h]:
                        if not s["conc"]:
                            v[s["type"]] += len(s["tiles"])
        return v

    def wall_left(self):
        return len(self.wall) - self.wpos - self.DEAD

    def total(self, p, h):
        return len(self.rack[p][h]) + sum(len(s["tiles"]) if s["kind"] != "kong" else 3 for s in self.sets[p][h])

    # ---- arrangement (the person moves tiles between their two racks on screen)
    def set_arrangement(self, p, a, b):
        with self.lk:
            return self._set_arrangement(p, a, b)

    def _set_arrangement(self, p, a, b):
        """Adopt the person's arrangement if it holds exactly the tiles they have. Returns True when taken."""
        a, b = list(a), list(b)
        if sorted(a + b) != sorted(self.pool(p)):
            return False
        if self.done[p][0] is not None and a:
            return False
        if self.done[p][1] is not None and b:
            return False
        self.rack[p][0][:] = a
        self.rack[p][1][:] = b
        return True

    def tidy(self, p):
        """Everything of a finished hand has left the racks; sort what is left."""
        for h in TWO:
            self.rack[p][h].sort()

    # ---- dealing
    def new_hand(self):
        tiles = [t for t in range(34) for _ in range(4)]
        self.rng.shuffle(tiles)
        self.wall, self.wpos = tiles, 0
        self.rack = [[[], []], [[], []]]
        self.sets = [[[], []], [[], []]]
        self.done = [[None, None], [None, None]]
        self.disc = [[], []]
        self.live = None
        self.drawn = None
        self.result = None
        self.over = False
        self.hand_no += 1
        self.turn = self.dealer
        for p in TWO:
            pool = sorted(self.wall[self.wpos:self.wpos + 27])
            self.wpos += 27
            self.rack[p][0] = pool[:14]
            self.rack[p][1] = pool[14:]
        t = self.wall[self.wpos]
        self.wpos += 1
        self.drawn = t
        self.rack[self.dealer][0].append(t)           # the dealer's 28th tile
        for q, b in self.bots.items():
            b.new_hand()
            if q not in self.humans:
                b.arrange(deal=True)
        self.tidy(0)
        self.tidy(1)

    def draw_tile(self, p):
        with self.lk:
            return self._draw_tile(p)

    def _draw_tile(self, p):
        if self.wall_left() <= 0:
            return None
        t = self.wall[self.wpos]
        self.wpos += 1
        live = self.live_slots(p)
        h = min(live, key=lambda x: self.total(p, x)) if live else 0
        self.rack[p][h].append(t)
        self.drawn = t
        return t

    # ---- going out
    def find_win(self, p, extra=None, from_discard=False, banned=()):
        """Which of player p's unfinished hands are complete as they sit in their rack (14 tiles with the sets shown).
        With a claimed discard the rack must hold 13 and take the discard as its 14th. Tiles are moved between the racks by the player."""
        out = []
        for h in self.live_slots(p):
            if self.total(p, h) + (1 if extra is not None else 0) != 14:
                continue
            v = self.vec_slot(p, h, extra)
            ws = E.winning_hands(v, self.wind_of(p), self.emask_slot(p, h), self.exposed_slot(p, h), from_discard, 0)
            ws = [w for w in ws if E.TR.HANDS[w][0] not in banned]
            if ws:
                out.append((h, ws, list(self.rack[p][h]) + ([extra] if extra is not None else [])))
        return out

    def find_win_pool(self, p, extra=None, from_discard=False, banned=()):
        """(Not used in play.) Which of player p's unfinished hands could be completed, moving tiles between the racks if that helps.
        Returns a list of (slot, [hand numbers], [tiles the hand uses from the racks])."""
        out = []
        tb = E.TABLE
        pv = np.zeros(34, np.int16)
        for t in self.pool(p):
            pv[t] += 1
        if extra is not None:
            pv[extra] += 1
        for h in self.live_slots(p):
            sv = np.zeros(34, np.int16)
            for s in self.sets[p][h]:
                sv[s["type"]] += 3
            em, ex, wind = self.emask_slot(p, h), self.exposed_slot(p, h), self.wind_of(p)
            need_tiles = 14 - int(sv.sum())
            if need_tiles <= 0 or int(pv.sum()) < need_tiles:
                continue
            ok = ((tb.V >= sv[None, :]) & ((tb.V - sv[None, :]) <= pv[None, :])).all(axis=1)
            rows = np.nonzero(ok)[0][:400]
            hands, tiles = [], None
            for r in rows:
                v = tb.V[r].astype(np.int16)
                ws = E.winning_hands(v, wind, em, ex, from_discard, 0)
                ws = [w for w in ws if E.TR.HANDS[w][0] not in banned]
                if ws:
                    hands = ws
                    use = v - sv
                    tiles = [t for t in range(34) for _ in range(int(use[t]))]
                    break
            if not hands:
                # the hands too big for the table: only the tiles as they are arranged now
                v = self.vec_slot(p, h, extra)
                ws = E.winning_hands(v, wind, em, ex, from_discard, 0) if int(v.sum()) == 14 else []
                ws = [w for w in ws if E.TR.HANDS[w][0] not in banned]
                if ws:
                    hands = ws
                    tiles = list(self.rack[p][h]) + ([extra] if extra is not None else [])
            if hands:
                out.append((h, hands, tiles))
        return out

    def complete(self, p, h, hands, tiles, extra=None):
        with self.lk:
            return self._complete(p, h, hands, tiles, extra)

    def _complete(self, p, h, hands, tiles, extra=None):
        """Lock hand h of player p as finished with these tiles (taken from the racks, plus the claimed tile)."""
        pool = self.pool(p)
        if extra is not None:
            pool.append(extra)
        for t in tiles:
            pool.remove(t)
        sets = [{"tiles": list(s["tiles"]), "kind": s["kind"], "conc": s["conc"], "type": s["type"]} for s in self.sets[p][h]]
        self.done[p][h] = {"hand": hands[0], "hands": list(hands), "tiles": sorted(tiles), "sets": sets}
        self.sets[p][h] = []
        other = 1 - h
        self.rack[p][h][:] = []
        self.rack[p][other][:] = sorted(pool)
        if self.done[p][other] is not None:
            self.rack[p][other][:] = []

    # ---- kongs
    def self_kongs(self, p):
        out = []
        c = {}
        for t in self.pool(p):
            c[t] = c.get(t, 0) + 1
        for t, n in c.items():
            if n == 4:
                out.append(t)
        for h in self.live_slots(p):
            for s in self.sets[p][h]:
                if s["kind"] == "pung" and c.get(s["type"], 0) >= 1:
                    out.append(s["type"])
        return sorted(set(out))

    def declare_kong(self, p, t):
        with self.lk:
            return self._declare_kong(p, t)

    def _declare_kong(self, p, t):
        for h in self.live_slots(p):
            for s in self.sets[p][h]:
                if s["kind"] == "pung" and s["type"] == t and t in self.pool(p):
                    self._take(p, t, 1)
                    s["tiles"].append(t)
                    s["kind"] = "kong"
                    self.io.log(f"{self.names[p]} adds to a pung: kong of {N()[t]}")
                    return
        h = min(self.live_slots(p), key=lambda x: -self.rack[p][x].count(t))
        self._take(p, t, 4, prefer=h)
        self.sets[p][h].append({"tiles": [t] * 4, "kind": "kong", "conc": True, "type": t})
        self.io.log(f"{self.names[p]} declares a hidden kong of {N()[t]}")

    def _take(self, p, t, n, prefer=None):
        order = [prefer, 1 - prefer] if prefer is not None else [0, 1]
        for h in order:
            while n and t in self.rack[p][h]:
                self.rack[p][h].remove(t)
                n -= 1

    # ---- discards and claims
    def discard(self, p, t):
        with self.lk:
            return self._discard(p, t)

    def _discard(self, p, t):
        for h in (0, 1):
            if t in self.rack[p][h]:
                self.rack[p][h].remove(t)
                break
        self.disc[p].append([t, False])
        self.live = (t, p)
        self.drawn = None

    def claim_options(self, q, t):
        live = self.live_slots(q)
        c = self.pool(q).count(t)
        return {"pung": bool(live) and c >= 2, "kong": bool(live) and c >= 3, "slots": live}

    def take_claim(self, q, kind, slot):
        with self.lk:
            return self._take_claim(q, kind, slot)

    def _take_claim(self, q, kind, slot):
        t, frm = self.live
        self.disc[frm][-1][1] = True
        n = 2 if kind == "pung" else 3
        self._take(q, t, n, prefer=slot)
        self.sets[q][slot].append({"tiles": [t] * (n + 1), "kind": kind, "conc": False, "type": t, "from": frm})
        self.live = None
        self.io.log(f"{self.names[q]} picks up {N()[t]} from {self.names[frm]}: {kind} for hand {'AB'[slot]}")

    def away(self, p, h):
        """How many tiles player p's hand h still needs (from the hand table; sets already shown count)."""
        tb = E.TABLE
        v = np.clip(self.vec_slot(p, h), 0, 4).astype(np.int8)
        valid = (tb.wind == -1) | (tb.wind == self.wind_of(p))
        if self.exposed_slot(p, h):
            valid &= tb.expo[tb.hand]
        em = self.emask_slot(p, h)
        if em:
            valid &= (tb.pm & np.uint64(em)) == np.uint64(em)
        need = np.maximum(tb.V - v[None, :], 0).sum(axis=1, dtype=np.int16)
        valid &= tb.nc
        need = np.where(valid, need, 99)
        return int(need.min())

    def n_done(self, p):
        return sum(1 for h in TWO if self.done[p][h] is not None)

    # ---- the hand
    def banned(self):
        try:
            return set(self.io.banned())
        except Exception:
            return set()

    def play_hand(self):
        io = self.io
        self.new_hand()
        io.on_deal()
        cur = self.dealer
        need_draw = False
        while True:
            self.turn = cur
            if need_draw:
                t = self.draw_tile(cur)
                if t is None:
                    return self._wall_out()
                io.on_draw(cur)
            need_draw = True
            while True:
                if getattr(io, "refresh", None):
                    io.refresh(self)
                human = cur in self.humans
                if not human:
                    self.bots[cur].arrange()
                first = cur == self.dealer and not self.disc[cur]            # no going out on the deal: the dealer throws first
                wins = self.find_win(cur, None, False, self.banned() if human else ()) if (self.live_slots(cur) and not first) else []
                if wins and not human and self.bots[cur].accept_win(wins):
                    self._finish_hand(cur, wins[0], None)
                    if self.over:
                        return self.result
                    wins = []
                    io.on_done(cur)
                    continue
                kongs = self.self_kongs(cur)
                act = io.s_turn(self, kongs, wins, cur) if human else self.bots[cur].turn(kongs)
                kind = act[0]
                if kind == "mahjong":
                    pick = [w for w in wins if w[0] == act[1]] or wins[:1]
                    if not pick:
                        continue
                    self._finish_hand(cur, pick[0], None)
                    if self.over:
                        return self.result
                    io.on_done(cur)
                    continue
                if kind == "kong":
                    self.declare_kong(cur, act[1])
                    io.on_kong(cur)
                    t = self.draw_tile(cur)
                    if t is None:
                        return self._wall_out()
                    io.on_draw(cur)
                    continue
                break
            t = act[1]
            if t not in self.pool(cur):
                t = self.pool(cur)[-1]
            self.discard(cur, t)
            io.on_discard(cur, t)
            res = self._resolve_claims(cur, t)
            if res is None:
                io.pause_between()
                self.live = None
                cur = 1 - cur
                continue
            if res[0] == "win":
                _, q, w = res
                self._finish_hand(q, w, t, frm=cur)
                if self.over:
                    return self.result
                io.on_done(q)
                cur = q
                need_draw = False
                continue
            q, kind, slot = res
            self.take_claim(q, kind, slot)
            io.on_claim(q, kind)
            cur = q
            need_draw = False
            if kind == "kong":
                t2 = self.draw_tile(cur)
                if t2 is None:
                    return self._wall_out()
                io.on_draw(cur)

    def _finish_hand(self, p, w, claimed, frm=None):
        h, hands, tiles = w
        if claimed is not None:
            self.disc[frm][-1][1] = True
            self.live = None
        self.complete(p, h, hands, tiles, claimed)
        self.io.log(f"{self.names[p]} completes hand {'AB'[h]}: {E.TR.HANDS[hands[0]][0]}")
        if self.n_done(p) == 2:
            self.over = True
            self.result = {"kind": "win", "winner": p, "why": "both"}
            self.io.on_over()

    def _wall_out(self):
        self.over = True
        d = [self.n_done(p) for p in TWO]
        res = {"kind": "wall", "done": d, "winner": None, "why": ""}
        if d[0] != d[1]:
            res["winner"] = 0 if d[0] > d[1] else 1
            res["why"] = "more"
        else:
            aw = []
            for p in TWO:
                live = self.live_slots(p)
                aw.append(min([self.away(p, h) for h in live]) if live else 0)
            res["away"] = aw
            if aw[0] != aw[1]:
                res["winner"] = 0 if aw[0] < aw[1] else 1
                res["why"] = "closer"
            else:
                res["why"] = "draw"
        self.result = res
        self.io.on_over()
        return res

    def _resolve_claims(self, frm, t):
        io = self.io
        q = 1 - frm
        if getattr(io, "refresh", None):
            io.refresh(self)
        human = q in self.humans
        wins = self.find_win(q, t, True, self.banned() if human else ()) if self.live_slots(q) else []
        if wins:
            if human:
                if io.s_win_claim(self, t, frm, wins, q):
                    return ("win", q, wins[0] if len(wins) == 1 else io.s_pick_win(self, wins, q))
            elif self.bots[q].accept_win(wins):
                return ("win", q, wins[0])
        o = self.claim_options(q, t)
        if not o["pung"]:
            return None
        if human:
            ans = io.s_claim(self, t, frm, o, q)
            if ans and ans[0] in ("pung", "kong") and o.get(ans[0]) and ans[1] in o["slots"]:
                return (q, ans[0], ans[1])
            return None
        ans = self.bots[q].claim(t, o)
        if ans:
            return (q, ans[0], ans[1])
        return None


# ------------------------------------------------------------------ the computer player, playing two racks
class SBot:
    def __init__(self, sg, p, skill):
        self.sg, self.p, self.skill = sg, p, skill
        self.views = [HandView(sg, p, 0), HandView(sg, p, 1)]
        self.bots = [E.Bot(v, 0, skill) for v in self.views]
        self.P = self.bots[0].P
        self.rng = random.Random(sg.rng.random())

    def new_hand(self):
        for b in self.bots:
            b.new_hand()

    def accept_win(self, wins):
        return self.rng.random() >= self.P["miss_win"]

    # -- how far a rack is from finishing, judged on a short list of promising hands
    def _rows(self):
        rows = []
        for h in self.sg.live_slots(self.p):
            b = self.bots[h]
            b._plan(True)
            rows.extend(list(b.rows))
        return np.unique(np.array(rows, dtype=np.int64)) if rows else np.zeros(0, np.int64)

    def _away(self, rows, vec, h):
        tb = E.TABLE
        p, sg = self.p, self.sg
        R = tb.V[rows]
        valid = (tb.wind[rows] == -1) | (tb.wind[rows] == sg.wind_of(p))
        if sg.exposed_slot(p, h):
            valid &= tb.expo[tb.hand[rows]]
        em = sg.emask_slot(p, h)
        if em:
            valid &= (tb.pm[rows] & np.uint64(em)) == np.uint64(em)
        h8 = np.clip(vec, 0, 4).astype(np.int8)
        d = np.maximum(R - h8[None, :], 0).sum(axis=1)
        d = np.where(valid, d, 99)
        return int(d.min()) if len(d) else 99

    def arrange(self, deal=False):
        """Put tiles in the best rack: balance the sizes, then swap tiles between the racks while that brings both hands closer."""
        sg, p = self.sg, self.p
        live = sg.live_slots(p)
        if len(live) == 1:
            h = live[0]
            sg.rack[p][h][:] = sg.pool(p)
            sg.rack[p][1 - h][:] = []
            return
        if not live:
            return
        rows = self._rows()
        if len(rows) == 0:
            return
        A, B = sg.rack[p]

        def cost():
            return self._away(rows, sg.vec_slot(p, 0), 0) + self._away(rows, sg.vec_slot(p, 1), 1)
        # sizes: (hand total) 14/13 split
        guard = 0
        while abs(sg.total(p, 0) - sg.total(p, 1)) > 1 and guard < 20:
            guard += 1
            big, small = (0, 1) if sg.total(p, 0) > sg.total(p, 1) else (1, 0)
            best, bc = None, 1e9
            for t in set(sg.rack[p][big]):
                sg.rack[p][big].remove(t)
                sg.rack[p][small].append(t)
                c = cost()
                sg.rack[p][small].remove(t)
                sg.rack[p][big].append(t)
                if c < bc:
                    best, bc = t, c
            sg.rack[p][big].remove(best)
            sg.rack[p][small].append(best)
        rounds = 8 if deal else 2
        cur = cost()
        for _ in range(rounds):
            improved = False
            for a in set(A):
                for b in set(B):
                    if a == b:
                        continue
                    A.remove(a)
                    B.remove(b)
                    A.append(b)
                    B.append(a)
                    c = cost()
                    if c < cur:
                        cur = c
                        improved = True
                        break
                    A.remove(b)
                    B.remove(a)
                    A.append(a)
                    B.append(b)
                if improved:
                    break
            if not improved:
                break
        A.sort()
        B.sort()

    def turn(self, kongs):
        sg, p = self.sg, self.p
        live = sg.live_slots(p)
        if kongs and self.rng.random() < self.P["kong"]:
            for t in kongs:
                return ("kong", t)
        best, bs = None, -1
        for h in live:
            b = self.bots[h]
            if not sg.rack[p][h]:
                continue
            t = b._discard_choice(True)
            aw = (b.away if b.away is not None else 9) + 0.01 * len(sg.rack[p][h])
            if aw > bs:                      # throw from the hand that is furthest behind
                best, bs = t, aw
        if best is None:
            best = sg.pool(p)[-1]
        return ("discard", best)

    def claim(self, t, o):
        sg, p = self.sg, self.p
        for h in o["slots"]:
            b = self.bots[h]
            moved = []
            for x in (0, 1):
                if x == h:
                    continue
                while sg.rack[p][x].count(t) and sg.rack[p][h].count(t) < 2:
                    sg.rack[p][x].remove(t)
                    sg.rack[p][h].append(t)
                    moved.append(x)
            ok = sg.rack[p][h].count(t) >= 2
            ans = b._claim(t, {"pung": True, "kong": o["kong"]}) if ok else None
            if ans:
                return (ans, h)
            for x in moved:
                sg.rack[p][h].remove(t)
                sg.rack[p][x].append(t)
        return None
