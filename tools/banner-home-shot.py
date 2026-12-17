# Fotografa lo stage del banner di Marsylvania senza cielo, in due strati: terreno+luna e Dreamspacer.
# Serve al sito costruito e servito su localhost:4399. Poi: python3 tools/banner-home-fade.py
from playwright.sync_api import sync_playwright
W, H = 1300, 1000
base = "html,body{background:transparent!important} #mission-sky,#ds-sky,#ds-fly,.mh__tail,.ds-banner__hint,.mh__head,#ds-cursor,.site-header{display:none!important} .mh .mh__stage{height:%dpx!important;background:none!important} .mh{--px:%.3fpx!important} .mh__crew .mh__char img{filter:none!important} .mh__crew{gap:14px!important;padding:0 5%%!important}" % (H, .24 * H / 90)
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, extra in (('ground', '.mh__crew{visibility:hidden!important}'), ('crew', '.mh__stage canvas{visibility:hidden!important}')):
        pg = b.new_page(viewport={'width': W, 'height': 1200}, reduced_motion='reduce')
        pg.add_init_script("try{localStorage.setItem('ds_portale','1')}catch(e){}")
        pg.goto('http://localhost:4399/it/giochi-da-tavolo/marsylvania/'); pg.wait_for_timeout(800)
        pg.add_style_tag(content=base + extra)
        pg.evaluate("window.dispatchEvent(new Event('resize'))"); pg.wait_for_timeout(1500)
        pg.query_selector('.mh__stage').screenshot(path=f'/tmp/bh-{name}.png', omit_background=True); pg.close()
    b.close()
