#!/usr/bin/env python3
"""Adds books to the app: checks them, records them, draws covers, rebuilds the app files.
  python3 maker/add_books.py --check new.json   check only
  python3 maker/add_books.py new.json           add everything (about 1 minute of work per minute of audio)
  python3 maker/add_books.py --resume new.json  carry on after an interrupted run
  python3 maker/add_books.py --build            only rebuild index.html and sw.js from maker/page.html
See maker/README.md."""
import json,sys,os,re,subprocess,hashlib,datetime
H=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(H);os.chdir(R)
SUBJ=['Business','Leadership','Sales & marketing','Money','Personal growth','Focus & habits','Relationships','Health','Thinking','Stories & world']
BAD=re.compile(r'\b(unlock\w*|effortless\w*|elevat\w*)\b',re.I)
slug=lambda t:re.sub(r'[^a-z0-9]+','-',t.lower().replace("'",'').replace('’','')).strip('-')[:60]
norm=lambda t:re.sub(r'^(the|an?) ','',re.sub(r'[^a-z0-9 ]+','',t.lower().split(':')[0].replace('&','and'))).strip()
OUT='audio'
load=lambda f:json.load(open(f,encoding='utf-8'))
def build():
    head=open(H+'/shell_head.html').read();page=open(H+'/page.html').read().replace("<title>Greg's book recaps</title>",'<title>Book recaps</title>')
    tail="<script>if('serviceWorker' in navigator){const n=navigator.serviceWorker,had=n.controller;n.register('sw.js');n.addEventListener('controllerchange',()=>{if(had&&document.getElementById('au').paused)location.reload()})}</script></body></html>"
    x=head+page+tail
    v=hashlib.md5(x.encode()+open('library.json','rb').read()+open('covers.json','rb').read()).hexdigest()[:8]
    open('index.html','w').write(x.replace('</head>','<script>window.RV="recaps-'+v+'"</script></head>',1))
    core=['./','index.html','library.json','covers.json','manifest.json','icon-180.png','icon-512.png']
    open('sw.js','w').write(open(H+'/shell_sw.js').read()%(v,json.dumps(core)));print('built',v)
def check(new,lib):
    from covers import I,X
    names=set(I['icons'])|set(I.get('aliases',{}))|set(X);have={b['id'] for b in lib};hn={norm(b['t']) for b in lib};E=[];used=set(json.load(open(H+'/icons_used.json')))
    for b in new:
        e=lambda m:E.append(b.get('title','?')+': '+m)
        for k in('title','author','subject','icon','icon2','gist','points','do','end'):
            if not b.get(k): e('missing '+k)
        if E and any(x.startswith(b.get('title','?')) for x in E): continue
        if slug(b['title']) in have or norm(b['title']) in hn: e('already on the shelf (or a near match)')
        have.add(slug(b['title']))
        if b['subject'] not in SUBJ: e('subject must be one of '+', '.join(SUBJ))
        for k in('icon','icon2'):
            if b[k] not in names: e(f'no icon named {b[k]}')
        if b['icon'] in used: e(f"icon {b['icon']} is already another book's main picture")
        used.add(b['icon'])
        txt=' '.join([b['gist'],b['do']]+[p['t']+' '+p['x'] for p in b['points']]+b['end'])
        if BAD.search(txt): e('uses a banned word: '+BAD.search(txt)[0])
        if re.search(r'[*#_`]|https?://|—',txt): e('has markdown, a link or a long dash; this text is read aloud')
        if not 3<=len(b['points'])<=8: e('needs 3 to 8 points')
        if len(b['end'])!=len(b['points']): e('"end" needs one short sentence for each point')
        w=sum(len(p['x'].split()) for p in b['points'])
        if not 240<=w<=1500: e(f'{w} words of points; aim for 100 to 160 words a point')
    return E
NUM='One Two Three Four Five Six Seven Eight Nine'.split()
closing=lambda E:'The main points again.\n\n'+'\n\n'.join(f'{NUM[i]}. {s}' for i,s in enumerate(E))
def voice():
    from kokoro_onnx import Kokoro
    m=os.environ.get('KOKORO_DIR',H+'/models')
    global K
    try: K
    except NameError: K=Kokoro(m+'/kokoro-v1.0.onnx',m+'/voices-v1.0.bin')
