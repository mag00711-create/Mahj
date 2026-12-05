# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""
mj_engine.py - the rules of the table game and the computer players.

Tiles are numbers 0..33 (the same numbering as Trainer.py: 1-9 Bamboo, 1-9 Character, 1-9 Circle,
East South West North, Red, Green, White).  A hand is recognised with the precomputed table
handtable.npz (built by mj_tablegen.py) plus four short rule matchers for the hands that are too
large for a table.  Nothing here touches the screen; mj_app.py drives it.
"""
import random
from webshim import threading
from webshim import time
from itertools import permutations
from pathlib import Path

import numpy as np

TR = None            # the Trainer module (set by init)
TABLE = None         # the loaded hand table


JOKER = 34          # joker tile (8 flowers + 2 white tiles added to the wall in a goulash)
NJOKERS = 10
NOCHOW = False      # goulash with chows switched off
CHOW_HANDS = {"Crazy Chows", "Three Philosophers", "Little Robert"}


def set_nochow(flag):
    global NOCHOW
    NOCHOW = bool(flag)


def init(trainer):
    global TR
    TR = trainer


# ------------------------------------------------------------------ the hand table
class Table:
    def __init__(self, path):
        d = np.load(path, allow_pickle=False)
        self.V = d["V"].astype(np.int8)
        self.hand = d["hand"].astype(np.int16)
        self.nc = d["nc"].astype(bool) if "nc" in d.files else np.ones(len(self.V), bool)      # winning vectors that need no chow
        self.pm = d["pmask"].astype(np.uint64)
        self.wind = d["wind"].astype(np.int16)
        self.names = [str(n) for n in d["names"]]
        self.n = len(self.V)
        rng = np.random.default_rng(20260101)
        self.rand = rng.integers(1, 2 ** 62, 34, dtype=np.uint64)
        self.rand_int = [int(x) for x in self.rand]
        keys = np.zeros(self.n, np.uint64)
        for t in range(34):
            keys += self.V[:, t].astype(np.uint64) * self.rand[t]
        self.order = np.argsort(keys, kind="stable")
        self.skeys = keys[self.order]
        H = TR.HANDS
        self.expo = np.array([bool(h[2]) for h in H])
        self.wall_only = np.array([h[0] in getattr(TR, "WALL_ONLY", ()) or "from wall" in h[4] for h in H])
        self.special_names = {"Seven Twins", "Crazy Chows", "Three Philosophers", "Little Robert"}
        self.hidx = {h[0]: i for i, h in enumerate(H)}

    def rows_for(self, v):
        k = 0
        for t in np.flatnonzero(v):
            k += int(v[t]) * self.rand_int[t]
        k = np.uint64(k & 0xFFFFFFFFFFFFFFFF)
        lo = np.searchsorted(self.skeys, k, "left")
        hi = np.searchsorted(self.skeys, k, "right")
        rows = self.order[lo:hi]
        if len(rows):
            ok = (self.V[rows] == v.astype(np.int8)[None, :]).all(axis=1)
            rows = rows[ok]
        return rows


def _rows_wild(self, v, J):
    """Rows of the table that the tiles in v complete if J jokers may stand in for any tiles."""
    need = np.maximum(self.V - v.astype(np.int8)[None, :], 0).sum(axis=1, dtype=np.int16)
    return np.flatnonzero(need <= J)


Table.rows_wild = _rows_wild


def load_table(path=None):
    global TABLE
    if TABLE is None:
        path = path or Path(__file__).resolve().with_name("handtable.npz")
        TABLE = Table(path)
    return TABLE


# ------------------------------------------------------------------ the four rule-matched hands
def _suit_chow(v, s):
    c = [int(v[s * 9 + i]) for i in range(9)]
    if sum(c) != 3:
        return False
    idx = [i for i in range(9) if c[i]]
    return len(idx) == 3 and idx[2] - idx[0] == 2 and all(c[i] == 1 for i in idx)


def _no_honours(v):
    return not v[27:].any()


def _mixed_split(v, k):
    if k == 0:
        return not v.any()
    for r in range(1, 8):
        if any(v[s * 9 + r - 1] for s in range(3)):
            for perm in permutations(range(3)):
                ts = [perm[i] * 9 + r - 1 + i for i in range(3)]
                if all(v[t] > 0 for t in ts):
                    for t in ts:
                        v[t] -= 1
                    ok = _mixed_split(v, k - 1)
                    for t in ts:
                        v[t] += 1
                    if ok:
                        return True
            return False
    return False


def match_seven_twins(v):
    nz = np.flatnonzero(v)
    return len(nz) == 7 and all(v[t] == 2 for t in nz)


def match_three_philosophers(v):
    if not _no_honours(v):
        return False
    v = v.astype(np.int16).copy()
    for pr in range(27):
        if v[pr] >= 2:
            v[pr] -= 2
            for a in range(1, 8):
                for perm in permutations(range(3)):
                    ts = [perm[i] * 9 + a - 1 + i for i in range(3)]
                    if all(v[t] > 0 for t in ts):
                        for t in ts:
                            v[t] -= 1
                        ok = all(_suit_chow(v, s) for s in range(3))
                        for t in ts:
                            v[t] += 1
                        if ok:
                            return True
            v[pr] += 2
    return False


def match_crazy_chows(v):
    if not _no_honours(v):
        return False
    v = v.astype(np.int16).copy()
    for n in range(9):
        for A in range(3):
            for B in range(A + 1, 3):
                a, b = A * 9 + n, B * 9 + n
                if v[a] > 0 and v[b] > 0:
                    v[a] -= 1
                    v[b] -= 1
                    ok = _mixed_split(v, 4)
                    v[a] += 1
                    v[b] += 1
                    if ok:
                        return True
    return False


def match_little_robert(v):
    if not _no_honours(v):
        return False
    v = v.astype(np.int16).copy()
    for pg in range(27):
        if v[pg] >= 3:
            v[pg] -= 3
            for pr in range(27):
                if pr != pg and v[pr] >= 2:
                    v[pr] -= 2
                    ok = all(_suit_chow(v, s) for s in range(3))
                    v[pr] += 2
                    if ok:
                        v[pg] += 3
                        return True
            v[pg] += 3
    return False


SPECIALS = (("Seven Twins", match_seven_twins), ("Three Philosophers", match_three_philosophers),
            ("Crazy Chows", match_crazy_chows), ("Little Robert", match_little_robert))


def _special_wild(name, fn, v, J):
    """The four rule-matched hands with jokers: try the jokers as every sensible tile (seven twins has a formula)."""
    if name == "Seven Twins":
        if v.max(initial=0) > 2:
            return False
        singles = int((v == 1).sum())
        return singles <= J and (J - singles) % 2 == 0
    key = (name, v.tobytes(), J)
    hit = _WILD_MEMO.get(key)
    if hit is not None:
        return hit
    if J > 4:
        return False
    cand = [t for t in range(27)]
    w = v.astype(np.int16).copy()
    ok = False

    def go(k, start):
        if k == 0:
            return fn(w)
        for t in range(start, 27):
            w[t] += 1
            r = go(k - 1, t)
            w[t] -= 1
            if r:
                return True
        return False
    ok = go(J, 0)
    if len(_WILD_MEMO) > 4000:
        _WILD_MEMO.clear()
    _WILD_MEMO[key] = ok
    return ok


_WILD_MEMO = {}


def winning_hands(v14, wind_tile, emask_all=0, any_exposed=False, from_discard=False, jokers=0):
    """Hand numbers (positions in Trainer.HANDS) that this 14-tile vector completes.
    emask_all  - bit mask of the tile types of every set already on the table (kongs included)
    any_exposed - some set was made from a picked-up discard (so the hand must allow exposure)
    from_discard - the last tile came from an opponent's discard"""
    t = TABLE
    out = []
    if int(v14.sum()) + jokers != 14:
        return out
    rows = t.rows_wild(v14, jokers) if jokers else t.rows_for(v14)
    for r in rows:
        h = int(t.hand[r])
        if h in out:
            continue
        w = int(t.wind[r])
        if w != -1 and w != wind_tile:
            continue
        if NOCHOW and not t.nc[r]:
            continue
        if any_exposed and not t.expo[h]:
            continue
        if from_discard and t.wall_only[h]:
            continue
        if emask_all and (int(t.pm[r]) & emask_all) != emask_all:
            continue
        out.append(h)
    if not emask_all and not any_exposed:
        for name, fn in SPECIALS:
            if NOCHOW and name in CHOW_HANDS:
                continue
            h = t.hidx[name]
            if from_discard and t.wall_only[h]:
                continue
            if (_special_wild(name, fn, v14, jokers) if jokers else fn(v14)):
                out.append(h)
    return sorted(set(out))


