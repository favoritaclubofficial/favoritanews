# Caroselli e sondaggi di Favorita News.
# uso: python3 kit/crea_scheda.py dati.json prefisso     -> prefisso-1.jpg, prefisso-2.jpg ...
# dati: {"tema":"nero|rosa", "slide":[ ... ]}   nero = voce, rosa = confermato. Ogni slide puo avere il suo "tema".
# copertina: {"tipo":"copertina","foto":"foto/giuseppe/x.jpg","etichetta":"","titolo":"","testo":""}   (foto facoltativa; "numero" = cifra gigante, "punti":[20,44] = pallini)
#            foto: "su" 0-0.6 taglia la parte alta (cielo), "zoom" 1-1.5, "centro" 0-1, "scuro" = punto in cui parte la sfumatura
# scheda:    {"tipo":"scheda","etichetta":"","titolo":"COGNOME","sotto":"club","stato":1-4,"box":[["cifra","spiegazione"],x4],"nota":"fonte"}
# elenco:    {"tipo":"elenco","etichetta":"","titolo":"","righe":[["nome","club","frase",stato 0-4], max 4],"nota":""}
# confronto: {"tipo":"confronto","etichetta":"","titolo":"","barre":[["etichetta",valore,"valore scritto"], max 4],"nota":""}
# domanda:   {"tipo":"domanda","etichetta":"","titolo":"","opzioni":["",max 8],"invito":"frase per far condividere"}
# sondaggio: {"tipo":"sondaggio", "foto":"", "etichetta":"","titolo":"","testo":""}  -> storia 1080x1920 con spazio libero per l'adesivo del sondaggio; con "invito" diventa una storia normale con il pulsante disegnato; con "opzioni" (2-4) mostra le risposte da votare nei commenti del post
# stato: 1 nome accostato, 2 contatti, 3 offerta, 4 ufficiale (0 = niente scala)
import json,sys,os
from PIL import Image,ImageDraw,ImageFont
K=os.path.dirname(os.path.abspath(__file__)); D=json.loads(open(sys.argv[1]).read().replace("'",'’')); N=len(D['slide'])
INK=(24,8,16); PINK=(247,178,207); CH=(255,221,234); W=(255,255,255); HOT=(222,74,137)
T={'nero':dict(bg=INK,tit=W,tx=CH,box=(47,22,35),bt=PINK,bx=CH,eb=PINK,et=INK,off=(84,48,65),on=PINK),
   'rosa':dict(bg=PINK,tit=INK,tx=INK,box=(255,226,237),bt=INK,bx=INK,eb=INK,et=PINK,off=(229,150,184),on=INK)}
def A(s,w=800,x=82):
    if x>=90: f=ImageFont.truetype(f'{K}/instrument.ttf',int(s)); f.set_variation_by_axes([max(400,min(700,w)) if b'eight' in a['name'] else 100 for a in f.get_variation_axes()]); return f
    x=64; w=900
    f=ImageFont.truetype(f'{K}/archivo.ttf',int(s)); ax=[a['name'] for a in f.get_variation_axes()]
    f.set_variation_by_axes([w if b'eight' in a else x for a in ax]); return f
def wrap(d,t,f,w):
    o=[]; c=''
    for p in t.split():
        n=(c+' '+p).strip()
        if c and d.textlength(n,font=f)>w: o.append(c); c=p
        else: c=n
    return o+[c] if c else o
def put(d,x,y,t,w,h,mx,mn,c,wt=800,wd=82,lh=1.0,fisso=False):
    if not t: return y
    for s in range(mx,mn-1,-2):
        f=A(s,wt,wd); r=wrap(d,t,f,w)
        if all(d.textlength(q,font=f)<=w for q in r) and len(r)*s*lh<=h: break
    else: sys.exit('Testo troppo lungo, accorcialo: '+t)
    for q in r: d.text((x,y),q,font=f,fill=c,anchor='lt' if lh<1.1 else 'la'); y+=s*lh
    return y
def etichetta(d,t,y,p):
    if not t: return
    f=A(32,750,90); w=d.textlength(t,font=f); d.rectangle((72,y,72+w+44,y+60),fill=p['eb']); d.text((94,y+30),t,font=f,fill=p['et'],anchor='lm')
def scala(d,y,n,p,x0=72,x1=1008,nomi=True):
    w=(x1-x0-24)/4
    for i,t in enumerate(['Accostato','Contatti','Offerta','Ufficiale']):
        x=x0+i*(w+8); d.rounded_rectangle((x,y,x+w,y+(18 if nomi else 12)),9,fill=p['on'] if i<n else p['off'])
        if nomi: d.text((x,y+32),t,font=A(28,750 if i==n-1 else 500,90),fill=p['tx'])
