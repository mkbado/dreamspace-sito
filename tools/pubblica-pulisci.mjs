// Edizione pubblica: dopo la costruzione toglie da dist i file da scaricare (PDF, ZIP) che nessuna pagina pubblicata usa,
// così le avventure e i romanzi non ancora aperti non si possono scaricare nemmeno indovinando l'indirizzo.
import { readdirSync, readFileSync, statSync, unlinkSync } from 'node:fs';
import { join, relative } from 'node:path';

const DIST = 'dist';
const walk = (d) => readdirSync(d).flatMap((f) => { const p = join(d, f); return statSync(p).isDirectory() ? walk(p) : [p]; });
const files = walk(DIST);
const pages = files.filter((f) => /\.(html|js|json|css)$/.test(f)).map((f) => readFileSync(f, 'utf8')).join('\n');
const decoded = (() => { try { return decodeURI(pages); } catch { return pages; } })();
let tolti = 0;
for (const f of files.filter((f) => /\.(pdf|zip)$/i.test(f))) {
  const url = '/' + relative(DIST, f).split('\\').join('/');
  if (pages.includes(url) || decoded.includes(url) || pages.includes(encodeURI(url))) continue;
  unlinkSync(f); tolti++;
}
console.log(`[edizione pubblica] file da scaricare tolti perché non ancora pubblicati: ${tolti}`);
