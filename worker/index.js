// Lo stesso Worker serve le due edizioni del sito (vedi src/data/edition.ts e README):
// - STUDIO PRIVATO: sul pannello di Cloudflare c'è il segreto PASSWORD_STUDIO → tutto il sito chiede la password
//   ed è sempre fuori dai motori di ricerca.
// - SITO PUBBLICO: niente password. Resta fuori dai motori di ricerca finché la variabile INDICIZZA non vale "si".

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const privato = !!env.PASSWORD_STUDIO;
    const noindex = privato || env.INDICIZZA !== 'si';

    if (privato && !autorizzato(request, env.PASSWORD_STUDIO)) {
      return new Response('Studio Dreamspace: accesso riservato.', {
        status: 401,
        headers: { 'WWW-Authenticate': 'Basic realm="Studio Dreamspace", charset="UTF-8"', 'X-Robots-Tag': 'noindex, nofollow', 'Content-Type': 'text/plain; charset=utf-8' },
      });
    }

    // Sito pubblico sul dominio: l'indirizzo workers.dev e il «www» rimandano in modo permanente (301) al dominio.
    // Solo per le richieste di lettura: i moduli (POST) non si rimandano.
    if (!privato && env.DOMINIO && url.hostname !== env.DOMINIO && (request.method === 'GET' || request.method === 'HEAD')) {
      return Response.redirect(`https://${env.DOMINIO}${url.pathname}${url.search}`, 301);
    }

    // Iscrizioni alla lista d'attesa
    if (url.pathname === '/api/iscrizione') return iscrizione(request, env, ctx);
    if (url.pathname === '/api/conteggio') return conteggio(url, env);
    if (url.pathname === '/api/accesso') return accesso(request, env);
    if (url.pathname === '/api/disiscrizione') return disiscrizione(request, env, ctx);
    if (url.pathname === '/api/preferenze') return preferenze(request, env, ctx);
    if (url.pathname === '/admin/iscritti.csv') return esporta(url, env);
    if (url.pathname === '/admin/scaricamenti') return scaricamenti(url, env);
    if (url.pathname === '/robots.txt' && noindex) {
      return new Response('User-agent: *\nDisallow: /\n', { headers: { 'Content-Type': 'text/plain' } });
    }

    let asset = await env.ASSETS.fetch(request);
    if (!privato && env.DOMINIO && env.DB && daContare(request, url, asset)) {
      ctx.waitUntil(contaScaricamento(env, decodeURIComponent(url.pathname.split('/').pop())).catch((e) => console.error('scaricamenti', e && e.message)));
    }
    // Pagina non trovata nella lingua giusta: /en/… (o browser in inglese fuori da /it/) → versione inglese
    if (asset.status === 404 && (request.method === 'GET' || request.method === 'HEAD')) {
      const en = url.pathname.startsWith('/en') || (!url.pathname.startsWith('/it') && /^en\b/i.test(request.headers.get('Accept-Language') || ''));
      if (en) {
        const p = await env.ASSETS.fetch(new Request(new URL('/en/404/', url), request));
        if (p.ok) asset = new Response(p.body, { status: 404, headers: p.headers });
      }
    }
    if (!noindex) return asset;
    const res = new Response(asset.body, asset);
    res.headers.set('X-Robots-Tag', 'noindex, nofollow');
    return res;
  },

  // Promemoria a chi non ha confermato l'iscrizione: ogni giorno (cron in wrangler.jsonc), dal 3 gennaio 2027. Si spegne togliendo PROMEMORIA.
  async scheduled(evento, env, ctx) {
    if (env.PROMEMORIA === 'si' && evento.scheduledTime >= Date.UTC(2027, 0, 3)) ctx.waitUntil(promemoria(env));
  },
};

// Password dello studio privato (nome utente qualsiasi)
function autorizzato(request, password) {
  const h = request.headers.get('Authorization') || '';
  if (!h.startsWith('Basic ')) return false;
  try {
    const [, ...rest] = atob(h.slice(6)).split(':');
    return rest.join(':') === password;
  } catch {
    return false;
  }
}

