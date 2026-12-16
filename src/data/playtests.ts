import { games, rpgs, settings, oneshots, type Playtest } from './catalog';
import { aperto } from './edition';
import { itemPath } from './paths';
import { sections, type Lang } from '../i18n/ui';

// Le schede in lavorazione perdono i dettagli nell'edizione pubblica.
// Per i ringraziamenti recuperiamo solo nomi e un ricordo per titolo a catalogo.
const sources = import.meta.glob<{ slug: string; playtest?: Playtest }>(
  '../content/{games,rpgs,worlds,oneshots}/*.json', { eager: true, import: 'default' }
);
const sessions = new Map(Object.values(sources).map(source => [source.slug, source.playtest]));
type Item = (typeof games | typeof rpgs | typeof settings | typeof oneshots)[number];

export const tables = [...games, ...rpgs, ...settings, ...oneshots].flatMap(game => {
  const session = aperto(game) ? game.playtest : sessions.get(game.slug);
  if (!session?.testers?.length) return [];
  const names = [...new Set(session.testers.map(name => name.trim()).filter(Boolean))];
  return [{ game, names, story: session.moments?.[0] ?? session.text }];
});

export const testers = new Set(tables.flatMap(table => table.names));
const mission = tables.find(table => table.game.slug === 'marsylvania');
if (mission) mission.names = [...testers].sort((a, b) => a.localeCompare(b, 'it'));

export function tablePath(lang: Lang, game: Item) {
  if (aperto(game)) return itemPath(lang, game);
  const section = game.kind === 'game' ? sections[lang].games : sections[lang].rpg;
  return `/${lang}/${section}/`;
}
