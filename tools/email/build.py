import json,sys
from PIL import Image
BASE=sys.argv[1] if len(sys.argv)>1 else 'https://dreamspaceltd.com/img/email/'
SRC='/home/claude/dreamspace-sito/public/img/email/'
def sz(n):
    w,h=Image.open(SRC+n).size; return w//2,h//2
FONT="'Chakra Petch', Arial, Helvetica, sans-serif"
NIGHT='#12163a'; NIGHT2='#1a2050'; CREAM='#fff4dc'; SOFT='#c9cef0'; GOLD='#f5c542'; TEAL='#2ec4b6'
def img(n,alt,extra=''):
    w,h=sz(n); return f'<img src="{BASE}{n}" alt="{alt}" width="{w}" style="display:block;width:{w}px;max-width:100%;height:auto;border:0;{extra}">'
def p(t,mb=16,size=16,col=CREAM,align='left',bold=False):
    return f'<p data-role="body-text" style="margin:0 0 {mb}px;font-family:{FONT};font-size:{size}px;line-height:1.7;color:{col};text-align:{align};{"font-weight:bold;" if bold else ""}">{t}</p>'
def button(label,href):
    return f'<table role="presentation" cellspacing="0" cellpadding="0" border="0" align="center" style="margin:28px auto 12px;"><tr><td data-role="cta-primary" align="center" style="background-color:{GOLD};border-radius:0px;padding:16px 30px;width:60%;box-shadow:none;"><a href="{href}" target="_blank" style="display:block;font-family:{FONT};font-size:17px;font-weight:bold;letter-spacing:1px;color:{NIGHT};text-decoration:none;text-transform:uppercase;">{label}</a></td></tr></table>'
def doc(lang,title,pre,rows):
    return (f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="dark light"><title>{title}</title>'
     '<link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;700&display=swap" rel="stylesheet">'
     '<style>body{margin:0;padding:0;-webkit-text-size-adjust:100%}table{border-collapse:collapse}img{border:0;display:block}@media (max-width:600px){.col-33{display:block!important;width:100%!important;max-width:100%!important}.pad{padding-left:22px!important;padding-right:22px!important}}</style></head>'
     f'<body style="margin:0;padding:0;background-color:#0b0e2a;font-family:{FONT};">'
     f'<div style="display:none;max-height:0;overflow:hidden;">{pre}</div>'
     '<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color:#0b0e2a;"><tr><td align="center" style="padding:0px 10px 0px 10px;">'
     f'<table role="presentation" width="600" cellspacing="0" cellpadding="0" border="0" style="max-width:600px;width:100%;background-color:{NIGHT2};">'
     + ''.join(rows) + '</table></td></tr></table></body></html>')
def imgbutton(n,alt,href,fallback):
    return (f'<table role="presentation" cellspacing="0" cellpadding="0" border="0" align="center" style="margin:28px auto 10px;"><tr><td data-role="cta-primary" align="center" style="padding:0px;">'
            f'<a href="{href}" target="_blank" style="display:block;text-decoration:none;">{img(n,alt,"margin:0 auto;")}</a></td></tr></table>'
            f'<p style="margin:0 0 18px;font-family:{FONT};font-size:13px;line-height:1.6;color:{SOFT};text-align:center;">{fallback[0]} <a href="{href}" target="_blank" style="color:{TEAL};font-weight:bold;text-decoration:underline;">{fallback[1]}</a></p>')
def header():
    return (f'<tr><td data-role="logo" align="center" style="background-color:{NIGHT};padding:36px 40px 30px 40px;">'
            f'<a href="https://dreamspaceltd.com/" target="_blank">{img("logo-bianco.png","Dreamspace Limited","margin:0 auto;")}</a></td></tr>')
def hero(n,alt):
    return f'<tr><td data-role="hero-image" style="padding:0px;background-color:{NIGHT};">{img(n,alt,"width:600px;")}</td></tr>'
def divider():
    return f'<tr><td style="padding:0px 40px 0px 40px;background-color:{NIGHT2};">{img("divisore.png","","margin:0 auto;")}</td></tr>'
