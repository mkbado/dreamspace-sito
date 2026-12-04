# Come modificare il sito

Testi, immagini e file da scaricare stanno in `src/content/`, in file JSON. Si modificano dal pannello **Pages CMS**, senza toccare il codice.

## Primo accesso (una volta sola)

1. Apri https://app.pagescms.org e fai **Sign in with GitHub** con l'account `mkbado`.
2. Autorizza l'app Pages CMS sul repository `mkbado/dreamspace-sito` (solo quello).
3. Apri il progetto `dreamspace-sito`, ramo `main`.

## Cosa trovi nel pannello

- **Impostazioni del sito**: link per le donazioni (Ko-fi), nome ed email del footer, testi della home, introduzioni delle pagine Giochi da tavolo e Giochi di ruolo.
- **Novità**: le notizie in home (data, titolo, testo, immagine, link).
- **Giochi da tavolo**, **Giochi di ruolo: campagne**, **Giochi di ruolo: ambientazioni**: una scheda per titolo, con tutti i testi in italiano e in inglese.
- **Media**: *Immagini* (`public/img`) e *File da scaricare* (`public/files`: PDF, ZIP, EPUB).

Ogni **Salva** crea un commit su GitHub. Cloudflare ricostruisce il sito da solo: la modifica è online in un paio di minuti.

## Regole pratiche

- I file da scaricare devono pesare **meno di 25 MB** ciascuno (limite di Cloudflare).
- Le immagini: meglio WebP o JPG, larghe al massimo 1600 px. Scheda: 960×600.
- Non cambiare lo **slug** di un titolo già pubblicato: è il suo indirizzo.
- **Nascosto (bozza)** toglie un titolo dal sito senza cancellarlo. **Ordine** decide la posizione (1 = primo).
- Un file PDF lasciato vuoto appare come «presto» sul sito.

## Se aggiungi campi nuovi al codice

La configurazione del pannello (`.pages.yml`) si rigenera con `python3 tools/gen_pages.py`. Lo script controlla anche che ogni dato nei JSON sia coperto da un campo, perché il pannello, salvando, cancella i dati che non conosce.

## Sito pubblico e studio privato

Lo stesso materiale produce due siti:

- **Studio privato**: mostra tutto, come adesso. È il Worker `dreamspace-sito`; con il segreto `PASSWORD_STUDIO` impostato su Cloudflare chiede la password ed è sempre fuori da Google.
- **Sito pubblico**: mostra solo quello che è *aperto*. Il resto compare come copertina sfocata con la scritta **IN LAVORAZIONE** e il pulsante per iscriversi alla lista d'attesa di quel titolo. È il Worker `dreamspace-sito-pubblico`.

Nel pannello, ogni gioco, avventura e romanzo ha il riquadro **«Sito pubblico: quando si vede questa pagina»**:

| Campo | Cosa fa |
|---|---|
| Stato | `aperto` = pagina visibile · `in-lavorazione` (o vuoto) = copertina sfocata con iscrizione · `nascosto` = non compare proprio |
| Si apre da sola il giorno | dalla mattina di quel giorno (ora italiana) la pagina diventa aperta, alla prima ricostruzione del sito |
| Parti da non mostrare ancora | sezioni della pagina tenute solo nello studio (es. `howToPlay`, `enemiesShow`, `itemsShow.relics`, `components`) |
| Solo queste carte ITEM | per Marsylvania: le carte mostrate sul pubblico, con il nome esatto |

Anche ogni capitolo di un romanzo ha «Esce sul sito pubblico il giorno»: prima di quella data il capitolo è annunciato ma non leggibile.

Quello che non è aperto **non viene proprio pubblicato**: niente pagina, niente testo, niente PDF (i PDF non usati vengono tolti dopo la costruzione).

**Uscite a data fissa**: il sito pubblico si aggiorna quando viene ricostruito. Il giorno dell'uscita basta una qualsiasi modifica salvata nel pannello, oppure su Cloudflare → Workers → `dreamspace-sito-pubblico` → Deployments → *Retry build*.

### Messa in linea (una volta sola, su Cloudflare)

1. **Studio privato** (il Worker che c'è già, `dreamspace-sito`): Settings → Variables and Secrets → aggiungi il segreto `PASSWORD_STUDIO` con la password che vuoi. Da quel momento il sito chiede utente (qualsiasi) e password.
2. **Sito pubblico**: Workers & Pages → Create → Import a repository → `mkbado/dreamspace-sito`, nome **`dreamspace-sito-pubblico`**.
   - Build command: `npm run build:pubblica`
   - Deploy command: `npx wrangler deploy --env pubblico`
   - Usa lo stesso database delle iscrizioni (`dreamspace-sito-db`): controlla in Settings → Bindings che ci sia `DB → dreamspace-sito-db`.
3. **Dominio**: il dominio principale (es. `dreamspace.it`) va sul Worker pubblico, un sottodominio (es. `studio.dreamspace.it`) sullo studio privato. Settings → Domains & Routes → Add → Custom domain.
4. **Google**: quando vuoi farti trovare, sul Worker pubblico aggiungi la variabile `INDICIZZA` = `si`. Lo studio resta sempre fuori da Google.

### Provare il sito pubblico sul computer

```
OGGI=2026-12-21 npm run build:pubblica   # come sarà il sito pubblico il 21 dicembre
node tools/controlla-link.mjs             # nessun link deve portare a pagine non pubblicate
```
