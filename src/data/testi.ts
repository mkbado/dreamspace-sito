// Testi scritti nel codice (pulsanti, titoletti, avvisi…) modificabili dal pannello: «Testi delle pagine».
// La chiave è il testo italiano originale (o ui:<nome> per le voci fisse): se nel pannello è stato cambiato, vince quello.
import raw from '../content/testi.json';
type Voce = { chiave: string; it: string; en: string };
const map = new Map<string, Voce>((raw.voci as Voce[]).map((v) => [v.chiave, v]));
export const img = raw.immagini as Record<string, string>;
export const makeL = (lang: 'it' | 'en') => (it: string, en: string) => {
  const v = map.get(it);
  return (v && v[lang]) || (lang === 'it' ? it : en);
};
export const uiText = (key: string, lang: 'it' | 'en') => map.get('ui:' + key)?.[lang] || undefined;
