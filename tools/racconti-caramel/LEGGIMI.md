# Racconti · Capitolo 2: Lord Caramel e l'ultimo molo di Candyloon

Script usati per le immagini e i PDF del capitolo (lavorano in /home/claude/work/…: copia lì i file prima di usarli).

- `robot.py`: il soldato dell'Impero di Ferro, ricavato dal Soldato dell'Alleanza (SVG 100×100): placche rosso ruggine,
  visore e luci arancio, faro sul petto, antenna, baionetta. Scrive anche `Soldato_dell_Impero_di_Ferro.svg`.
- `banner.py`: l'illustrazione larga `public/img/racconti/caramel/soldato.webp` (cornice a pixel come quelle di Giraf, in rosa).
- `build_card.py` + `compose.py`: la carta Spada Zuccherata dal PDF del grafico (`Sugar_Sword.pdf`). Il testo era sbagliato
  («when you defeat an enemy» e «LIFE» al posto dell'icona): ora è «Recover 1 ♥ when you deal damage» /
  «Recupera 1 ♥ quando infliggi danni», come nel foglio delle statistiche. Parole, cuore e lettere del titolo sono presi
  dalle carte già fatte (stesso carattere e stessa scala); la Z di ZUCCHERATA è costruita con pezzi della T e della S.
- `cover.py`: copertine IT/EN del capitolo, con l'intestazione della copertina di Prof Giraf.
- `make_pdf.py`: i due PDF (copertina + testo, stesso formato di quelli di Giraf), dal testo in Markdown.

Sul sito pubblico il capitolo ha `"soloAnnuncio": true`: si vedono solo copertina, titolo e «In arrivo».
Per pubblicarlo basta togliere la spunta nel pannello (o impostare la data in «Esce sul sito pubblico il giorno»).
