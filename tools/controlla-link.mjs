// Controlla che ogni link interno delle pagine costruite porti a una pagina o a un file che esiste in dist.
// Uso: node tools/controlla-link.mjs   (esce con errore se trova link rotti)
import { readdirSync, readFileSync, statSync, existsSync } from 'node:fs';
import { join } from 'node:path';

const DIST = 'dist';
const walk = (d) => readdirSync(d).flatMap((f) => { const p = join(d, f); return statSync(p).isDirectory() ? walk(p) : [p]; });
const html = walk(DIST).filter((f) => f.endsWith('.html'));
const rotti = new Map();
for (const f of html) {
  const s = readFileSync(f, 'utf8');
  for (const m of s.matchAll(/(?:href|src)="(\/[^"#?]*)/g)) {
    let u = m[1];
    if (u.startsWith('//') || u.startsWith('/api/') || u.startsWith('/admin/') || u.startsWith('/cdn-cgi/') || u === '/404/') continue;
    try { u = decodeURI(u); } catch {}
    const p = join(DIST, u);
    const ok = u.endsWith('/') ? existsSync(join(p, 'index.html')) : existsSync(p) || existsSync(p + '.html') || existsSync(join(p, 'index.html'));
    if (!ok) rotti.set(u, [...(rotti.get(u) || []), f.replace(DIST, '')]);
  }
}
for (const [u, from] of rotti) console.log(`ROTTO ${u}  ←  ${[...new Set(from)].slice(0, 3).join(', ')}${from.length > 3 ? ' …' : ''}`);
console.log(`[link] pagine controllate: ${html.length}, link rotti: ${rotti.size}`);
process.exit(rotti.size ? 1 : 0);
