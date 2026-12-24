#!/usr/bin/env python3
"""Rewrites and re-records books already on the shelf. Text files hold any number of books:
  # book-id / @ gist / = Point heading / paragraphs / ! action for the week
  rewrite.py check DIR | record DIR n of | apply DIR"""
import json,sys,os,re,glob,time
H=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(H);os.chdir(R);sys.path.insert(0,H)
import add_books as A
def parse(D):
    X={}
    for f in sorted(glob.glob(D+'/txt/*.txt')):
        b=None
        for ln in open(f,encoding='utf-8').read().split('\n'):
            s=ln.strip()
            if s.startswith('# '): b={'gist':'','points':[],'do':''};X[s[2:]]=b;w='gist'
            elif s.startswith('@ '): b['gist']=s[2:]
            elif s.startswith('= '): b['points'].append({'t':s[2:],'x':''});w='p'
            elif s.startswith('! '): b['do']=s[2:]
            elif s and b: p=b['points'][-1];p['x']+=('\n\n' if p['x'] else '')+s
    L={b['id']:b for b in A.load('library.json')}
    for f in glob.glob(D+'/end/*.txt'):
        for ln in open(f,encoding='utf-8'):
            i,*e=[x.strip() for x in ln.split('|')]
            if i and i not in X and i in L: X[i]={k:v for k,v in L[i]['r'].items() if k!='end'}
            if i in X: X[i]['end']=e
    return X
def check(D):
    X=parse(D);L={b['id']:b for b in A.load('library.json')};E=[];tot=0
    for i,r in X.items():
        t=' '.join([r['gist'],r['do']]+[p['t']+' '+p['x'] for p in r['points']]);n=len(t.split());tot+=n
        if i not in L: E.append(i+': not on the shelf');continue
        if not r['gist'] or not r['do']: E.append(i+': missing gist or action')
        if not 3<=len(r['points'])<=9: E.append(f"{i}: {len(r['points'])} points")
        for p in r['points']:
            k=len(p['x'].split())
            if not 60<=k<=230: E.append(f"{i}: '{p['t']}' has {k} words")
        if len(r.get('end',[]))!=len(r['points']): E.append(i+': needs one closing sentence per point')
        t+=' '+' '.join(r.get('end',[]))
        if A.BAD.search(t): E.append(i+': '+A.BAD.search(t)[0])
        if re.search(r'[*#_`]|https?://|—|–',t): E.append(i+': markdown, link or long dash')
    print('\n'.join(E) or 'ok',f'| {len(X)} books, {tot} words');return not E
def record(D,me,n):
    os.environ['OMP_NUM_THREADS']='1'
    import onnxruntime as ort
    from kokoro_onnx import Kokoro
    o=ort.SessionOptions();o.intra_op_num_threads=1;m=H+'/models'
    A.K=Kokoro.from_session(ort.InferenceSession(m+'/kokoro-v1.0.onnx',o,providers=['CPUExecutionProvider']),m+'/voices-v1.0.bin')
    A.OUT=D+'/out';say=A.load(H+'/say.json')
    while True:
        L={b['id']:b for b in A.load('library.json')};X=parse(D);done={i:A.load(f'{D}/out/{i}.json') for i in X if os.path.exists(f'{D}/out/{i}.json')}
        same=lambda r,q:r['points']==q['points'] and r['do']==q['do'] and r['gist']==q['gist']
        for i,r in X.items():
            if i not in done and same(r,L[i]['r']): done[i]={**L[i],'src':f"audio/{L[i].get('f',i)}.mp3"}
        for i,x in done.items():
            if x['r'].get('end') or not same(X[i],x['r']): continue
            try: os.close(os.open(f'{D}/out/{i}.elock',os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            t=time.time();b={'id':i,'r':X[i],'o':x['o'],'d':x['d']};A.add_end(b,x.get('src',f'{D}/out/{i}.mp3'),f'{D}/out/{i}.mp3')
            json.dump({'r':X[i],'o':b['o'],'d':b['d']},open(f'{D}/out/{i}.json','w'));print('end',i,b['d'][-1],'s in',round(time.time()-t),flush=True);break
        else: done['']=1
        if '' not in done: continue
        todo=[(i,r) for i,r in X.items() if i not in done]
        for j,(i,r) in enumerate(todo):
            lock=f'{D}/out/{i}.lock'
            try: os.close(os.open(lock,os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            t=time.time();b={'id':i,'t':L[i]['t'],'a':L[i]['a'],'r':r}
            if i in say: b['say']=say[i]
            A.record(b);json.dump({'r':r,'o':b['o'],'d':b['d']},open(f'{D}/out/{i}.json','w'));print(i,sum(b['d']),'s in',round(time.time()-t),flush=True);break
        else: print('DONE',me);return
def apply(D):
    L=A.load('library.json');n=0
    for b in L:
        f=f"{D}/out/{b['id']}.json"
        if not os.path.exists(f): continue
        x=A.load(f)
        if b['r']==x['r']: continue
        old=f"audio/{b.get('f',b['id'])}.mp3";n+=1
        if b['r']['points']==x['r']['points']: b['f']=f"{b['id']}-{b.get('v',1)}r"
        else: b['v']=b.get('v',1)+1;b['f']=f"{b['id']}-{b['v']}"
        os.replace(f"{D}/out/{b['id']}.mp3",f"audio/{b['f']}.mp3");os.remove(old);b.update(x)
    open('library.json','w',encoding='utf-8').write('[\n'+',\n'.join(json.dumps(k,ensure_ascii=False) for k in L)+'\n]\n');print('applied',n);A.build()
if __name__=='__main__':
    c,D=sys.argv[1:3]
    if c=='check': sys.exit(not check(D))
    if c=='record': record(D,int(sys.argv[3]),int(sys.argv[4]))
    if c=='apply': apply(D)
