# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""
mj_app.py - the table game: connects the rules (mj_engine.py), the screen (mj_page.py / mj_web.py)
and the coach (Trainer.py).  Started by Trainer.py (run()).

Threads: the web server (answers the page's clicks), the GAME thread (plays the hands, pauses for the
person, waits between computer moves), the ADVICE thread (works out the coach's ranking in the background,
so the table never freezes), and the main thread (practice pages, buttons, quitting).
"""
import json
import os
from webshim import queue
import webshim
import sys
from webshim import threading
from collections import Counter
from webshim import time
from pathlib import Path

import numpy as np

import mj_engine as E
import mj_online
import mj_tutor as TU_
import mj_page
import mj_update
import mj_web

BASE = Path(__file__).resolve().parent
SETTINGS_FILE = BASE / "settings.json"


# ---------------------------------------------------------------- the error log (Menu > Error log)
class ErrLog:
    """A small text file that records, about every 10 seconds, how busy the computer is, plus every error and stall.
    Each line is written to disk at once, so after a crash the lead-up is still there. The last 3 sessions are kept."""
    MAX = 300000

    def __init__(self, base):
        self.path = base / "mj_error_log.txt"
        self.lock = threading.Lock()
        self.app = None
        self.edge = ""
        self.edge_t = 0.0
        self.last_cpu = (0, 0, 0)
        self.last_pt = (time.time(), time.process_time())
        self.hi_mem = 0
        try:
            old2, old1, old0 = (self.path.with_name("mj_error_log.2.txt"), self.path.with_name("mj_error_log.1.txt"), self.path)
            if old1.exists():
                old1.replace(old2)
            if old0.exists():
                old0.replace(old1)
        except Exception:
            pass
        self.write("START", "Mah Jong started. Python " + sys.version.split()[0] + " " + sys.platform)

    def write(self, kind, text):
        try:
            with self.lock:
                with open(self.path, "a", encoding="utf-8") as f:
                    f.write(time.strftime("%Y-%m-%d %H:%M:%S") + " | " + kind + " | " + str(text).replace("\n", " / ")[:600] + "\n")
                    f.flush()
                    os.fsync(f.fileno()) if kind in ("ERROR", "STALL", "LAG", "STOP") else None
            if self.path.stat().st_size > self.MAX:
                self.trim()
        except Exception:
            pass

    def trim(self):
        try:
            with self.lock:
                t = self.path.read_text(encoding="utf-8", errors="replace").splitlines()
                self.path.write_text("\n".join(t[len(t) // 2:]) + "\n", encoding="utf-8")
        except Exception:
            pass

    # --- measurements (all optional: a failure just leaves that item out)
    def mem(self):
        try:
            if os.name == "nt":
                import ctypes

                class MS(ctypes.Structure):
                    _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "ae")]
                m = MS()
                m.l = ctypes.sizeof(m)
                ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
                return int(m.load), int(m.ap // 1048576)
            d = {}
            for ln in open("/proc/meminfo"):
                k, v = ln.split(":")
                d[k] = int(v.split()[0])
            return int(100 - 100 * d["MemAvailable"] / d["MemTotal"]), d["MemAvailable"] // 1024
        except Exception:
            return None, None

    def proc_mb(self):
        try:
            if os.name == "nt":
                import ctypes
                from ctypes import wintypes

                class PM(ctypes.Structure):
                    _fields_ = [("cb", wintypes.DWORD), ("pf", wintypes.DWORD)] + [(n, ctypes.c_size_t) for n in ("peak", "ws", "a", "b", "c", "d", "pf2", "peakpf")]
                p = PM()
                p.cb = ctypes.sizeof(p)
                k = ctypes.windll.kernel32
                k.GetCurrentProcess.restype = ctypes.c_void_p
                ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(PM), wintypes.DWORD]
                ctypes.windll.psapi.GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(p), p.cb)
                return int(p.ws // 1048576)
            for ln in open("/proc/self/status"):
                if ln.startswith("VmRSS"):
                    return int(ln.split()[1]) // 1024
        except Exception:
            return None

    def cpu_total(self):
        """Whole-computer CPU use since the last call, in percent (Windows only)."""
        try:
            if os.name != "nt":
                return None
            import ctypes
            i, k, u = ctypes.c_ulonglong(), ctypes.c_ulonglong(), ctypes.c_ulonglong()
            ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(i), ctypes.byref(k), ctypes.byref(u))
            cur = (i.value, k.value, u.value)
            di, dk, du = (cur[n] - self.last_cpu[n] for n in range(3))
            self.last_cpu = cur
            tot = dk + du
            return int(100 * (tot - di) / tot) if tot > 0 else None
        except Exception:
            return None

    def edge_mb(self):
        """Edge (the game window) memory, looked up once a minute."""
        if os.name != "nt" or time.time() - self.edge_t < 60:
            return self.edge
        self.edge_t = time.time()
        try:
            import subprocess
            r = subprocess.run(["tasklist", "/fi", "imagename eq msedge.exe", "/fo", "csv", "/nh"], capture_output=True, text=True,
                               timeout=8, creationflags=0x08000000)
            tot = 0
            for ln in r.stdout.splitlines():
                p = [x.strip('"') for x in ln.split('","')]
                if len(p) >= 5:
                    tot += int("".join(ch for ch in p[4] if ch.isdigit()) or 0)
            self.edge = "%d MB" % (tot // 1024) if tot else ""
        except Exception:
            self.edge = ""
        return self.edge

    def heartbeat(self):
        app = self.app
        now, pt = time.time(), time.process_time()
        pc = int(100 * (pt - self.last_pt[1]) / max(now - self.last_pt[0], 0.1))
        self.last_pt = (now, pt)
        load, free = self.mem()
        if load:
            self.hi_mem = max(self.hi_mem, load)
        bits = ["mem %s%% (free %s MB)" % (load, free), "game %s MB" % self.proc_mb(), "game CPU %d%%" % pc]
        c = self.cpu_total()
        if c is not None:
            bits.append("PC CPU %d%%" % c)
        e = self.edge_mb()
        if e:
            bits.append("window " + e)
        try:
            g = app.g
            bits.append("phase %s hand %s wall %s" % (app.phase, getattr(g, "hand_no", "?"), g.wall_left() if app.phase == "play" else "-"))
            bits.append("calc %s" % (("RUNNING %ds %s" % (now - app.calc_t0, app.calc_kind)) if app.calc else "idle"))
            bits.append("turn %s" % getattr(app, "turn_no", 0))
        except Exception:
            pass
        self.write("ok", " | ".join(bits))
        return load

    def text(self):
        try:
            out = []
            for p in (self.path, self.path.with_name("mj_error_log.1.txt"), self.path.with_name("mj_error_log.2.txt")):
                if p.exists():
                    out.append("=== " + p.name + (" (this session)" if p == self.path else " (an earlier session)") + " ===")
                    ln = p.read_text(encoding="utf-8", errors="replace").splitlines()
                    out += ln[::-1][:400]
            return "\n".join(out) if out else "The log is empty."
        except Exception as ex:
            return "Could not read the log: " + str(ex)


class _ErrTee:
    """Anything the program prints to its error output is copied into the error log."""
    def __init__(self, log, old):
        self.log, self.old, self.buf = log, old, ""

    def write(self, s):
        try:
            if self.old:
                self.old.write(s)
        except Exception:
            pass
        try:
            self.buf += s
            while "\n" in self.buf:
                ln, self.buf = self.buf.split("\n", 1)
                if ln.strip():
                    self.log.write("ERROR", ln)
        except Exception:
            pass

    def flush(self):
        try:
            if self.old:
                self.old.flush()
        except Exception:
            pass
WL = "ESWN"


class App:
    def __init__(self, T, web, args):
        self.T, self.web, self.args = T, web, args
        self.TU = TU_
        E.init(T)
        E.load_table()
        self.set = {"skill": "Average", "pace": 3, "autosort": 1, "hint": 1, "autolock": 0, "anim": 1, "oneclick": 1, "light": 0, "undo": 0, "goulash": 1, "gchow": 1, "automj": 0}
        try:
            d = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            if d.get("skill") in E.SKILLS:
                self.set["skill"] = d["skill"]
            if int(d.get("pace", 2)) in (0, 1, 2, 3, 4):
                self.set["pace"] = int(d["pace"])
            self.set["autosort"] = 1 if d.get("autosort", 1) else 0
            self.set["hint"] = (1 if d.get("hint", 0) else 0) if d.get("aids2") else 1
            self.set["autolock"] = 1 if d.get("autolock", 0) else 0
            self.set["automj"] = 1 if d.get("automj", 0) else 0
            self.set["anim"] = 1 if d.get("anim", 1) else 0
            self.set["oneclick"] = 1
            self.set["light"] = 0          # Light mode always starts off; it is never remembered
            self.set["undo"] = 1 if d.get("undo", 0) else 0
            self.set["goulash"] = 1 if d.get("goulash", 1) else 0
            self.set["gchow"] = 1 if d.get("gchow", 1) else 0
        except Exception:
            pass
        self.plan = {}
        self.view = "intro"
        self.hold = set()
        self.act = queue.Queue()
        self.quit = False
        self.newhand = False
        self.undoable = False
        self.swap = None
        self.swapnote = None
        self.away, self.famglow = None, []
        self.pick_order = []
        self.slow_n, self.slow_no, self.slow_offer = 0, False, False
        self.elog = ErrLog(BASE)
        self.elog.app = self
        try:
            sys.stderr = _ErrTee(self.elog, sys.stderr)
            sys.excepthook = lambda t, v, tb: self.elog.write("ERROR", "".join(__import__("traceback").format_exception(t, v, tb)))
            threading.excepthook = lambda ar: self.elog.write("ERROR", "thread %s: %r" % (getattr(ar.thread, "name", "?"), ar.exc_value))
        except Exception:
            pass
        pass
        self.phase = "idle"
        self.waiting = None
        self.claim = None
        self.kongs = []
        self.say = {}
        self.last = None
        self.msg = ""
        self.logs = []
        self.busy = ""
        self.layout = None
        self.result_view = None
        self.hint = []
        self.hint_sig = None
        self.calc = False                   # the advice engine is still working on the current tiles
        self.calc_t0 = 0.0
        self.calc_ema = {"new": 12000.0, "refresh": 3000.0}
        self.calc_kind = "refresh"
        self.mj_win = None
        self.canwin = False
        self.autoplay = False
        self.adv = {"res": None, "wind": "E", "held": None, "best": None, "win": None, "prev_full": None, "prev_spare": None}
        self.last_push = {"body": "", "bar": None, "status": ""}
        self.jobs = set()
        self.joblock = threading.Lock()
        self.jobev = threading.Event()
        self.advlock = threading.RLock()
        self.cancel = False
        self.running = ""
        self.adv_msg = ""
        self.adv_ready = threading.Event()
        self.snap_new = None
        self.think = {"active": False}
        self.role = None                   # None (own table, possibly hosting), or "guest" (playing at someone else's table)
        self.guest = None
        self.meta, self.ready_me = None, False
        self.demo = False
        self.gchat = []
        self.lobby, self.lobby_msg = "choose", ""
        self.lobby_on = False
        self.gthread = None
        self.hub = mj_online.Hub(self)
        try:
            self.hub.myface = self.TU.avatar_get(self.hub.name)
        except Exception:
            pass
        self.g = E.Game(self.hub, self.set["skill"])
        # flags for the main thread
        self.f = {"quit": False, "mj": False, "rank": False, "undo": False, "wr": None, "learn": None, "pick": None,
                  "dpick": None, "qans": None, "swap": None, "intro": None, "introquit": False}
        self.sess_q, self.fill_q, self.mscore_q = [], [], []
        self.drill = {"deal": None, "n": 0}
        self.quiz = {"q": None}
        self.study_open = False
        self.last_prog = 0.0
        self.register()

    # ------------------------------------------------------------ settings and handlers
    def h_learn(self, a="", *x):
        """Practice-page buttons. 'Back to the game' is acted on at once (it must never wait behind a slow
        calculation or another click); everything else is queued for the main loop."""
        a = str(a)
        if a in ("siam_play", "siam_learn", "siam_online", "siam_tour"):
            self.act.put(("siam", a))
            return
        if a == "siam_back" and self.siam is not None:
            import mj_siam_app
            mj_siam_app.show_page(self)
            return
        if a == "back":
            self.study_open = False
            self.f["learn"] = None
            try:
                self.go_back()
                return
            except Exception:
                pass
        self.f["learn"] = a

    def tours_for_cur(self):
        nm = ""
        try:
            nm = self.TU.players_get()["cur"] or ""
        except Exception:
            pass
        d = (self.set.get("tours") or {}).get(nm, {})
        return {"name": nm, "n": int(d.get("n", 0)), "s": int(d.get("s", 0))}

    def tour_mark(self, kind, act):
        """kind 'n' (classic) or 's' (Siamese); act 'done' (seen it) or 'never' (don't show again)"""
        nm = self.tours_for_cur()["name"]
        if not nm or kind not in ("n", "s"):
            return
        t = self.set.setdefault("tours", {})
        t.setdefault(nm, {})[kind] = 1 if act == "done" else 2
        self.save_settings()

    def save_settings(self):
        try:
            SETTINGS_FILE.write_text(json.dumps(dict(self.set, aids2=1)), encoding="utf-8")
        except Exception:
            pass

    def register(self):
        w = self.web
        ex = w.expose_function

        def flag(k):
            return lambda *a: self.f.__setitem__(k, True)

        ex("ready", lambda *a: self.push_all())
        self.upd = mj_update.Updater()
        ex("upd_scan", lambda *a: self.upd.scan())
        self.upd_prompted = False
        ex("fullscreen", lambda *x: mj_web.press_f11())
        ex("upd_auto", lambda *a: self.upd_auto())
        ex("upd_remove", lambda v="", *a: self.upd.remove(v))
        ex("upd_apply", lambda v="", *a: self.upd_apply(v))
        ex("newhand", lambda *a: self.h_newhand())
        ex("autoplay", lambda *a: self.h_autoplay())
        ex("undo", lambda *a: self.act.put(("undo",)))
        ex("catalog", lambda *a: self.T.catalogue_html(40))
        ex("slowno", lambda *a: self.h_slowno())
        ex("report", lambda *a: self.h_report())
        ex("logtext", lambda *a: self.h_logtext())
        ex("logexport", lambda *a: self.h_logexport())
        ex("handfinder", lambda *a: self.T.handfinder_html(30))
        ex("target", lambda n="", *a: self.set_target(n))
        ex("discard", lambda c="", *a: self.act.put(("discard", 34 if c == "JK" else self.T.IDX[c])) if (c in self.T.IDX or c == "JK") else None)
        ex("kong", lambda c="", *a: self.act.put(("kong", self.T.IDX[c])) if c in self.T.IDX else None)
        ex("claim", lambda k="pass", *a: self.act.put(("claim", str(k))))
        ex("next", lambda g=None, *a: self.act.put(("next", g)))
        ex("swap", lambda names=None, *a: self.act.put(("swap", list(names or []))))
        ex("swapok", lambda *a: self.act.put(("swapok",)))
        ex("theme", lambda tid="plum", *a: self.set_theme(tid))
        ex("resetnames", lambda *a: self.reset_names())
        ex("pause", self.h_pause)
        ex("setting", self.h_setting)
        ex("layout", self.h_layout)
        ex("mjclose", lambda *a: self.hold.discard("mj"))
        ex("mahjong", flag("mj"))
        ex("quit", flag("quit"))
        ex("restart", lambda *x: threading.Timer(0.3, self._restart_prog).start())
        ex("rerank", flag("rank"))
        ex("undowin", flag("undo"))
        ex("vclose", lambda *a: None)
        ex("wrmode", lambda v="t", *a: self.f.__setitem__("wr", str(v)))
        ex("intro_go", lambda c="new", *a: self.f.__setitem__("intro", str(c)))
        ex("intro_quit", flag("introquit"))
        ex("learn", self.h_learn)
        ex("tutor_save", lambda d=None, *x: self.TU.save(d))
        ex("tutor_book", lambda *x: self.TU.book(self.T))
        ex("tutor_play", lambda *x: self.f.__setitem__("tutor_play", True))
        ex("tutor_show", lambda *x: self.f.__setitem__("tutor_show", True))
        ex("tour", lambda k=None, a=None, *x: (self.tour_mark(k, a), self.emit()))
        ex("players", lambda *x: self.TU.players_get())
        ex("setplayer", lambda n="", ad=0, *x: self.set_player(n, ad))
        ex("avatar", lambda n="", v=0, *x: self.set_avatar(n, v))
        ex("tutor_reset", lambda w="lessons", *x: self.TU.reset(self.T, "all" if w == "all" else "lessons"))
        ex("pick", lambda i=0, ms=0, *x: self.f.__setitem__("pick", (int(i), int(ms))))
        ex("drillpick", lambda i=0, ms=0, *x: self.f.__setitem__("dpick", (int(i), int(ms))))
        ex("quizans", lambda ok=0, h="", *x: self.f.__setitem__("qans", (int(ok), str(h))))
        ex("fill", lambda d=0, ok=0, h="", st=0, *x: self.fill_q.append((int(d), int(ok), str(h), int(st))))
        ex("mscore", lambda d=0, *x: self.mscore_q.append(int(d)))
        ex("sess", lambda a="", n="", *x: self.sess_q.append((str(a), str(n))))
        ex("swapwin", lambda n="", *x: self.f.__setitem__("swap", str(n)))
        ex("net", self.h_net)
        self.siam = None
        ex("siam", lambda *a: __import__("mj_siam_app").handle(self, *a))

    def h_pause(self, v=True, *a):
        if v:
            self.hold.add("user")
        else:
            self.hold.discard("user")
        self.emit()

    def h_setting(self, k="", v=0, *a):
        if k == "skill" and v in E.SKILLS:
            self.set["skill"] = v
        elif k == "pace" and int(v) in (0, 1, 2, 3, 4):
            self.set["pace"] = int(v)
        elif k in ("autosort", "hint", "autolock", "anim", "oneclick", "light", "undo", "goulash", "gchow", "automj"):
            old = self.set.get(k)
            self.set[k] = 1 if int(v) else 0
            if k in ("hint", "autolock") and old != self.set[k]:
                if self.role == "guest" and self.guest:
                    self.guest.send_set()
                else:
                    self.hub.own_setting(k, self.set[k])
            if k in ("hint", "autolock", "oneclick", "undo", "goulash", "gchow", "automj"):
                self.emit()
            if k in ("hint", "autolock") and old != self.set[k]:
                try:
                    self.job("refresh")
                except Exception:
                    pass
        self.save_settings()

    def h_layout(self, d=None, *a):
        if isinstance(d, dict):
            self.layout = d

    # ------------------------------------------------------------ small helpers
    def chk(self):
        if self.quit:
            raise E.Quit
        if self.newhand:
            if self.phase == "play":
                raise E.Restart
            self.newhand = False

    def sleep_check(self, s=0.05):
        self.chk()
        time.sleep(s)

    def wait(self, sec):
        end = time.time() + sec
        last = time.time()
        while True:
            self.chk()
            now = time.time()
            if self.hold:
                end += now - last
            elif now >= end:
                return
            last = now
            time.sleep(0.02)

    def get_action(self):
        while True:
            self.chk()
            if self.role == "guest":
                if threading.current_thread() is self.gthread:
                    time.sleep(0.1)         # a guest's own game thread has nothing to do: the host runs the game
                    continue
                if self.guest is None or self.guest.dead:
                    raise E.Quit
            if self.mj_win:
                return ("mj",)
            if self.demo and self.role != "guest":
                return ("demo",)
            try:
                a = self.act.get(timeout=0.1)
            except queue.Empty:
                continue
            if self.hold and a[0] != "next":
                continue
            return a

    def poss(self, p):
        return "your" if p == 0 else self.g.names[p] + "'s"

    def wind_letter(self):
        return WL[(0 - self.g.dealer) % 4]

    # ------------------------------------------------------------ the state sent to the page
    def state(self):
        T, g = self.T, self.g
        N = T.NAMES + ["JK"]
        try:
            hand = [N[t] for t in sorted(g.conc[0])]
            sets = [[{"t": [N[t] for t in s["tiles"]], "k": s["kind"], "c": bool(s["conc"])} for s in g.sets[p]] for p in range(4)]
            disc = [[[N[t], bool(c)] for t, c in g.disc[p]] for p in range(4)]
            conc = [len(g.conc[p]) + 0 for p in range(4)]
        except Exception:
            hand, sets, disc, conc = [], [[] for _ in range(4)], [[] for _ in range(4)], [0] * 4
        drawn = None
        if self.phase == "play" and g.turn == 0 and g.drawn is not None:
            drawn = N[g.drawn]
        st = {
            "undo": self.undoable, "ver": self._version(), "opts": dict(self.set, learned=self._learned(), hint=1 if self.aids_on() else 0), "me": (g.names[0] if self.online_any() else (self.TU.players_get()["cur"] or "You")), "needname": not self.TU.players_get()["cur"], "tours": self.tours_for_cur(), "playing": self.playing_info(), "slow": bool(self.slow_offer and not self.set.get("light")), "famglow": (self.famglow if self.aids_on() else []), "shared": self.TU.shared_exists(), "ver": self._version(), "tmode": int(T.LD["mode"]), "phase": self.phase, "busy": self.busy, "paused": "user" in self.hold,
            "hand_no": g.hand_no, "wall": max(g.wall_left(), 0) if g.wall else 0, "dealer": g.dealer, "turn": g.turn,
            "winds": [WL[(p - g.dealer) % 4] for p in range(4)], "fish": self.fish_list(), "names": g.names, "faces": g.faces,
            "conc": conc, "hand": hand, "drawn": drawn, "sets": sets, "disc": disc,
            "last": self.last, "cev": getattr(self, "cev", None), "claim": self.claim, "kongs": [N[t] for t in self.kongs] if self.waiting == "discard" else [], "turnNo": getattr(self, "turn_no", 0), "swap": self.swap, "swapnote": self.swapnote, "theme": getattr(self.web, "theme_id", "classic"),
            "canDiscard": bool(self.waiting == "discard" and not self.hold), "waiting": self.waiting,
            "canwin": self.canwin, "auto": bool(self.autoplay), "hands": 1 if (self.adv.get("res") and g is not None and self.adv.get("hand_no") == g.hand_no) else 0, "say": {str(k): v for k, v in self.say.items()}, "msg": self.msg or ((self.meta or {}).get("wait", "") if self.role == "guest" else ""), "hint": (self.hint if (self.aids_on() and not self.calc and self.hint_sig == g.vec(0).astype(np.int16).tobytes()) else []), "think": 1 if (self.calc and self.aids_on() and self.phase == "play") else 0, "thinkms": int(self.calc_ema.get(self.calc_kind, 3000)),
            "plan": self.plan if (self.set["autolock"] or self.set["autosort"]) else {}, "strict": bool(self.T.LIVE["strict"]),
            "layout": self.layout, "result": self.result_view if self.phase == "over" else None,
        }
        st["say"] = {int(k): v for k, v in self.say.items()}
        st["online"] = self.online_info()
        st["seatinfo"] = self.seat_info()
        st["chat"] = self.chat_lines()
        return st

    def emit(self):
        if self.view != "game":
            return
        try:
            self.web.evaluate("(a)=>window.S_update(a)", self.state())
        except Exception as e:
            print("emit problem:", e)

    def push_all(self):
        self.emit()
        lp = self.last_push
        self.push_bar(*(lp["bar"] or (None, False, "", False, False)), title=self.T.advice_title(self.wind_letter()))
        if lp["body"]:
            self.web.evaluate("h=>{var a=document.getElementById('adv'); if(a&&a.__h!==h){a.__h=h;a.innerHTML=h;}}", lp["body"])
        self.web.evaluate("t=>{var a=document.getElementById('advstat'); if(a){a.textContent=t;}}", lp["status"])

    def clear_bar(self, msg=""):
        """Blank the top-left Best now / fishing boxes at once (game over, or a new deal still being worked out)."""
        try:
            self.web.evaluate("m=>{var y=document.getElementById('best');if(y){y.innerHTML=m;}var z=document.getElementById('fish');if(z){z.innerHTML='';z.classList.remove('on','mahjong');}}", msg)
        except Exception:
            pass

    def push_bar(self, best=None, flash=False, fish="", on=False, mahjong=False, title=None):
        T = self.T
        try:
            self.web.evaluate(
                "([w,b,f,hb,fi,on,mj,md,hn,st,sl,ti]) => { var x=document.getElementById('wr'); if(x){x.innerHTML=w;}"
                " var sa=document.getElementById('sesst'); if(sa){sa.innerHTML=st;}"
                " var sb=document.getElementById('sessl'); if(sb){sb.innerHTML=sl;}"
                " if(ti!==null){var tt=document.getElementById('tbt'); if(tt){tt.innerHTML=ti;}}"
                " var sw=document.getElementById('lpsw'); if(sw){sw.classList.toggle('on',md!=='0');}"
                " var hd=document.getElementById('lphide'); if(hd){hd.classList.toggle('on',md==='2'); hd.classList.toggle('dis',md==='0');}"
                " var hh=document.getElementById('lphint'); if(hh){hh.classList.toggle('on',hn);}"
                " if(hb){var y=document.getElementById('best'); if(y){y.innerHTML=b;"
                " if(f){y.classList.remove('flash'); void y.offsetWidth; y.classList.add('flash');}}"
                " var z=document.getElementById('fish'); if(z){z.innerHTML=fi; z.classList.toggle('on',on); z.classList.toggle('mahjong',mj); if(window.fitFish){fitFish();}} } }",
                [T.wr_inner(), best or "", flash, best is not None, fish, on, mahjong, str(T.LD["mode"]),
                 bool(T.LIVE["hints"]), T.sess_title_html(), T.sess_list_html(), title])
        except Exception:
            pass

    # ------------------------------------------------------------ pages
    def game_html(self):
        T = self.T
        bar = T.TOOLBAR.replace('<span id="tbt"></span>', f'<span id="tbt">{T.advice_title(self.wind_letter())}</span>')
        bar = bar.replace('<div id="tbctl"></div>', '<div id="tbctl"><div id="ctl" style="display:contents"></div></div>')
        bar = bar.replace('<button id="tbfull"', '<button id="tbupd" title="Check for game updates, or go back to an earlier version">Updates</button><button id="tbfull"', 1)
        f1 = "document.body.style.paddingTop=(tb.offsetHeight+4)+'px';document.documentElement.style.setProperty('--tbh',tb.offsetHeight+'px');"
        f2 = "return tb.offsetHeight+(g?g.offsetHeight:0);"
        assert f1 in bar and f2 in bar
        bar = bar.replace(f1, "if(window.__pushBody){window.__pushBody();}")
        bar = bar.replace(f2, "return (g?g.offsetHeight:0);")
        import mj_tour
        return ("<!doctype html><meta charset='utf-8'>" + T.HEAD_META + "<style>" + T.ADVICE_CSS + mj_page.GAME_CSS + mj_tour.TOUR_CSS + "</style>"
                + bar + mj_page.GAME_BODY + "<script>" + mj_tour.TOUR_JS + mj_page.GAME_JS.replace("@@NAMES@@", json.dumps(T.NAMES + ["JK"])) + "</script>")

    def go_game(self, ready=False, siamset=False, tour=False):
        self.view = "game"
        self.hold.discard("view")
        h = self.game_html()
        if ready:
            extra = "sessionStorage.setItem('mjsb','1');sessionStorage.setItem('mjmenu','1');" if siamset else ""
            h = h.replace("var STARTSTEP=", "try{sessionStorage.setItem('mjstep','ready');" + extra + "}catch(e){}var STARTSTEP=", 1)
        if tour:
            h = h.replace("var STARTSTEP=", "try{sessionStorage.setItem('mjtour','1');}catch(e){}var STARTSTEP=", 1)
        self.web.set_content(h)

    def siam_session(self, mode):
        """Siamese from the Ready to play screen; the Menu button there brings us back here."""
        import mj_siam_app
        try:
            mj_siam_app.run(self, mode in ("siam_learn", "siam_tour"), mode == "siam_online", mode == "siam_tour")
        finally:
            self.siam = None
            self.siam_online = False
            self.lobby_on = False
            try:
                if self.guest:
                    self.guest.close()
                self.guest = None
                self.role = None
                self.hub.finish()
            except Exception:
                pass
            self.f["siam_go"] = False
        if not (self.quit or self.f["quit"]):
            self.go_game(ready=True)

    def show_page(self, html):
        self.view = "other"
        self.hold.add("view")
        self.web.set_content(html)

    # ------------------------------------------------------------ the engine's hooks (game thread)
    def log(self, m):
        self.logs.append(m)
        self.logs = self.logs[-30:]

    def banned(self):
        return [] if self.online_any() else list(self.T.SESSION["won"])

    def aids_on(self):
        if self.role == "guest":
            return bool(self.set["hint"]) and not (self.guest and self.guest.noaids)
        return bool(self.set["hint"]) and not self.hub.noaids

    def online_any(self):
        return self.role == "guest" or self.hub.online()

    def rec_add(self, *a):
        if not self.online_any() and not self.autoplay:
            self.T.rec_add(*a)

    def auto_win(self):
        return self.aids_on()      # Hints on: a finished hand is declared for you; off: press Mah Jong

    def set_canwin(self, v):
        self.canwin = bool(v)
        self.emit()

    def tt(self):
        """Seconds one computer player's whole turn takes (draw + throw + gap): Turbo, Fast, Normal (3 players in ~1.5 s), Relaxed, Slow."""
        return {0: 0.08, 1: 0.22, 2: 0.4, 3: 0.8, 4: 1.4}.get(int(self.set["pace"]), 0.5)

    def anim_secs(self):
        """Length of the draw animation (kept in step with animMs() in the page); 0 when it is off or on Turbo."""
        if not self.set.get("anim", 1):
            return 0.0
        return {0: 0.0, 1: 0.1, 2: 0.15, 3: 0.3, 4: 0.5}.get(int(self.set["pace"]), 0.19)

    def disc_secs(self):
        """Time the discard-over-the-wall-box animation needs (kept in step with the page); 0 when animations are off or Turbo."""
        if not self.set.get("anim", 1) or int(self.set["pace"]) == 0:
            return 0.0
        return self.tt() * 0.5

    def pace(self):
        return self.tt()

    def on_deal(self):
        T, g = self.T, self.g
        self.last = None
        self.say = {}
        self.claim = None
        self.kongs = []
        self.waiting = None
        self.layout = None
        self.hint = []
        self.plan = {}
        self.result_view = None
        self.msg = ""
        T.wr_new_game()
        T.LIVE.update(rec="", closed=False, last_tile="", rec_name="", alts=[], banned_note="", thrown=None, drawn=None,
                      pick="", hints=False, turns=0, target="", seen=None, aided=False)
        T.learn_apply()
        T.sess_touch()
        self.adv.update(res=None, held=None, best=None, win=None, prev_full=None, prev_spare=None, wind=self.wind_letter())
        self.last_push.update(body="", bar=None, status="Working out the best hands for these tiles...")
        self.bar_off = False
        self.clear_bar('<span>Working out the best hands...</span>' if self.aids_on() else '')
        self.adv_ready.clear()
        self.snap_new = self.snapshot()
        self.job("new")
        if self.view == "game":
            self.web.evaluate("h=>{var a=document.getElementById('advstat'); if(a){a.textContent='';} var d=document.getElementById('adv'); if(d&&d.__h!==h){d.__h=h;d.innerHTML=h;}}",
                              mj_page.LOADING_HTML)
            self.push_bar(None, False, "", False, False, title=T.advice_title(self.wind_letter()))
        self.phase = "play"
        if T.LD["mode"] >= 1 and not self.online_any():
            self.busy = "Working out the hands for you..."
            self.emit()
            while not self.adv_ready.is_set():
                self.sleep_check(0.1)
            self.busy = ""
            if self.adv["res"]:
                held = self.adv["held"]
                self.think.update(active=True, held=held, res=self.adv["res"], wind=self.adv["wind"], total=int(held.sum()),
                                  rank=dict(T.LAST_RANK))
                self.show_page(T.think_page(held))
                while self.think["active"]:
                    self.sleep_check(0.1)
        self.emit()
        if self.autoplay and self.aids_on() and not self.online_any():
            self._auto_hold(g)
        self.wait(0.9)

    def on_draw(self, p):
        T = self.T
        self.say = {}
        if p == 0:
            T.LIVE["drawn"] = (T.NAMES + ["JK"])[self.g.drawn] if self.g.drawn is not None else None
            T.LIVE["last_tile"] = T.LIVE["drawn"] or ""
            self.msg = ""
            self.emit()
            self.job("refresh")
        else:
            self.msg = ""
            self.emit()
            self.wait(max(self.tt() * 0.3, self.anim_secs() * 0.95))

    def on_discard(self, p, t):
        N = self.T.NAMES + ["JK"]
        self.dn = getattr(self, "dn", 0) + 1
        self.last = {"t": N[t], "from": p, "n": self.dn}
        self.say = {}
        self.msg = ""
        self.T.LIVE["thrown"] = N[t] if p != 0 else None
        self.T.LIVE["drawn"] = None
        self.emit()
        if p == 0:
            self.job("refresh")
        if self.disc_secs():
            self.wait(self.disc_secs())

    def upd_auto(self):
        """Once per run: is there a newer update waiting in the Updates (or Downloads) folder?"""
        if self.upd_prompted:
            return None
        self.upd_prompted = True
        try:
            return self.upd.scan()
        except Exception:
            return None

    def upd_apply(self, v):
        r = self.upd.apply(v)
        if r.get("ok"):
            threading.Timer(3.0, self._upd_finish).start()
        return r

    def _write_quiet_launcher(self):
        """A launcher that starts the game with no command window at all (double-click it instead of the .bat)."""
        try:
            vbs = ('Set sh = CreateObject("WScript.Shell")\r\nSet fso = CreateObject("Scripting.FileSystemObject")\r\n'
                   'here = fso.GetParentFolderName(WScript.ScriptFullName)\r\nsh.CurrentDirectory = here\r\n'
                   'If Not fso.FileExists(here & "\\python\\python.exe") Then\r\n'
                   '  MsgBox "Not set up yet - run Setup_Portable.bat first.", 48, "Mah Jong"\r\nElse\r\n'
                   '  sh.Run """" & here & "\\python\\python.exe"" Trainer.py", 0, False\r\nEnd If\r\n')
            p = Path(__file__).resolve().with_name("Start Game Quietly.vbs")
            if not p.is_file() or p.read_text("utf-8", "ignore") != vbs:
                p.write_text(vbs, "utf-8", newline="")
        except Exception:
            pass

    def _version(self):
        try:
            v = getattr(self, "_ver", None)
            if v is None:
                m = self.upd.installed()
                v = self._ver = (m["version"] if m else "original")
            return v
        except Exception:
            return ""

    def set_theme(self, tid):
        import mj_theme
        if tid in mj_theme.IDS:
            self.TU.theme_set(tid)
            self.web.theme_id = tid
            self.emit()
        return tid

    def reset_names(self):
        """Hidden in the menu: forget every name (and their records) and start again from the welcome screen."""
        try:
            self.TU.players_reset(self.T)
            self.web.theme_id = "plum"
        except Exception as e:
            print("Reset names failed:", e)
            return False
        threading.Timer(0.4, self._restart_prog).start()
        return True

    def set_avatar(self, n, v):
        try:
            self.TU.avatar_set(n, int(v))
            if self.hub.name.lower() == str(n).strip().lower():
                self.hub.myface = self.TU.avatar_get(n)
                self.g.faces[0] = self.hub.myface
                self.emit()
        except Exception as e:
            print("avatar problem:", e)
        return True

    def set_player(self, n, adopt=0):
        r = self.TU.players_set(self.T, n, bool(adopt))
        self.web.theme_id = self.TU.theme_get()
        try:
            if r["cur"]:
                self.hub.name = r["cur"]
                self.hub.myface = self.TU.avatar_get(r["cur"])
                if self.hub.myface:
                    self.g.faces[0] = self.hub.myface
        except Exception:
            pass
        try:
            self.push_all()
        except Exception:
            pass
        return r

    def _restart_prog(self):
        self.upd.relaunch()
        self.shutdown()

    def _upd_finish(self):
        self.upd.relaunch()
        self.shutdown()

    def _basic_plan(self, held):
        """Hints off: Auto lock only tidies sets that are already complete (pungs, kongs and chows), whatever hand is meant."""
        try:
            N = self.T.NAMES + ["JK"]
            h = [int(x) for x in held]
            groups = []
            for t in range(34):
                if h[t] >= 3:
                    n = 4 if h[t] == 4 else 3
                    groups.append([N[t]] * n)
                    h[t] -= n
            for st in (0, 9, 18):                      # the three suits: 9 tiles each
                for a in range(st, st + 7):
                    while h[a] > 0 and h[a + 1] > 0 and h[a + 2] > 0:
                        groups.append([N[a], N[a + 1], N[a + 2]])
                        h[a] -= 1
                        h[a + 1] -= 1
                        h[a + 2] -= 1
            return {"name": "", "tgt": False, "g": groups}
        except Exception:
            return {}

    def _lock_plan(self, held, res, ui):
        """Finished groups of the hand being steered towards (for Auto lock), in the hand's order."""
        T = self.T
        if not self.aids_on():
            return self._basic_plan(held)
        try:
            i = ui["best"]
            if i is None or T.LIVE["strict"] or ui["win"]:
                return {}
            sets = ui["views"][i][4]
            if not sets:
                return {}

            def done(sl):
                """The finished groups (all tiles held) of one arrangement, in order."""
                tmp, out = held.copy(), []
                for tiles, pung in sl:
                    if not 2 <= len(tiles) <= 4:
                        continue
                    need = {}
                    for t in tiles:
                        need[t] = need.get(t, 0) + 1
                    if all(tmp[t] >= n for t, n in need.items()):
                        for t, n in need.items():
                            tmp[t] -= n
                        out.append(tuple(tiles))
                return out
            mine = done(sets)
            # Chosen hand with several equally close arrangements: use the one that already has the most finished sets.
            r0 = res[i]
            T0, S0 = r0.get("_T"), r0.get("_S")
            if ui.get("target") is not None and T0 is not None and S0 and len(T0) > 1:
                d0 = np.maximum(T0 - held[None, :], 0).sum(axis=1)
                for j in np.flatnonzero(d0 == int(ui["views"][i][2]))[:4000]:
                    c = done(S0[j])
                    if len(c) > len(mine):
                        mine = c
            # Every arrangement of this hand that is just as close: only groups that appear in all of them are safe to lock.
            # (When the player has chosen the hand, its best arrangement is used as it is: they said which hand they want.)
            r = res[i]
            Tm, Sm = r.get("_T"), r.get("_S")
            if Tm is not None and Sm and len(Tm) > 1 and ui.get("target") is None:
                nv = np.maximum(Tm - held[None, :], 0)
                d = nv.sum(axis=1)
                rows = np.flatnonzero(d == int(ui["views"][i][2]))
                if len(rows) > 1:
                    if len(rows) > 300:
                        avail = np.clip(4 - held, 1, 4)
                        sc = (nv[rows] / avail[None, :]).sum(axis=1)
                        rows = rows[np.argsort(sc)[:300]]
                    common = None
                    for j in rows:
                        c = Counter(done(Sm[j]))
                        common = c if common is None else (common & c)
                    left = Counter(common or {})
                    keep = []
                    for g in mine:
                        if left[g] > 0:
                            left[g] -= 1
                            keep.append(g)
                    mine = keep
            groups = [[(T.NAMES + ["JK"])[t] for t in g] for g in mine]
            allg = [[(T.NAMES + ["JK"])[t] for t in tiles] for tiles, _p in sets if 2 <= len(tiles) <= 4]
            return {"name": res[i]["name"], "tgt": ui["target"] is not None, "g": groups, "all": allg}
        except Exception:
            return {}

    def h_slowno(self):
        self.slow_no, self.slow_offer = True, False
        self.emit()

    def _log_loop(self):
        """Every ~10 s: one line in the error log; notes stalls and a computer that is too busy to keep up."""
        hi, last_stall, t_prev = 0, 0.0, time.time()
        while not self.quit:
            time.sleep(10)
            try:
                now = time.time()
                late = now - t_prev - 10
                t_prev = now
                if late > 5:
                    self.elog.write("LAG", "the computer was too busy to run the game for %d s" % late)
                load = self.elog.heartbeat()
                if self.calc and now - self.calc_t0 > 45 and now - last_stall > 60:
                    last_stall = now
                    self.elog.write("STALL", "advice calculation has been running for %d s (%s)" % (now - self.calc_t0, self.calc_kind))
                hi = hi + 1 if (load or 0) >= 88 else 0
                if hi >= 3 and not self.slow_no and not self.set.get("light") and not self.slow_offer:
                    self.slow_offer = True
                    self.elog.write("note", "memory above 88% for 30 s: Light mode suggested")
                    self.emit()
            except Exception:
                pass

    def h_logtext(self):
        return self.elog.text()

    def h_logexport(self):
        """Menu > Error log > Export: a Save As box (starting on the Desktop); falls back to copying onto the Desktop."""
        import shutil
        src = BASE / "mj_error_log_export.txt"
        try:
            src.write_text(self.elog.text(), encoding="utf-8")
        except Exception as ex:
            return "Could not export: " + str(ex)
        dest = ""
        if os.name == "nt":
            try:
                import subprocess
                ps = ("Add-Type -AssemblyName System.Windows.Forms; $d=New-Object System.Windows.Forms.SaveFileDialog; "
                      "$d.Title='Save the Mah Jong error log'; $d.Filter='Text file (*.txt)|*.txt'; $d.FileName='Mah Jong error log.txt'; "
                      "$d.InitialDirectory=[Environment]::GetFolderPath('Desktop'); "
                      "$f=New-Object System.Windows.Forms.Form; $f.TopMost=$true; "
                      "if($d.ShowDialog($f) -eq 'OK'){ Write-Output $d.FileName } else { Write-Output '::cancel' }")
                r = subprocess.run(["powershell", "-NoProfile", "-STA", "-Command", ps], capture_output=True, text=True, timeout=600,
                                   creationflags=0x08000000)
                out = (r.stdout or "").strip().splitlines()
                dest = out[-1].strip() if out else ""
            except Exception:
                dest = ""
            if dest == "::cancel":
                return "Cancelled."
        if not dest:
            try:
                desk = Path(os.path.expanduser("~")) / "Desktop"
                dest = str((desk if desk.is_dir() else BASE) / "Mah Jong error log.txt")
            except Exception:
                dest = str(BASE / "Mah Jong error log.txt")
        try:
            shutil.copyfile(str(src), dest)
            return "Saved: " + dest
        except Exception as ex:
            return "Could not export: " + str(ex)

    def h_report(self):
        """Menu > Save a problem report: a small text file a friend can email, and the folder opens."""
        import platform
        here = Path(__file__).resolve().parent
        L = ["Mah Jong problem report", time.strftime("%d %b %Y %H:%M"), ""]
        try:
            L.append("Game version: " + str(json.loads((here / "update.json").read_text(encoding="utf-8")).get("version", "")))
        except Exception:
            pass
        L.append("Python: " + sys.version.replace("\n", " "))
        L.append("Windows: " + platform.platform() + "  " + platform.machine())
        try:
            import numpy
            L.append("numpy: " + numpy.__version__)
        except Exception as ex:
            L.append("numpy failed: " + str(ex))
        L.append("CPU: " + str(os.environ.get("PROCESSOR_IDENTIFIER", "")))
        for nm in ("runtime.txt", "mj_launch_log.txt", "mj_crash.txt"):
            f = here / nm
            if f.exists():
                try:
                    L += ["", "--- " + nm + " ---", f.read_text(encoding="utf-8", errors="replace")[-1500:]]
                except Exception:
                    pass
        out = here / "Mah Jong problem report.txt"
        try:
            out.write_text("\n".join(L), encoding="utf-8")
            if os.name == "nt":
                os.startfile(str(here))
            return str(out)
        except Exception as ex:
            return "Could not save: " + str(ex)

    def playing_info(self):
        """The hand the player has chosen, for the pinned strip under the rack."""
        try:
            n = self.T.LIVE.get("target") or ""
            if not n or self.phase != "play":
                return None
            return {"n": n, "pic": self.T.playing_pic(n), "away": (self.away if self.aids_on() else None),
                    "order": (list(self.pick_order) if self.aids_on() else [])}
        except Exception:
            return None

    def set_target(self, name):
        self.T.LIVE["target"] = name or ""
        if not self.aids_on():
            self.emit()             # hints are off: nothing to work out, so the new hand shows at once
            return
        self.job("refresh")

    def undo_window(self, g, t):
        """If Undo is switched on: a short moment after you throw a tile in which the Undo button takes it back. True if you did."""
        if not self.set.get("undo", 0) or not self.set.get("oneclick", 1):
            return False                 # Undo is off (the default), or a double-click throw (deliberate)
        self.undoable = True
        self.waiting = "undo"
        self.emit()
        end, last, undone = time.time() + 2.6, time.time(), False
        while True:
            self.chk()
            now = time.time()
            if self.hold:
                end += now - last
            elif now >= end:
                break
            last = now
            try:
                a = self.act.get(timeout=0.05)
            except queue.Empty:
                continue
            if a[0] == "undo":
                undone = True
                break
        self.undoable = False
        self.waiting = None
        while True:                      # drop clicks made while waiting
            try:
                self.act.get_nowait()
            except queue.Empty:
                break
        return undone

    def on_undo(self, t):
        self.last = None
        self.T.LIVE["thrown"] = None
        self.msg = ""
        self.emit()
        self.job("refresh")

    def h_newhand(self):
        """Menu > New hand: throw this deal in and deal again (same dealer, not counted)."""
        if self.phase != "play" or self.role == "guest":
            return
        if self.hub.online():
            self.hub.add_chat("", "The host dealt a new hand.", "s")
        self.newhand = True

    def pause_between(self):
        self.wait(self.tt() * 0.12)
        self.T.LIVE["thrown"] = None

    def on_claim(self, q, kind):
        self.say = {q: "Kong!" if kind == "kong" else "Pung!"}
        self.cn = getattr(self, "cn", 0) + 1
        self.cev = {"q": q, "n": self.cn}
        self.T.LIVE["thrown"] = None
        self.msg = f"{self.g.names[q]} takes the discard."
        self.emit()
        if q == 0:
            self.job("refresh")
        self.wait(max(0.1, self.tt() * 0.8))

    def on_kong(self, p):
        self.say = {p: "Kong!"}
        self.emit()
        if p == 0:
            self.job("refresh")
        self.wait(max(0.1, self.tt() * 0.7))

    def on_banned(self, names):
        self.T.LIVE["banned_note"] = names[0] if names else ""
        self.job("refresh")

    # ---- goulash: three swaps of three tiles
    def manual_swaps(self):
        return False

    def goulash_pick(self, g, step, p, partner):
        """You choose the three tiles to pass (online play)."""
        N = self.T.NAMES + ["JK"]
        self.swap = {"step": step, "label": g.swap_rel(0, partner), "with": g.names[partner], "pick": True}
        self.waiting = "swap"
        self.msg = ""
        self.emit()
        ids = None
        while ids is None:
            a = self.get_action()
            if a[0] == "swap":
                try:
                    ids = [N.index(n) for n in a[1]]
                except ValueError:
                    ids = None
                    continue
                pool = list(g.conc[0])
                ok = len(ids) == 3
                for t in ids:
                    if t in pool:
                        pool.remove(t)
                    else:
                        ok = False
                if not ok:
                    ids = None
        self.swap = None
        self.waiting = None
        self.emit()
        return ids

    def note_swap(self, step, label, name, give, got, wait):
        N = self.T.NAMES + ["JK"]
        self.say = {}
        self.layout = None
        self.swapnote = {"step": step, "label": label, "with": name, "give": [N[t] for t in give], "got": [N[t] for t in got], "wait": bool(wait)}
        self.emit()
        if wait:
            self.waiting = "swapok"
            self.emit()
            while True:
                a = self.get_action()
                if a[0] == "swapok":
                    break
            self.waiting = None
            self.swapnote = None
            self.emit()
        else:
            self.wait(1.0)

    def on_swap(self, g, step, partner, picks, got):
        q = partner[0]
        self.note_swap(step, g.swap_rel(0, q), g.names[q], picks[0], got[0], not self.online_any())

    def on_jokerswap(self, q):
        self.say = {q: "Joker swapped!"}
        self.emit()
        time.sleep(0.9)

    def goulash_mode(self, on):
        """Called at the start of every hand: in a goulash with 'Chows: Not allowed', nobody may win with a chow."""
        nc = bool(on) and not self.set.get("gchow", 1)
        E.set_nochow(nc)
        self.T.set_nochow(nc)

    def on_goulash_done(self):
        self.swap = None
        self.swapnote = None
        self.waiting = None
        self.layout = None
        try:
            self.snap_new = self.snapshot()
            self.job("new")
        except Exception:
            pass
        self.emit()
        self.wait(0.3)

    def h_autoplay(self):
        if self.online_any():
            return
        self.autoplay = not self.autoplay
        self.act.put(("noop",))
        if not self.autoplay and self.g is not None:
            self.g.bots[0] = None
        self.emit()

    def auto_ok(self):
        if self.demo and self.role != "guest" and not self.hub.online():
            self.demo = False
            self.autoplay = False
        return bool(self.demo or (self.autoplay and not self.online_any()))

    def set_demo(self, on):
        on = bool(on) and self.role != "guest" and self.hub.online()
        if on == self.demo:
            return
        self.demo = on
        self.autoplay = on
        if not on:
            self.act.put(("noop",))
            self.hub.dbots = {}
            if self.g is not None and 0 in self.g.humans:
                self.g.bots[0] = None
        try:
            self.hub.add_chat("", "The host turned demo mode " + ("on: the computer plays every seat so everyone can watch." if on else "off: you are back in control."), "s")
        except Exception:
            pass
        self.hub.send_meta()
        self.emit()

    def _abot(self, g):
        b = g.bots[0]
        if b is None:
            b = E.Bot(g, 0, "Hard")
            g.bots[0] = b
            b.new_hand()
        return b

    def _auto_hold(self, g):
        """Autoplay with hints on: the whole table waits until the recommended hands are shown, then the best one is chosen."""
        t0 = time.time()
        while self.autoplay and time.time() - t0 < 240:
            self.chk()
            if self.adv_ready.is_set() and self.adv.get("res") and not self.calc and self.adv.get("hand_no") == g.hand_no:
                break
            time.sleep(0.1)
        if not self.autoplay:
            return
        t1 = time.time()
        self._auto_target(g)
        while self.autoplay and time.time() - t1 < 60:
            self.chk()
            if not self.calc and self.T.LIVE.get("target"):
                break
            time.sleep(0.1)
        rest = 3.0 - (time.time() - t1)
        if rest > 0 and self.autoplay:
            self._auto_pause(rest)

    def _auto_target(self, g):
        try:
            if self.aids_on() and not self.T.LIVE.get("target") and self.adv["res"] and not self.calc:
                ui0 = self.T.ui_state(g.vec(0).astype(np.int16), self.adv["res"])
                if ui0 and ui0["best"] is not None:
                    self.set_target(self.adv["res"][ui0["best"]]["name"])
        except Exception:
            pass

    def _auto_calc_wait(self, limit=90.0):
        """Autoplay: do not draw or discard until the check of the current tiles has finished."""
        t0 = time.time()
        while self.autoplay and self.calc and time.time() - t0 < limit:
            self.chk()
            time.sleep(0.05)

    def _auto_pause(self, secs):
        end = time.time() + secs
        while time.time() < end:
            self.chk()
            time.sleep(0.05)

    def human_turn(self, g, opts):
        self.turn_no = getattr(self, 'turn_no', 0) + 1
        self.kongs = list(opts)
        self.waiting = "discard"
        self.msg = "Right\u2011click a tile\nto discard, left\u2011click\nand hold to lock" + ("." if not opts else ",\nor declare a kong.")
        self.say = {}
        self.emit()
        while True:
            if self.auto_ok():
                self.msg = "Demo mode: the computer is\nplaying every seat." if self.demo else "Autoplay is on:\nthe computer is\nplaying for you."
                self._auto_target(g)
                self.emit()
                self._auto_pause(max(0.5, self.tt() * 1.5))
                self._auto_target(g)
                if self.aids_on() and not self.demo:
                    self._auto_calc_wait()
                    self._auto_pause(0.8)        # lets the page swap to a better hand if the chosen one cannot be completed
                    self._auto_calc_wait()
                if self.autoplay:
                    try:
                        if self.canwin:
                            v = g.vec(0)
                            ban = [h for h in range(len(self.T.HANDS)) if self.T.HANDS[h][0] in self.T.SESSION["won"]]
                            wins = [h for h in E.winning_hands(v, g.wind_of(0), g.emask(0), g.any_exposed(0), False) if h not in ban]
                            if wins:
                                self.waiting = None
                                self.kongs = []
                                return ("mahjong", wins)
                        act = self._abot(g).turn(opts)
                    except E.Quit:
                        raise
                    except Exception:
                        act = None
                    if act and act[0] == "kong" and act[1] in opts:
                        self.waiting = None
                        self.kongs = []
                        return ("kong", act[1])
                    if act and act[0] == "discard" and act[1] in g.conc[0]:
                        self.waiting = None
                        self.kongs = []
                        self.msg = ""
                        return ("discard", act[1])
                    if g.conc[0]:
                        self.waiting = None
                        self.kongs = []
                        self.msg = ""
                        return ("discard", g.conc[0][-1])
                continue
            a = self.get_action()
            if a[0] == "mj" and self.mj_win:
                w, self.mj_win = self.mj_win, None
                self.waiting = None
                self.kongs = []
                return ("mahjong", w)
            if a[0] == "discard" and a[1] in g.conc[0]:
                self.waiting = None
                self.kongs = []
                self.msg = ""
                return ("discard", a[1])
            if a[0] == "kong" and a[1] in opts:
                self.waiting = None
                self.kongs = []
                return ("kong", a[1])

    def human_win_claim(self, g, t, frm):
        """The discard completes your hand: wait for you to press Mah Jong (or pass)."""
        N = self.T.NAMES + ["JK"]
        self.claim = {"pung": False, "kong": False, "win": True, "tile": N[t], "from": frm}
        self.waiting = "claim"
        self.canwin = True
        self.msg = ""
        if self.auto_win() or self.auto_ok():                 # Hints on: take the winning discard at once
            self.claim = None
            self.waiting = None
            self.canwin = False
            self.emit()
            return True
        self.emit()
        while True:
            a = self.get_action()
            if a[0] == "demo":
                return self.human_win_claim(g, t, frm)
            if a[0] == "claim" and a[1] in ("win", "pass"):
                k = a[1]
                break
        self.claim = None
        self.waiting = None
        self.canwin = False
        self.emit()
        return k == "win"

    def human_claim(self, g, t, frm, o, wins):
        N = self.T.NAMES + ["JK"]
        self.claim = {"pung": bool(o["pung"]), "kong": bool(o["kong"]), "tile": N[t], "from": frm}
        self.waiting = "claim"
        self.msg = ""
        self.emit()
        if self.auto_ok():
            self._auto_pause(max(0.4, self.tt()))
            try:
                ans = self._abot(g)._claim(t, o) if self.autoplay else None
            except E.Quit:
                raise
            except Exception:
                ans = None
            if ans not in ("pung", "kong") or not o.get(ans):
                ans = "pass"
            self.claim = None
            self.waiting = None
            self.emit()
            return ans
        while True:
            a = self.get_action()
            if a[0] == "demo":
                return self.human_claim(g, t, frm, o, wins)
            if a[0] == "claim" and (a[1] == "pass" or (a[1] in ("pung", "kong") and o.get(a[1]))):
                k = a[1]
                break
        self.claim = None
        self.waiting = None
        self.emit()
        return k

    def on_over(self):
        """Record the finished hand and prepare the result card."""
        T, g = self.T, self.g
        N = T.NAMES + ["JK"]
        r = g.result
        self.bar_off = True
        self.last_push.update(body="", bar=None)
        self.clear_bar('')
        skill = g.skill
        if not self.autoplay:
            T.wr_count_played()
        cur = T.ld_cur() if not self.autoplay else None
        if cur is not None:
            cur["played"] = True
        rv = {}
        if r["kind"] == "draw":
            self.rec_add(skill, "drawn")
            rv = {"kind": "draw", "title": "Drawn hand", "lines": ["The wall has run out, so nobody wins this hand."]}
        else:
            w = r["winner"]
            names = [T.HANDS[h][0] for h in r["hands"]]
            ban = set(T.SESSION["won"])
            name = names[0]
            if w == 0:
                best = None
                try:
                    ui = T.ui_state(g.vec(0).astype(np.int16), self.adv["res"]) if self.adv["res"] else None
                    best = self.adv["res"][ui["best"]]["name"] if ui and ui["best"] is not None else None
                except Exception:
                    best = None
                name = best if best in names else names[0]
            tile = N[r["tile"]] if r.get("tile") is not None else (N[g.drawn] if g.drawn is not None else None)
            groups = [[N[t] for t in s["tiles"]] for s in g.sets[w]] + [[N[t] for t in sorted(g.conc[w])]]
            how = ("drew the winning tile themselves" if r["self_draw"] else f"went out on {self.poss(r['from'])} discard")
            rv = {"kind": "win", "winner": w, "you": w == 0, "tiles": groups, "tile": tile,
                  "title": "MAH JONG! You won!" if w == 0 else f"{g.names[w]} went out",
                  "lines": [(f"You won with {name}." if w == 0 else f"{g.names[w]} won with {name}."),
                            ("You drew the winning tile yourself." if (w == 0 and r["self_draw"]) else
                             f"You went out on {self.poss(r['from'])} discard." if w == 0 else f"{g.names[w]} {how}.")],
                  "desc": T.HANDS[T.HAND_NAMES.index(name)][4], "alts": []}
            if w == 0 and not self.autoplay:
                T.wr_record_win()
                T.sess_add(name)
                T.LIVE["rec_name"] = name
                T.LIVE["alts"] = [n for n in names if n != name and n not in ban]
                rv["alts"] = list(T.LIVE["alts"])
                if cur is not None:
                    cur["won"], cur["won_hand"] = True, name
                self.rec_add(skill, "won")
            else:
                self.rec_add(skill, "lost")
        rr = T.REC.get(skill)
        if rr and rr["played"] and not self.online_any():
            rv["record"] = f"Against {skill} opponents: you have won {rr['won']} of {rr['played']} hands."
        T.ld_save()
        self.result_view = rv
        self.waiting = None
        self.claim = None
        self.push_bar()
        self.job("refresh")
        self.wait(0.8)

    # ------------------------------------------------------------ online play
    def online_info(self):
        if self.role == "guest" and self.guest:
            m = self.meta or {}
            na = bool(self.guest.noaids)
            return {"role": "guest", "host": self.guest.host, "aids": not na, "locked": na, "ready": m.get("ready", []),
                    "ready_me": self.ready_me, "rules": m.get("rules") or self.guest.rules,
                    "me": m.get("me") or self.guest.name, "humans": m.get("humans") or [], "demo": bool(m.get("demo")), "fr": m.get("fr") or {}}
        if self.hub.active():
            return {"role": "host", "aids": not self.hub.noaids, "locked": bool(self.hub.noaids), "ready": self.hub.ready_list(),
                    "rules": mj_online.rules_lines(self.hub.noaids, self.hub.timer),
                    "me": self.hub.host_name(), "humans": self.hub.humans(), "demo": bool(self.demo), "fr": self.hub.fr_for(self.hub.host_name())}
        return None

    def fish_list(self):
        g = self.g
        if self.phase != "play":
            return [False] * 4
        fv = getattr(g, "fishv", None)
        if fv is not None:
            return [bool(i > 0 and fv[i]) for i in range(4)]
        out = []
        for p in range(4):
            try:
                out.append(bool(p > 0 and E.fish_flag(g, p)))
            except Exception:
                out.append(False)
        return out

    def seat_info(self):
        if self.role == "guest":
            return (self.meta or {}).get("info")
        return self.hub.seat_info() if self.hub.active() else None

    def chat_lines(self):
        if self.role == "guest":
            return self.gchat[-60:]
        if not self.hub.active():
            return []
        me = self.hub.host_name()
        return [l for l in self.hub.chat if not l.get("to") or me in (l["n"], l["to"])][-60:]

    def add_chat(self, who, text, kind="c", to=None):
        line = {"n": who, "x": text, "k": kind}
        if to:
            line["to"] = to
        self.gchat.append(line)
        self.gchat = self.gchat[-60:]
        self.emit()

    def lobby_state(self):
        d = {"lobby": self.lobby, "msg": self.lobby_msg, "name": self.hub.name, "ver": self._version()}
        d["host"] = self.hub.info()
        d["guest"] = self.guest.info() if (self.role == "guest" and self.guest) else None
        d["inplay"] = self.phase in ("play",)
        if self.siam is not None:
            d["siam"] = True
            d["inplay"] = bool(self.siam.running)
        return d

    def online_push(self):
        if self.view == "other" and getattr(self, "lobby_on", False):
            try:
                self.web.evaluate("(a)=>{if(window.O_update){window.O_update(a);}}", self.lobby_state())
            except Exception:
                pass
        if self.role == "guest" and self.guest and self.guest.status == "connected" and self.view != "game" and self.siam is None:
            self.lobby_on = False
            self.go_game()
        self.emit()

    def show_lobby(self):
        self.lobby_on = True
        self.show_page(mj_online.LOBBY_HTML.replace("@@STATE@@", json.dumps(self.lobby_state())))

    def reset_game(self):
        """Back to a normal table of our own (after leaving someone else's game)."""
        self.hub.reset_seats()
        self.role = None
        self.meta, self.ready_me = None, False
        self.g = E.Game(self.hub, self.set["skill"])
        self.say, self.claim, self.waiting, self.canwin, self.result_view = {}, None, None, False, None
        self.hint, self.plan, self.msg = [], {}, ""
        self.phase = "idle"

    def net_deal(self):
        self.ready_me = False
        self.phase = "play"
        self.on_deal()

    def net_over(self):
        self.on_over()
        self.phase = "over"
        self.emit()

    def siam_net(self, slot, a):
        import mj_siam_app
        mj_siam_app.remote_act(self, slot, a)

    def friend_got(self, fa):
        try:
            import mj_online
            fa = mj_online.clean_name(fa, "")
            if fa:
                fl = [f for f in mj_online.load_friends() if f.lower() != fa.lower()]
                mj_online.save_friends([fa] + fl)
        except Exception:
            pass

    def siam_guest_state(self, st):
        if self.siam is not None and self.view == "siam" and st:
            try:
                fa = ((st.get("fr") or {}).get("fadd") or "")
                if fa:
                    import mj_online
                    fl = [f for f in mj_online.load_friends() if f.lower() != fa.lower()]
                    if len(fl) != len(mj_online.load_friends()) or fa not in mj_online.load_friends():
                        mj_online.save_friends([fa] + fl)
            except Exception:
                pass
            try:
                self.web.evaluate("(a)=>window.SM&&window.SM(a)", st)
            except Exception:
                pass

    def siam_guest_cmd(self, m):
        if self.siam is not None and m.get("on"):
            self.f["siam_gstart"] = True

    def net_lost(self, why):
        if self.role != "guest":
            return
        if self.siam is not None:
            self.role, self.guest = None, None
            self.lobby, self.lobby_msg = "join", why
            self.lobby_on = True
            self.show_lobby()
            return
        self.reset_game()
        self.lobby, self.lobby_msg = "join", why
        self.guest = None
        self.go_game()
        self.show_lobby()

    def h_net(self, act="", a="", b="", *x):
        act = str(act)
        try:
            h, gs = self.hub, self.guest
            if act == "open":
                if self.role == "guest":
                    return
                self.lobby, self.lobby_msg = "choose", ""
                self.show_lobby()
            elif act == "host":
                self.lobby, self.lobby_msg = "host", ""
                h.start_node()
            elif act == "join":
                self.lobby, self.lobby_msg = "join", ""
            elif act == "choose":
                self.lobby, self.lobby_msg = "choose", ""
            elif act == "name":
                h.name = mj_online.clean_name(a)
                mj_online.save_name(h.name)
            elif act == "invite":
                h.invite()
            elif act == "invitef":
                h.invite(mj_online.clean_name(a))
            elif act == "unfriend":
                h.friend_del(str(a))
            elif act == "retry":
                h.retry(str(a))
            elif act == "reinvite":
                h.reinvite(str(a))
            elif act == "finish":
                h.finish()
                self.lobby_msg = ""
            elif act == "gretry":
                if gs:
                    gs.retry()
            elif act == "ready":
                if self.role == "guest" and gs:
                    gs.send_ready()
                    self.ready_me = True
                    self.emit()
            elif act == "reply":
                self.lobby_msg = h.reply(str(a), str(b))
            elif act == "cancel":
                h.cancel(str(a))
            elif act == "kick":
                h.cancel(str(a))
            elif act == "aids":
                h.set_aids(bool(int(a)))
                self.emit()
            elif act == "frq":
                if self.role == "guest":
                    if gs and gs.link and gs.link.up():
                        gs.link.send({"t": "frq", "to": str(a)})
                else:
                    h.frq(h.host_name(), str(a))
            elif act == "demo" and self.role != "guest":
                self.set_demo(int(a or 0))
            elif act == "timer":
                h.timer = max(0, min(120, int(a or 0)))
            elif act == "start" and self.siam is not None:
                self.lobby_on = False
                if self.siam.running:
                    import mj_siam_app
                    mj_siam_app.show_page(self)
                else:
                    self.f["siam_start"] = True
            elif act == "back" and self.siam is not None:
                if self.siam.running:
                    import mj_siam_app
                    mj_siam_app.show_page(self)
                else:
                    self.siam.quit = True
            elif act == "leave" and self.siam is not None:
                if self.guest:
                    self.guest.close()
                    self.guest = None
                self.role = None
                self.lobby, self.lobby_msg = "choose", ""
                self.lobby_on = True
                self.show_lobby()
            elif act == "start":
                self.lobby_on = False
                self.go_game()
                if self.phase in ("idle", "over"):
                    self.act.put(("next",))
            elif act == "back":
                self.lobby_on = False
                self.go_game()
            elif act == "gjoin":
                name = mj_online.clean_name(a)
                h.name = name
                mj_online.save_name(name)
                gs = mj_online.Guest(self)
                err = gs.join(str(b), name)
                if err:
                    self.lobby_msg = err
                else:
                    self.guest, self.role, self.lobby_msg = gs, "guest", ""
                    self.reset_game_for_guest()
            elif act == "leave":
                if self.guest:
                    self.guest.close()
                    self.guest = None
                self.reset_game()
                self.gchat = []
                self.lobby, self.lobby_msg = "choose", ""
                self.go_game()
            elif act == "chat":
                t = str(a).strip()[:200]
                if t:
                    to = str(b).strip() or None
                    if self.role == "guest" and self.guest:
                        self.guest.send_chat(t, to)
                    elif h.active():
                        h.add_chat(h.host_name(), t, "c", to)
            if self.lobby_on:
                self.online_push()
        except Exception:
            import traceback
            traceback.print_exc()

    def reset_game_for_guest(self):
        self.phase = "idle"
        self.gchat = []
        self.g.humans, self.g.bots = {0}, [None] * 4

    # ------------------------------------------------------------ the game thread
    def game_main(self):
        try:
            while not self.quit:
                self.phase = "idle"
                self.emit()
                while True:
                    a = self.get_action()
                    if a[0] == "next":
                        break
                    if a[0] == "siam":
                        self.siam_session(a[1])
                        self.phase = "idle"
                        self.emit()
                nextgl = False
                while not self.quit:
                    g = self.g
                    if g.skill != self.set["skill"]:
                        g.skill = self.set["skill"]
                        g.bots = [None if (i == 0 or i in g.humans) else E.Bot(g, i, g.skill) for i in range(4)]
                    self.hub.before_hand()
                    self.phase = "play"
                    try:
                        res = g.play_hand(goulash=nextgl)
                        nextgl = False
                    except E.Restart:          # New hand: same dealer, nothing recorded
                        nextgl = False
                        self.newhand, self.mj_win, self.undoable, self.waiting = False, False, False, None
                        while not self.act.empty():
                            try:
                                self.act.get_nowait()
                            except queue.Empty:
                                break
                        continue
                    self.phase = "over"
                    self.emit()
                    while True:
                        if self.auto_ok():
                            self._auto_pause(3.0)
                            if self.auto_ok():
                                a = ("next",)
                                break
                        a = self.get_action()
                        if a[0] == "next":
                            break
                    nextgl = bool(res["kind"] == "draw" and len(a) > 1 and a[1] == "goulash" and self.set.get("goulash", 1) and not self.autoplay)
                    if not (res["kind"] == "draw" or res["winner"] == g.dealer):
                        g.dealer = (g.dealer + 1) % 4
        except E.Quit:
            pass
        except Exception as ex:
            import traceback
            traceback.print_exc()
            print("Game problem:", ex)

    # ------------------------------------------------------------ the coach (advice thread)
    def snapshot(self):
        T, g = self.T, self.g
        v = g.vec(0).astype(np.int16)
        T.JOKERS = g.jokers(0)
        tiles = [T.NAMES[t] for t in range(34) for _ in range(int(v[t]))]
        return {"tiles": tiles, "seen": g.seen_for(0), "wind": self.wind_letter(), "draws": max(3, min(18, g.wall_left() // 4)),
                "hand_no": g.hand_no, "held": v}

    def job(self, kind, snap=None):
        with self.joblock:
            self.jobs.add(kind)
        if not self.calc:
            self.calc, self.calc_t0 = True, time.time()
            self.emit()                     # show the thinking bar and hide the discard outlines straight away
        if kind == "new":
            self.calc_kind = "new"
        if kind == "new":
            self.cancel = True
        self.jobev.set()

    def _hook(self, index, total, name, detail):
        webshim.pump(0)
        if self.cancel and (self.running == "rerank" or "new" in self.jobs):
            raise KeyboardInterrupt
        now = time.time()
        if now - self.last_prog > 0.5:
            self.last_prog = now
            pct = int(100 * index / max(total, 1))
            if self.running == "new":
                self.web.evaluate("p=>{if(window.advProg){advProg(p);}}", pct)
            else:
                self.web.evaluate("t=>{var a=document.getElementById('advstat'); if(a){a.textContent=t;}}",
                                  f"{self.adv_msg} {pct}%")

    def advice_worker(self):
        while not self.quit:
            self.jobev.wait(0.5)
            self.jobev.clear()
            with self.joblock:
                jobs, self.jobs = self.jobs, set()
            if not jobs:
                continue
            try:
                if "new" in jobs:
                    try:
                        self._do_new()
                    except Exception:
                        self.adv_ready.set()
                        raise
                elif "rerank" in jobs:
                    self._do_rerank()
                if jobs:
                    self.do_refresh()
            except Exception as ex:
                import traceback
                traceback.print_exc()
                print("Advice problem:", ex)
            self._calc_done()

    def _advice_once(self):
        """One pass of what the old advice thread did: work through the jobs that are waiting."""
        with self.joblock:
            jobs, self.jobs = self.jobs, set()
        if not jobs:
            return
        try:
            if "new" in jobs:
                try:
                    self._do_new()
                except Exception:
                    self.adv_ready.set()
                    raise
            elif "rerank" in jobs:
                self._do_rerank()
            if jobs:
                self.do_refresh()
        except Exception as ex:
            import traceback
            traceback.print_exc()
            print("Advice problem:", ex)
        self._calc_done()

    def _tick(self):
        """Called by the pump about every 0.1 s: what the main loop and the advice thread used to do."""
        if self.f["quit"] or self.web.closed.is_set():
            self.shutdown()
        self.poll_flags()
        if self.jobev.is_set() and not self._in_adv:
            self.jobev.clear()
            self._in_adv = True
            try:
                self._advice_once()
            finally:
                self._in_adv = False

    def _calc_done(self):
        """No more advice work waiting: the tiles shown are fully worked out, so the thinking bar can go."""
        try:
            with self.joblock:
                if self.jobs or not self.calc:
                    return
                self.calc = False
            k = self.calc_kind
            took = (time.time() - self.calc_t0) * 1000.0
            if 200 < took < 60000:
                self.calc_ema[k] = 0.6 * self.calc_ema.get(k, took) + 0.4 * took
            self.calc_kind = "refresh"
            self.emit()
        except Exception:
            self.calc = False

    def _run_advise(self, snap, msg, kind="new"):
        T = self.T
        got = {}
        self.adv_msg = msg
        with self.advlock:
            self.cancel = False
            self.running = kind
            T.set_progress_hook(self._hook)
            try:
                t0 = time.time()
                sims = self.args.sims if not self.set.get("light") else max(40, self.args.sims // 3)
                T.advise(snap["tiles"], snap["wind"], snap["draws"], sims, self.args.top, (),
                         on_results=lambda h, r, w, t: got.update(h=h, r=r, w=w, t=t), banned=list(T.SESSION["won"]),
                         seen=snap["seen"])
                if kind == "new" and got and not self.set.get("light"):
                    self.slow_n = self.slow_n + 1 if time.time() - t0 > 9 else 0
                    if self.slow_n >= 2 and not self.slow_no:
                        self.slow_offer = True
                        self.emit()
            except KeyboardInterrupt:
                got.clear()
            finally:
                T.set_progress_hook(None)
        return got

    def _do_new(self):
        T = self.T
        snap = self.snap_new
        got = self._run_advise(snap, "Working out the best hands for these tiles...")
        if not got or snap["hand_no"] != self.g.hand_no:
            return   # a newer deal has already queued its own advice
        self.adv.update(res=got["r"], wind=snap["wind"], held=got["h"], best=None, win=None, hand_no=snap["hand_no"],
                        prev_full=got["h"].copy(), prev_spare=None)
        T.ld_new_game(T.codes_of(got["h"]), snap["wind"], got["r"])
        self.last_push["status"] = ""
        self.set_status("")
        self.adv_ready.set()

    def _do_rerank(self):
        snap = self.snapshot()
        got = self._run_advise(snap, "Re-ranking the hands...", "rerank")
        if got and snap["hand_no"] == self.g.hand_no:
            self.adv.update(res=got["r"], wind=snap["wind"])
            self.set_status("Re-ranked just now.")
        else:
            self.set_status("")

    def set_status(self, t):
        self.last_push["status"] = t
        self.web.evaluate("t=>{var a=document.getElementById('advstat'); if(a){a.textContent=t;}}", t)

    def do_refresh(self):
        """Tiles changed: update Keep / Need / Discard, the Best-now and Fishing boxes."""
        T, g = self.T, self.g
        a = self.adv
        res = a["res"]
        if not res or g.hand_no == 0 or a.get("hand_no") != g.hand_no:
            return
        T.ensure_target(res)
        try:
            held = g.vec(0).astype(np.int16)
            T.JOKERS = g.jokers(0)
            total = int(held.sum()) + T.JOKERS
            wind_i = T.WIND_IDX[a["wind"]]
            tname = T.LIVE.get("target")
            if tname and not T.LIVE["strict"] and self.aids_on():
                # Fast first pass: a hand has been chosen, so work out only that hand and lock its finished sets at once;
                # the rest (other hands, the discard outlines) follows when everything has been checked.
                ti = next((k for k, r in enumerate(res) if r["name"] == tname), None)
                if ti is not None:
                    T.rebuild_variants(held, [res[ti]], wind_i)
                    ui1 = T.ui_state(held, res)
                    if ui1.get("target") is not None:
                        self.plan = self._lock_plan(held, res, ui1)
                        self.emit()
            T.rebuild_variants(held, res, wind_i)
            T.LIVE["seen"] = g.seen_for(0)
            ui = T.ui_state(held, res)
            if self.aids_on():
                T.LIVE["aided"] = True
            self.plan = self._lock_plan(held, res, ui)
            try:
                self.away = ui["views"][ui["target"]][2] if ui.get("target") is not None else None
                self.pick_order = ([T.NAMES[t] for t in ui["views"][ui["target"]][0]] if ui.get("target") is not None else [])
                near = sorted(range(len(res)), key=lambda k: (ui["views"][k][2], k))[:6]
                self.famglow = T.families_for([res[k]["name"] for k in near if ui["views"][k][2] <= 5])
            except Exception:
                self.away, self.famglow, self.pick_order = None, [], []
            a["held"] = held
            cur = T.ld_cur()
            if cur is not None and ui["best"] is not None:
                cur["best_end"] = res[ui["best"]]["name"]
                pf = a.get("prev_full")
                if pf is not None and int(pf.sum()) == total + 1:
                    diff = pf - held
                    if int((diff > 0).sum()) == 1 and int(diff.sum()) == 1 and int((diff < 0).sum()) == 0:
                        cur["disc_total"] = cur.get("disc_total", 0) + 1
                        sp = a.get("prev_spare")
                        if sp is not None and sp[int(np.argmax(diff))] > 0:
                            cur["disc_match"] = cur.get("disc_match", 0) + 1
                a["prev_full"] = held.copy()
                sp = held.copy()
                for t in ui["views"][ui["best"]][0]:
                    if sp[t] > 0:
                        sp[t] -= 1
                a["prev_spare"] = sp
            if ui["win"] and ui["win"]["kind"] == "claim":
                T.LIVE["last_tile"] = ui["win"]["tile"]
            if total >= 14 and ui["best"] is not None:
                extra = np.maximum(held - ui["views"][ui["best"]][1], 0)
                rb = res[ui["best"]]
                Tb = rb.get("_T")
                if Tb is not None and len(Tb) > 1:
                    # A tile is only a spare if EVERY equally close arrangement of the hand can do without it.
                    db = np.maximum(Tb - held[None, :], 0).sum(axis=1)
                    rows_ = np.flatnonzero(db == int(ui["views"][ui["best"]][2]))
                    if len(rows_):
                        needed = np.minimum(Tb[rows_], held[None, :]).max(axis=0)
                        extra = np.minimum(extra, np.maximum(held - needed, 0))
                for grp in ((self.plan or {}).get("g") or []):      # never outline a tile that is part of a set being locked
                    for nm in grp:
                        ti_ = T.NAMES.index(nm)
                        if extra[ti_] > 0:
                            extra[ti_] = 0
                self.hint = T.codes_of(extra) if extra.sum() else []
            else:
                self.hint = []
            self.hint_sig = held.tobytes()
            body = T.advice_body(held, res, a["wind"], self.args.tile_height, total, ui)
            inner = T.best_parts(res, ui)
            fish, on, mj = T.fish_parts(res, ui, held)
            if mj and not (self.result_view and self.result_view.get('you')):
                fish, on, mj = '', False, False     # no announcement until you have pressed Mah Jong yourself
            flash = ui["best"] != a["best"]
            a["best"], a["win"] = ui["best"], ui["win"]
            self.last_push.update(body=body, bar=(inner, flash, fish, on, mj))
            if self.view == "game" and not getattr(self, 'bar_off', False):
                self.web.evaluate("h=>{var a=document.getElementById('adv'); if(a&&a.__h!==h){a.__h=h;a.innerHTML=h;}}", body)
                self.push_bar(inner, flash, fish, on, mj, title=T.advice_title(a["wind"]))
                self.emit()
        except Exception as ex:
            import traceback
            traceback.print_exc()
            print("Refresh problem:", ex)

    # ------------------------------------------------------------ the Mah Jong! button
    def do_mahjong(self):
        T, g = self.T, self.g
        from html import escape
        self.hold.add("mj")
        if self.running == "rerank":
            self.cancel = True
        if self.view != "game":
            self.go_game()
            time.sleep(0.8)

        def show(html):
            self.web.evaluate("h=>{var f=function(){if(window.mjShow){window.mjShow(h);}else{setTimeout(f,200);}};f();}", html)

        # Fast path: the game already knows (live) that the hand is finished - declare it without re-checking.
        try:
            if self.canwin and self.waiting == "claim" and self.claim and self.claim.get("win"):
                self.act.put(("claim", "win"))
                self.hold.discard("mj")
                return
            if self.canwin and self.waiting == "discard":
                v = g.vec(0)
                ban = [] if self.online_any() else [h for h in range(len(T.HANDS)) if T.HANDS[h][0] in T.SESSION["won"]]
                wins = [h for h in E.winning_hands(v, g.wind_of(0), g.emask(0), g.any_exposed(0), False) if h not in ban]
                if wins:
                    self.mj_win = wins
                    self.hold.discard("mj")
                    return
        except Exception:
            pass
        show('<div id="mjbox" class="warn"><h2>Checking your tiles against the book...</h2><p>This takes a few seconds.</p></div>')
        try:
            N = T.NAMES + ["JK"]
            hand = [N[t] for t in g.conc[0]]
            exposed = []
            for s in g.sets[0]:
                if s["conc"]:
                    hand += [N[t] for t in s["tiles"]]
                else:
                    exposed += [N[t] for t in s["tiles"]]
            claimed = None
            if g.live and g.live[1] != 0 and self.phase == "play" and int(g.vec(0).sum()) == 13:
                claimed = N[g.live[0]]
            res = T.check_mahjong(hand, exposed, T.WIND_IDX[self.wind_letter()], claimed_discard=claimed,
                                  banned=self.banned())
            if res["status"] == "yes" and self.waiting == "discard" and not claimed:
                self.mj_win = [T.HAND_NAMES.index(m["name"]) for m in res["matches"]]
            elif res["status"] == "yes" and claimed and self.waiting == "claim" and self.claim and self.claim.get("win"):
                self.act.put(("claim", "win"))
        except Exception as ex:
            show('<div id="mjbox" class="bad"><h2>Could not check the tiles</h2>'
                 f'<p>{escape(str(ex))}</p><div class="mjbtn"><button onclick="mjHide()">Close</button></div></div>')
            return
        if not self.aids_on() and res.get("status") in ("no", "short", "toomany"):
            show('<div id="mjbox" class="bad"><h2>That isn\'t a complete hand yet</h2><p>Keep playing. Nothing is lost.</p>'
                 '<div class="mjbtn"><button onclick="mjHide()">Close</button></div></div>')
            return
        show(T.mahjong_html(res))

    # ------------------------------------------------------------ practice pages and buttons (main thread)
    def go_back(self):
        T = self.T
        if self.think["active"]:
            self.think["active"] = False      # Back to the game = skip the pick-first step and play on
        self.go_game()

    def reveal(self, pick_idx, ms_):
        T = self.T
        if not self.think["active"]:
            return
        res, held = self.think["res"], self.think["held"]
        T.LIVE["pick"] = ""
        if pick_idx is not None and 0 <= pick_idx < len(T.HANDS):
            name = T.HANDS[pick_idx][0]
            rank, pr = self.think["rank"].get(name, (99, 0.0))
            top = res[0]
            T.LIVE["pick"] = T.pick_banner(name, rank, pr, ms_, top["name"], top["p"])
            cur = T.ld_cur()
            if cur is not None:
                cur["pick"], cur["pick_rank"], cur["pick_ms"] = name, rank, ms_
                T.ld_save()
        self.think["active"] = False
        self.job("refresh")
        self.go_game()

    def start_drill(self):
        import random
        T = self.T
        past = [g["deal"] for g in T.LD["games"] if len(g.get("deal", [])) >= 13]
        if past and random.random() < 0.4:
            deal = list(random.choice(past))[:13]
        else:
            wall = [c for c in T.NAMES for _ in range(4)]
            deal = random.sample(wall, 13)
        self.drill["deal"] = deal
        self.drill["n"] += 1
        self.show_page(T.drill_page(deal, self.drill["n"]))

    def do_drillpick(self, idx, ms_):
        T = self.T
        deal = self.drill["deal"]
        if not deal or not (0 <= idx < len(T.HANDS)):
            return
        got = {}
        with self.advlock:
            self.cancel = False
            try:
                T.advise(deal, "E", self.args.draws, 800, self.args.top, (), on_results=lambda h, r, w, t: got.update(r=r))
            except Exception as ex:
                print("Drill problem:", ex)
                return
        name = T.HANDS[idx][0]
        rank, pr = T.LAST_RANK.get(name, (99, 0.0))
        top = got["r"][0]
        T.LD["drills"].append({"pick": name, "rank": rank, "ms": ms_, "top1": top["name"], "deal": deal})
        if rank > 1:
            T.LD["quiz"]["wrong"][top["name"]] = T.LD["quiz"]["wrong"].get(top["name"], 0) + 1
        T.ld_save()
        self.show_page(T.drill_result_page(deal, name, rank, pr, ms_, got["r"]))

    def study_note(self):
        j = self.T.STATS_JOB
        if j["on"]:
            return f"Recalculating in the background: {j['done']} of {j['target']} deals done. The page updates when it finishes."
        return ""

    def _learned(self):
        try:
            return len([d for d in self.TU.load().get("done", []) if not str(d).startswith("x_")]) >= 8
        except Exception:
            return False

    def handle_learn(self, act):
        T = self.T
        if act not in ("study", "studycalc"):
            self.study_open = False
        if act.startswith("mode") and act[4:5].isdigit():
            T.LD["mode"] = int(act[4])
            T.LIVE["hints"] = False
            T.learn_apply()
            T.ld_save()
            self.push_bar()
            self.job("refresh")
        elif act == "hints":
            T.LIVE["hints"] = not T.LIVE["hints"]
            T.learn_apply()
            self.push_bar()
            self.job("refresh")
        elif act == "reveal":
            self.reveal(None, None)
        elif act in ("drill", "drillnext"):
            self.start_drill()
        elif act in ("quiz", "quiznext"):
            self.quiz["q"] = T.make_quiz()
            self.show_page(T.quiz_page(self.quiz["q"]))
        elif act in ("progress", "review"):
            self.show_page(T.progress_page())
        elif act in ("fill", "fillnext", "flv0", "flv1") or (act[:2] == "fg" and act[2:].isdigit()):
            if act.startswith("fg"):
                T.LD["fill"]["gaps"] = int(act[2:]) if int(act[2:]) in (2, 3, 4, 6) else 2
                T.ld_save()
            elif act.startswith("flv"):
                T.LD["fill"]["hard"] = act[3:] == "1"
                T.ld_save()
            self.show_page(T.fill_page())
        elif act in ("match", "matchnext"):
            self.show_page(T.match_page())
        elif act in ("study", "studycalc"):
            if act == "studycalc" and not T.STATS_JOB["on"]:
                T.stats_job_start(30)
            self.study_open = True
            self.show_page(T.study_page(T.stats_load(), self.study_note()))
        elif act == "reset":
            T.wr_reset()
            T.LD["games"] = []
            T.ld_save()
            T.rec_reset()
            self.push_bar()
            self.show_page(T.progress_page())
        elif act == "back":
            self.go_back()
        elif act == "tutor":
            self.show_page(self.TU.page(T))
        elif act == "welcome":
            self.show_page(T.page_shell("Welcome", T.welcome_html(False)))

    def poll_flags(self):
        T, f = self.T, self.f
        if f.pop("tutor_play", False):             # tutorial: first game with easier opponents, slower, hints on
            self.set["skill"] = "Beginner"
            self.set["pace"] = 3
            self.set["hint"] = 1
            self.save_settings()
            self.go_game()
            self.emit()
        if f.pop("tutor_show", False):             # "Show Me How to Play": a fresh easy game with a guided tour of the screen
            self.set["skill"] = "Beginner"
            self.set["pace"] = 3
            self.set["hint"] = 1
            self.tour_mark("n", "done")
            self.save_settings()
            self.go_game(tour=True)
            self.emit()
        if f["mj"]:
            f["mj"] = False
            self.do_mahjong()
        if f["wr"] is not None:
            T.wr_set_mode(f["wr"])
            f["wr"] = None
            self.push_bar()
        if self.fill_q:
            while self.fill_q:
                dlt, ok_, hn, stk = self.fill_q.pop(0)
                T.LD["match"]["score"] += dlt
                T.LD["match"]["right" if ok_ else "wrong"] += 1
                fl = T.LD["fill"]
                fl["rounds"] += 1
                fl["right"] += ok_
                fl["streak"] = stk
                fl["best"] = max(fl["best"], stk)
                w = T.LD["quiz"]["wrong"]
                if ok_:
                    if w.get(hn, 0) > 0:
                        w[hn] -= 1
                else:
                    w[hn] = w.get(hn, 0) + 1
            T.ld_save()
        if self.mscore_q:
            while self.mscore_q:
                dlt = self.mscore_q.pop(0)
                T.LD["match"]["score"] += dlt
                T.LD["match"]["right" if dlt > 0 else "wrong"] += 1
            T.ld_save()
        if T.STATS_JOB["on"]:
            try:
                finished = T.stats_job_step()
                if self.study_open and self.view == "other":
                    if finished:
                        self.show_page(T.study_page(T.stats_load(), "Finished. This is your own new ranking."))
                    else:
                        self.web.evaluate("t => { var e=document.getElementById('stjob'); if(e){e.textContent=t;} }", self.study_note())
            except Exception as ex:
                T.STATS_JOB["on"] = False
                print("Hand statistics problem:", ex)
        if f["learn"] is not None:
            a_, f["learn"] = f["learn"], None
            self.handle_learn(a_)
        if f["pick"] is not None:
            a_, f["pick"] = f["pick"], None
            self.reveal(a_[0], a_[1])
        if f["dpick"] is not None:
            a_, f["dpick"] = f["dpick"], None
            self.do_drillpick(a_[0], a_[1])
        if f["qans"] is not None:
            a_, f["qans"] = f["qans"], None
            T.LD["quiz"]["asked"] += 1
            if a_[0]:
                T.LD["quiz"]["right"] += 1
                if T.LD["quiz"]["wrong"].get(a_[1], 0) > 0:
                    T.LD["quiz"]["wrong"][a_[1]] -= 1
            else:
                T.LD["quiz"]["wrong"][a_[1]] = T.LD["quiz"]["wrong"].get(a_[1], 0) + 1
            T.ld_save()
        while self.sess_q:
            a_, n_ = self.sess_q.pop(0)
            if a_ == "add" and T.sess_add(n_):
                if self.adv["res"]:
                    kept = [r for r in self.adv["res"] if r["name"] != n_]
                    self.adv["res"] = kept or self.adv["res"]
                    self.job("refresh")
            elif a_ == "del":
                T.sess_remove(n_)
            self.push_bar()
        if f["swap"] is not None:
            new_, f["swap"] = f["swap"], None
            old_ = T.LIVE.get("rec_name")
            if old_ and new_ != old_ and new_ in T.HAND_NAMES:
                T.sess_remove(old_)
                T.sess_add(new_)
                T.LIVE["alts"] = [a for a in T.LIVE["alts"] if a != new_] + [old_]
                T.LIVE["rec_name"] = new_
                cur = T.ld_cur()
                if cur is not None and cur.get("won"):
                    cur["won_hand"] = new_
                    T.ld_save()
                if self.result_view and self.result_view.get("you"):
                    self.result_view["alts"] = list(T.LIVE["alts"])
                    self.result_view["lines"][0] = f"You won with {new_}."
                    self.emit()
                self.push_bar()
        if f["undo"]:
            f["undo"] = False
            T.wr_undo_win()
            cur = T.ld_cur()
            if cur is not None:
                cur["won"], cur["won_hand"] = False, None
                T.ld_save()
            if T.LIVE.get("rec_name"):
                T.sess_remove(T.LIVE["rec_name"])
            T.LIVE["rec_name"], T.LIVE["alts"] = "", []
            self.push_bar()
        if f["rank"]:
            f["rank"] = False
            self.job("rerank")
            self.set_status("Re-ranking the hands in the background...")

    # ------------------------------------------------------------ the whole program
    def shutdown(self):
        self.quit = True
        try:
            self.elog.write("STOP", "closed normally")
        except Exception:
            pass
        try:
            self.hub.close()
            if self.guest:
                self.guest.close()
        except Exception:
            pass
        try:
            self.T.ld_save()
            self.save_settings()
        except Exception:
            pass
        try:
            self.web.close_window()
        except Exception:
            pass
        webshim.save_now()
        raise webshim.Exit()

    def run(self):
        T, web = self.T, self.web
        try:
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass
        self.TU.players_init(T)
        self.web.theme_id = self.TU.theme_get()
        pass
        T.wr_load()
        T.rec_load()
        T.learn_apply()
        web.set_content(T.INTRO_HTML.replace("@@SESS@@", json.dumps(T.sess_info())))
        while self.f["intro"] is None and not self.f["introquit"]:
            if web.closed.is_set():
                self.shutdown()
            time.sleep(0.15)
        if self.f["introquit"]:
            self.shutdown()
        if self.f["intro"] in ("siam_play", "siam_learn", "siam_online"):          # two-player Siamese: its own page, its own game
            import mj_siam_app
            mj_siam_app.run(self, self.f["intro"] == "siam_learn", self.f["intro"] == "siam_online")
            return
        if self.f["intro"] == "continue":
            T.sess_continue()
        else:
            T.sess_new()
        self.gthread = None
        self._in_adv = False
        webshim.TICKS.append(self._tick)
        self.go_game()
        self.game_main()
        self.shutdown()


def run(T, web, args):
    if web is None:
        web = mj_web.early()
    # tests can ask for a window-less run
    App(T, web, args).run()