def footer(lang,unsub):
    addr='Dreamspaceltd, Via Ruggero Leoncavallo, 18, 35010 Peraga (PD), '+('Italia' if lang=='it' else 'Italy')
    u=''
    if unsub:
        lab='Annulla l’iscrizione' if lang=='it' else 'Unsubscribe'
        u=f'<p data-role="unsubscribe" style="margin:0;font-family:{FONT};font-size:12px;line-height:1.6;color:#b9bdd6;text-align:center;"><a href="{{{{ unsubscribe }}}}" style="text-decoration:none;"><span style="color:#b9bdd6;text-decoration:underline;">{lab}</span></a></p>'
    site=f'<p style="margin:0 0 8px;font-family:{FONT};font-size:12px;line-height:1.6;color:#b9bdd6;text-align:center;"><a href="https://dreamspaceltd.com/{lang}/" style="text-decoration:none;"><span style="color:{TEAL};text-decoration:none;">dreamspaceltd.com</span></a></p>'
    return (f'<tr><td style="background-color:#262836;padding:30px 40px 30px 40px;text-align:center;">'
            f'{img("logo-bianco.png","Dreamspace Limited","width:120px;margin:0 auto 16px;").replace(chr(34)+"240"+chr(34),chr(34)+"120"+chr(34))}'
            + site +
            f'<p data-role="address" style="margin:0 0 8px;font-family:{FONT};font-size:12px;line-height:1.6;color:#b9bdd6;text-align:center;">{addr}</p>'
            f'<p data-role="copyright" style="margin:0 0 8px;font-family:{FONT};font-size:12px;line-height:1.6;color:#b9bdd6;text-align:center;">&copy; 2026 Dreamspace Ltd</p>'
            + u + '</td></tr>')
def body(title_png,title_alt,inner):
    return (f'<tr><td class="pad" style="background-color:{NIGHT2};padding:36px 44px 30px 44px;">'
            f'{img(title_png,title_alt,"margin:0 0 24px;")}' + inner + '</td></tr>')
def firma(lang,top=22):
    t=('Cordiali saluti dal multiverso,<br><b style="color:#fff4dc;">Ufficio NHR, Risorse Non Umane</b><br>Dreamspace Ltd' if lang=='it' else 'Kind regards from the multiverse,<br><b style="color:#fff4dc;">NHR Office, Non-Human Resources</b><br>Dreamspace Ltd')
    return (f'<tr><td style="background-color:{NIGHT2};padding:{top}px 44px 34px 44px;"><table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0"><tr>'
            f'<td valign="middle" style="padding:0px 12px 0px 0px;">'+p(t,mb=0,size=15,col=SOFT)+'</td>'
            f'<td width="96" valign="middle" align="right" style="padding:0px;">'+img('sigillo-nhr.png','Sigillo in ceralacca NHR' if lang=='it' else 'NHR wax seal')+'</td></tr></table></td></tr>')
def cards(lang):
    L={'it':[('card-giochi.jpg','Giochi da tavolo','Giochi di carte e da tavolo, con regole e personaggi in anteprima.','https://dreamspaceltd.com/it/giochi-da-tavolo/','Scopri'),
             ('card-gdr.jpg','Giochi di ruolo','Avventure e mondi da scaricare gratis, pronti per il tuo tavolo.','https://dreamspaceltd.com/it/giochi-di-ruolo/','Scopri'),
             ('card-romanzi.jpg','Romanzi','Le storie dietro le avventure, un capitolo alla volta.','https://dreamspaceltd.com/it/romanzi/','Scopri')],
       'en':[('card-giochi.jpg','Board games','Card and board games, with rules and characters ahead of launch.','https://dreamspaceltd.com/en/board-games/','Explore'),
             ('card-gdr-en.jpg','Roleplaying games','Adventures and worlds to download for free, ready for your table.','https://dreamspaceltd.com/en/roleplaying-games/','Explore'),
             ('card-romanzi-en.jpg','Novels','The stories behind the adventures, one chapter at a time.','https://dreamspaceltd.com/en/novels/','Explore')]}[lang]
    tds=''
    for n,t,d,h,lab in L:
        tds+=(f'<td width="33.33%" class="col-33" valign="top" style="padding:0px 8px 18px 8px;">'
              f'<a href="{h}" target="_blank">{img(n,t,"width:168px;margin:0 auto;border:3px solid #0a0d24;")}</a>'
              f'<p style="margin:12px 0 6px;font-family:{FONT};font-size:16px;line-height:1.3;font-weight:bold;color:{GOLD};text-transform:uppercase;letter-spacing:.5px;">{t}</p>'
              f'<p style="margin:0 0 8px;font-family:{FONT};font-size:14px;line-height:1.6;color:{SOFT};">{d}</p>'
              f'<p style="margin:0;font-family:{FONT};font-size:14px;line-height:1.6;"><a href="{h}" target="_blank" style="color:{TEAL};font-weight:bold;text-decoration:none;">{lab} &rsaquo;</a></p></td>')
    return f'<tr><td style="background-color:{NIGHT2};padding:1px 30px 18px 30px;"><table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0"><tr>{tds}</tr></table></td></tr>'

