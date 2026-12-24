"""Opens the built app in a phone-sized browser and checks the newest books really work."""
import subprocess,time,json,os,re
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R)
L=json.load(open('library.json'));C=json.load(open('covers.json'));bad=[]
ids=[b['id'] for b in L]
if len(set(ids))!=len(ids): bad.append('duplicate ids')
if len({C[i]['m'] for i in ids})!=len(ids): bad.append('two books share a main picture')
for b in L:
    f=f"audio/{b.get('f',b['id'])}.mp3"
    if not os.path.exists(f) or os.path.getsize(f)<20000: bad.append('no recording: '+b['id'])
    if len(b['o'])!=len(b['r']['points'])+2+bool(b['r'].get('end')) or len(b['d'])!=len(b['o']): bad.append('part times: '+b['id'])
new=sorted([b for b in L if b.get('n')],key=lambda b:b['n']);last=new[-1]['n'] if new else '';new=[b for b in new if b['n']==last][:24]
srv=subprocess.Popen(['python3','-m','http.server','8142'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as p:
    br=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);g=br.new_context(viewport={'width':390,'height':844},service_workers='block').new_page();g.on('pageerror',lambda e:bad.append('page error '+str(e)))
    U='http://localhost:8142/';g.goto(U);g.wait_for_timeout(1000)
    if f'of {len(L)} read' not in g.inner_text('.bar'): bad.append('home count wrong')
    for b in new:
        g.evaluate('h=>location.hash=h','b-'+b['id']);g.wait_for_timeout(250)
        if g.locator('.idea').count()!=len(b['o']): bad.append('page parts: '+b['id'])
        g.locator('.idea .pl').nth(1).click();g.wait_for_timeout(1300);t=g.evaluate("document.querySelector('#au').currentTime")
        if not b['o'][1]<=t<b['o'][1]+4: bad.append(f"playback {b['id']} at {t}")
        g.click('#mx')
    if new:
        shots=[]
        for b in new:
            g.evaluate('h=>location.hash=h','b-'+b['id']);g.wait_for_timeout(250);shots.append(g.evaluate("document.querySelector('.hero .cv').outerHTML"))
        g.set_viewport_size({'width':1000,'height':170*((len(new)+5)//6)})
        g.evaluate("h=>{const st=[...document.querySelectorAll('style,link[rel=stylesheet]')];document.body.innerHTML='<div style=\"display:grid;grid-template-columns:repeat(6,150px);gap:14px;padding:10px\">'+h.map(x=>'<div>'+x+'</div>').join('')+'</div>';document.head.append(...st)}",shots);g.wait_for_timeout(300);g.screenshot(path='/tmp/new-covers.png')
    br.close()
finally: srv.kill()
print('\n'.join(bad) if bad else f'ALL OK, {len(L)} books, {len(new)} newest checked')
