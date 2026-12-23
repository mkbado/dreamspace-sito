import re,hashlib
src=open('/home/claude/mail/natale.py').read().split("for L in ('it','en'):")[0]; exec(src)
def build2(L):
    it=L=='it'; h=build(L)
    url='https://dreamspaceltd.com/'+('it/giochi-di-ruolo' if it else 'en/roleplaying-games')+'/la-scomparsa-di-babbo-natale/'
    mars='https://dreamspaceltd.com/'+('it/giochi-da-tavolo' if it else 'en/board-games')+'/marsylvania/'
    Y=lambda t:f'<b style="color:#f5c542;">{t}</b>'
    img=lambda s,w,alt,link=None,m='0': (f'<a href="{link}" target="_blank">' if link else '')+f'<img src="{IMG}{s}" alt="{alt}" width="{w}" style="display:block;width:{w}px;max-width:100%;height:auto;border:0;margin:{m};">'+('</a>' if link else '')
    btn=lambda s,alt,link,txt:f'<table role="presentation" cellspacing="0" cellpadding="0" border="0" align="center" style="margin:22px auto 10px;"><tr><td align="center">{img(s,320,alt,link,"0 auto")}</td></tr></table>'+p(('Il pulsante non si vede? ' if it else 'Can’t see the button? ')+f'<a href="{link}" target="_blank" style="color:#2ec4b6;font-weight:bold;text-decoration:underline;">{txt}</a>',13,'#c9cef0','center',10)
    def ul(items): return '<table role="presentation" cellspacing="0" cellpadding="0" border="0" style="margin:6px 0 6px;">'+''.join(f'<tr><td valign="top" style="padding:0 10px 10px 0;{F}font-size:16px;line-height:1.6;color:#4fd8c8;">✦</td><td style="padding:0 0 10px;{F}font-size:16px;line-height:1.6;color:#fff4dc;">{x}</td></tr>' for x in items)+'</table>'
    row=lambda c,pad='34px 44px 14px':f'<tr><td class="pad" style="background-color:#1a2050;padding:{pad};">{c}</td></tr>'
    full=lambda c:f'<tr><td style="padding:0;background-color:#12163a;">{c}</td></tr>'
    if it:
        title='Meowy Xmas da Pixel!'; pre='Gli auguri di Pixel, un’avventura gratis da giocare durante le feste e i nostri buoni propositi per il 2027.'
        a=p('Ciao Dreamspacer,')+p(f'sono {Y("Pixel")}, l’assistente della Dreamspace Ltd. In ufficio sono già tutti in ferie, quindi gli auguri quest’anno li scrivo io: buone feste a te e a chi si siede al tavolo con te.')+p('Ti lascio un regalo sotto l’albero e la lista dei buoni propositi dell’azienda. L’albero non l’ho fatto cadere io.',mb=6)
        b=img('titolo-regalo-it-2.png',281,'Un regalo da giocare',m='0 0 22px')+p(f'{Y("La scomparsa di Babbo Natale")} è la nostra prima one-shot natalizia ed è <b style="color:#4fd8c8;">gratis</b> sul sito. Babbo Natale è sparito a due giorni dalla Vigilia, e quattro elfi hanno una sola notte per ritrovarlo.')+ul(['3–4 giocatori · livello 1 · 3–4 ore','Regole rapide in stile 5ª edizione e quattro elfi pregenerati: va bene anche per chi non ha mai giocato','Avventura e schede in PDF, in italiano e in inglese'])+btn('btn-gioca-gratis.png','Gioca gratis',url,'Vai all’avventura')
        c=img('titolo-propositi-it-2.png',396,'Buoni propositi 2027',m='0 0 22px')+p('Ho trovato questa lista sulla scrivania di Mister D. Ci ho dormito sopra, ma si legge ancora:')+ul([f'<b>Aprire su Kickstarter</b> la pagina di {Y("Dreamspace: Mission to Marsylvania")}. Appena c’è, ti scriviamo.','<b>Lanciare la missione.</b> Sei Dreamspacer, un Lord Vampiro da battere e un solo Impiegato del Mese.','<b>Raccontare altre storie:</b> nuovi capitoli dei Racconti della Dreamspace Ltd.','<b>Aprire altri portali:</b> stiamo lavorando a nuovi giochi, avventure e romanzi. Ti sveleremo tutto un po’ alla volta.','<b>Dare più croccantini a Pixel.</b> (Questo l’ho aggiunto io.)'])+btn('btn-scoprilo-2.png','Scoprilo',mars,'Scopri Marsylvania')
        sign='Buone feste dal multiverso,<br><b style="color:#fff4dc;">Pixel</b>, assistente<br>Dreamspace Ltd'
        va,ha=('Pixel, il gatto della Dreamspace, accanto a un albero di Natale nella neve: «Meowy Xmas!»','I sei Dreamspacer sul pianeta Marsylvania, metà deserto e metà notte, con Pixel seduto sul titolo')
        cov='La scomparsa di Babbo Natale: copertina in pixel art con l’officina nella neve'
    else:
        title='Meowy Xmas from Pixel!'; pre='Season’s greetings from Pixel, a free adventure to play over the holidays, and our New Year’s resolutions for 2027.'
        a=p('Hello Dreamspacer,')+p(f'I’m {Y("Pixel")}, the assistant at Dreamspace Ltd. Everyone at the office is already on holiday, so this year I’m the one writing the cards: happy holidays to you and to everyone at your table.')+p('I’ve left you a gift under the tree, along with the company’s list of resolutions. I did not knock the tree over.',mb=6)
        b=img('titolo-regalo-en-2.png',204,'A gift to play',m='0 0 22px')+p(f'{Y("Santa Claus Is Missing")} is our first Christmas one-shot, and it’s <b style="color:#4fd8c8;">free</b> on our website. Santa has vanished two days before Christmas Eve, and four elves have a single night to find him.')+ul(['3–4 players · level 1 · 3–4 hours','Quick 5th-edition-style rules and four pregenerated elves, so first-time players are welcome','Adventure and character sheets as PDFs, in English and Italian'])+btn('btn-get-it-free.png','Get it free',url,'Go to the adventure')
        c=img('titolo-propositi-en-2.png',323,'2027 resolutions',m='0 0 22px')+p('I found this list on Mister D’s desk. I slept on it, but it’s still readable:')+ul([f'<b>Open the Kickstarter page</b> for {Y("Dreamspace: Mission to Marsylvania")}. We’ll write to you as soon as it’s up.','<b>Launch the mission.</b> Six Dreamspacers, one Vampire Lord to beat and only one Employee of the Month.','<b>Tell more stories:</b> new chapters of the Tales of Dreamspace Ltd.','<b>Open more portals:</b> new games, adventures and novels are in the works. We’ll reveal them a little at a time.','<b>Give Pixel more treats.</b> (I added this one.)'])+btn('btn-discover-2.png','Discover',mars,'Discover Marsylvania')
        sign='Happy holidays from the multiverse,<br><b style="color:#fff4dc;">Pixel</b>, assistant<br>Dreamspace Ltd'
        va,ha=('Pixel, the Dreamspace cat, next to a Christmas tree in the snow: “Meowy Xmas!”','The six Dreamspacers on planet Marsylvania, half desert and half night, with Pixel sitting on the title')
        cov='Santa Claus Is Missing: pixel-art cover with the workshop in the snow'
    rows=h.split('\n'); 
    head=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',rows[0]); head=re.sub(r'overflow:hidden;">.*?</div>',f'overflow:hidden;">{pre}</div>',head,1)
    logo=rows[1]; i=next(n for n,r in enumerate(rows) if 'divisore.png' in r); tail=rows[i:]
    s0=re.search(r'(<p [^>]*>)(Buone feste|Happy holidays).*?</p>','\n'.join(tail)).group(0)
    tail='\n'.join(tail).replace(s0,re.sub(r'>.*</p>','>'+sign.replace('\\','')+'</p>',s0,1) if 0 else p(sign,15,'#c9cef0','left',0))
    return '\n'.join([head,logo,full(img('pixel-meowy-xmas-2.gif',600,va)),row(a),full(img('natale-hero-'+L+'.jpg',600,cov,url)),row(b),full(img('hero-marsylvania-4.jpg',600,ha,mars)),row(c,'34px 44px 26px'),tail])
for L in ('it','en'):
    for n,fn in (('natale',build),('pixel',build2)):
        t=fn(L); open(f'/home/claude/mail/{n}-{L}.html','w').write(t); print(n,L,len(t),hashlib.sha256(t.encode()).hexdigest(),'½' in t)
