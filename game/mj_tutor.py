# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""
mj_tutor.py - the step-by-step "Learn to play" tutorial (TEST BUILD).

Everything about the tutorial lives in this file.  Trainer.py / mj_app.py only add a menu button and three small
handlers (tutor_save, tutor_book, tutor_play).  The lessons themselves run in the page (no game needed).
"""
import json
import re
from html import escape
from pathlib import Path

BASE = Path(__file__).resolve().parent
TUTOR_FILE = BASE / "tutor.json"


PLAYERS_FILE = BASE / "players.json"
_CUR = {"name": ""}


def clean_name(n):
    return re.sub(r"[^\w \-']", "", str(n or ""), flags=re.U).strip()[:16]


def _slug(n):
    return re.sub(r"[^a-z0-9]+", "_", n.lower()).strip("_")[:24] or "player"


AVATAR_FILE = BASE / "avatars.json"


def avatar_all():
    try:
        d = json.loads(AVATAR_FILE.read_text("utf-8"))
        return {str(k): int(v) for k, v in d.items() if 0 <= int(v) < 100}
    except Exception:
        return {}


def avatar_get(name):
    """The chosen avatar number for this player, as a face seed (0 = none chosen)."""
    v = avatar_all().get(clean_name(name).lower())
    return 10000000 + v if v is not None else 0


def avatar_set(name, v):
    d = avatar_all()
    d[clean_name(name).lower()] = int(v)
    try:
        AVATAR_FILE.write_text(json.dumps(d), "utf-8")
    except Exception:
        pass


def players_get():
    """{'cur': name in use ('' = no name), 'list': saved names}."""
    lst, cur = [], ""
    try:
        d = json.loads(PLAYERS_FILE.read_text("utf-8"))
        for x in d.get("list", []):
            x = clean_name(x)
            if x and x.lower() not in [y.lower() for y in lst]:
                lst.append(x)
        cur = clean_name(d.get("cur", ""))
    except Exception:
        pass
    if cur and cur.lower() not in [y.lower() for y in lst]:
        lst.append(cur)
    av = avatar_all()
    return {"cur": cur, "list": lst[:30], "av": {n: av[n.lower()] for n in lst if n.lower() in av}}


def _pdir(name):
    return BASE / "players" / _slug(name)


def tutor_file():
    n = _CUR["name"]
    return TUTOR_FILE if not n else _pdir(n) / "tutor.json"


def _apply(T, name):
    """Point the lesson record and the learning record at this player's own files."""
    _CUR["name"] = name
    if name:
        try:
            _pdir(name).mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
    T.LEARN_FILE = (BASE / "learndata.json") if not name else _pdir(name) / "learndata.json"
    T.ld_reset()
    T.ld_load()


def players_init(T):
    _apply(T, players_get()["cur"])


def shared_exists():
    """Is there an old shared (no-name) record on this computer?"""
    try:
        for f in (BASE / "learndata.json", TUTOR_FILE):
            if f.exists() and f.stat().st_size > 40:
                return True
    except Exception:
        pass
    return False


THEMES_FILE = BASE / "themes.json"


def theme_get():
    """The colour theme of the player in use (new players start on Plum)."""
    try:
        d = json.loads(THEMES_FILE.read_text("utf-8"))
        t = d.get(_CUR["name"].lower(), "plum")
        return t if t in ("classic", "dark", "sunset", "midnight", "casino", "slate", "ocean", "plum") else "plum"
    except Exception:
        return "plum"


def theme_set(tid):
    try:
        d = json.loads(THEMES_FILE.read_text("utf-8"))
    except Exception:
        d = {}
    d[_CUR["name"].lower()] = str(tid)
    try:
        THEMES_FILE.write_text(json.dumps(d), "utf-8")
    except Exception:
        pass


def players_reset(T):
    """Remove every saved name with each player's records, lesson progress, theme and the session wins."""
    import shutil
    shutil.rmtree(BASE / "players", ignore_errors=True)
    for f in (PLAYERS_FILE, THEMES_FILE, BASE / "learndata.json", TUTOR_FILE, BASE / "session.json"):
        try:
            f.unlink()
        except Exception:
            pass
    try:
        T.SESSION.update({"started": 0.0, "last": 0.0, "won": []})
    except Exception:
        pass
    _apply(T, "")
    return players_get()


def players_set(T, name, adopt=False):
    name = clean_name(name)
    if not name:
        return players_get()                              # a name is compulsory
    st = players_get()
    try:
        T.ld_save()                                       # keep the player who is leaving
    except Exception:
        pass
    if name and name.lower() not in [y.lower() for y in st["list"]]:
        st["list"].append(name)
    elif name:
        name = [y for y in st["list"] if y.lower() == name.lower()][0]
    try:
        PLAYERS_FILE.write_text(json.dumps({"cur": name, "list": st["list"]}), "utf-8")
    except Exception:
        pass
    if adopt:                                             # the old shared record becomes this player's
        try:
            import shutil
            d = _pdir(name)
            d.mkdir(parents=True, exist_ok=True)
            for src, nm in ((BASE / "learndata.json", "learndata.json"), (TUTOR_FILE, "tutor.json")):
                if src.exists() and not (d / nm).exists():
                    shutil.copyfile(src, d / nm)
        except Exception:
            pass
    _apply(T, name)
    return players_get()


def reset(T, what="lessons"):
    """Start again: 'lessons' clears the lesson ticks and Choosing a hand scores; 'all' clears the practice record too."""
    try:
        tf = tutor_file()
        tf.parent.mkdir(parents=True, exist_ok=True)
        tf.write_text(json.dumps({"done": [], "rule": None, "fam": {}, "mast": {}, "hook": {}, "conf": {}}), "utf-8")
        if what == "all":
            T.ld_reset()
            T.ld_save()
    except Exception:
        pass
    return {"ok": True}


def _fam(f):
    out = {}
    try:
        for k, v in (f or {}).items():
            out[str(k)[:20]] = [max(0, int(v[0])), max(0, int(v[1]))]
    except Exception:
        pass
    return dict(list(out.items())[:12])


def _hook(m):
    """The player's own memory hook for each hand (short text)."""
    out = {}
    try:
        for k, v in (m or {}).items():
            t = str(v).strip()[:60]
            if t:
                out[str(k)[:40]] = t
    except Exception:
        pass
    return dict(list(out.items())[:150])


def _conf(m):
    """Pairs of hands the player has confused: 'A||B' -> count."""
    out = {}
    try:
        for k, v in (m or {}).items():
            if "||" in str(k):
                out[str(k)[:90]] = min(99, max(1, int(v)))
    except Exception:
        pass
    return dict(list(out.items())[:60])


def _mast(m):
    """Which hands this player has learned: name -> {l: times right on separate days (0-3), d: next review time (ms), t: last time}."""
    out = {}
    try:
        for k, v in (m or {}).items():
            out[str(k)[:40]] = {"l": min(3, max(0, int(v["l"]))), "d": max(0, int(v["d"])), "t": max(0, int(v.get("t", 0)))}
    except Exception:
        pass
    return dict(list(out.items())[:200])


INIT_JS = "setView('home');"


def load():
    try:
        d = json.loads(tutor_file().read_text("utf-8"))
        if isinstance(d.get("done"), list):
            rule = d.get("rule") if d.get("rule") in ("yes", "no") else None
            return {"done": [str(x) for x in d["done"]][:120], "rule": rule, "fam": _fam(d.get("fam")), "mast": _mast(d.get("mast")), "hook": _hook(d.get("hook")), "conf": _conf(d.get("conf"))}
    except Exception:
        pass
    return {"done": [], "rule": None, "fam": {}, "mast": {}, "hook": {}, "conf": {}}


def save(d):
    try:
        d = d or {}
        done = [str(x) for x in d.get("done", [])][:120]
        rule = d.get("rule") if d.get("rule") in ("yes", "no") else None
        tf = tutor_file()
        tf.parent.mkdir(parents=True, exist_ok=True)
        tmp = tf.with_suffix(".tmp")
        tmp.write_text(json.dumps({"done": done, "rule": rule, "fam": _fam(d.get("fam")), "mast": _mast(d.get("mast")), "hook": _hook(d.get("hook")), "conf": _conf(d.get("conf"))}), "utf-8")
        tmp.replace(tf)
    except Exception:
        pass
    return {"ok": True}


def book(T):
    """The Book button: every hand in the book's own families (cross-filed), easiest first, tap a hand to open it."""
    import mj_book

    def card(i):
        name, page_, expo, _g, desc = T.HANDS[i]
        try:
            sm = T.study_sample(i)
            row = T.finished_row_html(sm, None, 72, plain=True) if sm else ""
        except Exception:
            row = ""
        ex = " &middot; pungs may be picked up" if expo else " &middot; concealed: no pungs picked up"
        return (f'<div class="bkd">{escape(desc)}</div>{mj_book.mixed_note(desc)}<div class="bkh"><small>(book page {page_}){ex}</small></div>{row}')
    return {"html": mj_book.panel_html(T, card, T.stats_load())}


def _face_js():
    """The game's own avatar drawing code, so the lesson characters look like the opponents."""
    try:
        import mj_page
        js = mj_page.GAME_JS
        a = js.index("function rng(seed)")
        b = js.index("/* ---------- rack model")
        return js[a:b]
    except Exception:
        return "function face(seed,mood){return '';}"


def page(T):
    d = load()
    import mj_choose
    import mj_learn
    import mj_setup
    try:
        stats = T.stats_load()
    except Exception:
        stats = None
    body = BODY + ("<script>var DONE=" + json.dumps(d["done"]) + ";var RULE=" + json.dumps(d["rule"]) + ";var FAMP="
                   + json.dumps(d["fam"]) + ";var MAST=" + json.dumps(d["mast"]) + ";var HK=" + json.dumps(d["hook"]) + ";var CF=" + json.dumps(d["conf"]) + ";var FAMCARD=" + json.dumps(T.family_card_doc()).replace("<", "\\u003c") + ";var LHF=" + mj_learn.data(T) + ";var PL=" + json.dumps(players_get()) + ";var CHD=" + mj_choose.data(T, stats) + ";"
                   + _face_js() + JS + mj_choose.JS + mj_learn.JS + mj_setup.JS + INIT_JS + "</script>")
    return T.page_shell("Tutorial", "<style>" + CSS + "</style>" + body, hub=True)


