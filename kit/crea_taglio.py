# Copertine con tagli diversi: manifesto stampato, cifra con dentro la curva, sciarpa a maglia.
# uso: python3 kit/crea_taglio.py dati.json prefisso   -> prefisso.jpg (1080x1350) e prefisso-storia.jpg (1080x1920)
# dati: {"taglio":"manifesto|cifra|sciarpa", "tema":"rosa|nero", "etichetta":"CONFERMATO|VOCE|", "titolo":["RIGA","RIGA"],
#        "testo":"una frase", "nota":"Fonte: ...", "foto":"foto/giuseppe/x.jpg", "su":0-1, "centro":0-1, "zoom":1-3, "invito":"solo storia"}
# manifesto: 2-3 righe corte, foto retinata come una stampa. cifra: titolo = una sola riga di 2-5 caratteri (es. "2,78").
# sciarpa: 2-4 parole di massimo 9 lettere, senza foto. rosa = confermato o contenuto nostro, nero = voce.
import json,os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
K=os.path.dirname(os.path.abspath(__file__)); INK=(22,10,16); PINK=(246,172,203); PALE=(255,226,237)
def V(n,s,w,x=100):
    f=ImageFont.truetype(f'{K}/{n}.ttf',int(s)); f.set_variation_by_axes([w if b'eight' in a['name'] else x for a in f.get_variation_axes()]); return f
A=lambda s,w=900,x=62: V('archivo',s,w,x)
I=lambda s,w=500: V('instrument',s,w)
def largo(t,w,x=62,mx=900,h=None):
    s=mx
    while s>20:
        f=A(s,900,x); b=f.getbbox(t,anchor='ls')
        if b[2]-b[0]<=w and (h is None or -b[1]<=h): return f,b
        s-=4
    sys.exit('Testo troppo lungo: '+t)
def capo(t,f,w):
    o=[];c=''
    for p in t.split():
        n=(c+' '+p).strip()
        if c and f.getlength(n)>w: o.append(c);c=p
        else: c=n
    return o+[c] if c else o
def foto(D,w,h):
    im=Image.open(D['foto']).convert('RGB'); k=max(w/im.width,h/im.height)*D.get('zoom',1)
    im=im.resize((max(w,round(im.width*k)),max(h,round(im.height*k))),Image.LANCZOS)
    x=int((im.width-w)*D.get('centro',.5)); y=int((im.height-h)*D.get('su',.5)); return im.crop((x,y,x+w,y+h))
