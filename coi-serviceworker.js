/* Makes the page "cross-origin isolated" (needed for fast messaging with the game's background worker) on hosts such as
   GitHub Pages that cannot set the headers themselves. Registers itself, then reloads the page once. */
/* build 14 */
if (typeof window === "undefined") {
  // Chrome, Edge and Firefox can load files from other sites (the Python download) without extra help when the page
  // is isolated in "credentialless" mode. Safari cannot, so for it the files are fetched here and passed on.
  const MODERN = /Chrome\/|Firefox\//.test(self.navigator.userAgent);
  self.addEventListener("install", () => self.skipWaiting());
  self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
  // Offline copy: everything the page fetches is kept after the first visit, so the game opens without a connection.
  // Big files that never change (the Python engine, numpy, tile pictures) are served from the copy first; everything
  // else asks the network first and falls back to the copy.
  const CACHE = "mj-b33";
  const FIXED = /\/pyodide\/|\.whl(\?|$)|\/tiles\//;
  const wrap = (res) => {
    if (res.status === 0) return res;
    const h = new Headers(res.headers);
    h.set("Cross-Origin-Embedder-Policy", MODERN ? "credentialless" : "require-corp");
    h.set("Cross-Origin-Opener-Policy", "same-origin");
    h.set("Cross-Origin-Resource-Policy", "cross-origin");
    return new Response(res.body, { status: res.status, statusText: res.statusText, headers: h });
  };
  self.addEventListener("activate", (e) => e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith("mj-") && k !== CACHE).map((k) => caches.delete(k))))));
  self.addEventListener("fetch", (e) => {
    const r = e.request;
    if (r.cache === "only-if-cached" && r.mode !== "same-origin") return;
    if (r.method !== "GET") return;
    const same = new URL(r.url).origin === self.location.origin;
    const wheel = /\.whl(\?|$)/.test(r.url);
    if (!same && MODERN && !wheel) return;
    const req = same ? r : new Request(r, { mode: "cors", credentials: "omit" });
    const keep = (res) => { if (res.status === 200) { const c = res.clone(); caches.open(CACHE).then((ca) => ca.put(r.url, c)).catch(() => {}); } return res; };
    const net = () => fetch(req).then(keep);
    e.respondWith((async () => {
      try {
        if (FIXED.test(r.url)) {
          const hit = await caches.match(r.url);
          if (hit) return wrap(hit);
          return wrap(await net());
        }
        return wrap(await net());
      } catch (err) {
        const hit = await caches.match(r.url);
        if (hit) return wrap(hit);
        console.error(err);
        return Response.error();
      }
    })());
  });
} else {
  (async () => {
    if (!window.isSecureContext || !navigator.serviceWorker) return;
    try {
      // Always register, even when the page is already isolated: this is how an older copy of this helper gets replaced.
      const reg = await navigator.serviceWorker.register(document.currentScript.src);
      let n = 0; try { n = +sessionStorage.getItem("mjsw") || 0; } catch (e) {}
      const again = () => { if (n >= 3) return; try { sessionStorage.setItem("mjsw", String(n + 1)); } catch (e) {} location.reload(); };
      navigator.serviceWorker.addEventListener("controllerchange", again);
      if (!window.crossOriginIsolated && reg.active && !navigator.serviceWorker.controller) again();
    } catch (e) { console.error("Could not set up the page:", e); }
  })();
}
