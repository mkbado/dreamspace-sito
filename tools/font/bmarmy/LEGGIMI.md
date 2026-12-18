# BM army con le lettere accentate

`src/fonts/BMarmy.woff2` è BM army (BitmapMania) con in più, disegnate sulla stessa griglia di pixel:
à è é ì í ò ó ù ú À È É Ì Í Ò Ó Ù Ú, ’ ‘ “ ”, – —, …, ·, « ».

Per rigenerarlo dal file originale `BMarmy.TTF`:

    pip install fonttools brotli
    python3 tools/font/bmarmy/aggiungi-accenti.py percorso/BMarmy.TTF src/fonts/BMarmy.woff2

Le minuscole usano il disegno delle maiuscole: tutto quello che è scritto in BM army esce in maiuscolo.

I testi usano DePixel (ingoFonts): `DePixelKlein.woff2` per il normale, `DePixelHalbfett.woff2` per il grassetto.
