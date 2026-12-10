// Le tre sezioni che si possono seguire. Il gioco preciso da cui arriva l'iscrizione
// (card, pagina, PDF) viaggia a parte come «fonte» e serve solo ai contatori.
import { games, rpgs, settings, oneshots, novels } from './catalog';
export const CATEGORIE = ['giochi-da-tavolo', 'giochi-di-ruolo', 'romanzi'] as const;
export type Categoria = (typeof CATEGORIE)[number];
export const catLabel: Record<Categoria, { it: string; en: string }> = {
  'giochi-da-tavolo': { it: 'Giochi da tavolo', en: 'Board games' },
  'giochi-di-ruolo': { it: 'Giochi di ruolo', en: 'Roleplaying games' },
  romanzi: { it: 'Romanzi', en: 'Novels' },
};
/** sezione di un titolo del catalogo (o «one-shot») */
export function catOf(slug: string): Categoria | '' {
  if (games.some((g) => g.slug === slug)) return 'giochi-da-tavolo';
  if (slug === 'one-shot' || [...rpgs, ...settings, ...oneshots].some((g) => g.slug === slug)) return 'giochi-di-ruolo';
  if (novels.some((n) => n.slug === slug)) return 'romanzi';
  return '';
}