T={}
# DOI IT
T['doi-it']=dict(subject='Conferma la tua iscrizione a Dreamspace',html=doc('it','Conferma la tua iscrizione a Dreamspace','Manca un solo clic: conferma l’indirizzo e ti scriveremo quando c’è qualcosa di nuovo nel multiverso.',[
 header(),hero('hero-portale.jpg','Il portale di Dreamspace che si apre sul multiverso'),
 body('titolo-conferma-it.png','Conferma la tua iscrizione',
  p('Gentile candidato Dreamspacer,')+
  p('l’ufficio NHR (Risorse Non Umane) di Dreamspace Ltd ha ricevuto la tua domanda di iscrizione alla newsletter: novità sui nostri giochi da tavolo, giochi di ruolo e romanzi dal multiverso.')+
  p('Prima di aprire la tua pratica basta un clic: conferma che questo indirizzo è davvero tuo e ti inseriamo nella newsletter.')+
  imgbutton('btn-confermo.png','Confermo','{{ doubleoptin }}',('Il pulsante non si vede?','Conferma da qui'))+
  p('Non hai fatto domanda? Ignora pure questa email: la pratica verrà archiviata e non ti scriveremo.',mb=0,size=13,col=SOFT,align='center')),
 divider(),
 firma('it'),
 footer('it',False)]))
T['doi-en']=dict(subject='Confirm your Dreamspace subscription',html=doc('en','Confirm your Dreamspace subscription','One click to go: confirm your address and we will write when there is something new in the multiverse.',[
 header(),hero('hero-portale.jpg','The Dreamspace portal opening onto the multiverse'),
 body('titolo-conferma-en.png','Confirm your subscription',
  p('Dear Dreamspacer candidate,')+
  p('the NHR office (Non-Human Resources) of Dreamspace Ltd has received your application to join the newsletter: news about our board games, roleplaying games and novels from across the multiverse.')+
  p('Before we open your file, one click is all it takes: confirm that this address is really yours and we’ll add you to the newsletter.')+
  imgbutton('btn-confirm.png','Confirm','{{ doubleoptin }}',('Can’t see the button?','Confirm here'))+
  p('Didn’t apply? Just ignore this email: your file will be archived and we won’t write to you.',mb=0,size=13,col=SOFT,align='center')),
 divider(),
 firma('en'),
 footer('en',False)]))
T['wel-it']=dict(subject='Benvenuto in Dreamspace, il tuo badge è pronto',html=doc('it','Benvenuto in Dreamspace','Da oggi fai parte della lista di Dreamspace Ltd: ecco cosa ti aspetta nel multiverso.',[
 header(),hero('hero-dreamspacer.jpg','I Dreamspacer di Mission to Marsylvania davanti al cielo di Marte'),
 body('titolo-benvenuto-it.png','Benvenuto in azienda!',
  p('Gentile Dreamspacer,')+
  p('l’ufficio NHR (Risorse Non Umane) è lieto di comunicarti che la tua pratica è stata approvata: da oggi fai ufficialmente parte della lista di Dreamspace Ltd, l’azienda che manda i suoi stagisti a cacciare taglie in giro per il multiverso. Il tuo badge è pronto.')+
  p('Come da contratto, ti scriveremo solo quando c’è davvero qualcosa da dire: novità sui giochi e date di uscita, nuove avventure e racconti (spesso gratuiti), aggiornamenti sulle campagne di crowdfunding.',mb=0)),
 divider(),
 f'<tr><td style="background-color:{NIGHT2};padding:26px 44px 10px 44px;">'+p('Per il tuo primo giorno, ecco da dove cominciare:',mb=0,size=17,bold=True)+'</td></tr>',
 cards('it'),
 f'<tr><td style="background-color:{NIGHT2};padding:8px 44px 20px 44px;">'+button('Entra nel portale','https://dreamspaceltd.com/it/')+'</td></tr>',firma('it',top=4),
 footer('it',True)]))
