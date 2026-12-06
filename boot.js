/* Starts the game's worker and connects it to the page. */
(function () {
  const q = new URLSearchParams(location.search);
  const VERSION = q.get("v") || "314.0.8";
  const NUMPY = q.get("numpy") || ("https://cdn.jsdelivr.net/pyodide/v" + VERSION + "/full/numpy-2.4.6-cp314-cp314-pyemscripten_2026_0_wasm32.whl");
  const RING = 1 << 20;
  MJ.diag = function () {
    return "build 28 | isolated: " + window.crossOriginIsolated + " | service worker: " +
      (navigator.serviceWorker && navigator.serviceWorker.controller ? "active" : "not active") + " | " + navigator.userAgent;
  };

  if (typeof SharedArrayBuffer === "undefined" || !window.crossOriginIsolated) {
    if (!sessionStorage.getItem("mjcoi")) {
      sessionStorage.setItem("mjcoi", "1");
      setTimeout(() => { if (!window.crossOriginIsolated) location.reload(); }, 1500);
    }
    MJ.veilShow("Getting ready... if this stays here, reload the page once. This page must be opened from its web address (https), not from a file.", 5);
    if (typeof SharedArrayBuffer === "undefined" || !window.crossOriginIsolated) { return; }
  }

  const sab = new SharedArrayBuffer(16 + RING);
  const ctrl = new Int32Array(sab, 0, 4), data = new Uint8Array(sab, 16, RING);
  const enc = new TextEncoder();
  let backlog = [];
  function tryWrite(bytes) {
    const need = 4 + bytes.length, w = Atomics.load(ctrl, 0), r = Atomics.load(ctrl, 1);
    if (RING - ((w - r) >>> 0) < need) return false;
    for (let i = 0; i < 4; i++) data[(w + i) % RING] = (bytes.length >>> (8 * i)) & 255;
    for (let i = 0; i < bytes.length; i++) data[(w + 4 + i) % RING] = bytes[i];
    Atomics.store(ctrl, 0, (w + need) | 0);
    Atomics.notify(ctrl, 0);
    return true;
  }
  function drain() { while (backlog.length && tryWrite(backlog[0])) backlog.shift(); if (backlog.length) setTimeout(drain, 20); }

  const worker = new Worker("worker.js", { type: "module" });
  const transport = {
    onmessage: null,
    send(msg) { backlog.push(enc.encode(JSON.stringify(msg))); drain(); },
  };
  worker.onmessage = (e) => { if (transport.onmessage) transport.onmessage(JSON.parse(e.data.s)); };
  worker.onerror = (e) => { if (transport.onmessage) transport.onmessage({ t: "fatal", text: "Worker error: " + (e.message || e) }); };
  MJ.attach(transport);
  window.addEventListener("pagehide", () => { try { transport.send({ t: "closed" }); } catch (e) {} });
  worker.postMessage({ sab: sab, numpy: NUMPY, files: MJ.savedFiles() });
})();
