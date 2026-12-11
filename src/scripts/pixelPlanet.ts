// Marsylvania in pixel art, disegnato da codice: metà deserto al sole e metà notte eterna,
// con le tappe della missione sulla superficie. Si disegna a bassa risoluzione e si ingrandisce
// con image-rendering: pixelated, così anche la rotazione resta «a pixel».

export type Landmark = 'portal' | 'desert' | 'boss' | 'rocks' | 'dark' | 'fortress';

// piccole icone pixel: ogni carattere è un colore della tavolozza, «.» è trasparente
const PAL: Record<string, string> = {
  k: '#0a0d24', t: '#2fc4b2', T: '#9ff3e6', g: '#3fa34d', G: '#7fd36b', y: '#f2c230', Y: '#fff1a8',
  o: '#c2652f', O: '#e8913f', b: '#5b4a3a', p: '#5b3f9e', P: '#8a5cd8', r: '#d9442b', w: '#fff4dc',
  s: '#2a2457', S: '#463f86', d: '#1c183d',
};
const ICONS: Record<Landmark, string[]> = {
  portal: [
    '...kkkkk...',
    '..kttttTk..',
    '.ktTkkkttk.',
    'ktTk...kttk',
    'ktk.....ktk',
    'ktk..T..ktk',
    'ktk.....ktk',
    'kttk...kttk',
    '.kttkkkttk.',
    '..kkkkkkk..',
    'kkkkkkkkkkk',
  ],
  desert: [
    '....kk.......',
    '...kGgk......',
    '.k.kGgk......',
    'kgkkGgk..kk..',
    'kgggGgk.kOOk.',
    '.kkkGgkkOooOk',
    '...kGgkkoOOok',
    'kkkkkkkkkkkkk',
  ],
  boss: [
    '.....kyk.....',
    '....kyYyk....',
    '....kkkkk....',
    '...kyyyyyk...',
    '...kyrkryk...',
    '..kkkkkkkkk..',
    '..kyyyyyyyk..',
    '.kkkkkkkkkkk.',
    '.kyyykkkyyyk.',
    'kkkkkkkkkkkkk',
  ],
  rocks: [
    '...kk.......kk...',
    '..kOOk.....kOOk..',
    '..kOok....kOOok..',
    '.kOOok....kOook..',
    '.kOook...kOOoook.',
    '.kOoook..kOoook..',
    'kOOoook..kOooook.',
    'kOoooook.kOoooook',
    'kkkkkkkkkkkkkkkkk',
  ],
  dark: [
    '..k.....k...k..',
    '.kpk...kpk.kpk.',
    '..kpk.kpk...kpk',
    '...kpkpk...kpk.',
    '....kppk..kpk..',
    '.....kpk.kpk...',
    '.....kpk.kpk...',
    'kkkkkkkkkkkkkkk',
  ],
  fortress: [
    'k.k.......k.k',
    'kPk.k.k.k.kPk',
    'kPkkPkPkPkkPk',
    'kPPPPPPPPPPPk',
    'kPPPPkrkPPPPk',
    'kPkPPkrkPPkPk',
    'kPPPPkrkPPPPk',
    'kkkkkkkkkkkkk',
  ],
};

export interface PlanetOpts { R: number; stops: { kind: Landmark; angle: number }[]; seed?: number; scale?: number }

// rumore deterministico
function rng(seed: number) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

/**
 * Disegna il pianeta (con luce già «cotta»: il sole sta in alto nel sistema del pianeta,
 * quindi l'angolo 0 è mezzogiorno e 180° è mezzanotte) e le tappe sulla circonferenza.
 * Restituisce una tela quadrata da ruotare attorno al centro.
 */
