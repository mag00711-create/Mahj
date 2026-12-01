import { loadPyodide } from "./pyodide/pyodide.mjs";
/* The game's Python runs here, away from the page, so the page never freezes. */
let ring, data, ctrl;
const RING = 1 << 20;
const dec = new TextDecoder();

function readMsgs(ms) {
  let r = Atomics.load(ctrl, 1), w = Atomics.load(ctrl, 0);
  if (w === r && ms > 0) { Atomics.wait(ctrl, 0, w, ms); w = Atomics.load(ctrl, 0); }
  if (w === r) return "";
  const parts = [];
  while (r !== w) {
    let len = 0;
    for (let i = 0; i < 4; i++) len |= data[(r + i) % RING] << (8 * i);
    len >>>= 0;
    const b = new Uint8Array(len);
    for (let i = 0; i < len; i++) b[i] = data[(r + 4 + i) % RING];
    parts.push(dec.decode(b));
    r = (r + 4 + len) >>> 0;
  }
  Atomics.store(ctrl, 1, r | 0);
  return "[" + parts.join(",") + "]";
}

function status(text, pct) { postMessage({ s: JSON.stringify({ t: "status", text: text, pct: pct }) }); }

onmessage = async (e) => {
  const m = e.data;
  let stage = "starting";
  try {
    ring = m.sab; ctrl = new Int32Array(ring, 0, 4); data = new Uint8Array(ring, 16, RING);
    stage = "loading Python (from this site)";
    status("Getting the game ready...", 10);
    const core = new URL("pyodide/", self.location.href).href;
    const py = await loadPyodide({ indexURL: core });
    stage = "downloading numpy (from " + (m.numpy.split("/")[2] || "the web") + ")";
    status("Getting the game ready (first visit only, then it opens fast)...", 40);
    const errs = [];
    await py.loadPackage(m.numpy, { errorCallback: (t) => errs.push(t) });
    if (!py.runPython("import importlib.util as u; u.find_spec('numpy') is not None")) throw new Error("numpy did not install. " + errs.join(" | ").slice(0, 400));
    stage = "loading the game files";
    status("Setting up the tiles...", 65);
    const man = await (await fetch("game/manifest.json")).json();
    py.FS.mkdirTree("/mj");
    for (const f of man.files) {
      const r = await fetch("game/" + f);
      if (!r.ok) throw new Error("Missing game file " + f);
      py.FS.writeFile("/mj/" + f, new Uint8Array(await r.arrayBuffer()));
    }
    self.mjhost = { wait: (ms) => readMsgs(ms), post: (s) => postMessage({ s: s }) };
    self.mjfiles = JSON.stringify(m.files || {});
    stage = "starting the game";
    status("Nearly there...", 85);
    py.runPython("import sys, json, js\nsys.path.insert(0, '/mj')\nimport webmain\nwebmain.start(js.mjhost, '/mj', json.loads(js.mjfiles))");
    postMessage({ s: JSON.stringify({ t: "exit" }) });
  } catch (err) {
    postMessage({ s: JSON.stringify({ t: "fatal", text: "Step: " + stage + "\n" + String(err && err.message || err) + "\n" + String(err && err.stack || "") }) });
  }
};
