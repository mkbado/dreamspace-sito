// Piccoli aiuti per le schede tecniche dei Dreamspacer (Marsylvania)
export const statKeys = ['life', 'attack', 'defense', 'mana', 'speed'] as const;
export type StatKey = (typeof statKeys)[number];

export const statLabel: Record<StatKey, { it: string; en: string }> = {
  life: { it: 'Vita', en: 'Life' },
  attack: { it: 'Attacco', en: 'Attack' },
  defense: { it: 'Difesa', en: 'Defense' },
  mana: { it: 'Mana', en: 'Mana' },
  speed: { it: 'Velocità', en: 'Speed' },
};

export const typeLabel: Record<string, { it: string; en: string }> = {
  weapon: { it: 'Arma', en: 'Weapon' },
  armor: { it: 'Armatura', en: 'Armor' },
  spell: { it: 'Incantesimo', en: 'Spell' },
  equip: { it: 'Equipaggiamento', en: 'Equip' },
  other: { it: 'Altro', en: 'Other' },
  ally: { it: 'Alleato', en: 'Ally' },
};

const ICON = '/img/marsylvania/icons/';
const tokens: Record<string, StatKey> = { life: 'life', atk: 'attack', attack: 'attack', def: 'defense', defense: 'defense', mana: 'mana', speed: 'speed' };
const foes: Record<string, { it: string; en: string }> = { human: { it: 'Umano', en: 'Human' }, animal: { it: 'Animale', en: 'Animal' }, robot: { it: 'Androide', en: 'Android' }, werewolf: { it: 'Mannaro', en: 'Werewolf' }, vampire: { it: 'Vampiro', en: 'Vampire' } };
const dieLabel = { it: 'dado', en: 'die' };

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

/** Testo con {life} {atk} {def} {mana} {speed} {die} trasformati in icone pixel */
export function withIcons(text: string, lang: 'it' | 'en'): string {
  // l'icona resta attaccata alla punteggiatura che la segue (niente «:» o «,» da soli a inizio riga)
  return iconsRaw(text, lang).replace(/(<img class="ds-ico"[^>]*>)([:;,.!?)]+)/g, '<span class="ds-nowrap">$1$2</span>');
}
function iconsRaw(text: string, lang: 'it' | 'en'): string {
  return esc(text || '').replace(/\{(\w+)\}/g, (m, k) => {
    const kl = k.toLowerCase();
    if (kl === 'skull') return `<img class="ds-ico" src="${ICON}skull.png" alt="${lang === 'it' ? 'teschio' : 'skull'}" title="${lang === 'it' ? 'teschio' : 'skull'}" width="20" height="20">`;
    if (foes[kl]) return `<img class="ds-ico" src="/img/marsylvania/enemies/enemy-${kl}.png" alt="${foes[kl][lang]}" title="${foes[kl][lang]}" width="20" height="20">`;
    if (k.toLowerCase() === 'die') return `<img class="ds-ico" src="${ICON}die.png" alt="${dieLabel[lang]}" title="${dieLabel[lang]}" width="20" height="20">`;
    const key = tokens[k.toLowerCase()];
    if (!key) return m;
    const label = statLabel[key][lang];
    return `<img class="ds-ico" src="${ICON}${key}.png" alt="${label}" title="${label}" width="20" height="20">`;
  });
}

export const statIcon = (k: StatKey) => `${ICON}${k}.png`;
export const typeIcon = (t?: string) => `${ICON}${t && typeLabel[t] && t !== 'other' ? t : 'equip'}.png`;
export const nameOf = (n: string | { it: string; en: string }, lang: 'it' | 'en') => (typeof n === 'string' ? n : n[lang] || n.it);
export const slugOf = (name: string) => name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
