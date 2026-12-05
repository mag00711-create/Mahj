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
    host: null, wantOpen: false, info: { free: 3, name: "" }, offers: {}, offersDirty: false, replies: [], lastAlive: 0, lastLobby: 0, making: null,
    async ensureRoom(name, ver) {
      if (R.host) return R.host;
      if (R.making) return R.making;
      R.making = (async () => {
        if (!(await R.wake())) { R.making = null; return null; }
        try {
          const j = await api("/host", { name: name, ver: ver });
          if (j.room) { R.host = { room: j.room, key: j.key, ver: ver }; R.offersDirty = true; }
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
    async close() { const h = R.host; R.host = null; R.offers = {}; if (h) { try { await api("/close", { room: h.room, key: h.key }); } catch (e) {} } },
    link(room) { return MJ.base + "#room=" + room; },

    /* ----- joining ----- */
    pending: null,
    async take(room, name, ver) {
      if (!(await R.wake())) return { error: "down" };
      try {
        const j = await api("/take", { room: room.toUpperCase(), name: name, ver: ver });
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
    if (Date.now() - R.lastAlive > 45000) { R.close(); return; }          // the host left the online screens: the room is closed
    try {
      if (R.offersDirty) { R.offersDirty = false; await api("/offers", { room: h.room, key: h.key, offers: R.offers }); }
      const listed = R.wantOpen && Date.now() - R.lastLobby < 12000;     // only while the table is still waiting for players
      const j = await api("/beat", { room: h.room, key: h.key, open: listed, free: R.info.free, name: R.info.name });
      if (j._status === 404) { R.host = null; return; }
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
    async beat() {
      if (!R.enabled() || !F.name || document.hidden) return;
      if (R.state !== "ready" && !(await R.wake())) return;
      try {
        const j = await api("/presence", { id: F.id, name: F.name, friends: F.list().map((x) => x.id), room: R.host ? R.host.room : "" }, 15000);
        if (j.friends) { F.status = j; if (F.onchange) F.onchange(); if (F.checkInvites) F.checkInvites(); }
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
  setInterval(() => { if (F.name && (F.list().length || panelEl)) F.beat(); }, 15000);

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
#mjpanel .nm{flex:1;min-width:0}#mjpanel small{color:#c9bfa0;display:block}`;
  function panel() {
    if (panelEl) { panelEl.remove(); panelEl = null; }
    if (!document.getElementById("mjpanelcss")) { const s = el("style", { id: "mjpanelcss" }); s.textContent = CSS; document.head.appendChild(s); }
    panelEl = el("div", { id: "mjpanel" });
    const box = el("div", { class: "box" }); panelEl.appendChild(box);
    panelEl.addEventListener("click", (e) => { if (e.target === panelEl) close(); });
    const close = () => { if (panelEl) { panelEl.remove(); panelEl = null; F.onchange = null; } };
    const draw = () => {
      if (!panelEl) return;
      box.textContent = "";
      box.appendChild(el("h2", { text: "Friends" }));
      if (!R.enabled()) { box.appendChild(el("p", { text: "The room server is not set up yet, so friends and room codes are switched off. The long invitation codes still work." })); box.appendChild(el("button", { text: "Close", on: { click: close } })); return; }
      const nm = el("input", { placeholder: "Your name (friends will see it)", value: F.name, maxlength: "24" });
      box.appendChild(el("h3", { text: "Your name" }));
      box.appendChild(el("div", { class: "row" }, [nm, el("button", { class: "pri", text: "Save", on: { click: () => { F.setName(nm.value); draw(); } } })]));
      if (!F.name) { box.appendChild(el("small", { text: "Type your name and press Save to turn friends on." })); box.appendChild(el("div", { class: "row" }, [el("button", { text: "Close", on: { click: close } })])); return; }
      // friend link
      box.appendChild(el("h3", { text: "Add a friend" }));
      box.appendChild(el("small", { text: "Send your friend link. When they open it and accept, you will see each other here." }));
      const txt = "Hi! Add me as a friend in Mah Jong so we can see when each other is online: " + F.link();
      const rowb = el("div", { class: "row" });
      if (MJ.canShare && MJ.canShare()) rowb.appendChild(el("button", { class: "sm", text: "Send…", on: { click: () => MJ.share(txt, F.link()) } }));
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
      // friends
      box.appendChild(el("h3", { text: "Your friends" }));
      const mine = F.list(), st = F.status.friends || [];
      if (!mine.length) box.appendChild(el("small", { text: "No friends yet." }));
      mine.forEach((m) => {
        const s = st.find((x) => x.id === m.id);
        const sub = !s ? "Waiting for them to add you back" : (!s.online ? "Offline" : (s.room ? "Hosting a table: room " + s.room + (s.free ? " (" + s.free + " seat" + (s.free > 1 ? "s" : "") + " free)" : " (full)") : "Online"));
        const btns = [];
        if (s && s.online && s.room && s.free) btns.push(el("button", { class: "sm pri", text: "Join", on: { click: () => { R.autoRoom = s.room; MJ.say && MJ.say("Choose Multiplayer, then Join a game: the room code " + s.room + " is filled in for you."); close(); } } }));
        btns.push(el("button", { class: "sm", text: "Remove", on: { click: () => { F.remove(m.id); draw(); } } }));
        box.appendChild(el("div", { class: "fr" }, [el("span", { class: "dot" + (s && s.online ? " on" : "") }), el("div", { class: "nm" }, [m.name || (s && s.name) || "Friend", el("small", { text: sub })]), ...btns]));
      });
      if (R.host) {
        box.appendChild(el("h3", { text: "You are hosting: room " + R.host.room }));
        const msg = "Come and play Mah Jong with me! Tap this link (room " + R.host.room + "): " + R.link(R.host.room);
        box.appendChild(el("div", { class: "row" }, [el("button", { class: "sm pri", text: "Call friends on WhatsApp", on: { click: () => window.open("https://wa.me/?text=" + encodeURIComponent(msg), "_blank") } })]));
      }
      box.appendChild(el("div", { class: "row" }, [el("button", { text: "Close", on: { click: close } })]));
    };
    F.onchange = draw;
    document.body.appendChild(panelEl); draw(); F.beat();
  }

  // a short note along the top ("Room KQTF is ready...")
  let bannerEl = null;
  MJ.bannerOff = () => { if (bannerEl) { bannerEl.remove(); bannerEl = null; } };
  MJ.say = (t) => {
    MJ.bannerOff();
    bannerEl = el("div", { style: "position:fixed;left:8px;right:8px;top:8px;z-index:1500;background:#2a1d3a;border:2px solid #e8c66a;border-radius:12px;padding:10px 12px;color:#f4ecd0;font:14px/1.35 system-ui,sans-serif;display:flex;gap:10px;align-items:center" }, [el("div", { style: "flex:1", text: t }), el("button", { style: "height:30px;border-radius:8px;border:1px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;padding:0 10px", text: "OK", on: { click: MJ.bannerOff } })]);
    document.body.appendChild(bannerEl);
  };
  /* a friend starts hosting: a pop-up with one tap to join, no code to type */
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
      bannerEl = el("div", { style: "position:fixed;left:8px;right:8px;top:8px;z-index:1500;background:#2a1d3a;border:2px solid #e8c66a;border-radius:12px;padding:10px 12px;color:#f4ecd0;font:14px/1.35 system-ui,sans-serif;display:flex;gap:10px;align-items:center;max-width:520px;margin:0 auto" }, [el("span", { style: "flex:1", text: (s.name || "A friend") + " is hosting a table. Join?" }), join, no]);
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
