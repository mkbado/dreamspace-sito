// IndexNow: dopo la costruzione del sito pubblico avvisa Bing, Yandex, Seznam, Naver ecc. delle pagine nuove o cambiate,
// così le ripassano subito invece di aspettare di scoprirle da sole. (Google non usa IndexNow: per Google c'è la sitemap.)
// Confronta il testo di ogni pagina della sitemap con quello della pagina online: manda solo quelle diverse o nuove.
// La chiave è il file public/<chiave>.txt, che i motori leggono per verificare che il sito è nostro.
// Non blocca mai la costruzione: se qualcosa non va scrive un avviso e basta.
import { readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';

const KEY = '32510eff8da05620f7776a79fa1ac759';
const HOST = 'dreamspaceltd.com';
const DIST = 'dist';

const testo = (html) => html
  .replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, ' ')
  .replace(/<(img|source|link|meta)\b[^>]*>/g, (t) => t.replace(/\/_astro\/[^"' ,]+/g, '')) // nomi dei file con l'impronta che cambia a ogni build
  .replace(/\/_astro\/[^"' ,)]+/g, '')
  .replace(/\s+/g, ' ')
  .trim();

async function main() {
  if (process.env.INDEXNOW === 'no') return console.log('[indexnow] saltato (INDEXNOW=no)');
  const map = join(DIST, 'sitemap.xml');
  if (!existsSync(map)) return console.log('[indexnow] nessuna sitemap, salto');
  const urls = [...readFileSync(map, 'utf8').matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1].replace(/&amp;/g, '&'));
  const cambiate = [];
  await Promise.all(urls.map(async (u) => {
    const file = join(DIST, new URL(u).pathname, 'index.html');
    if (!existsSync(file)) return;
    try {
      const r = await fetch(u, { headers: { 'User-Agent': 'dreamspace-indexnow' }, signal: AbortSignal.timeout(10000) });
      if (r.ok && testo(await r.text()) === testo(readFileSync(file, 'utf8'))) return; // uguale a quella online
    } catch {}
    cambiate.push(u);
  }));
  if (!cambiate.length) return console.log('[indexnow] nessuna pagina cambiata');
  const r = await fetch('https://api.indexnow.org/indexnow', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
    body: JSON.stringify({ host: HOST, key: KEY, keyLocation: `https://${HOST}/${KEY}.txt`, urlList: cambiate.sort() }),
    signal: AbortSignal.timeout(15000),
  });
  console.log(`[indexnow] ${cambiate.length} pagine segnalate, risposta ${r.status}`);
  cambiate.sort().forEach((u) => console.log('  ' + u));
}

main().catch((e) => console.warn('[indexnow] avviso:', e && e.message));
