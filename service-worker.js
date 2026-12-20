// Il vecchio libretto usava questo service worker, che mostrava sempre la copia salvata.
// Ora l'app usa sw.js: questo file cancella la vecchia copia e ricarica la pagina nuova.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => {
  e.waitUntil((async () => {
    const chiavi = await caches.keys();
    await Promise.all(chiavi.filter(k => k.startsWith("canti-natale")).map(k => caches.delete(k)));
    await self.registration.unregister();
    const finestre = await self.clients.matchAll({ type: "window" });
    finestre.forEach(f => f.navigate(f.url));
  })());
});
