# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""
Trainer.py - Mah Jong Trainer: an offline British Mah Jong table game with a built-in coach.

British Mah Jong, win-only (no points), hands from Thompson & Maloney's
"The Mah Jong Player's Companion".  You play against three computer players (Beginner / Average / Hard);
the coach shows which book hands your tiles are closest to.  Nothing needs the internet.

Files:  Trainer.py (this file: the hands, the coach, the practice room)
        mj_app.py (the table screen and the game loop)   mj_engine.py (rules and computer players)
        mj_web.py (the window)   handtable.npz (fast hand recognition; rebuilt by mj_tablegen.py)

Command line (optional):
    python Trainer.py                        play
    python Trainer.py 2B 9B 3C ... (13 tiles) ask for advice on typed tiles, no window
    options: --wind E|S|W|N  --draws 18  --sims 3000  --top 12  --tile-height 72  --keep-console

Tile codes: 3B = 3 Bamboo, 5C = 5 Character, 9O = 9 Circle, E S W N = winds, RD GD WD = red / green / white dragon

How the ranking works: every generated valid version of each book hand is checked against random shuffles of
the unseen tiles (tiles already thrown or shown are left out). A hand's "chance" is the share of shuffles where at
least one version can be completed within your draws. House rules built in: discards can be picked up only to make a
pung/kong or to go out (never a chow), and only in hands the book allows to be exposed.
"""

import re
import os as _os
import sys as _sys

# Crash safety net (before the heavy imports): no Windows "stopped working" box, and a hard crash writes where it happened
if _os.name == "nt":
    try:
        import ctypes as _ct
        _ct.windll.kernel32.SetErrorMode(0x8003)
    except Exception:
        pass
try:
    import faulthandler as _fh
    _CRASHF = open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "mj_crash.txt"), "w")
    _fh.enable(file=_CRASHF, all_threads=True)
except Exception:
    pass


def _boot_hide():
    """Get the command window out of sight straight away (before the slow imports below)."""
    if _os.name != "nt" or "--keep-console" in _sys.argv:
        return
    if any(not a.startswith("-") for a in _sys.argv[1:]):   # tiles typed on the command line: keep the window
        return
    try:
        import ctypes
        h = ctypes.windll.kernel32.GetConsoleWindow()
        if h:
            ctypes.windll.user32.ShowWindow(h, 0)   # SW_HIDE
    except Exception:
        pass


_ONE = None


def _one_copy():
    """Only one copy of the game may run. A second copy brings the open game window to the front and quits at once."""
    global _ONE
    try:
        if _os.name == "nt":
            import ctypes
            k = ctypes.windll.kernel32
            k.CreateMutexW.restype = ctypes.c_void_p
            _ONE = k.CreateMutexW(None, False, "Local\\MahJongTrainerOneCopy")
            if k.GetLastError() != 183:          # 183 = already exists: another copy is running
                return True
            u = ctypes.windll.user32
            found = []
            proto = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

            def look(h, _l):
                if u.IsWindowVisible(h):
                    n = u.GetWindowTextLengthW(h)
                    if n:
                        b = ctypes.create_unicode_buffer(n + 1)
                        u.GetWindowTextW(h, b, n + 1)
                        if b.value.startswith("Mah Jong"):
                            found.append(h)
                return True
            u.EnumWindows(proto(look), 0)
            for h in found[:1]:
                u.ShowWindow(h, 9)               # SW_RESTORE
                u.SetForegroundWindow(h)
            return False
        import fcntl
        import tempfile
        _ONE = open(_os.path.join(tempfile.gettempdir(), "mahjong_trainer_one_copy.lock"), "w")
        try:
            fcntl.flock(_ONE, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return False
    except Exception:
        pass
    return True


WEB = None
if __name__ == "__main__" and not any(not a.startswith("-") for a in _sys.argv[1:]):
    if not _one_copy():
        _sys.exit(0)
    _boot_hide()
    try:   # the window opens now and says "Starting up" while the heavy parts below load
        import mj_web
        WEB = mj_web.early()
    except Exception as _e:
        print("Could not open the window:", _e)

import argparse
import json
import sys
import time
from itertools import combinations, combinations_with_replacement, permutations, product
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------- tiles
NAMES = [f"{n}{s}" for s in "BCO" for n in range(1, 10)] + ["E", "S", "W", "N", "RD", "GD", "WD"]
IDX = {n: i for i, n in enumerate(NAMES)}
SUITS = "BCO"
WINDS = [27, 28, 29, 30]
DRAGONS = [32, 31, 33]  # Green, Red, White — book order (GRW)
HONOURS = WINDS + DRAGONS
DRAGON_OF = {"B": 32, "C": 31, "O": 33}  # green-bamboo, red-character, white-circle
WIND_IDX = {"E": 27, "S": 28, "W": 29, "N": 30}


def tile(s, n):
    return {"B": 0, "C": 9, "O": 18}[s] + n - 1


def R(s, a, b):
    return [tile(s, n) for n in range(a, b + 1)]


def P(t):  # pung (may be claimed from a discard if the hand allows exposure)
    return ([t] * 3, True)


def X(tiles):
    return (list(tiles), False)


def PR(t):
    return X([t, t])


TERMINALS = [tile(s, n) for s in SUITS for n in (1, 9)]
HON_TERM = HONOURS + TERMINALS  # honours + 1s and 9s (13 types)


# ---------------------------------------------------------------- hands
# each generator yields a list of sets: (tiles, is_pung)

def g_wriggly_snake(held, wind):
    for s in SUITS:
        base = R(s, 1, 9) + WINDS
        for e in base:
            yield [X(base), X([e])]


def g_windfall(held, wind):
    for s in SUITS:
        for combo in combinations(range(1, 10), 5):
            yield [X(WINDS)] + [PR(tile(s, n)) for n in combo]


def g_windy_chow(held, wind):
    for a, b, c in product(range(1, 8), repeat=3):
        base = [X(R("B", a, a + 2)), X(R("C", b, b + 2)), X(R("O", c, c + 2)), X(WINDS)]
        for w in WINDS:
            yield base + [X([w])]


def g_chop_suey(held, wind):
    for w in WINDS:
        yield [X(R(s, 1, 3)) for s in SUITS] + [X(WINDS), X([w])]


def g_chow_mein(held, wind):
    for w in WINDS:
        yield [X(R(s, 7, 9)) for s in SUITS] + [X(WINDS), X([w])]


def g_windy_n(n):
    def g(held, wind):
        for w in WINDS:
            yield [X(WINDS), X([w])] + [P(tile(s, n)) for s in SUITS]
    return g


def g_windvane(held, wind):
    for a, b, c in product(range(1, 10), repeat=3):
        for w in WINDS:
            yield [X(WINDS), X([w]), X([]), P(tile("B", a)), P(tile("C", b)), P(tile("O", c))]


def g_windy_dragons(held, wind):
    for ds in combinations(DRAGONS, 2):
        yield [PR(w) for w in WINDS] + [P(d) for d in ds]


def g_civil_war(held, wind):
    for A, B in permutations(SUITS, 2):
        yield [P(30), P(28), X([tile(A, 1), tile(A, 1), tile(A, 6), tile(A, 8)]),
               X([tile(B, 1), tile(B, 5), tile(B, 6), tile(B, 8)])]


def g_four_blessings(held, wind):
    for p in range(34):
        yield [P(w) for w in WINDS] + [PR(p)]


def g_hachi_ban(held, wind):
    for s in SUITS:
        for a, b in ((1, 8), (2, 9)):
            run = X(R(s, a, b))
            for ws in combinations(WINDS, 3):
                yield [run] + [PR(w) for w in ws]
            yield [run] + [PR(d) for d in DRAGONS]


def g_dragonfly(held, wind):
    for a, b, c in product(range(1, 10), repeat=3):
        base = [X(DRAGONS), P(tile("B", a)), P(tile("C", b)), P(tile("O", c))]
        for p in range(27):
            yield base + [PR(p)]


def g_dragons_breath(held, wind):
    for s in SUITS:
        for combo in combinations(range(1, 10), 5):
            for d in DRAGONS:
                yield [X(DRAGONS), X([d])] + [PR(tile(s, n)) for n in combo]


def g_wriggly_dragon(held, wind):
    for s in SUITS:
        for d in DRAGONS:
            yield [X(R(s, 1, 9)), X(DRAGONS), X([d])]


def g_all_pair_jade(held, wind):
    gb = [tile("B", n) for n in (2, 3, 4, 6, 8)]
    for pg in (1, 2):
        for cs in product((0, 1, 2), repeat=5):
            if sum(cs) in (5, 6) and sum(cs) + pg == 7:
                yield [PR(t) for t, c in zip(gb, cs) for _ in range(c)] + [PR(32) for _ in range(pg)]


def g_dragons_teeth(held, wind):
    for s in "CO":
        for a in (1, 2):
            run = R(s, a, a + 6)
            for e in run:
                yield [X(run), X([e]), P(33), P(31)]


def g_three_great_scholars(held, wind):
    for s in SUITS:
        opts = [P(tile(s, n)) for n in range(1, 10)] + [X(R(s, a, a + 2)) for a in range(1, 8)]
        pairs = [tile(s, n) for n in range(1, 10)] + WINDS
        for o in opts:
            for p in pairs:
                yield [P(31), P(32), P(33), o, PR(p)]


def g_golden_gates(held, wind):
    for s in SUITS:
        base = [PR(tile(s, n)) for n in (2, 4, 6, 8)] + [P(DRAGON_OF[s])]
        for n in (1, 9):
            yield base + [P(tile(s, n))]


def g_dragons_gates(held, wind):
    for s in SUITS:
        run = X(R(s, 2, 8))
        for e in range(2, 9):
            for n in (1, 9):
                yield [run, X([tile(s, e)]), P(tile(s, n)), P(DRAGON_OF[s])]


def g_dragon_pungs(d, s):
    def g(held, wind):
        for combo in combinations(range(1, 10), 3):
            for pr in range(1, 10):
                yield [P(d)] + [P(tile(s, n)) for n in combo] + [PR(tile(s, pr))]
    return g


def g_dragons_tail(held, wind):
    for s in SUITS:
        run = X(R(s, 1, 9))
        for d in DRAGONS:
            for w in WINDS:
                yield [run, P(d), PR(w)]
                yield [run, P(w), PR(d)]


def g_run_pung_pair(held, wind):
    for s in SUITS:
        for a in range(1, 10):
            for b in range(1, 10):
                if a != b:
                    yield [X(R(s, 1, 9)), P(tile(s, a)), PR(tile(s, b))]


def g_gates_of_heaven(held, wind):
    for s in SUITS:
        run = X(R(s, 2, 8))
        for e in range(2, 9):
            yield [run, X([tile(s, e)]), P(tile(s, 1)), P(tile(s, 9))]


def g_confused_gates(held, wind):
    for A, B, C in permutations(SUITS, 3):
        for e in range(2, 9):
            yield [X(R(A, 2, 8)), X([tile(A, e)]), P(tile(B, 1)), P(tile(C, 9))]


def g_guardian_winds(held, wind):
    for s in SUITS:
        for w in WINDS:
            for w2 in WINDS:
                if w != w2:
                    yield [X(R(s, 1, 9)), P(w), PR(w2)]


def g_guardian_dragons(held, wind):
    for s in SUITS:
        for d in DRAGONS:
            for d2 in DRAGONS:
                if d != d2:
                    yield [X(R(s, 1, 9)), P(d), PR(d2)]


def g_five_odd_honours(held, wind):
    for s in SUITS:
        for combo in combinations(HONOURS, 5):
            yield [X(R(s, 1, 9)), X(combo)]


def g_grand_sequence(held, wind):
    for s in SUITS:
        for a, b in combinations_with_replacement(range(1, 10), 2):
            for h in HONOURS:
                yield [X(R(s, 1, 9)), X([tile(s, a), tile(s, b)]), P(h)]


def g_gretas_garden(held, wind):
    for s in SUITS:
        yield [X(R(s, 1, 7)), X(WINDS), X(DRAGONS)]


def g_gretas_dragon(held, wind):
    for s in SUITS:
        for d in DRAGONS:
            yield [X(R(s, 1, 7)), X(WINDS), P(d)]


def g_red_lantern(held, wind):
    for s in SUITS:
        for e in range(1, 8):
            yield [X(R(s, 1, 7)), X([tile(s, e)]), P(31), P(wind)]


def g_gerties_garter(held, wind):
    for A, B in combinations(SUITS, 2):
        yield [X(R(A, 1, 7)), X(R(B, 1, 7))]


def g_yin_yang(held, wind):
    for A, B in permutations(SUITS, 2):
        yield [X([tile(A, n) for n in (1, 1, 2, 3, 4, 5, 5)]), X([tile(B, n) for n in (5, 5, 6, 7, 8, 9, 9)])]


def g_big_robert(held, wind):
    for a, b, c in product(range(1, 7), repeat=3):
        base = [X(R("B", a, a + 3)), X(R("C", b, b + 3)), X(R("O", c, c + 3))]
        for h in HONOURS:
            yield base + [PR(h)]


def g_chow_chow(held, wind):
    for s in SUITS:
        for combo in combinations_with_replacement(range(1, 8), 4):
            for p in range(1, 10):
                yield [X(R(s, a, a + 2)) for a in combo] + [PR(tile(s, p))]


def g_little_brother(held, wind):
    for a, b, c in product(range(1, 8), repeat=3):
        base = [X(R("B", a, a + 2)), X(R("C", b, b + 2)), X(R("O", c, c + 2)), PR(wind)]
        for s in SUITS:
            for n in range(1, 8):
                yield base + [X(R(s, n, n + 2))]


def g_hovering_angel(held, wind):
    for a, b, c in product(range(1, 8), repeat=3):
        base = [X(R("B", a, a + 2)), X(R("C", b, b + 2)), X(R("O", c, c + 2)), P(wind)]
        for d in DRAGONS:
            yield base + [PR(d)]


def g_knitting(held, wind):
    for A, B in combinations(SUITS, 2):
        for combo in combinations_with_replacement(range(1, 10), 7):
            yield [X([tile(A, n), tile(B, n)]) for n in combo]


def g_triple_knitting(held, wind):
    for combo in combinations_with_replacement(range(1, 10), 4):
        base = [X([tile(s, n) for s in SUITS]) for n in combo]
        for m in range(1, 10):
            for A, B in combinations(SUITS, 2):
                yield base + [X([tile(A, m), tile(B, m)])]


def g_heavenly_twins(held, wind):
    for s in SUITS:
        for combo in combinations(range(1, 10), 7):
            yield [PR(tile(s, n)) for n in combo]


def g_sparrow(held, wind):
    yield [X([tile("B", 1)] * 4)] + [PR(tile("B", n)) for n in (2, 3, 4, 6, 8)]


def g_all_pair(held, wind):
    for s in SUITS:
        types = [tile(s, n) for n in range(1, 10)] + HONOURS
        for combo in combinations(range(16), 7):
            if combo[-1] >= 9:  # at least one honour pair
                yield [PR(types[i]) for i in combo]


def g_all_pair_honours(held, wind):
    for combo in combinations(HON_TERM, 7):
        yield [PR(t) for t in combo]


def g_seven_twins(held, wind):
    rng = np.random.default_rng(7)
    for _ in range(40):
        score = -np.minimum(held, 2) + rng.random(34) * 0.9
        pick = np.argsort(score)[:7]
        yield [PR(int(t)) for t in pick]


def g_unique_wonder(held, wind):
    base = HONOURS + TERMINALS
    for e in base:
        yield [X(base), X([e])]


def g_all_honours(held, wind):
    for pungs in combinations(HON_TERM, 4):
        for p in HON_TERM:
            if p not in pungs:
                yield [P(t) for t in pungs] + [PR(p)]


def g_ordinary(allow_honours):
    def g(held, wind):
        for s in SUITS:
            punglist = [tile(s, n) for n in range(1, 10)] + (HONOURS if allow_honours else [])
            pungs = sorted(punglist, key=lambda t: -min(held[t], 3))[:9]
            chows = sorted(range(1, 8), key=lambda a: -sum(min(held[t], 1) for t in R(s, a, a + 2)))[:4]
            pairs = punglist
            for ps in combinations(pungs, 4):
                for pr in pairs:
                    yield [P(t) for t in ps] + [PR(pr)]
            for ps in combinations(pungs, 3):
                for a in chows:
                    for pr in pairs:
                        yield [P(t) for t in ps] + [X(R(s, a, a + 2)), PR(pr)]
    return g


def _top_chows(s, held, n):
    """The n chows in suit s that overlap your hand most (unheld ones are all alike)."""
    return sorted(range(1, 8), key=lambda a: -sum(min(held[t], 1) for t in R(s, a, a + 2)))[:n]


def _mixed_chows(held, n):
    """Mixed chow = three consecutive numbers, one from each suit. Returns the n best."""
    cands = []
    for a in range(1, 8):
        for perm in permutations(SUITS):
            tiles = [tile(s, a + i) for i, s in enumerate(perm)]
            cands.append((-sum(min(held[t], 1) for t in tiles), tiles))
    cands.sort(key=lambda c: c[0])
    return [t for _, t in cands[:n]]


def g_moon_at_bottom_of_well(held, wind):
    # all Circles: chows 123, 456, 789 + any other chow + pair
    for fourth in range(1, 8):
        for p in range(1, 10):
            yield [X(R("O", 1, 3)), X(R("O", 4, 6)), X(R("O", 7, 9)),
                   X(R("O", fourth, fourth + 2)), PR(tile("O", p))]


def g_three_philosophers(held, wind):
    chows = {s: _top_chows(s, held, 3) for s in SUITS}
    pairs = sorted(range(27), key=lambda t: -min(held[t], 2))[:6]
    mixed = _mixed_chows(held, 8)
    for a, b, c in product(chows["B"], chows["C"], chows["O"]):
        base = [X(R("B", a, a + 2)), X(R("C", b, b + 2)), X(R("O", c, c + 2))]
        for mc in mixed:
            for p in pairs:
                yield base + [X(mc), PR(p)]


def g_crazy_chows(held, wind):
    mixed = _mixed_chows(held, 10)
    mpairs = [[tile(A, n), tile(B, n)] for n in range(1, 10) for A, B in combinations(SUITS, 2)]
    mpairs.sort(key=lambda t: -sum(min(held[x], 1) for x in t))
    for combo in combinations_with_replacement(range(len(mixed)), 4):
        for mp in mpairs[:8]:
            yield [X(mixed[i]) for i in combo] + [X(mp)]


def g_little_robert(held, wind):
    chows = {s: _top_chows(s, held, 3) for s in SUITS}
    ranked = sorted(range(27), key=lambda t: -min(held[t], 3))[:8]
    for a, b, c in product(chows["B"], chows["C"], chows["O"]):
        base = [X(R("B", a, a + 2)), X(R("C", b, b + 2)), X(R("O", c, c + 2))]
        for pg in ranked:
            for pr in ranked:
                if pg != pr:
                    yield base + [X([pg] * 3), PR(pr)]


def g_all_pair_ruby_jade(held, wind):
    # RR + GG + five pairs of bamboos, mixing red (1,5,7,9) and green (2,3,4,6,8)
    green = {2, 3, 4, 6, 8}
    for combo in combinations(range(1, 10), 5):
        if set(combo) - green and set(combo) & green:
            yield [PR(31), PR(32)] + [PR(tile("B", n)) for n in combo]


def g_apple_blossom(held, wind):
    mixed = _mixed_chows(held, 12)
    for combo in combinations_with_replacement(range(len(mixed)), 3):
        yield [P(33), PR(32)] + [X(mixed[i]) for i in combo]


def g_red_waratah(held, wind):
    # RRR + GG + pung of red bamboos (1,5,7,9) + pung of Circles + pung of Characters
    for rb in (1, 5, 7, 9):
        for o in range(1, 10):
            for c in range(1, 10):
                yield [P(31), PR(32), P(tile("B", rb)), P(tile("O", o)), P(tile("C", c))]


def g_sunrise(held, wind):
    # PUNG East + Pr White Dragons + P/K in each suit, no 1s or 9s
    for b in range(2, 9):
        for c in range(2, 9):
            for o in range(2, 9):
                yield [P(27), PR(33), P(tile("B", b)), P(tile("C", c)), P(tile("O", o))]


def g_sunset(held, wind):
    # PUNG West + Pr Red Dragons + P/K in each suit, no 1s or 9s
    for b in range(2, 9):
        for c in range(2, 9):
            for o in range(2, 9):
                yield [P(29), PR(31), P(tile("B", b)), P(tile("C", c)), P(tile("O", o))]


def g_numbers_in_parallel(held, wind):
    # P/K + Pr of Dragons (or of Winds) + P/K of the same number in each suit, no 1s or 9s
    for n in range(2, 9):
        for grp in (DRAGONS, WINDS):
            for a in grp:
                for b in grp:
                    if a != b:
                        yield [P(a), PR(b)] + [P(tile(s, n)) for s in SUITS]


def g_numbers_doubled(held, wind):
    # Pr of a Wind or Dragon + two numbers, each as a P/K in the same two suits, no 1s or 9s
    for s2 in combinations(SUITS, 2):
        for ns in combinations(range(2, 9), 2):
            for h in HONOURS:
                yield [PR(h)] + [P(tile(s, n)) for s in s2 for n in ns]


def g_robin(held, wind):
    # Chow in one suit + two Chows in a second suit + Chow and Pr in the third suit
    chows = {s: _top_chows(s, held, 4) for s in SUITS}
    for s2 in SUITS:
        for s3 in SUITS:
            if s3 == s2:
                continue
            s1 = next(s for s in SUITS if s != s2 and s != s3)
            pairs = sorted(range(1, 10), key=lambda n: -min(held[tile(s3, n)], 2))[:4]
            for a in chows[s1][:3]:
                for i, b in enumerate(chows[s2]):
                    for c in chows[s2][i:]:
                        for d in chows[s3][:3]:
                            for pr in pairs:
                                yield [X(R(s1, a, a + 2)), X(R(s2, b, b + 2)), X(R(s2, c, c + 2)),
                                       X(R(s3, d, d + 2)), PR(tile(s3, pr))]


# The twelve hands shown in the "Pung hands" section, easiest to hardest.
PUNG12 = ["Ordinary Mah Jong", "Dragonfly", "Purity", "All Honours", "Numbers Doubled", "Sunrise", "Sunset",
          "Red Coral", "White Opal", "Red Waratah", "Green Jade", "Numbers in Parallel"]


# ---- hands added from the rest of the book (Full Synopsis)
GREEN_B = (2, 3, 4, 6, 8)      # green bamboos
RED_B = (1, 5, 7, 9)           # red bamboos


def g_all_winds_dragons(held, wind):
    for pungs in combinations(HONOURS, 4):
        for p in HONOURS:
            if p not in pungs:
                yield [P(t) for t in pungs] + [PR(p)]


def g_chinese_odds(held, wind):
    for s in SUITS:
        odds = [1, 3, 5, 7, 9]
        for pungs in combinations(odds, 4):
            for pr in odds:
                if pr not in pungs:
                    yield [P(tile(s, n)) for n in pungs] + [PR(tile(s, pr))]


def g_dragonette(held, wind):
    for s in SUITS:
        for combo in combinations(range(2, 9), 3):
            for d in DRAGONS:
                yield [X(WINDS), X(DRAGONS), X([d])] + [PR(tile(s, n)) for n in combo]


def g_heads_and_tails(held, wind):
    for pungs in combinations(TERMINALS, 4):
        for p in TERMINALS:
            if p not in pungs:
                yield [P(t) for t in pungs] + [PR(p)]


def g_imperial_jade(held, wind):
    for pungs in combinations(GREEN_B, 3):
        for pr in GREEN_B:
            yield [P(32)] + [P(tile("B", n)) for n in pungs] + [PR(tile("B", pr))]
    for pungs in combinations(GREEN_B, 2):
        for pr in GREEN_B:
            yield [P(32), X(R("B", 2, 4))] + [P(tile("B", n)) for n in pungs] + [PR(tile("B", pr))]


def g_lillypilly(held, wind):
    for combo in combinations(range(1, 10), 3):
        yield [P(32), PR(33)] + [P(tile("O", n)) for n in combo]


def g_lily_of_the_valley(held, wind):
    for pungs in combinations(GREEN_B, 2):
        for pr in GREEN_B:
            yield [P(32), P(33)] + [P(tile("B", n)) for n in pungs] + [PR(tile("B", pr))]


def g_professors(held, wind):
    from itertools import combinations_with_replacement
    mixed = _mixed_chows_list()
    for combo in combinations_with_replacement(range(len(mixed)), 3):
        yield [X(mixed[i]) for i in combo] + [X(DRAGONS), PR(wind)]


def _mixed_chows_list():
    from itertools import permutations
    out = []
    for a in range(1, 8):
        for perm in permutations(SUITS):
            out.append([tile(s, a + i) for i, s in enumerate(perm)])
    return out


def g_red_lily(held, wind):
    for pungs in combinations(RED_B, 2):
        for pr in RED_B:
            yield [P(31), P(33)] + [P(tile("B", n)) for n in pungs] + [PR(tile("B", pr))]


def g_royal_ruby(held, wind):
    for pungs in combinations(RED_B, 3):
        for pr in RED_B:
            yield [P(31)] + [P(tile("B", n)) for n in pungs] + [PR(tile("B", pr))]


def g_ruby_jade(held, wind):
    for pungs in combinations(range(1, 10), 2):
        for pr in range(1, 10):
            yield [P(31), P(32)] + [P(tile("B", n)) for n in pungs] + [PR(tile("B", pr))]


def g_up_you_go(held, wind):
    for s in SUITS:
        yield [X(WINDS), X([tile(s, 2)]), X([tile(s, 4)] * 2), X([tile(s, 6)] * 3), X([tile(s, 8)] * 4)]


def g_down_you_go(held, wind):
    for s in SUITS:
        yield [X(WINDS), X([tile(s, 2)] * 4), X([tile(s, 4)] * 3), X([tile(s, 6)] * 2), X([tile(s, 8)])]


def g_dragons_run(held, wind):
    for s in SUITS:
        for w in WINDS:
            yield [X(DRAGONS), PR(w), X(R(s, 1, 9))]


def g_odds_evens(held, wind):
    for even_s in SUITS:
        odd = [s for s in SUITS if s != even_s]
        yield [X([tile(odd[0], n) for n in (1, 3, 5, 7, 9)]), X([tile(odd[1], n) for n in (1, 3, 5, 7, 9)]),
               X([tile(even_s, n) for n in (2, 4, 6, 8)])]


def _dragon_suit_hand(dragon, suit, nums):
    def g(held, wind):
        for pungs in combinations(nums, 3):
            for pr in nums:
                if pr not in pungs:
                    yield [P(dragon)] + [P(tile(suit, n)) for n in pungs] + [PR(tile(suit, pr))]
    return g


def g_blue_mountains(held, wind):
    for pungs in combinations((2, 3, 4, 5, 8, 9), 3):
        for pr in (2, 3, 4, 5, 8, 9):
            yield [P(32)] + [P(tile("O", n)) for n in pungs] + [PR(tile("O", pr))]


# name, book page, pungs may be exposed (red dot), generator, short book description
HANDS = [
    ("Ordinary Mah Jong", 42, True, g_ordinary(True),
     "Four P/K (or Three P/K + Chow) + Pr, all same suit, may inc. Winds & Dragons"),
    ("Purity", 48, True, g_ordinary(False),
     "Four P/K (or Three P/K + Chow) + Pr, all same suit, no Winds or Dragons"),
    ("All Honours", 44, True, g_all_honours,
     "Four P/K + Pr of Winds, Dragons, 1s and/or 9s"),
    ("Run, Pung & Pair", 9, False, g_run_pung_pair,
     "Run 1–9 + P/K + Pr, all in same suit"),
    ("Gates of Heaven", 9, False, g_gates_of_heaven,
     "Run 2–8 + one tile paired + 111 + 999, all in same suit"),
    ("Confused Gates", 9, False, g_confused_gates,
     "Run 2–8 + one tile paired + 111 + 999 in three different suits"),
    ("Wriggly Snake", 10, False, g_wriggly_snake,
     "Run 1–9 any one suit + ESWN + any tile paired"),
    ("Hachi Ban", 10, False, g_hachi_ban,
     "Run 1–8 or 2–9 one suit + three pairs of Winds or Dragons"),
    ("Guardian Winds", 10, False, g_guardian_winds,
     "Run 1–9 one suit + P/K + Pr of Winds"),
    ("Guardian Dragons", 10, False, g_guardian_dragons,
     "Run 1–9 one suit + P/K + Pr of Dragons"),
    ("Five Odd Honours", 11, False, g_five_odd_honours,
     "Run 1–9 one suit + five different Winds & Dragons"),
    ("Wriggly Dragon", 11, False, g_wriggly_dragon,
     "Run 1–9 one suit + GRW + Pr Dragons"),
    ("Grand Sequence", 11, False, g_grand_sequence,
     "Run 1–9 one suit + any two tiles paired + P/K of Winds or Dragons"),
    ("Dragon's Gates", 12, True, g_dragons_gates,
     "Run 2–8 + one paired + 111 or 999, same suit + P/K corresponding Dragon"),
    ("Dragon's Tail", 12, True, g_dragons_tail,
     "Run 1–9 one suit + P/K of Winds + Pr Dragons (or vice versa)"),
    ("Dragon's Teeth", 12, True, g_dragons_teeth,
     "Run 1–7 or 2–8 Characters or Circles + one paired + RRR + WWW"),
    ("Greta's Garden", 13, False, g_gretas_garden,
     "Run 1–7 one suit + ESWN + GRW"),
    ("Greta's Dragon", 13, False, g_gretas_dragon,
     "Run 1–7 one suit + ESWN + Pung any Dragons"),
    ("Red Lantern", 13, True, g_red_lantern,
     "Run 1–7 one suit + any tile paired + RRR + P/K OWN Wind"),
    ("Gertie's Garter", 14, False, g_gerties_garter,
     "Run 1–7 in one suit + Run 1–7 in another suit"),
    ("Yin Yang", 14, False, g_yin_yang,
     "Run 11,234,55 one suit + Run 55,678,99 another suit"),
    ("Big Robert", 14, False, g_big_robert,
     "Run of four tiles in each suit + Pr Winds or Dragons"),
    ("Chow Chow", 15, False, g_chow_chow,
     "Four Chows + Pr, all one suit (all tiles from wall inc. last)"),
    ("Little Brother", 17, False, g_little_brother,
     "Chow in each suit + Pr OWN Wind + Chow in any suit"),
    ("Hovering Angel", 17, False, g_hovering_angel,
     "Chow in each suit + P/K OWN Wind + Pr Dragons"),
    ("Knitting", 20, False, g_knitting,
     "Seven pairs of same numbers in two suits"),
    ("Triple Knitting", 20, False, g_triple_knitting,
     "Four sets same number in three suits + Knitting pair"),
    ("Sparrow's Sanctuary", 21, False, g_sparrow,
     "Two Pr of 1 Bamboo + Pr each green Bamboo (2,3,4,6,8)"),
    ("Heavenly Twins", 21, False, g_heavenly_twins,
     "Seven pairs same suit, no Honours (all from wall inc. last)"),
    ("All Pair", 22, False, g_all_pair,
     "Seven pairs, all same suit, may include Winds &/or Dragons"),
    ("All Pair Honours", 22, False, g_all_pair_honours,
     "Seven pairs of Winds, Dragons, 1s and/or 9s"),
    ("Seven Twins", 22, False, g_seven_twins,
     "Seven pairs any suit, may include Honours (all from wall)"),
    ("All Pair Jade", 23, False, g_all_pair_jade,
     "At least one Pr Green Dragons + five/six Pr green Bamboos (2,3,4,6,8)"),
    ("Windy Dragons", 25, True, g_windy_dragons,
     "Pairs of all four Winds + two Pungs of any Dragons"),
    ("Golden Gates", 25, True, g_golden_gates,
     "Pairs of 2,4,6,8 + P/K corresponding Dragon + P/K 1 or 9, same suit"),
    ("Windy Chow", 26, False, g_windy_chow,
     "Chow in each suit + ESWN + any Wind paired"),
    ("Chop Suey", 26, False, g_chop_suey,
     "ESWN + Chow 123 in each suit + any Wind paired"),
    ("Chow Mein", 26, False, g_chow_mein,
     "ESWN + Chow 789 in each suit + any Wind paired"),
    ("Windfall", 27, False, g_windfall,
     "ESWN + five pairs any one suit"),
    ("Windy Ones", 28, True, g_windy_n(1),
     "ESWN + P/K of 1s in each suit + any Wind paired"),
    ("Windy Nines", 28, True, g_windy_n(9),
     "ESWN + P/K of 9s in each suit + any Wind paired"),
    ("Windvane", 28, False, g_windvane,
     "ESWN + P/K in each suit + any Wind paired"),
    ("Three Sisters", 29, True, g_windy_n(3),
     "ESWN + P/K of 3s in each suit + any Wind paired"),
    ("Seven Brothers", 29, True, g_windy_n(7),
     "ESWN + P/K of 7s in each suit + any Wind paired"),
    ("Civil War", 30, True, g_civil_war,
     "Pung N + Pung S + 1,8,6,1 one suit + 1,8,6,5 another suit"),
    ("Four Blessings", 30, True, g_four_blessings,
     "Pung/Kong of each of the four Winds + any tile paired"),
    ("Dragonfly", 31, True, g_dragonfly,
     "GRW + P/K in each suit + Pr in any suit"),
    ("Dragon's Breath", 31, False, g_dragons_breath,
     "GRW + any Dragon paired + five pairs any one suit"),
    ("Three Great Scholars", 33, True, g_three_great_scholars,
     "GGG + RRR + WWW + P/K or Chow + Pr same suit"),
    ("Green Jade", 35, True, g_dragon_pungs(32, "B"),
     "GGG + three P/K + Pr Bamboos"),
    ("Red Coral", 35, True, g_dragon_pungs(31, "C"),
     "RRR + three P/K + Pr Characters"),
    ("White Opal", 35, True, g_dragon_pungs(33, "O"),
     "WWW + three P/K + Pr Circles"),
    ("Moon at Bottom of Well", 15, False, g_moon_at_bottom_of_well,
     "Four Chows (three in ascending order) + Pr, all in Circles"),
    ("Three Philosophers", 15, False, g_three_philosophers,
     "Chow in each suit + mixed Chow + Pr in any suit"),
    ("Crazy Chows", 16, False, g_crazy_chows,
     "Four mixed Chows + mixed pair"),
    ("Little Robert", 16, False, g_little_robert,
     "Chow in each suit + P/K + Pr in any suit"),
    ("All Pair Ruby Jade", 23, False, g_all_pair_ruby_jade,
     "RR + GG + five pairs of red & green Bamboos"),
    ("Apple Blossom", 33, True, g_apple_blossom,
     "Three mixed Chows + WWW + GG"),
    ("Red Waratah", 34, True, g_red_waratah,
     "RRR + GG + Pung red Bamboos + Pung Circles + Pung Characters"),
    ("Unique Wonder", 44, False, g_unique_wonder,
     "ESWN + GRW + 1s & 9s of each suit + any tile paired"),
    ("Sunrise", 42, True, g_sunrise,
     "PUNG East + Pr White Dragons + P/K in each suit, no 1s or 9s"),
    ("Sunset", 42, True, g_sunset,
     "PUNG West + Pr Red Dragons + P/K in each suit, no 1s or 9s"),
    ("Numbers in Parallel", 43, True, g_numbers_in_parallel,
     "P/K & Pr of Dragons or of Winds + P/K of same number in each suit, no 1s or 9s"),
    ("Numbers Doubled", 43, True, g_numbers_doubled,
     "Pr Winds or Dragons + two P/K numbers, each in the same two suits, no 1s or 9s"),
    ("Robin", 60, False, g_robin,
     "Chow in one suit + two Chows in another suit + Chow and Pr in the third suit (suits in any order)"),
    # ---- the rest of the book (Full Synopsis). Hands the book lists but does not illustrate are marked in mj_book.
    ("All Winds and Dragons", 46, True, g_all_winds_dragons,
     "Four P/K + Pr of Winds & Dragons"),
    ("Chinese Odds", 49, True, g_chinese_odds,
     "Four P/K + Pr of ODD numbers, all same suit"),
    ("Dragonette", 24, False, g_dragonette,
     "ESWN + GRW (one paired) + three Pr, all one suit, no terminals"),
    ("Heads and Tails", 45, True, g_heads_and_tails,
     "Four P/K + Pr of 1s & 9s in any suits"),
    ("Imperial Jade", 36, True, g_imperial_jade,
     "GGG + three P/K (or a Chow) + Pr green Bamboos (2, 3, 4, 6, 8)"),
    ("Lillypilly", 36, True, g_lillypilly,
     "GGG + WW + three P/K Circles"),
    ("Lily of the Valley", 36, True, g_lily_of_the_valley,
     "GGG + WWW + two P/K + Pr green Bamboos (2, 3, 4, 6, 8)"),
    ("The Professors", 19, False, g_professors,
     "Three mixed Chows + GRW + Pr of your OWN Wind"),
    ("Red Lily", 37, True, g_red_lily,
     "RRR + WWW + two P/K + Pr red Bamboos (1, 5, 7, 9)"),
    ("Royal Ruby", 37, True, g_royal_ruby,
     "RRR + three P/K + Pr red Bamboos (1, 5, 7, 9), no Chow"),
    ("Ruby Jade", 37, True, g_ruby_jade,
     "RRR + GGG + two P/K + Pr red & green Bamboos"),
    ("Up You Go", 57, False, g_up_you_go,
     "ESWN + 2, 44, 666, 8888 in one suit (Kong concealed)"),
    ("Down You Go", 57, False, g_down_you_go,
     "ESWN + 2222, 444, 66, 8 in one suit (Kong concealed)"),
    ("Dragon's Run", 59, False, g_dragons_run,
     "GRW + Pr Winds + Run 1-9 all one suit"),
    ("Odds and Evens", 60, False, g_odds_evens,
     "ODD numbers in two suits + EVEN numbers in the third suit, one tile of each"),
    ("Blue Mountains", 60, True, g_blue_mountains,
     "GGG + three P/K + Pr blue Circles (2, 3, 4, 5, 8, 9)"),
    ("White Elephant", 60, True, _dragon_suit_hand(33, "O", (2, 4, 6, 8)),
     "WWW + three P/K + Pr EVEN numbers in Circles"),
    ("Driven Snow", 60, True, _dragon_suit_hand(33, "C", (1, 3, 5, 7, 9)),
     "WWW + three P/K + Pr ODD Characters"),
    ("Dragon's Scales", 60, True, _dragon_suit_hand(31, "C", (2, 4, 6, 8)),
     "RRR + three P/K + Pr EVEN Characters"),
]


# ----------------------------------------------------------------------------------------------
# The book's own one-line descriptions ("Full synopsis of special hands", The Mah Jong Player's
# Companion, pages 56-60), word for word. They replace the shorter wording used until now.
# WALL_ONLY remembers which hands have the "all tiles from wall" rule (the rule is kept even where
# the book's one-liner does not repeat it).
WALL_ONLY = {h[0] for h in HANDS if "from wall" in h[4]} | {"Heavenly Twins"}
BOOK_DESC = {}
for _ln in """
Ordinary Mah Jong|Four P/K (or Three P/K + Chow) + Pr (all one suit); may inc. Winds or Dragons
Purity|Four P/K (or Three P/K + Chow) + Pr (all same suit); NOT inc. Winds + Dragons
All Honours|Four P/K + Pr Winds + Dragons + 1s & 9s in any suit
Run, Pung & Pair|Run 1–9 + P/K + Pr. All in same suit
Gates of Heaven|Run 2–8 + one tile paired + 111 + 999. All in same suit
Confused Gates|Run 2–8 + one tile paired + 111 + 999. Three different suits
Wriggly Snake|Run 1–9 in one suit + ESWN + any tile paired
Hachi Ban|Run 1–8 or 2–9 in one suit + Three Pr Winds or Dragons
Guardian Winds|Run 1–9 in one suit + P/K + Pr of Winds
Guardian Dragons|Run 1–9 in one suit + P/K + Pr Dragons
Five Odd Honours|Run 1–9 in one suit + Five different Winds & Dragons
Wriggly Dragon|Run 1–9 in one suit + GRW + Pr Dragons
Grand Sequence|Run 1–9 in one suit + any two tiles paired + P/K of Winds or Dragons
Dragon's Gates|Run 2–8 + one paired + 111 or 999 + P/K of Corresponding Dragons
Dragon's Tail|Run 1–9 in one suit + P/K of Winds + Pr Dragons (or vice versa)
Dragon's Teeth|Run 1–7 or 2–8 one paired of Characters or Circles + RRR + WWW
Greta's Garden|Run 1–7 in one suit + ESWN + GRW
Greta's Dragon|Run 1–7 in one suit + ESWN + Pung of Dragons
Red Lantern|Run 1–7 in one suit + any tile paired + RRR + P/K OWN Wind
Gertie's Garter|Run 1–7 in one suit + Run 1–7 in another suit
Yin Yang|Run 11, 234, 55 in one suit + Run 55, 678, 99 in another suit
Big Robert|Run of four tiles in each suit + Pr Winds or Dragons
Chow Chow|Four Chows + Pr, All ONE suit. All tiles from wall inc. last
Little Brother|Chow in each suit + Pr OWN Wind + Chow in any suit
Hovering Angel|Chow in each suit + P/K OWN Wind + Pr Dragons
Knitting|Seven Pr of same numbers in two suits
Triple Knitting|Four sets of same number in three suits + Knitting Pr
Sparrow's Sanctuary|Two Pr of 1 Bamboo + Pr of each GREEN Bamboo (2, 3, 4, 6, 8)
Heavenly Twins|Seven Pr all in same suit
Seven Twins|Seven Pr of any suit, may inc. Honours. All tiles from wall inc. last
All Pair|Seven Pr, All same suit, may include Winds &/or Dragons
All Pair Honours|Seven Pr, may be Winds &/or Dragons + 1s & 9s
All Pair Jade|GG or GG/GG + Five or Six Pr of GREEN Bamboos (2, 3, 4, 6, 8)
Windy Dragons|EE, SS, WW, NN + Two Pungs of any Dragons
Golden Gates|Run 22, 44, 66, 88 + 111 or 999 + Pung of Corresponding Dragons
Windy Chow|ESWN + Chow in each suit + any Wind paired
Chop Suey|ESWN + Chow 123 in each suit + any Wind paired
Chow Mein|ESWN + Chow 789 in each suit + any Wind paired
Windfall|ESWN + Five Pr. All one suit
Windy Ones|ESWN + P/K of 1s in each suit + any Wind paired
Windy Nines|ESWN + P/K of 9s in each suit + any Wind paired
Windvane|ESWN + P/K in each suit + any Wind paired
Three Sisters|ESWN + P/K of 3s in each suit + any Wind paired
Seven Brothers|ESWN + P/K of 7s in each suit + any Wind paired
Civil War|Pung N Wind + Pung S Wind + 1861 in one suit + 1865 in another suit
Four Blessings|EEE/E, SSS/S, WWW/W, NNN/N + any Pr
Dragonfly|GRW + P/K in each suit + Pr in any suit
Dragon's Breath|GRW + any Dragon paired + Five Pr any one suit
Three Great Scholars|GGG/G + RRR/R + WWW/W + Pung/Chow + Pr same suit
Green Jade|GGG + Three P/K + Pr BAMBOOS
Red Coral|RRR + Three P/K + Pr CHARACTERS
White Opal|WWW + Three P/K + Pr CIRCLES
Moon at Bottom of Well|Four Chows (three in ascending order) + Pr, All in Circle suit
Three Philosophers|Chow in each suit + MIXED Chow + Pr in any suit
Crazy Chows|Four Mixed Chows + Mixed Pr
Little Robert|Chow in each suit. P/K + Pr in any suit
All Pair Ruby Jade|GG + RR + Five Pr RED & GREEN Bamboos (RED 1, 5, 7, 9)
Apple Blossom|Three Mixed Chows + WWW + GG
Red Waratah|RRR + GG + Pung of Red Bamboos, Pung of Circles, Pung of Characters
Unique Wonder|ESWN + GRW + 1s & 9s of each suit + any tile paired
Sunrise|EEE/E + WW + P/K in each suit; NO terminals
Sunset|WWW/W + RR + P/K each suit; NO terminals
Numbers in Parallel|P/K + Pr Winds OR Dragons + P/K of same number in each suit; NO terminals
Numbers Doubled|Pr Winds OR Dragons + Two P/K of same number in two suits; NO terminals
Robin|Chow in First suit + Two Chows in Second suit + Chow and Pr in Third suit
All Winds and Dragons|Four P/K + Pr of Winds & Dragons
Chinese Odds|Four P/K + Pr of ODD numbers all same suit
Dragonette|ESWN + GRW (one paired) + Three Pr, All one suit; NO terminals
Heads and Tails|Four P/K + Pr of 1s & 9s in any suits
Imperial Jade|GGG/G + Three P/K (or a Chow) + Pr GREEN Bamboos (2, 3, 4, 6, 8)
Lillypilly|GGG + WW + Three P/K CIRCLES
Lily of the Valley|GGG/G + WWW/W + Two P/K + Pr GREEN Bamboos (2, 3, 4, 6, 8)
The Professors|Three Mixed Chows + GRW + Pr of OWN Wind
Red Lily|RRR/R + WWW/W + Two P/K + Pr RED Bamboos (1, 5, 7, 9)
Royal Ruby|RRR/R + Three P/K + Pr RED Bamboos (1, 5, 7, 9), NO Chow
Ruby Jade|RRR/R + GGG/G + Two P/K + Pr RED & GREEN Bamboos
Up You Go|ESWN + 2, 44, 666, 8888 in one suit (Kong concealed)
Down You Go|ESWN + 2222, 444, 66, 8 in one suit (Kong concealed)
Dragon's Run|GRW + Pr Winds + Run 1–9 all one suit
Odds and Evens|ODD numbers in two suits + EVEN numbers in Third suit one tile of each
Blue Mountains|GGG + Three P/K + Pr BLUE Circles (2, 3, 4, 5, 8, 9)
White Elephant|WWW/W + Three P/K + Pr EVEN numbers in CIRCLES
Driven Snow|WWW + Three P/K + Pr ODD CHARACTERS
Dragon's Scales|RRR + Three P/K + Pr EVEN CHARACTERS
""".strip().splitlines():
    _n, _t = _ln.split("|", 1)
    BOOK_DESC[_n] = _t
HANDS = [(h[0], h[1], h[2], h[3], BOOK_DESC.get(h[0], h[4])) for h in HANDS]


def dhtml(desc, note=True):
    """A hand's description as html: Green dragon letters green, Red dragon letters red, and a short note where
    the text says 'any suit' (honours are not a suit)."""
    from html import escape as _esc
    s = _esc(desc)

    def col(m):
        t = m.group(0)
        if t == "GRW":
            return '<span class="dg">G</span><span class="dr">R</span>W'
        if t in ("RED",) or t.startswith("R"):
            return '<span class="dr">' + t + '</span>'
        if t.startswith("BLUE"):
            return '<span class="db">' + t + '</span>'
        return '<span class="dg">' + t + '</span>'
    s = re.sub(r"\bGRW\b|\bBLUE\b|\bGREEN\b|\bRED\b|\bG{1,3}(?:/G{1,3})?\b|\bR{1,3}(?:/R{1,3})?\b", col, s)
    if note and re.search(r"any suit", desc, re.I) and not re.search(r"Honours", desc):
        s += ' <span class="anynote">(any suit = Bamboo, Characters or Circles only; Winds and Dragons are not a suit)</span>'
    return s



# ---------------------------------------------------------------- engine
NOCHOW = False      # goulash with chows switched off: only hands made without chows can be built
JOKERS = 0          # jokers held in the hand (goulash): each one fills any one missing tile


def set_nochow(flag):
    """Chows not allowed (goulash): hands are rebuilt without any chow. Clears what was worked out for normal hands."""
    global NOCHOW
    flag = bool(flag)
    if flag != NOCHOW:
        NOCHOW = flag
        try:
            _FIXED_CACHE.clear()
            del _HELD_CACHE[:]
        except NameError:
            pass


def has_chow(sets):
    """True if any set is made of three or more consecutive tiles of one suit."""
    for tiles, pg in sets:
        if pg or len(tiles) < 3:
            continue
        nums = {a % 9 for a in tiles if a < 27}          # mixed chows too: numbers run on, suits may differ
        for a in nums:
            if a <= 6 and (a + 1) in nums and (a + 2) in nums:
                return True
    return False


def build_targets(gen, held, wind, progress=None, want_sets=False):
    rows, masks, orders, setsl = [], [], [], []
    for count, sets in enumerate(gen(held, wind), 1):
        if NOCHOW and has_chow(sets):
            continue
        v = [0] * 34
        m = [False] * 34
        ordered = []
        for tiles, pg in sets:
            for t in tiles:
                v[t] += 1
                ordered.append(t)
            if pg:
                m[tiles[0]] = True
        rows.append(v)
        masks.append(m)
        orders.append(ordered)
        if want_sets:
            setsl.append([(tuple(tl), bool(pg)) for tl, pg in sets])
        # Give visible feedback while a hand with many variants is generated.
        if progress and count % 5000 == 0:
            progress(count)
    if progress and rows:
        progress(len(rows))
    if not rows:
        if want_sets:
            return np.zeros((0, 34), np.int8), np.zeros((0, 34), bool), [], []
        return np.zeros((0, 34), np.int8), np.zeros((0, 34), bool), []
    T = np.array(rows, np.int8)
    M = np.array(masks, bool)
    good = T.max(axis=1) <= 4
    ordered_good = [orders[i] for i in range(len(orders)) if good[i]]
    if want_sets:
        return T[good], M[good], ordered_good, [setsl[i] for i in range(len(setsl)) if good[i]]
    return T[good], M[good], ordered_good


def simulate(held, sims, draws, seed=None, seen=None):
    """Simulate unseen tiles. A fresh random stream is used for each deal."""
    rng = np.random.default_rng(seed)
    avail = np.clip(4 - held - (seen if seen is not None else 0), 0, 4)
    pool = np.repeat(np.arange(34), avail)
    n = len(pool)
    draws = min(draws, n // 4)
    if draws <= 0:
        return np.repeat(held[None, :], sims, axis=0), np.zeros((sims, 34), np.int16)

    # Each round deals one tile to us and one to each of the three opponents.
    order = np.argsort(rng.random((sims, n)), axis=1)[:, : 4 * draws]
    tiles = pool[order].reshape(sims, draws, 4)
    rows = np.arange(sims)[:, None]
    dc = np.zeros((sims, 34), np.int16)
    xc = np.zeros((sims, 34), np.int16)
    np.add.at(dc, (rows, tiles[:, :, 0]), 1)
    np.add.at(xc, (rows, tiles[:, :, 1:].reshape(sims, -1)), 1)
    return held[None, :] + dc, xc


def fmt(vec):
    out = []
    for i in range(34):
        out += [NAMES[i]] * int(vec[i])
    return " ".join(out) if out else "-"


def fmt_order(order):
    """Format tiles in the exact sequence given by the hand's sets (book order)."""
    return " ".join(NAMES[t] for t in order) if order else "-"


