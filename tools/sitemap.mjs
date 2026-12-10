// Dopo la costruzione scrive dist/sitemap.xml con tutte le pagine che esistono davvero in dist
// (quindi nell'edizione pubblica solo quelle pubblicate) e le coppie hreflang IT/EN lette dalle pagine stesse.
import { readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const DIST = 'dist';
const walk = (d) => readdirSync(d).flatMap((f) => { const p = join(d, f); return statSync(p).isDirectory() ? walk(p) : [p]; });
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const attr = (tag, name) => (tag.match(new RegExp(`${name}="([^"]*)"`)) || [])[1];

const urls = [];
for (const f of walk(DIST).filter((f) => f.endsWith('index.html'))) {
  const html = readFileSync(f, 'utf8');
  if (/<meta name="robots" content="noindex/.test(html)) continue; // pagine di servizio
  const canon = html.match(/<link rel="canonical"[^>]*>/);
  if (!canon) continue; // la pagina di reindirizzamento della radice non ha canonical
  const alts = [...html.matchAll(/<link rel="alternate" hreflang="[^"]*"[^>]*>/g)].map((m) => ({ lang: attr(m[0], 'hreflang'), href: attr(m[0], 'href') }));
  urls.push({ loc: attr(canon[0], 'href'), alts });
}
urls.sort((a, b) => a.loc.localeCompare(b.loc));

const body = urls.map((u) => `  <url>\n    <loc>${esc(u.loc)}</loc>\n${u.alts.map((a) => `    <xhtml:link rel="alternate" hreflang="${a.lang}" href="${esc(a.href)}" />`).join('\n')}\n  </url>`).join('\n');
writeFileSync(join(DIST, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n${body}\n</urlset>\n`);
console.log(`[sitemap] ${urls.length} pagine in dist/sitemap.xml`);
