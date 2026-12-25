// Aschenkrone – Service Worker
// Mit Internet: holt immer die neueste Version (Updates kommen sofort an).
// Ohne Internet: startet das Spiel aus dem Speicher.
// Bei jedem Spiel-Update die Versionsnummer hier um 1 erhöhen.
const CACHE = 'aschenkrone-v84';

const FILES = [
  './',
  './index.html',
  './icons-art.js',
  './icons.js',
  './core.js',
  './dialoge.js',
  './dungeon-themen.js', './dungeon.js',
  './angriffe.js', './angriffe2.js', './angriffe3.js', './angriffe4.js', './gegner.js',
  './sound.js',
  './r2d.js',
  './r3m.js',
  './moebel3d.js',
  './ruestung3d.js',
  './aussehen3d.js',
  './r3d.js',
  './held.js',
  './held.css',
  './fonts/alegreya-latin-800-normal.woff2',
  './fonts/alegreya-sans-latin-500-normal.woff2',
  './fonts/alegreya-sans-latin-700-normal.woff2',
  './ui.js',
  './manifest.json',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-512-maskable.png',
  './icons/apple-touch-icon.png',
  './icons/favicon-48.png',
  './modelle/boden_erde.webp',
  './modelle/rs_ritter_f.bin',
  './modelle/rs_ritter_f_f.webp',
  './modelle/rs_ritter_f_n.webp',
  './modelle/rs_ritter_m.bin',
  './modelle/rs_ritter_m_f.webp',
  './modelle/rs_ritter_m_n.webp',
  './modelle/rs_umhang_f.bin',
  './modelle/rs_umhang_f_f.webp',
  './modelle/rs_umhang_f_n.webp',
  './modelle/rs_umhang_m.bin',
  './modelle/rs_umhang_m_f.webp',
  './modelle/rs_umhang_m_n.webp',
  './modelle/rs_waffe_m.bin',
  './modelle/rs_waffe_m_f.webp',
  './modelle/rs_waffe_m_n.webp',
  './modelle/rs_waldlaeufer_f.bin',
  './modelle/rs_waldlaeufer_f_f.webp',
  './modelle/rs_waldlaeufer_f_n.webp',
  './modelle/rs_waldlaeufer_m.bin',
  './modelle/rs_waldlaeufer_m_f.webp',
  './modelle/rs_waldlaeufer_m_n.webp',
  './modelle/boden_gras.webp',
  './modelle/frau.bin',
  './modelle/frau_f.webp',
  './modelle/frau_n.webp',
  './modelle/kleid.bin',
  './modelle/kleid_f.webp',
  './modelle/kleid_n.webp',
  './modelle/frisur_m.bin',
  './modelle/frisur_f.bin',
  './modelle/kleid_m.bin', './modelle/kleid_m_f.webp', './modelle/kleid_m_n.webp', './modelle/brust.json', './modelle/gesicht.webp',
  './modelle/drache.bin',
  './modelle/drache_f.webp',
  './modelle/drache_n.webp',
  './modelle/baer.bin',
  './modelle/baer_f.webp',
  './modelle/baer_n.webp',
  './modelle/spinne.bin',
  './modelle/spinne_f.webp',
  './modelle/spinne_n.webp',
  './modelle/skorpion.bin',
  './modelle/skorpion_f.webp',
  './modelle/skorpion_n.webp',
  './modelle/echse.bin',
  './modelle/echse_f.webp',
  './modelle/echse_n.webp',
  './modelle/basilisk.bin',
  './modelle/basilisk_f.webp',
  './modelle/basilisk_n.webp',
  './modelle/krokodil.bin',
  './modelle/krokodil_f.webp',
  './modelle/krokodil_n.webp',
  './modelle/schlange.bin',
  './modelle/schlange_f.webp',
  './modelle/schlange_n.webp',
  './modelle/troll.bin',
  './modelle/troll_f.webp',
  './modelle/troll_n.webp',
  './modelle/golem.bin',
  './modelle/golem_f.webp',
  './modelle/golem_n.webp',
  './modelle/werwolf.bin',
  './modelle/werwolf_f.webp',
  './modelle/werwolf_n.webp',
  './modelle/geier.bin',
  './modelle/geier_f.webp',
  './modelle/geier_n.webp',
  './modelle/phoenix.bin',
  './modelle/phoenix_f.webp',
  './modelle/phoenix_n.webp',
  './modelle/harpyie.bin',
  './modelle/harpyie_f.webp',
  './modelle/harpyie_n.webp',
  './modelle/greif.bin',
  './modelle/greif_f.webp',
  './modelle/greif_n.webp',
  './modelle/fledermaus.bin',
  './modelle/fledermaus_f.webp',
  './modelle/fledermaus_n.webp',
  './modelle/wespe.bin',
  './modelle/wespe_f.webp',
  './modelle/wespe_n.webp',
  './modelle/muecke.bin',
  './modelle/muecke_f.webp',
  './modelle/muecke_n.webp',
  './modelle/hirsch.bin','./modelle/hirsch_f.webp','./modelle/hirsch_n.webp',
  './modelle/pferd.bin','./modelle/pferd_f.webp','./modelle/pferd_n.webp',
  './modelle/einhorn.bin','./modelle/einhorn_f.webp','./modelle/einhorn_n.webp',
  './modelle/bueffel.bin','./modelle/bueffel_f.webp','./modelle/bueffel_n.webp',
  './modelle/hase.bin','./modelle/hase_f.webp','./modelle/hase_n.webp',
  './modelle/zentaur.bin','./modelle/zentaur_f.webp','./modelle/zentaur_n.webp',
  './modelle/minotaurus.bin','./modelle/minotaurus_f.webp','./modelle/minotaurus_n.webp',
  './modelle/frostriese.bin','./modelle/frostriese_f.webp','./modelle/frostriese_n.webp',
  './modelle/zerberus.bin','./modelle/zerberus_f.webp','./modelle/zerberus_n.webp',
  './modelle/kaefer.bin','./modelle/kaefer_f.webp','./modelle/kaefer_n.webp',
  './modelle/kroete.bin','./modelle/kroete_f.webp','./modelle/kroete_n.webp',
  './modelle/schildkroete.bin','./modelle/schildkroete_f.webp','./modelle/schildkroete_n.webp',
  './modelle/egel.bin','./modelle/egel_f.webp','./modelle/egel_n.webp',
  './modelle/krabbler.bin','./modelle/krabbler_f.webp','./modelle/krabbler_n.webp',
  './modelle/schrecke.bin','./modelle/schrecke_f.webp','./modelle/schrecke_n.webp',
  './modelle/guerteltier.bin','./modelle/guerteltier_f.webp','./modelle/guerteltier_n.webp',
  './modelle/pinguin.bin','./modelle/pinguin_f.webp','./modelle/pinguin_n.webp',
  './modelle/sandwurm.bin','./modelle/sandwurm_f.webp','./modelle/sandwurm_n.webp',
  './modelle/keiler.bin',
  './modelle/keiler_f.webp',
  './modelle/keiler_n.webp',
  './modelle/ratte.bin',
  './modelle/ratte_f.webp',
  './modelle/ratte_n.webp',
  './modelle/fuchs.bin',
  './modelle/fuchs_f.webp',
  './modelle/fuchs_n.webp',
  './modelle/mensch.bin',
  './modelle/mensch_f.webp',
  './modelle/mensch_n.webp',
  './modelle/hausrat.bin',
  './modelle/hausrat_f.webp',
  './modelle/moebel.bin',
  './modelle/moebel_f.webp',
  './modelle/natur.bin',
  './modelle/natur_f.webp',
  './modelle/natur_n.webp',
  './modelle/wolf.bin',
  './modelle/wolf_f.webp',
  './modelle/wolf_n.webp'
];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' })))));
  self.skipWaiting();
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// Netzwerk zuerst (max. 4 Sekunden warten), sonst Speicher
self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    try {
      const net = await Promise.race([
        fetch(req, { cache: 'no-cache' }),
        new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), 4000))
      ]);
      if (net && net.ok) cache.put(req, net.clone());
      return net;
    } catch (e) {
      const hit = await cache.match(req, { ignoreSearch: true });
      return hit || cache.match('./index.html');
    }
  })());
});