def rumore(h,w,g,seme=7):
    r=np.random.default_rng(seme).random((h//g+2,w//g+2)); return np.asarray(Image.fromarray((r*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)/255
def retino(im,passo=9,angolo=38):
    """Foto -> punti di inchiostro, come in una stampa vera. Restituisce la copertura 0-1."""
    w,h=im.size; g=ImageOps.autocontrast(im.convert('L'),cutoff=2).resize((w*2,h*2),Image.LANCZOS); g=np.asarray(g.filter(ImageFilter.UnsharpMask(6,130)),float)/255
    y,x=np.mgrid[0:h*2,0:w*2]; a=np.deg2rad(angolo); p=passo*2
    u=(x*np.cos(a)+y*np.sin(a))*2*np.pi/p; v=(-x*np.sin(a)+y*np.cos(a))*2*np.pi/p
    s=(np.cos(u)+np.cos(v))/4+.5; m=np.clip((s-g)*9+.5,0,1)
    return np.asarray(Image.fromarray((m*255).astype('uint8')).resize((w,h),Image.LANCZOS),float)/255
def stampa(base,cop,col,usura=.5,seme=3):
    """Stende un inchiostro sulla carta con piccole mancanze."""
    h,w=cop.shape; n=rumore(h,w,2,seme)*.55+rumore(h,w,5,seme+1)*.45; t=np.clip((n-.16*usura)*9,0,1)
    c=(cop*(.35+.65*t) if usura else cop)[...,None]; return base*(1-c)+np.array(col,float)*c
def carta(w,h,col):
    n=(rumore(h,w,1,1)-.5)*9+(rumore(h,w,90,2)-.5)*4; return np.clip(np.array(col,float)[None,None]+n[...,None],0,255)
def maschera(w,h,fn): m=Image.new('L',(w,h)); fn(ImageDraw.Draw(m)); return np.asarray(m,float)/255
def piede(d,D,y,col,M=56,W=1080):
    f=I(29,500)
    for r in capo(D.get('nota',''),f,700)[:2]: d.text((W-M,y),r,font=f,fill=col,anchor='rs'); y+=36
def marchio(d,W,y,col,M=56): d.text((W-M,y),'Favorita News',font=ImageFont.truetype(f'{K}/gloock.ttf',36),fill=col,anchor='rs')

def manifesto(D,W,H,st):
    nero=D['tema']=='nero'; fondo,inch=(INK,PINK) if nero else (PINK,INK); M=40; su=250 if st else 54; giu=H-(330 if st else 60)
    base=carta(W,H,fondo); f=foto(D,W,int(H*.66)); f=ImageOps.invert(f) if nero else f
    cop=np.zeros((H,W)); y0=H-f.height; r=retino(f); sf=np.clip(np.arange(f.height)/260,0,1)[:,None]; cop[y0:]=r*sf
    base=stampa(base,cop*(.9 if nero else .95),inch if not nero else (196,92,138),.5)
    R=[largo(t,W-2*M,62,560,H*.27) for t in D['titolo']]; y=su+(62 if D.get('etichetta') else 0); pos=[]
    for (ff,b),t in zip(R,D['titolo']): y-=b[1]; pos.append((t,ff,b,y)); y+=26
    def tit(d):
        for t,ff,b,yy in pos: d.text((M-b[0],yy),t,font=ff,fill=255,anchor='ls')
    m=maschera(W,H,tit)
    if not nero: base=stampa(base,np.roll(m,(7,-6),(0,1)),(226,70,136),.4,9)     # secondo colore fuori registro
    base=stampa(base,m,(255,244,248) if nero else INK,.45,5)
    im=Image.fromarray(base.astype('uint8')); d=ImageDraw.Draw(im); c=PALE if nero else INK
    if D.get('etichetta'): d.text((M+4,su+30),D['etichetta'].capitalize(),font=I(38,700),fill=c,anchor='ls'); d.line((M+4,su+46,W-M,su+46),fill=c,width=4)
    alt=(225 if D.get('testo') else 130)+(0 if not st else 20); d.rectangle((0,giu-alt+20,W,H),fill=fondo if not nero else INK)   # striscia pulita per leggere il testo
    yy=giu-alt+78
    if D.get('testo'): d.text((M+4,yy),D['testo'],font=adatta(D['testo'],W-2*M-8,44),fill=c,anchor='ls'); yy+=62
    marchio(d,W,yy,c,M+4); piede(d,D,yy+42,c,M+4); return im
def adatta(t,w,s):
    while I(s,650).getlength(t)>w and s>26: s-=1
    return I(s,650)

def cifra(D,W,H,st):
    nero=D['tema']=='nero'; fondo=INK if nero else PINK; c=PALE if nero else INK; M=56; su=270 if st else 92; giu=H-(340 if st else 64); t=D['titolo'][0]
    im=Image.fromarray(carta(W,H,fondo).astype('uint8')); d=ImageDraw.Draw(im)
    # alta quanto lo spazio: la cifra si allunga come nei numeri di maglia
    testo=capo(D.get('testo',''),I(54,600),W-2*M); base=giu-96-len(testo)*64; alto=su+36; f=A(700,900,62); b=f.getbbox(t)
    m=Image.new('L',(b[2]-b[0],b[3]-b[1])); ImageDraw.Draw(m).text((-b[0],-b[1]),t,font=f,fill=255); h=min(base-alto,int((W-2*30)*m.height/m.width*1.75)); m=m.resize((W-2*30,h),Image.LANCZOS)
    F=ImageOps.autocontrast(foto(D,m.width,h),cutoff=1); g=F.convert('L'); duo=ImageOps.colorize(g,(34,8,22),(255,236,243),mid=(214,86,142)); F=Image.blend(F,duo,.72 if nero else .35)
    im.paste(F,(30,alto+(base-alto-h)//2),m); d.text((M,su),D.get('etichetta','').capitalize() or D.get('sopra',''),font=I(36,650),fill=c,anchor='ls'); marchio(d,W,su,c,M)
    y=base+66
    for r in testo: d.text((M,y),r,font=I(54,600),fill=c,anchor='ls'); y+=64
    piede(d,D,giu,c,M); return im

def sciarpa(D,W,H,st):
    cw,ch=12,10; nc,nr=W//cw,H//ch; C=np.zeros((nr,nc),int); T=D['titolo']; nero=D['tema']=='nero'   # 0 rosa, 1 nero
    if nero: C[:]=1
    cima=27 if st else 5; fine=nr-(50 if st else 21); alt=(fine-cima)//len(T)
    for i,t in enumerate(T):
        y0=cima+i*alt; y1=y0+alt; col=(i+nero)%2; C[y0:y1]=col; s=90
        while True:
            f=A(s,900,70); b=f.getbbox(t)
            if b[2]-b[0]<=nc-8 and b[3]-b[1]<=alt-6: break
            s-=1
        m=Image.new('L',(nc*4,alt*4)); ff=A(s*4,900,70); b=ff.getbbox(t); ImageDraw.Draw(m).text(((nc*4-(b[2]-b[0]))/2-b[0],(alt*4-(b[3]-b[1]))/2-b[1]),t,font=ff,fill=255)
        m=np.asarray(m.resize((nc,alt),Image.BOX))>118; C[y0:y1][m]=1-col
    for k in range(cima): C[k]=(k//3+nero)%2 if k>cima-7 else C[cima]     # righe sottili ai bordi
    for k in range(fine-cima-alt*len(T)+1): C[min(nr-1,cima+alt*len(T)+k)]=C[cima+alt*len(T)-1]
    for k in range(fine,nr): C[k]=((k-fine)//3+C[fine-1])%2 if k<fine+7 else C[fine-1]
    # un punto maglia: due fili inclinati che formano una V
    q=6; t=Image.new('L',(cw*q,ch*q*2)); d=ImageDraw.Draw(t)
    for lato in (0,1):
        for j,(sp,l) in enumerate(((5.6,120),(4.4,185),(2.6,232),(1.0,255))):
            x0,x1=(1.9,cw/2-1.5) if not lato else (cw-1.9,cw/2+1.5)
            for dy in (-ch,0,ch): d.line(((x0-.25*j*.5)*q,(1+dy)*q,x1*q,(ch+3.5+dy)*q),fill=l,width=int(sp*q))
    L=np.asarray(t.crop((0,ch*q//2,cw*q,ch*q//2+ch*q)).resize((cw,ch),Image.LANCZOS),float)/255
    lum=np.tile(L,(nr+1,nc+1))[:H,:W]; col=np.array([PINK,(38,20,29)],float)[np.kron(C,np.ones((ch,cw),int))]
    if col.shape[0]<H: col=np.pad(col,((0,H-col.shape[0]),(0,0),(0,0)),'edge')
    filo=(rumore(H,W,1,4)-.5)*.16+(rumore(H,W,3,5)-.5)*.14; y,x=np.mgrid[0:H,0:W]
    pieghe=1+.13*np.sin(x/190+y/900+.6)+.07*np.sin(x/71-y/500)+.05*np.sin(y/260)
    a=col*((.30+.78*lum+filo)*pieghe)[...,None]+((lum**3)*10)[...,None]
    im=Image.fromarray(np.clip(a,0,255).astype('uint8'))
    dx=(3*np.sin(y/120)+2*np.sin(x/160+y/240)).astype(int); dy=(4*np.sin(x/210)+2*np.sin(x/77)).astype(int); b=np.asarray(im); im=Image.fromarray(b[np.clip(y+dy,0,H-1),np.clip(x+dx,0,W-1)])
    # etichetta di stoffa cucita
    f1=ImageFont.truetype(f'{K}/gloock.ttf',38); f2=I(27,550); R=capo(D.get('testo',''),I(33,650),560)+['§'+r for r in capo(D.get('nota',''),f2,560)]
    lw=int(max([f1.getlength('Favorita News')]+[(f2 if r[0]=='§' else I(33,650)).getlength(r.strip('§')) for r in R]))+76; lh=92+40*len(R)
    e=Image.fromarray(carta(lw,lh,(250,236,241)).astype('uint8')).convert('RGBA'); d=ImageDraw.Draw(e)
    for xx in range(0,lw,4): d.line((xx,0,xx,lh),fill=(238,214,224,110))
    d.text((38,56),'Favorita News',font=f1,fill=INK,anchor='ls'); yy=100
    for r in R: d.text((38,yy),r.strip('§'),font=f2 if r[0]=='§' else I(33,650),fill=INK,anchor='ls'); yy+=40
    for xx in range(14,lw-20,18): [d.line((xx,z,xx+10,z),fill=(206,58,122),width=3) for z in (11,lh-12)]
    for z in range(14,lh-20,18): [d.line((xx,z,xx,z+10),fill=(206,58,122),width=3) for xx in (11,lw-12)]
    e=e.rotate(-1.6,Image.BICUBIC,expand=True); px,py=W-e.width-54,(H-360 if st else H-38)-e.height
    o=Image.new('L',(W,H)); o.paste(e.getchannel('A'),(px+5,py+10)); o=o.filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(v*.6)); im.paste((16,4,10),(0,0),o); im.paste(e,(px,py),e); return im

if __name__=='__main__':
    D=json.load(open(sys.argv[1],encoding='utf-8')); D['titolo']=[t.upper().replace("'",'’') for t in D['titolo']]
    for k in('testo','nota'): D[k]=D.get(k,'').replace("'",'’')
    if {'CONFERMATO':'rosa','VOCE':'nero'}.get(D.get('etichetta',''),D['tema'])!=D['tema']: sys.exit('CONFERMATO = rosa, VOCE = nero')
    fn={'manifesto':manifesto,'cifra':cifra,'sciarpa':sciarpa}[D['taglio']]
    for H,n in((1350,''),(1920,'-storia')): fn(D,1080,H,H==1920).save(f'{sys.argv[2]}{n}.jpg',quality=93); print('ok',sys.argv[2]+n)