// ---------- Lista d'attesa (database D1 "DB") ----------

// Le tre sezioni che si possono seguire; «tutto» le comprende tutte
const SEZIONI = ['giochi-da-tavolo', 'giochi-di-ruolo', 'romanzi'];

const SCHEMA = `CREATE TABLE IF NOT EXISTS iscritti (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT NOT NULL,
  interesse TEXT NOT NULL,
  lingua TEXT,
  creato TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (email, interesse)
)`;

const json = (data, status = 200, extra = {}) =>
  new Response(JSON.stringify(data), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...extra } });

async function leggiModulo(request) {
  const type = request.headers.get('Content-Type') || '';
  if (type.includes('application/json')) {
    const b = await request.json();
    return { email: b.email, giochi: [].concat(b.giochi || []), lingua: b.lingua, privacy: b.privacy, sito: b.sito, fonte: b.fonte, invito: b.invito };
  }
  const f = await request.formData();
  return { email: f.get('email'), giochi: f.getAll('giochi'), lingua: f.get('lingua'), privacy: f.get('privacy'), sito: f.get('sito'), fonte: f.get('fonte') };
}

async function iscrizione(request, env, ctx) {
  if (request.method !== 'POST') return json({ ok: false, errore: 'metodo' }, 405);
  if (!env.DB) return json({ ok: false, errore: 'database' }, 503);
  const vuoleJson = (request.headers.get('Accept') || '').includes('application/json');
  let d;
  try { d = await leggiModulo(request); } catch { return json({ ok: false, errore: 'modulo' }, 400); }

  const email = String(d.email || '').trim().toLowerCase();
  // sezioni seguite (newsletter) e, a parte, il gioco da cui arriva l'iscrizione (contatori)
  let sezioni = [...new Set(d.giochi.map(String).filter((x) => SEZIONI.includes(x) || x === 'tutto'))];
  if (sezioni.includes('tutto') || SEZIONI.every((x) => sezioni.includes(x))) sezioni = ['tutto', ...SEZIONI];
  const fonte = /^[a-z0-9-]{1,40}$/.test(String(d.fonte || '')) && !SEZIONI.includes(d.fonte) && d.fonte !== 'tutto' ? String(d.fonte) : '';
  const lingua = d.lingua === 'en' ? 'en' : 'it';
  if (d.sito) return vuoleJson ? json({ ok: true }) : indietro(request, true); // trappola per i bot
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) || email.length > 254) return json({ ok: false, errore: 'email' }, 400);
  if (!d.privacy) return json({ ok: false, errore: 'privacy' }, 400);
  if (!sezioni.length) return json({ ok: false, errore: 'sezione' }, 400);
  const righe = fonte ? [...sezioni, fonte] : sezioni;

  await env.DB.prepare(SCHEMA).run();
  const ins = env.DB.prepare('INSERT OR IGNORE INTO iscritti (email, interesse, lingua) VALUES (?, ?, ?)');
  await env.DB.batch(righe.map((g) => ins.bind(email, g, lingua)));
  // Brevo: conferma via email (double opt-in); chi clicca «Confermo» arriva alla pagina di benvenuto. Se Brevo non risponde l'iscrizione resta nel database.
  if (env.BREVO_API_KEY) ctx.waitUntil(brevo(env, { email, giochi: sezioni, lingua, invito: /^[a-z0-9]{1,20}$/.test(String(d.invito || '')) ? String(d.invito) : '' }).catch((e) => console.error('brevo', e && e.message)));
  return vuoleJson ? json({ ok: true }) : indietro(request, true);
}

function indietro(request, ok) {
  // Senza JavaScript: torna alla pagina di partenza con un segnale di conferma
  const ref = request.headers.get('Referer');
  const dest = new URL(ref || '/', request.url);
  dest.searchParams.set('iscritto', ok ? '1' : '0');
  return Response.redirect(dest.toString(), 303);
}

