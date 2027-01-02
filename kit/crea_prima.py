# Copertina "prima pagina" e storia animata di Favorita News.
# Va nella cartella kit/, accanto ad archivo.ttf e gloock.ttf.
# uso: python3 kit/crea_prima.py dati.json prefisso
# crea: prefisso.jpg (post 1080x1350), prefisso.mp4 (storia animata 1080x1920), prefisso-storia.jpg (ultimo fotogramma, per il controllo)
# dati: {"tema":"rosa|nero", "etichetta":"CONFERMATO|VOCE", "data":"1 gennaio 2027",
#        "titolo":["RIGA 1","RIGA 2","PARTE FORTE"], "nota":"Fonte: ...", "invito":"Il post è sul profilo",
#        "foto":"foto/giuseppe/x.jpg", "su":0.3, "zoom":1.0, "centro":0.5}
# titolo: 2-4 righe corte, l'ultima e' quella evidenziata. Va bene anche una stringa con \n.
# rosa = confermato, nero = voce: se tema ed etichetta non vanno d'accordo lo script si ferma.
# foto: "su" 0-1 quale parte tenere in verticale (0 = alto, 1 = basso), "centro" 0-1 in orizzontale, "zoom" 1-2
import json,os,shutil,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
K=os.path.dirname(os.path.abspath(__file__))
INK=(24,8,16); PINK=(247,178,207); CH=(255,221,234); W=(255,255,255)
T={'nero':dict(bg=INK,tit=W,tx=CH,box=PINK,bt=INK),'rosa':dict(bg=PINK,tit=INK,tx=INK,box=INK,bt=PINK)}
M=60; L=1080-2*M; PAD=26; GAP=22   # margine, larghezza utile, bordo della fascia, spazio fra le righe

def A(s,w=800,x=82):
    if x>=90: f=ImageFont.truetype(f'{K}/instrument.ttf',int(s)); f.set_variation_by_axes([max(400,min(700,w)) if b'eight' in a['name'] else 100 for a in f.get_variation_axes()]); return f
    f=ImageFont.truetype(f'{K}/archivo.ttf',int(s))
    f.set_variation_by_axes([w if b'eight' in a['name'] else x for a in f.get_variation_axes()]); return f
def G(s): return ImageFont.truetype(f'{K}/gloock.ttf',int(s))
def adatta(t,w,mx,mn,peso,larg):
    for s in range(int(mx),mn-1,-2):
        f=A(s,peso,larg)
        if f.getlength(t)<=w: return f
    sys.exit('Riga troppo lunga, accorciala: '+t)
def capo(t,f,w):
    o=[]; c=''
    for p in t.split():
        n=(c+' '+p).strip()
        if c and f.getlength(n)>w: o.append(c); c=p
        else: c=n
    return o+[c] if c else o

def leggi(p):
    D=json.load(open(p,encoding='utf-8')); t=D.get('titolo','')
    t=t.split('\n') if isinstance(t,str) else t
    D['titolo']=[r.strip().upper().replace("'",'’') for r in t if r.strip()]
    if not 2<=len(D['titolo'])<=4: sys.exit('Il titolo deve avere da 2 a 4 righe')
    for k in ('etichetta','data','nota','invito'): D[k]=str(D.get(k,'')).replace("'",'’')
    D['etichetta']=D['etichetta'].upper()
    if D.get('tema') not in T: sys.exit('tema deve essere "rosa" (confermato) o "nero" (voce)')
    if {'CONFERMATO':'rosa','VOCE':'nero'}.get(D['etichetta'])!=D['tema']: sys.exit('Etichetta e tema non vanno d’accordo: CONFERMATO = rosa, VOCE = nero')
    if not D['nota']: sys.exit('Manca la fonte nel campo "nota"')
    if not D.get('foto') or not os.path.exists(D['foto']): sys.exit('Foto non trovata: '+str(D.get('foto')))
    return D

def misura(D,alto,basso):
    """Impagina dal basso: nota, righe del titolo, poi la foto prende tutto lo spazio che resta."""
    nf=A(31,540,95); note=capo(D['nota'],nf,L); y=basso-len(note)*42; ny=y; y-=34
    spazio=(basso-alto)*.60-len(note)*42-34
    for mx in range(270,90,-6):   # il corpo massimo scende finche' il titolo lascia alla foto almeno il 40%
        righe=[]; n=len(D['titolo'])
        for i,t in enumerate(D['titolo']):
            u=i==n-1; f=adatta(t,L-(2*PAD if u else 0),mx,60,900,66); b=f.getbbox(t,anchor='ls'); righe.append((t,f,b,-b[1]+(2*PAD if u else 0)))
        h=sum(r[3] for r in righe)+GAP*(n-1)
        if h<=spazio: break
    else: sys.exit('Titolo troppo alto: meno righe')
    y-=h; ty=y; out=[]
    for r in righe: out.append((*r,y)); y+=r[3]+GAP
    return dict(nf=nf,note=note,ny=ny,righe=out,taglio=int(ty-62))

def prepara_foto(D,w,h):
    im=Image.open(D['foto']).convert('RGB'); k=max(w/im.width,h/im.height)*max(1,D.get('zoom',1))
    im=im.resize((max(w,round(im.width*k)),max(h,round(im.height*k))),Image.LANCZOS)
    x=int((im.width-w)*D.get('centro',.5)); y=int((im.height-h)*D.get('su',.5)); return im.crop((x,y,x+w,y+h))

