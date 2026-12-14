# Carte ITEM di Marsylvania in italiano

Le carte originali sono in inglese (`public/img/marsylvania/carte/<nome>.webp`). Questi script creano la versione
italiana `<nome>-it.webp`: cancellano il testo del riquadro in basso e lo riscrivono con le lettere prese dalle carte
stesse (stesso carattere pixel), rimettendo le icone originali. I nomi delle carte restano in inglese.

- `testi.json`: il testo italiano di ogni carta. `{0}`, `{1}`… sono le icone della carta nell'ordine in cui compaiono;
  `!` all'inizio = riga in grassetto (COSTO); `|` = a capo forzato. `sub` cambia il sottotitolo sotto il nome.
- `harvest.py` raccoglie le lettere dalle carte (crea `/tmp/itc/glyphs.pkl`), `run.py` genera le carte in `/tmp/itc/out`.
  Gli script cercano i file in `/tmp/itc`: copiali lì prima di usarli.

Il sito usa da solo la versione `-it` nella pagina italiana, se il file esiste.
