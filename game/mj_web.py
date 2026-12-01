# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""
mj_web.py (web version) - the "window" is a page in the browser. Same names as the desktop version, so the game
does not notice: set_content shows a page, evaluate runs a line of JavaScript in it, and clicks in the page
arrive as calls to the functions the game registered with expose_function.
"""
import json
import re
from pathlib import Path

import webshim
import mj_phone
from mj_theme import themeize

BASE = Path(__file__).resolve().parent


def press_f11():
    return False        # the page itself switches full screen on (see the shim below)


class Web:
    def __init__(self):
        self.handlers = webshim.HANDLERS
        self.closed = webshim._closed
        self.html = ""
        self.ver = 1
        self.theme_id = "plum"
        self._tc = (0, "")
        self.tiles_dir = BASE / "tiles"

    def _shim(self):
        names = json.dumps(sorted(self.handlers))
        return ("<style>@media (pointer:coarse){#tbhot{display:none!important}}</style>"
                "<script>(function(){var N=%s;"
                "N.forEach(function(n){window['py_'+n]=function(){var a=[].slice.call(arguments);"
                "try{return parent.__mjcall(n,a)}catch(e){return Promise.resolve(null)}}});"
                "window.py_fullscreen=function(){try{var d=parent.document;"
                "if(d.fullscreenElement){d.exitFullscreen()}else{d.documentElement.requestFullscreen()}}catch(e){}"
                "return Promise.resolve(true)};"
                "try{if(matchMedia('(pointer:coarse)').matches){setInterval(function(){var t=document.getElementById('turnmsg');"
                "if(!t){return}var s=t.textContent;if(s.indexOf('Right\\u2011click')<0){return}"
                "t.textContent=s.replace(/Right\\u2011click a tile\\s*to discard, left\\u2011click\\s*and hold to lock/,"
                "'Tap a tile to lift,\\ntap again to discard,\\nhold to lock')},300)}}catch(e){}"
                "})();</script>") % names

    def page(self):
        html = self.html
        try:
            if self._tc[0] != self.ver:
                self._tc = (self.ver, themeize(html, "@@T@@"))
            html = self._tc[1].replace('"@@T@@"', '"%s"' % self.theme_id)
        except Exception as e:
            print("Theme step skipped:", e)
        html = html.replace("/tiles/", "tiles/")
        k = html.rfind("</body>")                       # the phone layout goes last so its rules win
        extra = "<style>" + mj_phone.CSS + "</style><script>" + mj_phone.JS + "</script>"
        html = html[:k] + extra + html[k:] if k >= 0 else html + extra
        m = re.match(r"\s*<!doctype[^>]*>", html, re.I)
        if m:
            return html[:m.end()] + self._shim() + html[m.end():]
        return self._shim() + html

    def set_content(self, html):
        self.html = html
        self.ver += 1
        webshim.post({"t": "content", "html": self.page()})

    def evaluate(self, js, arg=None):
        webshim.post({"t": "eval", "js": js, "arg": arg})

    def goto(self, *_a, **_k):
        pass

    def wait_for_timeout(self, ms):
        webshim.sleep(ms / 1000.0)

    def bring_to_front(self):
        pass

    def expose_function(self, name, fn):
        self.handlers[name.replace("py_", "", 1) if name.startswith("py_") else name] = fn

    def close_window(self):
        webshim.save_now()
        webshim.post({"t": "exit"})

    def start(self):
        return 0

    def open_window(self):
        pass

    def kill_window(self):
        pass


def early(open_window=True):
    return Web()