def riga(r,p,forte):
    """Una riga di titolo su fondo trasparente; l'ultima sta dentro la fascia piena."""
    t,f,b,h,_=r; w=b[2]-b[0]+(2*PAD if forte else 0); im=Image.new('RGBA',(int(w)+2,int(h)+12),(0,0,0,0)); d=ImageDraw.Draw(im)
    if forte: d.rectangle((0,0,w,h),fill=p['box'])
    o=PAD if forte else 0; d.text((o-b[0],o-b[1]),t,font=f,fill=p['bt'] if forte else p['tit'],anchor='ls'); return im

def fondo(D,p,H,alto,m,foto,zoom=1.0):
    """Foto, intestazione e cartellino: tutto cio' che non e' il titolo."""
    im=Image.new('RGB',(1080,H),p['bg']); fh=m['taglio']-alto
    if zoom>1:
        w,h=foto.size; a=w/zoom; b=h/zoom; foto=foto.resize((w,h),Image.BICUBIC,box=((w-a)/2,(h-b)/2,(w+a)/2,(h+b)/2))
    im.paste(foto,(0,alto)); d=ImageDraw.Draw(im); y=alto-46
    d.text((M,y),'Favorita News',font=G(54),fill=p['tx'],anchor='lm')
    d.text((1080-M,y),D['data'],font=A(32,600,95),fill=p['tx'],anchor='rm')
    f=A(38,820,88); w=f.getlength(D['etichetta'])+48; y=m['taglio']-36   # a cavallo fra foto e fondo
    d.rectangle((M,y,M+w,y+66),fill=p['box']); d.text((M+24,y+34),D['etichetta'],font=f,fill=p['bt'],anchor='lm'); return im

def nota(im,m,p,a=1.0):
    if a<=0: return
    c=tuple(round(x*a+y*(1-a)) for x,y in zip(p['tx'],p['bg'])); d=ImageDraw.Draw(im)
    for i,t in enumerate(m['note']): d.text((1080-M,m['ny']+i*42),t,font=m['nf'],fill=c,anchor='ra')

def post(D,p,out):
    alto=92; m=misura(D,alto,1350-86); foto=prepara_foto(D,1080,m['taglio']-alto); im=fondo(D,p,1350,alto,m,foto)
    for i,r in enumerate(m['righe']): q=riga(r,p,i==len(m['righe'])-1); im.paste(q,(M,int(r[4])),q)
    nota(im,m,p); im.save(out,quality=94); print('ok',out)

def ease(t): t=min(1,max(0,t)); return 1-(1-t)**4
def storia(D,p,out,fps=30,durata=7.0):
    # Instagram copre circa 250 px in alto e 320 in basso: li' niente testo
    alto=330; fine=1470 if D['invito'] else 1580
    m=misura(D,alto,fine); foto=prepara_foto(D,1080,m['taglio']-alto)
    righe=[riga(r,p,i==len(m['righe'])-1) for i,r in enumerate(m['righe'])]; n=len(righe)
    inizio=[.35+.28*i for i in range(n)]; inizio[-1]+=.25; tn=inizio[-1]+.6; ti=tn+.3
    def quadro(t):
        im=fondo(D,p,1920,alto,m,foto,1+.07*t/durata)
        for i,(q,r) in enumerate(zip(righe,m['righe'])):
            e=ease((t-inizio[i])/.6)
            if e<=0: continue
            if i==n-1: w=max(1,int(q.width*e)); q=q.crop((0,0,w,q.height)); im.paste(q,(M,int(r[4])),q)   # la fascia si srotola
            else: s=int(q.height*(1-e)); q=q.crop((0,0,q.width,max(1,q.height-s))); im.paste(q,(M,int(r[4])+s),q)   # le righe salgono
        nota(im,m,p,ease((t-tn)/.5)); e=ease((t-ti)/.5)
        if D['invito'] and e>0:
            d=ImageDraw.Draw(im); y=1500+int(40*(1-e)); d.rectangle((M,y,1080-M,y+100),outline=p['tx'],width=4)
            d.text((540,y+51),D['invito'],font=adatta(D['invito'],L-60,46,28,760,88),fill=p['tx'],anchor='mm')
        return im
    quadro(durata).save(out+'-storia.jpg',quality=94); print('ok',out+'-storia.jpg')
    ff=shutil.which('ffmpeg')
    if not ff:
        try: import imageio_ffmpeg; ff=imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError: sys.exit('Manca ffmpeg: video non creato, usa prefisso-storia.jpg oppure pip install imageio-ffmpeg')
    c=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(fps),'-i','-','-f','lavfi','-i','anullsrc=r=44100:cl=stereo',
       '-shortest','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart',out+'.mp4']
    P=subprocess.Popen(c,stdin=subprocess.PIPE)
    for i in range(int(fps*durata)): P.stdin.write(quadro(i/fps).tobytes())
    P.stdin.close()
    if P.wait(): sys.exit('ffmpeg ha dato errore')
    print('ok',out+'.mp4')

if __name__=='__main__':
    if len(sys.argv)!=3: sys.exit('uso: python3 kit/crea_prima.py dati.json prefisso')
    D=leggi(sys.argv[1]); p=T[D['tema']]; post(D,p,sys.argv[2]+'.jpg'); storia(D,p,sys.argv[2])
