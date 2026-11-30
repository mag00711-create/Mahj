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
  function fit() {
    const vv = window.visualViewport;
    const vw = Math.round(vv ? vv.width : window.innerWidth), vh = Math.round(vv ? vv.height : window.innerHeight);
    const s = Math.min(1, vw / DW);              // by width only: the game page scrolls up and down by itself, as on a computer
    stage.style.width = Math.ceil(vw / s) + "px";
    stage.style.height = Math.ceil(vh / s) + "px";
    stage.style.transform = s < 1 ? "scale(" + s + ")" : "none";
    let touch = false;
    try { touch = matchMedia("(pointer: coarse)").matches; } catch (e) {}
    turn.hidden = !(touch && vh > vw && vw < 700 && !stay);
    window.MJ && (MJ.scale = s);
  }
  window.addEventListener("resize", fit);
  window.addEventListener("orientationchange", () => setTimeout(fit, 250));
  if (window.visualViewport) window.visualViewport.addEventListener("resize", fit);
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
  window.MJ = {
    savedFiles: savedFiles,
    send: function (m) { if (transport) transport.send(m); },
    attach: function (t) { transport = t; t.onmessage = onmsg; },
    veilShow: veilShow,
  };
  document.getElementById("again").onclick = () => location.reload();
  fit();
})();
