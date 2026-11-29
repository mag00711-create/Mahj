# Browser test for the Mah Jong game engine: runs the same advice code the desktop game uses and times it.
import sys, time, io, contextlib, importlib

def now():
    return time.perf_counter()

def run(game_dir, sims=1000):
    out = []
    sys.path.insert(0, game_dir)
    t0 = now()
    import numpy as np
    t_np = now() - t0
    t0 = now()
    import Trainer
    t_imp = now() - t0
    import mj_engine as E
    E.init(Trainer)
    t0 = now()
    E.load_table(game_dir + "/handtable.npz")
    t_tab = now() - t0
    out.append(("numpy import", t_np))
    out.append(("game code import", t_imp))
    out.append(("hand table load", t_tab))
    hands = [
        ("Sample hand 1", "2B 9B 3C 4C 5C 7O 8O 9O E E S RD GD"),
        ("Sample hand 2", "1B 1B 2B 3B 4B 5B 6B 7B 8B 9B 9B RD RD"),
        ("Sample hand 3", "1C 2C 3C 4O 5O 6O 7B 8B 9B E E E S"),
    ]
    for label, tiles in hands:
        buf = io.StringIO()
        t0 = now()
        with contextlib.redirect_stdout(buf):
            Trainer.advise([t.upper() for t in tiles.split()], "E", 18, sims, 5, ())
        out.append((label + " advice (%d sims)" % sims, now() - t0))
    first = buf.getvalue().strip().splitlines()[:3]
    return out, first
