/* Service worker — tryb offline dla planu wycieczki Ateny 2027 */
const CACHE_PREFIX = 'ateny2027-';
const CACHE = CACHE_PREFIX + 'v29';
const CORE = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icon.svg',
  './icon-192.png',
  './icon-512.png',
  './icon-maskable-512.png',
  './apple-touch-icon.png',
  './img/ateny.jpg',
  './img/partenon.jpg',
  './img/maska.jpg',
  './img/stadion.jpg',
  './img/dog.png',
  './img/g-agora-domy.jpg',
  './img/g-agora-widok.jpg',
  './img/g-asklepiejon.jpg',
  './img/g-bebny.jpg',
  './img/g-bokserzy.jpg',
  './img/g-dzokej.jpg',
  './img/g-efeb.jpg',
  './img/g-frasiklea.jpg',
  './img/g-harfista.jpg',
  './img/g-hefajstejon-bok.jpg',
  './img/g-hefajstejon.jpg',
  './img/g-herosi.jpg',
  './img/g-kariatydy.jpg',
  './img/g-klepsydra.jpg',
  './img/g-kleroterion.jpg',
  './img/g-kolory.jpg',
  './img/g-krzywizna.jpg',
  './img/g-kuros.jpg',
  './img/g-lata.jpg',
  './img/g-lotos.jpg',
  './img/g-mechanizm.jpg',
  './img/g-naroznik.jpg',
  './img/g-nike.jpg',
  './img/g-oblezenie.jpg',
  './img/g-odeon.jpg',
  './img/g-olbrzymy.jpg',
  './img/g-oliwka.jpg',
  './img/g-oltarz.jpg',
  './img/g-partenon.jpg',
  './img/g-propyleje.jpg',
  './img/g-rachunki.jpg',
  './img/g-sandal.jpg',
  './img/g-skorupa.jpg',
  './img/g-skorupy.jpg',
  './img/g-stoa-zeusa.jpg',
  './img/g-stoa.jpg',
  './img/g-sufit.jpg',
  './img/g-suknia.jpg',
  './img/g-teatr.jpg',
  './img/g-tolos.jpg',
  './img/g-varvakeion.jpg',
  './img/g-widok.jpg',
  './img/g-wiosna.jpg',
  './img/g-zachod.jpg',
  './img/g-zeus-dlon.jpg',
  './img/g-zeus.jpg',
  './img/g-znak.jpg',
  './audio/p1.m4a',
  './audio/p2.m4a',
  './audio/p3.m4a',
  './audio/p4.m4a',
  './audio/p5.m4a',
  './audio/p6.m4a',
  './audio/p7.m4a',
  './audio/p8.m4a',
  './audio/p9.m4a',
  './audio/p10.m4a',
  './audio/p11.m4a',
  './audio/p12.m4a',
  './audio/p101.m4a',
  './audio/p102.m4a',
  './audio/p103.m4a',
  './audio/p104.m4a',
  './audio/p105.m4a',
  './audio/p106.m4a',
  './audio/p107.m4a',
  './audio/p108.m4a',
  './audio/p109.m4a',
  './audio/p110.m4a',
  './audio/p201.m4a',
  './audio/p202.m4a',
  './audio/p203.m4a',
  './audio/p204.m4a',
  './audio/p205.m4a',
  './audio/p206.m4a',
  './audio/p207.m4a',
  './audio/p208.m4a',
  './audio/p209.m4a',
  './audio/p210.m4a',
];

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE).then(c => c.addAll(CORE.map(u => new Request(u, {cache: 'reload'})))  /* pomija cache HTTP: nagrania zmieniają się pod tą samą nazwą */).then(() => self.skipWaiting())
  );
});

// Usuwamy tylko własne stare wersje — na tym samym originie (github.io) mogą żyć cache innych stron
self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k.startsWith(CACHE_PREFIX) && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  // Strona (nawigacja): sieć najpierw (świeże dane gdy online), cache w razie braku sieci
  if (req.mode === 'navigate') {
    e.respondWith(
      fetch(req)
        .then(res => {
          const copy = res.clone();
          caches.open(CACHE).then(c => c.put('./index.html', copy));
          return res;
        })
        .catch(() => caches.match('./index.html').then(r => r || caches.match('./')))
    );
    return;
  }

  // Manifest: sieć najpierw — z niego Android bierze kolor dolnej belki i ikonę zainstalowanej aplikacji
  if (url.origin === location.origin && url.pathname.endsWith('/manifest.webmanifest')) {
    e.respondWith(
      fetch(req, { cache: 'no-cache' })
        .then(res => {
          if (res.ok) {
            const copy = res.clone();
            caches.open(CACHE).then(c => c.put('./manifest.webmanifest', copy));
          }
          return res;
        })
        .catch(() => caches.match('./manifest.webmanifest'))
    );
    return;
  }

  // Nagrania przewodnika: cache najpierw. Odtwarzacz prosi o fragmenty (Range), a cache zna tylko cały plik,
  // więc wycinamy fragment sami — bez odpowiedzi 206 Safari nie gra, a Chrome nie przewija
  if (url.origin === location.origin && url.pathname.endsWith('.m4a')) {
    e.respondWith(
      caches.match(url.href).then(async cached => {
        if (!cached) return fetch(req);
        const m = /^bytes=(\d+)-(\d*)$/.exec(req.headers.get('range') || '');
        if (!m) return cached;
        const buf = await cached.arrayBuffer(), from = +m[1];
        if (from >= buf.byteLength) return new Response(null, { status: 416, headers: { 'Content-Range': 'bytes */' + buf.byteLength } });
        const to = m[2] ? Math.min(+m[2], buf.byteLength - 1) : buf.byteLength - 1;
        return new Response(buf.slice(from, to + 1), { status: 206, headers: {
          'Content-Type': 'audio/mp4', 'Accept-Ranges': 'bytes', 'Content-Length': String(to - from + 1),
          'Content-Range': 'bytes ' + from + '-' + to + '/' + buf.byteLength } });
      })
    );
    return;
  }

  // Reszta (ikony, fonty Google): cache najpierw, w tle dociągamy i zapisujemy
  e.respondWith(
    caches.match(req).then(cached => {
      const fetched = fetch(req).then(res => {
        const okToCache = res && res.status === 200 &&
          (url.origin === location.origin ||
           url.host.includes('gstatic') || url.host.includes('googleapis'));
        if (okToCache) {
          const copy = res.clone();
          caches.open(CACHE).then(c => c.put(req, copy));
        }
        return res;
      }).catch(() => cached);
      return cached || fetched;
    })
  );
});
