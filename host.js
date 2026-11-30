/* The page around the game: shows the game's screens in a frame, passes clicks to the game, keeps saved data. */
(function () {
  const frame = document.getElementById("game");
  const veil = document.getElementById("veil");
  const vtext = document.getElementById("vtext");
  const vbar = document.getElementById("vfill");
  const pending = {};
  let nextId = 1, queue = [], loaded = false, transport = null;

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
      case "reload": location.reload(); break;
      case "status": veilShow(m.text, m.pct); break;
      case "exit": veilShow("The game has closed. Reload this page to play again.", 100); document.getElementById("again").hidden = false; break;
      case "fatal": veilShow("Sorry, the game stopped.", 0); document.getElementById("err").textContent = (m.text || "") + "\n\n" + (window.MJ && MJ.diag ? MJ.diag() : ""); document.getElementById("again").hidden = false; break;
    }
  }
  window.MJ = {
    savedFiles: savedFiles,
    attach: function (t) { transport = t; t.onmessage = onmsg; },
    veilShow: veilShow,
  };
  document.getElementById("again").onclick = () => location.reload();
})();
