# uso: python3 crea_post.py dati.json uscita.png   (file del kit nella stessa cartella)
# dati: {"layout":"doppio|rosa|nero|stadio","titolo":"","testo":"","fonte":"","titolo2":"","fonte2":"","destra":""}
# foto: campo "foto" = percorso immagine (es. foto/reale-notte.jpg), "occhiello", titolo, testo, "credito"
# doppio: sopra (rosa) titolo+testo+fonte confermati, sotto (nero) titolo2+fonte2
import json,sys,os
from PIL import Image,ImageDraw,ImageFont
K=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(sys.argv[1])); L=D['layout']
INK=(27,7,18); PK=(255,211,228); W=(255,255,255)
if L=='foto':
    im=Image.open(D['foto']).convert('RGB'); w,h=im.size
    if w/h>.9:   # foto quadrata: intera in alto, fascia scura sotto
        c=Image.new('RGB',(1080,1350),(14,6,11)); z=im.resize((1080,int(1080*h/w)),Image.LANCZOS); c.paste(z,(0,0)); im=c
    else:
        t=int(w*1.25); im=im.crop((0,max(0,(h-t)//2),w,max(0,(h-t)//2)+t)).resize((1080,1350),Image.LANCZOS)
    m=Image.new('L',(1,1350)); m.putdata([int(255*min(.94,.04+max(0,(y-D.get('scuro',520))/560)*.95)) for y in range(1350)])
    im=Image.composite(Image.new('RGB',im.size,(14,6,11)),im,m.resize(im.size))
else: im=Image.open(f"{K}/{dict(doppio='oriz').get(L,L)}.jpg").convert('RGB')
if L=='rosa': im=Image.blend(im,Image.new('RGB',im.size,(250,186,212)),.42)
if L=='nero': im=Image.blend(im,Image.new('RGB',im.size,(12,4,9)),.3)
if L=='stadio':
    m=Image.new('L',(1,1350)); m.putdata([int(255*(.12+.78*max(0,(y-560)/790))) for y in range(1350)])
    im=Image.composite(Image.new('RGB',im.size,(12,4,9)),im,m.resize(im.size))
d=ImageDraw.Draw(im)
def G(s): return ImageFont.truetype(f'{K}/gloock.ttf',int(s))
def S(s,w=600):
    f=ImageFont.truetype(f'{K}/instrument.ttf',int(s)); f.set_variation_by_axes([w]); return f
def wrap(t,f,w):
    o=[]; c=''
    for p in t.split():
        n=(c+' '+p).strip()
        if c and d.textlength(n,font=f)>w: o.append(c); c=p
        else: c=n
    return o+[c] if c else o
def fit(t,mk,mx,mn,w,h,lh):
    for s in range(mx,mn-1,-2):
        f=mk(s); r=wrap(t,f,w)
        if all(d.textlength(x,font=f)<=w for x in r) and len(r)*s*lh<=h: return f,r,s
    sys.exit(f'Testo troppo lungo, accorcialo: {t}')
def put(t,mk,mx,mn,y,h,c,lh=1.08,w=936):
    if not t: return y
    f,r,s=fit(t,mk,mx,mn,w,h,lh)
    for x in r: d.text((72,y),x,font=f,fill=c); y+=s*lh
    return y
if L=='foto':
    c=PK
    for s0 in range(168,69,-2):
        f=G(s0); r=wrap(D['titolo'],f,936)
        if len(r)<=3 and all(d.textlength(q,font=f)<=936 for q in r) and len(r)*s0*1.06<=360: break
    else: sys.exit('Titolo troppo lungo, accorcialo')
    tt=wrap(D.get('testo',''),S(40),936); y=1196-len(tt)*52-len(r)*s0*1.06-(24 if tt else 0)
    if D.get('occhiello'): d.text((72,y-58),D['occhiello'],font=S(36,700),fill=PK)
    for q in r: d.text((72,y),q,font=f,fill=W); y+=s0*1.06
    y+=24
    for q in tt: d.text((72,y),q,font=S(40),fill=PK); y+=52
    if D.get('credito'): D['destra']=D['credito']
elif L=='doppio':
    y=put(D['titolo'],G,240,110,56,270,INK); y=put(D.get('testo'),G,78,50,y+18,180,INK,1.14)
    put(D.get('fonte'),S,34,26,y+20,80,INK,1.3)
    y=put(D.get('titolo2'),G,118,64,830,260,PK,1.1); put(D.get('fonte2'),S,34,26,y+20,90,PK,1.3); c=PK
else:
    c=INK if L=='rosa' else PK; t=INK if L=='rosa' else W; y0=690 if L=='stadio' else 72
    y=put(D['titolo'],G,230,84,y0,300 if L=='stadio' else 660,t); y=put(D.get('testo'),G if L!='stadio' else S,92 if L!='stadio' else 44,38,y+30,1060-y if L!='stadio' else 130,c,1.16)
    put(D.get('fonte'),S,34,26,max(y+24,0),90,c,1.3)
d.ellipse((72,1236,122,1286),outline=c,width=3); d.text((97,1261),'F',font=G(32),fill=c,anchor='mm')
d.text((138,1261),'favoritanews',font=S(30),fill=c,anchor='lm')
if D.get('destra'): d.text((1008,1261),D['destra'],font=S(30),fill=c,anchor='rm')
im.save(sys.argv[2]); print('ok',im.size)