CSS = r"""
#lpage{max-width:1260px}
@media(min-width:1500px){#lpage{max-width:1640px}}
.hubwrap{display:flex;gap:16px;align-items:flex-start}
.hubnav{display:none !important}
#side{flex:0 0 288px;width:288px;box-sizing:border-box;position:sticky;top:8px;max-height:calc(100vh - 16px);overflow-y:auto;background:#1d2c23;border:1px solid #3a5443;border-radius:12px;padding:10px}
#mainc{flex:1;min-width:0}
#mbtn{display:none;margin-bottom:8px}#mbtn .tbtn{margin-right:6px}
body.sidemin #side{display:none}body.sidemin #mbtn{display:inline-block}
@media(max-width:900px){.hubwrap{display:block}#side{display:none}#mbtn{display:inline-block}body.sideopen #side{display:block;position:fixed;left:8px;top:8px;bottom:8px;max-height:none;z-index:150;box-shadow:0 0 40px #000}}
.sbtop{display:flex;align-items:center;gap:6px;margin-bottom:8px}
.sbback{background:#2b3d31;color:#eee;border:1px solid #4d6a57;border-radius:6px;font-size:12px;padding:4px 7px;cursor:pointer;white-space:nowrap}.sbback:hover{background:#3b5a46}
.sbhome{flex:1;text-align:left;background:none;border:0;color:#ffd54a;font-size:15px;font-weight:700;cursor:pointer;padding:2px 4px}
.sbmin{background:#2b3d31;color:#eee;border:1px solid #4d6a57;border-radius:6px;width:30px;height:28px;cursor:pointer}
.sbq{width:100%;box-sizing:border-box;font-size:14px;padding:6px 9px;border-radius:8px;border:1px solid #4d6a57;background:#14201a;color:#eee;margin-bottom:8px}
.sbcont{display:block;width:100%;text-align:left;background:#1f8f4a;color:#fff;border:1px solid #39ff6a;border-radius:8px;padding:8px 10px;font-size:14px;cursor:pointer;font-weight:600;margin-bottom:6px}
.sbcont small{display:block;font-weight:400;color:#d9ffe6;font-size:12px}
.sbrev{display:block;width:100%;text-align:left;background:#33301a;color:#ffe9a6;border:1px solid #ffd54a;border-radius:8px;padding:6px 10px;font-size:13px;cursor:pointer;margin-bottom:6px}
.sbprog{font-size:12px;color:#9fb3a5;margin:2px 0 8px}.sbprog .pb{height:6px;border-radius:3px;background:#14211a;overflow:hidden;margin-top:3px}.sbprog .pb i{display:block;height:100%;background:#39ff6a}
.sbs{margin:4px 0}
.sbsh{width:100%;display:flex;align-items:center;gap:8px;background:#24342a;border:1px solid #3a5443;border-radius:8px;padding:7px 8px;color:#eee;font-size:14px;cursor:pointer;text-align:left}
.sbsh.open{border-color:#ffd54a}
.sbn{width:22px;height:22px;border-radius:50%;background:#2f4a38;color:#ffd54a;display:inline-flex;align-items:center;justify-content:center;font-size:12px;font-weight:700;flex:none}
.sbt{flex:1}.sbc{font-size:12px;color:#9fb3a5}
.sbl2{margin:2px 0 4px 10px;border-left:2px solid #3a5443;padding-left:6px}
.sbi{display:flex;gap:6px;width:100%;text-align:left;background:none;border:0;color:#cfe3d4;font-size:13px;padding:4px 6px;border-radius:6px;cursor:pointer}
.sbi:hover{background:#2b3d31}.sbi.on{background:#1f5a34;color:#fff}.sbi .mk{width:14px;flex:none;color:#39ff6a}
.sbh2{font-size:11px;color:#9fb3a5;letter-spacing:.1em;text-transform:uppercase;margin:10px 4px 2px;border-top:1px solid #3a5443;padding-top:8px}
.sbft{border-top:1px solid #3a5443;margin-top:10px;padding-top:8px;font-size:12px;color:#b9c9bd}
.sbft a{color:#ffd54a;cursor:pointer;text-decoration:underline}
.stgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:10px;margin:10px 0}
.stc{text-align:left;background:#1d2c23;border:1px solid #4d6a57;border-radius:12px;padding:12px 14px;color:#eee;cursor:pointer;font-size:15px}
.stc:hover{border-color:#ffd54a;background:#2b3d31}
.stc .sn2{display:inline-flex;width:26px;height:26px;border-radius:50%;background:#2f4a38;color:#ffd54a;align-items:center;justify-content:center;font-weight:700;margin-right:8px}
.stc b{font-size:17px}.stc p{font-size:14px;color:#b9c9bd;margin:6px 0}.stc .sm{font-size:12px;color:#9fb3a5}
.stc .pb{height:6px;border-radius:3px;background:#14211a;overflow:hidden;margin-top:8px}.stc .pb i{display:block;height:100%;background:#39ff6a}
.tt{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:2px 0 8px}
.tt h1{margin:0;font-size:24px}
.tbadge{font-size:11px;font-weight:700;letter-spacing:.08em;background:#ff9800;color:#2b1700;border-radius:6px;padding:2px 7px}
.tt .sp{flex:1}
.tbtn{background:#2b3d31;color:#eee;border:1px solid #4d6a57;border-radius:8px;padding:6px 12px;font-size:14px;cursor:pointer}
.tbtn:hover{border-color:#ffd54a;background:#3b5a46}

.tp{background:#24342a;border:1px solid #3a5443;color:#b9c9bd;border-radius:16px;padding:5px 12px;font-size:13px;cursor:pointer}
.tp.cur{border-color:#ffd54a;color:#ffd54a}
.tp.done{background:#1f5a34;border-color:#39ff6a;color:#e8ffe8}
.tp.done::before{content:"\2713 "}
.tcard{background:#2b3d31;border:1px solid #4d6a57;border-radius:12px;padding:16px 20px 18px;min-height:230px}
.tcard h2{margin:0 0 8px;color:#ffd54a;font-size:21px;border:0;padding:0}
.tcard p{font-size:17px;line-height:1.5;margin:8px 0}
.stepno{font-size:12px;color:#9fb3a5;margin-bottom:6px}
.tiles{display:flex;flex-wrap:wrap;gap:5px;align-items:flex-end;margin:10px 0}
.tiles.grp{background:#1d2c23;border:1px solid #3a5443;border-radius:10px;padding:8px 10px;display:inline-flex;margin:6px 8px 6px 0}
.tiles.clickable{cursor:pointer}
.tiles.clickable:hover{border-color:#ffd54a}
.tiles.sel{border-color:#ffd54a;background:#2c3a22}
.tiles.good{border-color:#39ff6a;background:#12331f}
.tiles.bad{border-color:#ff5252;background:#3a1a1a}
.lab2{font-size:12px;color:#9fb3a5;text-transform:uppercase;letter-spacing:.06em;margin:4px 0 0}
.tnav{display:flex;gap:10px;align-items:center;margin-top:14px;flex-wrap:wrap}
.tgo{background:#1f8f4a;color:#fff;border:1px solid #39ff6a;border-radius:8px;padding:9px 20px;font-size:16px;cursor:pointer;font-weight:600}
.tgo:disabled{opacity:.4;cursor:default}
.tskip{background:none;border:0;color:#9fb3a5;font-size:13px;text-decoration:underline;cursor:pointer;margin-left:auto}
.fb{margin:10px 0 0;padding:9px 13px;border-radius:8px;font-size:16px;line-height:1.45}
.fb.ok{background:#12331f;border:1px solid #39ff6a;color:#d9ffe6}
.fb.no{background:#33261a;border:1px solid #ffb74d;color:#ffe9cc}
.pop{display:inline-block;animation:pop .5s ease-out}
@keyframes pop{0%{transform:scale(.4);opacity:0}60%{transform:scale(1.25)}100%{transform:scale(1);opacity:1}}
.tin{display:inline-block;animation:tin .45s ease-out both}
@keyframes tin{0%{opacity:0;transform:translateY(-14px)}100%{opacity:1;transform:none}}
.big{font-size:34px;font-weight:800;color:#39ff6a;text-shadow:0 0 14px #39ff6a88;margin:8px 0}
.gl{border-bottom:1px dotted #ffd54a;cursor:help;position:relative}
.gl:hover::after,.gl:focus::after{content:attr(data-d);position:absolute;left:0;top:1.5em;z-index:20;background:#000;color:#fff;border:1px solid #ffd54a;border-radius:6px;padding:6px 9px;width:230px;font-size:13px;line-height:1.35;white-space:normal;box-shadow:0 4px 14px #000a}
.score{float:right;font-size:14px;color:#ffd54a}
.ov{position:fixed;inset:0;background:#000c;z-index:200;display:none;align-items:center;justify-content:center}
.win{position:relative;display:flex;flex-direction:column;width:min(980px,95vw);height:92vh;background:#1e2b22;border:2px solid #4d6a57;border-radius:12px;box-shadow:0 10px 40px #000}
.wh{padding:12px 18px 8px;border-bottom:1px solid #3a5443;flex:none}
.wt{display:flex;align-items:center;justify-content:space-between;gap:10px}
.wt h2{margin:0;border:0;color:#ffd54a}
.whint{margin:4px 0 6px;color:#b9c9bd;font-size:14px}
.wb{flex:1;overflow-y:scroll;padding:8px 18px 20px;outline:none}
.wb::-webkit-scrollbar{width:18px}.wb::-webkit-scrollbar-track{background:#14201a;border-left:1px solid #3a5443}
.wb::-webkit-scrollbar-thumb{background:#7fae8c;border-radius:9px;border:3px solid #14201a}.wb::-webkit-scrollbar-thumb:hover{background:#a8d8b4}
.wsc{position:absolute;right:34px;bottom:16px;display:flex;flex-direction:column;gap:8px}
.wsc button{width:46px;height:46px;border-radius:50%;border:2px solid #e8c66a;background:#1f5a2e;color:#fff;font-size:18px;cursor:pointer;box-shadow:0 3px 10px #000a}
.wsc button:hover{background:#2a7a3e}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:4px}
.chips button{background:#2b3d31;color:#eee;border:1px solid #4d6a57;border-radius:14px;padding:3px 10px;font-size:13px;cursor:pointer}
.chips button.on{background:#1f5a2e;border-color:#39ff6a}.chips button:hover{border-color:#ffd54a}
.chips .sepc{width:8px}
.bk{background:#2b3d31;border-radius:8px;padding:8px 12px;margin:8px 0}
.bkh b{color:#ffd54a;font-size:16px}.bkh small{color:#aab}
.bkd{color:#cfe0d4;font-size:14px;margin:2px 0 4px}
#bksearch{width:100%;box-sizing:border-box;font-size:16px;padding:7px 10px;border-radius:8px;border:1px solid #4d6a57;background:#14201a;color:#eee;margin:6px 0 8px}
.sheet td{padding:5px 12px 5px 0;vertical-align:middle;font-size:15px}
.sheet h3{margin:12px 0 4px;color:#ffd54a;font-size:16px}
.hsec{color:#ffd54a;font-size:13px;letter-spacing:.1em;text-transform:uppercase;border-top:1px solid #4d6a57;margin:16px 0 8px;padding-top:10px}
.hrow{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;background:#1d2c23;border:1px solid #3a5443;border-radius:10px;padding:10px 14px}
.hgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px}
.hc{position:relative;text-align:left;display:flex;flex-direction:column;justify-content:flex-start;align-items:flex-start;background:#1d2c23;color:#eee;border:1px solid #4d6a57;border-radius:10px;padding:10px 34px 10px 12px;cursor:pointer;font-size:15px}
.hc small{display:block;color:#b9c9bd;font-size:12px;margin-top:3px;line-height:1.35}
.hc:hover{border-color:#ffd54a;background:#2b3d31}
.hc .tk{position:absolute;right:10px;top:8px;color:#39ff6a;font-weight:700}
.steps5{margin:6px 0 0 18px;padding:0;font-size:15px;line-height:1.5}

.lt{display:inline-block;cursor:pointer;border:2px solid transparent;border-radius:8px;padding:2px}
.lt:hover{border-color:#ffd54a}.lt.sel{border-color:#ffd54a;background:#3a4a22}.lt.good{border-color:#39ff6a;background:#12331f}.lt.bad{border-color:#ff5252;background:#3a1a1a}
.tbtn.sel{border-color:#39ff6a;background:#1f5a34}
.scn{background:#17251d;border:1px solid #3a5443;border-radius:12px;padding:10px 12px;position:relative}
.seats{display:flex;justify-content:space-around;gap:8px}
.seat{text-align:center;position:relative;width:30%}
.avw{display:inline-block}
.av,.mefc{display:inline-block;width:56px;height:56px;border-radius:50%;overflow:hidden;background:#2b3d31;border:2px solid #4d6a57}
.av svg,.mefc svg{width:100%;height:100%}
.av.thr{animation:thr .6s ease-out}
@keyframes thr{0%{transform:none}30%{transform:translateY(8px) scale(.95)}60%{transform:translateY(-10px) scale(1.12) rotate(-6deg)}100%{transform:none}}
.sn{font-size:13px;color:#b9c9bd}
.bub{display:none;position:relative;background:#fff;color:#111;border-radius:12px;padding:4px 10px;font-size:14px;margin:4px auto 0;max-width:95%;box-shadow:0 2px 8px #0008}
.bub.on{display:inline-block;animation:tin .3s ease-out both}
.bub.me{margin:0 0 0 10px}
.mid{margin:8px 0;text-align:center;min-height:70px;background:#1d3a2a;border-radius:10px;padding:4px}
.pilelab{font-size:11px;color:#7f9a88;text-transform:uppercase;letter-spacing:.08em}
.pile{display:flex;justify-content:center;gap:6px;min-height:56px}
.pt{display:inline-block}.pt.fresh{outline:2px solid #ffd54a;border-radius:6px}
.me{margin-top:6px}.mel{display:flex;align-items:center;gap:8px;margin-bottom:4px}
.mefc{width:36px;height:36px}
.sets{display:flex;gap:10px;flex-wrap:wrap}
.xs{border:1px dashed #ffd54a;border-radius:8px;padding:2px 6px}.xl{font-size:10px;color:#ffd54a;text-transform:uppercase}
.ht{display:inline-block;border-radius:6px;border:2px solid transparent}
.ht.pk{cursor:pointer}.ht.pk:hover{border-color:#ffd54a;transform:translateY(-4px)}.ht.bad{border-color:#ff5252}
.acts{display:flex;gap:10px;margin-top:10px;min-height:42px}
.cap{margin-top:8px;font-size:16px;line-height:1.45;min-height:46px;color:#e8f2ea}
"""

BODY = r"""
<div class="hubwrap"><div id="side"><div class="sbtop"><button class="sbhome" onclick="home()">Learn to play</button><button class="sbback" onclick="if(window.py_learn){py_learn('back');}" title="Back to the game">&larr; Back to game</button><button class="sbmin" onclick="sideMin()" title="Hide the menu">&laquo;</button></div>
<input id="sbq" class="sbq" placeholder="Find a hand or a word" oninput="sbFind(this.value)"><div id="sbl"></div></div>
<div id="mainc"><div id="mbtn"><button class="tbtn" onclick="sideOpen()">&#9776; Menu</button> <button class="tbtn" onclick="if(window.py_learn){py_learn('back');}">&larr; Back to game</button></div><div class="tcard" id="tcard"></div></div></div>
<button id="bkbtn" style="display:none"></button><button id="chbtn" style="display:none"></button>
<div class="ov" id="ovb" onclick="if(event.target===this){ovHide('ovb')}"><div class="win">
<div class="wh"><div class="wt"><h2>The book of hands</h2><button class="tbtn" onclick="ovHide('ovb')">&larr; Back to the hub</button></div>
<p class="whint">Scroll with the mouse wheel or the &uarr; &darr; keys (PageUp, PageDown, Home and End work too). Press Esc to close.</p>
<input id="bksearch" placeholder="Search by name..." oninput="bkFilter()"><div class="chips" id="bkchips"></div></div>
<div class="wb" id="bkbody" tabindex="0">Loading...</div><div class="wsc"><button onclick="wscr(-1)" title="Up a page">&#9650;</button><button onclick="wscr(1)" title="Down a page">&#9660;</button></div></div></div>
<div class="ov" id="ovp" onclick="if(event.target===this){ovHide('ovp')}"><div class="win">
<div class="wh"><div class="wt"><h2>Family card</h2><button class="tbtn" onclick="fcPrint()">&#128424; Print</button> <button class="tbtn" onclick="ovHide('ovp')">&larr; Back to the hub</button></div>
<p class="whint">A one-page card of the book's hand families, to print and keep beside you.</p></div>
<div class="wb" style="padding:0"><iframe id="fcf" style="width:100%;height:100%;min-height:60vh;border:0;background:#fff"></iframe></div></div></div>
<div class="ov" id="ovc" onclick="if(event.target===this){ovHide('ovc')}"><div class="win">
<div class="wh"><div class="wt"><h2>Cheat sheet</h2><button class="tbtn" onclick="ovHide('ovc')">&larr; Back to the hub</button></div>
<p class="whint">Scroll with the mouse wheel or the &uarr; &darr; keys. Press Esc to close.</p></div>
<div class="wb" id="chbody" tabindex="0"></div><div class="wsc"><button onclick="wscr(-1)" title="Up a page">&#9650;</button><button onclick="wscr(1)" title="Down a page">&#9660;</button></div></div></div>
"""