async function conteggio(url, env) {
  // ?giochi=a,b,c (i giochi da tavolo mostrati) → per ognuno: chi l'ha scelto + chi segue i giochi da tavolo in generale
  if (!env.DB) return json({}, 200);
  const giochi = [...new Set((url.searchParams.get('giochi') || '').split(',').filter((x) => /^[a-z0-9-]{1,40}$/.test(x)))].slice(0, 12);
  try {
    await env.DB.prepare(SCHEMA).run();
    const out = {};
    if (giochi.length) {
      // per ogni gioco: chi l'ha scelto + chi segue i giochi da tavolo in generale, contati una volta sola.
      // Il numero non dipende da quali altri giochi sono mostrati nella pagina, così è uguale ovunque.
      const q = env.DB.prepare(`SELECT COUNT(DISTINCT email) AS n FROM iscritti WHERE interesse IN (?, 'giochi-da-tavolo', 'tutto')`);
      const res = await env.DB.batch(giochi.map((g) => q.bind(g)));
      giochi.forEach((g, i) => { out[g] = res[i].results[0]?.n || 0; });
    } else {
      const { results } = await env.DB.prepare('SELECT interesse, COUNT(*) AS n FROM iscritti GROUP BY interesse').all();
      for (const r of results) out[r.interesse] = r.n;
    }
    return json(out, 200, { 'Cache-Control': 'public, max-age=60' });
  } catch {
    return json({}, 200);
  }
}

async function disiscrizione(request, env, ctx) {
  // Pagina «Disiscriviti»: toglie l'email dal database e la blocca su Brevo (niente più newsletter).
  // Risponde sempre ok, così non si può usare per scoprire chi è iscritto.
  if (request.method !== 'POST') return json({ ok: false, errore: 'metodo' }, 405);
  let b;
  try { b = await request.json(); } catch { return json({ ok: false, errore: 'modulo' }, 400); }
  const email = String(b.email || '').trim().toLowerCase();
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) || email.length > 254) return json({ ok: false, errore: 'email' }, 400);
  if (env.DB) {
    await env.DB.prepare(SCHEMA).run();
    await env.DB.prepare('DELETE FROM iscritti WHERE email = ?').bind(email).run();
    await env.DB.prepare(SCHEMA_PROMEMORIA).run();
    await env.DB.prepare('DELETE FROM promemoria WHERE email = ?').bind(email).run();
  }
  if (env.BREVO_API_KEY) {
    ctx.waitUntil(fetch('https://api.brevo.com/v3/contacts/' + encodeURIComponent(email), {
      method: 'PUT',
      headers: { 'api-key': env.BREVO_API_KEY, 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ emailBlacklisted: true }),
    }).then((r) => { if (!r.ok && r.status !== 404) console.error('brevo disiscrizione', r.status); }).catch((e) => console.error('brevo disiscrizione', e && e.message)));
  }
  return json({ ok: true });
}

