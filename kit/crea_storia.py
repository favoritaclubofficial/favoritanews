# uso: python3 crea_storia.py dati.json uscita.jpg   (1080x1920, stessi campi di crea_post.py)
# dati: {"layout":"doppio|rosa|nero|stadio","titolo":"","testo":"","fonte":"","titolo2":"","fonte2":"","invito":""}
# Zone libere: primi 250 px e ultimi 300 px, coperti dall'interfaccia di Instagram
import json,sys,os
from PIL import Image,ImageDraw,ImageFont
K=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(sys.argv[1])); L=D['layout']
INK=(27,7,18); PK=(255,211,228); W=(255,255,255)
im=Image.open(f"{K}/{dict(doppio='oriz').get(L,L)}.jpg").convert('RGB').resize((1536,1920),Image.LANCZOS)
x0=0 if L=='stadio' else 228; im=im.crop((x0,0,x0+1080,1920))
if L=='rosa': im=Image.blend(im,Image.new('RGB',im.size,(250,186,212)),.42)
if L=='nero': im=Image.blend(im,Image.new('RGB',im.size,(12,4,9)),.3)
if L=='stadio':
    m=Image.new('L',(1,1920)); m.putdata([int(255*(.12+.78*max(0,(y-820)/1100))) for y in range(1920)])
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
def put(t,mk,mx,mn,y,h,c,lh=1.08,w=920):
    if not t: return y
    for s in range(mx,mn-1,-2):
        f=mk(s); r=wrap(t,f,w)
        if all(d.textlength(q,font=f)<=w for q in r) and len(r)*s*lh<=h: break
    else: sys.exit(f'Testo troppo lungo, accorcialo: {t}')
    for q in r: d.text((80,y),q,font=f,fill=c); y+=s*lh
    return y
c=INK if L in('rosa','doppio') else PK
d.ellipse((80,262,136,318),outline=c,width=3); d.text((108,290),'F',font=G(36),fill=c,anchor='mm'); d.text((154,290),'favoritanews',font=S(34),fill=c,anchor='lm')
if L=='doppio':
    y=put(D['titolo'],G,230,110,360,280,INK); y=put(D.get('testo'),G,84,54,y+16,200,INK,1.14); put(D.get('fonte'),S,38,30,y+16,60,INK,1.3)
    y=put(D.get('titolo2'),G,122,70,1110,280,PK,1.1); put(D.get('fonte2'),S,38,30,y+18,100,PK,1.3); c=PK
else:
    t=INK if L=='rosa' else W; y0=980 if L=='stadio' else 400
    y=put(D['titolo'],G,240,90,y0,330 if L=='stadio' else 640,t); y=put(D.get('testo'),S if L=='stadio' else G,50 if L=='stadio' else 96,42,y+30,140 if L=='stadio' else 330,c,1.16)
    put(D.get('fonte'),S,38,30,y+22,100,c,1.3)
if D.get('invito'):
    d.text((80,1560),D['invito'],font=S(46,700),fill=c,anchor='lm')
im.save(sys.argv[2],quality=93); print('ok',im.size)