JS = r"""
function $(i){return document.getElementById(i);}
var GL={terminals:'The 1s and 9s of each suit. They sit at the edge, so a 1 only fits in 1-2-3 and a 9 only in 7-8-9, which makes them harder to finish.',chow:'Three tiles in a row from one suit, like 3-4-5 Bamboo.',pung:'Three identical tiles.',kong:'Four identical tiles. It counts as one set.',
 pair:'Two identical tiles. A winning hand has one pair.',suit:'Bamboo, Character and Circle are the three suits, numbered 1 to 9.',
 honours:'Winds (East, South, West, North) and Dragons (Red, Green, White). They have no numbers, so they never form chows.',
 discard:'A tile thrown face up on to the table.',set:'A chow, pung or kong.','mixed chow':'Three numbers in a row, one from each suit, like 3 Bamboo, 4 Character, 5 Circle.',
 'Mah Jong':'Calling out that your hand is complete and matches the book. You win.',exposed:'A set made with a discard and laid face up for everyone to see.',
 concealed:'Made only from tiles you drew yourself, kept hidden in your hand.'};
function G(s){return s.replace(/\[\[([^\]]+)\]\]/g,function(m,w){var k=w.toLowerCase();var d=GL[k]||GL[w]||'';return '<span class="gl" tabindex="0" data-d="'+d.replace(/"/g,'&quot;')+'">'+w+'</span>';});}
function T(c,h){var s=c.charAt(c.length-1);if(c.length==2&&/\d/.test(c.charAt(0))){}else{s='H';}
 return '<span class="t s'+s+'" style="--h:'+(h||60)+'px"><img src="tiles/'+c+'.png" alt="'+c+'" onerror="this.parentNode.classList.add(\'x\');this.remove()"><b>'+c+'</b></span>';}
function TS(str,h){return str.split(' ').filter(Boolean).map(function(c){return T(c,h);}).join('');}
function GR(str,cls,h,attrs){return '<div class="tiles grp '+(cls||'')+'" '+(attrs||'')+'>'+TS(str,h)+'</div>';}
function rnd(n){return Math.floor(Math.random()*n);}
function pick(a){return a[rnd(a.length)];}
function shuf(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=rnd(i+1),t=a[i];a[i]=a[j];a[j]=t;}return a;}
function sleep(ms){return new Promise(function(r){setTimeout(r,ms);});}
var SU=['B','C','O'],SNAME={B:'Bamboo',C:'Character',O:'Circle'};
function num(c){return parseInt(c,10);}function su(c){return c.charAt(c.length-1);}
var HON=['E','S','W','N','GD','RD','WD'];
var TNAME={E:'East wind',S:'South wind',W:'West wind',N:'North wind',GD:'Green Dragon',RD:'Red Dragon',WD:'White Dragon'};
function tname(c){if(TNAME[c]){return TNAME[c];}return num(c)+' '+SNAME[su(c)];}
function tkind(c){if(/^\d/.test(c)){return SNAME[su(c)];}return /D$/.test(c)?'Dragon':'Wind';}
/* ---- what is this group of tiles? (used for friendly feedback) */
function describe(g){
 var a=g.split(' ');var n=a.length;
 if(n==2&&a[0]==a[1]){return {k:'pair',t:'That is a <b>pair</b>: two the same.'};}
 if(n==3&&a[0]==a[1]&&a[1]==a[2]){return {k:'pung',t:'That is a <b>pung</b>: three the same.'};}
 if(n==4&&a[0]==a[1]&&a[1]==a[2]&&a[2]==a[3]){return {k:'kong',t:'That is a <b>kong</b>: four the same.'};}
 if(n==3&&a.every(function(c){return /^\d/.test(c);})){
  var ns=a.map(num).sort(function(x,y){return x-y;}),ss={};a.forEach(function(c){ss[su(c)]=1;});
  var run=ns[1]==ns[0]+1&&ns[2]==ns[1]+1;
  if(run&&Object.keys(ss).length==1){return {k:'chow',t:'That is a <b>chow</b>: three in a row, all one suit.'};}
  if(run&&Object.keys(ss).length==3){return {k:'mixed',t:'That is a <b>mixed chow</b>: three in a row, but each from a different suit.'};}
  if(run){return {k:'none',t:'Those are in a row, but the suits are mixed up. A chow needs one suit, or one of each suit for a mixed chow.'};}
  if(Object.keys(ss).length==1){return {k:'none',t:'Same suit, but the numbers are not in a row (there is a gap).'};}
 }
 return {k:'none',t:'That is not a set. Sets are in a row (chow), or all the same (pung, kong, pair).'};}
/* ---- state and trail */
var LESSONS=[
 {id:'tiles',t:'The tiles'},{id:'chow',t:'Chow'},{id:'pung',t:'Pung'},{id:'kong',t:'Kong'},{id:'pair',t:'Pair'},{id:'mixed',t:'Mixed chow'},
 {id:'pickup',t:'Picking up discards'},{id:'concealed',t:'Concealed or exposed'},{id:'hands',t:'Putting it together'},{id:'turn',t:'A turn'},
 {id:'spot',t:'Spot the set'},{id:'fix',t:'Fix the hand'},{id:'check',t:'Quick check'},{id:'play',t:'Your first game'}];
var cur=-1,steps=[],si=0,SC=0;
function saveDone(){if(window.py_tutor_save){py_tutor_save({done:DONE,rule:RULE,fam:(window.FAMP||{}),mast:(window.MAST||{}),hook:(window.HK||{}),conf:(window.CF||{})});}}
function isDone(id){return DONE.indexOf(id)>=0;}
function markDone(id){if(!isDone(id)){DONE.push(id);saveDone();}drawTrail();}
function drawTrail(){drawSide();}
/* ---- the step player */
function openLesson(i){window.NOALLOW=false;VIEW='lesson';cur=i;si=0;steps=buildLesson(LESSONS[i].id);sbOpen(LESSONS===MAINL?1:2);drawTrail();show();window.scrollTo(0,0);document.body.classList.remove('sideopen');}
function head(){return '<div class="stepno">'+(LESSONS===MAINL?'Stage 1 &middot; Lesson '+(cur+1)+' of '+LESSONS.length:'Stage 2 &middot; Choosing a hand &middot; part '+(cur+1)+' of '+LESSONS.length)+' &middot; '+LESSONS[cur].t+(steps.length>1?' &middot; step '+(si+1)+' of '+steps.length:'')+'</div>';}
function nav(extra,canNext){var last=si>=steps.length-1;
 return '<div class="tnav">'+(si>0?'<button class="tbtn" onclick="back()">&larr; Back</button>':'')+(extra||'')+
  '<button class="tgo" id="nx" '+(canNext?'':'disabled')+' onclick="next()">'+(last?'Finish lesson':'Next &rarr;')+'</button>'+
  '<button class="tskip" onclick="skip()">Skip lesson</button></div>';}
function show(){SC++;var s=steps[si];var c=$('tcard');c.innerHTML=head()+s.html()+nav(s.replay?'<button class="tbtn" onclick="show()">&#8635; Replay</button>':'',s.auto!==false&&!s.gate);if(s.after){s.after(c);}}
function next(){var s=steps[si];if(si>=steps.length-1){markDone(LESSONS[cur].id);doneScreen();return;}si++;show();}
function back(){if(si>0){si--;show();}}
function skip(){markDone(LESSONS[cur].id);if(cur<LESSONS.length-1){openLesson(cur+1);}else{home();}}
function allow(){var b=$('nx');if(b){b.disabled=false;}}
function doneScreen(){SC++;var nx,nm=LESSONS===MAINL;
 if(cur<LESSONS.length-1){nx='<button class="tgo" onclick="openLesson('+(cur+1)+')">Next '+(nm?'lesson':'part')+': '+LESSONS[cur+1].t+' &rarr;</button>';}
 else if(nm){nx='<button class="tgo" onclick="stageGo(2)">Next stage: Choose a hand &rarr;</button>';}
 else{nx='<button class="tgo" onclick="stageGo(3)">Next stage: Learn the hands &rarr;</button>';}
 $('tcard').innerHTML='<div class="big pop">Nice work!</div><p>You finished <b>'+LESSONS[cur].t+'</b>.</p><div class="tnav">'+nx+'<button class="tbtn" onclick="openLesson('+cur+')">Do it again</button><button class="tbtn" onclick="home()">Hub home</button></div>';}
function home(){setView('home');}
function hubCard(a,t,d,kind){var id='x_'+a,tk=isDone(id)?'<span class="tk">&#10003;</span>':'';return '<button class="hc" onclick="hub(\''+a+'\')"><b>'+t+'</b><small>'+d+'</small>'+tk+'</button>';}
function fcOpen(){var f=$('fcf');if(f&&!f.getAttribute('data-ok')){f.srcdoc=FAMCARD;f.setAttribute('data-ok','1');}ovShow('ovp');}
function fcPrint(){var f=$('fcf');try{f.contentWindow.focus();f.contentWindow.print();}catch(e){}}
function hub(a){var id='x_'+a;if(!isDone(id)){DONE.push(id);saveDone();}
 if(a=='card'){fcOpen();drawHub();return;}
 if(a=='book'){$('bkbtn').click();drawHub();return;}if(a=='sheet'){$('chbtn').click();drawHub();return;}
 if(a=='guide'){if(window.openGuide){openGuide('use');}drawHub();return;}if(a=='tguide'){if(window.openGuide){openGuide('learn');}drawHub();return;}
 setTimeout(function(){if(window.py_learn){py_learn(a);}},150);}
function drawHub(){if(VIEW!=='lesson'){renderView();}}
var VIEW='home',ARG=null,PREV={v:'home',a:null},SOPEN={},SQ='',SIDEINIT=false;
var PRAC=[['study','Hand study',"All 84 hands in the book's families, easiest first"],['drill','Practice drill','A timed random deal: pick the hand you would aim for'],['fill','Complete the hand','Fill in the missing tiles of a finished hand'],['quiz','Quiz','Short questions. The ones you miss come back'],
 ['lhs','Hand speed round','Name each hand in 3 seconds','v'],['lhn','Which hand is nearest?','Look at 13 tiles and pick the hand they fit best','v'],['lhy','Which family?','See a finished hand and name its book family in 3 seconds','v']];
var STG=[{t:'Learn the tiles and sets',d:'The tiles, chows, pungs, kongs and pairs, and how a turn works. Finishes with your first game.',m:'roughly 45 minutes'},
 {t:'Choose a hand',d:'Sort your tiles, count them, ask a few questions and keep two or three hands in mind.',m:'roughly 20 minutes'},
 {t:'Learn the hands',d:'Learn the hands in the book as pictures, a few at a time, with short reviews that earn badges.',m:'about 5 minutes for each batch of 4 hands, plus a short review most days'},
 {t:'Practise',d:'Timed deals, finishing hands and quizzes to build your speed.',m:'as long as you like'},
 {t:'Play',d:'Take it to the table with the hints on.',m:'one game'}];
function cnt(list){return list.filter(function(l){return isDone(l.id);}).length;}
function s4n(){return PRAC.filter(function(p){return isDone('x_'+p[0]);}).length;}
function frac(n){if(n==1){return cnt(MAINL)/MAINL.length;}if(n==2){return cnt(CHL)/CHL.length;}if(n==3){var t=lhTotals();return t.badge/t.total;}if(n==4){return s4n()/PRAC.length;}return isDone('x_play5')?1:0;}
function overall(){var t=0,i;for(i=1;i<=5;i++){t+=frac(i);}return Math.round(100*t/5);}
function sCount(n){if(n==1){return cnt(MAINL)+'/'+MAINL.length;}if(n==2){return cnt(CHL)+'/'+CHL.length;}if(n==3){var t=lhTotals();return t.badge+'/'+t.total;}if(n==4){return s4n()+'/'+PRAC.length;}return isDone('x_play5')?'done':'';}
function sProg(n){if(n==1){return cnt(MAINL)+' of '+MAINL.length+' lessons done';}if(n==2){return cnt(CHL)+' of '+CHL.length+' parts done';}
 if(n==3){var t=lhTotals();return t.badge+' memorised, '+t.learning+' learning, of '+t.total+' hands';}if(n==4){return s4n()+' of '+PRAC.length+' tried';}return isDone('x_play5')?'You have played':'Not yet';}
function nextUp(){if(window.suNext0){var q0=suNext0();if(q0){return q0;}}var i=MAINL.findIndex(function(l){return !isDone(l.id);});
 if(i>=0){return {s:1,t:'Lesson '+(i+1)+': '+MAINL[i].t,go:'openL(MAINL,'+i+')'};}
 i=CHL.findIndex(function(l){return !isDone(l.id);});
 if(i>=0){return {s:2,t:'Choose a hand: '+CHL[i].t,go:'openL(CHL,'+i+')'};}
 var f=nextFamWithNew();if(f){var nb=nextBatch(f).length;return {s:3,t:'Learn the hands: '+FAMT[f].title+' (next '+nb+')',go:"lhStart('"+f+"')"};}
 var p=PRAC.find(function(x){return !isDone('x_'+x[0]);});if(p){return {s:4,t:'Practise: '+p[1],go:(p[3]=='v'?"setView('"+p[0]+"')":"hub('"+p[0]+"')")};}
 if(!isDone('x_play5')){return {s:5,t:'Play a game',go:'playNow()'};}return null;}
function openL(list,i){LESSONS=list;openLesson(i);}
function stageGo(n){if(n==1){var i=MAINL.findIndex(function(l){return !isDone(l.id);});openL(MAINL,i<0?0:i);}else if(n==2){openTrack();}else if(n==3){setView('lh');}else if(n==4){setView('prac');}else{setView('play');}}
function playNow(){markDone('x_play5');if(window.py_tutor_play){py_tutor_play();}}
function sbBtn(txt,on,click,mark){return '<button class="sbi'+(on?' on':'')+'" onclick="'+click+'"><span class="mk">'+mark+'</span><span>'+txt+'</span></button>';}
function sbStage(n,items){var o=SOPEN[n]===true,t=STG[n-1];
 return '<div class="sbs"><button class="sbsh'+(o?' open':'')+'" onclick="sbTog('+n+')"><span class="sbn">'+n+'</span><span class="sbt">'+t.t+'</span><span class="sbc">'+sCount(n)+'</span></button>'+(o?'<div class="sbl2">'+items+'</div>':'')+'</div>';}
function sbOpen(n){SOPEN={};SOPEN[n]=true;}
function sbTog(n){if(SOPEN[n]){SOPEN={};}else{sbOpen(n);}drawSide();}
function sbRevealFor(v,a){var n=({su:0,lh:3,lhf:3,lhh:3,lhb:3,lhr:3,lhp:3,lhc:3,prac:4,lhs:4,lhn:4,lhy:4,lhm:4,play:5})[v];if(n!==undefined&&!SOPEN[n]){sbOpen(n);}}
function drawSide(){var nu=nextUp(),h='',i,t=lhTotals();
 if(!SIDEINIT){SIDEINIT=true;sbOpen(nu?nu.s:1);}
 h+=nu?'<button class="sbcont" onclick="'+nu.go+'">Continue &rarr;<small>'+nu.t+'</small></button>':'<div class="sbprog">You have finished the whole path.</div>';
 if(t.due>0){h+='<button class="sbrev" onclick="setView(\'lhr\')">&#9201; Today&#39;s review: '+t.due+' due</button>';}
 h+='<div class="sbprog">Overall '+overall()+'%<div class="pb"><i style="width:'+overall()+'%"></i></div></div>';
 h+=(window.suSide?suSide():'');var l1='';MAINL.forEach(function(l,k){l1+=sbBtn(l.t,VIEW=='lesson'&&LESSONS===MAINL&&cur===k,'openL(MAINL,'+k+')',isDone(l.id)?'&#10003;':'&#9675;');});h+=sbStage(1,l1);
 var l2='';CHL.forEach(function(l,k){l2+=sbBtn(l.t,VIEW=='lesson'&&LESSONS===CHL&&cur===k,'openL(CHL,'+k+')',isDone(l.id)?'&#10003;':'&#9675;');});h+=sbStage(2,l2);
 var l3=sbBtn('Overview and badges',VIEW=='lh','setView(\'lh\')','&#127941;');
 famOrder().forEach(function(fid){var s=famStat(fid),on=(VIEW=='lhf'&&ARG==fid)||(VIEW=='lhb'&&LHS.fid==fid);l3+=sbBtn(FAMT[fid].title+' <small style="color:#9fb3a5">'+s.badge+'/'+s.total+'</small>',on,'setView(\'lhf\',\''+fid+'\')',s.total&&s.badge==s.total?'&#127942;':'&#9675;');});
 h+=sbStage(3,l3);
 var l4='';PRAC.forEach(function(p){l4+=sbBtn(p[1],VIEW==p[0],p[3]=='v'?"setView('"+p[0]+"')":"hub('"+p[0]+"')",isDone('x_'+p[0])?'&#10003;':'&#9675;');});if(lhPairs().length){l4+=sbBtn('Mix-ups',VIEW=='lhm',"setView('lhm')",'&#8635;');}h+=sbStage(4,l4);
 h+=sbStage(5,sbBtn('Start a game',VIEW=='play','setView(\'play\')',isDone('x_play5')?'&#10003;':'&#9675;'));
 h+='<div class="sbh2">Tools</div>'+sbBtn('Book of hands',false,"hub('book')",'&#128214;')+sbBtn('Cheat sheet',false,"hub('sheet')",'&#128221;')+sbBtn('Family card (print)',false,"hub('card')",'&#128424;')+sbBtn('Glossary',VIEW=='gloss',"setView('gloss')",'&#128292;')+
  sbBtn('Game help',false,"hub('guide')",'&#10068;')+sbBtn('Siamese (see Game help)',false,"hub('guide')",'&#127922;')+sbBtn('Training guide',false,"hub('tguide')",'&#127891;')+sbBtn('Progress and review',false,"hub('progress')",'&#128200;');
 h+='<div class="sbft">Playing as <b>'+esc(PL.cur||'no name')+'</b><br><a onclick="setView(\'settings\')">Change name, settings and reset</a></div>';
 $('sbl').innerHTML=h;}
function sideMin(){document.body.classList.add('sidemin');try{localStorage.setItem('mjSideMin','1');}catch(e){}}
function sideOpen(){if(window.innerWidth<=900){document.body.classList.toggle('sideopen');}else{document.body.classList.remove('sidemin');try{localStorage.setItem('mjSideMin','');}catch(e){}}}
try{if(localStorage.getItem('mjSideMin')==='1'){document.body.classList.add('sidemin');}}catch(e){}
function setView(v,a){SC++;if(window.suStop){suStop();}PREV={v:VIEW,a:ARG};if(v!=='lesson'){LESSONS=MAINL;}VIEW=v;ARG=a;cur=-1;
 if(v!=='search'&&!(v=='lhh'&&PREV.v=='search')&&SQ){SQ='';var q=$('sbq');if(q){q.value='';}}
 sbRevealFor(v,a);drawSide();renderView();window.scrollTo(0,0);document.body.classList.remove('sideopen');}
function renderView(){var c=$('tcard'),h='';if(VIEW.indexOf('lh')!=0){LHAFTER=null;}
 if(VIEW=='home'){h=welcome();}else if(VIEW=='settings'){h='<h2>Name, settings and starting again</h2>'+plRow()+resetRow();}
 else if(VIEW=='gloss'){h=glossPage();}else if(VIEW=='search'){h=searchPage(SQ);}else if(VIEW=='prac'){h=pracPage();}else if(VIEW=='play'){h=playPage();}
 else if(VIEW=='su'){h=suRender(ARG);}else if(VIEW.indexOf('lh')==0){h=lhRender(VIEW,ARG);}else{return;}
 c.innerHTML=G(h);if(LHAFTER){var f=LHAFTER;LHAFTER=null;f();}}
function welcome(){var nu=nextUp(),h='<h2>Learn to play hub</h2><div class="lhd" style="display:flex;gap:8px;flex-wrap:wrap;margin:6px 0 12px"><button class="tgo" style="flex:1;min-width:210px;text-align:left;padding:10px 12px;border-radius:14px" onclick="'+(nu?nu.go:'window.scrollTo(0,400)')+'"><b style="font-size:17px">Classic Mah Jong</b><br><span style="font-weight:400;font-size:13px">The standard game for 4 players (you plus three computers or friends). Start here.</span></button><button class="tgo" style="flex:1;min-width:210px;text-align:left;padding:10px 12px;border-radius:14px;background:#2a4637;color:#fff" onclick="if(window.py_learn){py_learn(\'siam_learn\');}"><b style="font-size:17px">Siamese Mah Jong</b><br><span style="font-weight:400;font-size:13px">The two-player version. Two people are too few for a full table, so each of you plays two hands at once. Play it against the computer or one friend.</span></button></div><p>A short set-up section, then five stages, in order. Follow them down the menu on the left, or jump to any stage you like. Hover over an underlined word any time for a short explanation.</p>';
 h+='<div class="hrow" style="margin:10px 0"><div><b>Show Me How to Play</b><br><span style="color:#b9c9bd;font-size:15px">A guided tour of the game screen: it deals a fresh easy game and explains each part with pop-up notes. Pause, step or leave any time.</span></div><button class="tgo" onclick="if(window.py_tutor_show){py_tutor_show();}">Show me</button></div>';
 h+=nu?'<div class="hrow" style="margin:10px 0"><div><b>Up next</b><br><span style="color:#b9c9bd;font-size:15px">'+nu.t+'</span></div><button class="tgo" onclick="'+nu.go+'">Continue &rarr;</button></div>':'<div class="hrow" style="margin:10px 0"><div><b>You have finished the whole path.</b><br><span style="color:#b9c9bd;font-size:15px">Keep your badges fresh with the daily review, and play often.</span></div></div>';
 if(lhTotals().due>0){h+=lhDueBox();}
 h+='<div class="stgrid">'+(window.suCard?suCard():'');
 STG.forEach(function(s,k){var n=k+1,f=Math.round(100*frac(n));
  h+='<button class="stc" onclick="stageGo('+n+')"><span class="sn2">'+n+'</span><b>'+s.t+'</b><p>'+s.d+'</p><div class="sm">'+sProg(n)+' &middot; '+s.m+'</div><div class="pb"><i style="width:'+f+'%"></i></div></button>';});
 return h+'</div>';}
function pracPage(){var h='<h2>Stage 4 &middot; Practise</h2><p>Short games that build speed. Each one opens on its own page, with a button to bring you back here.</p><div class="hgrid">';
 PRAC.forEach(function(p){if(p[3]=='v'){h+='<button class="hc" onclick="setView(\''+p[0]+'\')"><b>'+p[1]+'</b><small>'+p[2]+'</small>'+(isDone('x_'+p[0])?'<span class="tk">&#10003;</span>':'')+'</button>';}else{h+=hubCard(p[0],p[1],p[2]);}});return h+'</div>';}
function playPage(){return '<h2>Stage 5 &middot; Play</h2><p>Time to try it at the table. The game starts with easier opponents and a slower pace, with the hints on.</p>'+
 '<p>Before you start: sort your tiles, count your sets, near-sets and pairs, ask the questions, and keep two or three hands in mind. Check the [[Book of hands]] if you are unsure.</p><p><button class="tgo" onclick="playNow()">Start a game</button></p>';}
function glossPage(){var ks=Object.keys(GL).sort(),h='<h2>Glossary</h2><p>The words used in the lessons. You can also hover over any underlined word in a lesson.</p>';
 ks.forEach(function(k){h+='<div class="bk"><div class="bkh"><b>'+k.charAt(0).toUpperCase()+k.slice(1)+'</b></div><div class="bkd">'+GL[k]+'</div></div>';});return h;}
function sbFind(v){SQ=(v||'').trim();if(!SQ){if(VIEW=='search'){setView('home');}return;}VIEW='search';ARG=null;LESSONS=MAINL;cur=-1;drawSide();renderView();}
function bookFind(n){$('bkbtn').click();setTimeout(function(){var q=$('bksearch');if(q){q.value=n;bkFilter();}},500);}
function searchPage(q){if(!q){return welcome();}var lq=q.toLowerCase(),h='<h2>Results for &ldquo;'+esc(q)+'&rdquo;</h2>',nh=0,i;
 var hs=CHD.hands.filter(function(x){return x.n.toLowerCase().indexOf(lq)>=0||(x.d||'').toLowerCase().indexOf(lq)>=0;}).slice(0,14);if(hs.length){window.BFN=hs[0].n;}
 if(hs.length){h+='<div class="hsec">Hands</div><div class="lhh">';hs.forEach(function(x){h+=lhCard(x.n);});h+='</div><p style="color:#9fb3a5;font-size:13px">Click a hand to see its picture and recipe. To find it in the full book, use <a style="color:#ffd54a;cursor:pointer" onclick="bookFind(window.BFN)">Book of hands</a>.</p>';nh++;}
 var ws=Object.keys(GL).filter(function(k){return k.indexOf(lq)>=0||GL[k].toLowerCase().indexOf(lq)>=0;});
 if(ws.length){h+='<div class="hsec">Words</div>';ws.forEach(function(k){h+='<div class="bk"><div class="bkh"><b>'+k.charAt(0).toUpperCase()+k.slice(1)+'</b></div><div class="bkd">'+GL[k]+'</div></div>';});nh++;}
 var ls=[];if(window.SUS){SUS.forEach(function(s,k){if((s.t+' '+(s.k||'')+' setting up').toLowerCase().indexOf(lq)>=0){ls.push(["setView('su',"+k+")",'Setting up the game: '+s.t]);}});}MAINL.forEach(function(l,k){if(l.t.toLowerCase().indexOf(lq)>=0){ls.push(['openL(MAINL,'+k+')','Lesson '+(k+1)+': '+l.t]);}});CHL.forEach(function(l,k){if(l.t.toLowerCase().indexOf(lq)>=0){ls.push(['openL(CHL,'+k+')','Choose a hand: '+l.t]);}});
 FAMT&&famOrder().forEach(function(f){if(FAMT[f].title.toLowerCase().indexOf(lq)>=0){ls.push(["setView('lhf','"+f+"')",'Learn the hands: '+FAMT[f].title]);}});
 if(ls.length){h+='<div class="hsec">Lessons</div><div class="hgrid">';ls.forEach(function(x){h+='<button class="hc" onclick="'+x[0]+'">'+x[1]+'</button>';});h+='</div>';nh++;}
 if(!nh){h+='<p>Nothing found. Try a hand name such as <i>Crazy Chows</i>, or a word such as <i>pung</i>.</p>';}return h;}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
var PLOPEN=false,RSASK='';
function plRow(){var h='<div class="plrow" style="margin:0 0 8px;font-size:14px;color:#cfe3d4">Playing as <b>'+esc(PL.cur||'no name')+'</b> <a style="color:#ffd54a;cursor:pointer;text-decoration:underline;margin-left:6px" onclick="plToggle()">'+(PLOPEN?'close':'change')+'</a>';
 if(PLOPEN){h+='<div class="plbox">';PL.list.forEach(function(n,i){h+='<button class="tbtn'+(n===PL.cur?' on':'')+'" onclick="plPick(PL.list['+i+'])">'+esc(n)+(n===PL.cur?' &#10003;':'')+'</button> ';});
  h+='<div style="margin-top:8px"><input id="plin" maxlength="16" placeholder="Type a new name" style="font-size:15px;padding:5px 8px;border-radius:6px;border:1px solid #4d6a57;background:#14211a;color:#fff" onkeydown="if(event.key===\'Enter\'){plAdd();}"> <button class="tbtn" onclick="plAdd()">Add this name</button>'+'</div><div style="color:#9fb3a5;font-size:12px;margin-top:4px">Each name keeps its own lessons and practice scores.</div></div>';}
 return h+'</div>';}
function plToggle(){PLOPEN=!PLOPEN;drawHub();}
function plPick(n){if(window.py_setplayer){py_setplayer(n).then(function(){if(window.py_learn){py_learn('tutor');}});}}
function plAdd(){var v=($('plin').value||'').trim();if(!v){$('plin').focus();return;}plPick(v);}
function resetRow(){var h='<div class="hsec">Start again</div><div class="hrow"><div><b>Reset lessons</b><br><span style="color:#b9c9bd;font-size:14px">For a new player. Clears the green ticks, your learned hands and badges, and your Choosing a hand scores for <b>'+esc(PL.cur||'the shared record')+'</b>. Game settings are not touched.</span></div>';
 if(RSASK==='lessons'){h+='<div><button class="tgo" onclick="resetDo(\'lessons\')">Yes, reset</button> <button class="tbtn" onclick="resetAsk(\'\')">No</button></div>';}
 else if(RSASK==='all'){h+='<div><button class="tgo" onclick="resetDo(\'all\')">Yes, reset everything</button> <button class="tbtn" onclick="resetAsk(\'\')">No</button></div>';}
 else{h+='<div><button class="tbtn" onclick="resetAsk(\'lessons\')">Reset lessons</button> <button class="tbtn" onclick="resetAsk(\'all\')">Reset everything</button></div>';}
 return h+'</div>'+(RSASK==='all'?'<p style="color:#ffcf8a;font-size:13px">Everything also clears your practice scores, quiz record and game log for this name.</p>':'');}
function resetAsk(w){RSASK=w;drawHub();}
function resetDo(w){RSASK='';if(window.py_tutor_reset){py_tutor_reset(w).then(function(){if(window.py_learn){py_learn('tutor');}});}}

/* ---- step builders */
function S_show(title,html,after){return {html:function(){return '<h2>'+title+'</h2>'+G(html);},after:after};}
/* multiple choice: opts = [{g:'1B 2B 3B', ok:true}] or text options */
function S_choose(q,opts,okMsg,hint){var o=shuf(opts);
 return {gate:true,html:function(){var h='<p><b>'+G(q)+'</b></p><div id="opts">';
   o.forEach(function(x,i){h+=x.g?GR(x.g,'clickable',x.h||'','data-i="'+i+'" onclick="pickOpt('+i+')"'):'<button class="tbtn" style="margin:4px 8px 4px 0;font-size:16px" data-i="'+i+'" onclick="pickOpt('+i+')">'+x.txt+'</button>';});
   return h+'</div><div id="fb"></div>'+(hint?'<p style="color:#9fb3a5;font-size:14px">Hint: '+G(hint)+'</p>':'');},
  after:function(){window.pickOpt=function(i){var x=o[i];var el=document.querySelector('[data-i="'+i+'"]');
    if(x.ok){document.querySelectorAll('#opts [data-i]').forEach(function(e){e.style.pointerEvents='none';});if(el){el.classList.add('good');}
      $('fb').innerHTML='<div class="fb ok"><span class="pop">&#127881; Yes!</span> '+G(okMsg||'')+(x.g&&!x.quiet?' '+describe(x.g).t:'')+'</div>';if(!window.NOALLOW){allow();}}
    else{if(el){el.classList.add('bad');}$('fb').innerHTML='<div class="fb no">Not quite. '+(x.why||(x.g?describe(x.g).t:'Have another look.'))+' Try another.</div>';}};}};}
/* ---- random groups */
function rChow(s){s=s||pick(SU);var a=1+rnd(7);return [a+s,(a+1)+s,(a+2)+s];}
function rPung(){var s=pick(SU.concat(['H'])),c;if(s=='H'){c=pick(HON);}else{c=(1+rnd(9))+s;}return [c,c,c];}
function rKong(){var p=rPung();return [p[0],p[0],p[0],p[0]];}
function rPair(){var p=rPung();return [p[0],p[0]];}
function rMixed(){var a=1+rnd(7),ss=shuf(SU);return [a+ss[0],(a+1)+ss[1],(a+2)+ss[2]];}
function rBroken(){var s=pick(SU),a=1+rnd(6);return [a+s,(a+1)+s,(a+3)+s];}
function rMixedBad(){var a=1+rnd(7),ss=shuf(SU);return [a+ss[0],(a+1)+ss[0],(a+2)+ss[1]];}
function J(a){return a.join(' ');}
function ask(kind){
 var map={chow:[rChow,'Which of these is a [[chow]]?','three in a row, all in the same suit.'],
  pung:[rPung,'Which of these is a [[pung]]?','three tiles exactly the same.'],
  kong:[rKong,'Which of these is a [[kong]]?','four tiles exactly the same.'],
  pair:[rPair,'Which of these is a [[pair]]?','two tiles exactly the same.'],
  mixed:[rMixed,'Which of these is a [[mixed chow]]?','three in a row, each from a different suit.']};
 var m=map[kind],ok=m[0](),others=[],tries=0;
 var pool={chow:[rBroken,rPung,rMixed,rPair],pung:[function(){return rChow();},rKong,rPair,rMixed],kong:[rPung,rPair,function(){return rChow();},rMixed],
  pair:[rPung,rKong,function(){return rChow();},rMixed],mixed:[function(){return rChow();},rMixedBad,rPung,rBroken]}[kind];
 while(others.length<3&&tries++<30){var g=pool[rnd(pool.length)]();if(J(g)!=J(ok)&&describe(J(g)).k!=kind&&!others.some(function(x){return J(x)==J(g);})){others.push(g);}}
 while(others.length<3){others.push(rBroken());}
 var opts=[{g:J(ok),ok:true}];others.forEach(function(g){opts.push({g:J(g)});});
 return S_choose(m[1],opts,'',m[2]);}
/* Build it: tap loose tiles to make the group */
function S_build(kind,label){var N={chow:3,pung:3,kong:4,pair:2,mixed:3}[kind];
 var tgt={chow:rChow,pung:function(){var s=pick(SU),c=(1+rnd(9))+s;return [c,c,c];},kong:function(){var s=pick(SU),c=(1+rnd(9))+s;return [c,c,c,c];},pair:function(){var s=pick(SU),c=(1+rnd(9))+s;return [c,c];},mixed:rMixed}[kind]();
 var loose=tgt.slice(),cnt={};tgt.forEach(function(c){cnt[c]=(cnt[c]||0)+1;});var guard=0;
 while(loose.length<tgt.length+4&&guard++<60){var c=rnd(5)?((1+rnd(9))+pick(SU)):pick(HON);if((cnt[c]||0)<2){cnt[c]=(cnt[c]||0)+1;loose.push(c);}}
 loose=shuf(loose);var sel=[];
 return {gate:true,html:function(){var h='<p><b>'+G(label)+'</b></p><p style="color:#b9c9bd;font-size:15px">Tap '+N+' tiles. Tap a tile again to put it back.</p><div class="tiles" id="loose">';
   loose.forEach(function(c,i){h+='<span class="lt" id="lt'+i+'" onclick="lt('+i+')">'+T(c,64)+'</span>';});return h+'</div><div id="fb"></div>';},
  after:function(){window.lt=function(i){var p=sel.indexOf(i);if(p>=0){sel.splice(p,1);$('lt'+i).classList.remove('sel');return;}
    if(sel.length>=N){return;}sel.push(i);$('lt'+i).classList.add('sel');
    if(sel.length==N){var codes=sel.map(function(k){return loose[k];});var d=describe(J(codes.slice().sort()));var okk=d.k==kind;
      if(okk){document.querySelectorAll('#loose .lt').forEach(function(e){e.style.pointerEvents='none';});sel.forEach(function(k){$('lt'+k).classList.add('good');});$('fb').innerHTML='<div class="fb ok"><span class="pop">&#127881; Built it!</span> '+d.t+'</div>';if(!window.NOALLOW){allow();}}
      else{sel.forEach(function(k){$('lt'+k).classList.add('bad');});$('fb').innerHTML='<div class="fb no">Not quite. '+d.t+' Try a different group.</div>';setTimeout(function(){sel.forEach(function(k){var e=$('lt'+k);if(e){e.classList.remove('bad');e.classList.remove('sel');}});sel=[];},1100);}}};}};}
/* ---- the lesson table */
function buildLesson(id){
 var cb=chBuild(id);if(cb){return cb;}
 var L={
 tiles:function(){return [
  S_show('The tiles','Mah Jong uses 136 tiles: <b>4 copies of each of 34 different tiles</b>. They come in two families.'+
   '<div class="lab2">The three [[suit]]s, numbered 1 to 9</div><div class="lab2" style="text-transform:none;color:#b9c9bd">Bamboo (green sticks)</div><div class="tiles">'+TS('1B 2B 3B 4B 5B 6B 7B 8B 9B',58)+'</div>'+
   '<div class="lab2" style="text-transform:none;color:#b9c9bd">Character (a number with a symbol)</div><div class="tiles">'+TS('1C 2C 3C 4C 5C 6C 7C 8C 9C',58)+'</div>'+
   '<div class="lab2" style="text-transform:none;color:#b9c9bd">Circle (round dots)</div><div class="tiles">'+TS('1O 2O 3O 4O 5O 6O 7O 8O 9O',58)+'</div>'),
  S_show('The honour tiles','The second family is the [[honours]]. They have <b>no numbers</b>, so they can never make a chow.'+
   '<div class="lab2" style="text-transform:none;color:#b9c9bd">The four winds: East, South, West, North</div><div class="tiles">'+TS('E S W N',64)+'</div>'+
   '<div class="lab2" style="text-transform:none;color:#b9c9bd">The three dragons: Red, Green, White</div><div class="tiles">'+TS('RD GD WD',64)+'</div>'+
   '<p>Winds and dragons can only be used in pungs, kongs and pairs. Some hands in the book are built mostly from them.</p>'),
  tileQuiz()
 ];},
 chow:function(){return [
  S_show('The chow','A [[chow]] is <b>three tiles in a row, all from the same [[suit]]</b>. Like 3-4-5 Bamboo.'+GR('3B 4B 5B')+GR('6C 7C 8C')+GR('1O 2O 3O')+'<p>The numbers must go up by one each time. 9-1-2 is <b>not</b> a chow; the numbers do not wrap around. Winds and dragons have no numbers, so they can never make a chow.</p>'),
  {html:function(){return '<h2>Watch it build</h2><p>Three tiles side by side, one after the other:</p><div id="dm" class="tiles"></div><p id="dmt" style="min-height:26px"></p>';},
   after:function(c){var t=['4O','5O','6O'],i=0,d=$('dm');(function stepIt(){if(!$('dm')){return;}if(i>=t.length){$('dmt').innerHTML='<span class="pop">&#10004; 4-5-6 of Circles: a chow!</span>';return;}d.insertAdjacentHTML('beforeend','<span class="tin">'+T(t[i])+'</span>');i++;setTimeout(stepIt,700);})();}},
  ask('chow'),
  S_build('chow','Build a chow from these tiles.'),
  {gate:true,html:function(){return '<p><b>Which tile completes this chow?</b></p>'+GR('4C _ 6C')+'<div id="opts">'+[0,1,2,3].map(function(i){return '<span onclick="pk2('+i+')">'+GR(['5C','5B','3C','7C'][i],'clickable','','id="o'+i+'"')+'</span>';}).join('')+'</div><div id="fb"></div>';},
   after:function(){var info=[['5C',1],['5B',0,'That is a Bamboo. A chow needs the same suit.'],['3C',0,'3 would make 3-4-6, which has a gap.'],['7C',0,'7 would make 4-6-7, which has a gap.']];
    window.pk2=function(i){var x=info[i];if(x[1]){$('o'+i).classList.add('good');$('fb').innerHTML='<div class="fb ok"><span class="pop">&#127881; Yes!</span> 4-<b>5</b>-6 is a chow.</div>';allow();}else{$('o'+i).classList.add('bad');$('fb').innerHTML='<div class="fb no">Not quite. '+x[2]+' Try another.</div>';}};}},
  ask('chow')
 ];},
 pung:function(){return [
  S_show('The pung','A [[pung]] is <b>three identical tiles</b>: same suit, same number (or the same wind or dragon).'+GR('7B 7B 7B')+GR('2O 2O 2O')+GR('RD RD RD')+'<p>You can make a pung from tiles you draw yourself, or by <b>picking up a discard</b> that matches two tiles you already hold. Watch an example:</p>'),
  {gate:true,replay:true,html:function(){return sceneHtml();},after:function(){run(scenePung);}},
  ask('pung'),
  S_build('pung','Build a pung from these tiles.'),
  S_choose('You hold two 9 Circles. Another player throws a 9 Circle. What can you make with it?',[{txt:'A pung',ok:true},{txt:'A chow',why:'A chow needs three different numbers in a row. These are all the same.'},{txt:'A pair',why:'You already have a pair of 9 Circles. The extra one makes it better.'}],'Two the same plus the third makes a pung.'),
  ask('pung')
 ];},
 kong:function(){return [
  S_show('The kong','A [[kong]] is <b>four identical tiles</b>. It counts as <b>one set</b>, just like a pung, but it takes four tiles.'+GR('9O 9O 9O 9O')+GR('W W W W')+'<p>Because a kong uses four tiles, you draw <b>one extra tile</b> from the wall so your hand stays the right size. You can make one from a pung you already hold plus the fourth tile, or by picking up a discard.</p>'),
  ask('kong'),
  S_build('kong','Build a kong from these tiles.'),
  S_choose('How many tiles are in a kong?',[{txt:'4',ok:true},{txt:'3',why:'That is a pung. A kong is a pung plus one more.'},{txt:'5',why:'There are only four of each tile in the game.'}],'There are four of each tile in the game, so a kong uses them all.')
 ];},
 pair:function(){return [
  S_show('The pair','A [[pair]] is <b>two identical tiles</b>.'+GR('5C 5C')+GR('N N')+GR('WD WD')+'<p>Nearly every simple winning hand is built from <b>four sets and one pair</b>. The pair is the "eyes" of the hand. A few special hands in the book are different: some are made only of pairs, and some use single tiles.</p>'),
  ask('pair'),
  S_build('pair','Build a pair from these tiles.'),
  S_choose('A simple winning hand has how many pairs?',[{txt:'One',ok:true},{txt:'Two',why:'Only the special all-pairs hands have more than one.'},{txt:'None',why:'Simple hands need exactly one pair to finish.'}],'Four sets and one pair makes 14 tiles.')
 ];},
 mixed:function(){return [
  S_show('The mixed chow','A [[mixed chow]] is <b>three numbers in a row, one from each suit</b>.'+GR('3B 4C 5O')+GR('6O 7B 8C')+'<p>It is not a normal chow, because the suits are different, but many book hands ask for them. Look for hands called "mixed" in the Book.</p>'),
  ask('mixed'),
  S_build('mixed','Build a mixed chow from these tiles.'),
  ask('mixed')
 ];},
 pickup:function(){return pickupSteps();},
 concealed:function(){return [
  S_show('Concealed or exposed','When you make a set <b>only from tiles you drew yourself</b>, it stays hidden in your hand. That set is [[concealed]].<br><br>When you make a set with <b>a discard you picked up</b>, you have to lay it <b>face up</b> on the table so everyone can see. That set is [[exposed]].'+
   '<div class="lab2">An exposed pung (made with a discard)</div>'+GR('3B 3B 3B')),
  S_show('Why it matters','Some hands in the book <b>do not allow exposed sets</b>. They must be made <b>entirely concealed</b>. If you lay down an exposed pung while going for one of those hands, <b>the hand no longer counts</b>, even if you finish all the right tiles.'+
   '<p>In the book, a hand that allows picked-up pungs is marked (the red dot). In this app, a hand card says <b>"pungs may be picked up"</b> when it is allowed, and the Book says <b>"concealed: no pungs picked up"</b> when it is not.</p><p>Check the hand <b>before</b> you take a discard. Watch what can go wrong:</p>'),
  {gate:true,replay:true,html:function(){return sceneHtml();},after:function(){run(sceneConcealed);}},
  S_choose('You are going for a hand that is marked <b>concealed</b>. You pick up a discard to make a pung and lay it face up. Does the hand still count?',[{txt:'No, it no longer counts',ok:true},{txt:'Yes, it does',why:'Concealed hands cannot have exposed sets. Always check before you pick up.'}],'A concealed hand has to be made from your own draws.'),
  S_show('Watch the table','This works both ways. <b>Keep an eye on the other players.</b> When someone picks up a discard and lays a pung or chow face up, remember it. It tells you two things:'+
   '<ol class="steps5"><li>They can only be going for a hand that <b>allows picked-up sets</b>. Hands marked concealed are out for them, which helps you guess what they are building and what is safe to throw.</li><li>When they call Mah Jong, <b>check their hand in the book</b>. Is it a real hand? Does it allow the exposed sets they laid down?</li></ol>'+
   '<p>If it does not allow them, it is not a valid win. This is not about catching anyone out. It keeps the game fair for everybody, and it is easy to miss unless someone checks. Groups differ on what happens after a false Mah Jong, so agree it with your group beforehand.</p>'+
   '<p><b>And check your own hand the same way.</b> Before you pick up a discard for a pung or chow, look at your hand in the book. Before you call Mah Jong, check again that the sets you laid down are allowed.</p>'),
  S_choose('A player has laid down an exposed pung and now calls Mah Jong. What should you do?',[{txt:'Check their hand in the book, including whether it allows exposed sets',ok:true},{txt:'Nothing, the tiles look fine',why:'Exposed sets are easy to miss. Always look the hand up when someone calls.'},{txt:'Shout that they are cheating',why:'Not at all. Just ask to check the book. They may be right, and a quick check keeps the game fair.'}],'Look it up in the book.'),
  S_choose('You are about to call Mah Jong. You picked up a discard earlier for a pung. What do you check?',[{txt:'That your hand allows picked-up pungs',ok:true},{txt:'Nothing, a win is a win',why:'If the hand is marked concealed, the picked-up pung makes it invalid. Check before you call.'}],'Check the hand before you call.'),
  S_choose('Which of these hands lets you pick up a discard for a pung?',[{txt:'Ordinary Mah Jong ("pungs may be picked up")',ok:true},{txt:'Gates of Heaven ("concealed")',why:'Gates of Heaven is a concealed hand. Pungs cannot come from discards.'}],'Ordinary Mah Jong allows exposed pungs.')
 ];},
 hands:function(){return [
  S_show('Putting it together','<b>A winning hand has 14 tiles.</b> The simplest hands are <b>four sets and a pair</b>, built from the groups you just learned, in many different mixtures. For example:'+
   '<div class="lab2">Chows and a pair</div>'+GR('1B 2B 3B')+GR('4B 5B 6B')+GR('7B 8B 9B')+GR('2B 3B 4B')+GR('5B 5B')+
   '<div class="lab2">Pungs, a chow and a pair</div>'+GR('4B 4B 4B')+GR('7C 7C 7C')+GR('2O 3O 4O')+GR('5O 6O 7O')+GR('9B 9B')+
   '<div class="lab2">Mixed chows, a pung and a pair</div>'+GR('2B 3C 4O')+GR('3B 4C 5O')+GR('4B 5C 6O')+GR('8C 8C 8C')+GR('WD WD')),
  S_show('Other hands are more complicated','The hands above are the <b>simple</b> ones. Many hands in the book are <b>more complicated</b>: they ask for <b>winds and dragons</b>, or for a mixture of winds and dragons, or for seven pairs, or for runs from 1 to 9. We will meet those later. For this tutorial we are learning the <b>simple hands</b> first.'+GR('1B 1B')+GR('4C 4C')+GR('9O 9O')+GR('E E')+GR('S S')+GR('GD GD')+GR('RD RD')+'<p>You do not have to memorise any of them. The <b>Book of hands</b> button shows every hand with a picture, and the app tells you which ones you are closest to as you play.</p>'),
  S_choose('How many sets and pairs make a <b>simple</b> 14-tile winning hand?',[{txt:'4 sets and 1 pair',ok:true},{txt:'3 sets and 2 pairs',why:'That is only 13 tiles.'},{txt:'5 sets',why:'Five sets is 15 tiles, and there is no pair.'}],'4 sets is 12 tiles, and a pair makes 14.'),
  winRounds(3)
 ];},
 turn:function(){return turnSteps();},
 spot:function(){return spotSteps();},
 fix:function(){return fixSteps();},
 check:function(){return checkSteps();},
 play:function(){return [
  S_show('Your first game','You are ready to play! The game will start with <b>easier opponents</b> and a <b>slower pace</b>, with the <b>Hints switched on</b>. Look for these:'+
   '<ul style="font-size:16px;line-height:1.6"><li>The <b>hand cards</b> list the book hands your tiles are closest to. Click <b>Play this hand</b> to aim for one.</li><li><b>Green and red bars</b>: green means you hold that tile, red means you still need it.</li><li>The tile with a <b>dashed outline</b> is the one you can throw away.</li><li>The tiny boxes above your tiles show how many of that tile are still out there.</li><li><b>Auto lock</b> sets finished sets aside for you.</li><li>When your hand is complete, <b>Mah Jong</b> is called for you.</li></ul>'+
   '<p>You can switch every hint off with the <b>Hints</b> switch in the menu when you want a bigger challenge. Want more practice first? The <a href="#" onclick="home();return false" style="color:#ffd54a">hub</a> has drills, quizzes and hand study. You can always come back from the menu: <b>Learn to play hub</b>.</p>'+'<div class="tnav"><button class="tgo" onclick="startGame()">Start my first game</button></div>')
 ];}};
 return L[id]();}
/* ---- the tiles lesson: tap-the-tile practice */
function tileQuiz(){
 var rounds=[['Tap a <b>Dragon</b>.',function(c){return tkind(c)=='Dragon';}],['Tap a <b>Circle</b>.',function(c){return tkind(c)=='Circle';}],['Tap a <b>Wind</b>.',function(c){return tkind(c)=='Wind';}],
  ['Tap a <b>Bamboo</b>.',function(c){return tkind(c)=='Bamboo';}],['Tap a <b>Character</b>.',function(c){return tkind(c)=='Character';}],['Tap the tile that has <b>no number</b>.',function(c){return !/^\d/.test(c);}]];
 var all=[];SU.forEach(function(s){for(var n=1;n<=9;n++){all.push(n+s);}});all=all.concat(HON);var ri=0,right=0;
 return {gate:true,html:function(){return '<h2>Tap the tile</h2><p>Six quick ones. Tap the right tile each time.</p><div class="score" id="sc"></div><div id="tq"></div>';},
  after:function(){window.NOALLOW=true;
   function newQ(){var d=$('tq');if(!d){return;}if(ri>=rounds.length){d.innerHTML='<div class="big pop">&#127881; All six!</div>';allow();return;}
    var r=rounds[ri];var good=shuf(all.filter(r[1]))[0],bad=shuf(all.filter(function(c){return !r[1](c);})).slice(0,3);var opts=shuf([good].concat(bad));$('sc').innerHTML=ri+' / 6';
    d.innerHTML='<p><b>'+r[0]+'</b></p><div class="tiles" id="tqo">'+opts.map(function(c,i){return '<span class="lt" id="q'+i+'" onclick="tqa('+i+')">'+T(c,76)+'</span>';}).join('')+'</div><div id="fb"></div>';
    window.tqa=function(i){var c=opts[i];if(r[1](c)){$('q'+i).classList.add('good');document.querySelectorAll('#tqo .lt').forEach(function(e){e.style.pointerEvents='none';});$('fb').innerHTML='<div class="fb ok"><span class="pop">&#127881; Yes!</span> That is the '+tname(c)+'.</div>';ri++;setTimeout(newQ,1100);}
      else{$('q'+i).classList.add('bad');$('fb').innerHTML='<div class="fb no">That is the '+tname(c)+', a '+(tkind(c)=='Bamboo'||tkind(c)=='Character'||tkind(c)=='Circle'?tkind(c):tkind(c))+' tile. Try another.</div>';}};}
   newQ();}};}
/* ---- rounds: is this a winning (simple) hand? */
function mkWin(){var t=0;while(t++<200){var gs=[],c={};for(var i=0;i<4;i++){gs.push(Math.random()<.5?rChow():rPung());}var pr=rPair(),all=[];gs.forEach(function(g){all=all.concat(g);});all=all.concat(pr);
  all.forEach(function(x){c[x]=(c[x]||0)+1;});if(Object.keys(c).some(function(x){return c[x]>4;})){continue;}return all;}return '2B 3B 4B 5C 5C 5C 6O 7O 8O 9B 9B 3C 4C 2C'.split(' ');}
function sortHand(a){return a.slice().sort(function(x,y){var kx=(/^\d/.test(x)?su(x)+x:'z'+x),ky=(/^\d/.test(y)?su(y)+y:'z'+y);return kx.localeCompare(ky);});}
function winRounds(n){var done=0,streak=0;
 return {gate:true,html:function(){return '<h2>Is it a winning hand?</h2><p>Look at the 14 tiles. Are they <b>four sets and a pair</b>? Get '+n+' right.</p><div class="score" id="sc"></div><div id="wq"></div>';},
  after:function(){window.NOALLOW=true;
   function newQ(){var d=$('wq');if(!d){return;}$('sc').innerHTML=done+' / '+n;var hand=mkWin(),win=true;
    if(Math.random()<.5){var tries=0;while(tries++<40){var h2=hand.slice();var k=rnd(14);h2[k]=pick(HON.concat([(1+rnd(9))+pick(SU)]));var cnt={};h2.forEach(function(x){cnt[x]=(cnt[x]||0)+1;});
      if(!Object.keys(cnt).some(function(x){return cnt[x]>4;})&&!winCheck(cnt)){hand=h2;win=false;break;}}}
    hand=sortHand(hand);
    d.innerHTML='<div class="tiles">'+TS(hand.join(' '),50)+'</div><div class="tnav"><button class="tgo" onclick="wa(1)">Yes, a winning hand</button><button class="tbtn" onclick="wa(0)">No</button></div><div id="fb"></div>';
    window.wa=function(a){if(!!a==win){done++;$('sc').innerHTML=done+' / '+n;$('fb').innerHTML='<div class="fb ok"><span class="pop">&#127881; Right!</span> '+(win?'Four sets and a pair.':'One tile does not fit, so this is not complete.')+'</div>';if(done>=n){allow();}else{setTimeout(newQ,1400);}}
      else{$('fb').innerHTML='<div class="fb no">'+(win?'Look again: every tile is in a set, and the last two make a pair.':'Look for a tile that does not belong in any set.')+' Try the other answer.</div>';}};}
   newQ();}};}
/* ---- picking up discards (with the group-rule question) */
function pickupSteps(){
 var q={gate:true,html:function(){return '<h2>First, a question about your group</h2><p>Groups play Mah Jong with slightly different rules. One of the biggest differences is <b>whether a discard can be picked up to make a chow</b>.</p><p><b>Does your group allow picking up a discard to form a chow?</b></p>'+
   '<div class="tnav"><button class="tbtn" style="font-size:16px" id="ry" onclick="setRule(\'yes\')">Yes, chows from discards are allowed</button><button class="tbtn" style="font-size:16px" id="rn" onclick="setRule(\'no\')">No, only pungs and kongs</button></div>'+
   '<p style="color:#b9c9bd;font-size:15px">Not sure? Pick <b>No</b>. Most groups only allow pungs and kongs from discards, and that is the rule this game uses. Check with your own group before you play. You can change your answer any time by coming back to this lesson.</p><div id="fb"></div>';},
  after:function(){window.setRule=function(r){RULE=r;saveDone();$('ry').classList.toggle('sel',r=='yes');$('rn').classList.toggle('sel',r=='no');$('fb').innerHTML='<div class="fb ok">Got it. The lesson will follow '+(r=='yes'?'your group\'s rule: chows <b>and</b> pungs from discards':'the pungs-and-kongs-only rule')+'.</div>';allow();};
    if(RULE){setRule(RULE);}}};
 var info={html:function(){var yes=RULE=='yes';return '<h2>Picking up a discard</h2><p>Each turn you <b>draw one tile and throw one away</b>. The tile you throw is a [[discard]]. Another player may pick it up if it helps them make a set.'.replace(/\[\[(\w+)\]\]/g,'$1')+'</p>'+G(
   '<p>You can pick up a discard to make a <b>pung</b> or a <b>kong</b>. The set is then laid <b>face up</b> (it is [[exposed]]).</p>'+(yes?'<p>In your group you may <b>also</b> pick up a discard to make a <b>chow</b>, laid face up the same way.</p>':'<p>You <b>cannot</b> pick up a discard to make a chow. The only exception is the very last tile that finishes your whole hand and wins.</p>')+
   '<p style="font-size:15px;color:#b9c9bd">Always confirm your own group\'s rules, because many groups do not allow chows from discards. This app\'s games use the stricter rule (pungs, kongs and winning only), so you always know where you stand.</p>');}};
 var out=[q,info];
 out.push({gate:true,replay:true,html:function(){return sceneHtml();},after:function(){run(scenePung);}});
 out.push({html:function(){return '';},auto:true,__skip:true});
 out.pop();
 if(RULE=='yes'){out.push({gate:true,replay:true,html:function(){return sceneHtml();},after:function(){run(sceneChow);}});}
 var qs=RULE=='yes'?
  S_choose('You hold 4 Character and 6 Character. Someone throws a 5 Character. Can you pick it up to make a chow in <b>your group</b>?',[{txt:'Yes, then I lay it face up',ok:true},{txt:'No',why:'You said your group allows chows from discards, so you can, and the chow is laid face up.'}],'Chows from discards are allowed in your group.')
  :S_choose('You hold 4 Character and 6 Character. Someone throws a 5 Character. Can you pick it up to make a chow?',[{txt:'No, not in this game',ok:true},{txt:'Yes',why:'Chows cannot be made from discards here. You would have to draw the 5 yourself.'}],'Only a pung or kong, or the very last tile of a winning hand, can come from a discard.');
 out.push(qs);
 out.push(S_choose('You hold two 8 Bamboo. Someone throws an 8 Bamboo. Can you pick it up?',[{txt:'Yes, it makes a pung',ok:true},{txt:'No',why:'Pungs can be picked up from any discard.'}],'Pungs and kongs are the sets you may pick up.'));
 return out;}
/* ---------------- scenes: avatars, speech bubbles, thrown tiles ---------------- */
var SEEDS=[5,11,23,37],NAMES=['You','Doug','Oskar','Arjun'];
var HND=[],SETS=[],PILE=[];
function seatHtml(i){return '<div class="seat" id="st'+i+'"><div class="avw"><div class="av" id="av'+i+'">'+face(SEEDS[i],'')+'</div></div><div class="sn">'+NAMES[i]+'</div><div class="bub" id="bb'+i+'"></div></div>';}
function sceneHtml(){HND=[];SETS=[];PILE=[];
 return '<div class="scn" id="scn"><div class="seats">'+seatHtml(1)+seatHtml(2)+seatHtml(3)+'</div><div class="mid"><div class="pilelab">Table</div><div class="pile" id="pile"></div></div>'+
  '<div class="me"><div class="mel"><span class="mefc" id="av0">'+face(SEEDS[0],'')+'</span><b>You</b><span class="bub me" id="bb0"></span></div><div class="sets" id="msets"></div><div class="tiles" id="mh"></div></div>'+
  '<div class="acts" id="acts"></div><div class="cap" id="cap"></div><div id="ban"></div></div>';}
function run(fn){var my=++SC;fn(my).catch(function(e){if(e!=='dead'){try{console.error(e);}catch(x){}}});}
function chk(my){if(SC!==my){throw 'dead';}}
function wt(ms,my){return sleep(ms).then(function(){chk(my);});}
function cap(t){var e=$('cap');if(e){e.innerHTML=G(t);}}
function bubble(i,t){var e=$('bb'+i);if(!e){return;}e.innerHTML=t||'';e.classList.toggle('on',!!t);}
function hideBubbles(){for(var i=0;i<4;i++){bubble(i,'');}}
function renderHand(sel){var e=$('mh');if(!e){return;}e.innerHTML=HND.map(function(c,i){return '<span class="ht'+(sel?' pk':'')+(HND.fresh===i?' tin':'')+'" id="h'+i+'" onclick="'+(sel?'hpick('+i+')':'')+'">'+T(c,52)+'</span>';}).join('');HND.fresh=-1;}
function renderSets(){var e=$('msets');if(!e){return;}e.innerHTML=SETS.map(function(s){return '<div class="xs tin"><div class="xl">Exposed</div><div class="tiles">'+TS(s.join(' '),52)+'</div></div>';}).join('');}
function renderPile(){var e=$('pile');if(!e){return;}e.innerHTML=PILE.slice(-5).map(function(p,i,a){return '<span class="pt'+(p.fresh?' fresh':'')+'" id="pt'+i+'">'+T(p.c,56)+'</span>';}).join('');}
function flyIn(fromId){var e=$('pile');if(!e||!e.lastChild||!$(fromId)){return;}var tl=e.lastChild,a=$(fromId).getBoundingClientRect(),b=tl.getBoundingClientRect();
 try{tl.animate([{transform:'translate('+(a.left+a.width/2-b.left-b.width/2)+'px,'+(a.top+a.height/2-b.top-b.height/2)+'px) scale(.4) rotate(-40deg)',opacity:0},{transform:'translate(0,0) scale(1.15) rotate(8deg)',opacity:1,offset:.7},{transform:'none',opacity:1}],{duration:700,easing:'ease-out'});}catch(x){}}
function seatThrow(i,c,say,my){var av=$('av'+i);if(av){av.classList.remove('thr');void av.offsetWidth;av.classList.add('thr');}
 PILE.push({c:c,fresh:true,who:i});renderPile();flyIn('av'+i);bubble(i,say||'');}
function meThrow(c){var k=HND.indexOf(c);if(k>=0){HND.splice(k,1);}renderHand(false);PILE.push({c:c,fresh:true,who:0});renderPile();flyIn('mh');}
function choose(opts,my){return new Promise(function(res){var e=$('acts');if(!e){return;}e.innerHTML=opts.map(function(o){return '<button class="'+(o.go?'tgo':'tbtn')+'" data-k="'+o.id+'">'+o.txt+'</button>';}).join('');
  e.onclick=function(ev){var b=ev.target.closest('button');if(!b){return;}e.innerHTML='';e.onclick=null;res(b.getAttribute('data-k'));};});}
function pickTile(fn,my){return new Promise(function(res){renderHand(true);window.hpick=function(i){var c=HND[i];var r=fn(c);if(r===true){res(c);}else{var el=$('h'+i);if(el){el.classList.add('bad');setTimeout(function(){if(el){el.classList.remove('bad');}},900);}cap(r);}};});}
function winBanner(t){var e=$('ban');if(e){e.innerHTML='<div class="big pop" style="text-align:center">&#127881; '+t+' &#127881;</div>';}}
/* scene: Doug throws a 3 Bamboo; you claim a pung, play on, and win */
async function scenePung(my){
 HND=['3B','3B','4B','5B','6B','7B','7B','7B','RD','RD','RD','2B','WD'];renderHand(false);renderSets();renderPile();
 cap('This is your hand: 13 tiles. You hold <b>two 3 Bamboo</b>. Watch what Doug does.');await wt(1600,my);
 bubble(1,'My turn... I draw a tile.');await wt(1300,my);
 seatThrow(1,'3B','I throw a 3 Bamboo!',my);
 cap('Doug threw a <b>3 Bamboo</b>. You hold two 3 Bamboo, so the discard gives you a <b>pung</b>. Press <b>Claim pung</b>.');
 while(true){var ch=await choose([{id:'c',txt:'Claim pung',go:true},{id:'p',txt:'Pass'}],my);chk(my);
  if(ch=='c'){break;}bubble(1,'');cap('You can take that 3 Bamboo! You hold two of them, so with Doug\'s you have a <b>pung</b>. Press <b>Claim pung</b>.');}
 bubble(1,'');PILE.pop();renderPile();HND.splice(HND.indexOf('3B'),1);HND.splice(HND.indexOf('3B'),1);renderHand(false);SETS.push(['3B','3B','3B']);renderSets();bubble(0,'Pung!');
 cap('Because you used a discard, the pung is laid <b>face up</b> for everyone to see. This is called an [[exposed]] set. It also counts towards your 14 tiles.');await wt(3600,my);bubble(0,'');
 cap('Now you must throw a tile. Click the one you do not need (the White Dragon is not part of anything).');
 await pickTile(function(c){return c=='WD'?true:'Not that one: the '+tname(c)+' is part of your hand. Click the tile that does not belong.';},my);chk(my);meThrow('WD');
 cap('You threw the White Dragon. Now the others play.');await wt(1000,my);
 seatThrow(2,'4C','4 Character.',my);await wt(1300,my);seatThrow(3,'1O','Out goes a 1 Circle.',my);await wt(1400,my);hideBubbles();
 cap('Nobody threw anything you need. Now it is your turn: <b>draw from the wall</b>.');await choose([{id:'d',txt:'Draw from the wall',go:true}],my);chk(my);
 HND.push('2B');HND.fresh=HND.length-1;renderHand(false);
 cap('You drew a <b>2 Bamboo</b>! With the 2 Bamboo you already hold, that is your <b>pair</b>. Four sets and a pair: your hand is complete.');await wt(1500,my);
 winBanner('MAH JONG!');cap('Your 14 tiles: the exposed pung of 3 Bamboo, a chow (4-5-6), a pung of 7 Bamboo, a pung of Red Dragons and a pair of 2 Bamboo. That matches <b>Ordinary Mah Jong</b> in the book (page 42).');allow();}
/* scene (group allows chows): a chow from a discard */
async function sceneChow(my){
 HND=['4C','5C','2B','3B','4B','7O','7O','7O','9B','9B','9B','GD','GD'];renderHand(false);renderSets();renderPile();
 cap('Your group allows chows from discards. You hold <b>4 Character and 5 Character</b>. Watch.');await wt(1600,my);
 bubble(2,'Hmm...');await wt(1100,my);seatThrow(2,'3C','Throwing a 3 Character.',my);
 cap('Oskar threw a <b>3 Character</b>. With your 4 and 5, that makes the chow 3-4-5. Press <b>Claim chow</b>.');
 while(true){var ch=await choose([{id:'c',txt:'Claim chow',go:true},{id:'p',txt:'Pass'}],my);chk(my);if(ch=='c'){break;}bubble(2,'');cap('Take it! 3-4-5 of Characters is a chow.');}
 bubble(2,'');PILE.pop();renderPile();HND.splice(HND.indexOf('4C'),1);HND.splice(HND.indexOf('5C'),1);renderHand(false);SETS.push(['3C','4C','5C']);renderSets();bubble(0,'Chow!');
 cap('The chow is laid <b>face up</b>, just like an exposed pung. <b>Check your hand in the book first</b>: some hands do not allow exposed chows at all.');allow();}
/* scene: a concealed hand; picking up a pung would spoil it */
async function sceneConcealed(my){
 HND=['1B','1B','2B','3B','4B','5B','6B','7B','8B','9B','9B','9B','5C'];renderHand(false);renderSets();renderPile();
 var bk=$('cap');
 cap('You are going for <b>Gates of Heaven</b> (page 9). In the book it is a <b>concealed</b> hand. You hold two 1 Bamboo.');await wt(2400,my);
 bubble(3,'Here goes...');await wt(1200,my);seatThrow(3,'1B','Throwing a 1 Bamboo!',my);
 cap('Arjun threw a <b>1 Bamboo</b>. You hold two, so you <i>could</i> claim a pung. But your hand is concealed. What do you do?');
 while(true){var ch=await choose([{id:'c',txt:'Claim pung'},{id:'p',txt:'Pass',go:true}],my);chk(my);
  if(ch=='p'){break;}bubble(0,'Oops!');cap('If you lay that pung face up, Gates of Heaven <b>no longer counts</b>, because it must be concealed. Wait to draw your own 1 Bamboo instead. Try again.');await wt(300,my);}
 bubble(0,'');bubble(3,'');cap('Good call. You pass and keep waiting. Concealed hands are harder, but they are worth more in the book. <b>Always check the hand first.</b>');allow();}
/* ---- A turn: draw, throw, a discard to pick up, Mah Jong */
function turnSteps(){return [
  S_show('How a turn works','Every turn has the same few steps:<ol class="steps5"><li><b>Draw</b> a tile.</li><li><b>Think</b>: does it help your hand?</li><li><b>Throw</b> one tile away.</li><li>Other players may pick up your discard. You may pick up theirs.</li><li>First to complete a hand from the book calls <b>[[Mah Jong]]</b>.</li></ol><p>Let\'s play a turn. Your hand stays on the table so you can always check it.</p>'),
  {gate:true,replay:true,html:function(){return sceneHtml();},after:function(){run(sceneTurn);}}];}
async function sceneTurn(my){
 var hand=['2B','3B','4B','5C','5C','5C','6O','7O','8O','9B','9B','3C','4C'];HND=hand.slice();renderHand(false);renderSets();renderPile();
 cap('Your hand: 2-3-4 Bamboo, three 5 Character, 6-7-8 Circle, a pair of 9 Bamboo, and <b>3 and 4 Character</b>, which are waiting for a third tile.');await wt(2600,my);
 cap('<b>Step 1: draw.</b> It is your turn. Draw a tile from the wall.');await choose([{id:'d',txt:'Draw',go:true}],my);chk(my);
 HND.push('9O');HND.fresh=HND.length-1;renderHand(false);cap('You drew a <b>9 Circle</b>. It does not fit anywhere in your hand.');await wt(1800,my);
 cap('<b>Step 2: throw one tile.</b> You now have 14. Click the tile you least need.');
 await pickTile(function(c){if(c=='9O'){return true;}var why={'9B':'those two 9 Bamboo are your pair','3C':'3 and 4 Character are waiting for a third tile','4C':'3 and 4 Character are waiting for a third tile','5C':'those 5 Character are a pung'}[c]||'that tile is part of a set already';return 'The '+tname(c)+' is useful: '+why+'. Click the tile that is not part of anything.';},my);chk(my);meThrow('9O');
 cap('Good throw! The 9 Circle was not part of any set, which is what a discard is for. Now the others play.');await wt(1800,my);
 bubble(1,'My go...');await wt(900,my);seatThrow(1,'8B','An 8 Bamboo.',my);
 cap('<b>Step 3: the others play.</b> Doug threw an <b>8 Bamboo</b>. Look at your hand: do you want it?');
 while(true){var c1=await choose([{id:'t',txt:'Pick it up'},{id:'p',txt:'Pass',go:true}],my);chk(my);if(c1=='p'){break;}cap('You have no pair of 8 Bamboo to make a pung with, and it would not finish your hand. Pass on this one.');}
 bubble(1,'');await wt(500,my);bubble(2,'Let me see...');await wt(1100,my);seatThrow(2,'2C','And a 2 Character.',my);
 cap('Oskar threw a <b>2 Character</b>. You hold <b>3 and 4 Character</b>: with the 2, that is a chow 2-3-4, your <b>last set</b>. A discard may finish a chow when it wins the game. It does! Press <b>Mah Jong</b>.');
 while(true){var c2=await choose([{id:'w',txt:'Mah Jong!',go:true},{id:'p',txt:'Pass'}],my);chk(my);if(c2=='w'){break;}cap('Count your sets: 2-3-4 Bamboo, three 5 Character, 6-7-8 Circle, the pair of 9 Bamboo, and with this tile 2-3-4 Character. That is four sets and a pair: take it!');}
 bubble(2,'');PILE.pop();renderPile();HND=['2B','3B','4B','2C','3C','4C','5C','5C','5C','6O','7O','8O','9B','9B'];renderHand(false);
 winBanner('MAH JONG!');cap('Four sets and a pair, and it matches the book. You win! A discard may complete a chow here because it finished the hand.');allow();}
/* ---- Spot the set: free practice with a streak */
function spotSteps(){return [{gate:true,html:function(){return '<h2>Spot the set</h2><p>Tap the group that matches the question. Try for a streak of <b>6 right in a row</b>.</p><div class="score" id="sc"></div><div id="spq"></div>';},
 after:function(){window.NOALLOW=true;var streak=0;
  function newQ(){var k=pick(['chow','pung','kong','pair','mixed','chow','pung']);var st=ask(k);var d=$('spq');if(!d){return;}d.innerHTML=st.html();$('sc').innerHTML='Streak: '+streak+' / 6';
    st.after(d);var inner=window.pickOpt;window.pickOpt=function(i){inner(i);var good=$('fb').innerHTML.indexOf('fb ok')>=0;
      if(good){streak++;$('sc').innerHTML='Streak: '+streak+' / 6';if(streak>=6){$('fb').innerHTML='<div class="big pop">&#127881; 6 in a row!</div>';allow();}else{setTimeout(newQ,1100);}}else{streak=0;$('sc').innerHTML='Streak: 0 / 6';}};}
  newQ();}}];}
/* ---- Fix the hand: which tile finishes it? */
function winCheck(cnt){
 var codes=Object.keys(cnt).filter(function(c){return cnt[c]>0;});
 function sets(c){var k=Object.keys(c).filter(function(x){return c[x]>0;}).sort();if(!k.length){return true;}
  var x=k[0];
  if(c[x]>=3){c[x]-=3;if(sets(c)){c[x]+=3;return true;}c[x]+=3;}
  if(/^\d/.test(x)){var n=num(x),s=su(x),b=(n+1)+s,d=(n+2)+s;if(n<=7&&c[b]>0&&c[d]>0){c[x]--;c[b]--;c[d]--;var r=sets(c);c[x]++;c[b]++;c[d]++;if(r){return true;}}}
  return false;}
 for(var i=0;i<codes.length;i++){var p=codes[i];if(cnt[p]>=2){var c=Object.assign({},cnt);c[p]-=2;if(sets(c)){return true;}}}
 return false;}
function mkHand(){var tries=0;while(tries++<200){var gs=[],c={};
  for(var i=0;i<4;i++){gs.push(Math.random()<.6?rChow():rPung());}
  var pr=rPair();var all=[];gs.forEach(function(g){all=all.concat(g);});all=all.concat(pr);
  all.forEach(function(t){c[t]=(c[t]||0)+1;});if(Object.keys(c).some(function(t){return c[t]>4;})){continue;}
  var rem=all.slice();rem.splice(rnd(12),1);
  var cnt={};rem.forEach(function(t){cnt[t]=(cnt[t]||0)+1;});
  var ans=[];SU.forEach(function(s){for(var n=1;n<=9;n++){var t=n+s;var cc=Object.assign({},cnt);cc[t]=(cc[t]||0)+1;if(cc[t]<=4&&winCheck(cc)){ans.push(t);}}});
  HON.forEach(function(t){var cc=Object.assign({},cnt);cc[t]=(cc[t]||0)+1;if(cc[t]<=4&&winCheck(cc)){ans.push(t);}});
  if(ans.length&&ans.length<=2){return {hand:sortHand(rem),ans:ans};}}
 return {hand:'2B 3B 4B 5C 5C 5C 6O 7O 8O 9B 9B 3C 4C'.split(' '),ans:['2C','5C']};}
function fixSteps(){return [{gate:true,html:function(){return '<h2>Fix the hand</h2><p>This hand has <b>13 tiles</b> and needs <b>one more</b> to win: four sets and a pair. Which tile finishes it? Get <b>3 right</b> to finish.</p><div class="score" id="sc"></div><div id="fxq"></div>';},
 after:function(){window.NOALLOW=true;var right=0;
  function newQ(){if(!$('fxq')){return;}var m=mkHand(),all=[];SU.forEach(function(s){for(var n=1;n<=9;n++){all.push(n+s);}});HON.forEach(function(h){all.push(h);});
   var wrong=shuf(all.filter(function(t){return m.ans.indexOf(t)<0&&m.hand.indexOf(t)>=0;}).concat(shuf(all.filter(function(t){return m.ans.indexOf(t)<0;})))).filter(function(v,i,a){return a.indexOf(v)==i;}).slice(0,3);
   var opts=shuf([m.ans[0]].concat(wrong));$('sc').innerHTML='Correct: '+right+' / 3';
   $('fxq').innerHTML='<div class="lab2">Your hand</div><div class="tiles">'+TS(m.hand.join(' '),52)+'</div><p><b>Which tile completes it?</b></p><div id="opts">'+opts.map(function(t,i){return '<span onclick="fx('+i+')" id="fo'+i+'">'+GR(t,'clickable',64)+'</span>';}).join('')+'</div><div id="fb"></div>';
   window.fx=function(i){var t=opts[i];if(m.ans.indexOf(t)>=0){document.querySelectorAll('#opts span').forEach(function(e){e.style.pointerEvents='none';});$('fo'+i).firstChild.classList.add('good');right++;$('sc').innerHTML='Correct: '+right+' / 3';
      $('fb').innerHTML='<div class="fb ok"><span class="pop">&#127881; Yes!</span> '+T(t,40)+' completes the last set.</div>';if(right>=3){allow();}else{setTimeout(newQ,1500);}}
     else{$('fo'+i).firstChild.classList.add('bad');$('fb').innerHTML='<div class="fb no">That one does not finish a set or the pair. Look for the set that has only two tiles, then think what its third tile is.</div>';}};}
  newQ();}}];}
/* ---- Quick check */
function checkSteps(){var qs=[ask('chow'),ask('pung'),ask('kong'),ask('pair'),ask('mixed'),
  S_choose('You hold two 3 Circles and someone throws a 3 Circle. Can you pick it up?',[{txt:'Yes, for a pung',ok:true},{txt:'No',why:'Pungs can be picked up.'}],'A pung can be made from a discard.'),
  S_choose('A pung made with a discard is laid face up. What is that called?',[{txt:'Exposed',ok:true},{txt:'Concealed',why:'Concealed sets stay hidden in your hand.'}],'An exposed set was made with a discard.')];
 return qs.concat([{html:function(){return '<div class="big pop">&#127881; All done!</div><p>That is every building block. Next time you are in the game, open the <b>Book of hands</b> and see how every hand is built from them.</p>';}}]);}
/* ---- cheat sheet, book, start game */
function sheet(){return '<table class="sheet"><tr><td><b>Chow</b></td><td>'+GR('3B 4B 5B','',76)+'</td><td>3 in a row, one suit</td></tr>'+
 '<tr><td><b>Pung</b></td><td>'+GR('7C 7C 7C','',76)+'</td><td>3 the same</td></tr><tr><td><b>Kong</b></td><td>'+GR('9O 9O 9O 9O','',76)+'</td><td>4 the same</td></tr>'+
 '<tr><td><b>Pair</b></td><td>'+GR('N N','',76)+'</td><td>2 the same</td></tr><tr><td><b>Mixed chow</b></td><td>'+GR('3B 4C 5O','',76)+'</td><td>3 in a row, one of each suit</td></tr><tr><td><b>Terminals</b></td><td>'+GR('1B 9B 1C 9C 1O 9O','',50)+'</td><td>The 1s and 9s. Harder to finish: a 1-2 or 8-9 has only one tile that completes it</td></tr></table>'+
 '<h3>A turn</h3><ol class="steps5"><li>Draw a tile.</li><li>Throw one away.</li><li>Pick up a discard only for a pung or kong (or to win), unless your group allows chows.</li><li>Make a hand that matches the book. Most are 4 sets and a pair.</li><li>Call Mah Jong first to win.</li></ol>'+
 '<h3>Reminders</h3><ul class="steps5"><li>Winds and dragons have no numbers: only pungs, kongs and pairs.</li><li>Numbers never wrap: 9-1-2 is not a chow.</li><li>A hand has 14 tiles.</li><li>Concealed hands cannot have sets made from discards. Check the hand first.</li></ul>';}
function bkFilter(){if(window.famFilter){famFilter($('bksearch').value);}}
function bkChips(){}
var OPENOV=null;
function ovShow(i){OPENOV=i;$(i).style.display='flex';document.body.style.overflow='hidden';var w=$(i).querySelector('.wb');if(w){setTimeout(function(){w.focus();},30);}}
function ovHide(i){$(i).style.display='none';OPENOV=null;document.body.style.overflow='';}
function wscr(d){if(!OPENOV){return;}var w=$(OPENOV).querySelector('.wb');w.scrollBy({top:d*Math.round(w.clientHeight*.85),behavior:'smooth'});}
document.addEventListener('keydown',function(e){if(!OPENOV){return;}var w=$(OPENOV).querySelector('.wb');var inp=e.target&&e.target.tagName=='INPUT';
 if(e.key=='Escape'){ovHide(OPENOV);e.preventDefault();return;}
 var k=e.key;if(k=='ArrowDown'){w.scrollBy({top:70});}else if(k=='ArrowUp'){w.scrollBy({top:-70});}else if(k=='PageDown'){w.scrollBy({top:w.clientHeight*.9});}else if(k=='PageUp'){w.scrollBy({top:-w.clientHeight*.9});}
 else if(k=='Home'&&!inp){w.scrollTop=0;}else if(k=='End'&&!inp){w.scrollTop=w.scrollHeight;}else{return;}e.preventDefault();});
var bkLoaded=false;
$('bkbtn').onclick=function(){ovShow('ovb');if(!bkLoaded&&window.py_tutor_book){py_tutor_book().then(function(r){$('bkbody').innerHTML=r.html;bkLoaded=true;if(window.famInit){famInit();}});}};
$('chbtn').onclick=function(){$('chbody').innerHTML=sheet();ovShow('ovc');};
function startGame(){if(window.py_tutor_play){markDone('play');py_tutor_play();}}
"""

try:
    import mj_book as _mb
    import mj_choose as _mc
    import mj_learn as _ml
    import mj_setup as _ms
    CSS = CSS + _mb.FAM_CSS + _mc.CSS + _ml.CSS + _ms.CSS
    JS = JS + _mb.FAM_JS
except Exception:
    pass