def sfondo(s,p,H):
    if not s.get('foto'): return Image.new('RGB',(1080,H),p['bg'])
    im=Image.open(s['foto']).convert('RGB'); w,h=im.size; k=max(1080/w,(H*.78)/h)*s.get('zoom',1); im=im.resize((round(w*k),round(h*k)),Image.LANCZOS)
    x=int((im.width-1080)*s.get('centro',.5)); t=int(im.height*s.get('su',0)); im=im.crop((x,t,x+1080,min(t+H,im.height)))
    c=Image.new('RGB',(1080,H),p['bg']); c.paste(im,(0,0)); b=s.get('scuro',H*.36); e=min(im.height-10,H*.68)
    m=Image.new('L',(1,H)); m.putdata([int(255*min(1,max(0,(y-b)/(e-b))**.8)) for y in range(H)])
    return Image.composite(Image.new('RGB',(1080,H),p['bg']),c,m.resize((1080,H)))
for i,s in enumerate(D['slide'],1):
    p=T[s.get('tema',D.get('tema','nero'))]; k=s['tipo']; H=1920 if k=='sondaggio' else 1350
    im=sfondo(s,p,H); d=ImageDraw.Draw(im); foot=H-(300 if H==1920 else 89)
    if k=='copertina':
        if s.get('numero'):
            etichetta(d,s.get('etichetta'),72,p); f=A(560,880,78)
            while d.textlength(s['numero'],font=f)>936: f=A(f.size-10,880,78)
            d.text((60,210),s['numero'],font=f,fill=p['tit'],anchor='lt'); y=230+f.size*.78
            y=put(d,72,y,s['titolo'],936,300,110,64,p['tit']); put(d,72,y+26,s.get('testo'),936,1190-y-26,46,34,p['tx'],520,95,1.25)
            if s.get('punti'):   # [accesi, totale]: un pallino per unita
                a,b=s['punti']; c=s.get('colonne',11); q=936/c; y=1180-q*((b+c-1)//c)
                for j in range(b): d.ellipse((72+j%c*q,y+j//c*q,72+j%c*q+q-18,y+j//c*q+q-18),fill=p['on'] if j<a else p['off'])
        else:
            g=lambda h:None; tt=[]
            for z in range(190,83,-2):
                f=A(z,860,80); r=wrap(d,s['titolo'],f,936)
                if len(r)<=3 and len(r)*z*.96<=430 and all(d.textlength(q,font=f)<=936 for q in r): break
            else: sys.exit('Titolo troppo lungo')
            tt=wrap(d,s.get('testo',''),A(44,520,95),936); y=1190-len(tt)*56-26-len(r)*z*.96
            etichetta(d,s.get('etichetta'),y-92,p)
            for q in r: d.text((72,y),q,font=f,fill=p['tit'],anchor='lt'); y+=z*.96
            y+=22
            for q in tt: d.text((72,y),q,font=A(44,520,95),fill=p['tx']); y+=56
    elif k=='scheda':
        etichetta(d,s.get('etichetta'),72,p); y=put(d,72,190,s['titolo'],936,190,190,90,p['tit'],860,80,.9)
        y=put(d,72,y+14,s.get('sotto'),936,60,44,32,p['tx'],560,95,1.2)
        if s.get('stato'): scala(d,458,s['stato'],p)
        y0=560 if s.get('stato') else 480; h=(1120-y0-16)/2 if s.get('nota') else (1190-y0-16)/2
        for j,(a,b) in enumerate(s['box']):
            x=72+(j%2)*476; y=y0+(j//2)*(h+16); d.rounded_rectangle((x,y,x+460,y+h),28,fill=p['box'])
            q=put(d,x+32,y+36,a,396,110,78,42,p['bt'],840,80,.98); put(d,x+32,q+16,b,396,y+h-q-36,36,28,p['bx'],500,95,1.22)
        put(d,72,1138,s.get('nota'),936,84,32,26,p['tx'],500,95,1.25)
    elif k in('elenco','confronto'):
        etichetta(d,s.get('etichetta'),72,p); y=put(d,72,186,s['titolo'],936,230,120,72,p['tit'],860,80,.96)+40
        R=s.get('righe') or s['barre']; h=min(250,(1110-y-16*(len(R)-1))/len(R))
        for r in R:
            d.rounded_rectangle((72,y,1008,y+h),28,fill=p['box'])
            if k=='elenco':
                f=A(66,840,80); d.text((104,y+30),r[0],font=f,fill=p['bt'],anchor='lt'); d.text((104+d.textlength(r[0],font=f)+20,y+79),r[1],font=A(32,560,95),fill=p['bx'],anchor='ls')
                put(d,104,y+98,r[2],872,h-98-(44 if r[3] else 16),34,26,p['bx'],500,95,1.22)
                if r[3]: scala(d,y+h-34,r[3],p,104,976,False)
            else:
                m=max(q[1] for q in R); d.text((104,y+30),r[0],font=A(36,560,95),fill=p['bx']); f=A(84,860,80); w=d.textlength(r[2],font=f)
                d.rounded_rectangle((104,y+h-106,104+(872-w-30)*r[1]/m,y+h-40),14,fill=HOT if r is R[0] else p['on']); d.text((976,y+h-73),r[2],font=f,fill=p['bt'],anchor='rm')
            y+=h+16
        put(d,72,1138,s.get('nota'),936,84,32,26,p['tx'],500,95,1.25)
    elif k=='domanda':
        etichetta(d,s.get('etichetta'),72,p); y=put(d,72,190,s['titolo'],936,400,170,80,p['tit'],860,80,.96)+44
        O=s.get('opzioni',[])
        if len(O)>4:   # da 5 a 8 nomi brevi: due colonne
            r=(len(O)+1)//2; h=(1030-y)/r-16
            for j,o in enumerate(O):
                x=72+(j%2)*476; q=y+(j//2)*(h+16); d.rounded_rectangle((x,q,x+460,q+h),28,fill=p['box']); f=A(62,820,80)
                while d.textlength(o,font=f)>390: f=A(f.size-2,820,80)
                d.text((x+32,q+h/2),o,font=f,fill=p['bt'],anchor='lm')
            y+=r*(h+16); O=[]; s['opzioni']=[1]
        h=min(124,(1030-y)/max(1,len(O))-16)
        for j,o in enumerate(O,1):
            d.rounded_rectangle((72,y,1008,y+h),28,fill=p['box']); d.rounded_rectangle((72,y,72+h,y+h),28,fill=p['eb'])
            d.text((72+h/2,y+h/2),str(j),font=A(64,860,80),fill=p['et'],anchor='mm'); f=A(56,800,82)
            while d.textlength(o,font=f)>840-h: f=A(f.size-2,800,82)
            d.text((72+h+32,y+h/2),o,font=f,fill=p['bt'],anchor='lm'); y+=h+16
        put(d,72,max(y+20,1060) if s.get('opzioni') else 1000,s.get('invito'),936,160,50,34,p['tx'],640,92,1.2)
    else:
        O=s.get('opzioni',[]); u=150 if O else 0
        etichetta(d,s.get('etichetta'),900-u,p); y=put(d,72,994-u,s['titolo'],936,260,130,70,p['tit'],860,80,.98); put(d,72,y+18,s.get('testo'),936,110,44,32,p['tx'],540,95,1.25)+(40 if s.get('testo') else 24)
        if O:   # risposte da votare nei commenti: 4 in due colonne, altrimenti in fila; "numeri": true se il post le numera
            c=2 if len(O)==4 else 1; r=(len(O)+c-1)//c; h=min(128,(1440-y)/r-16); w=(936-16*(c-1))/c
            for j,o in enumerate(O):
                x=72+(j%c)*(w+16); q=y+(j//c)*(h+16); d.rounded_rectangle((x,q,x+w,q+h),28,fill=p['box']); n=0
                if s.get('numeri'): n=h; d.rounded_rectangle((x,q,x+h,q+h),28,fill=p['eb']); d.text((x+h/2,q+h/2),str(j+1),font=A(56,860,80),fill=p['et'],anchor='mm')
                f=A(54,800,82)
                while d.textlength(o,font=f)>w-n-56: f=A(f.size-2,800,82)
                d.text((x+n+28,q+h/2),o,font=f,fill=p['bt'],anchor='lm')
        if s.get('invito'): f=A(50,760,88); d.rounded_rectangle((72,1470,1008,1590),60,fill=p['eb']); d.text((540,1530),s['invito'],font=f,fill=p['et'],anchor='mm')
    G=ImageFont.truetype(f'{K}/gloock.ttf',32); c=p['tx']
    if k!='sondaggio':
        d.text((1008,1258),'Favorita News',font=ImageFont.truetype(f'{K}/gloock.ttf',40),fill=c,anchor='rs')
        if N>1:
            for j in range(N): d.ellipse((1020-(N-j)*26,1282,1020-(N-j)*26+14,1296),fill=p['on'] if j==i-1 else p['off'])
    else: d.text((540,1690),'favoritanews',font=A(34,640,95),fill=p['tx'],anchor='mm')
    im.save(f'{sys.argv[2]}-{i}.jpg',quality=94); print('ok',i,k)