async function preferenze(request, env, ctx) {
  // Pagina «Lista newsletter»: cambia le sezioni seguite da un iscritto (sostituisce le precedenti).
  // Risponde sempre ok, così non si può usare per scoprire chi è iscritto; chi non è in lista non viene aggiunto.
  if (request.method !== 'POST') return json({ ok: false, errore: 'metodo' }, 405);
  let b;
  try { b = await request.json(); } catch { return json({ ok: false, errore: 'modulo' }, 400); }
  const email = String(b.email || '').trim().toLowerCase();
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) || email.length > 254) return json({ ok: false, errore: 'email' }, 400);
  let sezioni = [...new Set([].concat(b.giochi || []).map(String).filter((x) => SEZIONI.includes(x) || x === 'tutto'))];
  if (sezioni.includes('tutto') || SEZIONI.every((x) => sezioni.includes(x))) sezioni = ['tutto', ...SEZIONI];
  if (!sezioni.length) return json({ ok: false, errore: 'sezione' }, 400);
  if (env.DB) {
    await env.DB.prepare(SCHEMA).run();
    const r = await env.DB.prepare('SELECT lingua FROM iscritti WHERE email = ? LIMIT 1').bind(email).first();
    if (r) {
      // si toccano solo le sezioni; le righe dei singoli giochi (contatori della lista d'attesa) restano
      const tutte = ['tutto', ...SEZIONI];
      const del = env.DB.prepare('DELETE FROM iscritti WHERE email = ? AND interesse = ?');
      const ins = env.DB.prepare('INSERT OR IGNORE INTO iscritti (email, interesse, lingua) VALUES (?, ?, ?)');
      await env.DB.batch([...tutte.filter((x) => !sezioni.includes(x)).map((x) => del.bind(email, x)), ...sezioni.map((x) => ins.bind(email, x, r.lingua || 'it'))]);
    }
  }
  if (env.BREVO_API_KEY) {
    const api = (path, init = {}) => fetch('https://api.brevo.com/v3' + path, { ...init, headers: { 'api-key': env.BREVO_API_KEY, 'Content-Type': 'application/json', Accept: 'application/json' } });
    ctx.waitUntil((async () => {
      const cur = await api('/contacts/' + encodeURIComponent(email));
      if (!cur.ok) return; // non è un contatto: niente da aggiornare
      const c = await cur.json();
      if (c.emailBlacklisted) return; // disiscritto: non lo si riattiva da qui
      const r = await api('/contacts/' + encodeURIComponent(email), { method: 'PUT', body: JSON.stringify({ attributes: { INTERESSI: sezioni.join(', ') } }) });
      if (!r.ok) console.error('brevo preferenze', r.status);
    })().catch((e) => console.error('brevo preferenze', e && e.message)));
  }
  return json({ ok: true });
}

async function accesso(request, env) {
  // «Sei già iscritto?»: sblocca i download se l'email è già in lista, senza nuova iscrizione né email
  if (request.method !== 'POST') return json({ ok: false, errore: 'metodo' }, 405);
  if (!env.DB) return json({ ok: false, errore: 'database' }, 503);
  let b;
  try { b = await request.json(); } catch { return json({ ok: false, errore: 'modulo' }, 400); }
  const email = String(b.email || '').trim().toLowerCase();
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) || email.length > 254) return json({ ok: false, errore: 'email' }, 400);
  await env.DB.prepare(SCHEMA).run();
  const r = await env.DB.prepare('SELECT 1 FROM iscritti WHERE email = ? LIMIT 1').bind(email).first();
  return r ? json({ ok: true }) : json({ ok: false, errore: 'nontrovata' }, 404);
}

