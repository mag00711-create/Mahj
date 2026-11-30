# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""mj_update.py (web version): the web page is always the newest copy, so there is nothing to update."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


class Updater:
    def __init__(self, *a, **k):
        pass

    def installed(self):
        try:
            return json.loads((BASE / "update.json").read_text(encoding="utf-8"))
        except Exception:
            return None

    def scan(self):
        return None

    def remove(self, v=""):
        return None

    def apply(self, v=""):
        return {"ok": False, "msg": "Updates are not needed in the web version."}

    def relaunch(self):
        return None