def split_keep_need(held, order):
    """Walk the book-order sequence; each position is Keep if a matching
    held tile is still available, otherwise Need. Returns two lists of codes."""
    remaining = held.copy()
    keep, need = [], []
    for t in order:
        if remaining[t] > 0:
            keep.append(NAMES[t])
            remaining[t] -= 1
        else:
            need.append(NAMES[t])
    return keep, need


PROGRESS_HOOK = None  # live mode points this at the picture window's progress bar
STATS = {"sims": 0, "variants": 0, "tests": 0}  # running totals shown in the progress window
MIN_PROGRESS_SECONDS = 7.0  # keep the statistics screen up at least this long so it can be read
SESSION_HOURS = 8  # a saved session can be continued only if it was last active within this many hours


def set_progress_hook(fn):
    global PROGRESS_HOOK
    PROGRESS_HOOK = fn


def _notify(index, total, hand_name, detail):
    if PROGRESS_HOOK:
        try:
            PROGRESS_HOOK(index, total, hand_name, detail)
        except Exception:
            pass


def _show_progress(index, total, hand_name, detail="preparing"):
    """Draw a compact, updating progress bar in the command window."""
    width = 24
    fraction = min(max(index / max(total, 1), 0.0), 1.0)
    filled = int(width * fraction)
    bar = "#" * filled + "-" * (width - filled)
    message = f"[{bar}] {index:>2}/{total:<2}  {hand_name}: {detail}"
    sys.stdout.write("\r" + message[:110].ljust(110))
    sys.stdout.flush()
    _notify(index, total, hand_name, detail)


def evaluate(held, wind, hd, xd, won=(), k=40, banned=(), seen=None):
    """Rank book hands and show progress while generating their patterns."""
    results = []
    avail = np.clip(4 - held - (seen if seen is not None else 0), 1, 4)
    total = len(HANDS)
    for hand_index, (name, page, expo, gen, desc) in enumerate(HANDS, 1):
        if any(w and w in name.lower() for w in won) or name in banned:
            _show_progress(hand_index, total, name, "skipped (already won)")
            continue

        _show_progress(hand_index, total, name, "generating patterns")
        def update_count(count):
            _show_progress(hand_index, total, name, f"generated {count:,} patterns")

        targets, masks, orders, setsl = build_targets(gen, held, wind, progress=update_count, want_sets=True)
        STATS["variants"] += len(targets)
        if len(targets) == 0:
            continue
        if name not in _TILE_DEPENDENT and (name, wind) not in _FIXED_CACHE:
            _FIXED_CACHE[(name, wind)] = (targets, orders, setsl)

        need_vec = np.maximum(targets - held[None, :], 0)
        score = need_vec.sum(axis=1) + 0.01 * (need_vec / avail[None, :]).sum(axis=1)
        pick = np.argsort(score, kind="stable")[:k]
        Tk, Mk = targets[pick], masks[pick]
        Ok = [orders[i] for i in pick]

        STATS["tests"] += hd.shape[0] * len(Tk)
        _show_progress(hand_index, total, name, f"simulating {len(Tk):,} candidates")
        possible = hd[:, None, :] >= Tk[None, :, :]
        if expo:
            claim = (
                Mk[None, :, :]
                & (Tk[None, :, :] == 3)
                & (hd[:, None, :] >= 2)
                & (xd[:, None, :] >= 1)
            )
            possible |= claim

        if JOKERS:
            short = (np.maximum(Tk[None, :, :] - hd[:, None, :], 0) * (~possible)).sum(axis=2)
            completed = short <= JOKERS
        else:
            completed = possible.all(axis=2)
        success_any = completed.any(axis=1)
        probabilities = completed.mean(axis=0)
        deficits = np.maximum(need_vec[pick].sum(axis=1) - JOKERS, 0)
        best = int(np.lexsort((deficits, -probabilities))[0])
        results.append({
            "name": name, "page": page, "expo": expo, "desc": desc,
            "p": float(success_any.mean()),
            "need": int(deficits[best]), "target": Tk[best].copy(),
            "order": Ok[best],
            "_T": targets, "_O": orders,  # every version of the hand, for live updates
            "_gen": gen, "_S": setsl,
        })

    results.sort(key=lambda r: (-r["p"], r["need"], r["name"]))
    _show_progress(total, total, "Finished", "recommendations ready")
    sys.stdout.write("\n")
    return results


LAST_RANK = {}
LAST_FULL = []


def ensure_target(res):
    """If the hand you chose is not among the hands shown, put it first (marked "Your choice") so any hand can be played."""
    res[:] = [r for r in res if not r.get("_extra")]
    t = LIVE.get("target")
    if t and not LIVE["strict"] and not any(r["name"] == t for r in res):
        for r in LAST_FULL:
            if r["name"] == t:
                e = dict(r)
                e["_extra"] = True
                e.pop("group", None)
                res.insert(0, e)
                break
    return res


def advise(tiles, wind="E", draws=18, sims=3000, top=12, won=(), on_results=None, banned=(), seen=None):
    held = np.zeros(34, np.int16)
    for t in tiles:
        held[IDX[t]] += 1
    if held.max() > 4:
        print("Check the tiles: more than four of one kind.")
        return

    total = int(held.sum()) + JOKERS
    print(f"\nYour tiles ({total}): {fmt(held)}   seat wind: {wind}", flush=True)
    print(f"Calculating recommendations using {sims} simulations...", flush=True)
    print("Progress bar shows the book hand being processed and its current stage.\n", flush=True)
    wind_i = WIND_IDX[wind]
    STATS.update(sims=sims, variants=0, tests=0)
    _notify(0, len(HANDS), "Shuffling the unseen tiles", "simulating")
    hd, xd = simulate(held, sims, draws, seen=seen)
    res = evaluate(held, wind_i, hd, xd, won=[w.strip().lower() for w in won], banned=banned, seen=seen)
    print(f"\nChance = share of {sims} random shuffles where you complete the hand within {draws} draws.\n")
    global LAST_RANK, LAST_FULL
    LAST_RANK = {r["name"]: (n, r["p"]) for n, r in enumerate(res, 1)}
    LAST_FULL = list(res)
    if top >= len(HANDS):
        shown_res = list(res)
    else:
        shown_res = [r for r in res if r["name"] not in PUNG12][:top + 1]
        pung_rows = [r for r in res if r["name"] in PUNG12]
        for r in pung_rows:
            r["group"] = "pung"
        shown_res += pung_rows
    for i, r in enumerate(shown_res, 1):
        order = r.get("order") or []
        keep_codes, need_codes = split_keep_need(held, order)
        note = "  (pungs may be picked up)" if r["expo"] else ""
        print(f"{i}. {r['name']} (p.{r['page']}){note}   chance {r['p'] * 100:.1f}%   tiles still needed: {r['need']}")
        if r.get("desc"):
            print(f"     {r['desc']}")
        print(f"     finished: {fmt_order(order)}")
        print(f"     keep:     {' '.join(keep_codes) if keep_codes else '-'}")
        print(f"     need:     {' '.join(need_codes) if need_codes else '-'}")
    if total >= 14 and res:
        extra = np.maximum(held - res[0]["target"], 0)
        if extra.sum():
            print(f"\nSuggested discard for {res[0]['name']}: {fmt(extra)}")
    print()
    if on_results:
        on_results(held, shown_res, wind, total)


# ---------------------------------------------------------------- tile pictures
TILES_DIR = Path(__file__).resolve().with_name("tiles")
ADVICE_HTML = Path(__file__).resolve().with_name("advice.html")
ASSET_PATH = "/assets/tile/pre-rendered/classic/american/modern/"


def asset_name(code):
    """File name the game uses for a tile picture (without .png)."""
    if code[0].isdigit():
        return {"B": "bamboo", "C": "character", "O": "circle"}[code[1]] + "-" + code[0]
    return {"E": "wind-east", "S": "wind-south", "W": "wind-west", "N": "wind-north",
            "RD": "dragon-red", "GD": "dragon-green", "WD": "dragon-white"}[code]


def codes_of(vec):
    out = []
    for i in range(34):
        out += [NAMES[i]] * int(vec[i])
    return out


def codes_of_order(order):
    """Tile codes in the exact sequence given by the hand's sets (book order)."""
    return [NAMES[t] for t in order] if order else []


