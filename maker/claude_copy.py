#!/usr/bin/env python3
"""Builds the files for the copy inside Claude, whose total size is limited: same app, recordings at 24 kbps.
  python3 maker/claude_copy.py OUTDIR [book-id ...]   with ids, only those recordings (plus the app files and intros)"""
import sys,os,json,shutil,subprocess
from multiprocessing.pool import ThreadPool
H=os.path.dirname(os.path.abspath(__file__));os.chdir(os.path.dirname(H));sys.path.insert(0,H)
import add_books as A
O=os.path.abspath(sys.argv[1]);ids=sys.argv[2:];os.makedirs(O+'/audio',exist_ok=True)
open(O+'/index.html','w').write(open(H+'/claude_head.html').read()+open(H+'/page.html').read()+'\n</body></html>')
shutil.copy('covers.json',O);L=A.load('library.json');src={}
for n,b in enumerate(L):   # short names here: a book's place in the list, plus its version from the third recording on
    old=f"audio/{b.get('f',b['id'])}.mp3";b['f']=f"{n}{'v%d'%b['v'] if b.get('v',1)>2 else ''}";src[b['id']]=(old,f"audio/{b['f']}.mp3")
json.dump(L,open(O+'/library.json','w'),ensure_ascii=False)
def enc(f,*x,o=None):
    o=f'{O}/{o or f}'
    if x or not os.path.exists(o): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-ar','24000','-ac','1','-b:a','24k',*x,o],check=True)
ThreadPool(2).map(lambda i:enc(src[i][0],o=src[i][1]),[i for i in src if not ids or i in ids])
enc('audio/intros.mp3','-write_xing','0','-id3v2_version','0')
d=open(O+'/audio/intros.mp3','rb').read();p=0;n=A.frames(open('audio/intros.mp3','rb').read())
for _ in range(n): p+=72000*24//24000+(d[p+2]>>1&1)
open(O+'/audio/intros.mp3','wb').write(d[:p]);assert A.frames(d[:p])==n
print('ready in',O,sum(os.path.getsize(f'{O}/audio/{x}') for x in os.listdir(O+'/audio'))//1_000_000,'MB of audio')