export function makePlanet({ R, stops, seed = 7, scale = 3 }: PlanetOpts): HTMLCanvasElement {
  const pad = 34, S = 2 * (R + pad);
  const cv = document.createElement('canvas'); cv.width = cv.height = S;
  const x = cv.getContext('2d')!;
  const img = x.createImageData(S, S), d = img.data;
  const rand = rng(seed);
  // crateri e dune
  const craters = Array.from({ length: 26 }, () => ({ a: rand() * Math.PI * 2, r: rand() * R * 0.85, s: 2 + rand() * 7 }));
  const hex = (h: string) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  const C = {
    day: hex('#e8913f'), dayHi: hex('#f4b45e'), dayLo: hex('#c2652f'), dayRim: hex('#ffd27a'),
    night: hex('#2a2457'), nightHi: hex('#3b3478'), nightLo: hex('#1c183d'), nightRim: hex('#8a5cd8'),
  };
  const c0 = S / 2;
  for (let py = 0; py < S; py++) for (let px = 0; px < S; px++) {
    const dx = px + 0.5 - c0, dy = py + 0.5 - c0, r = Math.hypot(dx, dy);
    if (r > R) continue;
    // luce: il sole è «sopra» (verso -y): lit = coseno dell'angolo dalla verticale
    const lit = -dy / r || 0;
    const shade = lit + ((px * 7 + py * 13) % 5 - 2) * 0.035; // retinatura sul terminatore
    const day = shade > 0;
    let col = day ? C.day : C.night;
    // dune a strisce nel giorno, nebbia viola di notte
    const band = Math.sin(dx * 0.21 + Math.sin(dy * 0.13 + dx * 0.05) * 2.2) * Math.sin(dy * 0.17 + 1.3);
    if (band > 0.55) col = day ? C.dayHi : C.nightHi;
    else if (band < -0.72) col = day ? C.dayLo : C.nightLo;
    for (const k of craters) {
      const cx = Math.cos(k.a) * k.r, cy = Math.sin(k.a) * k.r, cr = Math.hypot(dx - cx, dy - cy);
      if (cr < k.s) { col = day ? C.dayLo : C.nightLo; if (cr > k.s - 1.2 && dx - cx < 0) col = day ? C.dayHi : C.nightHi; }
    }
    if (r > R - 1.5) col = day ? C.dayRim : C.nightRim;
    else if (r > R - 3.5 && !day) col = C.nightLo;
    const i = (py * S + px) * 4; d[i] = col[0]; d[i + 1] = col[1]; d[i + 2] = col[2]; d[i + 3] = 255;
  }
  x.putImageData(img, 0, 0);
  // tappe sulla circonferenza, «in piedi» verso l'esterno
  for (const st of stops) {
    const rows = ICONS[st.kind]; const h = rows.length, w = rows[0].length;
    x.save();
    x.translate(c0, c0); x.rotate((st.angle * Math.PI) / 180); x.translate(-Math.floor((w * scale) / 2), -R - h * scale + scale);
    rows.forEach((row, yy) => [...row].forEach((ch, xx) => { if (ch !== '.') { x.fillStyle = PAL[ch]; x.fillRect(xx * scale, yy * scale, scale, scale); } }));
    x.restore();
  }
  return cv;
}

/** Navicella pixel (punta verso l'alto), su una tela piccola da ruotare */
export function makeShip(scale = 1): HTMLCanvasElement {
  const SHIP = ['.....k.....', '....kOk....', '...kOwOk...', '...kwtwk...', '..kwwtwwk..', '..kwwwwwk..', '.kwwwwwwwk.', 'kOkwwwwwkOk', 'kOkkwwwkkOk', 'kk.kOOOk.kk', '....yOy....', '.....y.....'];
  const cv = document.createElement('canvas'); cv.width = 11 * scale; cv.height = SHIP.length * scale;
  const x = cv.getContext('2d')!;
  SHIP.forEach((row, yy) => [...row].forEach((ch, xx) => { if (ch !== '.') { x.fillStyle = PAL[ch]; x.fillRect(xx * scale, yy * scale, scale, scale); } }));
  return cv;
}

/** Stelle fisse su una tela bassa risoluzione */
export function stars(w: number, h: number, n: number, seed = 3) {
  const rand = rng(seed);
  return Array.from({ length: n }, () => ({ x: Math.floor(rand() * w), y: Math.floor(rand() * h), c: rand() < 0.15 ? '#2fc4b2' : rand() < 0.3 ? '#f2c230' : '#fff4dc', tw: rand() * 6 }));
}

/** Sole pixel (cerchio pieno con raggi a croce) */
export function drawSun(x: CanvasRenderingContext2D, cx: number, cy: number, r: number, t = 0) {
  x.fillStyle = '#ffd27a';
  for (let yy = -r - 3; yy <= r + 3; yy++) for (let xx = -r - 3; xx <= r + 3; xx++) {
    const q = Math.hypot(xx, yy);
    if (q <= r) { x.fillStyle = q > r - 1.5 ? '#f2c230' : '#fff1a8'; x.fillRect(Math.round(cx + xx), Math.round(cy + yy), 1, 1); }
  }
  x.fillStyle = '#f2c230';
  const k = (Math.floor(t * 2) % 2) + r + 2;
  for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) x.fillRect(Math.round(cx + a * k), Math.round(cy + b * k), 1, 1);
}