ADVICE_CSS = """
body{background:#1e2b22;color:#eee;font-family:Segoe UI,Arial,sans-serif;margin:14px}
h1{font-size:18px;margin:4px 0 10px;font-weight:600}
.hand{background:#2b3d31;border-radius:10px;padding:10px 14px;margin:0 0 12px}
.head{font-size:17px;margin-bottom:4px}.head b{color:#ffd54a}.head small{color:#aab;font-size:13px}
.desc{font-size:13px;color:#c5d0c8;margin:0 0 6px;font-style:italic}
.dg{color:#3fc46f;font-style:normal;font-weight:700}.dr{color:#ff6a5c;font-style:normal;font-weight:700}.db{color:#6aa8ff;font-style:normal;font-weight:700}.anynote{font-size:11px;color:#9fb3a5;font-style:italic;font-weight:400}
.row{display:flex;align-items:center;gap:6px;margin:5px 0;flex-wrap:wrap}
.lab{width:78px;font-size:13px;color:#aab;flex:none}
.t{display:inline-block;height:var(--h);width:calc(var(--h)*.76)}
.cap{font-size:13px;color:#aab;margin:0 0 4px 2px}
.hand .line{display:flex;flex-wrap:nowrap;gap:6px;align-items:flex-end}
.hand .line .t{flex:0 1 calc(var(--h)*.76);min-width:0;width:auto;height:auto;aspect-ratio:.76/1}
.fin{margin:5px 0}
.finrow{display:flex;flex-wrap:wrap;justify-content:center;gap:8px}
.t img{height:100%;width:100%;object-fit:contain;display:block}
.t b{display:none}
.t.x b{display:flex;align-items:center;justify-content:center;height:100%;background:#f4efe0;
 border:2px solid #444;border-radius:6px;font-size:calc(var(--h)*.3);box-sizing:border-box}
.sB b{color:#1a7f37}.sC b{color:#c62828}.sO b{color:#1565c0}.sH b{color:#222}
.need .t{outline:2px solid #ff3b3b;outline-offset:1px;border-radius:6px}
.t.miss{opacity:.78}
.fgrp{display:flex;flex-direction:column;align-items:center;border:2px solid #5f8a6e;border-radius:10px;padding:1px 7px 5px;background:#1d2a21}
.fgl{font-size:10px;letter-spacing:.07em;text-transform:uppercase;color:#9fd3a8;line-height:1.5}
.fgt{display:flex;gap:3px}
.tw{display:inline-flex;flex-direction:column;align-items:center}
.tw i{display:block;width:88%;height:4px;border-radius:2px;margin-top:3px}
.tw i.have{background:#39ff6a}.tw i.miss{background:#ff3b3b}
.unused .t{opacity:.4}
.discard{background:#4a2b2b}
.dropx .t{outline:3px dashed #ff9800;outline-offset:2px;border-radius:6px}
h2.grp{font-size:26px;color:#fff;background:#3d4f63;border-left:10px solid #ffd54a;border-radius:10px;
 margin:34px 0 14px;padding:14px 20px;font-weight:700}
h2.grp small{display:block;color:#d6e0ea;font-size:15px;font-weight:400;margin-top:4px}
.hand.best{box-shadow:0 0 0 2px #ffd54a}
#best .t,#fish .t{display:inline-block;height:var(--h);width:calc(var(--h)*.76)}
#fish .t img,#best .t img{height:100%;width:100%;object-fit:contain;display:block}
#fish .t b,#best .t b{display:none}
#fish .t.x b,#best .t.x b{display:flex;align-items:center;justify-content:center;height:100%;background:#f4efe0;border:2px solid #444;border-radius:6px;font-size:calc(var(--h)*.3);box-sizing:border-box;color:#222}
.besttag{margin-left:12px;background:#ffd54a;color:#222;border-radius:6px;padding:1px 9px;font-size:13px;font-weight:700}
.note2{background:#2b3d31;border-radius:8px;padding:6px 12px;margin:0 0 10px;font-size:13px;color:#c5d0c8;text-align:center}
.note2 .credit{display:block;font-size:12px;color:#9fd3a8;letter-spacing:.04em}
#victory .vwarn{color:#ff9a9a;font-size:13px;font-weight:600;margin-top:8px;animation:warnflash 1.1s ease-in-out infinite}
@keyframes warnflash{50%{opacity:.3}}
.pickbox{text-align:center}
.hand .head,.hand .desc,.hand .cap,.hand h2{text-align:center}
.hand .row{justify-content:center}
.desc2{font-size:13px;color:#c5d0c8;font-style:italic;margin-left:10px;font-weight:400}
.flow{display:flex;flex-wrap:wrap;justify-content:center;align-items:flex-start;gap:2px 28px}.flow .row,.flow .fin{margin:3px 0;flex:0 0 auto;max-width:100%}
.hand .row .lab{width:100%;text-align:center;font-size:12px;margin-top:6px}
.hand .line{justify-content:center}
.head .besttag{margin-left:8px}

/* ── Mah Jong victory state ─────────────────────────────────────── */
.hand.mahjong{box-shadow:0 0 0 3px #00e676,0 0 32px #00e676aa,0 0 60px #00e67655;
 animation:mjglow 1.2s ease-in-out infinite;position:relative;z-index:1}
@keyframes mjglow{
 0%,100%{box-shadow:0 0 0 3px #00e676,0 0 32px #00e676aa,0 0 60px #00e67655}
 50%{box-shadow:0 0 0 4px #69f0ae,0 0 52px #00e676ee,0 0 90px #00e67688}}
.hand.mahjong .head b{color:#69f0ae}
.hand.mahjong .head small{color:#a8d4b0}
.dimmed .hand{opacity:.22;transition:opacity .5s}
.dimmed .hand.mahjong{opacity:1}
.dimmed h2.grp{opacity:.22;transition:opacity .5s}
.besttag.mjtag{background:#00e676;color:#0a2a12;font-weight:800;
 animation:vflash 1.2s ease-in-out infinite}

#victory{position:fixed;left:0;right:0;bottom:0;z-index:97;display:flex;
 justify-content:center;pointer-events:none;padding:0 12px 12px;box-sizing:border-box;
 transform:translateY(110%);transition:transform .55s cubic-bezier(.2,.9,.3,1)}
#victory.show{transform:translateY(0);animation:vslide .55s cubic-bezier(.2,.9,.3,1)}
@keyframes vslide{from{transform:translateY(110%)}to{transform:translateY(0)}}
#victory .vbox{pointer-events:auto;max-width:820px;width:100%;
 background:linear-gradient(135deg,#0e3b1e,#1e6b2e);border:3px solid #00e676;
 border-radius:16px 16px 8px 8px;padding:14px 22px 16px;
 box-shadow:0 -8px 40px #00e67666,0 4px 24px #000a;text-align:center;
 font-family:Segoe UI,Arial,sans-serif;color:#fff}
#victory .vtit{font-size:clamp(22px,3.2vw,32px);font-weight:800;letter-spacing:.14em;
 color:#69f0ae;text-shadow:0 0 16px #00e676,0 0 32px #00e67699;
 animation:vflash 1.1s ease-in-out infinite}
@keyframes vflash{50%{opacity:.6}}
#victory .vhand{font-size:clamp(15px,1.6vw,18px);margin-top:2px}
#victory .vhand b{color:#ffd54a}
#victory .vsub{font-size:12px;color:#a8d4b0;margin-top:2px;font-style:italic}
#victory .vtiles{margin-top:8px;display:flex;justify-content:center;gap:4px;flex-wrap:wrap}
#victory .vbox{position:relative}
#victory .vx{position:absolute;top:6px;right:10px;background:none;border:none;color:#a8d4b0;font-size:18px;cursor:pointer;padding:2px 6px}
#victory .vx:hover{color:#fff}
#victory .vrec{margin-top:8px;font-size:11px;color:#a8d4b0;min-height:14px}
#victory .vrec a{color:#cfe8d4;text-decoration:underline;cursor:pointer}
"""

# Content of the "How-to guide" button: opened in its own small window.
TRAIN_CORE = """<h1>Learning the hands</h1>
<p class="lead">How to use the trainer to learn British Mah Jong, not just to get advice while you play.</p>

<h2>What the training side is for</h2>
<p>The aim is to get to the point where you glance at your tiles and already know which hands are worth chasing. There are 60
hands in <i>The Mah Jong Player's Companion</i>. The Practice tools help you recognise them, remember their shapes and
choose between them quickly. (For what the buttons and boxes on the main screen do, see the <b>Using the app</b> tab.)</p>

<h2>A suggested way to learn</h2>
<ol>
<li><b>Switch Training mode on</b> (Practice menu). At each deal you see only your tiles and pick the hand you would aim for.
Then the advice appears, with a line saying how your pick ranked for each hand.</li>
<li><b>Open Hand study</b> between games. Start with the <b>Easiest hands first</b> list and learn a few at a time. They are the hands
that come up most often.</li>
<li><b>Test yourself with the Matching game</b>: match hand names to their finished tiles.</li>
<li><b>Then try Complete the hand</b>. Begin on <b>Easy</b> with 2 gaps. Move up to more gaps, then <b>Hard</b>, where you work out which hand it is.</li>
<li><b>Take the Quiz</b> now and then. Hands you miss come back more often.</li>
<li><b>Check Progress and review</b>. When your picks often land in the top few, switch on <b>Hide the hints</b> for a stricter test.</li>
</ol>

<h2>The practice tools</h2>
<div class="card"><h3>Training mode and Hide the hints</h3>
<p>Both are switches in the Practice menu. With <b>Training mode</b> off, the advice appears straight away. With it on, you pick your hand first and then
see the advice. <b>Hide the hints</b> (only available with Training mode on) keeps the extra hints out of sight, and <b>Show hints for this game</b>
reveals them for the current game only.</p></div>
<div class="card"><h3>Practice drill</h3>
<p>A timed random deal (sometimes one from your past games). Pick the hand you would aim for, then see the real ranking.</p></div>
<div class="card"><h3>Hand study</h3>
<p>Every hand in the book drawn as finished sets, grouped by shape (runs, pairs, chows, pungs, winds and dragons). At the top is the
<b>Easiest hands first</b> list, worked out from 30 random deals. It is already built in, so the page opens instantly.
<b>Recalculate</b> works out your own list in the background (1 to 2 minutes) while you carry on, and remembers it.
The <b>Pungs</b> button in the menu bar jumps to the pung and kong hands. The Matching game and Complete the hand are started from this page.</p></div>
<div class="card"><h3>Matching game</h3>
<p>Four hand names and four rows of finished tiles. Click a name, then the row of tiles that makes that hand. It is timed, and favours easy
hands and ones you have missed. <b>Score:</b> +1 for a right match, -1 for a wrong one, carried over from game to game. The aim is to stay at zero or above.</p></div>
<div class="card"><h3>Complete the hand</h3>
<p>A finished hand with some tiles missing. Click the right tiles from the row below to fill the gaps. Choose 2, 3, 4 or 6 gaps, and
<b>Easy</b> (the hand is named) or <b>Hard</b> (you work out which hand it is). The wrong choices are near misses, so you have to
know the hand. Any tile that really completes the hand counts as right. <b>Score:</b> +1 right, +1 more if quick, -1 wrong, shared with the
Matching game, plus a streak counter.</p></div>
<div class="card"><h3>Quiz</h3><p>Short questions on the hands. Ones you get wrong come back more often.</p></div>
<div class="card"><h3>Progress and review</h3>
<p>Your picks, drills, quiz and game scores, and a log of each game (best hand, whether you won, how often your discards matched
the advice). <b>Reset win rate and game history</b> is at the bottom.</p></div>

<h2>Reading the feedback</h2>
<ul>
<li><b>Green and red bars</b> under finished tiles: green means you hold that tile, red (and slightly faded) means you still need it.</li>
<li><b>Chance</b> is how often a hand could be completed in the trainer's random test games. Close percentages are effectively a tie, so
treat the top few as good options rather than one right answer.</li>
<li><b>Best now</b> in your box is the hand closest to complete, not necessarily the one with the highest chance.</li>
<li>Only hands from the Companion book are counted. </li>
</ul>

<h2>Good to know</h2>
<ul>
<li>Nothing in Practice affects your game. Use <b>&larr; Back to the game</b> at any time.</li>
<li>Your scores and win rate are saved automatically, so they are still there next time.</li>
</ul>"""

HOWTO_HTML = """<!doctype html><meta charset="utf-8"><title>Mah Jong Trainer - Game help</title><style>
body{background:#1e2b22;color:#e6eee8;font-family:Segoe UI,Arial,sans-serif;margin:0}
.wrap{max-width:780px;margin:0 auto;padding:24px 30px 40px}
h1{font-size:26px;margin:0 0 6px}
.lead{color:#b9c9bd;margin:0 0 8px;font-size:16px}
h2{font-size:18px;color:#ffd54a;margin:28px 0 8px;border-bottom:1px solid #3a5443;padding-bottom:4px}
p,li{font-size:15px;line-height:1.6}
li{margin:5px 0}
b{color:#fff}
kbd{background:#2b3d31;border:1px solid #4d6a57;border-radius:5px;padding:1px 7px;font-size:13px}
.note{background:#2b3d31;border-radius:10px;padding:12px 16px;margin-top:24px;color:#c5d0c8}
#gbar{position:sticky;top:0;z-index:10;background:#16221a;border-bottom:2px solid #3a5443;padding:8px 14px 6px}
#gbar .grow{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.gtabs button{background:#2b3d31;color:#eee;border:1px solid #4d6a57;border-radius:8px 8px 0 0;padding:7px 14px;font-size:14px;cursor:pointer}
.gtabs button.on{background:#ffd54a;color:#222;border-color:#ffd54a;font-weight:600}
#gsearch{background:#243629;color:#fff;border:1px solid #4d6a57;border-radius:8px;padding:6px 10px;font-size:14px;margin-left:12px;min-width:200px}
.gclose{margin-left:auto;background:#2e6b3a;color:#fff;border:1px solid #6fcf7f;border-radius:8px;padding:7px 14px;font-size:14px;cursor:pointer}
#gchips{display:flex;flex-wrap:wrap;gap:4px;margin-top:7px}
#gchips a{background:#243629;border:1px solid #3a5443;border-radius:12px;padding:2px 10px;font-size:12px;color:#c5d6c9;cursor:pointer}
#gchips a:hover{background:#3b5a46;color:#fff}
#gtop{display:none;position:fixed;left:0;right:0;bottom:0;z-index:10;width:100%;background:#315b83;color:#fff;border:0;border-top:2px solid #75a9df;padding:9px;font-size:14px;cursor:pointer}
#gtop:hover{background:#3d75a6}
.card{background:#243629;border-radius:12px;padding:8px 16px;margin:10px 0}
.card h3{margin:2px 0 2px;font-size:16px;color:#ffd54a}.card p{margin:4px 0}
.wrap{padding-bottom:70px}
</style><div id="gbar"><div class="grow"><span class="gtabs"><button id="tabuse" onclick="showTab('use')">Using the game</button><button id="tablearn" onclick="showTab('learn')">Learning the hands</button></span><input id="gsearch" placeholder="Search the help..." oninput="gFind(this.value)" autocomplete="off"><button class="gclose" onclick="closeGuide()">Close and return to the game</button></div><div id="gchips"></div></div>
<div class="wrap"><div id="pg-use" class="pg">
<h1>Game help</h1>
<p class="lead">How to use Mah Jong Trainer: the buttons, the screen and the little things that are easy to miss. Looking for help with <i>learning</i> the hands? Open the <b>Learning the hands</b> tab above, or the <b>Learn Mah Jong</b> button in the game's menu.</p>

<h2>Quick start</h2>
<ol>
<li><b>Open the game</b> from the desktop shortcut (or Start menu) called <b>Mah Jong</b>.</li>
<li><b>Log in.</b> On the welcome screen press <b>Log in</b>, then your name (or <b>Add new player</b> the first time). Each name keeps its own records, lesson progress and colour theme.</li>
<li><b>Choose how to start.</b> <b>New to Mah Jong?</b> opens the lessons. <b>I know how to play</b> goes straight to the game.</li>
<li><b>Ready to play?</b> Pick how strong the computers are (Beginner, Average or Hard) and how fast they play, then press <b>Single player</b> (you against three computers) or <b>Multiplayer</b> (play online with friends). Single player deals at once.</li>
<li>The first suggestions can take 10 to 15 seconds on a slow computer. You can start playing while they fill in.</li>
</ol>

<h2>Playing your turn</h2>
<div class="note"><b>Two mouse actions to remember.</b><br><b>RIGHT-click a tile = throw it away (discard).</b><br><b>LEFT-click and HOLD a tile (about half a second) = move it into Locked sets.</b><br>A quick left click on its own does nothing, so you cannot throw a tile by accident.</div>
<ul>
<li><b>Your turn</b> is announced by your avatar flashing and a bright line running round the border of your name box (top left), which also flashes every few seconds. It happens only when everyone is waiting for you.</li>
<li><b>Discard: right-click a tile.</b> It is thrown at once, so check before you click. A plain left click never throws a tile, so you cannot discard by accident.</li>
<li><b>Lock a tile: left click and hold</b> for about half a second (it lifts and glows). It moves into the <b>Locked sets</b> box. Left click and hold it again to take it back out. Locked tiles are still in your hand: right-click one there to throw it.</li>
<li><b>Arrange your tiles:</b> drag a tile anywhere in your hand or into Locked sets. Dragging turns <b>Sort tiles auto</b> off so the tile stays where you put it.</li>
<li><b>Your new tile</b> appears at the right-hand end of your hand with a small gap.</li>
<li><b>Claiming a discard.</b> When someone throws a tile you can use, buttons appear: <b>Pung</b> (you hold two), <b>Kong</b> (you hold three), <b>Mah Jong</b> if it completes your hand, or <b>Pass</b> (<kbd>Esc</kbd>). The game's house rule: you can pick up a discard only to go out or to make a pung or kong, never a chow. <b>No thanks</b> declines a kong you could declare from your own tiles.</li>
<li><b>Going out.</b> With the hints on, the game declares Mah Jong for you the moment your hand is complete. With hints off you press the green <b>MAH JONG!</b> button yourself. If you press it on a hand that is not finished you are told, and nothing is lost.</li>
<li><b>Drawn game.</b> If the wall runs out and nobody wins, you are offered a <b>goulash</b> (see below) or a normal new deal.</li>
</ul>

<h2>The screen at a glance</h2>
<ul>
<li><b>Top left, your box.</b> <b>Your hand</b> (or <b>Best now</b>) names the hand you are going for and how many tiles away it is. <b>Next tiles needed</b> shows the tiles that would help; a needed tile glows briefly when a draw or discard changes the list. When one tile completes the hand it turns into a flashing red <b>FISHING</b> box, and a finished hand says <b>MAH JONG</b>.</li>
<li><b>The three computer players</b> each show a face, a name, their wind (the dealer is marked) and the tile they threw last.</li>
<li><b>Wall</b> (square box, left) is drawn as a ring of stacked tiles, 18 along each side, that shrinks as tiles are drawn. The number in the middle is the exact count (orange at 10, flashing red at 5).</li>
<li><b>Your hand</b> (middle, top row) holds your tiles, with the small dots above each showing how many of that tile are still in play. <b>Locked</b> (middle, row below) holds complete chows, pungs and kongs. The names run down the left side of each box. Both boxes resize by themselves to fit the window.</li>
<li><b>Sort tiles auto</b> and <b>Locked sets auto</b> are two small switches under the green block (right), on or off with hints on or off. The first keeps your tiles in order; the second locks finished sets for you.</li>
<li><b>The green MAH JONG! block</b> (right) is one big button. Its small prompt reminds you: right-click a tile to discard, left-click and hold to lock. During Autoplay the prompt says so instead.</li>
<li><b>The meter</b> (its own box at the far left, with hints on) shows when the game is busy. At the start of a hand it reads <b>FINDING HANDS</b> while it works out your recommended hands: the bars light red, then orange, then yellow, and the top bar stays dark until the hands are on screen. Then the yellow clears and the green bar flashes: the game is ready. After that it reads <b>CHECKING LOCKS</b> and runs again after each draw, with one green blink when finished. You may start playing at any time while it runs, but locked sets and the orange outlines are only trustworthy once it has finished. If it waits a long time, a single red light sweeps back and forth along the meter (like Knight Rider) and the label changes to <b>THINKING</b>, so you can see it is still working. When it has finished, the green light flashes three times and the label reads <b>DONE</b>; then the meter starts again from red as CHECKING LOCKS. When a game ends, the Best now box and the fishing box are cleared at once, and the next deal shows "Working out the best hands..." until the new hands arrive. On a slower computer it simply takes longer.</li>
<li><b>Redeal</b> (bottom of the right-hand button column, with an "Are you sure?" step) throws this hand in and deals fresh tiles to everyone. To pick another hand, use the <b>Book</b> tab on the right edge.</li>
<li>Once you choose a hand (<b>Play this hand</b> or <b>Swap to this hand</b>) the page scrolls straight to that hand, directly under the Jump bar, and stays there until you scroll yourself (mouse wheel, scroll bar or the up and down buttons). With hints on you can also click the hand name in your top-left box to jump back to it. With hints off there is no extra picture: the hand's own card in the list is your reference, marked <b>My hand</b>.</li>
</ul>

<h2>The buttons on the right</h2>
<p>A column of small buttons stays beside the table, the same height as the green box. From the top:</p>
<ul>
<li><b>Learn</b> opens the Learn Mah Jong hub. <b>Back to the game</b> brings you straight back.</li>
<li><b>Discards</b> shows every discard. <b>Hover</b> over it to peek (a panel drops down under the table). <b>Click</b> to keep it open, <b>click again</b> to close it. Holding the <kbd>Space</kbd> bar does the same thing for as long as you hold it.</li>
<li><b>Colour</b> changes the colour theme. Click for the next one; <b>press and hold</b> for a list. The tiles never change colour. Each theme also gives the mat under the wall and your tiles its own quiet pattern.</li>
<li><b>Hints</b> turns the hints on or off (the same switch as in the menu).</li>
<li><b>&#9974;</b> full screen on or off. <b>&#9660;</b> jumps down to the Pung hands. <b>&#9650;</b> goes back to the table.</li>
<li><b>&#9776;</b> opens the menu (or press <kbd>M</kbd>).</li>
<li><b>Redeal</b> throws this hand in and deals fresh tiles to everyone. It asks "Are you sure?" first. To pick a different hand, use the <b>Book</b> tab.</li>
<li><b>Autoplay</b> lets the computer play your seat so you can watch and learn. With hints on it waits until the recommended hands are shown, chooses the best one and plays it. If a tile that hand needs has all gone, it switches to a hand that can still be finished, and it waits for each check of the locks to finish before it draws or throws. Then starts the next game by itself, with no goulash, until you press it again. Its games are not added to your record. It is for single-player games only.</li>
</ul>
<p>Two tabs sit on the screen edges. <b>My Record</b> (left) opens when you hover over it: your win rate, the hand number and your session wins. <b>Book</b> (right) also opens on hover; see <i>Choosing and playing a hand</i>. Each closes when the mouse leaves it.</p>

<h2>Hints</h2>
<ul>
<li>The <b>Hints</b> switch (button column or menu) turns every hint on or off together. It is on by default.</li>
<li><b>With hints on:</b> the hands are ranked best first with the chance of completing each; the dashed orange outline marks tiles you do not need; small boxes above tiles count copies still unseen (a red box means none left); a green line under a tile means you hold it for that hand; <b>Auto lock</b> and <b>Sort tiles auto</b> follow the hand you are going for; Mah Jong is declared for you.</li>
<li><b>With hints off:</b> it plays like a real table. You get a plain book-order list of every hand with pictures only: no ranking, no chances, no suggestions, no discard advice. Pick a hand yourself with <b>Play this hand</b>. You press MAH JONG! yourself. Hints-off wins are counted separately in your record.</li>
<li><b>Auto lock</b> (the <b>Locked sets auto</b> switch under the green block) moves finished sets of your chosen hand into Locked sets. Auto-locked sets get a thin outline so you can see which tiles belong together. It never locks a set you moved out yourself. With hints off it locks only sets you already hold complete.</li>

<li><b>Sort tiles auto</b> keeps your tiles in order. When you have chosen a hand (and hints are on) the tiles follow that hand's order, with spare tiles at the right.</li>
</ul>

<h2>Choosing and playing a hand</h2>
<ul>
<li>Below the table is the list of hands. With hints on each card shows <b>Finished hand</b> (a green line under a tile means you hold it, red means you need it), <b>Keep</b>, <b>Need</b> (red outline) and <b>Discard</b> (orange dashed). With hints off each card is just a picture of the finished hand.</li>
<li><b>Play this hand</b> tells the game which hand you are going for. It then follows your choice: the top-left boxes, the discard outlines, Auto lock and the sort order.</li>
<li>The <b>Jump to</b> buttons (Runs, Chows, Pairs, Winds and so on) take you straight to a family of hands.</li>
<li><b>Book</b> (right-edge tab) shows each family with a small picture, what to look for, and the five-second routine for picking a family: count winds and dragons, count pairs, find your busiest suit, count runs of three. Click a family to jump to its hands.</li>
<li>For a printable one-page version, open <b>Learn Mah Jong &rarr; Family card (print)</b>.</li>
</ul>

<h2>Goulash</h2>
<p>(During Autoplay there is never a goulash: the next game starts by itself.) If the wall runs out with no winner, the result card offers <b>Play a goulash</b> or <b>Deal as normal</b>. In a goulash everyone swaps three tiles three times: first with the player opposite, then with the player on the right, then the player on the left. In a single-player game the computers do their swaps for you and the screen shows who is swapping with whom; press <b>Next swap</b> to move on. Online, each player picks their own three tiles. No chows are allowed in a goulash except special hands. You can turn the offer off in the menu under <b>Goulash after a drawn hand</b>.</p>

<h2>The Ready to play screen</h2>
<p>After you log in and choose <b>I know how to play</b> you see two boxes. <b>Classic Mah Jong (4 players)</b> has <b>Play against computers</b> and <b>Play online with friends</b>. <b>Siamese Mah Jong (2 players, two hands each)</b> has <b>Play against the computer</b>, <b>Play online with a friend</b> and <b>Learn to play</b>. Opponent strength and speed of play are underneath.</p>
<h2>New to the game: tours and the Learn hub</h2>
<p>The first time a new player logs in, the game offers two short <b>Show me</b> tours: one for Classic and one for Siamese. Each is offered until you finish it or tap <b>Don't show again</b>. <b>New to Mah Jong?</b> (or <b>Learn to play</b> on the Ready screen) opens the Learn hub, with Classic first and Siamese second. Each tour starts with a quick overview of the game (the book of hands, the tiles, the deal, picking a hand and trying to match it) and then walks round the screen with Back, Pause, Next and Exit. Press the <kbd>Space bar</kbd> on a laptop at any time to see the discards.</p>

<h2>Playing online with friends</h2>
<p>Choose <b>Play online with friends</b>. The host picks <b>Open</b> (the table appears in the lobby and any friend taps <b>Take Seat</b>, no code) or <b>Private</b> (the lobby lists the table but you need the 4-letter code; keep the code box open while you type, it no longer clears). The host's code stays the same for 15 minutes, so if a phone goes to sleep the same code still works. In the lobby you can also tap <b>View</b> on any table to <b>watch</b> it (open tables directly, private tables with the code). The watching screen has a red <b>Stop watching</b> button at the top and another at the bottom right; <kbd>Esc</kbd> closes it too.</p>
<p>The host can turn on <b>Demo mode</b> (in the chat button area for Classic, in the menu under Leave game for Siamese): the computer plays every seat and everybody just watches. The host can turn it off at any moment; guests can still use the menu and chat.</p>
<p><b>Using Brave?</b> Brave's Shields can block online play. Tap the orange lion icon at the right end of the address bar and switch the big toggle off for this site (it only affects this game), then reload the page. The game shows this note by itself when it cannot reach the room server.</p>
<h2>Two-player Siamese</h2>
<p>Choose <b>Play against the computer</b> in the Siamese box (<b>Learn to play</b> shows the lessons and the tour first). Each of you plays <b>two hands at once</b>. There is no scoring. You get 27 tiles in two hands (A and B, two lines of seven each) and the dealer gets a 28th. Tap tiles to select them: pick the same number in hand A and hand B, then press the vertical <b>SWAP</b> button at the right to trade them; one selected tile can also be thrown, moved to the other hand or kept. You can also drag a tile onto the small table at the top left to throw it. The <b>padlock</b> at the left of a line locks it once you have formed it. You may pick up a discard for a pung or kong (no chows) and choose which hand it joins; it then sits in that hand's lines with a red outline. A hand can be declared Mah Jong when its 14 tiles are complete. The first to finish both hands wins; if the wall runs out, more finished hands wins, then the closer unfinished hand, otherwise it is a draw.</p>
<p>The coach at the bottom has a card for each hand. Each shows the hand's tiles, <b>Top 10</b> (the ten closest hands) or <b>All hands</b>, family buttons to jump about, and <b>Play</b> to choose it. On a phone the <b>A</b> and <b>B</b> buttons switch between the two cards. Swipe a card sideways to step through hands. The small <b>magnifier</b> next to A and B: press and hold it and slide over small tiles to see them bigger. Small badges show which tiles a hand still wants, and <b>Suggest swap</b> proposes a swap between your hands. <b>Autoplay</b> lets the computer play your side slowly so you can watch and learn; <b>FISHING</b> on the computer's box means it is one tile away. The arrows at the right flip between your tiles and the discards.</p>
<p><b>Siamese with a friend:</b> choose <b>Play online with a friend</b> in the Siamese box. One of you hosts and the other joins from the lobby (Open table) or with the code; the host then presses <b>Start Siamese</b> (it flashes when everyone is connected). If your friend drops out, a computer takes over their two hands; when they come back (<b>Lobby</b> button, then <b>Back to the game</b>) they get their hands back. The top bar has <b>Menu</b> (rules, settings, Learn hub, invite, full screen, leave game, Demo mode for the host), <b>Lobby</b>, full screen and <b>Chat</b>.</p>

<h2>Friends and chat</h2>
<p>Add a friend by tapping another player's name in the table chat (or the friend-request box at the start of a game): they see an Accept box, and if you both tap within a few seconds you become friends at once. You can also send your friend link from the <b>Friends</b> screen.</p>
<p>Every chat box has a small <b>&#128101; number</b> icon at the top right showing how many of your friends are online (green when there is at least one). Tap it and the box shows your friends instead of the table chat: online ones first, tap a name to chat privately (offline friends receive it when they next open the game). Tap the icon again to return to the table chat. When a friend comes online the Chat (or Friends) button flashes once and the number goes up. In single-player games the same &#128101; button opens the friends list in the same place (bottom of the screen in Classic, top left beside Menu in Siamese), and a Classic player can chat with a friend who is playing Siamese. Next to Send in every chat there is a <b>&#128522;</b> emoji button: it opens one scrolling line of emoji (quick messages like <i>You won!</i> or <i>Is that so?</i> send with one tap; faces are added to your message), which drifts along by itself until you touch it. A message that starts with an emoji shows the emoji big with the words underneath. A new friend message pops up in a black and yellow box that flashes (and buzzes an Android phone) until you tap OK or the box; Do Not Disturb silences it, and your phone checks for friends' messages every few seconds. A small floating chip also shows friends online on every screen: tap it to open the Friends screen, drag it where you like. Its bell is <b>Do Not Disturb</b>: friends see you as offline and nothing flashes.</p>

<h2>Colour themes</h2>
<p>There are eight: Plum (the default), Classic green, Dark, Sunset, Midnight blue, Casino red, Slate and Ocean. Each player's choice is saved with their name. New players start on Plum.</p>

<h2>The menu</h2>
<p>Open it with the <b>&#9776;</b> button or <kbd>M</kbd>; close it with &#10005;, <kbd>Esc</kbd> or by clicking elsewhere.</p>
<ul>
<li><b>Quit</b> and <b>Restart</b> (top). Each asks first, so a stray click cannot end your game.</li>
<li><b>Learn Mah Jong</b> opens the lessons, practice, quizzes and the book of hands. <b>Game help</b> opens this page.</li>
<li><b>Book</b> (menu, and the Book button at the bottom of the phone screen) opens the book of hands by family. Each hand has an <b>i</b> button that shows how the hand is made up, and <b>Play this hand</b> makes it your hand, even if it is not the best one. <b>About</b> shows the version and who made the game.</li>
<li><b>Fishing:</b> a player who is one tile from winning shows a black box with red text beside their name (for example S-Fishing, or E D-Fishing for the dealer). Your own box above the hands shows when you are fishing.</li>
<li><b>Messages:</b> on the phone a small envelope appears above the sender's avatar; tap the avatar to read and reply.</li>
<li><b>Player settings:</b> how strong the computers are (a new level applies from the next hand), speed of play (Turbo to Slow), draw animation, <b>Undo discard</b> (off by default; when on there is a short pause after each throw so you can take it back, single player only), and goulash. <b>Light mode</b> (a switch higher up in the menu) is for a slow computer: it makes the screen plainer (no mat pattern, no animations), makes suggestions quicker (a little less precise) and the meter moves less. It is always off when the game starts, and the game suggests it if the computer looks slow.</li>
<li><b>Chows in a goulash:</b> some groups do not allow chows in a goulash. In the menu under Player settings, <b>Chows in a goulash</b> can be set to Allowed or Not allowed. When it is Not allowed, nobody (you or the computer players) can win a goulash with a chow, so every hand made with chows or runs is left out of the advice and the Mah Jong check for that hand, and only hands made of pungs, kongs and pairs remain. Normal games are never affected.</li> <li><b>Jokers in a goulash:</b> in a goulash (single player only, not online) the 8 Flowers and 2 White tiles are added to the wall as <b>10 Jokers</b>, shown as a pink flower tile marked JOKER. A Joker can stand in for any tile. You can use Jokers in pungs, kongs, pairs and in the special hands, and a hand may even be all Jokers. A Joker can be thrown away, and another player may claim it, but only to complete Mah Jong. If a set on the table holds a Joker and you (or a computer player) get the real tile it stands for, the Joker is swapped out automatically ("Joker swapped!") and goes into that player's hand, where it can be used at once. The advice and the Mah Jong check count your Jokers as wildcards. Normal games have no Jokers.</li> <li><b>What "any suit" means:</b> a suit is only Bamboo, Characters or Circles. Winds and Dragons (the Honours) are <b>not</b> a suit. So when a hand says "Pr in any suit" or "Chow in any suit", it means a pair or chow of Bamboo, Characters or Circles, never a Wind or Dragon. If a hand needs Honours, its description says so (for example Seven Twins, which says it may include Honours).</li> <li><b>Hand descriptions</b> are the book's own one-line descriptions from the Full Synopsis of Special Hands (pages 56 to 60), word for word, shown under every hand in the game and in the book of hands. Green Dragon letters (G) show in green and Red Dragon letters (R) in red.</li> <li><b>Error log</b> (bottom of the menu) shows what the game has been doing: about every 10 seconds it notes how busy the computer is, and it records every error. <b>Export</b> saves a copy (it asks where, starting on the Desktop) that you can send to Chris, which is the best way to explain a crash or freeze. The last three sessions are kept.</li> <li><b>Game:</b> <b>Redeal</b>, <b>Save a problem report</b> (a small text file you can email if something goes wrong), <b>Discards</b>, <b>Updates</b> (shows which version you have), and <b>Reset names</b>.</li>
<li><b>Training &amp; hints:</b> the Hints switch, Training mode (you pick your hand first, then the advice appears) and Hide the hints.</li>
</ul>

<h2>Names and records</h2>
<ul>
<li>Everyone logs in with their name each time. Each name keeps its own win record, lesson progress and colour theme. Records for games with hints off are kept separately.</li>
<li><b>My Record</b> shows your win rate (click it, or press <kbd>A</kbd> or <kbd>L</kbd>, to switch between all games and the last 10) and your <b>session wins</b>.</li>
<li>In the group a hand can be won only once per session, so a won hand is not offered again that session. Click <b>session wins</b> to see the list; &#10005; removes a hand and <b>Add a hand</b> adds one yourself. A saved session can be continued within @@HRS@@ hours of the last hand.</li>
<li><b>Reset names</b> (menu, bottom) clears every saved name with their records, lessons, themes and session wins, and returns to the first-time welcome screen. Use it before handing the game on. It asks first, because it ends the current game. Your game settings stay.</li>
</ul>

<h2>Playing online</h2>
<ul>
<li>Choose <b>Multiplayer</b>. The <b>host</b> (whoever starts it) runs the game; friends connect to the host. Up to four people can play and computers fill any empty seats. No account or router change is needed.</li>
<li>Connecting works by swapping two codes, an <b>invitation</b> and a <b>reply</b>, which you copy and send by email or any messaging app. If it fails, both sides press <b>Try again</b>. The <b>friends list</b> remembers names, and <b>Invite</b> prepares a ready-to-send message.</li>
<li>Everyone must run the same version of the game; if not, you are told to update.</li>
<li>Each person sees only their own tiles. Names appear on the seats, with small <b>Computer</b> or <b>Disconnected</b> tags where a seat is not played by a person. A friend who drops out is replaced by a computer and can rejoin into the same seat.</li>
<li>Between hands everyone presses <b>Ready</b>; the host can see who the game is waiting for. The chat box has quick messages. The host can use <b>Hints for everyone</b> (menu) to switch the hints on or off for all players at any time. Each player's own Auto lock and Sort tiles auto stay their own choice.</li>
<li>Only the host can use <b>Redeal</b>, and the Undo discard option does not exist online.</li>
</ul>

<h2>Updating the game</h2>
<ol>
<li>You will be sent a file called <b>MahJong_Setup_&lt;date&gt;.zip</b>. Open it and run the <b>Setup</b> program inside.</li>
<li>Run Setup <b>over your existing game</b>. You do not need to uninstall first. Setup tells you it is updating.</li>
<li>Your names, records, lesson progress and settings are kept. Close the game before running Setup.</li>
</ol>
<p>The version number is shown at the bottom of the menu. If Windows shows a warning about the file, right-click the zip, choose <b>Properties</b> and tick <b>Unblock</b> before opening it.</p>

<h2>If something goes wrong</h2>
<ul>
<li><b>The game is slow, or the mouse feels stuck.</b> Windows may be running low on memory. Close other programs (browsers, messaging, video calls) and try again. In the menu, switch <b>Light mode</b> on. Task Manager (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Esc</kbd>) shows what is using the memory.</li>
<li><b>The game seems stuck.</b> Press <b>Restart</b> in the menu. Your records are saved.</li>
<li><b>A hand did not register as Mah Jong.</b> The hands are those in the book; a hand you have already won in this session does not count again.</li>
<li><b>To report a problem,</b> choose <b>Save a problem report</b> in the menu and email the small file it creates.</li>
</ul>

<h2>Mouse and keys at a glance</h2>
<ul>
<li><b>Right-click</b> a tile: throw it. <b>Left click and hold</b>: lock it, or bring it back. <b>Drag</b>: rearrange.</li>
<li><kbd>?</kbd> or <kbd>F1</kbd> this help. <kbd>M</kbd> menu. <kbd>Esc</kbd> pass on a claim or close the menu. Hold <kbd>Space</kbd> to see all discards. <kbd>U</kbd> undo your discard (only when Undo is switched on). <kbd>A</kbd> / <kbd>L</kbd> switch the win rate display. <kbd>F11</kbd> full screen.</li>
</ul>

<div class="note">The percentages are estimates from simulated games. They are a guide to help you learn
which hands suit your tiles, not a guarantee.</div>
</div>
<div id="pg-learn" class="pg">@@TRAIN@@</div>
</div>
<button id="gtop" onclick="window.scrollTo({top:0,behavior:'smooth'})">&#9650; Back to top</button>
<script>
function showTab(t){
 ['use','learn'].forEach(function(k){document.getElementById('pg-'+k).style.display=(k===t)?'block':'none';
  document.getElementById('tab'+k).classList.toggle('on',k===t);});
 var c=document.getElementById('gchips'); c.innerHTML='';
 document.querySelectorAll('#pg-'+t+' h2').forEach(function(h){
  var a=document.createElement('a'); a.textContent=h.textContent.split('(')[0].trim();
  a.onclick=function(){window.scrollTo({top:h.getBoundingClientRect().top+window.scrollY-document.getElementById('gbar').offsetHeight-8,behavior:'smooth'});};
  c.appendChild(a);});
 window.scrollTo(0,0);}
function gFind(q){q=q.trim().toLowerCase();document.querySelectorAll('.pg').forEach(function(pg){var groups=[],cur=null;[].slice.call(pg.children).forEach(function(k){if(k.tagName==='H2'){cur={els:[k],txt:k.textContent};groups.push(cur);}else if(cur){cur.els.push(k);cur.txt+=' '+k.textContent;}});groups.forEach(function(g){var show=!q||g.txt.toLowerCase().indexOf(q)>=0;g.els.forEach(function(e){e.style.display=show?'':'none';});});});}
function closeGuide(){try{if(window.opener){window.opener.focus();}}catch(e){} window.close();}
window.addEventListener('scroll',function(){document.getElementById('gtop').style.display=(window.scrollY>300)?'block':'none';});
showTab('use');
</script>""".replace("@@HRS@@", str(SESSION_HOURS)).replace("@@TRAIN@@", TRAIN_CORE)

