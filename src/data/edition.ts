/* ---------- Due edizioni dello stesso sito ----------
 *
 * EDIZIONE PRIVATA (predefinita): mostra tutto, come lo studio di lavoro. È quella che si costruisce con
 *   `npm run build` e che resta protetta da password sul sottodominio privato.
 * EDIZIONE PUBBLICA: si costruisce con `npm run build:pubblica`. Ogni gioco, avventura o romanzo
 *   decide da sé cosa mostrare con il campo «pubblico» del suo file JSON:
 *
 *   "pubblico": {
 *     "stato": "aperto" | "in-lavorazione" | "nascosto",   // senza campo: in lavorazione
 *     "apre": "2026-12-21",          // facoltativo: da questo giorno (ora italiana) la pagina si apre da sola
 *     "nascondi": ["howToPlay", "enemiesShow", "itemsShow.relics"],   // parti della pagina da non pubblicare ancora
 *     "carte": ["Pixel, Dreamspace Assistant"]                        // solo queste carte ITEM (Marsylvania)
 *   }
 *
 *   e ogni capitolo di un romanzo può avere "apre": "2027-01-08" per uscire da solo quel giorno,
 *   oppure "soloAnnuncio": true per restare annunciato (copertina e titolo, «In arrivo») finché non lo si toglie.
 *
 * Quello che non è aperto non finisce proprio nell'edizione pubblica: niente pagina, niente testi, niente PDF.
 * Al suo posto c'è la copertina sfocata con la scritta IN LAVORAZIONE e il modulo per essere avvisati.
 */

export interface Uscita {
  stato?: 'aperto' | 'in-lavorazione' | 'nascosto';
  apre?: string;
  nascondi?: string[];
  carte?: string[];
}

const env = (k: string) => (typeof process !== 'undefined' ? process.env[k] : undefined);

export const PUBBLICA = env('EDIZIONE') === 'pubblica';
/** la data «di oggi» in Italia; OGGI=2026-12-17 permette di vedere in anteprima il sito di un altro giorno */
export const OGGI = env('OGGI') || new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Rome' }).format(new Date());

const uscito = (d?: string) => !!d && d <= OGGI;

/** la pagina è visibile in questa edizione? */
export const aperto = (x?: { pubblico?: Uscita } | null) =>
  !PUBBLICA || (!!x?.pubblico && (x.pubblico.stato === 'aperto' || uscito(x.pubblico.apre)));
/** in lavorazione: si vede la copertina sfocata con l'iscrizione */
export const inLavorazione = (x?: { pubblico?: Uscita } | null) => !aperto(x) && x?.pubblico?.stato !== 'nascosto';
/** data di apertura annunciata (solo se è nel futuro) */
export const apreIl = (x?: { pubblico?: Uscita } | null) => (PUBBLICA && x?.pubblico?.apre && !uscito(x.pubblico.apre) ? x.pubblico.apre : undefined);
export const dataBreve = (d: string, lang: 'it' | 'en') =>
  new Date(d + 'T12:00:00').toLocaleDateString(lang === 'it' ? 'it-IT' : 'en-GB', { day: 'numeric', month: 'long' });

type Raw = Record<string, any>;
/** sul sito pubblico il capitolo è solo annunciato: «solo annuncio» spuntato, oppure data d'uscita nel futuro */
const capitoloChiuso = (c: Raw) => !!c.soloAnnuncio || (!!c.apre && !uscito(c.apre));
const VUOTO = { it: '', en: '' };

/** campi che servono alla copertina «in lavorazione»: tutto il resto non entra nell'edizione pubblica */
const CARD = ['order', 'slug', 'kind', 'title', 'titleEn', 'image', 'imageAlt', 'cardImage', 'cardAlt', 'cardMeta', 'tag', 'short',
  'status', 'players', 'minutes', 'age', 'waiting', 'waitingWho', 'cover', 'coverAlt', 'series', 'text', 'game', 'skin', 'pubblico', 'draft'];

function togli(x: Raw, path: string) {
  const parts = path.split('.');
  let o: Raw | undefined = x;
  for (const p of parts.slice(0, -1)) o = o?.[p];
  if (o && typeof o === 'object') delete o[parts[parts.length - 1]];
}

/** prepara un contenuto per l'edizione in costruzione */
export function perEdizione(x: Raw): Raw {
  if (!PUBBLICA) return x;
  const y: Raw = structuredClone(x);
  if (!aperto(y)) {
    const card: Raw = Object.fromEntries(Object.entries(y).filter(([k]) => CARD.includes(k)));
    // dei romanzi chiusi restano solo i titoli dei capitoli
    if (Array.isArray(y.chapters)) card.chapters = y.chapters.map((c: Raw) => ({ slug: c.slug, label: c.label, title: c.title, narrator: c.narrator ?? VUOTO, intro: VUOTO, pdf: VUOTO, text: VUOTO }));
    return card;
  }
  for (const k of y.pubblico?.nascondi ?? []) togli(y, k);
  const carte: string[] | undefined = y.pubblico?.carte;
  if (carte?.length && y.itemsShow?.categories) {
    y.itemsShow.categories = y.itemsShow.categories
      .map((c: Raw) => ({ ...c, cards: (c.cards ?? []).filter((k: Raw) => carte.includes(k.name)) }))
      .filter((c: Raw) => c.cards.length);
  }
  // capitoli non ancora usciti (data futura o «solo annuncio»): restano annunciati con copertina e titolo,
  // senza presentazione, testo né PDF
  if (Array.isArray(y.chapters)) y.chapters = y.chapters.map((c: Raw) => (capitoloChiuso(c) ? { ...c, narrator: VUOTO, intro: VUOTO, text: VUOTO, pdf: VUOTO, annunciato: true } : c));
  return y;
}
