/* (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
   Room codes, open tables and friends. Talks to the small room server (config.js). Lives in the page around the game, so it
   keeps working while the game screens change. The game screens reach it through  parent.MJ.rooms  and  parent.MJ.friends. */
(function () {
  const MJ = window.MJ = window.MJ || {};
  const base = () => (window.MJ_ROOMS || "").replace(/\/+$/, "");
  const ls = {
    get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} },
  };

  /* ---------- talking to the server (it may be asleep: the first call can take about a minute) ---------- */
  async function api(path, body, ms) {
    const c = new AbortController(), to = setTimeout(() => c.abort(), ms || 20000);
    try {
      const r = await fetch(base() + path, body ? { method: "POST", headers: { "Content-Type": "text/plain" }, body: JSON.stringify(body), signal: c.signal } : { signal: c.signal });
      const j = await r.json().catch(() => ({}));
      j._status = r.status; return j;
    } finally { clearTimeout(to); }
  }
  const R = {
    state: "idle",             // idle | waking | ready | down
    enabled: () => !!base(),
    wake() {
      if (!R.enabled()) return Promise.resolve(false);
      if (R.state === "ready") return Promise.resolve(true);
      if (R._wake) return R._wake;
      R.state = "waking";
      R._wake = (async () => {
        for (let i = 0; i < 2; i++) {
          try { const j = await api("/health", null, 75000); if (j.ok) { R.state = "ready"; R._wake = null; return true; } } catch (e) {}
        }
        R.state = "down"; R._wake = null; return false;
      })();
      return R._wake;
    },

    /* ----- hosting ----- */
    host: null, wantOpen: false, priv: true, info: { free: 3, name: "", names: [], playing: false }, offers: {}, offersDirty: false, replies: [], lastAlive: 0, lastLobby: 0, making: null,
    async ensureRoom(name, ver) {
      if (R.host) return R.host;
      if (R.making) return R.making;
      R.making = (async () => {
        if (!(await R.wake())) { R.making = null; return null; }
        try {
          const keep = R.lastHost && R.lastHost.name === name ? R.lastHost : null;     // same code again if the server lost the room
          const j = await api("/host", { name: name, ver: ver, priv: R.priv, code: keep && keep.room, key: keep && keep.key });
          if (j.room) { R.host = { room: j.room, key: j.key, ver: ver, sid: j.sid }; R.lastHost = { room: j.room, key: j.key, name: name }; R.offersDirty = true; }
        } catch (e) {}
        R.making = null; return R.host;
      })();
      return R.making;
    },
    alive() { R.lastAlive = Date.now(); },
    inLobby() { R.lastLobby = Date.now(); R.lastAlive = Date.now(); },
    setInfo(i) { Object.assign(R.info, i); },
    setOffers(map) { const a = JSON.stringify(map); if (a !== JSON.stringify(R.offers)) { R.offers = map; R.offersDirty = true; } },
    setOpen(b) { R.wantOpen = !!b; },
    takeReplies() { const r = R.replies; R.replies = []; return r; },
    async close() { const h = R.host; R.host = null; try { MJ.spec && MJ.spec.castStop(); } catch (e) {} R.lastHost = null; R.offers = {}; if (h) { try { await api("/close", { room: h.room, key: h.key }); } catch (e) {} } },
    link(room) { return MJ.base + "#room=" + room; },

    /* ----- joining ----- */
    pending: null,
    async take(room, name, ver, rid) {
      if (!(await R.wake())) return { error: "down" };
      try {
        const j = await api("/take", { room: room.toUpperCase(), name: name, ver: ver, rid: rid || undefined });
        if (j.slot) { R.pending = { room: room.toUpperCase(), slot: j.slot, token: j.token, sent: false }; R.pendingAt = Date.now(); }
        return j;
      } catch (e) { return { error: "down" }; }
    },
    async sendReply(code) {
      const p = R.pending; if (!p || p.sent || !code) return;
      p.sent = true;
      try { await api("/reply", { room: p.room, slot: p.slot, token: p.token, code: code }); } catch (e) { p.sent = false; }
    },
    async tables() { if (!R.enabled()) return []; if (R.state !== "ready") { if (R.state === "waking" || R.state === "idle") { R.wake(); } return null; } try { const j = await api("/tables", null, 8000); return j.tables || []; } catch (e) { return []; } },
  };
  MJ.rooms = R;

  // one tick every 3 s: heartbeat, offers in, replies out
  setInterval(async () => {
    const h = R.host; if (!h) return;
    if (Date.now() - R.lastAlive > 600000) { R.close(); return; }         // the host left the online screens for 10 minutes: the room is closed
    try {
      if (R.offersDirty) { R.offersDirty = false; await api("/offers", { room: h.room, key: h.key, offers: R.offers }); }
      const j = await api("/beat", { room: h.room, key: h.key, priv: R.priv, free: R.info.free, name: R.info.name, names: R.info.names, playing: !!R.info.playing });
      if (j._status === 404) {                                           // the server forgot the room (restart): put the same room back
        const k = await api("/host", { name: R.info.name || "Host", ver: h.ver, priv: R.priv, code: h.room, key: h.key });
        if (!k.room) { R.host = null; } else { R.host.sid = k.sid || R.host.sid; R.offersDirty = true; }
        return;
      }
      (j.replies || []).forEach((x) => R.replies.push(x));
    } catch (e) {}
  }, 3000);

  /* ---------- friends ---------- */
  let id = ls.get("mjid", "");
  if (!/^[0-9a-f]{16,}$/.test(id)) { id = Array.from(crypto.getRandomValues(new Uint8Array(12))).map((b) => b.toString(16).padStart(2, "0")).join(""); ls.set("mjid", id); }
  const F = {
    id: id,
    name: ls.get("mjname", ""),
    list() { try { return JSON.parse(ls.get("mjfriends", "[]")); } catch (e) { return []; } },
    save(l) { ls.set("mjfriends", JSON.stringify(l)); },
    status: { friends: [], incoming: [] },
    link() { return MJ.base + "#friend=" + F.id + "~" + encodeURIComponent(F.name || "Friend"); },
    add(fid, name) { const l = F.list(); if (fid === F.id) return; if (!l.find((x) => x.id === fid)) { l.push({ id: fid, name: name }); F.save(l); } F.beat(); },
    remove(fid) { F.save(F.list().filter((x) => x.id !== fid)); F.beat(); },
    /* messages to friends: kept on this device; the room server holds them for a friend who is offline until they next open the game */
    thread(fid) { try { return JSON.parse(ls.get("mjchat:" + fid, "[]")); } catch (e) { return []; } },
    putThread(fid, l) { ls.set("mjchat:" + fid, JSON.stringify(l.slice(-100))); },
    unreadMap() { try { return JSON.parse(ls.get("mjunread", "{}")); } catch (e) { return {}; } },
    unreadTotal() { const m = F.unreadMap(); let n = 0; for (const k in m) n += m[k] || 0; return n; },
    markRead(fid) { const m = F.unreadMap(); if (m[fid]) { delete m[fid]; ls.set("mjunread", JSON.stringify(m)); } },
    dnd: ls.get("mjdnd", "") === "1",
    setDnd(v) { F.dnd = !!v; ls.set("mjdnd", F.dnd ? "1" : ""); F.beat(); },
    viewing: "",                       // the friend whose messages are on screen right now
    ackq: [],
    send(fid, text) {
      text = (text || "").trim().slice(0, 500); if (!text) return;
      const mid = Array.from(crypto.getRandomValues(new Uint8Array(6))).map((b) => b.toString(16).padStart(2, "0")).join("");
      const l = F.thread(fid); l.push({ m: mid, me: 1, t: Math.floor(Date.now() / 1000), x: text }); F.putThread(fid, l);
      let out = []; try { out = JSON.parse(ls.get("mjout", "[]")); } catch (e) {}
      out.push({ to: fid, mid: mid, text: text }); ls.set("mjout", JSON.stringify(out.slice(-60)));
      if (F.onchange) F.onchange(); F.flush();
    },
    async flush() {
      if (!R.enabled() || !F.name) return;
      let out = []; try { out = JSON.parse(ls.get("mjout", "[]")); } catch (e) {}
      if (!out.length) return;
      if (R.state !== "ready" && !(await R.wake())) return;
      for (const m of out.slice()) {
        try { await api("/msg", { id: F.id, name: F.name, to: m.to, mid: m.mid, text: m.text }, 15000); } catch (e) { return; }
        let cur = []; try { cur = JSON.parse(ls.get("mjout", "[]")); } catch (e) {}
        ls.set("mjout", JSON.stringify(cur.filter((x) => x.mid !== m.mid)));
      }
      if (F.onchange) F.onchange();
    },
    take(msgs) {
      const known = {}; F.list().forEach((x) => { known[x.id] = x; });
      let seen = []; try { seen = JSON.parse(ls.get("mjseen", "[]")); } catch (e) {}
      let fresh = 0;
      (msgs || []).forEach((m) => {
        F.ackq.push(m.i);
        if (seen.indexOf(m.i) >= 0 || !known[m.f]) return;           // already have it, or not from one of your friends
        seen.push(m.i);
        const l = F.thread(m.f); l.push({ m: m.i, me: 0, t: m.t, x: m.x }); F.putThread(m.f, l);
        if (F.viewing === m.f && (panelEl || F.fvOn) && !document.hidden) { /* being read */ } else {
          const u = F.unreadMap(); u[m.f] = (u[m.f] || 0) + 1; ls.set("mjunread", JSON.stringify(u));
          fresh++; if (MJ.say && !panelEl && !F.dnd) { MJ.say(null, { name: (known[m.f].name || m.n || "A friend"), text: String(m.x).slice(0, 80) }); try { navigator.vibrate && navigator.vibrate([120, 70, 120]); } catch (e) {} }
        }
      });
      ls.set("mjseen", JSON.stringify(seen.slice(-300)));
      return fresh;
    },
    async beat() { if (F.busy) return; F.busy = true; try { await F.beat0(); } finally { F.busy = false; } },
    async beat0() {
      if (!R.enabled() || !F.name || document.hidden) return;
      if (R.state !== "ready" && !(await R.wake())) return;
      try {
        const ack = F.ackq.slice(0, 100);
        const j = await api("/presence", { id: F.id, name: F.name, friends: F.list().map((x) => x.id), room: R.host ? R.host.room : "", ack: ack, dnd: F.dnd ? 1 : 0 }, 15000);
        F.ackq = F.ackq.filter((i) => ack.indexOf(i) < 0);
        if (j.friends) {
          const nowOn = {}; j.friends.forEach((x) => { if (x.online) nowOn[x.id] = x.name; });
          if (F.prevOn) { for (const k in nowOn) if (!F.prevOn[k] && !F.dnd) { F.arrT = Date.now(); F.arrName = nowOn[k]; } }
          F.prevOn = nowOn;
        }
        if (j.friends) { F.status = j; F.take(j.msgs); if (F.onchange) F.onchange(); if (F.checkInvites) F.checkInvites(); }
        F.flush();
      } catch (e) {}
    },
    setName(n) { F.name = (n || "").trim().slice(0, 24); ls.set("mjname", F.name); F.beat(); },
    open() { panel(); },
  };
  MJ.friends = F;

  /* ---------- visitor log: tells the owner who opened a link and who played (read in About > Admin, needs the owner's code) ---------- */
  const LG = {
    tag: ls.get("mjfrom", ""),
    state() {
      let g = null; try { g = document.getElementById("game").contentWindow; } catch (e) {}
      const S = g && g.S; return { play: !!(S && S.phase === "play"), online: !!(S && S.online), name: (S && S.me && S.me !== "You" ? S.me : "") || F.name };
    },
    async send(ev) {
      if (!R.enabled()) return;
      try {
        const st = LG.state();
        await api("/visit", { id: F.id, name: st.name, tag: LG.tag, ev: ev, play: st.play, online: st.online }, 70000);
      } catch (e) {}
    },
  };
  try {
    const m = /[#&]from=([^&]*)/.exec(location.hash);
    if (m) {
      const t = decodeURIComponent(m[1]).slice(0, 30).trim();
      if (t) { LG.tag = t; ls.set("mjfrom", t); }
      history.replaceState(null, "", location.pathname + location.search + location.hash.replace(/[#&]from=[^&]*/, "").replace(/^&/, "#"));
    }
  } catch (e) {}
  setTimeout(() => LG.send("open"), 800);
  setTimeout(() => { if (!document.hidden) LG.send("beat"); }, 25000);
  setInterval(() => { if (!document.hidden) LG.send("beat"); }, 60000);
  MJ.logNow = (ev) => LG.send(ev);
  MJ.admin = async (code) => { const j = await api("/admin", { code: String(code || "") }, 70000); return j; };
  setInterval(() => { if (F.name && (F.list().length || panelEl)) F.beat(); }, 4000);
  MJ.unread = () => F.unreadTotal();

  /* ---------- the friends panel ---------- */
  let panelEl = null;
  function el(tag, attrs, kids) {
    const e = document.createElement(tag);
    for (const k in attrs || {}) { if (k === "text") e.textContent = attrs[k]; else if (k === "on") for (const ev in attrs.on) e.addEventListener(ev, attrs.on[ev]); else e.setAttribute(k, attrs[k]); }
    (kids || []).forEach((c) => c && e.appendChild(typeof c === "string" ? document.createTextNode(c) : c));
    return e;
  }
  const CSS = `#mjpanel{position:fixed;inset:0;z-index:2000;background:#000b;display:flex;align-items:flex-start;justify-content:center;overflow:auto;padding:12px;font:15px/1.4 system-ui,sans-serif;color:#f4ecd0}
#mjpanel .box{background:#2a1d3a;border:2px solid #e8c66a;border-radius:16px;max-width:460px;width:100%;padding:14px 16px;margin:auto}
#mjpanel h2{margin:0 0 6px;color:#e8c66a;font:700 20px Georgia,serif}#mjpanel h3{margin:14px 0 6px;font-size:15px;color:#e8c66a}
#mjpanel .row{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:6px 0}
#mjpanel button{height:38px;padding:0 14px;border-radius:9px;border:1px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;font:600 14px system-ui;cursor:pointer}
#mjpanel button.pri{background:#e8c66a;color:#241a05;border-color:#e8c66a}#mjpanel button.sm{height:32px;padding:0 10px;font-size:13px}
#mjpanel input{height:38px;border-radius:9px;border:1px solid #6b5a8a;background:#160f20;color:#f4ecd0;padding:0 10px;font:15px system-ui;flex:1;min-width:0}
#mjpanel .fr{display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid #4a3a62}
#mjpanel .dot{width:12px;height:12px;border-radius:50%;background:#6b6b6b;flex:none}#mjpanel .dot.on{background:#46d36b;box-shadow:0 0 8px #46d36b}
#mjpanel .nm{flex:1;min-width:0}#mjpanel small{color:#c9bfa0;display:block}
#mjpanel .fcar{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x proximity;padding:4px 2px 8px;scrollbar-width:none}#mjpanel .fcar::-webkit-scrollbar{display:none}
#mjpanel .fc{flex:0 0 118px;height:auto;min-height:58px;display:flex;flex-direction:column;align-items:flex-start;gap:1px;padding:6px 9px;text-align:left;position:relative;scroll-snap-align:start;opacity:.62}
#mjpanel .fc.on{opacity:1;border-color:#46d36b}#mjpanel .fc.sel{border-color:#e8c66a;background:#4b3a6a;opacity:1}
#mjpanel .fc b{font-size:14px;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#mjpanel .fc .dot{position:absolute;right:8px;top:8px;width:9px;height:9px}
#mjpanel .fc .ub{position:absolute;right:6px;bottom:5px;font-style:normal;font-size:12px;background:#e8c66a;color:#241a05;border-radius:9px;padding:0 6px;animation:mjfl 1.2s infinite}
@keyframes mjfl{50%{opacity:.45}}
#mjpanel .nav{justify-content:space-between;margin:0 0 4px}#mjpanel .nav small{flex:1;text-align:center}
#mjpanel .msgw{border:1px solid #4a3a62;border-radius:12px;padding:8px 10px;margin:4px 0 6px;background:#20162e}
#mjpanel .mh{display:flex;align-items:center;gap:8px;flex-wrap:wrap}#mjpanel .mh small{flex-basis:100%}
#mjpanel .thr{max-height:210px;overflow-y:auto;display:flex;flex-direction:column;gap:5px;margin:8px 0;padding:2px}
#mjpanel .bub{max-width:82%;padding:5px 9px;border-radius:12px;word-break:break-word}#mjpanel .bub small{font-size:10px;opacity:.75}
#mjpanel .bub.me{align-self:flex-end;background:#e8c66a;color:#241a05}#mjpanel .bub.me small{color:#241a05}#mjpanel .bub.they{align-self:flex-start;background:#3a2a52}`;
  function panel() {
    if (panelEl) { panelEl.remove(); panelEl = null; }
    if (!document.getElementById("mjpanelcss")) { const s = el("style", { id: "mjpanelcss" }); s.textContent = CSS; document.head.appendChild(s); }
    panelEl = el("div", { id: "mjpanel" });
    const box = el("div", { class: "box" }); panelEl.appendChild(box);
    panelEl.addEventListener("click", (e) => { if (e.target === panelEl) close(); });
    const close = () => { if (panelEl) { panelEl.remove(); panelEl = null; F.onchange = null; F.viewing = ""; } };
    let sel = "", lastSig = "";
    const sigOf = () => JSON.stringify([F.status.friends, F.status.incoming, F.list(), F.unreadMap(), sel, sel ? F.thread(sel).length : 0, F.name, F.dnd, R.host && R.host.room, ls.get("mjout", "[]").length]);
    const order = () => {                                            // online friends first, then the others by name
      const st = F.status.friends || [];
      return F.list().map((m) => ({ m: m, s: st.find((x) => x.id === m.id) })).sort((a, b) => ((b.s && b.s.online ? 1 : 0) - (a.s && a.s.online ? 1 : 0)) || String(a.m.name).localeCompare(String(b.m.name)));
    };
    const ago = (t) => { const d = new Date(t * 1000), n = new Date(); const hm = d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", hour12: false }); return d.toDateString() === n.toDateString() ? hm : d.toLocaleDateString([], { day: "numeric", month: "short" }) + " " + hm; };
    const draw = () => {
      if (!panelEl) return;
      const keepIn = box.querySelector(".mi"), keepVal = keepIn ? keepIn.value : "", keepFocus = !!keepIn && document.activeElement === keepIn;
      const keepCar = box.querySelector(".fcar"), keepScroll = keepCar ? keepCar.scrollLeft : 0, keepThr = box.querySelector(".thr"), thrBottom = !keepThr || keepThr.scrollTop + keepThr.clientHeight >= keepThr.scrollHeight - 30;
      lastSig = sigOf();
      box.textContent = "";
      if (!R.enabled()) { box.appendChild(el("h2", { text: "Friends" })); box.appendChild(el("p", { text: "The room server is not set up yet, so friends and room codes are switched off. The long invitation codes still work." })); box.appendChild(el("button", { text: "Close", on: { click: close } })); return; }
      const all = order(), nOn = all.filter((x) => x.s && x.s.online).length;
      box.appendChild(el("h2", { text: "Friends online" + (all.length ? " (" + nOn + " of " + all.length + ")" : "") }));
      box.appendChild(el("div", { class: "row" }, [el("button", { class: "sm" + (F.dnd ? " pri" : ""), text: F.dnd ? "\uD83D\uDD15 Do Not Disturb is ON (tap to turn off)" : "\uD83D\uDD14 Do Not Disturb: appear offline", on: { click: () => { F.setDnd(!F.dnd); draw(); } } })]));
      if (!F.name) {
        const nm0 = el("input", { placeholder: "Your name (friends will see it)", value: F.name, maxlength: "24" });
        box.appendChild(el("small", { text: "Type your name and press Save to turn friends on." }));
        box.appendChild(el("div", { class: "row" }, [nm0, el("button", { class: "pri", text: "Save", on: { click: () => { F.setName(nm0.value); draw(); } } })]));
        box.appendChild(el("div", { class: "row" }, [el("button", { text: "Close", on: { click: close } })])); return;
      }
      // the friends, side by side: online ones first
      const un = F.unreadMap();
      if (!all.length) box.appendChild(el("small", { text: "No friends yet. Send your friend link below." }));
      else {
        const car = el("div", { class: "fcar" });
        all.forEach(({ m, s }) => {
          const on = !!(s && s.online), sub = !on ? "Offline" : (s.room ? "Hosting " + s.room : "Online");
          car.appendChild(el("button", { class: "fc" + (on ? " on" : "") + (m.id === sel ? " sel" : ""), on: { click: () => { sel = m.id === sel ? "" : m.id; F.viewing = sel; if (sel) F.markRead(sel); draw(); } } },
            [el("span", { class: "dot" + (on ? " on" : "") }), el("b", { text: m.name || (s && s.name) || "Friend" }), el("small", { text: sub }), un[m.id] ? el("i", { class: "ub", text: "\u2709 " + un[m.id] }) : null]));
        });
        box.appendChild(car);
        box.appendChild(el("div", { class: "row nav" }, [
          el("button", { class: "sm", text: "\u25C0", on: { click: () => car.scrollBy({ left: -150, behavior: "smooth" }) } }),
          el("small", { text: sel ? "" : "Tap a friend to message them" }),
          el("button", { class: "sm", text: "\u25B6", on: { click: () => car.scrollBy({ left: 150, behavior: "smooth" }) } })]));
        car.scrollLeft = keepScroll;
      }
      // the message window for the chosen friend
      const cur = all.find((x) => x.m.id === sel);
      if (sel && !cur) { sel = ""; F.viewing = ""; }
      if (cur) {
        const { m, s } = cur, on = !!(s && s.online);
        box.appendChild(el("div", { class: "msgw" }, []));
        const w = box.lastChild;
        w.appendChild(el("div", { class: "mh" }, [el("span", { class: "dot" + (on ? " on" : "") }), el("b", { text: m.name || "Friend" }), el("small", { text: on ? (s.room ? "Hosting a table: room " + s.room : "Online") : "Offline: they will see your message when they next open the game" })]));
        const thr = el("div", { class: "thr" });
        const l = F.thread(m.id);
        if (!l.length) thr.appendChild(el("small", { text: "No messages yet." }));
        let out = []; try { out = JSON.parse(ls.get("mjout", "[]")).map((x) => x.mid); } catch (e) {}
        l.forEach((x) => thr.appendChild(el("div", { class: "bub " + (x.me ? "me" : "they") }, [el("span", { text: x.x }), el("small", { text: ago(x.t) + (x.me && out.indexOf(x.m) >= 0 ? " \u00B7 sending\u2026" : (x.me ? " \u00B7 sent" : "")) })])));
        w.appendChild(thr);
        const mi = el("input", { class: "mi", placeholder: "Message to " + (m.name || "your friend"), maxlength: "500" });
        const go = () => { const v = mi.value; if (v.trim()) { mi.value = ""; F.send(m.id, v); } };
        mi.addEventListener("keydown", (e) => { if (e.key === "Enter") go(); });
        w.appendChild(el("div", { class: "row" }, [mi, el("button", { class: "pri sm", text: "Send", on: { click: go } })]));
        const bt = [];
        if (s && s.online && s.room && s.free) bt.push(el("button", { class: "sm pri", text: "Join their table", on: { click: () => { R.autoRoom = s.room; MJ.say && MJ.say("Choose Multiplayer, then Join a game: the room code " + s.room + " is filled in for you."); close(); } } }));
        bt.push(el("button", { class: "sm", text: "Remove friend", on: { click: () => { F.remove(m.id); sel = ""; F.viewing = ""; draw(); } } }));
        w.appendChild(el("div", { class: "row" }, bt));
        mi.value = keepVal;
        setTimeout(() => { if (thrBottom || !keepThr) thr.scrollTop = thr.scrollHeight; if (keepFocus) mi.focus(); }, 0);
      }
      // your name
      const nm = el("input", { placeholder: "Your name (friends will see it)", value: F.name, maxlength: "24" });
      box.appendChild(el("h3", { text: "Your name" }));
      box.appendChild(el("div", { class: "row" }, [nm, el("button", { class: "pri", text: "Save", on: { click: () => { F.setName(nm.value); draw(); } } })]));
      // friend link
      box.appendChild(el("h3", { text: "Add a friend" }));
      box.appendChild(el("small", { text: "Send your friend link. When they open it and accept, you will see each other here." }));
      const txt = "Hi! Add me as a friend in Mah Jong so we can see when each other is online: " + F.link();
      const rowb = el("div", { class: "row" });
      if (MJ.canShare && MJ.canShare()) rowb.appendChild(el("button", { class: "sm", text: "Send\u2026", on: { click: () => MJ.share(txt, F.link()) } }));
      rowb.appendChild(el("button", { class: "sm", text: "WhatsApp", on: { click: () => window.open("https://wa.me/?text=" + encodeURIComponent(txt), "_blank") } }));
      rowb.appendChild(el("button", { class: "sm", text: "Email", on: { click: () => window.open("mailto:?subject=" + encodeURIComponent("Mah Jong friend link") + "&body=" + encodeURIComponent(txt)) } }));
      const cp = el("button", { class: "sm", text: "Copy link", on: { click: () => { try { navigator.clipboard.writeText(F.link()); } catch (e) {} cp.textContent = "Copied"; setTimeout(() => (cp.textContent = "Copy link"), 1500); } } });
      rowb.appendChild(cp); box.appendChild(rowb);
      // the plain game address, to paste into any chat app
      box.appendChild(el("h3", { text: "Invite to the game" }));
      box.appendChild(el("small", { text: "Copy the game's website address and paste it into WhatsApp, Messenger, a text or an email." }));
      box.appendChild(el("div", { class: "row" }, [el("input", { value: MJ.base, readonly: "readonly", on: { click: (e) => e.target.select() } })]));
      const cpa = el("button", { class: "sm pri", text: "Copy website address", on: { click: () => { try { navigator.clipboard.writeText(MJ.base); } catch (e) {} cpa.textContent = "Copied"; setTimeout(() => (cpa.textContent = "Copy website address"), 1500); } } });
      const wa2 = el("button", { class: "sm", text: "WhatsApp", on: { click: () => window.open("https://wa.me/?text=" + encodeURIComponent("Come and play Mah Jong with me: " + MJ.base), "_blank") } });
      box.appendChild(el("div", { class: "row" }, [cpa, wa2]));
      // requests
      const inc = (F.status.incoming || []);
      if (inc.length) {
        box.appendChild(el("h3", { text: "Wants to be your friend" }));
        inc.forEach((x) => box.appendChild(el("div", { class: "fr" }, [el("div", { class: "nm", text: x.name || "Someone" }), el("button", { class: "sm pri", text: "Add", on: { click: () => { F.add(x.id, x.name); } } })])));
      }
      if (R.host) {
        box.appendChild(el("h3", { text: "You are hosting: room " + R.host.room }));
        const msg = "Come and play Mah Jong with me! Tap this link (room " + R.host.room + "): " + R.link(R.host.room);
        box.appendChild(el("div", { class: "row" }, [el("button", { class: "sm pri", text: "Call friends on WhatsApp", on: { click: () => window.open("https://wa.me/?text=" + encodeURIComponent(msg), "_blank") } })]));
      }
      box.appendChild(el("div", { class: "row" }, [el("button", { text: "Close", on: { click: close } })]));
    };
    F.onchange = () => { if (sigOf() !== lastSig) draw(); };
    document.body.appendChild(panelEl); draw(); F.beat();
  }

  // a short note along the top ("Room KQTF is ready...")
  let bannerEl = null;
  MJ.bannerOff = () => { if (bannerEl) { bannerEl.remove(); bannerEl = null; } };
  MJ.emojiSplit = (t) => { const m = /^((?:\p{Extended_Pictographic}(?:️|‍(?=\p{Extended_Pictographic}))?)+)\s*([\s\S]*)$/u.exec(String(t || "")); return m ? { e: m[1], r: m[2] } : null; };
  (() => { const st = document.createElement("style"); st.textContent = "@keyframes mjnf{0%,100%{border-color:#ffd54a;box-shadow:0 0 0 0 #ffd54a}50%{border-color:#fff;box-shadow:0 0 16px 5px #ffd54a}}.mjnote{animation:mjnf .7s 6}"; document.head.appendChild(st); })();
  MJ.say = (t, o) => {
    MJ.bannerOff();
    const body = el("div", { style: "flex:1;min-width:0" });
    if (o) {
      body.appendChild(el("div", { style: "font:700 13px system-ui;opacity:.85", text: "✉ " + o.name }));
      const sp = MJ.emojiSplit(o.text);
      if (sp) { body.appendChild(el("div", { style: "font-size:54px;line-height:1.1;margin:2px 0", text: sp.e })); if (sp.r) body.appendChild(el("div", { text: sp.r })); }
      else body.appendChild(el("div", { text: o.text }));
    } else body.textContent = t;
    bannerEl = el("div", { class: "mjnote", style: "position:fixed;left:8px;right:8px;bottom:max(10px,env(safe-area-inset-bottom,0px));z-index:1500;background:#000;border:3px solid #ffd54a;border-radius:12px;padding:10px 12px;color:#ffd54a;font:14px/1.35 system-ui,sans-serif;display:flex;gap:10px;align-items:center" }, [body, el("button", { style: "height:34px;border-radius:8px;border:0;background:#ffd54a;color:#000;font-weight:700;padding:0 14px", text: "OK", on: { click: (ev) => { ev.stopPropagation(); MJ.bannerOff(); } } })]);
    if (o) bannerEl.addEventListener("click", () => { MJ.bannerOff(); F.open(); });
    document.body.appendChild(bannerEl);
  };
  /* a friend starts hosting: a pop-up with one tap to join, no code to type */

  /* ---------- the friends chip: small, always on top, in every mode. Shows friends online, flashes for a message, Do Not Disturb ---------- */
  (function () {
    const css = document.createElement("style");
    css.textContent = "#mjchip{position:fixed;z-index:1400;display:none;align-items:stretch;border-radius:15px;background:#2a1d3aee;border:1px solid #e8c66a;color:#f4ecd0;font:600 13px system-ui,sans-serif;touch-action:none;user-select:none;box-shadow:0 1px 6px #0007;height:30px}#mjchip button{all:unset;cursor:pointer;display:flex;align-items:center;gap:4px;padding:0 9px;height:100%;box-sizing:border-box}#mjchip .dn{border-left:1px solid #6b5a8a;padding:0 7px}#mjchip .gd{width:9px;height:9px;border-radius:50%;background:#46d36b;box-shadow:0 0 6px #46d36b}#mjchip.off .gd{background:#7a7a7a;box-shadow:none}#mjchip.dnd{opacity:.8}#mjchip .ev{color:#e8c66a;animation:mjfl 1.1s infinite}#mjchip.fl{border-color:#ffdf6b;box-shadow:0 0 10px #ffd54a}";
    document.head.appendChild(css);
    const chip = document.createElement("div"); chip.id = "mjchip";
    chip.innerHTML = '<button class="op" aria-label="Friends and chat"><span class="gd"></span><span class="n"></span><span class="ev"></span></button><button class="dn" aria-label="Do not disturb" title="Do Not Disturb"></button>';
    document.body.appendChild(chip);
    const op = chip.querySelector(".op"), dn = chip.querySelector(".dn");
    let pos = null; try { pos = JSON.parse(ls.get("mjchippos", "null")); } catch (e) {}
    const place = () => {
      const w = chip.offsetWidth || 90, h = 30;
      let x = pos ? pos.x : Math.round(window.innerWidth * 0.5 - w / 2), y = pos ? pos.y : 2;
      x = Math.max(0, Math.min(window.innerWidth - w, x)); y = Math.max(0, Math.min(window.innerHeight - h, y));
      chip.style.left = x + "px"; chip.style.top = y + "px";
    };
    const upd = () => {
      let inGame = false; try { const g = document.getElementById("game").contentWindow; inGame = !!((g.S && g.S.phase && g.S.phase !== "idle") || (g.S0 && g.S0.phase && g.S0.phase !== "idle")); } catch (e) {}
      const show = R.enabled() && F.name && F.list().length && !MJ.specView && !panelEl && !inGame;     // in a game the chat boxes carry the friends icon
      chip.style.display = show ? "flex" : "none"; if (!show) return;
      const on = (F.status.friends || []).filter((x) => x.online).length, u = F.unreadTotal();
      chip.classList.toggle("off", !on || F.dnd); chip.classList.toggle("dnd", F.dnd); chip.classList.toggle("fl", !!u && !F.dnd);
      chip.querySelector(".n").textContent = "\uD83D\uDCAC " + on;
      chip.querySelector(".ev").textContent = u ? (F.dnd ? "\u2709" : "\u2709 " + u) : "";
      dn.textContent = F.dnd ? "\uD83D\uDD15" : "\uD83D\uDD14"; dn.title = F.dnd ? "Do Not Disturb is on (friends see you offline). Tap to turn off" : "Tap for Do Not Disturb";
      place();
    };
    let drag = null, moved = false;
    chip.addEventListener("pointerdown", (e) => { drag = { x: e.clientX, y: e.clientY, l: chip.offsetLeft, t: chip.offsetTop }; moved = false; });
    window.addEventListener("pointermove", (e) => { if (!drag) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (!moved && Math.abs(dx) + Math.abs(dy) < 8) return; moved = true; pos = { x: drag.l + dx, y: drag.t + dy }; place(); });
    window.addEventListener("pointerup", () => { if (drag && moved) { ls.set("mjchippos", JSON.stringify(pos)); } drag = null; setTimeout(() => { moved = false; }, 50); });
    op.addEventListener("click", () => { if (!moved) { F.open(); upd(); } });
    dn.addEventListener("click", () => { if (!moved) { F.setDnd(!F.dnd); upd(); MJ.say && MJ.say(F.dnd ? "Do Not Disturb on: friends see you as offline and nothing will flash." : "Do Not Disturb off."); } });
    window.addEventListener("resize", place);
    setInterval(upd, 1500); setTimeout(upd, 800);
    MJ.chipUpd = upd;
  })();

  /* ---------- the friends view that goes INSIDE a game's chat box: online friends list, tap a name to chat. MJ.fview(boxElement) ---------- */
  MJ.friendsOnline = () => (F.status.friends || []).filter((x) => x.online).length;
  MJ.friendsArrived = () => !!F.arrT && Date.now() - F.arrT < 9000;
  MJ.fview = (box) => {
    if (box._fv) { box._fv(false); return; }      // already showing: never rebuild (rebuilding the typing box made the phone keyboard open and close in a loop)
    const doc = box.ownerDocument;
    if (!doc.getElementById("mjfvcss")) { const st = doc.createElement("style"); st.id = "mjfvcss"; st.textContent = ".fvw{display:flex;flex-direction:column;gap:4px;height:100%;min-height:0;box-sizing:border-box;padding:4px 8px;color:#f4ecd0;font:13px/1.3 system-ui,sans-serif}.fvw .hr{display:flex;align-items:center;gap:6px;flex:none}.fvw .hr b{flex:1;color:#e8c66a}.fvw button{border-radius:9px;border:1px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;padding:0 10px;height:26px;font:600 12px system-ui}.fvw button.pri{background:#e8c66a;color:#241a05;border-color:#e8c66a}.fvw .ls{flex:1;min-height:0;overflow-y:auto;display:flex;flex-direction:column;gap:3px}.fvw .fr{display:flex;align-items:center;gap:8px;height:30px;flex:none;padding:0 8px;text-align:left;width:100%;box-sizing:border-box;opacity:.7}.fvw .fr.on{opacity:1}.fvw .dt{width:10px;height:10px;border-radius:50%;background:#6b6b6b;flex:none}.fvw .on .dt{background:#46d36b;box-shadow:0 0 6px #46d36b}.fvw .fr span{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.fvw .ub{background:#e8c66a;color:#241a05;border-radius:9px;padding:0 6px;font-size:12px;animation:mjfl 1.2s infinite}.fvw .bu{max-width:85%;padding:3px 8px;border-radius:11px;word-break:break-word}.fvw .bu.me{align-self:flex-end;background:#e8c66a;color:#241a05}.fvw .bu.th{align-self:flex-start;background:#3a2a52}.fvw .fin{display:flex;gap:6px;flex:none}.fvw .fin input{flex:1;min-width:0;height:30px;border-radius:9px;border:1px solid #6b5a8a;background:#160f20;color:#f4ecd0;padding:0 8px;font-size:16px}.fvw small{color:#c9bfa0}@keyframes mjfl{50%{opacity:.45}}"; doc.head.appendChild(st); }
    let sel = "", sig = "", last = 0, emOpen = false;
    const e = (tag, cls, text) => { const x = doc.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
    const vis = () => box.isConnected && box.offsetParent !== null;
    const draw = (force) => {
      if (!vis()) { if (F.viewing === sel && sel) { F.viewing = ""; } F.fvOn = false; return; }
      if (sel) { F.viewing = sel; F.fvOn = true; F.markRead(sel); } else { F.fvOn = false; }
      if (Date.now() - last > 8000) { last = Date.now(); F.beat(); }
      const th = sel ? F.thread(sel) : [];
      const ns = JSON.stringify([F.status.friends, F.list(), F.unreadMap(), sel, th.length, F.dnd, F.name, emOpen]);
      if (ns === sig && !force) return; sig = ns;
      const keep = box.querySelector("input"), kv = keep ? keep.value : "", kf = keep && doc.activeElement === keep;
      box.textContent = "";
      const w = e("div", "fvw"); box.appendChild(w);
      if (!R.enabled() || !F.name) { w.appendChild(e("small", "", !R.enabled() ? "Friends are switched off (no room server)." : "Type your name in the Friends screen to turn friends on.")); const b = e("button", "pri", "Friends screen"); b.onclick = () => F.open(); w.appendChild(b); return; }
      const st = F.status.friends || [];
      if (!sel) {
        const on = st.filter((x) => x.online).length, hr = e("div", "hr"); hr.appendChild(e("b", "", "Friends online: " + on));
        const dn = e("button", F.dnd ? "pri" : "", F.dnd ? "\uD83D\uDD15 Do Not Disturb ON" : "\uD83D\uDD14 Do Not Disturb"); dn.onclick = () => { F.setDnd(!F.dnd); draw(true); }; hr.appendChild(dn);
        const fs = e("button", "", "Friends screen"); fs.onclick = () => F.open(); hr.appendChild(fs); w.appendChild(hr);
        const ls = e("div", "ls"); w.appendChild(ls);
        const all = F.list().map((m) => ({ m: m, s: st.find((x) => x.id === m.id) })).sort((a, b) => ((b.s && b.s.online ? 1 : 0) - (a.s && a.s.online ? 1 : 0)) || String(a.m.name).localeCompare(b.m.name));
        if (!all.length) ls.appendChild(e("small", "", "No friends yet. Tap another player's name in the table chat to send a friend request, or use the Friends screen to send your friend link."));
        const un = F.unreadMap();
        all.forEach((x) => { const o = !!(x.s && x.s.online); const r = e("button", "fr" + (o ? " on" : "")); r.appendChild(e("i", "dt")); r.appendChild(e("span", "", x.m.name || "Friend")); if (un[x.m.id]) r.appendChild(e("i", "ub", "\u2709 " + un[x.m.id])); r.onclick = () => { sel = x.m.id; draw(true); }; ls.appendChild(r); });
      } else {
        const fm = F.list().find((x) => x.id === sel) || { name: "Friend" }, s1 = st.find((x) => x.id === sel), hr = e("div", "hr");
        const bk = e("button", "", "\u2039 Friends"); bk.onclick = () => { sel = ""; F.viewing = ""; draw(true); }; hr.appendChild(bk);
        hr.appendChild(e("b", "", fm.name + (s1 && s1.online ? " (online)" : " (offline: they get it when they next open the game)"))); w.appendChild(hr);
        const ls = e("div", "ls"); w.appendChild(ls);
        if (emOpen) { ls.style.overflow = "hidden"; MJ.emojiTray(ls, { quick: (t) => { F.send(sel, t); emOpen = false; draw(true); }, face: (c) => { const i2 = box.querySelector("input"); if (i2) i2.value += c; } }); }
        else th.slice(-30).forEach((m) => { const sp = MJ.emojiSplit(m.x); const d = e("div", "bu " + (m.me ? "me" : "th")); if (sp) { const be = e("div", "", sp.e); be.style.cssText = "font-size:54px;line-height:1.1"; d.appendChild(be); if (sp.r) d.appendChild(e("div", "", sp.r)); } else d.textContent = m.x; ls.appendChild(d); });
        ls.scrollTop = ls.scrollHeight; setTimeout(() => { ls.scrollTop = ls.scrollHeight; }, 30);
        const row = e("div", "fin"), inp = doc.createElement("input"); inp.placeholder = "Message " + fm.name; inp.maxLength = 200; inp.setAttribute("enterkeyhint", "send");
        const go = e("button", "pri", "Send"); const send = () => { const t = inp.value.trim(); if (t) { F.send(sel, t); inp.value = ""; draw(true); } };
        go.onclick = send; inp.onkeydown = (ev) => { if (ev.key === "Enter") send(); };
        const em = e("button", emOpen ? "pri" : "", "\uD83D\uDE0A"); em.setAttribute("aria-label", "Emoji"); em.style.fontSize = "18px"; em.onclick = () => { emOpen = !emOpen; draw(true); };
        inp.onfocus = () => { if (emOpen) { emOpen = false; draw(true); } };
        row.appendChild(inp); row.appendChild(em); row.appendChild(go); w.appendChild(row);
        inp.value = kv; if (kf) inp.focus();
      }
    };
    box._fv = draw; draw(true); setInterval(() => draw(false), 1200);
  };

  /* ---------- the emoji tray (Game / Cheeky / Faces). MJ.emojiTray(box, {quick(text), face(char)}) fills box ---------- */
  const EM_GAME = [["🏆","You won!"],["🎉","I won!"],["🀄","Mah Jong!"],["😂","Haha"],["😈","You lose!"],["👎","You suck"],["🤝","Good game"],["😮","Nice one!"],["🙈","Oops"],["🤔","Thinking…"],["⏳","Hurry up!"],["🔥","On fire!"],["😤","So close!"],["🍀","Lucky!"],["😭","Not fair!"],["👏","Well played"],["🙏","Please!"],["🔁","Rematch?"],["😴","Zzz…"],["👋","Hello"],["👋","Bye"]];
  const EM_CHEEKY = [["😏","Is that so?"],["🃏","Poker face"],["🤫","Nothing to see here"],["😇","Who, me?"],["🙄","Sure you did"],["👀","I see you looking"],["🤥","Totally bluffing"],["😈","Mwahaha"],["🫢","Oops, my bad (not sorry)"],["🥱","Take your time…"],["🤡","Nice try"],["🦈","Easy pickings"],["🧐","Hmm, suspicious"],["🍿","Watching this unfold"],["😬","Awkward…"],["🤭","Teehee"],["😜","Gotcha!"],["💅","Too easy"]];
  const EM_CHSYM = "😜 😝 🤪 😛 😈 👿 🤭 🫢 🤫 🙊 🙈 🙉 😏 🙄 😒 🧐 🤨 😌 😎 🤓 🫠 😑 😶 🃏 🫥 😐 😶‍🌫️ 🤥 🕵️ 👁️ 👀 🤡 🦈 🐍 🐢 🐌 💤 🥱 🍿".split(" ");
  const EM_FACES = "😀 😃 😄 😁 😆 😂 🤣 😊 🙂 😉 😍 🥰 😘 😎 🤩 😜 😝 😋 🤪 😏 😇 🥳 🤔 🤨 😐 🙄 😬 😅 🫣 🙁 😞 😢 😭 🥺 😔 😟 😠 😡 🤬 😤 😒 🙃 😮 😲 😱 😳 😴 🥱 👍 👎 👏 🙌 🙏 🤝 💪 🤞 👌 ✌️ 👋 ❤️ 💔 🔥 🎉 🏆 🀄 🍀 ☕ 🥂 💤 💯 ✨".split(" ");
  MJ.emojiTray = (box, cb) => {
    const doc = box.ownerDocument;
    if (!doc.getElementById("mjemcss2")) { const st = doc.createElement("style"); st.id = "mjemcss2"; st.textContent = ".emt{display:flex;align-items:center;gap:4px;height:100%;min-height:44px;box-sizing:border-box;padding:0 6px;color:#f4ecd0;font-family:system-ui,sans-serif}.emt .ar{flex:none;width:36px;height:40px;border-radius:10px;border:1px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;font-size:20px;padding:0;touch-action:manipulation}.emt .sc{flex:1;min-width:0;display:flex;gap:6px;align-items:center;overflow-x:auto;overflow-y:hidden;height:100%;scrollbar-width:none;touch-action:pan-x;-webkit-overflow-scrolling:touch}.emt .sc::-webkit-scrollbar{display:none}.emt .sc>*{flex:none}.emt .q{display:flex;align-items:center;gap:6px;height:40px;padding:0 12px;border-radius:10px;border:1px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;font:13px system-ui;white-space:nowrap}.emt .q b{font-size:27px;font-weight:400;line-height:1}.emt .f{width:40px;height:40px;border-radius:10px;border:1px solid #5a4a78;background:#2e2142;font-size:23px;line-height:1;padding:0;color:#f4ecd0}.emt .lb{font:700 11px system-ui;letter-spacing:.05em;text-transform:uppercase;color:#e8c66a;padding:0 4px;border-left:2px solid #e8c66a}"; doc.head.appendChild(st); }
    const e = (t, c, x) => { const n = doc.createElement(t); if (c) n.className = c; if (x != null) n.textContent = x; return n; };
    box.textContent = "";
    const w = e("div", "emt"), L = e("button", "ar", "‹"), R = e("button", "ar", "›"), sc = e("div", "sc");
    w.appendChild(L); w.appendChild(sc); w.appendChild(R); box.appendChild(w);
    const quick = (l) => l.forEach((x) => { const b = e("button", "q"); b.appendChild(e("b", "", x[0])); b.appendChild(e("span", "", x[1])); b.onclick = () => cb.quick(x[0] + " " + x[1]); sc.appendChild(b); });
    const faces = (l) => l.forEach((c) => { const b = e("button", "f", c); b.onclick = () => cb.face(c); sc.appendChild(b); });
    sc.appendChild(e("span", "lb", "Game")); quick(EM_GAME);
    sc.appendChild(e("span", "lb", "Cheeky")); quick(EM_CHEEKY); faces(EM_CHSYM);
    sc.appendChild(e("span", "lb", "Faces")); faces(EM_FACES);
    // gentle auto-scroll: starts when the tray opens, stops for good the moment it is touched
    let auto = true, acc = 0, tm = null;
    const stop = () => { auto = false; };
    ["pointerdown", "touchstart", "wheel", "mousedown", "keydown"].forEach((ev) => { sc.addEventListener(ev, stop, { passive: true }); L.addEventListener(ev, stop, { passive: true }); R.addEventListener(ev, stop, { passive: true }); });
    const tick = () => {
      if (!sc.isConnected) return;
      if (auto && sc.offsetParent !== null) { acc += 0.7; if (acc >= 1) { const d = Math.floor(acc); acc -= d; const before = sc.scrollLeft; sc.scrollLeft = before + d; if (sc.scrollLeft === before) { sc.scrollLeft = 0; } } }
      setTimeout(tick, 33);
    };
    setTimeout(tick, 1200);
    const hold = (btn, dir) => {
      let iv = null, t0 = 0, held = false;
      const start = (ev) => { ev.preventDefault(); t0 = Date.now(); held = false; iv = setTimeout(() => { held = true; iv = setInterval(() => { sc.scrollLeft += dir * 22; }, 30); }, 350); };
      const end = () => { if (iv) { clearTimeout(iv); clearInterval(iv); iv = null; if (!held && t0) { sc.scrollBy({ left: dir * Math.max(120, sc.clientWidth * 0.8), behavior: "smooth" }); } t0 = 0; } };
      btn.addEventListener("pointerdown", start); btn.addEventListener("pointerup", end); btn.addEventListener("pointerleave", () => { if (iv && held) { end(); } }); btn.addEventListener("pointercancel", end);
      btn.addEventListener("contextmenu", (ev) => ev.preventDefault());
    };
    hold(L, -1); hold(R, 1);
  };
  const seenRooms = new Set();
  let inviteEl = null, inviteRoom = "";
  const dropInvite = () => { if (inviteEl && inviteEl === bannerEl) MJ.bannerOff(); inviteEl = null; inviteRoom = ""; };
  F.checkInvites = () => {
    if (R.host || Date.now() - (R.joinT || 0) < 120000) { dropInvite(); return; }     // hosting, or already on my way into a table
    let g = null; try { g = document.getElementById("game").contentWindow; } catch (e) {}
    if (g && g.S && g.S.online) { dropInvite(); return; }                     // already at a table: the invitation is out of date
    if (inviteEl && !(F.status.friends || []).some((s) => s.online && s.room === inviteRoom && s.free)) dropInvite();   // that table has gone or is full
    for (const s of F.status.friends || []) {
      if (!s.online || !s.room || !s.free || seenRooms.has(s.room)) continue;
      seenRooms.add(s.room);
      MJ.bannerOff();
      const join = el("button", { style: "background:#46d36b;border:0;border-radius:9px;padding:8px 14px;font-weight:700;color:#052", text: "Join", on: { click: () => {
        MJ.bannerOff(); R.joinT = Date.now(); R.autoRoom = s.room; R.autoGo = true;
        try { g.py_net("open"); g.py_net("join"); } catch (e) { MJ.say("Log in, choose Multiplayer, then Join a game: the code " + s.room + " is filled in."); }
      } } });
      const no = el("button", { style: "background:#3a2a52;border:0;border-radius:9px;padding:8px 12px;color:#f4ecd0", text: "Not now", on: { click: () => MJ.bannerOff() } });
      bannerEl = el("div", { style: "position:fixed;left:8px;right:8px;bottom:max(10px,env(safe-area-inset-bottom,0px));z-index:1500;background:#000;border:3px solid #ffd54a;border-radius:12px;padding:10px 12px;color:#ffd54a;font:14px/1.35 system-ui,sans-serif;display:flex;gap:10px;align-items:center;max-width:520px;margin:0 auto" }, [el("span", { style: "flex:1", text: (s.name || "A friend") + " is hosting a table. Join?" }), join, no]);
      document.body.appendChild(bannerEl);
      inviteEl = bannerEl; inviteRoom = s.room; const mine = bannerEl; setTimeout(() => { if (inviteEl === mine) dropInvite(); }, 60000);
      try { navigator.vibrate && navigator.vibrate(60); } catch (e) {}
      break;
    }
  };
  setInterval(() => { if (!inviteEl) return; let g = null; try { g = document.getElementById("game").contentWindow; } catch (e) {} if (R.host || (g && g.S && g.S.online)) dropInvite(); }, 800);
  if (MJ.roomJoin) setTimeout(() => MJ.say("Room " + MJ.roomJoin + " is waiting for you. Log in, choose Multiplayer, then Join a game: the code is filled in for you."), 1200);

  // a friend link was opened:  #friend=ID~Name
  try {
    const m = /[#&]friend=([0-9a-f]{16,})~([^&]*)/.exec(location.hash);
    if (m) {
      history.replaceState(null, "", location.pathname + location.search);
      const fid = m[1], fname = decodeURIComponent(m[2]).slice(0, 24);
      setTimeout(() => {
        if (fid === F.id) return;
        if (window.confirm("Add " + fname + " as a friend in Mah Jong?")) {
          if (!F.name) { const n = window.prompt("Type your own name so " + fname + " can see who you are:", ""); if (n) F.setName(n); }
          F.add(fid, fname); panel();
        }
      }, 1500);
    }
  } catch (e) {}
})();