from html import escape as _esc
_HANDOPTS = "".join(f'<option value="{_esc(n)}">{_esc(n)}</option>' for n in sorted(h[0] for h in HANDS))

# Buttons shown top-right in every picture-window page. py_quit / py_save_layout are
# Python functions exposed to the page in live(); they only set flags the main loop reads.
TOOLBAR = """<style>
#tb{position:fixed;top:0;left:0;right:0;z-index:99;display:flex;flex-wrap:wrap;align-items:center;gap:4px;padding:5px 6px;box-sizing:border-box;background:#1a211c;border-bottom:2px solid #3a5443;font-family:Segoe UI,Arial,sans-serif}
#tbt{font-size:13px;font-weight:600;color:#eee;white-space:nowrap;background:#2b3d31;border:1px solid #4d6a57;border-radius:8px;padding:6px 9px;margin-right:2px}
#best,#wr{box-sizing:border-box;width:138px;height:52px;display:flex;flex-direction:column;align-items:center;justify-content:center;
 border-radius:8px;padding:2px 4px;line-height:1.2;overflow:hidden;white-space:nowrap}
#best{background:#000;border:1px solid #ffd54a;cursor:pointer}
#best:hover{background:#15130a}
#best:has(.bfin){border-color:#39ff6a;background:#04140a}
#best .bfin{color:#39ff6a}
#best:has(.bfin) b{color:#39ff6a}
.hand.jump{animation:jumpflash 1.4s ease-out}
@keyframes jumpflash{0%,40%{box-shadow:0 0 0 4px #ffd54a,0 0 24px #ffd54a}100%{box-shadow:none}}
#best:empty{display:none}
#best{width:138px}
#best small{font-size:9px;letter-spacing:.06em;color:#ffd54a}
#best span{font-size:12px;color:#fff;max-width:100%;overflow:hidden;text-overflow:ellipsis}#best b{color:#ffd54a;font-size:16px}
#fish{box-sizing:border-box;flex:1 1 158px;min-width:158px;max-width:460px;height:52px;display:flex;align-items:center;justify-content:space-between;gap:4px;
 background:#000;border:1px solid #3a4a40;border-radius:8px;padding:2px 5px;overflow:hidden;white-space:nowrap}
#fish.on{border:2px solid #ff3b3b;box-shadow:0 0 10px #ff3b3bcc}
#fish.mahjong{border:2px solid #2e7d32;box-shadow:0 0 10px #4caf50aa}
#fish .nx{display:flex;flex-direction:column;align-items:center;justify-content:center;width:100%;min-width:0}
#fish .nx small{font-size:9px;letter-spacing:.08em;color:#9fd3a8;margin-bottom:2px}
#fish .nxt{display:flex;flex-wrap:nowrap;gap:3px;justify-content:center;overflow:hidden;width:100%}
#fish .nxt .t{flex:none}
#fish .fl{display:flex;align-items:center;gap:2px}
#fish .fl:empty{display:none}
#fish .fl em{color:#ff8a80;font-style:normal;font-size:12px}
#fish .fm{display:flex;flex-direction:column;align-items:center;line-height:1.15;min-width:0;flex:1}
#fish .fm b{color:#ff3b3b;font-size:13px;letter-spacing:.05em;animation:fishflash .9s ease-in-out infinite}
#fish.mahjong .fm b{color:#4caf50;animation:mjflash .9s ease-in-out infinite}
#fish .fm span{color:#fff;font-size:10px;text-align:center;white-space:normal;line-height:1.1;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}
@keyframes fishflash{50%{opacity:.2}}
@keyframes mjflash{50%{opacity:.2}}
#best.flash{animation:bflash .8s ease-in-out 6}
@keyframes bflash{50%{box-shadow:0 0 22px 4px #ffd54a;background:#7a6414}}
#wr{background:#000;border:1px solid #4d6a57;cursor:pointer;user-select:none}
#wr:empty{display:none}
#wr small{font-size:9px;letter-spacing:.03em;color:#39ff6a}
#wr b{font-size:20px;color:#39ff6a;font-family:Consolas,monospace;text-shadow:0 0 6px #39ff6a88}
#lp{display:none;position:fixed;top:66px;right:12px;z-index:98;width:300px;background:#243629;border:1px solid #4d6a57;border-radius:10px;padding:8px 10px;box-shadow:0 6px 20px #0009;font-family:Segoe UI,Arial,sans-serif}
#lp{width:340px;max-height:calc(100vh - 20px);overflow:auto}
#lp .lpt{display:flex;align-items:center;gap:8px;margin:0 0 4px;color:#fff;font-size:15px}
#lp .lpt .lpk{flex:1;color:#9fb3a5;font-size:11px;text-align:right}
#lp .lpx{background:none;border:0;color:#cfe;font-size:16px;cursor:pointer;padding:0 4px}
#lp .lph{border-top:1px solid #3a5443;padding-top:8px;margin-top:8px}
#lp .lpt+.lph{border:0;margin-top:2px;padding-top:0}
#lp .lpgrid{display:grid;grid-template-columns:1fr 1fr;gap:4px}
#lp .lpgrid .lpb{margin:0;font-size:13px;padding:7px 8px}
#lp .lphub{margin:6px 0 2px;background:#1f5a2e;border-color:#e8c66a;font-size:15px;font-weight:600;padding:9px 12px}
#lp .lphub:hover{background:#2a7a3e}
#lp .lpnew{background:#ff9800;color:#2b1700;border-radius:5px;padding:0 5px;font-size:10px}
#lp .lpb{padding:6px 10px;font-size:13px}
#lp .lpb small{font-size:11px;margin-top:1px}
#lp .lpq{background:#4a2a2a;border-color:#a05a5a}
#lp .lpq:hover{background:#6a3434}
#lp .seg{display:flex;gap:4px;margin:3px 0 6px}
#lp .seg button{flex:1;background:#2b3d31;color:#eee;border:1px solid #4d6a57;border-radius:7px;padding:6px 2px;font-size:12px;cursor:pointer}
#lp .seg button.on{background:#1f5a2e;border-color:#39ff6a}
#lp .segl{font-size:12px;color:#cfe8d6;margin-top:2px}
#lp .kb{float:right;color:#9fb3a5;font-size:11px;border:1px solid #4d6a57;border-radius:4px;padding:0 5px}
#lp .lph{color:#ffd54a;font-size:12px;letter-spacing:.05em;margin:6px 2px 4px;text-transform:uppercase}
#lp .lpb{display:block;width:100%;text-align:left;background:#2b3d31;color:#eee;border:1px solid #4d6a57;border-radius:7px;padding:7px 10px;margin:3px 0;font-size:13px;cursor:pointer}
#lp .lpb small{display:block;color:#aab;font-size:11px;margin-top:2px}
#lp .lpb:hover{background:#3b5a46}
#lp .lpb.on{border-color:#39ff6a;background:#1f5a2e}
#lp .lpsw{position:relative;padding-right:56px}
#lp .lpsw .sw{position:absolute;right:10px;top:50%;margin-top:-10px;width:36px;height:20px;border-radius:10px;background:#666}
#lp .lpsw .sw i{position:absolute;top:2px;left:2px;width:16px;height:16px;border-radius:50%;background:#fff;transition:left .15s}
#lp .lpsw.on{background:#2b3d31;border-color:#4d6a57}
#lp .lpsw.on .sw{background:#2e9c4a}#lp .lpsw.on .sw i{left:18px}
#lp .lpsw.dis{opacity:.45;cursor:default}
#tb .tbst{display:flex;flex-direction:column;gap:3px}
#tb #tbtop,#tb #tbpung{width:62px;height:20px !important;padding:0;font-size:11px;line-height:1}
#tb #tbsave{line-height:1.15;padding:4px 6px}
#tbb{display:flex;flex-wrap:nowrap;justify-content:flex-end;align-items:center;gap:3px;margin-left:auto}
#tb button{white-space:nowrap}
#startup-message{margin:40px 16px 0;font-size:clamp(22px,4.4vw,60px);line-height:1.3;max-width:100%;overflow-wrap:anywhere;text-align:center;color:#ff5a5a;font-weight:700;animation:startflash 1.2s ease-in-out infinite}
@keyframes startflash{50%{opacity:.25}}
#tb button{background:#2b3d31;color:#eee;border:1px solid #4d6a57;border-radius:8px;padding:6px 5px;font-size:12px;cursor:pointer;height:44px}
#tb button:hover{background:#3a5443}
#tb #tbq{background:#7a2b2b;border-color:#b45a5a}
#tb #tbq:hover{background:#9a3636}
#tb #tbrank{background:#315b83;border-color:#75a9df}
#tb #tbrank:hover{background:#3d75a6}
#mjov{display:none;position:fixed;inset:0;z-index:200;background:#000c;align-items:flex-start;
 justify-content:center;overflow:auto;padding:70px 20px 24px;box-sizing:border-box}
#mjbox{background:#2b3d31;border:2px solid #4caf50;border-radius:14px;padding:18px 24px;max-width:1000px;
 width:100%;box-sizing:border-box;font:15px/1.5 Segoe UI,Arial,sans-serif;color:#eee}
#mjbox.bad{border-color:#e57373}#mjbox.warn{border-color:#ffb74d}
#mjbox h2{margin:0 0 8px;font-size:24px}
#mjbox.ok h2{color:#7cfc9a}#mjbox.bad h2{color:#ff8a80}#mjbox.warn h2{color:#ffd54a}
#mjbox .mjhand{background:#1e2b22;border-radius:10px;padding:10px 14px;margin:10px 0}
#mjbox .mjname{font-size:18px}#mjbox .mjname b{color:#ffd54a}#mjbox small{color:#aab;font-size:13px}
#mjbox .mjdesc{font-size:13px;color:#c5d0c8;font-style:italic}
#mjbox .mjnote{color:#ffd54a;font-size:14px}
#mjbox .row{display:flex;align-items:center;gap:6px;margin:6px 0;flex-wrap:wrap}
#mjbox .lab{width:100px;font-size:13px;color:#aab;flex:none}
#mjbox .need .t{outline:3px dashed #7cfc9a;outline-offset:2px;border-radius:6px}
#mjbox .mjdrop .t{outline:3px dashed #ff6b6b;outline-offset:2px;border-radius:6px}
#mjbox .mjre{float:right;margin-left:12px;background:#315b83;color:#fff;border:1px solid #75a9df;
 border-radius:8px;padding:8px 16px;font-size:15px;font-weight:600;cursor:pointer}
#mjbox .mjre:hover{background:#3d75a6}
#mjbox .mjbtn #mjrec{background:#2e6b3a;border-color:#6fcf7f;color:#fff;font-weight:600;margin-right:8px}
#mjbox .t{display:inline-block;height:var(--h);width:calc(var(--h)*.76)}
#mjbox .t img{height:100%;width:100%;object-fit:contain;display:block}
#mjbox .t b{display:none}
#mjbox .t.x b{display:flex;align-items:center;justify-content:center;height:100%;background:#f4efe0;
 border:2px solid #444;border-radius:6px;font-size:calc(var(--h)*.3);box-sizing:border-box}
#mjbox .sB b{color:#1a7f37}#mjbox .sC b{color:#c62828}#mjbox .sO b{color:#1565c0}#mjbox .sH b{color:#222}
#mjbox .mjbtn{margin-top:14px;text-align:right}
#mjbox .mjbtn button{background:#3a5443;color:#eee;border:1px solid #4d6a57;border-radius:8px;
 padding:7px 18px;font-size:14px;cursor:pointer}
#sess{position:relative;flex:none}
#sesst{display:block;font-size:12px;font-weight:600;color:#eee;white-space:nowrap;background:#2b3d31;border:1px solid #4d6a57;
 border-radius:8px;padding:6px 9px;cursor:pointer;user-select:none}
#sesst:hover{background:#3a5443}
#sessp{display:none;position:absolute;top:100%;right:0;margin-top:6px;width:300px;max-height:60vh;overflow:auto;
 background:#243629;border:1px solid #4d6a57;border-radius:8px;padding:8px 10px;box-shadow:0 6px 20px #0009;
 z-index:100;font-size:13px;color:#eee}
#sessl .sr{display:flex;justify-content:space-between;gap:8px;padding:3px 0;border-bottom:1px solid #35503f}
#sessl .sr a{cursor:pointer;color:#ff9a9a}#sessl .sr.none{color:#9fb3a5;border:0}
#sessp .sa{margin-top:8px;display:flex;gap:6px}
#sessp .sa select{flex:1;min-width:0;background:#1e2b22;color:#eee;border:1px solid #4d6a57;border-radius:6px;padding:4px;font-size:12px}
#tb #sessp .sa button{height:auto;padding:4px 12px}
#sessp .sn{font-size:11px;color:#9fb3a5;margin-top:6px}
#tb{flex-direction:column;flex-wrap:nowrap;align-items:stretch;gap:4px;padding:4px 6px 5px}
#tbr1{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:4px}
#tbinfo{display:flex;gap:4px}#tbinfo:empty{display:none}
#tbinfo .ci{box-sizing:border-box;height:48px;min-width:62px;background:#000;border:1px solid #4d6a57;border-radius:8px;display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1.15}
#tbinfo .ci small{font-size:9px;letter-spacing:.06em;color:#9fd3a8}#tbinfo .ci b{font-size:18px;color:#fff;font-family:Consolas,monospace}
#tbctl{display:flex;align-items:center;gap:8px;margin-right:10px;color:#cfe8d6;font-size:12px}#tbctl:empty{display:none}
#tbctl .sw2{display:inline-flex;align-items:center;gap:5px;cursor:pointer;user-select:none;white-space:nowrap}
#tbctl .sw2 i{width:28px;height:15px;border-radius:8px;background:#666;position:relative;display:inline-block}
#tbctl .sw2 i::after{content:"";position:absolute;top:2px;left:2px;width:11px;height:11px;border-radius:50%;background:#fff;transition:left .15s}
#tbctl .sw2.on i{background:#2e9c4a}#tbctl .sw2.on i::after{left:15px}
#tb #tbctl button{height:26px !important;padding:0 10px;font-size:12px}
#tbr2{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:6px}
#tbt,#best,#wr,#fish,#sesst{box-sizing:border-box;height:48px;display:flex;flex-direction:column;align-items:center;justify-content:center;
 border-radius:8px;padding:2px 8px;line-height:1.15;overflow:hidden;white-space:nowrap}
#tbt{width:104px;margin-right:0;font-size:13px}
#tbt small{font-size:9px;letter-spacing:.06em;color:#9fd3a8}#tbt b{font-size:15px;color:#fff}
#best,#wr{width:138px;padding:2px 4px}
#wr b{font-size:17px}
#sesst{width:118px;background:#000;border:1px solid #4d6a57;cursor:pointer;user-select:none;color:#eee}
#sesst:hover{background:#15130a}
#sesst small{font-size:9px;letter-spacing:.05em;color:#39ff6a}#sesst b{font-size:18px;color:#39ff6a;font-family:Consolas,monospace}
#fish{flex:1 1 150px;min-width:150px;max-width:380px;flex-direction:row;padding:2px 5px}
#tb #tbr2 button{height:30px !important;padding:0 14px;font-size:13px;width:auto}
#tb #tbr2 #tbtop,#tb #tbr2 #tbpung{width:auto;height:30px !important;font-size:13px;padding:0 12px}
#tb #tbrank,#tb #tbguide{display:none !important}
#tb #tbmj{background:#19e04a;color:#03210b;border:2px solid #8dffab;font-weight:800;font-size:15px;min-width:210px;letter-spacing:.07em;box-shadow:0 0 12px #19e04a88}
#tb #tbmj:hover{background:#4dff78}
.btmcredit{text-align:center;color:#9fd3a8;font-size:12px;letter-spacing:.04em;margin:26px 0 14px}
</style>
<div id="tb"><div id="tbr1"><span id="tbt"></span><span id="best" title="Click to jump to this hand"></span><div id="fish" title="Lights up when the closest hand is one tile away or complete"></div><div id="wr" title="Click to switch between all games and the last 10 (or press A / L)"></div><span id="tbinfo"></span><div id="sess"><span id="sesst" title="Hands won this session are not offered again" onclick="sessToggle()"></span><div id="sessp"><div id="sessl"></div>
<div class="sa"><select id="sessadd"><option value="">Add a hand...</option>@@HANDOPTS@@</select><button onclick="sessAdd()">Add</button></div>
<div class="sn">Hands won this session are not offered again.</div></div></div></div><div id="tbr2"><div id="tbctl"></div><button id="tbrank" title="Work out a fresh ordering of the hands">Re-rank</button><button id="tbmj" title="Pause and check your tiles right now">MAH JONG!</button><button id="tblearn" title="Learn to play hub, hints and settings">Menu</button><button id="tbguide" title="The user guide: what each button and box does">Guide</button><button id="tbfull" title="Switch between full screen and a normal window">Full screen</button><button id="tbq">Quit</button><button id="tbpung" title="Jump to the 3 extra pung hands">&#9660; Pungs</button><button id="tbtop" title="Back to the top">&#9650; Top</button></div></div>
<div id="lp"><div class="lpt"><b>Menu</b><span class="lpk">M to open &middot; Esc to close</span><button class="lpx" onclick="document.getElementById('lp').style.display='none'" title="Close">&#10005;</button></div><div id="lpver" style="font-size:11px;color:#9fb8a6;margin:-2px 0 6px"></div>
<div id="lpquit"></div>
<div class="lphrow"><button class="lpb lphub" onclick="LA('tutor')">&#127891; Learn Mah Jong<small>Lessons &amp; quizzes</small></button><button class="lpb lphelp" onclick="document.getElementById('lp').style.display='none';window.openGuide&&window.openGuide('use')" title="How to use the game: buttons, discarding, updating, problems">&#10067; Game help<small>How to use it</small></button></div><div class="lpabout"><a href="#" onclick="document.getElementById('lp').style.display='none';window.mjAbout&&mjAbout();return false">About this game</a></div>
<div id="lpgame"></div>
<div class="lph">Training &amp; hints</div>
<div id="lpaids"></div>
<button class="lpb lpsw" id="lpsw" onclick="LA(this.classList.contains('on')?'mode0':'mode1')">Training mode<small>On: you pick your hand first, then the advice appears</small><span class="sw"><i></i></span></button>
<button class="lpb lpsw" id="lphide" onclick="if(!this.classList.contains('dis')){L(this.classList.contains('on')?'mode1':'mode2');}">Hide the hints<small>Training mode only</small><span class="sw"><i></i></span></button>
<button class="lpb" id="lphint" onclick="LA('hints')">Show hints for this game<small>Reveals the hints for the current game only</small></button>
<button class="lpb lpback" onclick="LA('back')" id="lpbackb" style="display:none">Back to the game</button></div>
<script>
function LA(a){document.getElementById('lp').style.display='none'; if(window.py_learn){window.py_learn(a);}}
(function(){
 document.addEventListener('DOMContentLoaded',function(){if(!document.getElementById('game')){var bb=document.getElementById('lpbackb');if(bb){bb.style.display='block';}}});
 document.getElementById('tblearn').onclick=function(){var q=document.getElementById('lp'); q.style.display=(q.style.display==='block')?'none':'block';};
 var fsb=document.getElementById('tbfull');
 function isfs(){return !!document.fullscreenElement||(window.innerHeight>=screen.height-2&&window.innerWidth>=screen.width-2);}
 function fsl(){fsb.textContent=isfs()?'Exit full screen':'Full screen';}
 fsb.onclick=function(){if(window.py_fullscreen){py_fullscreen();setTimeout(fsl,600);return;}try{if(document.fullscreenElement){document.exitFullscreen();}else{document.documentElement.requestFullscreen();}}catch(e){}};
 document.addEventListener('fullscreenchange',fsl); window.addEventListener('resize',fsl); fsl();
 document.getElementById('tbmj').onclick=function(){ if(window.py_mahjong){window.py_mahjong();} };
 document.getElementById('tbq').onclick=function(){
  if(window.py_quit){window.py_quit();} this.textContent='Closing...';};
  document.getElementById('wr').onclick=function(){ if(window.py_wrmode){window.py_wrmode('t');} };
 document.addEventListener('keydown',function(e){
  if(e.ctrlKey||e.altKey||e.metaKey){return;}
  var k=(e.key||'').toLowerCase();
  if((k==='a'||k==='l')&&window.py_wrmode){window.py_wrmode(k);}
 });
 document.getElementById('tbtop').onclick=function(){window.scrollTo({top:0,behavior:'smooth'});};
 document.getElementById('tbpung').onclick=function(){var g=document.body.classList.contains('noaids')?document.getElementById('cat_pungs'):(document.getElementById('f_pungs')||document.querySelector('h2.grp')); if(g){window.scrollTo({top:g.getBoundingClientRect().top+window.scrollY-TBOFF()-10,behavior:'smooth'});}};
 document.getElementById('best').onclick=function(){var m=this.querySelector('[data-i]'); if(!m){return;}
  var c=document.querySelector('.hand[data-idx="'+m.getAttribute('data-i')+'"]'); if(!c){return;}
  window.scrollTo({top:c.getBoundingClientRect().top+window.scrollY-TBOFF()-12,behavior:'smooth'});
  c.classList.remove('jump'); void c.offsetWidth; c.classList.add('jump');};
 document.getElementById('tbrank').onclick=function(){ if(window.py_rerank){window.py_rerank();} };
 window.mjShow=function(html){
  var o=document.getElementById('mjov');
  if(!o){o=document.createElement('div'); o.id='mjov';
   o.onclick=function(e){if(e.target===o){window.mjHide();}}; document.body.appendChild(o);}
  o.innerHTML=html; o.style.display='flex';
 };
 window.mjHide=function(){var o=document.getElementById('mjov'); if(o){o.style.display='none';} if(window.py_mjclose){window.py_mjclose();}};
 window.sessToggle=function(){var p=document.getElementById('sessp'); if(p){p.style.display=(p.style.display==='block')?'none':'block';}};
 window.sessAdd=function(){var s=document.getElementById('sessadd'); if(s&&s.value!==''&&window.py_sess){window.py_sess('add',s.value); s.value='';}};
 window.sessDel=function(n){if(window.py_sess){window.py_sess('del',n);}};
 document.addEventListener('click',function(e){var p=document.getElementById('sessp');
  if(p&&p.style.display==='block'&&e.target.closest&&!e.target.closest('#sess')){p.style.display='none';}});
 document.addEventListener('keydown',function(e){if(e.key==='Escape'){window.mjHide();}});
 window.fitFish=function(){var f=document.getElementById('fish'),c=document.querySelector('#fish .nxt'); if(!f){return;}
  if(!c){window.__nlist=null;return;} var k=c.children; f.style.removeProperty('--fnth');
  for(var i=0;i<k.length;i++){k[i].style.display='';}
  var v=k.length?k[0].offsetHeight:0, mn=24;
  while(v>mn&&c.scrollWidth>c.clientWidth+1){v-=2;f.style.setProperty('--fnth',v+'px');}
  for(var j=k.length-1;j>0&&c.scrollWidth>c.clientWidth+1;j--){k[j].style.display='none';}
  var cur={},list=[];for(var q=0;q<k.length;q++){var im=k[q].querySelector('img'),cd=im?im.alt:(k[q].textContent||'');list.push(cd);}
  var prev=window.__nlist;window.__nlist=list.join(',');
  if(prev&&prev!==window.__nlist&&!document.body.classList.contains('noaids')){var pc={};prev.split(',').forEach(function(x){pc[x]=(pc[x]||0)+1;});
   for(var m=0;m<k.length;m++){var cd2=list[m];if(pc[cd2]>0){pc[cd2]--;}else{k[m].classList.remove('glow');void k[m].offsetWidth;k[m].classList.add('glow');}}}};
 window.addEventListener('resize',function(){window.fitFish();}); window.fitFish();
 var tb=document.getElementById('tb');
 window.TBOFF=function(){var g=document.getElementById('game');return tb.offsetHeight+(g?g.offsetHeight:0);};
 function fit(){if(document.getElementById('game')){return;}document.body.style.paddingTop=(tb.offsetHeight+4)+'px';document.documentElement.style.setProperty('--tbh',tb.offsetHeight+'px');}
 fit(); window.addEventListener('resize',fit);
 if(window.ResizeObserver){new ResizeObserver(fit).observe(tb);}
 var HOWTO=@@HOWTO@@;
 window.openGuide=function(tab){
  var w=window.open('','mj_howto','popup=yes,width=860,height=900,left=120,top=60');
  if(w){w.document.open();w.document.write(HOWTO);w.document.close();try{w.showTab(tab||'use');}catch(e){} w.focus();}
 };
 document.getElementById('tbguide').onclick=function(){window.openGuide('use');};
})();
</script>""".replace("@@HOWTO@@", json.dumps(HOWTO_HTML).replace("</", "<\\/")).replace("@@HANDOPTS@@", _HANDOPTS)


