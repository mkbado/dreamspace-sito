# Carte ITEM di Marsylvania in italiano

Le carte originali sono in inglese (`public/img/marsylvania/carte/<nome>.webp`). Questi script creano la versione
italiana `<nome>-it.webp`: cancellano il testo del riquadro in basso e lo riscrivono con le lettere prese dalle carte
stesse (stesso carattere pixel), rimettendo le icone originali.

- `testi.json`: il testo italiano di ogni carta. `{0}`, `{1}`… sono le icone della carta nell'ordine in cui compaiono;
  `!` all'inizio = riga in grassetto (COSTO); `|` = a capo forzato. `sub` cambia il sottotitolo sotto il nome.
- `harvest.py` raccoglie le lettere dalle carte (crea `/tmp/itc/glyphs.pkl`), `run.py` genera le carte in `/tmp/itc/out`.
  Gli script cercano i file in `/tmp/itc`: copiali lì prima di usarli.

Il sito usa da solo la versione `-it` nella pagina italiana, se il file esiste.

## Nomi delle carte

`titoli.py` cancella il nome inglese in cima alla carta e scrive quello italiano preso da `nomi.json`, con il
carattere Dreamspace Display del sito (ingrassato di un pixel) nello stesso azzurro. Va lanciato dopo `run.py`,
partendo dalle carte `-it` senza nome tradotto: `python3 titoli.py public/img/marsylvania/carte <cartella delle -it>`.
Le carte con il sottotitolo (ATTACCO, CURA…) tengono il nome su una riga sola.
Gli stessi nomi sono in `nameIt` e nell'`alt` italiano delle carte in `src/content/games/marsylvania.json`.
