/* Connections between players' browsers (WebRTC data channels).
   The game's Python asks for these through the same message channel as everything else:
     {t:"rtc", op:"offer"|"answer"|"accept"|"send"|"close", id, ...}
   and this file reports back {t:"rtc", id, ev:"local"|"up"|"msg"|"rtt"|"down", ...}.
   An invite/reply code carries only what the other browser needs (a password, a fingerprint, some addresses), so
   the long text of a WebRTC description is rebuilt here from those few fields. */
(function () {
  const q = new URLSearchParams(location.search);
  const ICE = q.get("stun") === "none" ? [] : [{ urls: ["stun:stun.l.google.com:19302", "stun:stun1.l.google.com:19302", "stun:stun.cloudflare.com:3478"] }];
  const peers = {};

  function ev(id, e, extra) { MJ.send(Object.assign({ t: "rtc", id: id, ev: e }, extra || {})); }

  // ---- description <-> the few fields that go in a code
  function parse(sdp) {
    const o = { c: [] }, seen = {};
    for (const raw of sdp.split(/\r?\n/)) {
      const l = raw.trim();
      let m;
      if ((m = /^a=ice-ufrag:(\S+)/.exec(l))) o.u = m[1];
      else if ((m = /^a=ice-pwd:(\S+)/.exec(l))) o.p = m[1];
      else if ((m = /^a=fingerprint:sha-256 (\S+)/i.exec(l))) o.f = m[1].replace(/:/g, "").toLowerCase();
      else if ((m = /^a=setup:(\w+)/.exec(l))) o.s = m[1];
      else if ((m = /^a=mid:(\S+)/.exec(l))) o.m = m[1];
      else if ((m = /^a=candidate:\S+ \d+ udp \d+ (\S+) (\d+) typ (host|srflx)/i.exec(l))) {
        const ip = m[1], port = +m[2], typ = m[3].toLowerCase();
        if (/\.local$/i.test(ip) || /^fe80/i.test(ip) || /^169\.254\./.test(ip)) continue;   // unusable from another computer
        const key = ip + ":" + port;
        if (seen[key]) continue;
        seen[key] = 1;
        o.c.push([ip, port, typ]);
      }
    }
    // best first: outside address, then a global IPv6 address, then home-network addresses
    const rank = (c) => (c[2] === "srflx" ? 0 : c[0].indexOf(":") >= 0 ? 1 : 2);
    o.c.sort((a, b) => rank(a) - rank(b));
    o.c = o.c.slice(0, 6);
    o.m = o.m || "0";
    return o;
  }

  function build(o, type) {
    const setup = type === "offer" ? "actpass" : (o.s === "passive" ? "passive" : "active");
    const fp = o.f.toUpperCase().match(/.{2}/g).join(":");
    const L = ["v=0", "o=- " + Date.now() + " 2 IN IP4 127.0.0.1", "s=-", "t=0 0", "a=group:BUNDLE " + o.m, "a=msid-semantic: WMS",
      "m=application 9 UDP/DTLS/SCTP webrtc-datachannel", "c=IN IP4 0.0.0.0"];
    o.c.forEach((c, i) => {
      const v6 = c[0].indexOf(":") >= 0, srflx = c[2] === "srflx";
      L.push("a=candidate:" + (i + 1) + " 1 udp " + ((srflx ? 1694498815 : 2130706431) - i * 100) + " " + c[0] + " " + c[1] + " typ " + c[2] +
        (srflx ? " raddr " + (v6 ? "::" : "0.0.0.0") + " rport 0" : ""));
    });
    L.push("a=end-of-candidates", "a=ice-ufrag:" + o.u, "a=ice-pwd:" + o.p, "a=ice-options:trickle", "a=fingerprint:sha-256 " + fp,
      "a=setup:" + setup, "a=mid:" + o.m, "a=sctp-port:5000", "a=max-message-size:262144");
    return L.join("\r\n") + "\r\n";
  }

  function gathered(pc, ms) {
    return new Promise((res) => {
      if (pc.iceGatheringState === "complete") return res();
      let done = false;
      const fin = () => { if (done) return; done = true; res(); };
      pc.addEventListener("icegatheringstatechange", () => { if (pc.iceGatheringState === "complete") fin(); });
      setTimeout(fin, ms);
    });
  }


  /* ---------- the relay: a WebSocket through our own room server (no WebRTC, so Brave/Safari/NAT cannot block it) ----------
     Both browsers connect to  <room server>/ws?ch=<channel>&role=host|guest . The channel id travels inside the invite code.
     Messages are numbered and acknowledged here, so a short drop of the connection loses nothing: the sides reconnect and
     the unacknowledged messages are sent again. */
  const wsBase = () => (window.MJ_ROOMS || "").replace(/\/+$/, "").replace(/^http/i, "ws");
  const relayOn = () => !!wsBase() && q.get("rtc") !== "1";
  const rnd = (n) => Array.from(crypto.getRandomValues(new Uint8Array(n))).map((b) => b.toString(16).padStart(2, "0")).join("");

  function rsend(P, o) { try { if (P.ws && P.ws.readyState === 1) { P.ws.send(JSON.stringify(o)); return true; } } catch (e) {} return false; }
  function prune(P, got) { while (P.outq.length && P.outq[0].n <= got) P.outq.shift(); }
  function hello(P, r) { rsend(P, { k: "h", got: P.lastIn, r: r ? 1 : 0 }); }

  function relayOpen(P) {
    if (P.dead) return;
    let w;
    try { w = new WebSocket(wsBase() + "/ws?ch=" + P.ch + "&role=" + P.role); } catch (e) { P.retry = setTimeout(() => relayOpen(P), 1500); return; }
    P.ws = w;
    w.onopen = () => { P.wsUpAt = Date.now(); };
    w.onmessage = (e) => {
      let m; try { m = JSON.parse(e.data); } catch (x) { return; }
      if (P.dead || P.ws !== w) return;
      const k = m.k;
      if (k === "ready") { if (m.peer) hello(P); else P.peerHere = false; return; }
      if (k === "peer") { hello(P); return; }
      if (k === "gone") { P.peerHere = false; return; }
      P.last = Date.now(); P.peerHere = true;
      if (k === "h") {                                              // the other side says how much it already has
        prune(P, m.got || 0);
        if (!P.opened) { P.opened = true; ev(P.id, "up"); }
        if (!m.r) hello(P, true);                                    // answer once, so both sides know what the other has
        P.outq.forEach((x) => rsend(P, { k: "d", n: x.n, s: x.s }));
      } else if (k === "d") {
        if (m.n === P.lastIn + 1) { P.lastIn = m.n; ev(P.id, "msg", { s: m.s }); }
      } else if (k === "p") { prune(P, m.got || 0); rsend(P, { k: "q", t: m.t, got: P.lastIn }); }
      else if (k === "q") { prune(P, m.got || 0); if (m.t) ev(P.id, "rtt", { ms: Date.now() - m.t }); }
      else if (k === "x") { down(P, "closed"); }
    };
    w.onclose = () => { if (P.ws === w) { P.ws = null; P.peerHere = false; if (!P.dead && !P.quiet) P.retry = setTimeout(() => relayOpen(P), 800); } };
    w.onerror = () => {};
  }

  function relayMake(id, role, ch) {
    const P = { id: id, relay: true, role: role, ch: ch, outq: [], outN: 0, lastIn: 0, opened: false, last: Date.now(), deadline: Date.now() + (role === "host" ? 900000 : 90000), peerHere: false };
    peers[id] = P;
    P.timer = setInterval(() => {
      const now = Date.now();
      if (P.ws && P.ws.readyState === 1) rsend(P, { k: "p", t: now, got: P.lastIn });
      if (P.opened) { if (now - P.last > 40000) down(P, "no answer from the other computer"); }
      else if (now > P.deadline) down(P, "no connection was made");
    }, 2000);
    relayOpen(P);
    return P;
  }

  // ---- one peer
  function down(P, why) {
    if (P.dead) return;
    P.dead = true;
    clearInterval(P.timer);
    clearTimeout(P.retry);
    try { if (P.ws) { P.ws.onclose = null; P.ws.close(); } } catch (e) {}
    try { if (P.ch) P.ch.close(); } catch (e) {}
    try { if (P.pc) P.pc.close(); } catch (e) {}
    if (!P.quiet) ev(P.id, "down", { why: why });
  }

  function wire(P, ch) {
    P.ch = ch;
    ch.onopen = () => { P.opened = true; P.last = Date.now(); ev(P.id, "up"); };
    ch.onclose = () => down(P, "closed");
    ch.onmessage = (e) => {
      P.last = Date.now();
      const d = e.data;
      if (typeof d !== "string") return;
      if (d.charCodeAt(0) === 1) {                                   // private ping / pong
        if (d[1] === "P") { try { ch.send("\u0001Q" + d.slice(2)); } catch (x) {} }
        else if (d[1] === "Q") { const t = +d.slice(2); if (t) ev(P.id, "rtt", { ms: Date.now() - t }); }
        return;
      }
      ev(P.id, "msg", { s: d });
    };
  }

  function make(id) {
    const P = { id: id, pc: new RTCPeerConnection({ iceServers: ICE }), last: Date.now(), deadline: Date.now() + 900000 };
    peers[id] = P;
    P.pc.onconnectionstatechange = () => {
      const s = P.pc.connectionState;
      if (s === "failed" || s === "closed") down(P, s);
      else if (s === "disconnected") P.disc = P.disc || Date.now();
      else P.disc = 0;
    };
    P.timer = setInterval(() => {
      const now = Date.now();
      if (P.opened) {
        try { if (P.ch.readyState === "open") P.ch.send("\u0001P" + now); } catch (e) {}
        if (now - P.last > 25000) down(P, "no answer from the other computer");
        else if (P.disc && now - P.disc > 10000) down(P, "connection dropped");
      } else if (now > P.deadline) down(P, "no connection was made");
    }, 2000);
    return P;
  }

  async function local(P) {
    await gathered(P.pc, 4500);
    const d = parse(P.pc.localDescription.sdp);
    if (!d.c.length) { ev(P.id, "error", { why: "This browser could not find a network address to use (it may be blocking WebRTC)." }); down(P, "no address"); return; }
    ev(P.id, "local", { d: d });
  }

  async function onerr(P, e) { console.log("rtc", e); ev(P.id, "error", { why: String((e && e.message) || e) }); down(P, "error"); }

  async function op(m) {
    const id = m.id;
    if (m.op === "offer" && relayOn()) {
      const f = rnd(32), P = relayMake(id, "host", f.slice(0, 32));
      ev(id, "local", { d: { f: f, m: "ws", u: "w", p: "w", s: "actpass", c: [] } });
    } else if (m.op === "answer" && m.offer && m.offer.m === "ws") {
      const f = rnd(32), P = relayMake(id, "guest", String(m.offer.f || "").slice(0, 32));
      ev(id, "local", { d: { f: f, m: "ws", u: "w", p: "w", s: "active", c: [] } });
    } else if (m.op === "offer") {
      const P = make(id);
      try {
        wire(P, P.pc.createDataChannel("mj", { ordered: true }));
        await P.pc.setLocalDescription(await P.pc.createOffer());
        await local(P);
      } catch (e) { onerr(P, e); }
    } else if (m.op === "answer") {
      const P = make(id);
      try {
        P.pc.ondatachannel = (e) => wire(P, e.channel);
        await P.pc.setRemoteDescription({ type: "offer", sdp: build(m.offer, "offer") });
        await P.pc.setLocalDescription(await P.pc.createAnswer());
        await local(P);
      } catch (e) { onerr(P, e); }
    } else if (m.op === "accept") {
      const P = peers[id];
      if (!P || P.dead || P.relay) return;
      try {
        P.deadline = Date.now() + 45000;
        await P.pc.setRemoteDescription({ type: "answer", sdp: build(m.answer, "answer") });
      } catch (e) { onerr(P, e); }
    } else if (m.op === "send") {
      const P = peers[id];
      if (P && !P.dead && P.relay) { const x = { n: ++P.outN, s: m.s }; P.outq.push(x); if (P.opened && P.peerHere) rsend(P, { k: "d", n: x.n, s: x.s }); }
      else if (P && !P.dead && P.ch && P.ch.readyState === "open") { try { P.ch.send(m.s); } catch (e) { console.log(e); } }
    } else if (m.op === "close") {
      const P = peers[id];
      if (P && P.relay) { rsend(P, { k: "x" }); }
      if (P) { P.quiet = true; setTimeout(() => { down(P, "closed"); delete peers[id]; }, 250); }   // a moment, so a goodbye can leave first
    }
  }

  MJ.rtc = function (m) { if (m.op) op(m); };
})();