def tile_html(code, height, extra=""):
    suit = code[1] if code[0].isdigit() else "H"
    return (f'<span class="t s{suit}{" " + extra if extra else ""}" style="--h:{height}px"><img src="tiles/{code}.png" alt="{code}" '
            f'onerror="this.parentNode.classList.add(\'x\');this.remove()"><b>{code}</b></span>')


def finished_row_html(sets, held, height, plain=False):
    """The finished hand drawn as boxed groups (pung / chow / pair / kong). Under each tile a small
    green line means you hold it, a red line means you still need it."""
    tmp = held.copy() if held is not None else None
    groups = []
    for tiles, pung in sets:
        n = len(tiles)
        same = n in (3, 4) and len(set(tiles)) == 1
        label = ("pair" if n == 2 else "kong" if n == 4 and (pung or same) else "pung" if (pung or same) and n == 3
                 else "chow" if n == 3 else "run" if n >= 7 else "honours" if n == 5 else "tile" if n == 1 else "set")
        if label == "chow" and len({t // 9 for t in tiles if t < 27}) > 1:
            label = "mix chow"
        inner = ""
        for t in tiles:
            if plain:
                inner += f'<span class="tw">{tile_html(NAMES[t], height)}</span>'
                continue
            if tmp[t] > 0:
                tmp[t] -= 1
                mark = "have"
            else:
                mark = "miss"
            inner += f'<span class="tw">{tile_html(NAMES[t], height, mark)}<i class="{mark}"></i></span>'
        groups.append(f'<div class="fgrp"><span class="fgl">{label}</span><div class="fgt">{inner}</div></div>')
    return f'<div class="fin"><div class="cap">Finished hand</div><div class="finrow">{"".join(groups)}</div></div>'


def row_html(label, codes, height, cls="", marks=None):
    if not codes:
        return ""
    if marks:
        tiles = "".join(tile_html(c, height, m) for c, m in zip(codes, marks))
    else:
        tiles = "".join(tile_html(c, height) for c in codes)
    return f'<div class="row {cls}"><span class="lab">{label}</span>{tiles}</div>'


WIND_NAMES = {"E": "East", "S": "South", "W": "West", "N": "North"}


def advice_title(wind):
    return f"<small>SEAT WIND</small><b>{WIND_NAMES.get(wind, wind)}</b>"


def hand_view(held, r):
    """The version of hand r that is closest to complete with these tiles.
    Returns (order, target, tiles_needed, finishing_tile_codes)."""
    T = r.get("_T")
    if T is None:
        order = r.get("order") or []
        return order, r.get("target"), len(split_keep_need(held, order)[1]), [], None
    nv = np.maximum(T - held[None, :], 0)
    d = nv.sum(axis=1)
    avail = np.clip(4 - held, 1, 4)
    j = int(np.argmin(d + 0.01 * (nv / avail[None, :]).sum(axis=1)))
    fin = []
    if d[j] == 1 + JOKERS:  # every different tile that would finish some version of this hand (jokers fill the rest)
        rows = np.flatnonzero(d == 1 + JOKERS)
        if JOKERS:
            fin = [NAMES[t] for t in sorted(set(int(x) for x in np.flatnonzero((nv[rows] > 0).any(axis=0))))]
        else:
            fin = [NAMES[t] for t in sorted(set(int(x) for x in nv[rows].argmax(axis=1)))]
    sets = r["_S"][j] if r.get("_S") else None
    return r["_O"][j], T[j], max(int(d[j]) - JOKERS, 0), fin, sets


def all_views(held, results):
    return [hand_view(held, r) for r in results]


def best_index(held, results, views=None):
    """Hand with the fewest tiles still needed (ties go to the higher chance at the deal)."""
    views = views or all_views(held, results)
    best, bn = None, 99
    for i, v in enumerate(views):
        if v[2] < bn:
            best, bn = i, v[2]
    return best


# Live facts from the table that the page builders need (set by the main loop).
LIVE = {"thrown": None, "drawn": None, "last_tile": "", "rec": "", "closed": False,
        "strict": False, "hints": False, "pick": "", "rec_name": "", "alts": [], "banned_note": "", "target": "", "seen": None,
        "aided": False}


# Only these hands change their list of versions with the tiles you hold (found by testing 48 different hands of
# tiles under two winds); every other hand's versions never change, so they are worked out once and reused.
_TILE_DEPENDENT = {"Apple Blossom", "Crazy Chows", "Little Robert", "Ordinary Mah Jong", "Purity", "Robin",
                   "Seven Twins", "Three Philosophers"}
_FIXED_CACHE = {}
_HELD_CACHE = []          # the last two sets of tiles, newest last: [(held bytes, wind, {hand name: (T, O, S)})]


def rebuild_variants(held, results, wind_i):
    """Regenerate the versions of each shown hand from the tiles held now, so a version that
    only became promising after the deal (e.g. a mixed chow you just completed) is not missed."""
    hk = held.tobytes()
    entry = None
    for e in _HELD_CACHE:
        if e[0] == hk and e[1] == wind_i:
            entry = e
            break
    if entry is None:
        entry = (hk, wind_i, {})
        _HELD_CACHE.append(entry)
        del _HELD_CACHE[:-2]
    for r in results:
        gen = r.get("_gen")
        if gen is None:
            continue
        name = r["name"]
        if name in _TILE_DEPENDENT:
            got = entry[2].get(name)
        else:
            got = _FIXED_CACHE.get((name, wind_i))
        if got is None:
            try:
                T, _M, O, S = build_targets(gen, held, wind_i, want_sets=True)
            except Exception:
                continue
            if not len(T):
                continue
            got = (T, O, S)
            if name in _TILE_DEPENDENT:
                entry[2][name] = got
            else:
                _FIXED_CACHE[(name, wind_i)] = got
        r["_T"], r["_O"], r["_S"] = got


def ui_state(held, results, views=None):
    """Everything the page needs in one go: each hand's closest version, the best hand,
    and any win. A win is 'own' (your tiles complete a hand) or 'claim' (an opponent's thrown
    tile would complete one, so you should claim it)."""
    views = views or all_views(held, results)
    bi = best_index(held, results, views)
    win = None
    if bi is not None and views[bi][2] == 0:
        win = {"idx": bi, "kind": "own", "tile": LIVE["drawn"] or LIVE["last_tile"] or ""}
    elif LIVE["thrown"]:
        for i, v in enumerate(views):
            if v[2] == 1 and LIVE["thrown"] in v[3]:
                win = {"idx": i, "kind": "claim", "tile": LIVE["thrown"]}
                break
    auto, tgt = bi, None
    if LIVE.get("target") and not LIVE["strict"] and not (win and win["kind"] == "own"):
        for i, r in enumerate(results):
            if r["name"] == LIVE["target"]:
                tgt = i
                break
        if tgt is not None:
            bi = tgt
    return {"views": views, "best": bi, "win": win, "auto": auto, "target": tgt}


def best_parts(results, ui):
    """Inner html for the Best-now box (text only)."""
    from html import escape
    i = ui["best"]
    if i is None or LIVE["strict"]:
        return ""
    n = ui["views"][i][2]
    if ui["win"]:
        i = ui["win"]["idx"]
        return (f'<small class="bfin" data-i="{i}">BEST NOW &middot; finished</small>'
                f'<div class="bb"><span><b>#{i + 1}</b> {escape(results[i]["name"])}</span></div>')
    lab = "YOUR HAND" if ui.get("target") is not None else "BEST NOW"
    ab = ui.get("auto")
    return (f'<small data-i="{i}" data-b="{ab if ab is not None else i}">{lab} &middot; {n} tile{"s" if n != 1 else ""} away</small>'
            f'<div class="bb"><span><b>#{i + 1}</b> {escape(results[i]["name"])}</span></div>')


def fish_parts(results, ui, held=None):
    """Returns (html, on_bool, mahjong_bool) for the box between Best now and Win rate."""
    from html import escape
    win = ui["win"]
    if win:
        i = win["idx"]
        left = tile_html(win["tile"], 34) if win["tile"] else ""
        more = ""
        return (f'<div class="nx"><small>HAND COMPLETE</small><div class="bb"><div class="fl">{left}</div><div class="fm"><b>MAH JONG</b>'
                f'<span>#{i + 1} {escape(results[i]["name"])}{more}</span></div><div class="fl"></div></div></div>'), True, True
    i = ui["best"]
    if i is None or LIVE["strict"]:
        return "", False, False
    n, fin = ui["views"][i][2], ui["views"][i][3]
    if n == 1 and fin:
        left = tile_html(fin[0], 34)
        right = tile_html(fin[1], 34) if len(fin) > 1 else ""
        if len(fin) > 2:
            right += f'<em>+{len(fin) - 2}</em>'
        return (f'<div class="nx"><small>ONE TILE AWAY</small><div class="bb"><div class="fl">{left}</div><div class="fm"><b>FISHING</b>'
                f'<span>#{i + 1} {escape(results[i]["name"])}</span></div><div class="fl">{right}</div></div></div>'), True, False
    if held is not None and n >= 2:
        need = split_keep_need(held, ui["views"][i][0])[1]
        if need:
            tiles = "".join(tile_html(c, 30) for c in need)
            return (f'<div class="nx"><small>NEXT TILES NEEDED</small><div class="bb"><div class="nxt">{tiles}</div></div></div>'), False, False
    return "", False, False


def vrec_html(state):
    if state == "recorded":
        from html import escape
        nm = LIVE.get("rec_name") or ""
        s = ('&#10004; Win recorded' + (f' as <b>{escape(nm)}</b> (locked for this session)' if nm else ' in your win rate')
             + ' &middot; <a onclick="if(window.py_undowin){window.py_undowin();} return false;">Undo win record</a>')
        alts = LIVE.get("alts") or []
        if alts:
            s += (' &middot; It also fits: ' + ", ".join(
                f'<a onclick="if(window.py_swapwin){{window.py_swapwin({escape(json.dumps(a))});}} return false;">{escape(a)}</a>'
                for a in alts))
        return s
    if state == "undone":
        return "Win record removed."
    if state == "unverified":
        return "Not counted: the book check did not match this hand (see the how-to guide)."
    return ""


def victory_html(results, ui):
    """Bottom slide-up banner shown when a hand is complete."""
    from html import escape
    win = ui["win"]
    win_i = win["idx"]
    order = ui["views"][win_i][0]
    r = results[win_i]
    tiles_html = "".join(tile_html(c, 44) for c in codes_of_order(order))
    lead = "You won with"
    return (f'<div id="victory" class="show"><div class="vbox">'
            f'<button class="vx" title="Close" onclick="document.getElementById(\'victory\').style.display=\'none\';'
            f'if(window.py_vclose){{window.py_vclose();}}">&#10005;</button>'
            f'<div class="vtit">&#127881; MAH JONG! &#127881;</div>'
            f'<div class="vhand">{lead} <b>#{win_i + 1} {escape(r["name"])}</b></div>'
            f'<div class="vsub">You went Mah Jong! Click New Game on the game screen to start the next one.</div>'
            f'<div class="vsub">page {r["page"]} &middot; {dhtml(r["desc"])}</div>'
            f'<div class="vwarn">This trainer uses the hands in The Mah Jong Player\'s Companion. The game site does not, '
            f'so it may not show Mah Jong.</div>'
            f'<div class="vtiles">{tiles_html}</div>'
            f'<div class="vrec" id="vrec">{vrec_html(LIVE["rec"])}</div>'
            f'</div></div>')


def advice_body(held, results, wind, height, total, ui=None):
    """The part of the advice page that changes: your tiles plus every hand.
    Hand order and chances are fixed at the deal; Keep/Need/Discard are recomputed
    from the tiles held now. When a hand is complete (or a thrown tile would complete
    it) that hand is spotlit with a flashing green border, the rest dim, and a victory
    banner slides up from the bottom of the window."""
    from html import escape

    ui = ui or ui_state(held, results)
    views, best_i, win = ui["views"], ui["best"], ui["win"]
    win_i = win["idx"] if win else None

    parts = [LIVE["pick"] or ""]
    if LIVE.get("banned_note"):
        parts.append('<div class="note2" style="color:#ffd54a;font-weight:600">These tiles make '
                     + escape(LIVE["banned_note"]) + ', but you have already won that hand this session, '
                     'so it does not count.</div>')
    dim_class = " dimmed" if win is not None else ""
    parts.append(f'<div class="handlist{dim_class}">')
    pung_heading = False
    for i, r in enumerate(results, 1):
        if r.get("group") == "pung" and not pung_heading:
            pung_heading = True
            parts.append('<h2 class="grp">Pung hands <small>(discards can be picked up to make pungs or kongs, never chows)'
                         '</small></h2>')
        order, _tgt, _nd, fin, sets = views[i - 1]
        hv = held
        if win_i is not None and i - 1 == win_i and win["kind"] == "claim" and win.get("tile") in IDX:
            hv = held.copy()
            hv[IDX[win["tile"]]] += 1   # the thrown tile completes the hand, so count it as held here
        keep_codes, need_codes = split_keep_need(hv, order)
        spare = hv.copy()
        for t in order:
            if spare[t] > 0:
                spare[t] -= 1
        # Finished row: thin green border on tiles you hold, thin red (faded) on tiles you still need.
        tmp = hv.copy()
        marks = []
        for t in order:
            if tmp[t] > 0:
                tmp[t] -= 1
                marks.append("have")
            else:
                marks.append("miss")
        note = ' &middot; <span style="color:#ff5252;font-style:italic"><span class="xl">pungs may be picked up</span><span class="xs" style="display:none">Exposed</span></span>' if r["expo"] else ""
        desc_html = f'<div class="desc">{dhtml(r["desc"])}</div>' if r.get("desc") else ""
        if i - 1 == win_i:
            card_cls = " mahjong"
            label = "MAH JONG!"
            tag = f'<span class="besttag mjtag">&#127881; {label}</span>'
        elif ui.get("target") is not None and i - 1 == ui["target"]:
            card_cls = " best"
            tag = '<span class="besttag">&#9733; Your choice</span>' if r.get("_extra") else '<span class="besttag">&#9733; Your hand</span>'
        elif i - 1 == (ui.get("auto") if ui.get("target") is not None else best_i):
            card_cls = "" if ui.get("target") is not None else " best"
            tag = '<span class="besttag aidx">&#9733; Best now</span>'
        else:
            card_cls = ""
            tag = ""
        mine = ui.get("target") is not None and i - 1 == ui["target"]
        pickbtn = ("" if i - 1 == win_i or LIVE["strict"] else
                   f'<button class="pickbtn{" on" if mine else ""}" data-n="{escape(r["name"])}" onclick="if(window.pickHand){{pickHand(this);}}" '
                   f'title="{"Click again to go back to the automatic choice" if mine else "Tell the game this is the hand you are going for"}">'
                   f'{"&#10003; My hand (clear)" if mine else "Play this hand"}</button>')
        warn = ""
        if mine and LIVE.get("seen") is not None:
            from collections import Counter
            short = 0
            for c, n_ in Counter(need_codes).items():
                tt = IDX[c]
                short += max(n_ - max(4 - int(hv[tt]) - int(LIVE["seen"][tt]), 0), 0)
            if short:
                alt = None
                for j, rj in enumerate(results):
                    if j == i - 1 or j == win_i:
                        continue
                    ndj = split_keep_need(held, views[j][0])[1]
                    sj = 0
                    for c, n_ in Counter(ndj).items():
                        tt = IDX[c]
                        sj += max(n_ - max(4 - int(held[tt]) - int(LIVE["seen"][tt]), 0), 0)
                    if sj == 0:
                        alt = rj
                        break
                tail = ("so it may not be possible. "
                        + (f'Try <b>{escape(alt["name"])}</b> <small>(p.{alt["page"]})</small> '
                           f'<button class="swapbtn" data-n="{escape(alt["name"])}" onclick="if(window.swapHand){{swapHand(this);}}">Swap to this hand</button>'
                           if alt else "Consider another hand."))
                warn = (f'<div class="mywarn">&#9888; {short} of the tiles this hand still needs {"is" if short == 1 else "are"} already gone, '
                        + tail + '</div>')
        parts.append(
            f'<div class="hand{card_cls}" data-idx="{i-1}"><div class="head"><span class="hn">{i}. </span><b>{escape(r["name"])}</b> {pickbtn} '
            f'<small class="pgn"><span class="pb">(</span>p.{r["page"]}<span class="pb">)</span>{note}</small> <span class="aidx">&nbsp; chance <b>{r["p"] * 100:.1f}%</b> '
            f'<small class="tn">&middot; {len(need_codes)} tile{"" if len(need_codes) == 1 else "s"} still needed &middot; '
            f'{marks.count("have")} of {len(order)} held</small></span>'
            + tag + (f' <span class="desc2">{dhtml(r["desc"])}</span>' if r.get("desc") else "") + '</div>'
            + warn + '<div class="flow">'
            + (finished_row_html(sets, hv, height) if sets else row_html("Finished hand", codes_of_order(order), height, "", marks))
            + row_html("Keep", keep_codes, height, "aidx")
            + row_html("Need", need_codes, height, "need aidx")
            + (row_html("Wins with", fin, height, "need aidx") if len(fin) > 1 and not LIVE["strict"] and i - 1 != win_i else "")
            + ("" if LIVE["strict"] else row_html("Discard", codes_of(spare), height, "dropx aidx"))
            + "</div></div>")
    parts.append('</div>')

    return "".join(parts)



# ---------------------------------------------------------------- hand catalogue and Hand finder
_PICS = {}


def _page_num(f):
    import re
    m = re.search(r"\d+", f[2])
    return int(m.group()) if m else 99


def family_order():
    """The book's families in the order they appear in the book."""
    import mj_book
    return sorted(mj_book.FAMILIES, key=_page_num)


def hand_pic(i, height=40):
    """A plain picture of the finished hand (chows, pungs, kongs, pairs), or ''."""
    key = (i, height)
    if key not in _PICS:
        try:
            sm = study_sample(i)
            _PICS[key] = finished_row_html(sm, None, height, plain=True) if sm else ""
        except Exception:
            _PICS[key] = ""
    return _PICS[key]


def playing_pic(name):
    for i, h in enumerate(HANDS):
        if h[0] == name:
            return hand_pic(i, 30)
    return ""


def _pickbtn(name):
    from html import escape
    return (f'<button class="pickbtn" data-n="{escape(name)}" onclick="if(window.pickHand){{pickHand(this);}}" '
            f'title="Tell the game this is the hand you are going for">Play this hand</button>')


def catalogue_html(height=40):
    """With hints off: every hand in the book's own order under the book's family headings. Name and
    picture only; nothing about chances, tiles held or tiles to keep."""
    from html import escape
    key = ("cat", height)
    if key in _PICS:
        return _PICS[key]
    idx = {h[0]: i for i, h in enumerate(HANDS)}
    fams = family_order()
    short = {"windsuits": "Winds/Dragons + Suits", "pungs": "Pungs &amp; Kongs", "allhon": "All Honours"}
    jump = "".join(f'<a onclick="catJump(\'{f[0]}\')">{short.get(f[0], escape(f[1]))}</a>' for f in fams)
    out = [f'<div class="catjump"><span>Jump to:</span>{jump}</div>']
    for f in fams:
        out.append(f'<h2 class="grp cath" id="cat_{f[0]}">{escape(f[1])} <small>&middot; {escape(f[2].replace("-", " to "))}</small></h2>')
        for n in f[4]:
            i = idx.get(n)
            if i is None:
                continue
            pic = hand_pic(i, height) or '<div class="desc">See the book for the picture of this hand.</div>'
            out.append(f'<div class="hand cat"><div class="head"><b>{escape(n)}</b> '
                       f'<small class="pgn"><span class="pb">(</span>p.{HANDS[i][1]}<span class="pb">)</span></small> {_pickbtn(n)}'
                       + (f' <span class="desc2">{dhtml(HANDS[i][4])}</span>' if HANDS[i][4] else '') + f'</div>{pic}</div>')
    _PICS[key] = "".join(out)
    return _PICS[key]


# a small drawing of each family's shape: groups of tiles (D = dragon: R, G, W)
FAM_SHAPES = {
    "runs": "1B2B3B4B5B6B7B8B9B 5C5C5C EE",
    "chows": "1B2B3B 1C2C3C 1O2O3O 4B5B6B 9B9B",
    "pairs": "1B1B 2B2B 3B3B EE SS DRDR 5C5C",
    "winds": "EEE SSS WWW NNN 5B5B",
    "dragons": "DRDRDR DGDGDG DWDW 2B3B4B 7O7O7O",
    "allhon": "1B9B1C9C1O9OESWNDRDGDW",
    "windsuits": "EEE 1B2B3B 4C5C6C 7O8O9O DRDR",
    "onesuit": "1B1B1B2B3B4B5B6B7B8B9B9B9B5B",
    "twosuits": "1B1B 2B2B 3B3B 1C1C 2C2C 3C3C 5O5O",
    "threesuits": "1B2B3B4B5B 1C2C3C4C5C 1O2O3O4O5O",
    "bamboo": "2B2B2B 4B4B4B 6B6B6B 8B8B8B DGDG",
    "circle": "1O1O1O 3O3O3O 5O5O5O 7O7O7O DWDW",
    "character": "2C2C2C 4C4C4C 6C6C6C 8C8C8C DRDR",
    "pungs": "1B1B1B 5C5C5C 9O9O9O EEE DGDG",
}


def _mini(spec):
    import re
    out = []
    for grp in spec.split():
        tiles = []
        for tk in re.findall(r"D[RGW]|[1-9][BCO]|[ESWN]", grp):
            if tk[0] == "D":
                tiles.append(f'<i class="mt d{tk[1]}">{tk[1]}</i>')
            elif tk[0].isdigit():
                tiles.append(f'<i class="mt s{tk[1]}">{tk[0]}</i>')
            else:
                tiles.append(f'<i class="mt w">{tk}</i>')
        out.append(f'<span class="mg">{"".join(tiles)}</span>')
    return f'<div class="mini">{"".join(out)}</div>'


ROUTINE = ("<ol><li>Count your <b>winds and dragons</b>. Four or more: look at Winds, Dragons or All Honours.</li>"
           "<li>Count your <b>pairs</b>. Five or more: look at Pairs.</li>"
           "<li>Find your <b>busiest suit</b>. Nine or more of one suit: One Suit or Runs.</li>"
           "<li>Count your <b>runs of three</b>. Three or more: look at Chows.</li></ol>")


def handfinder_html(height=26):
    """The Hand finder panel: the five-second routine, one card per book family, and (behind each card) that family's hands."""
    from html import escape
    key = ("hf", height)
    if key in _PICS:
        return _PICS[key]
    idx = {h[0]: i for i, h in enumerate(HANDS)}
    cards, details = [], []
    for f in family_order():
        names = [n for n in f[4] if n in idx]
        cards.append(f'<div class="hfc" data-f="{f[0]}" onclick="hfOpen(\'{f[0]}\')"><b>{escape(f[1])}</b>'
                     f'{_mini(FAM_SHAPES.get(f[0], ""))}<div class="hfl">{escape(f[3])}</div>'
                     f'<small>{len(names)} hands &middot; {escape(f[2])}</small></div>')
        rows = []
        for n in names:
            i = idx[n]
            rows.append(f'<div class="hfh"><div class="head"><b>{escape(n)}</b> <small>(p.{HANDS[i][1]})</small> '
                        f'<button class="pickbtn" data-n="{escape(n)}" onclick="hfPlay(this)">Play this hand</button>'
                        f'<button class="infob hfi" aria-label="About this hand" onclick="hfInfo(this)" onmouseenter="hfHov(this,1)" onmouseleave="hfHov(this,0)">i</button>'
                        f'<span class="desc2">{dhtml(HANDS[i][4])}</span></div>'
                        f'{hand_pic(i, height)}</div>')
        details.append(f'<div class="hfd" id="hfd_{f[0]}" style="display:none"><a class="hfback" onclick="hfOpen(\'\')">&larr; All families</a>'
                       f'<h3>{escape(f[1])} <small>({escape(f[2])})</small></h3><div class="hfl">{escape(f[3])}</div>{"".join(rows)}</div>')
    html = (f'<div class="hfhead"><b>Book</b><button class="hfx" onclick="hfClose()" title="Close">&#10005;</button></div>'
            f'<div id="hfmain"><div class="hfr"><b>The five-second routine</b>{ROUTINE}</div>'
            f'<div class="hfg">{"".join(cards)}</div></div>{"".join(details)}')
    _PICS[key] = html
    return html


_FCARD = {}


def family_card_doc():
    """A one-page printable card: the five-second routine and every book family with its shape. Plain colours, little ink."""
    if "d" in _FCARD:
        return _FCARD["d"]
    from html import escape
    idx = {h[0]: i for i, h in enumerate(HANDS)}
    cards = []
    for f in family_order():
        n = len([x for x in f[4] if x in idx])
        cards.append(f'<div class="fc"><b>{escape(f[1])}</b> <small>{escape(f[2])} &middot; {n} hands</small>'
                     f'{_mini(FAM_SHAPES.get(f[0], ""))}<div class="fl">{escape(f[3])}</div></div>')
    css = ("body{font-family:Segoe UI,Arial,sans-serif;color:#111;background:#fff;margin:18px 22px}h1{font-size:22px;margin:0 0 2px}"
           ".sub{color:#555;font-size:12px;margin-bottom:10px}.rt{border:1px solid #999;border-radius:8px;padding:6px 14px;margin-bottom:12px;font-size:13px}"
           ".rt ol{margin:4px 0 2px 18px;padding:0}.rt li{margin:2px 0}.g{display:grid;grid-template-columns:1fr 1fr;gap:8px}"
           ".fc{border:1px solid #999;border-radius:8px;padding:6px 9px;break-inside:avoid}.fc b{font-size:14px}.fc small{color:#555;font-size:11px}"
           ".fl{font-size:12px;color:#222}.mini{display:flex;flex-wrap:wrap;gap:3px;margin:5px 0}.mg{display:inline-flex;gap:1px;padding:2px;border:1px solid #888;border-radius:4px}"
           ".mt{display:inline-block;font-style:normal;width:14px;height:18px;line-height:18px;text-align:center;font-size:10px;font-weight:700;border:1px solid #555;border-radius:2px;background:#fff;color:#111}"
           ".mt.sB{color:#1b7a34}.mt.sC{color:#b3261e}.mt.sO{color:#1a4fa3}.mt.dR{background:#c62828;color:#fff}.mt.dG{background:#2e7d32;color:#fff}"
           ".mt.dW{color:#1a4fa3;box-shadow:inset 0 0 0 1px #1a4fa3}.mt.w{background:#333;color:#fff}.foot{margin-top:8px;font-size:10px;color:#777}"
           "@media print{body{margin:10mm}@page{margin:8mm}}")
    doc = (f'<!doctype html><html><head><meta charset="utf-8"><title>Mah Jong hand families</title><style>{css}</style></head><body>'
           f'<h1>Mah Jong hand families</h1><div class="sub">A quick card for picking a hand. Shapes are examples only.</div>'
           f'<div class="rt"><b>The five-second routine</b>{ROUTINE}</div><div class="g">{"".join(cards)}</div>'
           f'<div class="foot">Mah Jong Trainer by Chris</div></body></html>')
    _FCARD["d"] = doc
    return doc


def families_for(names):
    """Ids of every book family that lists any of these hands."""
    import mj_book
    out = []
    for n in names:
        for fid in mj_book.families_of(n):
            if fid not in out:
                out.append(fid)
    return out


def render_advice(held, results, wind, height, total):
    ui = ui_state(held, results)
    fish, on, mj = fish_parts(results, ui, held)
    bar = (TOOLBAR.replace('<span id="tbt"></span>', f'<span id="tbt">{advice_title(wind)}</span>')
           .replace('<span id="best" title="Click to jump to this hand"></span>', f'<span id="best" title="Click to jump to this hand">{best_parts(results, ui)}</span>')
           .replace('one tile away or complete"></div>', f'one tile away or complete" class="{"on" if on else ""} {"mahjong" if mj else ""}">{fish}</div>')
           .replace('(or press A / L)"></div>', f'(or press A / L)">{wr_inner()}</div>'))
    return (f"<!doctype html><meta charset='utf-8'>{HEAD_META}<style>{ADVICE_CSS}</style>"
            + bar
            + '<div id="adv">' + advice_body(held, results, wind, height, total, ui) + "</div>")

def check_mahjong(hand, exposed, wind_i, claimed_discard=None, banned=()):
    """Is what is on the table a complete winning hand from the book?
    hand = concealed tile codes, exposed = exposed sets, claimed_discard = an
    opponent's live discard being claimed to complete Mah Jong."""
    from collections import Counter

    held_all = np.zeros(34, np.int16)
    for t in list(hand) + list(exposed) + ([claimed_discard] if claimed_discard else []):
        held_all[IDX[t]] += 1
    total = int(held_all.sum())
    res = {"status": "no", "total": total, "all": held_all.copy(), "held": held_all.copy(),
           "matches": [], "closest": [], "notes": [], "claimed_discard": claimed_discard}
    if total < 14:
        res["status"] = "short"
        return res

    # Each kong carries one extra tile: drop one tile per kong to get the 14-tile hand.
    k = total - 14
    fours = [i for i in range(34) if held_all[i] >= 4]
    cands = []
    if k <= len(fours):
        for combo in combinations(fours, k):
            v = held_all.copy()
            for i in combo:
                v[i] -= 1
            cands.append((v, combo))
    if not cands:
        res["status"] = "toomany"
        return res
    held0 = cands[0][0]
    res["held"] = held0

    matches, best = [], []
    for name, page, expo, gen, desc in HANDS:
        T, M, O = build_targets(gen, held0, wind_i)
        if len(T) == 0:
            continue
        hit = None
        for v, reduced in cands:
            for row in np.flatnonzero((T == v[None, :]).all(axis=1)):
                if all(M[row, t] for t in reduced):  # a kong must sit in a pung of the hand
                    hit = int(row)
                    break
            if hit is not None:
                break
        if hit is not None:
            matches.append({"name": name, "page": page, "expo": expo, "desc": desc, "order": O[hit]})
        else:
            deficits = np.maximum(T - held0[None, :], 0).sum(axis=1)
            j = int(deficits.argmin())
            if name not in banned:
                best.append((int(deficits[j]), name, page, desc, O[j]))

    # Hands already won this session are locked: they don't count as a win.
    blocked = [m for m in matches if m["name"] in banned]
    matches = [m for m in matches if m["name"] not in banned]
    res["blocked"] = blocked

    if exposed and any(n not in (3, 4) for n in Counter(exposed).values()):
        res["notes"].append("The sets exposed on the table don't all look like pungs or kongs. House rules "
                            "only let you pick up a discard to make a pung or kong, never a chow.")
    if matches:
        ok = [m for m in matches if not exposed or m["expo"]]
        if ok:
            res["status"], res["matches"] = "yes", ok
            if claimed_discard:
                res["notes"].append(f"The {claimed_discard} was counted as the winning tile claimed from an opponent's discard.")
            elif all(m["name"] in WALL_ONLY for m in ok):
                res["notes"].append("Book rule for this hand: every tile, including the last, must come from "
                                    "the wall, with no picked-up discards. Only you know if that was so.")
        else:
            res["status"], res["matches"] = "exposed", matches
    elif blocked:
        res["status"] = "banned"
    else:
        best.sort(key=lambda b: (b[0], b[1]))
        res["closest"] = [{"name": n, "page": p, "desc": d, "need": dfc, "order": o}
                          for dfc, n, p, d, o in best[:3]]
    return res


def mahjong_html(res, height=64):
    """The result card shown over the advice window when Mah Jong! is clicked."""
    from html import escape

    st = res["status"]
    seen = row_html("Your tiles", codes_of(res["all"]), height)
    notes = "".join(f'<p class="mjnote">{escape(n)}</p>' for n in res["notes"])
    rec = ""
    if res["status"] == "yes":
        rec = ('<span style="color:#7cfc9a;font-weight:600;margin-right:12px">&#10004; Win automatically recorded</span>'
               '<button id="mjundo" onclick="if(window.py_undowin){window.py_undowin(); this.textContent=\'Undone\'; this.disabled=true;}">Undo win</button> ')
    close = f'<div class="mjbtn">{rec}<button onclick="mjHide()">Close</button></div>'
    body = ""
    if st == "short":
        cls, title = "warn", "Not enough tiles to check yet"
        body = (f"<p>I can see {res['total']} tiles in your hand and any recognised claim tile. "
                "A winning hand has 14, so draw or pick up your last tile first, then click "
                "<b>Mah Jong!</b> again.</p>")
    elif st == "toomany":
        cls, title = "warn", "I can't make sense of these tiles"
        body = (f"<p>I can see {res['total']} tiles. That is more than a winning hand (14, plus one extra for "
                "each kong). Check the table and try again.</p>")
    elif st == "yes":
        cls, title = "ok", "&#10004; Yes, that is a valid Mah Jong in the book"
        for m in res["matches"][:3]:
            body += (f'<div class="mjhand"><div class="mjname"><b>{escape(m["name"])}</b> '
                     f'<small>(p.{m["page"]})</small></div><div class="mjdesc">{dhtml(m["desc"])}</div>'
                     + row_html("As in the book", codes_of_order(m["order"]), height) + "</div>")
        body += ("<p>Your tiles match this hand exactly, so it counts as Mah Jong by the book, "
                 "as in the book.</p>")
    elif st == "exposed":
        cls, title = "warn", "The tiles match, but not the way they were played"
        names = ", ".join(escape(m["name"]) for m in res["matches"][:3])
        body = (f"<p>Your tiles make <b>{names}</b>, but the book does not allow exposed sets (made from "
                "a picked-up discard) in that hand. It only counts if every set was made from your own tiles.</p>")
    elif st == "banned":
        cls, title = "warn", "Already won this session"
        names = ", ".join(escape(m["name"]) for m in res.get("blocked", [])[:3])
        body = (f"<p>Your tiles make <b>{names}</b>, but you have already won that hand this session, "
                "so it does not count. You need a different hand.</p>")
    else:
        cls, title = "bad", "&#10008; Not a Mah Jong in the book yet"
        body = "<p>These tiles don't make a complete hand from the book. The closest hands are:</p>"
        for i, c in enumerate(res["closest"]):
            body += (f'<div class="mjhand"><div class="mjname"><b>{escape(c["name"])}</b> '
                     f'<small>(p.{c["page"]}) &middot; {c["need"]} tile{"s" if c["need"] != 1 else ""} away</small></div>'
                     f'<div class="mjdesc">{dhtml(c["desc"])}</div>')
            if i == 0:
                keep, need = split_keep_need(res["held"], c["order"])
                spare = res["held"].copy()  # tiles in hand that this hand doesn't use
                for t in c["order"]:
                    if spare[t] > 0:
                        spare[t] -= 1
                body += (row_html("Finished", codes_of_order(c["order"]), height)
                         + row_html("Keep", keep, height) + row_html("Need", need, height, "need")
                         + row_html("Discard", codes_of(spare), height, "mjdrop"))
            body += "</div>"
    recheck = '<button class="mjre" onclick="if(window.py_mahjong){window.py_mahjong();}">&#8635; Re-check tiles</button>'
    return f'<div id="mjbox" class="{cls}">{recheck}<h2>{title}</h2>{body}{seen}{notes}{close}</div>'


# ---------------------------------------------------------------- win-rate record
WINRATE_FILE = Path(__file__).resolve().with_name("winrate.json")
WR = {"mode": "a", "games": []}  # mode: a = all games, l = last 10; games: [{"when":..,"won":bool}]


def wr_load():
    try:
        d = json.loads(WINRATE_FILE.read_text(encoding="utf-8"))
        WR["mode"] = "l" if d.get("mode") == "l" else "a"
        WR["games"] = [{"when": str(g.get("when", "")), "won": bool(g.get("won")), "u": bool(g.get("u"))} for g in d.get("games", [])]
    except Exception:
        pass


def wr_save():
    try:
        WINRATE_FILE.write_text(json.dumps({"mode": WR["mode"], "games": WR["games"][-5000:]}, indent=1),
                                encoding="utf-8")
    except Exception as e:
        print("Could not save the win rate:", e)


WR_CUR = {"counted": False}  # has the game on screen been counted yet?


def wr_new_game():
    """A new deal has appeared. It is not counted until it is actually played (see wr_count_played)."""
    WR_CUR["counted"] = False


def wr_count_played():
    from datetime import datetime
    if WR_CUR["counted"]:
        return
    WR_CUR["counted"] = True
    WR["games"].append({"when": datetime.now().strftime("%d %b %Y %H:%M"), "won": False, "u": not LIVE.get("aided")})
    wr_save()


def wr_record_win():
    """Returns 'recorded' or 'already'."""
    wr_count_played()
    if WR["games"][-1]["won"]:
        return "already"
    WR["games"][-1]["won"] = True
    wr_save()
    return "recorded"


def wr_undo_win():
    if WR["games"]:
        WR["games"][-1]["won"] = False
        wr_save()


def wr_reset():
    WR["games"] = []
    WR_CUR["counted"] = False
    wr_save()


def wr_set_mode(m):
    WR["mode"] = {"a": "a", "l": "l"}.get(m, "l" if WR["mode"] == "a" else "a")
    wr_save()


def wr_inner():
    g = WR["games"][-10:] if WR["mode"] == "l" else WR["games"]
    n, w = len(g), sum(1 for x in g if x["won"])
    label = "LAST 10" if WR["mode"] == "l" else "ALL GAMES"
    pct = f"{100 * w / n:.0f}%" if n else "--%"
    ug = [x for x in g if x.get("u")]
    un = f" &middot; Hints off: {sum(1 for x in ug if x['won'])} of {len(ug)}" if ug else ""
    return (f"<small>WIN RATE &middot; {label}</small><b>{pct}</b>"
            f"<small>{w} won of {n} game{'s' if n != 1 else ''}{un}</small>")


# ---------------------------------------------------------------- session record
# In the group, a hand can be won only once per session. Hands won this session are locked out of the
# advice (see the "banned" argument of advise/evaluate). The record is saved so a session can be continued
# after a restart, but only within SESSION_HOURS of its last activity.
SESSION_FILE = Path(__file__).resolve().with_name("session.json")
SESSION = {"started": 0.0, "last": 0.0, "won": []}
HAND_NAMES = [h[0] for h in HANDS]


def sess_save():
    try:
        SESSION_FILE.write_text(json.dumps(SESSION, indent=1), encoding="utf-8")
    except Exception as e:
        print("Could not save the session record:", e)


def sess_saved():
    """The session on disk, or None."""
    try:
        d = json.loads(SESSION_FILE.read_text(encoding="utf-8"))
        return {"started": float(d.get("started", 0)), "last": float(d.get("last", 0)),
                "won": [n for n in d.get("won", []) if n in HAND_NAMES]}
    except Exception:
        return None


def sess_valid(d):
    """Can this saved session be continued? It needs at least one won hand and recent activity."""
    return bool(d and d["won"] and 0 <= time.time() - d["last"] <= SESSION_HOURS * 3600)


def _ago(secs):
    m = int(max(secs, 0) // 60)
    if m < 2:
        return "just now"
    if m < 120:
        return f"{m} minutes ago"
    return f"{m // 60} hours ago"


def sess_info():
    """What the opening screen needs to know about a continuable session."""
    d = sess_saved()
    if not sess_valid(d):
        return {"can": False, "label": "", "wins": 0}
    n = len(d["won"])
    return {"can": True, "wins": n,
            "label": "Continue last session"}


def sess_new():
    now = time.time()
    SESSION.update(started=now, last=now, won=[])
    sess_save()


def sess_continue():
    d = sess_saved()
    if sess_valid(d):
        SESSION.update(d)
        SESSION["last"] = time.time()
        sess_save()
    else:
        sess_new()


def sess_touch():
    SESSION["last"] = time.time()
    sess_save()


def sess_add(name):
    if name in HAND_NAMES and name not in SESSION["won"]:
        SESSION["won"].append(name)
        sess_touch()
        return True
    return False


def sess_remove(name):
    if name in SESSION["won"]:
        SESSION["won"].remove(name)
        sess_save()
        return True
    return False


def sess_title_html():
    return f"<small>SESSION WINS &#9662;</small><b>{len(SESSION['won'])}</b>"


def sess_list_html():
    from html import escape
    if not SESSION["won"]:
        return '<div class="sr none">No hands won yet.</div>'
    return "".join(f'<div class="sr"><span>{escape(n)}</span>'
                   f'<a title="Remove from the list" onclick="sessDel({escape(json.dumps(n))})">&#10005;</a></div>'
                   for n in SESSION["won"])


def banned_complete(held, banned, wind_i):
    """Names of locked (already won) hands that the 14 tiles in held complete exactly."""
    out = []
    for name, _page, _expo, gen, _desc in HANDS:
        if name in banned:
            T, _M, _O = build_targets(gen, held, wind_i)
            if len(T) and (T == held[None, :]).all(axis=1).any():
                out.append(name)
    return out


# ---------------------------------------------------------------- page bits
BLANK_TITLE_CHAR = "\u200b"
BAR_COLOUR = "#1e2b22"
HEAD_META = f'<meta name="theme-color" content="{BAR_COLOUR}"><title>Mah Jong</title>'


# ---------------------------------------------------------------- record against the computer players
REC_FILE = Path(__file__).resolve().with_name("record.json")
REC = {}   # skill -> {"played": n, "won": n, "lost": n, "drawn": n}


def rec_load():
    try:
        d = json.loads(REC_FILE.read_text(encoding="utf-8"))
        for k, v in d.items():
            REC[k] = {x: int(v.get(x, 0)) for x in ("played", "won", "lost", "drawn")}
    except Exception:
        pass


def rec_add(skill, outcome):
    """outcome: 'won' (you), 'lost' (a computer player won) or 'drawn'."""
    r = REC.setdefault(skill, {"played": 0, "won": 0, "lost": 0, "drawn": 0})
    r["played"] += 1
    r[outcome] += 1
    try:
        REC_FILE.write_text(json.dumps(REC, indent=1), encoding="utf-8")
    except Exception as e:
        print("Could not save the record:", e)


def rec_reset():
    REC.clear()
    try:
        REC_FILE.write_text("{}", encoding="utf-8")
    except Exception:
        pass


def rec_table_html():
    rows = ""
    for sk in ("Beginner", "Average", "Hard"):
        r = REC.get(sk)
        if not r or not r["played"]:
            continue
        pct = f"{100 * r['won'] / r['played']:.0f}%"
        rows += (f"<tr><td>{sk}</td><td>{r['played']}</td><td>{r['won']}</td><td>{pct}</td>"
                 f"<td>{r['lost']}</td><td>{r['drawn']}</td></tr>")
    if not rows:
        return ""
    return ('<h2>Your record against the computer players</h2><table class="st"><tr><th>Opponents</th><th>Hands played</th>'
            '<th>You won</th><th>Your win rate</th><th>Computer won</th><th>Drawn</th></tr>' + rows + '</table>')


LEARN_FILE = Path(__file__).resolve().with_name("learndata.json")
LEARN_HTML = Path(__file__).resolve().with_name("learn.html")
LD = {"welcome": True, "mode": 0, "games": [], "drills": [], "quiz": {"asked": 0, "right": 0, "wrong": {}},
      "match": {"score": 0, "right": 0, "wrong": 0},
      "fill": {"gaps": 2, "hard": False, "best": 0, "streak": 0, "rounds": 0, "right": 0}}


def ld_reset():
    """Empty the learning record (a new player, or a reset). The Training mode switch is kept."""
    LD.update({"welcome": True, "games": [], "drills": [], "quiz": {"asked": 0, "right": 0, "wrong": {}},
               "match": {"score": 0, "right": 0, "wrong": 0},
               "fill": {"gaps": 2, "hard": False, "best": 0, "streak": 0, "rounds": 0, "right": 0}})


def ld_load():
    try:
        d = json.loads(LEARN_FILE.read_text(encoding="utf-8"))
        LD["mode"] = d.get("mode", 0) if d.get("mode") in (0, 1, 2) else 0
        LD["welcome"] = bool(d.get("welcome", True))
        LD["games"] = list(d.get("games", []))
        LD["drills"] = list(d.get("drills", []))
        q = d.get("quiz", {})
        LD["quiz"] = {"asked": int(q.get("asked", 0)), "right": int(q.get("right", 0)),
                      "wrong": dict(q.get("wrong", {}))}
        m = d.get("match", {})
        LD["match"] = {"score": int(m.get("score", 0)), "right": int(m.get("right", 0)), "wrong": int(m.get("wrong", 0))}
        f = d.get("fill", {})
        LD["fill"] = {"gaps": int(f.get("gaps", 2)) if int(f.get("gaps", 2)) in (2, 3, 4, 6) else 2,
                      "hard": bool(f.get("hard", False)), "best": int(f.get("best", 0)), "streak": int(f.get("streak", 0)),
                      "rounds": int(f.get("rounds", 0)), "right": int(f.get("right", 0))}
    except Exception:
        pass


def ld_save():
    try:
        LEARN_FILE.write_text(json.dumps({"welcome": LD["welcome"], "mode": LD["mode"], "games": LD["games"][-2000:],
                                          "drills": LD["drills"][-2000:], "quiz": LD["quiz"],
                                          "match": LD["match"], "fill": LD["fill"]}),
                              encoding="utf-8")
    except Exception as e:
        print("Could not save the learning record:", e)


def ld_cur():
    return LD["games"][-1] if LD["games"] else None


def ld_new_game(deal, wind, res):
    from datetime import datetime
    if LD["games"] and not LD["games"][-1].get("played", True) and not LD["games"][-1].get("won"):
        LD["games"].pop()   # the last deal was never played (just cycled past), so it is not a game
    LD["games"].append({
        "when": datetime.now().strftime("%d %b %Y %H:%M"), "deal": list(deal), "wind": wind,
        "top": [[r["name"], round(r["p"] * 100, 1)] for r in res[:3]],
        "pick": None, "pick_rank": None, "pick_ms": None, "best_end": None,
        "won": False, "won_hand": None, "disc_total": 0, "disc_match": 0, "played": False})
    ld_save()


def learn_apply():
    LIVE["strict"] = (LD["mode"] == 2 and not LIVE["hints"])


def why_text(held, sets):
    """One short line on how far each group (set or pair) of the hand has got."""
    if not sets:
        return ""
    tmp = held.copy()
    done = part = none = 0
    for tiles, _pg in sets:
        have = 0
        for t in tiles:
            if tmp[t] > 0:
                tmp[t] -= 1
                have += 1
        if have == len(tiles):
            done += 1
        elif have:
            part += 1
        else:
            none += 1
    bits = [f"{done} of {len(sets)} groups complete"]
    if part:
        bits.append(f"{part} part-built")
    if none:
        bits.append(f"{none} not started")
    return "Why: " + ", ".join(bits)


LEARN_CSS = """
#lpage{padding:14px 6px 90px;max-width:1100px;margin:0 auto}
#lpage h1{font-size:24px;margin:6px 0 4px}
#lpage h2{font-size:18px;color:#ffd54a;margin:26px 0 8px;border-bottom:1px solid #3a5443;padding-bottom:4px}
.lsub{color:#b9c9bd;margin:0 0 12px;font-size:15px}
.pkgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(168px,1fr));gap:8px;margin-top:14px}
.pk{background:#2b3d31;color:#eee;border:1px solid #4d6a57;border-radius:8px;padding:8px 10px;text-align:left;font-size:14px;cursor:pointer}
.pk:hover{background:#3b5a46;border-color:#ffd54a}
.pk small{display:block;color:#9fb3a5;font-size:11px}
.btn2{background:#315b83;color:#fff;border:1px solid #75a9df;border-radius:8px;padding:9px 16px;font-size:15px;cursor:pointer;margin:12px 8px 0 0}
.btn2.grey{background:#2b3d31;border-color:#4d6a57}
.timer{font:600 22px Consolas,monospace;color:#ffd54a;margin:6px 0}
.tbar{height:8px;background:#35503f;border-radius:4px;overflow:hidden;margin:4px 0 10px}
.tbar i{display:block;height:100%;width:0;background:#39ff6a}
.card{background:#243629;border-radius:12px;padding:12px 16px;margin:10px 0}
.verdict{font-size:21px;font-weight:700;margin:4px 0}
.good{color:#39ff6a}.ok{color:#ffd54a}.meh{color:#ff9e80}
table.st{border-collapse:collapse;width:100%}
.st td,.st th{padding:6px 10px;border-bottom:1px solid #35503f;text-align:left;font-size:14px;vertical-align:top}
.st th{color:#b9c9bd;font-weight:600}
.st tr.me td{background:#2f4a3a}
.bar{height:10px;background:#35503f;border-radius:5px;overflow:hidden;min-width:80px}
.bar i{display:block;height:100%;background:#39ff6a}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.stat{background:#243629;border-radius:10px;padding:10px 12px}
.stat b{display:block;font-size:24px;color:#39ff6a}
.stat small{color:#aab;font-size:12px}
.qopts{display:flex;flex-wrap:wrap;gap:12px;margin-top:14px}
.qopt{background:#2b3d31;border:2px solid #4d6a57;border-radius:12px;padding:8px 12px;cursor:pointer;color:#eee;font-size:16px}
.qopt:hover{border-color:#ffd54a}
.qopt.right{border-color:#39ff6a;background:#1f5a2e}
.qopt.wrongc{border-color:#ff3b3b;background:#5a2222}
#fb{display:none;margin-top:14px}
.pickbox{border-radius:12px;padding:10px 16px;margin:0 0 12px;background:#243629;border-left:8px solid #ffd54a;font-size:15px}
.pickbox b{color:#fff}
.hand .why{color:#9fd3a8}
"""


WELCOME_CSS = """<style>
.wel{max-width:980px;margin:0 auto;padding:6px 16px 30px;font-family:Segoe UI,Arial,sans-serif;color:#e6eee8}
.wel h1{font-size:30px;margin:10px 0 4px;text-align:center;color:#fff}
.wel .wtag{text-align:center;color:#c5d6c9;font-size:17px;margin:0 0 8px;line-height:1.45}
#startup-message.sm{font-size:clamp(18px,2.6vw,30px);margin:12px 16px 14px}
.wcards{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px;margin:10px 0 6px}
.wcard{background:#243629;border:1px solid #3a5443;border-radius:12px;padding:14px 16px}
.wcard h3{margin:0 0 6px;font-size:18px;color:#ffd54a}
.wcard p{margin:0;font-size:14.5px;line-height:1.55;color:#dbe6de}
.wbtns{text-align:center;margin:16px 0 8px}
.wbtns button{background:#2b3d31;color:#eee;border:1px solid #4d6a57;border-radius:8px;padding:9px 16px;font-size:15px;cursor:pointer;margin:5px 5px}
.wbtns button.main{background:#2e6b3a;border-color:#6fcf7f;font-weight:600}
.wbtns button:hover{filter:brightness(1.2)}
.wsw{display:flex;align-items:center;justify-content:center;gap:10px;margin:14px 0 0;cursor:pointer;user-select:none;font-size:14px;color:#c5d6c9}
.wtrack{width:44px;height:24px;border-radius:12px;background:#555;position:relative;flex:none;transition:background .15s}
.wtrack i{position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%;background:#fff;transition:left .15s}
.wtrack.on{background:#2e9c4a}.wtrack.on i{left:23px}
.wsw b{color:#fff;min-width:28px}
.gcd{text-align:center;color:#c5d6c9;font-size:15px;margin:0 0 14px}
.gcd button,.gfail button{background:#2b3d31;color:#eee;border:1px solid #4d6a57;border-radius:8px;padding:6px 14px;font-size:14px;cursor:pointer;margin:3px 4px}
.gfail{max-width:560px;margin:6px auto 14px;border:1px solid #b45a5a;border-radius:10px;padding:10px 16px;text-align:center;background:#2b1f1f}
.gfail p{margin:4px 0;font-size:15px;color:#f0d6d6}.gfail .fs{font-size:13px;color:#c9b0b0}
.wlink{text-align:center;margin:0 0 16px}
.wlink a{color:#9fd3a8;font-size:14px;cursor:pointer;text-decoration:underline}
</style>"""

def welcome_html(start=False, extra=""):
    js = lambda a: f"if(window.py_learn){{window.py_learn('{a}');}}"
    cards = (
        '<div class="wcards">'
        '<div class="wcard"><h3>&#127920; A real game</h3><p>Play British Mah Jong against three computer players '
        'on this computer. Choose Beginner, Average or Hard. No internet and no other program is needed.</p></div>'
        '<div class="wcard"><h3>&#129504; A coach beside you</h3><p>It shows which of the 60 hands in '
        '<i>The Mah Jong Player\'s Companion</i> your tiles are closest to, which tiles to keep and what to discard. '
        'It never plays a tile for you.</p></div>'
        '<div class="wcard"><h3>&#128200; See yourself improve</h3><p>The <b>Practice</b> menu has drills, quizzes and hand study. '
        '<b>Training mode</b> makes you pick a hand before the advice appears. Your record against each level is kept.</p></div></div>')
    btns = ('<div class="wbtns"><button class="main" onclick="' + js("back") + '">Back to the game</button>'
            "<button onclick=\"openGuide('learn')\">Training guide</button>"
            "<button onclick=\"openGuide('use')\">Guide (how to use the app)</button></div>")
    return (WELCOME_CSS + '<div class="wel"><h1 style="display:none"></h1>'
            '<p class="wtag">An offline British Mah Jong game with a built-in coach, and a practice room for learning the hands.</p>'
            + cards + btns + '</div>')


def page_shell(title, body, script="", hub=False):
    from html import escape
    nav = ('<div class="hubnav">'
           + ('' if hub else '<button class="btn2 grey" onclick="if(window.py_learn){window.py_learn(\'tutor\');}">&larr; Back to the hub</button>')
           + '<button class="btn2 grey" onclick="if(window.py_learn){window.py_learn(\'back\');}">&larr; Back to the game</button></div>')
    return (f"<!doctype html><meta charset='utf-8'>{HEAD_META}"
            f"<style>{ADVICE_CSS}{LEARN_CSS}"
            "#tb,#tbhot,#lp{display:none !important}"
            ".hubnav{position:sticky;top:0;z-index:50;display:flex;gap:8px;flex-wrap:wrap;background:#1e2b22;padding:8px 6px;margin:0 -6px 6px;border-bottom:1px solid #3a5443}"
            ".hubnav .btn2{margin:0}</style>"
            + TOOLBAR.replace('<span id="tbt"></span>', f'<span id="tbt">{escape(title)}</span>')
            + '<div id="lpage">' + nav + f'{body}</div><script>{script}</script>')


def picker_html(fn, hide=()):
    from html import escape
    order = sorted((i for i in range(len(HANDS)) if HANDS[i][0] not in hide), key=lambda i: (HANDS[i][1], HANDS[i][0]))
    btns = "".join(f'<button class="pk" onclick="{fn}({i})">{escape(HANDS[i][0])}<small>book page {HANDS[i][1]}</small></button>'
                   for i in order)
    return f'<div class="pkgrid">{btns}</div>'


TIMER_JS = """
var t0=performance.now(), LIMIT=@@LIMIT@@;
setInterval(function(){var s=(performance.now()-t0)/1000; var e=document.getElementById('tm'); if(e){e.textContent=s.toFixed(0)+' s';}
 var b=document.getElementById('tb2'); if(b&&LIMIT){b.style.width=Math.min(100,100*s/LIMIT)+'%'; if(s>LIMIT){b.style.background='#ff3b3b';}}},200);
function ms(){return Math.round(performance.now()-t0);}
"""


def think_page(held, height=64):
    body = ('<h1>Think first</h1><p class="lsub">Look at your tiles. Which hand would you go for? Click it and the '
            'trainer will show how it sees the same tiles. There is no wrong answer, it is practice for your eye.</p>'
            + '<div class="hand">' + row_html("Your tiles", codes_of(held), height) + '</div>'
            + '<div class="timer">Thinking: <span id="tm">0 s</span></div>'
            + picker_html("pk", SESSION["won"])
            + '<button class="btn2 grey" onclick="if(window.py_learn){window.py_learn(\'reveal\');}">Just show me the answer</button>')
    script = TIMER_JS.replace("@@LIMIT@@", "0") + "function pk(i){if(window.py_pick){window.py_pick(i,ms());}}"
    return page_shell("Think first", body, script)


def pick_banner(name, rank, p, ms_, top_name, top_p):
    from html import escape
    secs = f" You took {ms_ / 1000:.0f} seconds." if ms_ else ""
    me, top = f"<b>{escape(name)}</b>", f"<b>{escape(top_name)}</b>"
    if rank == 1:
        head, cls = f"You chose {me}, and it is the trainer's #1 ({p * 100:.1f}% chance). Spot on.", "good"
    elif rank <= 3:
        head, cls = (f"You chose {me}, which is the trainer's #{rank} ({p * 100:.1f}%). "
                     f"The trainer's #1 is {top} ({top_p * 100:.1f}%)."), "ok"
    elif rank <= 12:
        head, cls = (f"You chose {me}, which ranks #{rank} ({p * 100:.1f}%). "
                     f"The trainer's #1 is {top} ({top_p * 100:.1f}%)."), "ok"
    else:
        head, cls = (f"You chose {me}, which ranks #{rank} ({p * 100:.1f}%), outside the top 12. "
                     f"The trainer's #1 is {top} ({top_p * 100:.1f}%)."), "meh"
    return f'<div class="pickbox {cls}">&#127919; {head}{secs} Compare the two on the cards below.</div>'


def drill_page(deal, n, height=64):
    held = np.zeros(34, np.int16)
    for t in deal:
        held[IDX[t]] += 1
    body = (f'<h1>Practice drill #{n}</h1><p class="lsub">Here are {len(deal)} tiles. Pick the hand you would go for, '
            'as fast as you can. Aim for 15 seconds.</p>'
            + '<div class="hand">' + row_html("Tiles", codes_of(held), height) + '</div>'
            + '<div class="timer">Time: <span id="tm">0 s</span></div><div class="tbar"><i id="tb2"></i></div>'
            + '<div id="chk" style="display:none" class="card">Checking against the trainer...</div>'
            + picker_html("pd")
            + '<button class="btn2 grey" onclick="if(window.py_learn){window.py_learn(\'back\');}">Back to the game</button>')
    script = TIMER_JS.replace("@@LIMIT@@", "15") + (
        "function pd(i){document.getElementById('chk').style.display='block';"
        "if(window.py_drillpick){window.py_drillpick(i,ms());}}")
    return page_shell("Practice drill", body, script)


def drill_result_page(deal, pick_name, rank, p, ms_, res, height=64):
    from html import escape
    held = np.zeros(34, np.int16)
    for t in deal:
        held[IDX[t]] += 1
    top = res[0]
    if rank == 1:
        verdict, cls = "Spot on", "good"
    elif rank <= 3:
        verdict, cls = "Good choice", "ok"
    else:
        verdict, cls = "Worth another look", "meh"
    secs = ms_ / 1000
    speed = "quick" if secs <= 15 else "a bit slow, aim for 15 s"
    rows = ""
    for i, r in enumerate(res[:6], 1):
        me = ' class="me"' if r["name"] == pick_name else ""
        rows += (f'<tr{me}><td>{i}</td><td>{escape(r["name"])}</td><td>p.{r["page"]}</td>'
                 f'<td>{r["p"] * 100:.1f}%</td></tr>')
    if rank > 6:
        rows += f'<tr class="me"><td>{rank}</td><td>{escape(pick_name)}</td><td></td><td>{p * 100:.1f}%</td></tr>'
    order = top.get("order") or []
    tmp = held.copy()
    marks = []
    for t in order:
        if tmp[t] > 0:
            tmp[t] -= 1
            marks.append("have")
        else:
            marks.append("miss")
    body = (f'<h1>Practice result</h1><div class="verdict {cls}">{verdict}: you picked {escape(pick_name)} '
            f'(trainer rank #{rank}) in {secs:.0f} s, {speed}.</div>'
            '<div class="hand">' + row_html("Tiles", codes_of(held), height) + '</div>'
            f'<h2>The trainer\'s #1: {escape(top["name"])} (p.{top["page"]}, {top["p"] * 100:.1f}%)</h2>'
            + f'<div class="lsub">{dhtml(top.get("desc", ""))}</div>'
            + '<div class="hand">' + row_html("Finished hand", codes_of_order(order), height, "", marks) + '</div>'
            + '<p class="lsub">Green = you hold it, red = still needed.</p>'
            + f'<table class="st"><tr><th>#</th><th>Hand</th><th>Page</th><th>Chance</th></tr>{rows}</table>'
            + '<button class="btn2" onclick="if(window.py_learn){window.py_learn(\'drill\');}">Next deal</button>'
            + '<button class="btn2 grey" onclick="if(window.py_learn){window.py_learn(\'back\');}">Back to the game</button>')
    return page_shell("Practice result", body)


# ---- quiz
_QCACHE = {}


def _all_variants(hi):
    if hi not in _QCACHE:
        T, _M, O = build_targets(HANDS[hi][3], np.zeros(34, np.int16), 0)
        _QCACHE[hi] = (T, O)
    return _QCACHE[hi]


def make_quiz():
    """A question built from the book hands: which tile completes a hand, or which hand is this?
    Hands you miss come up more often."""
    import random
    wrong = LD["quiz"]["wrong"]
    weights = [1 + 3 * wrong.get(h[0], 0) for h in HANDS]
    for _ in range(60):
        hi = random.choices(range(len(HANDS)), weights)[0]
        name, page, _expo, gen, desc = HANDS[hi]
        T, _O = _all_variants(hi)
        if not len(T):
            continue
        vec = T[random.randrange(len(T))].astype(np.int16)
        if int(vec.sum()) != 14:
            continue
        if random.random() < 0.5:   # which tile completes it?
            x = random.choice([t for t in range(34) if vec[t] > 0])
            held13 = vec.copy()
            held13[x] -= 1
            T2, _M2, O2 = build_targets(gen, held13, 0)
            v = hand_view(held13, {"_T": T2, "_O": O2})
            if v[2] != 1 or not v[3]:
                continue
            fin = list(v[3])
            correct = random.choice(fin)
            pool = [NAMES[t] for t in range(34) if NAMES[t] not in fin and held13[t] < 4]
            opts = random.sample(pool, 3) + [correct]
            random.shuffle(opts)
            return {"kind": "tile", "hand": name, "page": page, "desc": desc, "tiles": codes_of(held13),
                    "options": opts, "correct": opts.index(correct), "fin": fin}
        else:                         # which hand is this?
            others = [i for i in range(len(HANDS)) if i != hi]
            random.shuffle(others)
            names = []
            for oi in others:
                T3, _M3, _O3 = build_targets(HANDS[oi][3], vec, 0)
                if len(T3) and int(np.maximum(T3 - vec[None, :], 0).sum(axis=1).min()) == 0:
                    continue       # this tile set is also a valid version of that hand
                names.append(HANDS[oi][0])
                if len(names) == 3:
                    break
            if len(names) < 3:
                continue
            opts = names + [name]
            random.shuffle(opts)
            return {"kind": "name", "hand": name, "page": page, "desc": desc, "tiles": codes_of(vec),
                    "options": opts, "correct": opts.index(name), "fin": []}
    return None


def quiz_page(q, height=60):
    from html import escape
    asked, right = LD["quiz"]["asked"], LD["quiz"]["right"]
    pct = f"{100 * right / asked:.0f}%" if asked else "-"
    if q is None:
        body = '<h1>Quiz</h1><p class="lsub">Could not build a question just now. Try again.</p>'
        body += '<button class="btn2" onclick="if(window.py_learn){window.py_learn(\'quiz\');}">Try again</button>'
        return page_shell("Quiz", body)
    if q["kind"] == "tile":
        qtext = (f'You are one tile away from <b>{escape(q["hand"])}</b> (book page {q["page"]}: '
                 f'<i>{dhtml(q["desc"], False)}</i>). Which tile completes it?')
        opts = "".join(f'<button class="qopt" onclick="ans({i})">{tile_html(c, 56)}</button>'
                       for i, c in enumerate(q["options"]))
        good = ("Correct. " if True else "") + "It is completed by " + " or ".join(q["fin"]) + "."
    else:
        qtext = "These 14 tiles make a complete book hand. Which hand is it?"
        opts = "".join(f'<button class="qopt" onclick="ans({i})">{escape(c)}</button>'
                       for i, c in enumerate(q["options"]))
        good = f'It is {q["hand"]} (book page {q["page"]}): {q["desc"]}.'
    body = (f'<h1>Quiz</h1><p class="lsub">Answered so far: {asked}, correct: {pct}. Hands you miss come up more often.</p>'
            f'<div class="card">{qtext}</div>'
            '<div class="hand">' + row_html("Tiles", q["tiles"], height) + '</div>'
            f'<div class="qopts">{opts}</div>'
            f'<div id="fb" class="card"><div class="verdict" id="fbv"></div><div id="fbt">{escape(good)}</div>'
            '<button class="btn2" onclick="if(window.py_learn){window.py_learn(\'quiznext\');}">Next question</button>'
            '<button class="btn2 grey" onclick="if(window.py_learn){window.py_learn(\'back\');}">Back to the game</button></div>')
    script = ("var C=%d,done=false,H=%s;function ans(i){if(done){return;}done=true;"
              "var o=document.querySelectorAll('.qopt');o[C].classList.add('right');"
              "if(i!==C){o[i].classList.add('wrongc');}"
              "var v=document.getElementById('fbv');v.textContent=(i===C)?'Correct!':'Not quite.';"
              "v.className='verdict '+((i===C)?'good':'meh');document.getElementById('fb').style.display='block';"
              "if(window.py_quizans){window.py_quizans(i===C?1:0,H);}}") % (q["correct"], json.dumps(q["hand"]))
    return page_shell("Quiz", body, script)



# ---- hand study
STATS_FILE = Path(__file__).resolve().with_name("handstats.json")
# Ranking worked out from 160 random deals (average chance, share of deals in the top 3 / top 12).
DEFAULT_STATS = {"deals":105,"hands":{"Ordinary Mah Jong":{"avg":0.1009,"top3":0.3714,"top12":0.9524},"Purity":{"avg":0.0173,"top3":0.019,"top12":0.2571},"All Honours":{"avg":0.0266,"top3":0.0857,"top12":0.3143},"Run, Pung & Pair":{"avg":0.0002,"top3":0.0,"top12":0.0},"Gates of Heaven":{"avg":0.0,"top3":0.0,"top12":0.0},"Confused Gates":{"avg":0.0001,"top3":0.0,"top12":0.0},"Wriggly Snake":{"avg":0.0034,"top3":0.0,"top12":0.019},"Hachi Ban":{"avg":0.0016,"top3":0.0,"top12":0.0095},"Guardian Winds":{"avg":0.001,"top3":0.0,"top12":0.0095},"Guardian Dragons":{"avg":0.0005,"top3":0.0,"top12":0.0},"Five Odd Honours":{"avg":0.0135,"top3":0.019,"top12":0.1333},"Wriggly Dragon":{"avg":0.0056,"top3":0.0,"top12":0.0381},"Grand Sequence":{"avg":0.0023,"top3":0.0,"top12":0.0},"Dragon's Gates":{"avg":0.0033,"top3":0.0,"top12":0.0},"Dragon's Tail":{"avg":0.007,"top3":0.0,"top12":0.0571},"Dragon's Teeth":{"avg":0.0023,"top3":0.0,"top12":0.0095},"Greta's Garden":{"avg":0.002,"top3":0.0,"top12":0.0},"Greta's Dragon":{"avg":0.0004,"top3":0.0,"top12":0.0},"Red Lantern":{"avg":0.0011,"top3":0.0,"top12":0.0},"Gertie's Garter":{"avg":0.0022,"top3":0.0,"top12":0.0095},"Yin Yang":{"avg":0.0004,"top3":0.0,"top12":0.0},"Big Robert":{"avg":0.033,"top3":0.019,"top12":0.6381},"Chow Chow":{"avg":0.0013,"top3":0.0,"top12":0.0095},"Little Brother":{"avg":0.0244,"top3":0.0476,"top12":0.3429},"Hovering Angel":{"avg":0.0026,"top3":0.0,"top12":0.019},"Knitting":{"avg":0.0471,"top3":0.0762,"top12":0.7238},"Triple Knitting":{"avg":0.0717,"top3":0.2286,"top12":0.7714},"Sparrow's Sanctuary":{"avg":0.0,"top3":0.0,"top12":0.0},"Heavenly Twins":{"avg":0.0005,"top3":0.0,"top12":0.0},"All Pair":{"avg":0.013,"top3":0.0,"top12":0.2},"All Pair Honours":{"avg":0.0021,"top3":0.0,"top12":0.0286},"Seven Twins":{"avg":0.0821,"top3":0.2857,"top12":0.8952},"All Pair Jade":{"avg":0.0,"top3":0.0,"top12":0.0},"Windy Dragons":{"avg":0.0001,"top3":0.0,"top12":0.0},"Golden Gates":{"avg":0.0001,"top3":0.0,"top12":0.0},"Windy Chow":{"avg":0.017,"top3":0.0286,"top12":0.3048},"Chop Suey":{"avg":0.0005,"top3":0.0,"top12":0.0095},"Chow Mein":{"avg":0.0008,"top3":0.0,"top12":0.0095},"Windfall":{"avg":0.0037,"top3":0.0,"top12":0.019},"Windy Ones":{"avg":0.0002,"top3":0.0,"top12":0.0},"Windy Nines":{"avg":0.0001,"top3":0.0,"top12":0.0},"Windvane":{"avg":0.0007,"top3":0.0,"top12":0.0095},"Three Sisters":{"avg":0.0006,"top3":0.0,"top12":0.0095},"Seven Brothers":{"avg":0.0001,"top3":0.0,"top12":0.0},"Civil War":{"avg":0.0009,"top3":0.0,"top12":0.0095},"Four Blessings":{"avg":0.0004,"top3":0.0,"top12":0.0095},"Dragonfly":{"avg":0.0906,"top3":0.3143,"top12":0.8952},"Dragon's Breath":{"avg":0.0047,"top3":0.0,"top12":0.0667},"Three Great Scholars":{"avg":0.0045,"top3":0.0,"top12":0.0286},"Green Jade":{"avg":0.0066,"top3":0.0,"top12":0.0762},"Red Coral":{"avg":0.0056,"top3":0.0095,"top12":0.0476},"White Opal":{"avg":0.0121,"top3":0.0,"top12":0.1333},"Moon at Bottom of Well":{"avg":0.0005,"top3":0.0,"top12":0.0},"Three Philosophers":{"avg":0.123,"top3":0.5238,"top12":0.9238},"Crazy Chows":{"avg":0.1485,"top3":0.5714,"top12":0.9143},"Little Robert":{"avg":0.0449,"top3":0.0381,"top12":0.6857},"All Pair Ruby Jade":{"avg":0.0003,"top3":0.0,"top12":0.0},"Apple Blossom":{"avg":0.0223,"top3":0.019,"top12":0.3905},"Red Waratah":{"avg":0.0072,"top3":0.0,"top12":0.0857},"Unique Wonder":{"avg":0.0011,"top3":0.0,"top12":0.0},"Sunrise":{"avg":0.0085,"top3":0.0,"top12":0.0667},"Sunset":{"avg":0.009,"top3":0.0,"top12":0.1524},"Numbers in Parallel":{"avg":0.0056,"top3":0.0,"top12":0.0381},"Numbers Doubled":{"avg":0.0198,"top3":0.0095,"top12":0.3048},"Robin":{"avg":0.0857,"top3":0.2381,"top12":0.8286},"All Winds and Dragons":{"avg":0.0026,"top3":0.0,"top12":0.019},"Chinese Odds":{"avg":0.0006,"top3":0.0,"top12":0.0},"Dragonette":{"avg":0.0045,"top3":0.0,"top12":0.019},"Heads and Tails":{"avg":0.001,"top3":0.0,"top12":0.0095},"Imperial Jade":{"avg":0.0008,"top3":0.0,"top12":0.0},"Lillypilly":{"avg":0.006,"top3":0.0,"top12":0.0286},"Lily of the Valley":{"avg":0.0011,"top3":0.0,"top12":0.0},"The Professors":{"avg":0.0296,"top3":0.0952,"top12":0.4095},"Red Lily":{"avg":0.0004,"top3":0.0,"top12":0.0},"Royal Ruby":{"avg":0.0002,"top3":0.0,"top12":0.0},"Ruby Jade":{"avg":0.0035,"top3":0.0,"top12":0.019},"Up You Go":{"avg":0.0,"top3":0.0,"top12":0.0},"Down You Go":{"avg":0.0,"top3":0.0,"top12":0.0},"Dragon's Run":{"avg":0.0032,"top3":0.0,"top12":0.0095},"Odds and Evens":{"avg":0.0027,"top3":0.0,"top12":0.0286},"Blue Mountains":{"avg":0.0019,"top3":0.0,"top12":0.0},"White Elephant":{"avg":0.0003,"top3":0.0,"top12":0.0},"Driven Snow":{"avg":0.0007,"top3":0.0,"top12":0.0},"Dragon's Scales":{"avg":0.0002,"top3":0.0,"top12":0.0}}}

STUDY_GROUPS = ["Runs (one long run of a suit)", "Pairs and twins", "Chows", "Pungs and kongs", "Winds, dragons and mixed"]


def study_sample(i):
    """One example of the finished hand (a list of sets), or None."""
    try:
        sets = next(iter(HANDS[i][3](np.zeros(34, np.int16), 0)))
        return [(tuple(t for t in tl), bool(pg)) for tl, pg in sets if len(tl)]
    except Exception:
        return None


def study_group(sets):
    if not sets:
        return STUDY_GROUPS[4]
    lens = [len(t) for t, _ in sets]
    chows = sum(1 for t, pg in sets if len(t) == 3 and not pg)
    pungs = sum(1 for t, pg in sets if len(t) in (3, 4) and pg)
    pairs = sum(1 for n in lens if n == 2)
    if max(lens) >= 7:
        return STUDY_GROUPS[0]
    if pairs >= 5:
        return STUDY_GROUPS[1]
    if chows >= 3:
        return STUDY_GROUPS[2]
    if pungs >= 3:
        return STUDY_GROUPS[3]
    return STUDY_GROUPS[4]


def stats_load():
    """Your own saved ranking if there is one, otherwise the ready-made one built into this file."""
    try:
        d = json.loads(STATS_FILE.read_text(encoding="utf-8"))
        h = d.setdefault("hands", {})
        for n, v in DEFAULT_STATS["hands"].items():     # hands added since the file was saved
            h.setdefault(n, v)
        return d
    except Exception:
        return DEFAULT_STATS


STATS_JOB = {"on": False, "done": 0, "target": 0, "tot": {}, "t3": {}, "t12": {}}


def stats_job_start(deals=30):
    STATS_JOB.update(on=True, done=0, target=deals, tot={h[0]: 0.0 for h in HANDS},
                     t3={h[0]: 0 for h in HANDS}, t12={h[0]: 0 for h in HANDS})


def stats_job_step(sims=300):
    """One random deal of the background recalculation. Returns True when the whole job is finished."""
    import random
    import io
    import contextlib
    j = STATS_JOB
    deal = random.sample([c for c in NAMES for _ in range(4)], 13)
    got = {}
    with contextlib.redirect_stdout(io.StringIO()):
        advise(deal, "E", 18, sims, len(HANDS), (), on_results=lambda h, r, w, t: got.update(r=r))
    for n, r in enumerate(got.get("r", []), 1):
        j["tot"][r["name"]] += r["p"]
        j["t3"][r["name"]] += n <= 3
        j["t12"][r["name"]] += n <= 12
    j["done"] += 1
    if j["done"] >= j["target"]:
        d = {"deals": j["done"], "hands": {n: {"avg": j["tot"][n] / j["done"], "top3": j["t3"][n] / j["done"],
                                               "top12": j["t12"][n] / j["done"]} for n in j["tot"]}}
        try:
            STATS_FILE.write_text(json.dumps(d), encoding="utf-8")
        except Exception as e:
            print("Could not save the hand statistics:", e)
        j["on"] = False
        return True
    return False


def stats_compute(deals=30, sims=400):
    """Deal random hands and see how often, and how likely, each book hand comes out. Cached in handstats.json."""
    import random
    import io
    import contextlib
    wall = [c for c in NAMES for _ in range(4)]
    tot = {h[0]: 0.0 for h in HANDS}
    top3 = {h[0]: 0 for h in HANDS}
    top12 = {h[0]: 0 for h in HANDS}
    for _ in range(deals):
        deal = random.sample(wall, 13)
        got = {}
        with contextlib.redirect_stdout(io.StringIO()):
            advise(deal, "E", 18, sims, len(HANDS), (), on_results=lambda h, r, w, t: got.update(r=r))
        for n, r in enumerate(got.get("r", []), 1):
            tot[r["name"]] += r["p"]
            if n <= 3:
                top3[r["name"]] += 1
            if n <= 12:
                top12[r["name"]] += 1
    d = {"deals": deals, "hands": {n: {"avg": tot[n] / deals, "top3": top3[n] / deals, "top12": top12[n] / deals}
                                   for n in tot}}
    try:
        STATS_FILE.write_text(json.dumps(d), encoding="utf-8")
    except Exception as e:
        print("Could not save the hand statistics:", e)
    return d


def _mixed_note(desc):
    try:
        import mj_book
        return mj_book.mixed_note(desc)
    except Exception:
        return ""


def study_page(stats, note=""):
    from html import escape
    order = list(range(len(HANDS)))
    samples = {i: study_sample(i) for i in order}

    def card(i, rank=None):
        name, page_, expo, _g, desc = HANDS[i]
        st = stats["hands"].get(name) if stats else None
        badge = ""
        if st:
            badge = (f'<span class="stb">average chance {st["avg"] * 100:.1f}% &middot; '
                     f'in the top 3 for {st["top3"] * 100:.0f}% of deals</span>')
        rk = f'<span class="strk">{rank}</span>' if rank else ""
        wonh = name in SESSION["won"]
        if wonh:
            badge += '<span class="stb" style="color:#ffd54a">Won this session, not allowed again</span>'
        sm = samples[i]
        row = finished_row_html(sm, None, 62, plain=True) if sm else ""
        ex = ' &middot; pungs may be picked up' if expo else ""
        return (f'<div class="card sc{" wonh" if wonh else ""}">{rk}<div class="sh"><b>{escape(name)}</b> <small>(book page {page_}){ex}</small></div>'
                f'<div class="sd">{dhtml(desc)}</div>{_mixed_note(desc)}{badge}{row}</div>')

    body = ('<h1>Hand study</h1><p class="lsub">All 84 hands from <i>The Mah Jong Player\'s Companion</i>, '
            'drawn as finished sets. Where a hand allows any suit or number, one example is shown. '
            'Hands are grouped into the book\'s own families; one that fits two families is listed in both. Tap a hand to open it.</p>')
    body += ('<div class="studybar">'
             '<button class="btn2" onclick="if(window.py_learn){window.py_learn(\'match\');}">Matching game</button>'
             '<button class="btn2" onclick="if(window.py_learn){window.py_learn(\'fill\');}">Complete the hand</button>'
             '<button class="btn2" onclick="if(window.py_learn){window.py_learn(\'quiz\');}">Quiz me on the hands</button>'
             '<button class="btn2 grey" onclick="if(window.py_learn){window.py_learn(\'studycalc\');}">'
             'Recalculate easiest hands (background, 1 to 2 min)</button></div>'
             '<p class="lsub" id="stjob">' + note + '</p>')
    import mj_book
    body += '<input id="famq" placeholder="Search by name..." style="width:100%;max-width:340px;margin:4px 0 6px" oninput="if(window.famFilter){famFilter(this.value);}">'
    body += mj_book.panel_html(sys.modules[__name__], card, stats)
    css = ("<style>.wonh{opacity:.45}.studybar{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 8px}.studybar .btn2{margin:0}.sc{position:relative;padding-left:16px}.backtop{margin:0 0 6px}.sc .sh b{color:#ffd54a;font-size:17px}.sh small{color:#aab}"
           ".sd{font-size:13px;color:#c5d0c8;font-style:italic;margin:2px 0 4px}.stb{display:block;font-size:12px;color:#9fd3a8;margin-bottom:4px}"
           ".strk{position:absolute;right:14px;top:8px;font-size:26px;font-weight:800;color:#39ff6a;opacity:.55}"
           "#lpage h2 small{color:#aab;font-size:13px;font-weight:400}</style>")
    import mj_book as _mb
    return page_shell("Hand study", body, _mb.FAM_JS + "famInit();") + css



def match_page(rounds_done=0):
    """Mini game: join each hand's name to its finished tiles. Ongoing score: +1 right, -1 wrong."""
    import random
    from html import escape
    wrong = LD["quiz"]["wrong"]
    st = stats_load()
    pool = []
    for i in range(len(HANDS)):
        sm = study_sample(i)
        if sm:
            avg = st["hands"].get(HANDS[i][0], {}).get("avg", 0) if st else 0
            pool.append((i, sm, study_group(sm), 1 + 40 * avg + 3 * wrong.get(HANDS[i][0], 0)))
    chosen, groups_used, sigs = [], set(), set()
    random.shuffle(pool)
    for pick in range(4):                  # favour the easy hands and ones you have missed
        cand = [c for c in pool if c[2] not in groups_used and tuple(sorted(t for tl, _ in c[1] for t in tl)) not in sigs
                and c not in chosen] or [c for c in pool if c not in chosen]
        c = random.choices(cand, [x[3] for x in cand])[0]
        chosen.append(c)
        groups_used.add(c[2])
        sigs.add(tuple(sorted(t for tl, _ in c[1] for t in tl)))
    rows = chosen[:]
    random.shuffle(rows)
    nb = "".join(f'<button class="mname" data-i="{c[0]}" onclick="pickName(this)"><b>{escape(HANDS[c[0]][0])}</b>'
                 f'<small>{escape(HANDS[c[0]][4])}</small></button>' for c in chosen)
    rb = "".join(f'<button class="mrow" data-i="{c[0]}" onclick="pickRow(this)">'
                 f'{finished_row_html(c[1], None, 56, plain=True)}</button>' for c in rows)
    mt = LD["match"]
    body = ('<h1>Matching game</h1>'
            '<div id="mscore" class="mscore"></div>'
            '<p class="lsub">Click a hand name, then click the tiles that make that hand. Match all four as fast as you can. '
            'The small line under each name says what the hand needs. Each right match is +1 and each wrong one is -1, '
            'and your score carries on from game to game. Aim to stay at zero or above.</p>'
            '<div class="mnames">' + nb + '</div><div class="mrows">' + rb + '</div>'
            '<div id="mres" class="card" style="display:none"><div class="verdict" id="mv"></div>'
            '<button class="btn2" onclick="if(window.py_learn){window.py_learn(\'matchnext\');}">Next round</button>'
            '<button class="btn2 grey" onclick="if(window.py_learn){window.py_learn(\'study\');}">Back to Hand study</button></div>')
    script = ("var SCORE=%d, RIGHT=%d, WRONG=%d;" % (mt["score"], mt["right"], mt["wrong"])) + """
var sel=null, left=4, miss=0, missBy={}, t0=performance.now();
function showScore(){ var e=document.getElementById('mscore'); e.textContent='Score: '+(SCORE>0?'+':'')+SCORE+'   ('+RIGHT+' right, '+WRONG+' wrong)';
 e.className='mscore '+(SCORE>=0?'pos':'neg'); }
showScore();
function pickName(b){ if(b.classList.contains('done')){return;} document.querySelectorAll('.mname').forEach(function(x){x.classList.remove('sel');}); b.classList.add('sel'); sel=b; }
function pickRow(r){ if(!sel||r.classList.contains('done')){return;}
 if(sel.dataset.i===r.dataset.i){ sel.classList.remove('sel'); sel.classList.add('done'); r.classList.add('done'); sel=null; left--; SCORE++; RIGHT++; showScore();
   if(window.py_mscore){window.py_mscore(1);}
   if(left===0){ var s=((performance.now()-t0)/1000).toFixed(0); document.getElementById('mres').style.display='block';
     document.getElementById('mv').textContent='All matched in '+s+' seconds with '+miss+' mistake'+(miss===1?'':'s')+'.';
     document.querySelectorAll('.mname').forEach(function(x){ if(window.py_quizans){window.py_quizans(missBy[x.dataset.i]?0:1, x.querySelector('b').textContent);} }); } }
 else { miss++; missBy[sel.dataset.i]=1; SCORE--; WRONG++; showScore(); if(window.py_mscore){window.py_mscore(-1);}
   r.classList.add('bad'); setTimeout(function(){r.classList.remove('bad');},500); } }
"""
    css = ("<style>.mscore{font-size:26px;font-weight:800;margin:2px 0 6px}.mscore.pos{color:#39ff6a}.mscore.neg{color:#ff6b6b}"
           ".mnames{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:10px 0}"
           ".mrows{display:flex;flex-direction:column;gap:12px;margin:10px 0}"
           ".mname,.mrow{background:#2b3d31;border:2px solid #4d6a57;border-radius:10px;color:#eee;padding:10px;cursor:pointer;text-align:left}"
           ".mname b{display:block;color:#ffd54a;font-size:17px}.mname small{display:block;color:#c5d0c8;font-size:12px;margin-top:3px}"
           ".mname.sel{border-color:#ffd54a;background:#3b4a2b}.mrow{width:100%;display:flex;justify-content:center;padding:14px 10px}.mrow .fin{margin:0}"
           ".mrow .cap{display:none}.mrow .finrow{flex-wrap:wrap;justify-content:center}"
           ".mname.done,.mrow.done{border-color:#39ff6a;background:#1f5a2e;opacity:.8;cursor:default}"
           ".mrow.bad{border-color:#ff3b3b;animation:shk .4s}@keyframes shk{25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}"
           "@media(max-width:700px){.mnames{grid-template-columns:1fr}}</style>")
    return page_shell("Matching game", body, script) + css



SET_WHY = {"pair": "a pair is two identical tiles", "pung": "a pung is three identical tiles",
           "kong": "a kong is four identical tiles", "chow": "a chow is three numbers in a row in one suit",
           "run": "a run is numbers in a row in one suit", "honours": "honours are winds and dragons",
           "tile": "a single tile", "set": "this set",
           "dragons": "the three dragons, one of each (red, green and white)",
           "winds": "the four winds, one of each (east, south, west and north)"}


def set_label(tiles, pung):
    n = len(tiles)
    if n in (3, 4) and not pung and all(not NAMES[t][0].isdigit() for t in tiles):
        return "dragons" if n == 3 else "winds"
    same = n in (3, 4) and len(set(tiles)) == 1
    if n == 3 and not pung and not same and len({t // 9 for t in tiles if t < 27}) > 1:
        return "mix chow"
    return ("pair" if n == 2 else "kong" if n == 4 and (pung or same) else "pung" if (pung or same) and n == 3
            else "chow" if n == 3 else "run" if n >= 7 else "honours" if n == 5 else "tile" if n == 1 else "set")


def fill_round():
    """Pick a hand from the easiest chow/run hands and honour/pung hands, and take some tiles out of it."""
    import random
    from collections import Counter
    st = stats_load()
    wrong = LD["quiz"]["wrong"]
    k = LD["fill"]["gaps"]
    cands = []
    for i in range(len(HANDS)):
        sm = study_sample(i)
        if sm and sum(len(t) for t, _ in sm) > k + 2:
            g = study_group(sm)
            cands.append((i, sm, g, st["hands"].get(HANDS[i][0], {}).get("avg", 0) if st else 0))
    a = sorted([c for c in cands if c[2] in (STUDY_GROUPS[0], STUDY_GROUPS[2])], key=lambda c: -c[3])[:15]
    b = sorted([c for c in cands if c[2] in (STUDY_GROUPS[3], STUDY_GROUPS[4])], key=lambda c: -c[3])[:5]
    pool = a + b or cands
    i, sm, g, avg = random.choices(pool, [1 + 40 * c[3] + 3 * wrong.get(HANDS[c[0]][0], 0) for c in pool])[0]
    pos = [(si, ti) for si, (tl, _) in enumerate(sm) for ti in range(len(tl))]
    gaps = sorted(random.sample(pos, k))  # left-to-right, so gap 1 is the leftmost and tiles fill in reading order
    removed = [sm[si][0][ti] for si, ti in gaps]
    vis = Counter(sm[si][0][ti] for si, ti in pos if (si, ti) not in gaps)
    acc = set()
    for v in HANDS[i][3](np.zeros(34, np.int16), 0):
        if len(acc) > 400:
            break
        c = Counter(t for tl, _ in v for t in tl)
        if all(c[t] >= n for t, n in vis.items()):
            rest = c - vis
            if sum(rest.values()) == k:
                acc.add(tuple(sorted(rest.elements())))
    acc.add(tuple(sorted(removed)))
    ok_tiles = {t for tup in acc for t in tup}
    cand = []
    for t in set(removed):
        code = NAMES[t]
        if code[0].isdigit():
            n_, su = int(code[0]), code[1]
            cand += [f"{n_}{x}" for x in "BCO" if x != su]
            cand += [f"{m}{su}" for m in (n_ - 1, n_ + 1) if 1 <= m <= 9]
        else:
            cand += [x for x in ("E", "S", "W", "N", "RD", "GD", "WD") if x != code]
    cand = [IDX[c] for c in dict.fromkeys(cand) if c in IDX and IDX[c] not in ok_tiles]
    random.shuffle(cand)
    nd = max(4, k + 2)
    others = [t for t in range(34) if t not in ok_tiles and t not in cand]
    random.shuffle(others)
    distract = (cand + others)[:nd]
    choices = removed + distract
    random.shuffle(choices)
    return {"i": i, "sets": sm, "gaps": gaps, "removed": removed, "acc": sorted(acc), "choices": choices}


def gap_row_html(sets, gaps, height):
    gi = {g: n for n, g in enumerate(gaps)}
    groups = []
    for si, (tiles, pung) in enumerate(sets):
        inner = ""
        for ti, t in enumerate(tiles):
            if (si, ti) in gi:
                inner += f'<span class="tw"><span class="gap" id="slot{gi[(si, ti)]}" style="--h:{height}px"></span></span>'
            else:
                inner += f'<span class="tw">{tile_html(NAMES[t], height)}</span>'
        groups.append(f'<div class="fgrp"><span class="fgl">{set_label(tiles, pung)}</span><div class="fgt">{inner}</div></div>')
    return f'<div class="fin"><div class="finrow">{"".join(groups)}</div></div>'


def fill_page():
    from html import escape
    r = fill_round()
    f, mt = LD["fill"], LD["match"]
    name, page_, expo, _g, desc = HANDS[r["i"]]
    k = len(r["gaps"])
    gb = "".join(f'<button class="opt{" on" if f["gaps"] == n else ""}" onclick="if(window.py_learn){{window.py_learn(\'fg{n}\');}}">{n} gaps</button>'
                 for n in (2, 3, 4, 6))
    lv = "".join(f'<button class="opt{" on" if f["hard"] == h else ""}" onclick="if(window.py_learn){{window.py_learn(\'flv{int(h)}\');}}">{t}</button>'
                 for h, t in ((False, "Easy: hand named"), (True, "Hard: guess the hand")))
    if f["hard"]:
        info = '<div class="fillinfo">Which hand is this? Work it out from the tiles you can see, then fill the gaps.</div>'
    else:
        info = (f'<div class="fillinfo"><b>{escape(name)}</b> <small>(book page {page_})</small><br>'
                f'<small>{dhtml(desc)}</small></div>')
    why = "".join(f'<li>The {set_label(*r["sets"][si])}: {SET_WHY[set_label(*r["sets"][si])]}.</li>'
                  for si in sorted({si for si, _ in r["gaps"]}))
    choice = "".join(f'<button class="ch" data-t="{t}" data-n="{n}" onclick="pickCh(this)">{tile_html(NAMES[t], 60)}</button>'
                     for n, t in enumerate(r["choices"]))
    full = finished_row_html(r["sets"], None, 44, plain=True)
    body = ('<h1>Complete the hand</h1><div id="mscore" class="mscore"></div><div class="fillopts">' + gb + '<span class="sp"></span>' + lv + '</div>'
            '<p class="lsub">Some tiles are missing from a finished hand. Click the right tiles below to fill the gaps. '
            'A right answer is +1 (and +1 more if you are quick), a wrong one is -1, and the score is shared with the Matching game.</p>'
            + info + '<div id="fillrow">' + gap_row_html(r["sets"], r["gaps"], 60) + '</div>'
            '<div class="chrow">' + choice + '</div>'
            '<div class="fillbtns"><button class="btn2 grey" onclick="clearAll()">Clear</button></div>'
            '<div id="mres" class="card" style="display:none"><div class="verdict" id="mv"></div>'
            f'<div class="fillinfo" id="revealname"><b>{escape(name)}</b> <small>(book page {page_})</small></div>'
            f'<ul class="whys">{why}</ul>' + full +
            '<button class="btn2" onclick="if(window.py_learn){window.py_learn(\'fillnext\');}">Next hand</button>'
            '<button class="btn2 grey" onclick="if(window.py_learn){window.py_learn(\'study\');}">Back to Hand study</button></div>')
    import json as _j
    script = (f"var SCORE={mt['score']},RIGHT={mt['right']},WRONG={mt['wrong']},STREAK={f['streak']},BEST={f['best']},K={k},"
              f"ACC={_j.dumps([','.join(map(str, a)) for a in r['acc']])},REM={_j.dumps(sorted(r['removed']))},NAME={_j.dumps(name)};") + """
var slots=[], done=false, t0=performance.now();
for(var i=0;i<K;i++){slots.push(document.getElementById('slot'+i));}
function showScore(){ var e=document.getElementById('mscore'); e.textContent='Score: '+(SCORE>0?'+':'')+SCORE+'   Streak: '+STREAK+' (best '+BEST+')'; e.className='mscore '+(SCORE>=0?'pos':'neg'); }
showScore();
function pickCh(b){ if(done||b.classList.contains('used')){return;}
 for(var i=0;i<K;i++){ if(!slots[i].dataset.t){ slots[i].innerHTML=b.innerHTML; slots[i].dataset.t=b.dataset.t; slots[i].dataset.n=b.dataset.n; slots[i].classList.add('filled'); b.classList.add('used'); break; } }
 for(var j=0;j<K;j++){ slots[j].onclick=unfill; }
 var all=true; for(var m=0;m<K;m++){ if(!slots[m].dataset.t){all=false;} } if(all){check();} }
function unfill(e){ if(done){return;} var s=e.currentTarget; if(!s.dataset.t){return;}
 document.querySelector('.ch[data-n="'+s.dataset.n+'"]').classList.remove('used'); s.innerHTML=''; delete s.dataset.t; delete s.dataset.n; s.classList.remove('filled'); }
function clearAll(){ if(done){return;} slots.forEach(function(s){ if(s.dataset.t){ document.querySelector('.ch[data-n="'+s.dataset.n+'"]').classList.remove('used'); s.innerHTML=''; delete s.dataset.t; delete s.dataset.n; s.classList.remove('filled'); } }); }
function check(){ done=true; var got=slots.map(function(s){return parseInt(s.dataset.t,10);}).sort(function(a,b){return a-b;});
 var ok=ACC.indexOf(got.join(','))>=0; var secs=(performance.now()-t0)/1000; var bonus=(ok&&secs<=6*K)?1:0; var delta=ok?1+bonus:-1;
 var rem=REM.slice(); slots.forEach(function(s){ var t=parseInt(s.dataset.t,10); var k=rem.indexOf(t); var good=ok||k>=0; if(k>=0){rem.splice(k,1);} s.classList.add(good?'ok':'bad'); });
 SCORE+=delta; if(ok){RIGHT++;STREAK++; if(STREAK>BEST){BEST=STREAK;}} else {WRONG++;STREAK=0;} showScore();
 document.getElementById('mres').style.display='block';
 document.getElementById('mv').textContent=(ok?'Correct! +1'+(bonus?' and +1 for speed':''):'Not quite: -1')+' ('+secs.toFixed(0)+' seconds)';
 if(window.py_fill){window.py_fill(delta,ok?1:0,NAME,STREAK);} document.getElementById('mres').scrollIntoView({behavior:'smooth',block:'nearest'}); }
"""
    css = ("<style>.fillopts{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0}.fillopts .sp{flex:1}"
           ".opt{background:#2b3d31;border:1px solid #4d6a57;border-radius:8px;color:#eee;padding:6px 12px;cursor:pointer;font-size:13px}"
           ".opt.on{border-color:#39ff6a;background:#1f5a2e}.fillinfo{text-align:center;margin:10px 0;font-size:16px;color:#ffd54a}"
           ".fillinfo small{color:#c5d0c8;font-size:13px;font-style:italic}#fillrow{background:#243629;border:1px solid #3d5a47;border-radius:12px;padding:12px;margin:8px 0}"
           ".gap{display:inline-flex;width:calc(var(--h)*.76);height:var(--h);border:2px dashed #ffd54a;border-radius:8px;background:#1d2a21;cursor:pointer;box-sizing:border-box;align-items:center;justify-content:center}"
           ".gap.filled{border:2px solid #9fd3a8;background:none}.gap .t{margin:0}.gap.ok{border:3px solid #39ff6a}.gap.bad{border:3px solid #ff3b3b}"
           ".chrow{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:12px 0}.ch{background:#2b3d31;border:2px solid #4d6a57;border-radius:10px;padding:6px;cursor:pointer}"
           ".ch:hover{border-color:#ffd54a}.ch.used{opacity:.25;cursor:default}.fillbtns{text-align:center}.whys{color:#c5d0c8;font-size:14px}</style>")
    if not f["hard"]:
        css = css.replace("</style>", "#revealname{display:none}</style>")
    return page_shell("Complete the hand", body, script) + css


# ---- progress & review
def progress_page():
    from collections import Counter
    from html import escape
    g, d, qz = [x for x in LD["games"] if x.get("played", True) or x.get("won")], LD["drills"], LD["quiz"]

    def avg(xs):
        return sum(xs) / len(xs) if xs else None

    def stat(label, value, sub=""):
        return f'<div class="stat"><small>{label}</small><b>{value}</b><small>{sub}</small></div>'

    def bar(pct):
        return f'<div class="bar"><i style="width:{max(0, min(100, pct)):.0f}%"></i></div>'

    played = len(g)
    wins = sum(1 for x in g if x.get("won"))
    last10 = g[-10:]
    w10 = sum(1 for x in last10 if x.get("won"))
    picks = [x for x in g if x.get("pick")]
    t1 = sum(1 for x in picks if x.get("pick_rank") == 1)
    t3 = sum(1 for x in picks if (x.get("pick_rank") or 99) <= 3)
    pms = [x["pick_ms"] / 1000 for x in picks if x.get("pick_ms")]
    dt = sum(x.get("disc_total", 0) for x in g)
    dm = sum(x.get("disc_match", 0) for x in g)
    mt = LD["match"]
    cards = [stat("Games played", played), stat("Games won", wins, f"{100 * wins / played:.0f}% of all games" if played else ""),
             stat("Last 10 games", f"{w10} won", f"{100 * w10 / len(last10):.0f}%" if last10 else "")]
    if picks:
        cards += [stat("Picked the trainer's #1", f"{100 * t1 / len(picks):.0f}%", f"{t1} of {len(picks)} picks"),
                  stat("Picked a top-3 hand", f"{100 * t3 / len(picks):.0f}%", f"{t3} of {len(picks)} picks")]
    if pms:
        trend = ""
        if len(pms) >= 6:
            a, b = avg(pms[:5]), avg(pms[-5:])
            trend = f"first 5: {a:.0f} s, latest 5: {b:.0f} s"
        cards.append(stat("Average time to choose", f"{avg(pms):.0f} s", trend))
    if mt["right"] + mt["wrong"]:
        cards.append(stat("Matching game score", f'{mt["score"]:+d}', f'{mt["right"]} right, {mt["wrong"]} wrong'))
    ft = LD["fill"]
    if ft["rounds"]:
        cards.append(stat("Complete the hand", f'{100 * ft["right"] / ft["rounds"]:.0f}% right',
                          f'{ft["right"]} of {ft["rounds"]} rounds, best streak {ft["best"]}'))
    if dt:
        cards.append(stat("Discards matching the trainer", f"{100 * dm / dt:.0f}%", f"{dm} of {dt} (best-effort count)"))
    body = '<h1>Progress and review</h1>' + '<div class="stats">' + "".join(cards) + '</div>' + rec_table_html()

    # drills
    if d:
        dr1 = sum(1 for x in d if x.get("rank") == 1)
        dr3 = sum(1 for x in d if (x.get("rank") or 99) <= 3)
        dms = [x["ms"] / 1000 for x in d if x.get("ms")]
        dtrend = ""
        if len(dms) >= 6:
            dtrend = f"first 5: {avg(dms[:5]):.0f} s, latest 5: {avg(dms[-5:]):.0f} s"
        body += ('<h2>Practice drills</h2><div class="stats">'
                 + stat("Drills done", len(d)) + stat("Picked the #1", f"{100 * dr1 / len(d):.0f}%")
                 + stat("Picked a top-3", f"{100 * dr3 / len(d):.0f}%")
                 + stat("Average time", f"{avg(dms):.0f} s" if dms else "-", dtrend) + '</div>')
    # quiz
    if qz["asked"]:
        hard = sorted(((n, c) for n, c in qz["wrong"].items() if c > 0), key=lambda x: -x[1])[:5]
        hard_html = "".join(f'<tr><td>{escape(n)}</td><td>{c}</td></tr>' for n, c in hard)
        body += ('<h2>Quizzes</h2><div class="stats">'
                 + stat("Questions answered", qz["asked"])
                 + stat("Correct", f"{100 * qz['right'] / qz['asked']:.0f}%") + '</div>')
        if hard_html:
            body += ('<p class="lsub">Hands you miss most (they come up more often):</p>'
                     f'<table class="st"><tr><th>Hand</th><th>Misses</th></tr>{hard_html}</table>')
    # wins by hand, and win rate by commitment
    won_hands = Counter(x["won_hand"] for x in g if x.get("won") and x.get("won_hand"))
    if won_hands:
        mx = max(won_hands.values())
        rows = "".join(f'<tr><td>{escape(n)}</td><td>{c}</td><td>{bar(100 * c / mx)}</td></tr>'
                       for n, c in won_hands.most_common(10))
        body += f'<h2>Wins by hand</h2><table class="st"><tr><th>Hand</th><th>Wins</th><th></th></tr>{rows}</table>'
    if picks:
        top3g = [x for x in picks if (x.get("pick_rank") or 99) <= 3]
        othg = [x for x in picks if (x.get("pick_rank") or 99) > 3]
        def wr(xs):
            return f"{100 * sum(1 for x in xs if x.get('won')) / len(xs):.0f}% of {len(xs)}" if xs else "-"
        body += ('<h2>Does choosing well help?</h2><table class="st"><tr><th>When your pick was</th><th>Win rate</th></tr>'
                 f'<tr><td>a trainer top-3 hand</td><td>{wr(top3g)}</td></tr>'
                 f'<tr><td>anything else</td><td>{wr(othg)}</td></tr></table>')
    # recent games
    rows = ""
    for x in reversed(g[-15:]):
        top = x["top"][0] if x.get("top") else None
        topt = f'{escape(top[0])} ({top[1]}%)' if top else "-"
        pk = (f'{escape(x["pick"])} (#{x["pick_rank"]})' if x.get("pick") else "-")
        res = (f'<span class="good">Won: {escape(x.get("won_hand") or "")}</span>' if x.get("won") else "No win")
        dsc = f'{x.get("disc_match", 0)}/{x.get("disc_total", 0)}' if x.get("disc_total") else "-"
        rows += (f'<tr><td>{escape(x.get("when", ""))}</td><td>{topt}</td><td>{pk}</td>'
                 f'<td>{escape(x.get("best_end") or "-")}</td><td>{res}</td><td>{dsc}</td></tr>')
    body += ('<h2>Recent games</h2>'
             + ('<table class="st"><tr><th>When</th><th>Trainer #1 at the deal</th><th>Your pick</th>'
                '<th>Best hand at the end</th><th>Result</th><th>Discards matched</th></tr>' + rows + '</table>'
                if rows else '<p class="lsub">No games recorded yet. Play a game, or try a practice drill.</p>'))
    body += ('<button class="btn2" onclick="if(window.py_learn){window.py_learn(\'drill\');}">Practice drill</button>'
             '<button class="btn2" onclick="if(window.py_learn){window.py_learn(\'quiz\');}">Quiz</button>'
             '<button class="btn2 grey" onclick="if(window.py_learn){window.py_learn(\'back\');}">Back to the game</button>'
             '<p class="lsub" style="margin-top:28px">Start again from zero? This clears the win rate shown in the menu bar and the list of recent games.</p>'
             '<button class="btn2 grey" id="rstb" onclick="var b=this;if(b.dataset.s===\'1\'){if(window.py_learn){window.py_learn(\'reset\');}}else{b.dataset.s=\'1\';b.textContent=\'Click again to confirm the reset\';b.style.background=\'#7a2b2b\';setTimeout(function(){b.dataset.s=\'\';b.textContent=\'Reset win rate and game history\';b.style.background=\'\';},5000);}">Reset win rate and game history</button>')
    return page_shell("Progress and review", body)


INTRO_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>&#8203;</title>
<meta name="theme-color" content="#0f4a31">
<style>
:root{--w:min(10.5vw,58px);--h:calc(var(--w)*1.36);--gold:#e8c66a;--felt:#0f4a31}
*{box-sizing:border-box;margin:0;-webkit-tap-highlight-color:transparent}
html,body{height:100%;overflow:hidden;background:#1e2b22;font-family:Georgia,"Times New Roman",serif}
#stage{position:fixed;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6vh;cursor:pointer;
 background:radial-gradient(ellipse at 50% 38%,#238657 0%,var(--felt) 55%,#06210f 100%);
 padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom);transition:opacity .8s}
#row{display:flex;gap:1.2vw}
.tile{width:var(--w);height:var(--h);perspective:700px}
.inner{position:relative;width:100%;height:100%;transform-style:preserve-3d;transform:rotateY(180deg)}
.face,.back{position:absolute;inset:0;border-radius:12%;backface-visibility:hidden;-webkit-backface-visibility:hidden;
 box-shadow:0 calc(var(--w)*.1) 0 #167a4b,0 calc(var(--w)*.2) calc(var(--w)*.22) rgba(0,0,0,.5)}
.face{background:linear-gradient(160deg,#fffef6,#ece2c2);border:1px solid #cdc299;overflow:hidden}
.back{transform:rotateY(180deg);background:linear-gradient(160deg,#2db374,#188454);border:1px solid #0f6a40}
.back::after{content:"";position:absolute;inset:14%;border:1px solid rgba(255,255,255,.35);border-radius:10%}
.dot{position:absolute;width:27%;aspect-ratio:1;border-radius:50%;transform:translate(-50%,-50%);
 background:radial-gradient(circle at 35% 30%,rgba(255,255,255,.75),var(--c) 45%)}
.bar{position:absolute;width:15%;height:34%;border-radius:35%;transform:translate(-50%,-50%);
 background:linear-gradient(90deg,#0c6b3a,#34b870,#0c6b3a)}
.ch{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;
 font-size:calc(var(--w)*.62);line-height:1;font-weight:700;color:var(--c);font-family:"Hiragino Mincho ProN","Noto Serif CJK SC","Songti SC","SimSun",serif}
.ch small{font-size:.6em;color:#222}
#title{text-align:center;font-weight:700;line-height:1.1;opacity:0;transform:translateY(14px) scale(.96);transition:opacity 1.2s,transform 1.2s}
#title span{display:block;background:linear-gradient(100deg,#b8892e,#fbe9a6,#b8892e,#fbe9a6,#b8892e);background-size:300% 100%;
 -webkit-background-clip:text;background-clip:text;color:transparent;animation:shimmer 4s linear infinite}
#title .t1{font-size:clamp(34px,11vw,76px);letter-spacing:.14em;text-indent:.14em}
#title .t2{font-size:clamp(20px,6.5vw,44px);letter-spacing:.42em;text-indent:.42em;margin-top:.15em}
#title.show{opacity:1;transform:none}
#credit{position:absolute;bottom:calc(env(safe-area-inset-bottom) + 20px);left:0;right:0;text-align:center;font-size:13px;letter-spacing:.22em;color:#f4ecd0}
#credit i{font-style:normal;opacity:0;transition:opacity .35s}
#credit i.on{opacity:.85}
@keyframes shimmer{to{background-position:-300% 0}}
#go{color:#f4ecd0;font-size:clamp(15px,4.2vw,20px);letter-spacing:.08em;opacity:0;transition:opacity 1s;min-height:1.4em;text-align:center}
#go.show{opacity:1}
#go button{font:inherit;font-size:clamp(15px,3.8vw,19px);margin:6px 8px;padding:10px 22px;border-radius:24px;
 border:1px solid rgba(244,236,208,.6);background:rgba(0,0,0,.3);color:#f4ecd0;cursor:pointer}
.split{display:inline-flex;align-items:stretch;margin:4px 8px;border:1px solid rgba(244,236,208,.6);border-radius:24px;overflow:hidden;background:rgba(0,0,0,.3)}
.split button{margin:0 !important;border:0 !important;border-radius:0 !important;background:none !important;padding:9px 18px !important;font-size:clamp(14px,3.4vw,17px) !important}
.split i{width:1px;background:rgba(244,236,208,.6)}
#go button.pri{background:#e8c66a;color:#1c2a20;border-color:#e8c66a;font-weight:700}
#go button:hover{filter:brightness(1.15)}
@keyframes pulse{50%{opacity:.45}}
#skip,#quit{position:absolute;top:calc(env(safe-area-inset-top) + 12px);padding:10px 16px;border-radius:20px;
 border:1px solid rgba(244,236,208,.45);background:rgba(0,0,0,.25);color:#f4ecd0;font:inherit;font-size:15px;cursor:pointer}
#skip{right:14px}#quit{left:14px;font-size:13px;padding:8px 14px;opacity:.75}
@media (prefers-reduced-motion:reduce){#title span{animation:none}#go.show{animation:none}}
</style>
</head>
<body>
<div id="stage">
  <div id="row"></div>
  <h1 id="title"><span class="t1">MAH JONG</span></h1>
  <p id="go"></p>
  <p id="credit" aria-label="by Chris"></p>
</div>
<script>
var SESS=@@SESS@@;
var row=document.getElementById('row'), stage=document.getElementById('stage');
var title=document.getElementById('title'), go=document.getElementById('go');
var timers=[], ready=false, finished=false, animDone=false, autoGo=false;

function dots(list){return list.map(function(d){return '<i class="dot" style="left:'+d[0]+'%;top:'+d[1]+'%;--c:'+d[2]+'"></i>'}).join('')}
function bars(list){return list.map(function(d){return '<i class="bar" style="left:'+d[0]+'%;top:'+d[1]+'%"></i>'}).join('')}
var R='#c4261b',G='#157a46',B='#1d5fa8';
var faces=[
 '<div class="ch" style="--c:'+R+'">中</div>',
 dots([[28,22,B],[50,50,R],[72,78,G]]),
 bars([[33,28],[67,28],[33,72],[67,72]]),
 '<div class="ch" style="--c:'+G+'">發</div>',
 dots([[28,25,B],[72,25,R],[50,50,G],[28,75,R],[72,75,B]]),
 bars([[50,28],[50,72]]),
 '<div class="ch" style="--c:'+R+'"><small>五</small>萬</div>',
 dots([[50,50,R]])
];
var tiles=faces.map(function(f){
  var t=document.createElement('div'); t.className='tile';
  t.innerHTML='<div class="inner"><div class="face">'+f+'</div><div class="back"></div></div>';
  row.appendChild(t); return t;
});
function rnd(a,b){return a+Math.random()*(b-a)}
function later(fn,ms){timers.push(setTimeout(fn,ms))}
function inner(t){return t.firstChild}

function mkBtn(label,cls,fn){
  var b=document.createElement('button'); b.type='button'; b.className=cls; b.textContent=label;
  b.addEventListener('click',function(e){e.stopPropagation(); fn(b);}); return b;
}
function updateGo(){
  if(!animDone){return;}
  if(!ready){
    ready=true; go.textContent='';
    if(SESS.can){go.appendChild(mkBtn(SESS.label,'pri',function(){finish('continue');}));}
    go.appendChild(mkBtn('Start a new session',SESS.can?'':'pri',function(b){
      if(!SESS.can||b.dataset.s==='1'){finish('new'); return;}
      b.dataset.s='1';
      b.textContent='Click again to confirm: clears '+SESS.wins+' won hand'+(SESS.wins===1?'':'s');
      setTimeout(function(){b.dataset.s=''; b.textContent='Start a new session';},5000);
    }));
    go.classList.add('show');
  }
  if(autoGo){finish(SESS.can?'continue':'new');}
}

function play(){
  var far=Math.max(innerWidth,innerHeight);
  tiles.forEach(function(t,i){
    var dx=rnd(-0.6,0.6)*innerWidth, spin=(Math.random()<.5?-1:1)*rnd(540,900);
    t.animate([
      {transform:'translate('+dx+'px,'+(-far)+'px) rotate('+spin+'deg)',opacity:0,easing:'cubic-bezier(.5,0,.9,.6)'},
      {transform:'translate('+dx*.12+'px,0) rotate('+spin*.1+'deg)',opacity:1,offset:.42,easing:'cubic-bezier(.2,.7,.4,1)'},
      {transform:'translate('+dx*.05+'px,-48px) rotate('+(-spin*.05)+'deg)',offset:.58,easing:'cubic-bezier(.6,0,.9,.6)'},
      {transform:'translate(0,0) rotate(-7deg)',offset:.74,easing:'ease-out'},
      {transform:'translate(0,-12px) rotate(4deg)',offset:.86,easing:'ease-in'},
      {transform:'none',opacity:1}
    ],{duration:1600,delay:i*130,fill:'backwards'});
  });
  var flipAt=7*130+1600+100;
  later(function(){
    tiles.forEach(function(t,i){
      inner(t).animate([{transform:'rotateY(180deg)'},{transform:'rotateY(0deg)'}],
        {duration:650,delay:i*90,easing:'ease-in-out',fill:'forwards'});
    });
  },flipAt);
  var waveAt=flipAt+7*90+650;
  later(function(){
    tiles.forEach(function(t,i){
      t.animate([{transform:'translateY(0)'},{transform:'translateY(-14px)'},{transform:'translateY(0)'}],
        {duration:600,delay:i*70,easing:'ease-in-out'});
    });
    title.classList.add('show');
  },waveAt);
  var credit=document.getElementById('credit');
  credit.innerHTML='by Chris'.split('').map(function(c){return '<i>'+(c===' '?'&nbsp;':c)+'</i>'}).join('');
  var letters=credit.children;
  later(function(){
    for(var k=0;k<letters.length;k++){(function(k){later(function(){letters[k].classList.add('on')},k*150)})(k)}
  },waveAt+900);
  later(function(){animDone=true; updateGo();},waveAt+900+8*150+400);
}

// A click while the animation is still playing jumps straight to the finished title.
function jumpEnd(){
  if(animDone){return;}
  timers.forEach(clearTimeout); timers=[];
  document.getAnimations().forEach(function(a){
    if(a.animationName===undefined&&a.transitionProperty===undefined){a.cancel();}});
  tiles.forEach(function(t){inner(t).style.transform='rotateY(0deg)';});
  title.classList.add('show');
  var L=document.getElementById('credit').children;
  for(var k=0;k<L.length;k++){L[k].classList.add('on');}
  animDone=true; updateGo();
}
function finish(choice){
  if(finished){return;} finished=true;
  timers.forEach(clearTimeout);
  stage.style.opacity=0;
  setTimeout(function(){
    stage.style.display='none';
    if(window.py_intro_go){window.py_intro_go(choice||'new');}
  },800);
}
function activate(){
  if(finished){return;}
  if(!animDone){jumpEnd(); return;}
  if(ready&&!SESS.can){finish('new');}   // with a saved session on offer, only the buttons (or Enter) choose
}
stage.addEventListener('click',activate);
document.addEventListener('keydown',function(e){
  if(e.key!=='Enter'||(e.target&&e.target.tagName==='BUTTON')){return;}
  if(!animDone){jumpEnd(); return;}
  if(ready){finish(SESS.can?'continue':'new');}
});
play();
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tiles", nargs="*")
    ap.add_argument("--wind", choices=list(WIND_IDX))
    ap.add_argument("--draws", type=int, default=18)
    ap.add_argument("--sims", type=int, default=3000)
    ap.add_argument("--top", type=int, default=12)
    ap.add_argument("--tile-height", type=int, default=72, help="height of the tile pictures in the advice list")
    ap.add_argument("--replace", action="store_true", help="used after an update: take over from a copy that is still closing")
    ap.add_argument("--keep-console", action="store_true", help="keep the command window visible (for troubleshooting)")
    args = ap.parse_args()
    if args.tiles:
        codes = [t.upper() for t in args.tiles]
        bad = [c for c in codes if c not in IDX]
        if bad:
            sys.exit(f"Unknown tile codes: {bad}")
        advise(codes, args.wind or "E", args.draws, args.sims, args.top, ())
        return
    try:
        import mj_app
        mj_app.run(sys.modules[__name__], WEB, args)
    except Exception:
        if _os.name == "nt":
            try:
                import ctypes
                h = ctypes.windll.kernel32.GetConsoleWindow()
                if h:
                    ctypes.windll.user32.ShowWindow(h, 5)   # show the command window so the error can be read
            except Exception:
                pass
        raise


if __name__ == "__main__":
    main()
