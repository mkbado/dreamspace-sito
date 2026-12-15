# Schede dei Dreamspacer (dai PDF del graphic designer)

Script usati per rifare le schede LV 1 in inglese e italiano partendo dai PDF del grafico.
Lavorano in /tmp/sh e servono i font estratti dai PDF (commerciali, non nel repository).

- `native.py`: riporta ogni illustrazione sulla sua griglia di pixel originale (via le righe d'esportazione).
- `fixgiraf.py`: monocolo di Prof Giraf ridisegnato e fuoco ripulito; `spritegiraf.py` / `spritealli.py`: sprite scontornati per il sito.
- `queen.py` + `spnative.py`: rimette la Queen Illuminati precedente nella scena nuova.
- `abilita.json`: abilità come sul sito (testi e costi); il costo va accanto al nome, come [PASSIVA].
- `build.py` + `run.py`: ricompongono le schede e scrivono i PDF; le immagini vanno in public/img/marsylvania/schede/.
