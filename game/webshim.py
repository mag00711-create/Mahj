# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""
webshim.py - lets the desktop game run in a browser, where there are no threads.

The game was written with several threads (the game loop, the hint calculation, the window server).  A browser
gives Python one thread only, so every place that used to wait (sleep, wait for a click, ...) now calls pump(),
which handles what the page sent (clicks, settings) and does the background jobs, then carries on.

HOST (set by the starter) is whatever carries messages to and from the page:
    HOST.wait(ms)   -> JSON text: a list of messages that arrived (waits up to ms for the first one)
    HOST.post(text) -> sends one JSON message to the page
In the browser HOST is a small JavaScript object; the tests use a Python stand-in.
"""
import collections
import json
import time as _real_time
import threading as _real_threading
import queue as _real_queue

HOST = None
HANDLERS = {}                 # name -> function, registered by the game (like the old Web.expose_function)
TICKS = []                    # functions the pump calls about every 0.1 s when it is not nested
NETTICKS = []                 # the network watchers: run on every pump (about every 0.05 s), at any depth, never inside themselves
WORKS = []                    # jobs that may wait for the person (a guest answering the host): run from the top, one at a time
RTC = None                    # set by webnet: takes the page's messages about connections
_msgs = collections.deque()
_timers = []                  # (due, fn)
_depth = 0
_last_tick = 0.0
_last_net = 0.0
_in_net = False
_in_work = False
_save_hook = None
BYTES_TO_PAGE = 0


class Exit(BaseException):
    """Raised to end the game (the old os._exit)."""


def set_host(h):
    global HOST
    HOST = h


def _jdefault(o):
    if hasattr(o, "item"):
        return o.item()
    if hasattr(o, "tolist"):
        return o.tolist()
    return str(o)


def post(obj):
    HOST.post(json.dumps(obj, separators=(",", ":"), default=_jdefault))


def _ingest(ms):
    if HOST is None:
        if ms > 0:
            _real_time.sleep(ms / 1000.0)
        return
    raw = HOST.wait(int(ms))
    if raw:
        for m in json.loads(raw):
            _msgs.append(m)


def _dispatch(m):
    t = m.get("t")
    if t == "call":
        fn = HANDLERS.get(m.get("name"))
        out = None
        if fn is not None:
            try:
                out = fn(*(m.get("args") or []))
            except Exit:
                raise
            except Exception as e:
                import traceback
                traceback.print_exc()
                print("Call", m.get("name"), "failed:", e)
        if not isinstance(out, (dict, list, str, int, float, bool)):
            out = None
        post({"t": "ret", "id": m.get("id"), "v": out})
    elif t == "rtc":
        if RTC is not None:
            RTC(m)
    elif t == "closed":
        _closed.set()


class _Flag:
    def __init__(self):
        self._v = False

    def set(self):
        self._v = True

    def clear(self):
        self._v = False

    def is_set(self):
        return self._v

    def wait(self, timeout=None):
        end = None if timeout is None else _real_time.time() + timeout
        while not self._v:
            if end is not None and _real_time.time() >= end:
                break
            pump(0.02 if end is None else max(0.0, min(0.02, end - _real_time.time())))
        return self._v


_closed = _Flag()


def _run_list(lst):
    for fn in list(lst):
        try:
            if fn() is False and fn in lst:
                lst.remove(fn)
        except Exit:
            raise
        except Exception:
            import traceback
            traceback.print_exc()


def pump(wait_s=0.0):
    """Handle messages and background jobs; if there is nothing to do, wait up to wait_s seconds for something."""
    global _depth, _last_tick, _last_net, _in_net, _in_work
    _depth += 1
    try:
        _ingest(0 if _msgs else wait_s * 1000.0)
        while _msgs:
            _dispatch(_msgs.popleft())
        if _timers:
            now = _real_time.time()
            due = [t for t in _timers if t[0] <= now]
            for t in due:
                _timers.remove(t)
                try:
                    t[1]()
                except Exit:
                    raise
                except Exception as e:
                    print("Timer failed:", e)
        if NETTICKS and not _in_net:
            now = _real_time.time()
            if now - _last_net >= 0.05:
                _last_net = now
                _in_net = True
                try:
                    _run_list(NETTICKS)
                finally:
                    _in_net = False
        if _depth == 1:
            now = _real_time.time()
            if now - _last_tick >= 0.1:
                _last_tick = now
                for fn in list(TICKS):
                    fn()
                if _save_hook:
                    _save_hook()
            if WORKS and not _in_work:
                # A job that waits for the person (a guest's turn) runs here as if it were at the top, so the
                # background jobs (hints, saving) keep going while it waits.
                _in_work = True
                _depth = 0
                try:
                    _run_list(WORKS)
                finally:
                    _depth = 1
                    _in_work = False
    finally:
        _depth -= 1


def sleep(s):
    end = _real_time.time() + max(0.0, float(s))
    while True:
        left = end - _real_time.time()
        if left <= 0:
            break
        pump(min(left, 0.05))
    pump(0)


# ------------------------------------------------------------------ stand-ins for time / threading / queue
class _TimeProxy:
    sleep = staticmethod(sleep)

    def __getattr__(self, n):
        return getattr(_real_time, n)


time = _TimeProxy()


class Empty(Exception):
    pass


class Full(Exception):
    pass


class Queue:
    def __init__(self, maxsize=0):
        self._d = collections.deque()

    def put(self, item, block=True, timeout=None):
        self._d.append(item)

    put_nowait = put

    def get(self, block=True, timeout=None):
        if self._d:
            return self._d.popleft()
        if not block:
            raise Empty
        end = None if timeout is None else _real_time.time() + timeout
        while not self._d:
            if end is not None and _real_time.time() >= end:
                raise Empty
            pump(0.05 if end is None else max(0.0, min(0.05, end - _real_time.time())))
        return self._d.popleft()

    def get_nowait(self):
        if self._d:
            return self._d.popleft()
        raise Empty

    def empty(self):
        return not self._d

    def qsize(self):
        return len(self._d)


class queue:                       # used as the module "queue"
    Queue = Queue
    Empty = Empty
    Full = Full


class _Timer:
    def __init__(self, interval, fn, args=None, kwargs=None):
        self.interval, self.fn = interval, fn
        self.args, self.kwargs = args or (), kwargs or {}
        self.daemon = True
        self._item = None

    def start(self):
        self._item = (_real_time.time() + self.interval, lambda: self.fn(*self.args, **self.kwargs))
        _timers.append(self._item)

    def cancel(self):
        if self._item in _timers:
            _timers.remove(self._item)


class _Thread:
    """There are no threads in the browser. Starting one does nothing; the game is arranged not to need them."""

    def __init__(self, target=None, args=(), kwargs=None, daemon=None, name=None):
        self.target, self.name = target, name

    def start(self):
        print("Thread not started in the browser:", getattr(self.target, "__name__", self.target))

    def join(self, timeout=None):
        pass

    def is_alive(self):
        return False


class _Threading:
    Lock = staticmethod(_real_threading.Lock)
    RLock = staticmethod(_real_threading.RLock)
    Condition = _real_threading.Condition
    Event = _Flag
    Thread = _Thread
    Timer = _Timer
    excepthook = None

    @staticmethod
    def current_thread():
        return _real_threading.current_thread()

    def __getattr__(self, n):
        return getattr(_real_threading, n)


threading = _Threading()


# ------------------------------------------------------------------ files that must survive a reload
_seen = {}
_data_dir = None
_code_ext = (".py", ".npz", ".png", ".html", ".js", ".pyc")
_code_names = ("manifest.json", "update.json")


def _is_code(n):
    return n.endswith(_code_ext) or n in _code_names
_last_save = 0.0


def watch_files(dirpath):
    """Every few seconds, send the page any data file (settings, records, players) that changed, so it can keep it."""
    global _data_dir, _save_hook
    import os
    _data_dir = dirpath
    for n in os.listdir(dirpath):
        p = os.path.join(dirpath, n)
        if os.path.isfile(p) and not _is_code(n):
            st = os.stat(p)
            _seen[n] = (st.st_mtime, st.st_size)
    _save_hook = _save_changed


def _save_changed(force=False):
    global _last_save
    import os
    import base64
    now = _real_time.time()
    if not force and now - _last_save < 3.0:
        return
    _last_save = now
    out = {}
    try:
        for n in os.listdir(_data_dir):
            p = os.path.join(_data_dir, n)
            if not os.path.isfile(p) or _is_code(n):
                continue
            st = os.stat(p)
            key = (st.st_mtime, st.st_size)
            if _seen.get(n) != key:
                _seen[n] = key
                with open(p, "rb") as f:
                    out[n] = base64.b64encode(f.read()).decode("ascii")
    except Exception as e:
        print("Could not check data files:", e)
    if out:
        post({"t": "save", "files": out})


def restore_files(dirpath, files):
    import os
    import base64
    for n, b in (files or {}).items():
        if "/" in n or "\\" in n or _is_code(n):
            continue
        with open(os.path.join(dirpath, n), "wb") as f:
            f.write(base64.b64decode(b))


def save_now():
    if _data_dir:
        _save_changed(True)


def reload_page():
    post({"t": "reload"})