async function esporta(url, env) {
  // Scarica tutte le iscrizioni in CSV: /admin/iscritti.csv?chiave=ADMIN_KEY
  const key = (env.ADMIN_KEY || '').trim();
  if (!key || url.searchParams.get('chiave') !== key) return new Response('Non autorizzato', { status: 401 });
  if (!env.DB) return new Response('Database non collegato', { status: 503 });
  await env.DB.prepare(SCHEMA).run();
  const { results } = await env.DB.prepare('SELECT email, interesse, lingua, creato FROM iscritti ORDER BY creato').all();
  const esc = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`;
  const csv = ['email,interesse,lingua,creato', ...results.map((r) => [r.email, r.interesse, r.lingua, r.creato].map(esc).join(','))].join('\n');
  return new Response('\ufeff' + csv, {
    headers: { 'Content-Type': 'text/csv; charset=utf-8', 'Content-Disposition': 'attachment; filename="iscritti-dreamspace.csv"', 'Cache-Control': 'no-store' },
  });
}

// ---------- Contatore dei download ----------
// Anonimo: per ogni file e giorno salva solo un numero (niente IP, email o cookie).
const SCHEMA_SCARICAMENTI = `CREATE TABLE IF NOT EXISTS scaricamenti (
  giorno TEXT NOT NULL,
  file TEXT NOT NULL,
  n INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (giorno, file)
)`;

function daContare(request, url, asset) {
  if (request.method !== 'GET' || (asset.status !== 200 && asset.status !== 206)) return false;
  if (!/^\/files\/.+\.(pdf|zip|epub)$/i.test(url.pathname)) return false;
  // i lettori PDF chiedono il file a pezzi: conta solo il primo
  const pezzo = request.headers.get('Range');
  if (pezzo && !/^bytes=0-/.test(pezzo)) return false;
  // motori di ricerca, anteprime dei social e strumenti automatici non sono lettori
  const ua = request.headers.get('User-Agent') || '';
  return !!ua && !/bot|crawl|spider|slurp|preview|facebookexternalhit|meta-external|whatsapp|curl|wget|python|headless/i.test(ua);
}

async function contaScaricamento(env, file) {
  const giorno = new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Rome' }).format(new Date());
  await env.DB.prepare(SCHEMA_SCARICAMENTI).run();
  await env.DB.prepare('INSERT INTO scaricamenti (giorno, file, n) VALUES (?, ?, 1) ON CONFLICT (giorno, file) DO UPDATE SET n = n + 1').bind(giorno, file).run();
}

async function scaricamenti(url, env) {
  // Tabella dei download: /admin/scaricamenti?chiave=ADMIN_KEY
  const key = (env.ADMIN_KEY || '').trim();
  if (!key || url.searchParams.get('chiave') !== key) return new Response('Non autorizzato', { status: 401 });
  if (!env.DB) return new Response('Database non collegato', { status: 503 });
  await env.DB.prepare(SCHEMA_SCARICAMENTI).run();
  const { results } = await env.DB.prepare('SELECT giorno, file, n FROM scaricamenti ORDER BY giorno DESC, file').all();
  const esc = (v) => String(v).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
  const tot = {};
  for (const r of results) tot[r.file] = (tot[r.file] || 0) + r.n;
  const riga = (c) => `<tr>${c.map((x) => `<td>${esc(x)}</td>`).join('')}</tr>`;
  return new Response(`<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex"><title>Download</title><style>body{font:16px system-ui;margin:2rem;max-width:48rem}td,th{padding:.35rem .8rem .35rem 0;text-align:left;border-bottom:1px solid #ddd}</style><h1>Download</h1><h2>Totale per file</h2><table>${Object.entries(tot).sort((a, b) => b[1] - a[1]).map(riga).join('') || riga(['Ancora nessun download'])}</table><h2>Giorno per giorno</h2><table>${results.map((r) => riga([r.giorno, r.file, r.n])).join('')}</table></html>`, {
    headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow', 'Referrer-Policy': 'no-referrer' },
  });
}

