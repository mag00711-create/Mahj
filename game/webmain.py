# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""webmain.py - starts the game inside the browser (or, for tests, on a normal computer)."""
import os
import sys
import types


def start(host, base, files=None):
    sys.path.insert(0, base)
    os.chdir(base)
    import webshim
    webshim.set_host(host)
    webshim.restore_files(base, files or {})
    import Trainer as T
    import mj_app
    import mj_web
    web = mj_web.Web()
    args = types.SimpleNamespace(tiles=[], wind=None, draws=18, sims=3000, top=12, tile_height=72,
                                 replace=False, keep_console=False)
    webshim.watch_files(base)
    try:
        mj_app.run(T, web, args)
    except webshim.Exit:
        pass
    except Exception:
        import traceback
        webshim.post({"t": "fatal", "text": traceback.format_exc()})
        raise
    webshim.save_now()
    webshim.post({"t": "exit"})