T['wel-en']=dict(subject='Welcome to Dreamspace, your badge is ready',html=doc('en','Welcome to Dreamspace','You are now on the Dreamspace Ltd list: here is what awaits you in the multiverse.',[
 header(),hero('hero-dreamspacer.jpg','The Dreamspacers of Mission to Marsylvania under the Martian sky'),
 body('titolo-benvenuto-en.png','Welcome aboard!',
  p('Dear Dreamspacer,')+
  p('the NHR office (Non-Human Resources) is pleased to inform you that your application has been approved: you are now officially on the Dreamspace Ltd list, the company that sends its interns bounty hunting across the multiverse. Your badge is ready.')+
  p('As per contract, we will only write when there is something worth saying: game news and release dates, new adventures and stories (often free), updates on our crowdfunding campaigns.',mb=0)),
 divider(),
 f'<tr><td style="background-color:{NIGHT2};padding:26px 44px 10px 44px;">'+p('For your first day, here is where to start:',mb=0,size=17,bold=True)+'</td></tr>',
 cards('en'),
 f'<tr><td style="background-color:{NIGHT2};padding:8px 44px 20px 44px;">'+button('Enter the portal','https://dreamspaceltd.com/en/')+'</td></tr>',firma('en',top=4),
 footer('en',True)]))
# Riconferma per i contatti raccolti su carta a Modena Play 2024 (doppio opt-in, lista Newsletter IT)
T['play24-it']=dict(subject='Ti ricordi di Dreamspace? Ci siamo visti a Modena Play 2024',html=doc('it','Ti ricordi di Dreamspace?','Sono passati due anni da Modena Play 2024: vuoi restare aggiornato sul nuovo Dreamspace?',[
 header(),hero('hero-dreamspacer.jpg','I Dreamspacer di Mission to Marsylvania sotto il cielo di Marte'),
 body('titolo-play24-it.png','Ti ricordi di noi?',
  p('Ciao!')+
  p('Sono passati due anni da <b style="color:#fff4dc;">Modena Play 2024</b>. Al nostro tavolo hai provato Dreamspace e ci hai lasciato la tua email perché il gioco ti era piaciuto.')+
  p('Da allora non ci siamo fermati: la nuova versione, <b style="color:#f5c542;">Dreamspace: Mission to Marsylvania</b>, è quasi pronta, e dal 17 dicembre apre la lista d’attesa per il Kickstarter.')+
  p('Prima di scriverti ancora vogliamo essere sicuri che ti faccia piacere. Se vuoi restare aggiornato, basta un clic per confermare il tuo interesse al gioco: ti inseriamo nella newsletter del sito.')+
  imgbutton('btn-confermo.png','Confermo','{{ doubleoptin }}',('Il pulsante non si vede?','Conferma da qui'))+
  p('Se non clicchi, nessun problema: da noi non riceverai nient’altro.',mb=0,size=13,col=SOFT,align='center')),
 divider(),
 f'<tr><td style="background-color:{NIGHT2};padding:22px 44px 34px 44px;"><table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0"><tr>'
 f'<td valign="middle" style="padding:0px 12px 0px 0px;">'+p('A presto,<br><b style="color:#fff4dc;">Michele e l’Ufficio NHR, Risorse Non Umane</b><br>Dreamspace Ltd',mb=0,size=15,col=SOFT)+'</td>'
 f'<td width="96" valign="middle" align="right" style="padding:0px;">'+img('sigillo-nhr.png','Sigillo in ceralacca NHR')+'</td></tr></table></td></tr>',
 footer('it',False)]))
out=sys.argv[2] if len(sys.argv)>2 else '/tmp/em/'
for k,v in T.items():
    open(out+k+'.html','w').write(v['html'])
    print(k,len(v['html']))