# ------------------------------------------------------------------ names and faces
NAMES_POOL = ["Mei", "Hiro", "Dolores", "Arjun", "Beryl", "Kofi", "Lucia", "Stan", "Ingrid", "Tariq", "Winnie",
              "Oskar", "Priya", "Bertie", "Yuki", "Magda", "Declan", "Soo-jin", "Percy", "Fatima", "Gus", "Noor",
              "Maureen", "Kenji", "Rosalind", "Hamish", "Leilani", "Vic", "Agnes", "Tomasz", "Zara", "Cliff",
              "Imelda", "Raj", "Nell", "Boris", "Chiara", "Walt", "Anika", "Doug", "Ottoline", "Sam", "Greta",
              "Mohan", "Ruth", "Felix", "Thandi", "Norm", "Edith", "Jun", "Colleen", "Ivo", "Palesa", "Barney",
              "Sunita", "Les", "Marguerite", "Andile", "Trevor", "Hana",
              "Ricky", "Billie Jo", "Chris", "Kelly", "Richard", "Benjamin", "Shanley", "Dennis", "Gail", "Terry",
              "Hunter", "Spencer"]

SKILLS = ("Beginner", "Average", "Hard")


# ------------------------------------------------------------------ the game
class Quit(Exception):
    pass


class Restart(Exception):
    """The hand in play is abandoned and dealt again (New hand)."""


