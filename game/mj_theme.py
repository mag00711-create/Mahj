# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""
mj_theme.py - colour themes.

Every colour written as a hex code in the page's styles is swapped for a variable that falls back to the original
colour, so the normal "Classic green" look is exactly what it always was.  A theme is just a set of new values for those
variables, worked out from each original colour (hue, lightness, saturation), so a theme costs nothing while playing.
The tile pictures are never touched.
"""
import colorsys
import re

THEMES = [("classic", "Classic green"), ("dark", "Dark"), ("sunset", "Sunset"), ("midnight", "Midnight blue"),
          ("casino", "Casino red"), ("slate", "Slate"), ("ocean", "Ocean"), ("plum", "Plum")]
IDS = [t[0] for t in THEMES]

# colours that belong to the tile faces: never themed
KEEP = {"f4efe0", "f4ecd0", "ffffff_tile"}

_HEX = re.compile(r"(?<=[:\s,(])#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])(?![^{};]*\{)")


def _norm(h):
    h = h.lower()
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return h


def _rgb(h6):
    return tuple(int(h6[i:i + 2], 16) for i in (0, 2, 4))


def _hex(r, g, b):
    return "%02x%02x%02x" % tuple(max(0, min(255, int(round(v)))) for v in (r, g, b))


def _hsl(h6):
    r, g, b = [v / 255.0 for v in _rgb(h6)]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360.0, s, l


def _fromhsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h % 360.0) / 360.0, max(0, min(1, l)), max(0, min(1, s)))
    return _hex(r * 255, g * 255, b * 255)


def _felt(h, s):
    """Is this one of the greens that make up the table (not a bright status green)?"""
    return 70 <= h <= 190 and s < 0.78


def convert(theme, h6):
    """The colour h6 (6 hex digits) as it looks in this theme."""
    if theme == "classic" or h6 in KEEP:
        return h6
    h, s, l = _hsl(h6)
    if theme == "dark":
        if _felt(h, s) or s < 0.12:
            return _fromhsl(220, min(s, 0.12), l * 0.78 + (0.02 if l < 0.5 else 0))
        return _fromhsl(h, s, l)
    if theme == "sunset":
        if _felt(h, s):
            return _fromhsl(14, min(0.62, s * 0.8), l * 0.92)
        if s < 0.12:
            return _fromhsl(20, 0.14 if l < 0.6 else s, l)
        return _fromhsl(h, s, l)
    if theme == "midnight":
        if _felt(h, s):
            return _fromhsl(222, s * 0.85, l)
        return _fromhsl(h, s, l)
    if theme == "casino":
        if _felt(h, s):
            return _fromhsl(352, s * 0.9, l * 0.95)
        return _fromhsl(h, s, l)
    if theme == "slate":
        if _felt(h, s) or s < 0.12:
            return _fromhsl(212, min(s * 0.45, 0.22), l)
        return _fromhsl(h, s * 0.9, l)
    if theme == "ocean":
        if _felt(h, s):
            return _fromhsl(186, min(0.7, s * 0.95), l * 0.95)
        if s < 0.12:
            return _fromhsl(190, 0.12 if l < 0.6 else s, l)
        return _fromhsl(h, s, l)
    if theme == "plum":
        if _felt(h, s):
            return _fromhsl(284, min(0.5, s * 0.7), l * 0.98)
        if s < 0.12:
            return _fromhsl(285, 0.12 if l < 0.6 else s, l)
        return _fromhsl(h, s, l)
    return h6


def _vname(h6):
    return "--k" + h6


def themeize(html, current=""):
    """Swap every hex colour in a page for a theme variable and add the theme definitions.  Returns the page."""
    found = {}

    def sub(m):
        raw = m.group(1)
        if len(raw) == 8:
            h6, a = raw[:6].lower(), int(raw[6:], 16) / 255.0
        else:
            h6, a = _norm(raw), None
        if h6 in KEEP:
            return m.group(0)
        r, g, b = _rgb(h6)
        found[h6] = (r, g, b)
        base = "var(%s,%d %d %d)" % (_vname(h6), r, g, b)
        return "rgb(%s / %s)" % (base, ("%.2f" % a).rstrip("0").rstrip(".") if a is not None else "1") if a is not None \
            else "rgb(%s)" % base

    out = _HEX.sub(sub, html)
    if not found:
        return out
    css = []
    for tid in IDS[1:]:
        decl = ";".join("%s:%d %d %d" % ((_vname(h6),) + _rgb(convert(tid, h6))) for h6 in sorted(found))
        css.append('html[data-theme="%s"]{%s}' % (tid, decl))
    head = ('<style id="themecss">' + "".join(css) + '</style><script>document.documentElement.setAttribute("data-theme","'
            + (current if (current in IDS or current == "@@T@@") else "plum") + '");</script>')
    i = out.lower().find("<head>")
    if i >= 0:
        return out[:i + 6] + head + out[i + 6:]
    m = re.match(r"\s*<!doctype[^>]*>", out, re.I)
    return (out[:m.end()] + head + out[m.end():]) if m else head + out
