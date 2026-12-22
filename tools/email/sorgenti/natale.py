F="font-family:'Chakra Petch', Arial, Helvetica, sans-serif;"
IMG="https://dreamspaceltd.com/img/email/"
def p(t,size=16,col='#fff4dc',align='left',mb=16): return f'<p style="margin:0 0 {mb}px;{F}font-size:{size}px;line-height:1.7;color:{col};text-align:{align};">{t}</p>'
def build(L):
    it=L=='it'
    T=dict(
     lang=L, title='Salva il Natale: la one-shot gratuita è online' if it else 'Save Christmas: the free one-shot is out',
     pre='Babbo Natale è sparito a due giorni dalla Vigilia. Quattro elfi, una notte, un’avventura gratis da giocare durante le feste.' if it else 'Santa has vanished two days before Christmas Eve. Four elves, one night, a free adventure to play over the holidays.',
     hero=IMG+('natale-hero-it.jpg' if it else 'natale-hero-en.jpg'),
     heroAlt='La scomparsa di Babbo Natale: copertina in pixel art con l’officina di Babbo Natale nella neve' if it else 'Santa Claus Is Missing: pixel-art cover with Santa’s workshop in the snow',
     tit=IMG+('titolo-natale-it.png' if it else 'titolo-natale-en.png'), titW=424 if it else 421, titAlt='Salva il Natale!' if it else 'Save Christmas!',
     url='https://dreamspaceltd.com/it/giochi-di-ruolo/la-scomparsa-di-babbo-natale/' if it else 'https://dreamspaceltd.com/en/roleplaying-games/la-scomparsa-di-babbo-natale/',
     btn=IMG+('btn-gioca-gratis.png' if it else 'btn-get-it-free.png'), btnAlt='Gioca gratis' if it else 'Get it free',
     home='https://dreamspaceltd.com/it/' if it else 'https://dreamspaceltd.com/en/',
     pref=('https://dreamspaceltd.com/it/newsletter/' if it else 'https://dreamspaceltd.com/en/newsletter/')+'?email={{ contact.EMAIL }}')
    if it:
        body = (p('Ciao Dreamspacer,') +
          p('quest’anno l’ufficio NHR ha un regalo per te: <b style="color:#f5c542;">La scomparsa di Babbo Natale</b>, la nostra prima one-shot natalizia, da oggi <b style="color:#4fd8c8;">gratis</b> sul sito.') +
          p('Notte del 22 dicembre. Nell’officina di Babbo Natale tutte le lampade si spengono all’improvviso: Babbo Natale è sparito, e con lui la magia che tiene accesa la fabbrica di giocattoli. Quattro elfi aiutanti hanno una sola notte per ritrovarlo, tra giocattoli ribelli, la fredda Foresta Blu e un villaggio innevato pieno di segreti.') +
          p('È pensata anche per chi non ha mai giocato di ruolo: perfetta per una serata in famiglia o tra amici durante le feste.'))
        facts=['3–4 giocatori · livello 1 · 3–4 ore','Regole rapide in stile 5ª edizione e quattro elfi pregenerati','4 scene, 7 nuove creature, mappe e ritagli da consegnare','Avventura di 26 pagine e schede da stampare, in italiano e in inglese']
        after = (p('<b style="color:#fff4dc;">E Marsylvania?</b> Il lavoro su <b style="color:#f5c542;">Dreamspace: Mission to Marsylvania</b> va avanti: sul sito trovi i Dreamspacer, le carte e un turno di gioco. Ti scriveremo appena la missione partirà su Kickstarter.', size=15, col='#c9cef0'))
        sign='Buone feste dal multiverso,<br><b style="color:#fff4dc;">Ufficio NHR, Risorse Non Umane</b><br>Dreamspace Ltd'
        foot=[ 'Ricevi questa email perché ti sei iscritto alla newsletter su dreamspaceltd.com. Per Natale scriviamo a tutti gli iscritti, anche a chi segue solo i giochi da tavolo.',
               f'Vuoi cambiare le sezioni che segui? <a href="{T["pref"]}" target="_blank" style="color:#2ec4b6;text-decoration:underline;">Gestisci le preferenze</a> · <a href="{{{{ unsubscribe }}}}" target="_blank" style="color:#2ec4b6;text-decoration:underline;">Disiscriviti</a>']
        btnNo=f'Il pulsante non si vede? <a href="{T["url"]}" target="_blank" style="color:#2ec4b6;font-weight:bold;text-decoration:underline;">Vai all’avventura</a>'
        elfAlt='I quattro elfi pregenerati: Barbarelfo, Arcierina, Musichello e Stregnomo'
    else:
        body = (p('Hello Dreamspacer,') +
          p('this year the NHR office has a gift for you: <b style="color:#f5c542;">Santa Claus Is Missing</b>, our first Christmas one-shot, <b style="color:#4fd8c8;">free</b> on our website from today.') +
          p('Night of December 22nd. In Santa’s workshop all the lamps suddenly go out: Santa is gone, and with him the magic that keeps the toy factory running. Four helper elves have a single night to find him, between rebellious toys, the cold Blue Forest and a snowy village full of secrets.') +
          p('It’s designed for newcomers to roleplaying too: perfect for an evening with family or friends over the holidays.'))
        facts=['3–4 players · level 1 · 3–4 hours','Quick 5th-edition-style rules and four pregenerated elves','4 scenes, 7 new creatures, maps and handouts','26-page adventure plus printable sheets, in English and Italian']
        after = (f'<img src="{IMG}natale-sneak-peek-en.jpg" alt="Sneak peek: three pages from inside the adventure" width="512" style="display:block;width:512px;max-width:100%;height:auto;border:0;margin:6px auto 24px;">' +
          p('<b style="color:#fff4dc;">What about Marsylvania?</b> Work on <b style="color:#f5c542;">Dreamspace: Mission to Marsylvania</b> goes on: on our website you can meet the Dreamspacers, see the cards and play through a turn. We’ll write to you as soon as the mission launches on Kickstarter.', size=15, col='#c9cef0'))
        sign='Happy holidays from the multiverse,<br><b style="color:#fff4dc;">NHR Office, Non-Human Resources</b><br>Dreamspace Ltd'
        foot=[ 'You’re receiving this email because you subscribed to the newsletter on dreamspaceltd.com. At Christmas we write to all subscribers, including those who only follow board games.',
               f'Want to change the sections you follow? <a href="{T["pref"]}" target="_blank" style="color:#2ec4b6;text-decoration:underline;">Manage your preferences</a> · <a href="{{{{ unsubscribe }}}}" target="_blank" style="color:#2ec4b6;text-decoration:underline;">Unsubscribe</a>']
        btnNo=f'Can’t see the button? <a href="{T["url"]}" target="_blank" style="color:#2ec4b6;font-weight:bold;text-decoration:underline;">Go to the adventure</a>'
        elfAlt='The four pregenerated elves: Barbarelfo, Arcierina, Musichello and Stregnomo'
    lis=''.join(f'<tr><td valign="top" style="padding:0 10px 8px 0;{F}font-size:15px;line-height:1.6;color:#4fd8c8;">✦</td><td style="padding:0 0 8px;{F}font-size:15px;line-height:1.6;color:#fff4dc;">{f}</td></tr>' for f in facts)
    small=lambda t: f'<p style="margin:0 0 8px;{F}font-size:11px;line-height:1.6;color:#8f94b8;text-align:center;">{t}</p>'
    return f'''<!DOCTYPE html><html lang="{L}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="dark light"><title>{T['title']}</title><link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;700&display=swap" rel="stylesheet"><style>body{{margin:0;padding:0;-webkit-text-size-adjust:100%}}table{{border-collapse:collapse}}img{{border:0;display:block}}@media (max-width:600px){{.pad{{padding-left:22px!important;padding-right:22px!important}}}}</style></head><body style="margin:0;padding:0;background-color:#0b0e2a;{F}"><div style="display:none;max-height:0;overflow:hidden;">{T['pre']}</div><table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color:#0b0e2a;"><tr><td align="center" style="padding:0 10px;"><table role="presentation" width="600" cellspacing="0" cellpadding="0" border="0" style="max-width:600px;width:100%;background-color:#1a2050;">
<tr><td align="center" style="background-color:#12163a;padding:36px 40px 30px;"><a href="{T['home']}" target="_blank"><img src="{IMG}logo-bianco-2.png" alt="Dreamspace Limited" width="240" style="display:block;width:240px;max-width:100%;height:auto;border:0;margin:0 auto;"></a></td></tr>
<tr><td style="padding:0;background-color:#12163a;"><a href="{T['url']}" target="_blank"><img src="{T['hero']}" alt="{T['heroAlt']}" width="600" style="display:block;width:600px;max-width:100%;height:auto;border:0;"></a></td></tr>
<tr><td class="pad" style="background-color:#1a2050;padding:36px 44px 20px;"><img src="{T['tit']}" alt="{T['titAlt']}" width="{T['titW']}" style="display:block;width:{T['titW']}px;max-width:100%;height:auto;border:0;margin:0 0 24px;">{body}
<table role="presentation" cellspacing="0" cellpadding="0" border="0" style="margin:6px 0 10px;">{lis}</table>
<table role="presentation" cellspacing="0" cellpadding="0" border="0" align="center" style="margin:24px auto 10px;"><tr><td align="center"><a href="{T['url']}" target="_blank" style="display:block;text-decoration:none;"><img src="{T['btn']}" alt="{T['btnAlt']}" width="320" style="display:block;width:320px;max-width:100%;height:auto;border:0;margin:0 auto;"></a></td></tr></table>
{p(btnNo,13,'#c9cef0','center',24)}</td></tr>
<tr><td style="padding:0;background-color:#1a2050;"><a href="{T['url']}" target="_blank"><img src="{IMG}natale-elfi.jpg" alt="{elfAlt}" width="600" style="display:block;width:600px;max-width:100%;height:auto;border:0;"></a></td></tr>
<tr><td class="pad" style="background-color:#1a2050;padding:30px 44px 10px;">{after}</td></tr>
<tr><td style="padding:0 40px;background-color:#1a2050;"><img src="{IMG}divisore.png" alt="" width="552" style="display:block;width:552px;max-width:100%;height:auto;border:0;margin:0 auto;"></td></tr>
<tr><td style="background-color:#1a2050;padding:22px 44px 34px;"><table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0"><tr><td valign="middle" style="padding:0 12px 0 0;">{p(sign,15,'#c9cef0','left',0)}</td><td width="96" valign="middle" align="right"><img src="{IMG}sigillo-nhr.png" alt="NHR" width="84" style="display:block;width:84px;max-width:100%;height:auto;border:0;"></td></tr></table></td></tr>
<tr><td style="background-color:#262836;padding:30px 40px;text-align:center;"><img src="{IMG}logo-bianco-2.png" alt="Dreamspace Limited" width="120" style="display:block;width:120px;max-width:100%;height:auto;border:0;margin:0 auto 16px;"><p style="margin:0 0 8px;{F}font-size:12px;line-height:1.6;text-align:center;"><a href="{T['home']}" style="color:#2ec4b6;text-decoration:none;">dreamspaceltd.com</a></p><p style="margin:0 0 8px;{F}font-size:12px;line-height:1.6;color:#b9bdd6;text-align:center;">Dreamspaceltd, Via Ruggero Leoncavallo, 18, 35010 Peraga (PD), {'Italia' if it else 'Italy'}</p>{small(foot[0])}{small(foot[1])}</td></tr>
</table></td></tr></table></body></html>'''
for L in ('it','en'):
    open(f'/home/claude/mail/natale-{L}.html','w').write(build(L))
    import hashlib; print(L, hashlib.sha256(open(f'/home/claude/mail/natale-{L}.html','rb').read()).hexdigest())
