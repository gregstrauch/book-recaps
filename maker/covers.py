"""Draws a cover: an original scene built from two game-icons.net icons (CC BY 3.0)."""
import json,re,os
I=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'node_modules/@iconify-json/game-icons/icons.json')))
X={'x-kettlebell':'<path fill="currentColor" fill-rule="evenodd" d="M176 200c-24-62-38-104-22-136 14-28 48-34 102-34s88 6 102 34c16 32 2 74-22 136 50 28 84 76 84 140 0 60-26 104-60 142H152c-34-38-60-82-60-142 0-64 34-112 84-140zm44-20c12-4 24-6 36-6s24 2 36 6c18-46 30-72 24-86-4-10-24-14-60-14s-56 4-60 14c-6 14 6 40 24 86z"/>',
'x-scales':'<path fill="currentColor" d="M244 40a24 24 0 0 1 24 0l6 34 150 26-3 26h-4l72 178c-8 40-44 62-84 62s-76-22-84-62l70-184-117-20v318h70v44H168v-44h70V100L121 120l70 184c-8 40-44 62-84 62s-76-22-84-62L95 126h-4l-3-26 150-26zM107 156 54 300h106zm298 0-53 144h106z"/>'}
def body(n):
    if n in X: return X[n]
    if n not in I['icons']: n=I['aliases'][n]['parent']
    return I['icons'][n]['body']
#   ground, scene, picture, accent, text
P=[('#e4572e','#f2784f','#2a0d06','#ffd9b8','#2a0d06'),('#14323d','#1f4c5b','#ffb27a','#5fb3bf','#ffffff'),('#f7c948','#ffdf83','#2b1038','#d9361a','#2b1038'),('#1f4e8c','#2d65ad','#ffd166','#8fc1f5','#ffffff'),('#0f6b5c','#168474','#f4e285','#7fd0b4','#ffffff'),('#b3123f','#cf2a57','#ffe3da','#ffa08e','#ffffff'),
('#f4c6d0','#fbdde3','#7a1140','#e4573d','#5c0b30'),('#5a2a83','#7440a3','#ffb17d','#cfa3ee','#ffffff'),('#f6e7d7','#ffd0b3','#1d2b53','#e4572e','#1d2b53'),('#2a9db5','#51b7cb','#04222b','#eaf7c6','#04222b'),('#26323f','#384a5c','#f28f6b','#9fb4c7','#ffffff'),('#cfe3a4','#e3f0c4','#27401a','#e07a3f','#22380f'),
('#ff8a5c','#ffab86','#3b0820','#fff0cf','#3b0820'),('#dfe9f7','#bcd3f2','#17356b','#ff6a4d','#17356b'),('#7a1f2b','#96333f','#f9cf9c','#e58a7b','#ffffff'),('#3d5a40','#527355','#f3ead0','#d8a25a','#ffffff'),('#c9b6f2','#ddcffa','#33145f','#ff7a5e','#33145f'),('#101a3a','#1e2c5c','#7fd8ff','#ff8fab','#ffffff'),
('#ffd5bd','#ffb898','#0f4a52','#b3123f','#0f4a52'),('#8c2f6b','#a9468a','#ffd9ec','#ffc45c','#ffffff'),('#9ad5c9','#bfe8df','#123b3a','#d9361a','#123b3a'),('#4a2c1d','#643f2c','#ffcf87','#d98b5f','#ffffff'),('#ef476f','#f77893','#2a0716','#ffe29a','#2a0716'),('#e8e3d9','#d2cabb','#7b2d14','#2f6f73','#3b2417')]
SC=[lambda c:f'<circle cx="104" cy="142" r="74" fill="{c}"/>',
lambda c:f'<path d="M0 138C44 104 82 116 116 132S178 128 200 104V200H0z" fill="{c}"/>',
lambda c:''.join(f'<path d="M100 150 {x} 60h26z" fill="{c}"/>' for x in(-90,-40,8,56,104,152,200,250)) +f'<path d="M0 150h200v50H0z" fill="{c}"/>',
lambda c:f'<path d="M30 200v-66a70 70 0 0 1 140 0v66z" fill="{c}"/>',
lambda c:f'<path d="M0 112h200v88H0z" fill="{c}"/>',
lambda c:''.join(f'<path d="M{x} 200 {x+130} 70h20L{x+20} 200z" fill="{c}"/>' for x in(-120,-76,-32,12,56,100,144,188)),
lambda c:f'<path d="M0 200V122l100-52 100 52v78z" fill="{c}"/>',
lambda c:''.join(f'<path d="M0 {y}q25-15 50 0t50 0 50 0 50 0v9q-25 15-50 0t-50 0-50 0-50 0z" fill="{c}"/>' for y in(98,122,146,170,194)),
lambda c:f'<circle cx="200" cy="200" r="122" fill="{c}"/>',
lambda c:f'<path d="M100 64l78 78-78 78-78-78z" fill="{c}"/>']
def ic(n,x,y,s,c,flip=0,op=None,rot=0):
    t=f'translate({x} {y}) scale({s/512:.4f})'
    if flip: t=f'translate({x+s} {y}) scale({-s/512:.4f} {s/512:.4f})'
    return f'<g transform="{t}" style="color:{c}"'+(f' opacity="{op}"' if op else '')+f'>{body(n)}</g>'
#  main x,y,size ; second x,y,size ; second on top?
LAY=[(34,72,122,140,78,54),(70,72,126,4,136,62),(4,74,122,122,126,72),(44,82,114,2,86,46),(56,76,136,8,84,58),(10,80,114,128,88,62)]
def dark(h,k=.72): return '#'+''.join(f'{int(int(h[i:i+2],16)*k):02x}' for i in(1,3,5))
def make(i,m,s,wide):
    g,sc,pic,ac,tx=P[(i*7)%len(P)]
    L=LAY[(i*5+i//6)%len(LAY)]; x,y,z,a,b,q=L
    if wide: y+=8; z-=10
    r=lambda v: re.sub(r'(\d*\.\d)\d+',r'\1',v)
    return {'a':g,'f':tx,'s':SC[(i*3+i//10)%len(SC)](sc)+ic(s,a,b,q,ac).replace(body(s),r(body(s))),'m':r(body(m)),'p':[x,y,round(z/512,4)],'c':pic,'d':dark(sc)}