class Game:
    DEAD = 14

    def __init__(self, io, skill="Average", seed=None):
        self.io = io
        self.skill = skill
        self.rng = random.Random(seed)
        self.dealer = self.rng.randrange(4)
        self.hand_no = 0
        self.names = ["You"] + self.rng.sample(NAMES_POOL, 3)
        self.faces = [self.rng.randrange(1, 10 ** 6) for _ in range(4)]
        if getattr(io, "myface", 0):
            self.faces[0] = io.myface
        self.bots = [None] + [Bot(self, i, skill) for i in (1, 2, 3)]
        self.humans = {0}                # seats played by people (online play adds more)
        self.over = True
        self.conc = [[] for _ in range(4)]
        self.sets = [[] for _ in range(4)]
        self.disc = [[] for _ in range(4)]
        self.wall, self.wpos = [], 0
        self.live = self.drawn = self.result = None
        self.turn = self.dealer

    # ---- helpers
    def wind_of(self, p):
        return 27 + (p - self.dealer) % 4

    def vec(self, p, extra=None):
        v = np.zeros(34, np.int16)
        for t in self.conc[p]:
            if t < JOKER:
                v[t] += 1
        for s in self.sets[p]:
            v[s["type"]] += 3 if s["kind"] != "chow" else 0
        if extra is not None and extra < JOKER:
            v[extra] += 1
        return v

    def jokers(self, p):
        """How many jokers player p holds in the hand (jokers inside a set on the table count as the tile of that set)."""
        return self.conc[p].count(JOKER)

    def emask(self, p):
        m = 0
        for s in self.sets[p]:
            m |= 1 << s["type"]
        return m

    def any_exposed(self, p):
        return any(not s["conc"] for s in self.sets[p])

    def seen_for(self, p):
        """Tiles anyone can see that are NOT in player p's own hand (discards, others' exposed sets)."""
        v = np.zeros(34, np.int16)
        for q in range(4):
            for t, claimed in self.disc[q]:
                if not claimed and t < JOKER:
                    v[t] += 1
            for s in self.sets[q]:
                if q != p:
                    if not s["conc"]:
                        v[s["type"]] += len(s["tiles"]) - s["tiles"].count(JOKER)
                elif s["kind"] == "kong":
                    v[s["type"]] += 1        # a kong's 4th tile is out of the game but not in my 13
        return v

    # ---- dealing
    def new_hand(self, jokers=False):
        tiles = [t for t in range(34) for _ in range(4)]
        if jokers:
            tiles += [JOKER] * NJOKERS        # 8 flowers + 2 white tiles: all are jokers
        self.rng.shuffle(tiles)
        self.wall = tiles
        self.wpos = 0
        self.conc = [[] for _ in range(4)]
        self.sets = [[] for _ in range(4)]
        self.disc = [[] for _ in range(4)]
        self.live = None            # (tile, from_seat) - the discard that can still be claimed
        self.turn = self.dealer
        self.drawn = None           # the tile just drawn by whoever's turn it is
        self.result = None
        self.over = False
        self.hand_no += 1
        for p in range(4):
            for _ in range(13):
                self.conc[p].append(self.wall[self.wpos])
                self.wpos += 1
            self.conc[p].sort()
        self.drawn = self.wall[self.wpos]
        self.conc[self.dealer].append(self.drawn)
        self.wpos += 1
        self.conc[self.dealer].sort()
        for b in self.bots:
            if b:
                b.new_hand()

    def wall_left(self):
        return len(self.wall) - self.wpos - self.DEAD

    def draw_tile(self, p):
        if self.wall_left() <= 0:
            return None
        t = self.wall[self.wpos]
        self.wpos += 1
        self.conc[p].append(t)
        self.conc[p].sort()
        self.drawn = t
        return t

    # ---- self kongs
    def self_kongs(self, p):
        out = []
        c = {}
        for t in self.conc[p]:
            c[t] = c.get(t, 0) + 1
        for t, n in c.items():
            if n == 4 and t < JOKER:
                out.append(t)
        for s in self.sets[p]:
            if s["kind"] == "pung" and c.get(s["type"], 0) >= 1 and JOKER not in s["tiles"]:
                out.append(s["type"])
        return sorted(set(out))

    def declare_kong(self, p, t):
        for s in self.sets[p]:
            if s["kind"] == "pung" and s["type"] == t and t in self.conc[p]:
                self.conc[p].remove(t)
                s["tiles"].append(t)
                s["kind"] = "kong"
                if self.bots[p]:
                    self.bots[p].rows = None
                self.io.log(f"{self.names[p]} adds to a pung: kong of {(TR.NAMES + ['JK'])[t]}")
                return
        for _ in range(4):
            self.conc[p].remove(t)
        self.sets[p].append({"tiles": [t] * 4, "kind": "kong", "conc": True, "type": t, "from": None})
        if self.bots[p]:
            self.bots[p].rows = None
        self.io.log(f"{self.names[p]} declares a hidden kong of {(TR.NAMES + ['JK'])[t]}")

    # ---- discards and claims
    def discard(self, p, t):
        self.conc[p].remove(t)
        self.disc[p].append([t, False])
        self.live = (t, p)
        self.drawn = None

    def swap_jokers(self, p):
        """A player holding the real tile takes a joker out of a pung or kong on the table and puts the tile in its place.
        The joker goes into the hand and can be used at once. Returns how many were swapped."""
        n = 0
        for s in self.sets[p] + [s for q in range(4) if q != p for s in self.sets[q]]:
            while JOKER in s["tiles"] and s["type"] in self.conc[p]:
                s["tiles"].remove(JOKER)
                s["tiles"].append(s["type"])
                self.conc[p].remove(s["type"])
                self.conc[p].append(JOKER)
                self.conc[p].sort()
                n += 1
                self.io.log(f"{self.names[p]} swaps a joker out of a set for a real {(TR.NAMES + ['JK'])[s['type']]}")
        if n and self.bots[p]:
            self.bots[p].rows = None
        return n

    def claim_options(self, q, t, frm):
        """What player q could do with discard t thrown by frm: win hands, pung, kong."""
        c = self.conc[q].count(t) if t < JOKER else 0
        J = self.jokers(q)
        v = self.vec(q, extra=t)
        wins = []
        if int(v.sum()) + J + (1 if t == JOKER else 0) == 14:
            wins = winning_hands(v, self.wind_of(q), self.emask(q), self.any_exposed(q), True, J + (1 if t == JOKER else 0))
        pung = t < JOKER and c >= 1 and c + J >= 2 and self._hand_could_expose(q, t)      # a pung may use jokers (at least one real tile)
        kong = pung and c + J >= 3
        return {"win": wins, "pung": pung, "kong": kong}

    def _hand_could_expose(self, q, t):
        return True

    def take_claim(self, q, kind):
        t, frm = self.live
        self.disc[frm][-1][1] = True
        n = 2 if kind == "pung" else 3
        real = min(n, self.conc[q].count(t))
        for _ in range(real):
            self.conc[q].remove(t)
        for _ in range(n - real):
            self.conc[q].remove(JOKER)
        self.sets[q].append({"tiles": [t] * (real + 1) + [JOKER] * (n - real), "kind": "pung" if kind == "pung" else "kong",
                             "conc": False, "type": t, "from": frm})
        self.live = None
        if self.bots[q]:
            self.bots[q].rows = None
        self.io.log(f"{self.names[q]} claims {(TR.NAMES + ['JK'])[t]} from {self.names[frm]}: {kind}")

    # ---- the hand
    def finish_win(self, p, hands, self_draw, from_p=None, tile=None):
        self.over = True
        self.result = {"kind": "win", "winner": p, "hands": hands, "self_draw": self_draw, "from": from_p,
                       "tile": tile}
        if not self_draw and tile is not None:
            self.disc[from_p][-1][1] = True
            self.conc[p].append(tile)
            self.conc[p].sort()
        self.live = None

    def human_banned(self):
        return set(self.io.banned())

    def _prewarm(self):
        for b in list(self.bots):
            if b:
                try:
                    b.prewarm()
                except Exception:
                    pass

    SWAPS = ("opposite", "right", "left")

    def swap_partner(self, step, p):
        """Who seat p swaps with in swap number step: first the player opposite, then the player shown on your right, then the one on your left."""
        if step == 0:
            return (p + 2) % 4
        if step == 1:
            return 3 - p
        return p ^ 1

    def swap_rel(self, p, q):
        """Where seat q sits as seen from seat p."""
        d = (q - p) % 4
        return "opposite" if d == 2 else "left" if d == 1 else "right"      # as drawn on screen: the next seat is shown on your left

    def goulash(self):
        """Three swaps of three tiles before anyone throws: with the player opposite, then right, then left."""
        io = self.io
        self.swap_got = {}
        for step in range(3):
            partner = {p: self.swap_partner(step, p) for p in range(4)}
            picks = {}
            for p in range(4):
                if p in self.humans and p != 0 or (p == 0 and p in self.humans and io.manual_swaps()):
                    picks[p] = io.goulash_pick(self, step, p, partner[p])
                else:
                    picks[p] = self.pick_swap(p)
                ok = len(picks[p]) == 3 and all(isinstance(t, int) for t in picks[p])
                if ok:
                    pool = list(self.conc[p])
                    for t in picks[p]:
                        if t in pool:
                            pool.remove(t)
                        else:
                            ok = False
                if not ok:
                    picks[p] = self.pick_swap(p)
            for p in range(4):
                for t in picks[p]:
                    self.conc[p].remove(t)
            got = {}
            for p in range(4):
                got[p] = list(picks[partner[p]])
                self.conc[p].extend(got[p])
                self.conc[p].sort()
            self.drawn = None
            self.swap_got = {p: list(got[p]) for p in range(4)}
            io.on_swap(self, step, partner, picks, got)
        for b in self.bots:
            if b:
                b.new_hand()

    def pick_swap(self, p):
        b = self.bots[p] or Bot(self, p, self.skill)
        if self.bots[p] is None:
            b.new_hand()
        return b.swap_pick(3, getattr(self, "swap_got", {}).get(p, ()))

    def play_hand(self, goulash=False):
        """Play one hand to the end. Returns the result dict."""
        io = self.io
        try:
            io.goulash_mode(goulash)          # chows switched off for goulash hands?
        except Exception:
            pass
        self.new_hand(jokers=bool(goulash and not io.online()))
        io.on_deal()
        if goulash:
            self.goulash()
            io.on_goulash_done()
        pass
        jokers_on = bool(goulash and not io.online())
        cur = self.dealer
        need_draw = False
        while True:
            self.turn = cur
            if need_draw:
                t = self.draw_tile(cur)
                if t is None:
                    return self._draw_game()
                io.on_draw(cur)
            need_draw = True
            if jokers_on:
                for q0 in [cur] + [x for x in range(4) if x != cur]:
                    if self.swap_jokers(q0):
                        getattr(io, "on_jokerswap", lambda q: None)(q0)
            # --- can the player go out?
            while True:
                v = self.vec(cur)
                wins = winning_hands(v, self.wind_of(cur), self.emask(cur), self.any_exposed(cur), False, self.jokers(cur))
                if cur == 0:
                    ban = self.human_banned()
                    ok = [h for h in wins if TR.HANDS[h][0] not in ban]
                    if wins and not ok:
                        io.on_banned([TR.HANDS[h][0] for h in wins])
                    wins = ok
                if wins and (cur not in self.humans or io.auto_win(cur)):
                    self.finish_win(cur, wins, True)
                    io.on_over()
                    return self.result
                opts = self.self_kongs(cur)
                if cur in self.humans:
                    io.set_canwin(bool(wins), cur)
                act = io.human_turn(self, opts, cur) if cur in self.humans else self.bots[cur].turn(opts)
                if cur in self.humans:
                    io.set_canwin(False, cur)
                if cur not in self.humans and self.bots[cur] is None:      # a person dropped out mid-turn
                    self.bots[cur] = Bot(self, cur, self.skill)
                    self.bots[cur].new_hand()
                    act = self.bots[cur].turn(opts)
                kind = act[0]
                if kind == "mahjong":      # a person pressed the Mah Jong button on a finished hand
                    self.finish_win(cur, act[1], True)
                    io.on_over()
                    return self.result
                if kind == "kong":
                    self.declare_kong(cur, act[1])
                    io.on_kong(cur)
                    t = self.draw_tile(cur)
                    if t is None:
                        return self._draw_game()
                    io.on_draw(cur)
                    continue
                break
            t = act[1]
            self.discard(cur, t)
            io.on_discard(cur, t)
            if cur == 0 and not io.online() and io.undo_window(self, t):      # you took the discard back
                self.disc[0].pop()
                self.conc[0].append(t)
                self.live = None
                need_draw = False
                io.on_undo(t)
                continue
            res = self._resolve_claims(cur, t)
            if res is None:
                io.pause_between()
                self.live = None
                cur = (cur + 1) % 4
                continue
            if res[0] == "win":
                _, q, hands = res
                self.finish_win(q, hands, False, from_p=cur, tile=t)
                io.on_over()
                return self.result
            q, kind = res
            self.take_claim(q, kind)
            io.on_claim(q, kind)
            cur = q
            need_draw = False
            if kind == "kong":
                t2 = self.draw_tile(cur)
                if t2 is None:
                    return self._draw_game()
                io.on_draw(cur)

    def _draw_game(self):
        self.over = True
        self.result = {"kind": "draw"}
        self.io.on_over()
        return self.result

    def _resolve_claims(self, frm, t):
        io = self.io
        order = [(frm + i) % 4 for i in range(1, 4)]
        opts = {q: self.claim_options(q, t, frm) for q in order}
        ban = self.human_banned()
        # --- going out comes first; the player nearest the discarder in turn order wins ties
        for q in order:
            w = opts[q]["win"]
            if q in self.humans:
                if q == 0:
                    w = [h for h in w if TR.HANDS[h][0] not in ban]
                if w and io.human_win_claim(self, t, frm, q):
                    return ("win", q, w)
            elif w and self.bots[q] and self.bots[q].accept_win(w):
                return ("win", q, w)
        # --- pung or kong
        for q in order:
            o = opts[q]
            if not o["pung"]:
                continue
            if q in self.humans:
                ans = io.human_claim(self, t, frm, o, [], q)
                if ans in ("pung", "kong"):
                    return (q, ans)
            elif self.bots[q]:
                ans = self.bots[q].claim(t, o)
                if ans:
                    return (q, ans)
        return None