// ---------- Brevo (newsletter e mail automatiche) ----------
// Segreto: BREVO_API_KEY. Variabili: BREVO_LISTA_IT, BREVO_LISTA_EN (id delle liste), BREVO_DOI_IT, BREVO_DOI_EN (id dei modelli di conferma).
// Se manca il segreto, il Worker salva solo nel database come prima.
async function brevo(env, { email, giochi, lingua, invito = '', modelloId = 0 }) {
  const api = (path, init = {}) => fetch('https://api.brevo.com/v3' + path, { ...init, headers: { 'api-key': env.BREVO_API_KEY, 'Content-Type': 'application/json', Accept: 'application/json', ...(init.headers || {}) } });
  const L = lingua === 'en' ? 'EN' : 'IT';
  // invito: un modello di conferma dedicato (es. «play24» → BREVO_DOI_PLAY24 per i contatti di Modena Play 2024); se non esiste si usa quello normale
  const lista = Number(env['BREVO_LISTA_' + L]), modello = modelloId || Number((invito && env['BREVO_DOI_' + invito.toUpperCase()]) || env['BREVO_DOI_' + L]);
  if (!lista || !modello) return;
  const dominio = env.DOMINIO || 'dreamspaceltd.com';
  const interessi = giochi.join(', ');
  const res = await api('/contacts/doubleOptinConfirmation', {
    method: 'POST',
    body: JSON.stringify({
      email, includeListIds: [lista], templateId: modello,
      redirectionUrl: `https://${dominio}/${L === 'EN' ? 'en/welcome' : 'it/benvenuto'}/`, // pagina di benvenuto NHR al posto della mail di benvenuto
      attributes: { LINGUA: L, INTERESSI: interessi },
    }),
  });
  if (res.ok) return;
  // contatto già presente: non si riscrive nella lista (potrebbe essersi disiscritto), ma si aggiungono i nuovi interessi
  const err = await res.json().catch(() => ({}));
  if (err.code !== 'invalid_parameter' && err.code !== 'duplicate_parameter') throw new Error(`doppio opt-in ${res.status} ${err.code || ''}`);
  const cur = await api('/contacts/' + encodeURIComponent(email));
  if (!cur.ok) return;
  const c = await cur.json();
  const union = [...new Set(String(c.attributes?.INTERESSI || '').split(',').map((x) => x.trim()).filter(Boolean).concat(giochi))].join(', ');
  await api('/contacts/' + encodeURIComponent(email), { method: 'PUT', body: JSON.stringify({ attributes: { INTERESSI: union } }) });
}

// Un solo promemoria per persona, 7 giorni dopo l'iscrizione (la prima email), con un nuovo link di conferma.
// Chi si è iscritto prima del 31/12/2026 lo riceve al primo giro, il 3 gennaio.
// Modelli: BREVO_PROMEMORIA_IT e BREVO_PROMEMORIA_EN. Chi ha confermato (o si è disiscritto) è già un contatto Brevo e non riceve nulla.
const SCHEMA_PROMEMORIA = `CREATE TABLE IF NOT EXISTS promemoria (
  email TEXT PRIMARY KEY,
  esito TEXT NOT NULL,
  creato TEXT NOT NULL DEFAULT (datetime('now'))
)`;

async function promemoria(env) {
  if (!env.DB || !env.BREVO_API_KEY) return;
  await env.DB.batch([env.DB.prepare(SCHEMA), env.DB.prepare(SCHEMA_PROMEMORIA)]);
  // al massimo 20 per volta, per restare nei limiti del piano gratuito di Cloudflare
  const { results } = await env.DB.prepare(`SELECT email, MAX(lingua) AS lingua, GROUP_CONCAT(interesse) AS interessi FROM iscritti
    WHERE email NOT IN (SELECT email FROM promemoria) GROUP BY email HAVING MAX(creato) <= datetime('now', '-7 days') OR MAX(creato) < '2026-12-31' ORDER BY MIN(creato) LIMIT 20`).all();
  for (const { email, lingua, interessi } of results) {
    try {
      const modelloId = Number(env['BREVO_PROMEMORIA_' + (lingua === 'en' ? 'EN' : 'IT')]);
      if (!modelloId) continue;
      const c = await fetch('https://api.brevo.com/v3/contacts/' + encodeURIComponent(email), { headers: { 'api-key': env.BREVO_API_KEY, Accept: 'application/json' } });
      if (!c.ok && c.status !== 404) continue; // Brevo non risponde: si riprova il giorno dopo
      // si segna prima di spedire: meglio un promemoria perso che due alla stessa persona
      await env.DB.prepare('INSERT INTO promemoria (email, esito) VALUES (?, ?)').bind(email, c.ok ? 'confermato' : 'inviato').run();
      if (c.ok) continue;
      const giochi = String(interessi).split(',').filter((x) => SEZIONI.includes(x) || x === 'tutto');
      await brevo(env, { email, giochi, lingua, modelloId });
    } catch (e) {
      console.error('promemoria', e && e.message);
    }
  }
}
