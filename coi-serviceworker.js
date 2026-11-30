/* Makes the page "cross-origin isolated" (needed for fast messaging with the game's background worker) on hosts such as
   GitHub Pages that cannot set the headers themselves. Registers itself, then reloads the page once. */
/* build 3 */
if (typeof window === "undefined") {
  // Chrome, Edge and Firefox can load files from other sites (the Python download) without extra help when the page
  // is isolated in "credentialless" mode. Safari cannot, so for it the files are fetched here and passed on.
  const MODERN = /Chrome\/|Firefox\//.test(self.navigator.userAgent);
  self.addEventListener("install", () => self.skipWaiting());
  self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
  self.addEventListener("fetch", (e) => {
    const r = e.request;
    if (r.cache === "only-if-cached" && r.mode !== "same-origin") return;
    // Files from other sites (such as the Python download) must be fetched in "cors" mode so they can be handed to the isolated page.
    const same = new URL(r.url).origin === self.location.origin;
    if (!same && MODERN) return;
    const req = same ? r : new Request(r, { mode: "cors", credentials: "omit" });
    e.respondWith(
      fetch(req).then((res) => {
        if (res.status === 0) return res;
        const h = new Headers(res.headers);
        h.set("Cross-Origin-Embedder-Policy", MODERN ? "credentialless" : "require-corp");
        h.set("Cross-Origin-Opener-Policy", "same-origin");
        h.set("Cross-Origin-Resource-Policy", "cross-origin");
        return new Response(res.body, { status: res.status, statusText: res.statusText, headers: h });
      }).catch((err) => console.error(err))
    );
  });
} else {
  (async () => {
    if (window.crossOriginIsolated) return;
    if (!window.isSecureContext || !navigator.serviceWorker) return;
    try {
      const reg = await navigator.serviceWorker.register(document.currentScript.src);
      reg.addEventListener("updatefound", () => location.reload());
      if (reg.active && !navigator.serviceWorker.controller) location.reload();
    } catch (e) { console.error("Could not set up the page:", e); }
  })();
}
