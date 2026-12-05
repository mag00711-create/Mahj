/* The page around the game: shows the game's screens in a frame, passes clicks to the game, keeps saved data. */
(function () {
  const frame = document.getElementById("game");
  const veil = document.getElementById("veil");
  const vtext = document.getElementById("vtext");
  const vbar = document.getElementById("vfill");
  const pending = {};
  let nextId = 1, queue = [], loaded = false, transport = null;

  // ---- fit the game to the screen. The game wants about 1000x620; on a smaller screen (a phone held sideways)
  // the whole stage is drawn at that size and shrunk, so nothing runs off the edge.
  const DW = 1000, DH = 620;
  const stage = document.getElementById("stage"), turn = document.getElementById("turn");
  let stay = false;
  const PHONE_MAX = 600;                         // narrower than this: the game uses its own phone layout, at the true screen size
  // "Full screen top gap" (menu): a few phones hide the top of the page in full screen without telling it how much; the player sets it once
  function gapNow() {
    let g = 0; try { g = Math.max(0, Math.min(120, +localStorage.getItem("mjgap") || 0)); } catch (e) {}
    const full = !!document.fullscreenElement || matchMedia("(display-mode: fullscreen)").matches || matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
    return full ? g : 0;
  }
  function MJ_isFull() { try { return !!document.fullscreenElement || matchMedia("(display-mode: fullscreen)").matches || matchMedia("(display-mode: standalone)").matches || navigator.standalone === true; } catch (e) { return false; } }
  let probe = null;
  function safeTop() {
    try {
      if (!probe) { probe = document.createElement("div"); probe.style.cssText = "position:fixed;left:0;top:0;width:1px;height:env(safe-area-inset-top,0px);visibility:hidden;pointer-events:none"; document.body.appendChild(probe); }
      return Math.round(probe.getBoundingClientRect().height) || 0;
    } catch (e) { return 0; }
  }
  function fit() {
    const vv = window.visualViewport;
    const vw = Math.round(vv ? vv.width : window.innerWidth), vh = Math.round(vv ? vv.height : window.innerHeight);
    const phone = vw <= PHONE_MAX;
    const s = phone ? 1 : Math.min(1, vw / DW);  // a wider small screen (a phone held sideways): scale the desktop layout by width
    const top = phone && MJ_isFull() ? safeTop() + gapNow() : 0;     // only in full screen / installed app; in a normal browser tab nothing is hidden           // full screen on a phone: the status bar / camera cut-out is drawn over the page
    stage.style.top = top + "px";
    stage.style.width = Math.ceil(vw / s) + "px";
    stage.style.height = Math.ceil((vh - top) / s) + "px";
    stage.style.transform = s < 1 ? "scale(" + s + ")" : "none";
    turn.hidden = true;
    window.MJ && (MJ.scale = s);
  }
  window.addEventListener("resize", fit);
  window.addEventListener("orientationchange", () => setTimeout(fit, 250));
  if (window.visualViewport) window.visualViewport.addEventListener("resize", fit);
  // going into or out of full screen on a phone can leave the page nudged up under the status bar: put it back and re-measure
  function settle() {
    try {
      window.scrollTo(0, 0); document.documentElement.scrollTop = 0; document.body.scrollTop = 0; fit();
      const f = document.getElementById("game"), w = f && f.contentWindow;
      if (w) { w.scrollTo(0, 0); w.document.documentElement.scrollTop = 0; w.document.body.scrollTop = 0; w.dispatchEvent(new Event("resize")); }
    } catch (e) {}
  }
  document.addEventListener("fullscreenchange", () => { [60, 300, 700, 1300, 2200].forEach((t) => setTimeout(settle, t)); });
  document.getElementById("stay").onclick = () => { stay = true; fit(); };
  fit();

  function veilShow(text, pct) {
    veil.hidden = false;
    if (text != null) vtext.textContent = text;
    if (pct != null) vbar.style.width = pct + "%";
  }
  window.__mjcall = function (name, args) {
    return new Promise((res) => {
      const id = nextId++;
      pending[id] = res;
      transport.send({ t: "call", id: id, name: name, args: args });
    });
  };
  function runEval(m) {
    try { frame.contentWindow.eval("(" + m.js + ")")(m.arg); } catch (e) { console.log(e); }
  }
  function flush() { while (loaded && queue.length) runEval(queue.shift()); }
  frame.addEventListener("load", () => {
    if (!frame.srcdoc) return;
    loaded = true;
    try { frame.contentWindow.focus(); } catch (e) {}
    flush();
  });
  function saveFiles(files) {
    for (const k in files) { try { localStorage.setItem("mjfile:" + k, files[k]); } catch (e) {} }
  }
  function savedFiles() {
    const o = {};
    try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k.indexOf("mjfile:") === 0) o[k.slice(7)] = localStorage.getItem(k); } } catch (e) {}
    return o;
  }
  function onmsg(m) {
    switch (m.t) {
      case "content": queue = []; loaded = false; veil.hidden = true; frame.srcdoc = m.html; break;
      case "eval": queue.push(m); flush(); break;
      case "ret": if (pending[m.id]) { pending[m.id](m.v); delete pending[m.id]; } break;
      case "save": saveFiles(m.files); break;
      case "rtc": if (window.MJ && MJ.rtc) MJ.rtc(m); break;
      case "reload": location.reload(); break;
      case "status": veilShow(m.text, m.pct); break;
      case "exit": veilShow("The game has closed. Reload this page to play again.", 100); document.getElementById("again").hidden = false; break;
      case "fatal": veilShow("Sorry, the game stopped.", 0); document.getElementById("err").textContent = (m.text || "") + "\n\n" + (window.MJ && MJ.diag ? MJ.diag() : ""); document.getElementById("again").hidden = false; break;
    }
  }
  // "Install as an app": Android/Chrome offers a real prompt; iPhones need Share > Add to Home Screen.
  let installEvt = null;
  window.addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); installEvt = e; });
  const standalone = () => matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
  function install() {
    if (installEvt) { installEvt.prompt(); installEvt = null; return "prompted"; }
    return standalone() ? "installed" : (/iPhone|iPad|iPod/.test(navigator.userAgent) ? "ios" : "manual");
  }
  // An invite link looks like  .../Mahj/#join=CODE : keep the code for the lobby to fill in, and tidy the address bar.
  let joinCode = "";
  try { const m = /[#&]join=([^&]+)/.exec(location.hash); if (m) { joinCode = decodeURIComponent(m[1]); history.replaceState(null, "", location.pathname + location.search); } } catch (e) {}
  let roomJoin = "";
  try { const m = /[#&]room=([A-Za-z]{4})/.exec(location.hash); if (m) { roomJoin = m[1].toUpperCase(); history.replaceState(null, "", location.pathname + location.search); } } catch (e) {}
  function canShare() { return !!navigator.share && /Android|iPhone|iPad|iPod/.test(navigator.userAgent); }
  function share(text, url) { try { navigator.share({ title: "Mah Jong invitation", text: text }).catch(() => {}); } catch (e) {} }
  // Backup / restore of everything the game keeps (records, players, settings) as one small file.
  function backup() {
    const data = JSON.stringify({ mahjong: 1, saved: new Date().toISOString(), files: savedFiles() });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([data], { type: "application/json" }));
    a.download = "mahjong-records-" + new Date().toISOString().slice(0, 10) + ".json";
    document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }
  function restore() {
    const i = document.createElement("input"); i.type = "file"; i.accept = ".json,application/json";
    i.onchange = () => {
      const f = i.files && i.files[0]; if (!f) return;
      const r = new FileReader();
      r.onload = () => {
        try {
          const d = JSON.parse(r.result);
          if (!d || !d.mahjong || !d.files) throw new Error("not a backup");
          if (!confirm("Replace the records and settings on this device with the ones in this backup?")) return;
          saveFiles(d.files); location.reload();
        } catch (e) { alert("That file is not a Mah Jong backup."); }
      };
      r.readAsText(f);
    };
    i.click();
  }
  function download(text, name) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], { type: "text/plain" })); a.download = name;
    document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }
  function report() {
    let t = "Mah Jong problem report\n" + new Date().toString() + "\n" + navigator.userAgent + "\nScreen " + innerWidth + "x" + innerHeight + " @" + devicePixelRatio + "\n\n";
    try { t += (window.MJ && MJ.diag ? MJ.diag() : "") + "\n\n"; } catch (e) {}
    try { t += "--- error log ---\n" + (localStorage.getItem("mjfile:mj_error_log.txt") || "(none)").slice(-6000); } catch (e) {}
    download(t, "mahjong-problem-report.txt");
  }
  function goFull() {
    try { const d = document.documentElement; if (!document.fullscreenElement && d.requestFullscreen) d.requestFullscreen({ navigationUI: "hide" }).catch(() => {}); } catch (e) {}
  }
  function mainMenu() { try { location.reload(); } catch (e) {} }
  window.MJ = {
    download: download, report: report, goFull: goFull, mainMenu: mainMenu,
    base: location.origin + location.pathname, joinCode: joinCode, roomJoin: roomJoin, canShare: canShare, share: share, backup: backup, restore: restore,
    install: install, standalone: standalone,
    savedFiles: savedFiles,
    gap: () => { try { return Math.max(0, Math.min(120, +localStorage.getItem("mjgap") || 0)); } catch (e) { return 0; } },
    setGap: (v) => { try { localStorage.setItem("mjgap", String(Math.max(0, Math.min(120, v | 0)))); } catch (e) {} fit(); },
    isFull: () => !!document.fullscreenElement || matchMedia("(display-mode: fullscreen)").matches || matchMedia("(display-mode: standalone)").matches || navigator.standalone === true,
    send: function (m) { if (transport) transport.send(m); },
    attach: function (t) { transport = t; t.onmessage = onmsg; },
    veilShow: veilShow,
  };
  /* phone Back button: first press closes whatever is open, then asks, a second press within 2 s leaves */
  (function () {
    const coarse = () => window.matchMedia && matchMedia("(pointer:coarse)").matches && window.innerWidth <= 700;
    let last = 0;
    try { history.pushState({ mj: 1 }, ""); } catch (e) {}
    window.addEventListener("popstate", () => {
      if (!coarse()) return;
      const re = () => { try { history.pushState({ mj: 1 }, ""); } catch (e) {} };
      const pn = document.getElementById("mjpanel");
      if (pn) { pn.remove(); re(); return; }
      let closed = false;
      try { closed = !!frame.contentWindow.MJPhone.back(); } catch (e) {}
      if (closed) { re(); return; }
      if (Date.now() - last < 2000) { try { history.back(); } catch (e) {} return; }
      last = Date.now(); re();
      if (window.MJ && MJ.say) { MJ.say("Press Back again to leave"); setTimeout(() => MJ.bannerOff && MJ.bannerOff(), 2000); }
    });
  })();
  document.getElementById("again").onclick = () => location.reload();
  fit();
})();
