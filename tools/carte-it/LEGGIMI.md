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

## Carte nuove dai PDF del graphic designer (dicembre 2026)

Le carte ITEM e le reliquie ora arrivano come PDF con il testo vero (caratteri DePixel-Breit e 8-bit-Arcade-In
incorporati). `da-pdf/` le trasforma direttamente:
- `map.py`: quale PDF corrisponde a quale carta del sito (`BASE` = cartella dello zip estratto);
- `render.py`: crea l'immagine inglese (840×1172, il doppio di 420×586) e una copia senza testo;
- `it.py`: sulla copia senza testo riscrive il nome italiano (`nomi.json`) e il testo italiano (`testi.json`) con gli
  stessi caratteri, riusando le icone della carta. Prima va estratto il font dai PDF in `/tmp/ce` (vedi l'inizio del file).
Gli alleati non erano nello zip: restano le carte vecchie, fatte con `run.py` e `titoli.py`.

## Rifilo

I PDF hanno 5 mm di abbondanza per lato. Dopo aver creato le carte (840×1172) lancia `rifila.py`: sul sito vanno solo le carte finite, 706×1012 (44×63 mm).