# ------------------------------------------------------------------ the computer players
class Bot:
    # how each level behaves
    PARAMS = {
        "Beginner": dict(replan=7, noise=1.6, topk=60, seen=False, miss_win=0.20, claim=0.45, rand_disc=0.18, kong=0.0),
        "Average": dict(replan=4, noise=0.6, topk=200, seen=False, miss_win=0.03, claim=0.8, rand_disc=0.04, kong=0.7),
        "Hard": dict(replan=2, noise=0.0, topk=600, seen=True, miss_win=0.0, claim=1.0, rand_disc=0.0, kong=1.0),
    }

    def __init__(self, game, seat, skill):
        self.g = game
        self.seat = seat
        self.skill = skill
        self.P = self.PARAMS[skill]
        self.rows = None
        self.turns = 0
        self.lock = threading.Lock()
        self.warm = False

    def new_hand(self):
        self.rows = None
        self.turns = 0
        self.warm = False
        self.away = None
        self.rng = random.Random(self.g.rng.random())
        self.np_rng = np.random.default_rng(self.rng.randrange(2 ** 31))

    # ---- planning: keep a short list of the hands this player is aiming at
    def _plan(self, full):
        g, t = self.g, TABLE
        p = self.seat
        h = g.vec(p)
        J = g.jokers(p)
        h8 = np.clip(h, 0, 4).astype(np.int8)
        if full or self.rows is None or len(self.rows) == 0:
            cand = np.arange(t.n)
            valid = np.ones(t.n, bool)
            w = g.wind_of(p)
            valid &= (t.wind == -1) | (t.wind == w)
            if NOCHOW:
                valid &= t.nc
            if g.any_exposed(p):
                valid &= t.expo[t.hand]
            em = g.emask(p)
            if em:
                valid &= (t.pm & np.uint64(em)) == np.uint64(em)
            need = np.maximum(np.maximum(t.V - h8[None, :], 0).sum(axis=1, dtype=np.int16) - J, 0)      # each joker fills one tile
            need = np.where(valid, need, 99)
            k = min(self.P["topk"] * 3, t.n)
            sel = np.argpartition(need, k - 1)[:k]
            self.rows = sel[need[sel] < 99]
        # score the short list with what is now known
        R = t.V[self.rows]
        d = np.maximum(np.maximum(R - h8[None, :], 0).sum(axis=1).astype(np.float64) - J, 0)
        if self.P["seen"]:
            avail = np.clip(4 - h - g.seen_for(p), 0, 4)
            short = np.maximum(np.maximum(R - h8[None, :], 0) - avail[None, :], 0).sum(axis=1)
            d = d + 3.0 * short
        if self.P["noise"]:
            d = d + self.np_rng.random(len(d)) * self.P["noise"]
        keep = min(self.P["topk"], len(d))
        sel = np.argsort(d)[:keep]
        self.rows = self.rows[sel]
        return h, t.V[self.rows], d[sel]

    def _discard_choice(self, full=False):
        g = self.g
        p = self.seat
        real = [t for t in g.conc[p] if t < JOKER] or list(g.conc[p])      # jokers are only thrown when nothing else is left
        if self.rng.random() < self.P["rand_disc"]:
            return self.rng.choice(real)
        h, R, d = self._plan(full)
        if len(R) == 0:
            return self.rng.choice(real)
        h8 = np.clip(h, 0, 4).astype(np.int8)
        d0 = np.maximum(np.maximum(R - h8[None, :], 0).sum(axis=1) - g.jokers(p), 0)
        self.away = int(d0.min())
        ge = (R >= h8[None, :]).astype(np.int16)         # discarding t costs a tile on rows that need all of it
        dd = d0[:, None] + ge
        cost = dd.min(axis=0).astype(np.float64)
        wgt = np.exp(-1.2 * (d0 - d0.min()))
        use = (wgt[:, None] * ge).sum(axis=0) / wgt.sum()
        score = cost + 0.5 * use
        # a tile only just thrown by others is safer; a single honour is least useful - keep the default order
        best, bs = None, 1e9
        for t in set(real):
            s = score[t] + self.rng.random() * 0.01
            if s < bs:
                best, bs = t, s
        return best

    def swap_pick(self, n=3, avoid=()):
        """The three tiles this player would pass in a goulash: the ones least useful to the hands being built.
        Tiles just received in the previous swap are not passed straight back while there is any other choice."""
        g, p = self.g, self.seat
        saved = list(g.conc[p])
        rd = self.P["rand_disc"]
        self.P = dict(self.P, rand_disc=0)
        out, hold, left = [], [], list(avoid)
        try:
            with self.lock:
                tries = 0
                while len(out) < n and tries < 3 * n + 6:
                    tries += 1
                    t = self._discard_choice(len(out) + len(hold) == 0)
                    if t in left and len(g.conc[p]) > n + 6:
                        left.remove(t)
                        hold.append(t)
                        g.conc[p].remove(t)
                        continue
                    out.append(t)
                    g.conc[p].remove(t)
        finally:
            g.conc[p][:] = saved
            self.P = dict(self.P, rand_disc=rd)
        if len(out) < n:
            rest = list(saved)
            for t in out:
                rest.remove(t)
            out += rest[:n - len(out)]
        return out

    def prewarm(self):
        """Done in the background while you think about your first throw, so the computer's first turn is quick."""
        with self.lock:
            if self.rows is None and self.turns == 0:
                self._plan(True)
                self.warm = True

    def turn(self, kongs):
        with self.lock:
            return self._turn(kongs)

    def _turn(self, kongs):
        g = self.g
        self.turns += 1
        full = self.rows is None or (self.turns % self.P["replan"] == 1 and not (self.warm and self.turns == 1))
        if kongs and self.rng.random() < self.P["kong"]:
            for t in kongs:
                if self._kong_ok(t):
                    return ("kong", t)
        return ("discard", self._discard_choice(full))

    def _kong_ok(self, t):
        # a kong must sit in a pung of the hand being built: check the table's pung marks
        g = self.g
        p = self.seat
        if self.rows is None or len(self.rows) == 0:
            return True
        return bool(((TABLE.pm[self.rows] >> np.uint64(t)) & np.uint64(1)).any())

    def accept_win(self, wins):
        return self.rng.random() >= self.P["miss_win"]

    def claim(self, t, opts):
        with self.lock:
            return self._claim(t, opts)

    def _claim(self, t, opts):
        g = self.g
        p = self.seat
        if self.rng.random() > self.P["claim"]:
            return None
        # would the pung help? compare tiles-needed now against after taking it
        h, R, d = self._plan(False)
        if len(R) == 0:
            return None
        h8 = np.clip(h, 0, 4).astype(np.int8)
        J = g.jokers(p)
        before = max(int(np.maximum(R - h8[None, :], 0).sum(axis=1).min()) - J, 0)
        valid = ((TABLE.pm[self.rows] >> np.uint64(t)) & np.uint64(1)).astype(bool)
        valid &= TABLE.expo[TABLE.hand[self.rows]]
        em = g.emask(p)
        if em:
            valid &= (TABLE.pm[self.rows] & np.uint64(em)) == np.uint64(em)
        if not valid.any():
            return None
        R2 = R[valid]
        h2 = h8.copy()
        h2[t] += 1
        used = max(0, 2 - int(h8[t]))                     # jokers the pung would use up
        after = np.maximum(np.maximum(R2 - h2[None, :], 0).sum(axis=1) - (J - used), 0)
        # after taking the pung we must throw one tile away: that costs one tile at worst
        gain = before - int(after.min())
        if gain >= 1 or (gain == 0 and self.skill == "Beginner" and self.rng.random() < 0.5):
            if opts["kong"] and self.rng.random() < self.P["kong"] + 0.3:
                return "kong"
            return "pung"
        return None


def fish_flag(g, p):
    """True when seat p is exactly one tile from winning (a computer player from its own plan, a human from the hand table)."""
    b = g.bots[p] if getattr(g, "bots", None) else None
    if b is not None:
        return getattr(b, "away", None) == 1
    t = TABLE
    h = g.vec(p)
    J = g.jokers(p)
    em = g.emask(p)
    key = (g.hand_no, h.tobytes(), J, em, bool(g.any_exposed(p)), bool(NOCHOW))
    c = g.__dict__.setdefault("_fishc", {})
    if p in c and c[p][0] == key:
        return c[p][1]
    h8 = np.clip(h, 0, 4).astype(np.int8)
    valid = (t.wind == -1) | (t.wind == g.wind_of(p))
    if NOCHOW:
        valid &= t.nc
    if g.any_exposed(p):
        valid &= t.expo[t.hand]
    if em:
        valid &= (t.pm & np.uint64(em)) == np.uint64(em)
    need = np.maximum(np.maximum(t.V - h8[None, :], 0).sum(axis=1, dtype=np.int16) - J, 0)
    need = np.where(valid, need, 99)
    res = bool(int(need.min()) == 1)
    c[p] = (key, res)
    return res
