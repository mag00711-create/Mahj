/* Spectators: the host's page broadcasts a PUBLIC picture of the table (no hidden tiles) through the room server;
   anyone can watch it from the lobby ("View"). Nothing a spectator does can reach the game. */
(function () {
  "use strict";
  const MJ = (window.MJ = window.MJ || {});
  const wsBase = () => (window.MJ_ROOMS || "").replace(/\/+$/, "").replace(/^http/i, "ws");
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  /* ---------------- the host side ---------------- */
  const C = { ws: null, sid: "", last: "", sentAt: 0, pend: null, timer: null, ping: null };
  function castOpen(sid) {
    if (C.ws && C.sid === sid && C.ws.readyState <= 1) return;
    try { if (C.ws) { C.ws.onclose = null; C.ws.close(); } } catch (e) {}
    C.sid = sid; C.last = "";
    let w; try { w = new WebSocket(wsBase() + "/ws?ch=" + sid + "&role=cast"); } catch (e) { return; }
    C.ws = w;
    w.onopen = () => { if (C.pend) flush(); };
    w.onclose = () => { if (C.ws === w) { C.ws = null; setTimeout(() => { if (C.sid === sid) castOpen(sid); }, 2000); } };
    w.onerror = () => {};
    clearInterval(C.ping);
    C.ping = setInterval(() => { try { if (C.ws && C.ws.readyState === 1) C.ws.send('{"k":"p"}'); } catch (e) {} }, 5000);
  }
  function flush() {
    C.timer = null;
    if (!C.pend || !C.ws || C.ws.readyState !== 1) return;
    const s = JSON.stringify({ k: "st", v: C.pend });
    if (s === C.last) return;
    C.last = s; C.sentAt = Date.now();
    try { C.ws.send(s); } catch (e) {}
  }
  function cast(state) {
    if (!wsBase()) return;
    const h = MJ.rooms && MJ.rooms.host;
    if (!h || !h.sid) return;
    castOpen(h.sid);
    C.pend = state;
    if (!C.timer) C.timer = setTimeout(flush, Math.max(50, 450 - (Date.now() - C.sentAt)));
  }
  function castStop() { try { if (C.ws) { C.ws.onclose = null; C.ws.close(); } } catch (e) {} C.ws = null; C.sid = ""; clearInterval(C.ping); }

  /* ---------------- the viewer side ---------------- */
  const tile = (c, h) => '<img class="sp-t" style="height:' + (h || 34) + 'px" src="tiles/' + esc(c) + '.png" alt="' + esc(c) + '" onerror="this.outerHTML=\'<b class=sp-x>\'+this.alt+\'</b>\'">';
  const back = (h) => '<span class="sp-b" style="height:' + (h || 34) + 'px;width:' + Math.round((h || 34) * 0.76) + 'px"></span>';
  function render(v, box) {
    if (!v || v.kind === "wait") { box.innerHTML = '<div class="sp-msg">Waiting for the game to start...</div>'; return; }
    let o = '<div class="sp-top"><b>' + esc(v.title || "Mah Jong") + '</b> &middot; wall ' + esc(v.wall) + (v.msg ? ' &middot; ' + esc(v.msg) : "") + '</div>';
    (v.players || []).forEach((p, i) => {
      const turn = v.turn === i && !v.over;
      o += '<div class="sp-p' + (turn ? " on" : "") + '"><div class="sp-h"><b>' + esc(p.name) + "</b>" + (p.wind ? " (" + esc(p.wind) + ")" : "") + (turn ? ' <span class="sp-tn">thinking...</span>' : "") + "</div>";
      (p.hands || []).forEach((h) => {
        o += '<div class="sp-r"><span class="sp-l">' + esc(h.label || "") + " " + (h.done ? "finished: " + esc(h.done) : esc(h.count) + " tiles") + "</span>";
        if (!h.done) { let bk = ""; for (let k = 0; k < Math.min(h.count || 0, 14); k++) bk += back(22); o += '<div class="sp-w">' + bk + "</div>"; }
        if (h.sets && h.sets.length) o += '<div class="sp-w">' + h.sets.map((z) => '<span class="sp-s">' + z.t.slice(0, z.k === "kong" ? 4 : 3).map((c, j) => (z.c && (j === 0 || j === 3) ? back(26) : tile(c, 26))).join("") + "</span>").join("") + "</div>";
        o += "</div>";
      });
      o += '<div class="sp-l">Discards</div><div class="sp-w">' + ((p.disc || []).map((d) => tile(d, 26)).join("") || '<span class="sp-l">none yet</span>') + "</div></div>";
    });
    box.innerHTML = o;
  }
  function V_esc(e) { if (e.key === "Escape" && MJ.specView) close(); }
  function view(room, rid, label) {
    if (!wsBase()) return;
    close();
    const ov = document.createElement("div"); ov.id = "specov";
    ov.innerHTML = '<style>#specov{position:fixed;top:0;left:0;right:0;height:100vh;height:100dvh;z-index:2147483000;background:#10241a;color:#e8f2ea;font:14px system-ui,sans-serif;display:flex;flex-direction:column}#specov .sp-bar{position:sticky;top:0;flex:none;padding-top:max(8px,env(safe-area-inset-top))!important;display:flex;gap:8px;align-items:center;padding:8px 12px;background:#173826;border-bottom:1px solid #2f5a42}#specov .sp-bar b{flex:1}#specov #sp-x,#specov #sp-x2{background:#b3261e!important;border-color:#ff8a80!important;font-weight:700;padding:9px 16px!important}#specov #sp-x2{position:fixed;right:14px;bottom:max(14px,env(safe-area-inset-bottom));box-shadow:0 2px 8px #0008}#specov button{border-radius:14px;border:1px solid #4d7a62;background:#2a4637;color:#fff;padding:6px 14px;font-size:14px}#specov .sp-body{flex:1;overflow:auto;padding:8px 12px;max-width:900px;width:100%;margin:0 auto;box-sizing:border-box}#specov .sp-msg{padding:30px;text-align:center;color:#bcd}#specov .sp-top{padding:6px 2px;color:#e8c66a}#specov .sp-p{border:1px solid #3d6a53;border-radius:10px;background:#1a3326;padding:6px 8px;margin:6px 0}#specov .sp-p.on{border-color:#e8c66a}#specov .sp-h{font-size:15px;margin-bottom:3px}#specov .sp-tn{color:#e8c66a;font-size:12px}#specov .sp-l{font-size:12px;color:#aac}#specov .sp-w{display:flex;flex-wrap:wrap;gap:1px;margin:2px 0;align-items:flex-end}#specov .sp-s{display:inline-flex;margin-right:6px;padding:1px;border:1px solid #e8c66a55;border-radius:4px}#specov .sp-b{display:inline-block;background:#2f8f5a;border:1px solid #1d6a40;border-radius:3px}#specov .sp-x{display:inline-block;background:#f2ead6;color:#222;border-radius:3px;padding:2px;font-size:11px}</style><div class="sp-bar"><b>Watching ' + esc(label || "a table") + '</b><span id="sp-st" style="font-size:12px;color:#aac">connecting...</span><button id="sp-x">\u2715 Stop watching</button></div><div class="sp-body" id="sp-b"></div><button id="sp-x2">\u2715 Stop watching</button>';
    document.body.appendChild(ov);
    const box = ov.querySelector("#sp-b"), st = ov.querySelector("#sp-st");
    ov.querySelector("#sp-x").onclick = close; ov.querySelector("#sp-x2").onclick = close; ov.tabIndex = -1; ov.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); }); document.addEventListener("keydown", V_esc);
    render(null, box);
    const V = (MJ.specView = { ov: ov, dead: false, ws: null, sid: "" });
    (async () => {
      let j; try { const r = await fetch(window.MJ_ROOMS.replace(/\/+$/, "") + "/spectate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ room: room, rid: rid || undefined }) }); j = await r.json(); } catch (e) { j = {}; }
      if (!j.sid) { st.textContent = j.error === "badcode" || j.error === "noroom" ? "That table is gone or the code is wrong." : "Could not connect."; return; }
      V.sid = j.sid;
      const open = () => {
        if (V.dead) return;
        let w; try { w = new WebSocket(wsBase() + "/ws?ch=" + V.sid + "&role=view"); } catch (e) { setTimeout(open, 2000); return; }
        V.ws = w; st.textContent = "connected";
        w.onmessage = (e) => { let m; try { m = JSON.parse(e.data); } catch (x) { return; } if (m.k === "st") render(m.v, box); else if (m.k === "wait") render(null, box); };
        w.onclose = () => { if (!V.dead) { st.textContent = "reconnecting..."; setTimeout(open, 1500); } };
        w.onerror = () => {};
        V.ping = setInterval(() => { try { if (w.readyState === 1) w.send('{"k":"p"}'); } catch (x) {} }, 5000);
      };
      open();
    })();
  }
  function close() {
    const V = MJ.specView; if (!V) return;
    V.dead = true; clearInterval(V.ping);
    try { if (V.ws) { V.ws.onclose = null; V.ws.close(); } } catch (e) {}
    try { V.ov.remove(); } catch (e) {}
    MJ.specView = null;
  }
  MJ.spec = { cast: cast, castStop: castStop, view: view, close: close, render: render };
})();
