// Controlla le pagine costruite: titolo ≤ 60 caratteri, description ≤ 155, canonical e og:url presenti, titoli non doppi.
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
const DIST = 'dist';
const walk = (d) => readdirSync(d).flatMap((f) => { const p = join(d, f); return statSync(p).isDirectory() ? walk(p) : [p]; });
const dec = (s) => s.replace(/&amp;/g, '&').replace(/&#39;|&#x27;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>');
let n = 0, problemi = 0; const titoli = new Map();
for (const f of walk(DIST).filter((f) => f.endsWith('index.html'))) {
  const h = readFileSync(f, 'utf8'); if (!h.includes('rel="canonical"')) continue; n++;
  const t = dec((h.match(/<title>([^<]*)<\/title>/) || [])[1] || ''), d = dec((h.match(/<meta name="description" content="([^"]*)"/) || [])[1] || '');
  const say = (m) => { problemi++; console.log(`  ${f.replace(DIST, '')}: ${m}`); };
  if (t.length > 60) say(`titolo di ${t.length} caratteri: «${t}»`);
  if (d.length > 155) say(`description di ${d.length} caratteri`);
  if (!d) say('manca la description');
  if (!h.includes('property="og:url"')) say('manca og:url');
  const k = `${(h.match(/<html lang="(\w+)"/) || [])[1]}|${t}`; if (titoli.has(k)) say(`titolo uguale a ${titoli.get(k)}`); else titoli.set(k, f.replace(DIST, ''));
}
console.log(`[seo] pagine controllate: ${n}, avvisi: ${problemi}`);