fix=lambda t:t.replace('BRRRR','Burr').replace('IRS','I.R.S.').replace('501(c)(3)','five oh one C three').replace('1031','ten thirty-one').replace('’',"'")
def record(b):
    import numpy as np,soundfile as sf
    voice()
    r=b['r'];by=f", by {b['a'].replace('&','and')}" if b['a'] else ''
    S=[f"{b.get('say') or b['t']}{by}.\n\n{r['gist']}"]+[f"{p['t']}{'' if p['t'][-1] in '?!' else '.'}\n\n{p['x']}" for p in r['points']]+[f"Try this week.\n\n{r['do']}"]+([closing(r['end'])] if r.get('end') else [])
    P=[];off=[];n=0
    for s in S:
        off.append(round(n/24000,1))
        for para in fix(s).split('\n\n'):
            a,sr=K.create(para,voice='am_michael',speed=1.0,lang='en-us');z=np.zeros(int(sr*.4),a.dtype);P+=[a,z];n+=len(a)+len(z)
        z=np.zeros(int(sr*.35),a.dtype);P.append(z);n+=len(z)
    w=f'/tmp/{b["id"]}.wav';f=f'{OUT}/{b["id"]}.mp3';sf.write(w,np.concatenate(P),24000)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-af','loudnorm=I=-17:TP=-1.5','-ar','24000','-ac','1','-b:a','32k',f],check=True);os.remove(w)
    end=round(n/24000,1);got=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
    assert abs(got-end)<1.5,(b['id'],got,end)
    words=sum(len(s.split()) for s in S);assert 1.6<words/end<4.2,(b['id'],'odd speaking rate',words/end)
    b['o']=off;b['d']=[round(y-x) for x,y in zip(off,off[1:]+[end])]
def add_end(b,src,out):
    """Adds the spoken "main points again" part to the end of a finished recording."""
    import numpy as np,soundfile as sf
    voice();P=[np.zeros(4800,'float32')];r=b['r']
    for para in fix(closing(r['end'])).split('\n\n'): a,sr=K.create(para,voice='am_michael',speed=1.0,lang='en-us');P+=[a,np.zeros(int(sr*.4),a.dtype)]
    t=f'/tmp/end-{b["id"]}';sf.write(t+'.wav',np.concatenate(P),24000)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',t+'.wav','-af','loudnorm=I=-17:TP=-1.5','-ar','24000','-ac','1','-b:a','32k',t+'.mp3'],check=True)
    open(t+'.txt','w').write(f"file '{os.path.abspath(src)}'\nfile '{t}.mp3'\n")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',t+'.txt','-c','copy',t+'-all.mp3'],check=True)
    dur=lambda f:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
    A,B,C=dur(src),dur(t+'.mp3'),dur(t+'-all.mp3');assert abs(A+B-C)<.5,(b['id'],A,B,C)
    os.replace(t+'-all.mp3',out);[os.remove(t+x) for x in('.wav','.mp3','.txt')]
    b['o']=b['o']+[round(A,1)];b['d']=b['d'][:-1]+[round(A-b['o'][-2]),round(B)]
def frames(d):
    B=[0,8,16,24,32,40,48,56,64,80,96,112,128,144,160];p=n=0
    while p<len(d)-4 and d[p]==255: p+=72000*B[d[p+2]>>4]//24000+(d[p+2]>>1&1);n+=1
    return n
def intro(b,say):
    """Adds the spoken "From <title>." used in the daily review to the end of audio/intros.mp3."""
    import numpy as np,soundfile as sf
    a,sr=K.create(f"From {say.rstrip('.')}.",voice='am_michael',speed=1.0,lang='en-us')
    a=np.clip(a*min(.145/np.sqrt((a[np.abs(a)>.02]**2).mean()),.89/np.abs(a).max()),-1,1);a=np.concatenate([np.zeros(int(sr*.25)),a,np.zeros(int(sr*.3))])
    w='/tmp/intro.wav';sf.write(w,a,24000);subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-ar','24000','-ac','1','-b:a','32k','-write_xing','0','-id3v2_version','0','/tmp/intro.mp3'],check=True)
    old=open('audio/intros.mp3','rb').read();new=open('/tmp/intro.mp3','rb').read();b['w']=[frames(old),frames(new)];open('audio/intros.mp3','wb').write(old+new)
def main():
    a=sys.argv[1:]
    if a==['--build']: return build()
    new=load(a[-1]);lib=load('library.json');cov=load('covers.json');sys.path.insert(0,H)
    if '--resume' in a: new=[x for x in new if slug(x['title']) not in {b['id'] for b in lib}]
    E=check(new,lib)
    if E: print('\n'.join(E));sys.exit(1)
    print(len(new),'books pass the checks')
    if '--check' in a: return
    from covers import make
    used=json.load(open(H+'/icons_used.json'))
    for x in new:
        b={'id':slug(x['title']),'t':x['title'],'a':x['author'],'c':x['subject'],'r':{'gist':x['gist'],'points':x['points'],'do':x['do'],'end':x['end']},'n':datetime.date.today().isoformat()}
        if x.get('thin'): b['thin']=1
        if x.get('say'): b['say']=x['say']
        record(b);intro(b,b.pop('say',b['t']))
        cov[b['id']]=make(len(cov),x['icon'],x['icon2'],len(b['t'])>34);used.append(x['icon']);lib.append(b)
        open('library.json','w',encoding='utf-8').write('[\n'+',\n'.join(json.dumps(k,ensure_ascii=False) for k in lib)+'\n]\n')
        json.dump(cov,open('covers.json','w'),separators=(',',':'));json.dump(used,open(H+'/icons_used.json','w'))
        print('added',b['t'],sum(b['d']),'sec',flush=True)
    build()
if __name__=='__main__': main()
