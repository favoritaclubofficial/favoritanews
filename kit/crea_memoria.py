# Serie "Memoria rosanero": ogni grafica e' un oggetto, con un'idea sola e una data vera.
# uso: python3 kit/crea_memoria.py dati.json prefisso  -> prefisso.jpg (1080x1350) e prefisso-storia.jpg (1080x1920)
# dati: {"tipo":"...", "nota":"Fonte: ...", + i campi del tipo}. Esempi pronti in kit/esempi/memoria-*.json
# bicchiere: sopra, alto, basso, frase      biglietto: gara, data, casa, gol_casa, ospiti, gol_ospiti, righe[[nome,valore] x3], tagliando[grande,piccolo]
# folla: numero (testo), righe, colonne (righe x colonne = numero esatto), lettera, titolo, frase
# scala: titolo, lettere[[lettera,anno] x4, l'ultima e' quella che manca], frase
# tempo: minuti, svolta (minuto in cui la pagina diventa nera), titolo[], frase, dopo[], segni[[minuto,testo]]
# maioliche: riga1 (4 segni), riga2 (4 segni), frase      solorosa: foto, posizione, titolo[], frase      targa: righe[], frase
# album: titolo[], nomi[[COGNOME,club] x4], frase (voci di mercato)   trattativa: nome, stato 1-4, sopra, frase (il cognome si riempie quanto e' avanti)
# notizia: tema rosa|nero, etichetta, data, titolo[2-4 righe corte, oppure [riga,larghezza]], frase   classifica: cifra, sopra, gruppi[[n,nome] x3], frase (21 partite al massimo)
# listino: titolo[], righe[[nome,prezzo] x3], frase      pronostico: titolo, casa, ospiti, frase
# "storia": {...} facoltativo, campi diversi solo nella storia (per esempio "frase":"Vota nei commenti del post")
# In basso a sinistra non c'e' mai testo: Instagram ci scrive sopra le visualizzazioni. Font: Archivo stretto, Gloock solo per il marchio e la targa.
import json,sys,os,html,base64,io
import numpy as np
from PIL import Image,ImageFilter
from playwright.sync_api import sync_playwright
K=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(sys.argv[1],encoding='utf-8')); out=sys.argv[2]
e=lambda s:html.escape(str(s).replace("'",'’')); INK='#180810'; PINK='#f6accb'; AV='#f5ebe3'
CSS='''@font-face{font-family:A;src:url("file://%s/archivo.ttf");font-weight:100 900;font-stretch:62%% 125%%}@font-face{font-family:G;src:url("file://%s/gloock.ttf")}@font-face{font-family:I;src:url("file://%s/instrument.ttf");font-weight:400 700}
*{box-sizing:border-box;margin:0}body{width:1080px;overflow:hidden;position:relative;font-family:I;font-weight:550}
.q{position:absolute;left:0;width:1080px;height:1350px}.a{position:absolute}.x{font-family:A;font-weight:900;font-stretch:62%%;line-height:.8;white-space:nowrap}
.f{display:inline-block;white-space:nowrap}.p{position:absolute;right:60px;bottom:50px;text-align:right;max-width:600px;font-size:26px;line-height:1.25}.p b{display:block;font:400 40px/1.2 G}'''%(K,K,K)
def piede(c): return f'<div class=p style="color:{c}"><b>Favorita News</b>{e(D.get("nota",""))}</div>'
def R(t,w,mx=900,st=''): return f'<span class="x f" data-w={w} data-max={mx} style="{st}">{e(t)}</span>'
GR='<svg class=a width=1080 height=1920 style="left:0;top:0;mix-blend-mode:multiply;opacity:%s;pointer-events:none"><filter id=n><feTurbulence type=fractalNoise baseFrequency="%s" numOctaves=3 seed=4 /><feColorMatrix values="0 0 0 0 .1  0 0 0 0 .03  0 0 0 0 .07  1.6 0 0 0 -.62"/></filter><rect width=1080 height=1920 filter="url(#n)"/></svg>'
def bicchiere(H):
    return AV,f'''<div class=a style="left:60px;right:60px;top:62px;font-size:44px;line-height:1.18;color:{INK}">{e(D["sopra"])}</div>
<svg class=a style="left:0;top:0" width=1080 height=1350 viewBox="0 0 1080 1350"><defs><clipPath id=v><path d="M118 262L962 262L890 1120Q886 1152 850 1152L230 1152Q194 1152 190 1120Z"/></clipPath></defs>
<g clip-path="url(#v)"><rect y=318 width=1080 height=1000 fill="{PINK}"/><path d="M0 742Q300 712 540 742T1080 738V1350H0Z" fill="{INK}"/><path d="M0 742Q300 712 540 742T1080 738" fill=none stroke="#b04a7c" stroke-width=10 /></g>
<path d="M104 250L176 1124Q180 1166 226 1166L854 1166Q900 1166 904 1124L976 250" fill=none stroke="{INK}" stroke-width=12 stroke-linejoin=round stroke-linecap=round /><path d="M158 352L181 650" stroke="#fff" stroke-width=12 stroke-linecap=round opacity=.8 /></svg>
<div class=a style="left:0;right:0;top:404px;text-align:center;color:{INK}">{R(D["alto"],640,390)}</div><div class=a style="left:0;right:0;top:812px;text-align:center;color:{PINK}">{R(D["basso"],600,390)}</div>'''+piede(INK)
def biglietto(H):
    g=''.join(f'<path d="M-20 {y}'+''.join(f'Q{x+30} {y+(26 if (x//60)%2 else -26)} {x+60} {y}' for x in range(-20,1000,60))+f'" fill=none stroke="#c94f88" stroke-width=1.6 opacity=.5 />' for y in range(-10,1100,13))
    r=''.join(f'<div><div style="font-size:25px">{e(a)}</div><div style="font-weight:700;font-size:35px;line-height:1.1;margin-top:4px">{e(b)}</div></div>' for a,b in D['righe'])
    return INK,f'''<div class=a style="left:88px;top:60px;width:888px;transform:rotate(-4deg);transform-origin:50% 50%"><div class=a style="inset:0 0 auto 0;height:800px;background:{PINK};overflow:hidden;-webkit-mask:radial-gradient(circle 15px at 50% 100%,#0000 98%,#000) -22px 0/44px 100%"><svg width=900 height=1100 style="position:absolute">{g}</svg>
<div class=a style="inset:34px;border:5px solid {INK};background:{PINK}e8;padding:30px 34px;color:{INK}"><div style="display:flex;justify-content:space-between;font-size:31px;font-weight:650"><span>{e(D["gara"])}</span><span>{e(D["data"])}</span></div>
<div style="display:flex;justify-content:space-between;align-items:flex-end;margin-top:44px">{R(D["casa"],545,210)}{R(D["gol_casa"],200,210)}</div><div style="display:flex;justify-content:space-between;align-items:flex-end;margin-top:34px;border-top:5px solid;padding-top:34px">{R(D["ospiti"],545,210)}{R(D["gol_ospiti"],200,210)}</div>
<div style="display:grid;grid-template-columns:1fr 1.25fr 1fr;gap:24px;border-top:5px solid;margin-top:34px;padding-top:22px">{r}</div></div></div>
<div class=a style="left:2px;top:842px;width:850px;height:250px;background:{AV};transform:rotate(6.5deg);color:{INK};padding:36px 40px;-webkit-mask:radial-gradient(circle 15px at 50% 0,#0000 98%,#000) -22px 0/44px 100%;display:flex;align-items:center;justify-content:space-between">{R(D["tagliando"][0],430,230)}<div style="font-size:36px;line-height:1.15;width:270px;font-weight:650">{e(D["tagliando"][1])}</div></div></div>'''+GR%('.55','.7')+piede(PINK)
def folla(H):
    n=int(D['numero'].replace('.','')); assert D['righe']*D['colonne']==n,'righe x colonne deve fare '+D['numero']
    return PINK,f'''<div class=a style="left:54px;top:54px;color:{INK}">{R(D["titolo"],972,150)}</div><canvas id=c class=a style="left:0;top:0" width=2160 height=2700></canvas>
<div class=a style="left:54px;top:1140px;width:500px;font-size:36px;line-height:1.15;color:{INK};display:none"></div><div class=a style="right:60px;bottom:136px;width:900px;text-align:right;font-size:38px;line-height:1.16;font-weight:650;color:{INK}">{e(D["frase"])}</div><script>window.dopo=()=>{{const c=document.getElementById('c');c.style.width='1080px';c.style.height='1350px';const g=c.getContext('2d'),NR={D["righe"]},NC={D["colonne"]},W=972*2,T=2*196,HH=2*930,sx=W/NC,sy=HH/NR;
const o=document.createElement('canvas');o.width=NC*6;o.height=Math.round(NC*6*HH/W);const h=o.getContext('2d');h.font='900 1000px A';h.fontStretch='normal';const m=h.measureText('{e(D["lettera"])}'),a=m.actualBoundingBoxAscent,k=(o.height*.86)/a,kx=(o.width*.74)/(m.actualBoundingBoxRight+m.actualBoundingBoxLeft);h.translate(o.width*.13+m.actualBoundingBoxLeft*kx,o.height*.93);h.scale(kx,k);h.fillText('{e(D["lettera"])}',0,0);
const d=h.getImageData(0,0,o.width,o.height).data;let s=7;const r=()=>(s=(s*16807)%2147483647)/2147483647;let t=0;for(let y=0;y<NR;y++)for(let x=0;x<NC;x++){{const px=Math.floor((x+.5)/NC*o.width),py=Math.floor((y+.5)/NR*o.height),i=d[(py*o.width+px)*4+3]>120;g.fillStyle=i?'{INK}':'#d9789f';g.beginPath();g.arc(108+(x+.5)*sx+(r()-.5)*2.4,T+(y+.5)*sy+(r()-.5)*2.4,i?4.9:2.6,0,7);g.fill();t++}}
const X=108+(NC*.305)*sx,Y=T+NR*.68*sy;g.fillStyle='#fff';g.beginPath();g.arc(X,Y,15,0,7);g.fill();g.strokeStyle='#fff';g.lineWidth=5;g.beginPath();g.arc(X,Y,34,0,7);g.stroke();if(t!=={n})throw 'punti '+t}}</script>'''+piede(INK)
def scala(H):
    L=D['lettere']; z=[(60,905,230),(250,740,330),(470,540,440),(0,0,0)]; o=''
    for i,(l,a) in enumerate(L[:3]):
        x,y,s=z[i]; o+=f'<text x={x} y={y+s*.74} font-size={s} fill="{INK}">{e(l)}</text>'
        o+=f'<text x={x+4} y={y+s*.74+46} style="font:600 34px I" fill="{INK}">{e(a)}</text>'
    o+=f'<text x=722 y=790 font-size=470 fill="none" stroke="{INK}" stroke-width=6 stroke-dasharray="22 15">{e(L[3][0])}</text><text x=884 y=846 style="font:700 44px I" fill="{INK}">{e(L[3][1])}</text>'
    return PINK,f'''<svg class=a style="left:0;top:0;font-family:A;font-weight:900;font-stretch:62%" width=1080 height=1350>{o}</svg><div class=a style="left:60px;top:66px;color:{INK}">{''.join('<div style="margin-bottom:22px">'+R(t,560,190)+'</div>' for t in D["titolo"])}</div>
<div class=a style="right:60px;top:1010px;width:610px;text-align:right;font-size:42px;line-height:1.16;color:{INK}">{e(D["frase"])}</div>'''+piede(INK)
def tempo(H):
    y=1350*D['svolta']/D['minuti']; q=1350/D['minuti']; t=''
    for m in range(1,D['minuti']): t+=f'<rect x={1080-(70 if m%15==0 else 34)} y={m*q-1.5} width=70 height=3 fill="{INK if m<D["svolta"] else PINK}"/>'
    for m,s in D['segni']: t+=f'<text x=990 y={max(44,m*q+11)} text-anchor=end style="font:650 32px I" fill="{INK if m<D["svolta"] else PINK}">{e(s)}</text>'
    return (PINK,INK),f'''<div class=a style="left:0;right:0;top:0;height:{y}px;background:{PINK}"></div><div class=a style="inset:{y}px 0 0 0;background:{INK}"></div><svg class=a style="left:0;top:0" width=1080 height=1350>{t}</svg><div class=a style="left:60px;top:130px;color:{INK}">{''.join('<div style="margin-bottom:30px">'+R(r,740,300)+'</div>' for r in D["titolo"])}<div style="font-size:42px;line-height:1.18;width:700px;margin-top:36px">{e(D["frase"])}</div></div>
<div class=a style="left:60px;top:{y+44}px;color:{PINK}">{''.join('<div style="margin-bottom:16px">'+R(r,560,92)+'</div>' for r in D["dopo"])}</div>'''+piede(PINK)
def maioliche(H):
    def orn(x,y,r,k):
        a,b=(PINK,INK) if k else (AV,'#c94f88')
        return f'''<g transform="translate({x} {y}) rotate({r} 135 135)"><rect width=270 height=270 fill="{a}"/><path d="M0 0H170A170 170 0 0 1 0 170Z" fill="{b}"/><path d="M0 0H118A118 118 0 0 1 0 118Z" fill="{a}"/><path d="M0 0H66A66 66 0 0 1 0 66Z" fill="{b}"/><path d="M270 270V150A120 120 0 0 0 150 270Z" fill="{INK if k else PINK}"/><path d="M270 270V214A56 56 0 0 0 214 270Z" fill="{a}"/><path d="M135 135q62 -14 78 -78q-64 16 -78 78q-62 14 -78 78q64 -16 78 -78" fill="{'#c94f88' if k else INK}"/></g>'''
    s=''; off=int((H-1350)/2)
    for j in range(-2,7):
        for i in range(4):
            x,y=i*270,j*270
            if j in(1,2):
                c=D['riga1' if j==1 else 'riga2'][i]; n=(i+j)%2; s+=f'<rect x={x} y={y} width=270 height=270 fill="{INK if n else AV}"/><text x={x+135} y={y+226} text-anchor=middle font-size=262 style="font-family:A;font-weight:900;font-stretch:72%" fill="{PINK if n else INK}">{e(c)}</text>'
            elif j==3: s+=f'<rect x={x} y={y} width=270 height=270 fill="{PINK}"/>'
            else: s+=orn(x,y,[[0,90],[270,180]][j%2][i%2],(j//2+i//2)%2)
    s+=''.join(f'<rect x={i*270+3} y={j*270+3} width=264 height=264 rx=5 fill="url(#sm)" stroke="#fff" stroke-opacity=.35 stroke-width=2 />' for i in range(4) for j in range(-2,7))
    s+=''.join(f'<path d="M{i*270} -600V2000" stroke="#8b6b74" stroke-width=5 />' for i in range(1,4))+''.join(f'<path d="M0 {j*270}H1080" stroke="#8b6b74" stroke-width=5 />' for j in range(-2,7))
    return AV,f'''<svg class=a style="left:0;top:0;overflow:visible" width=1080 height=1350><defs><linearGradient id=sm x1=0 y1=0 x2=1 y2=1><stop offset=0 stop-color="#fff" stop-opacity=.32 /><stop offset=.3 stop-color="#fff" stop-opacity=0 /><stop offset=1 stop-color="#3a0c22" stop-opacity=.2 /></linearGradient></defs>{s}</svg>
<div class=a style="left:0;top:812px;width:1080px;height:265px;background:{PINK};display:flex;align-items:center;padding:0 54px;font-size:54px;line-height:1.1;font-weight:700;color:{INK}">{e(D["frase"])}</div><div class=a style="right:0;top:1080px;width:540px;height:270px;background:{INK};border:5px solid #8b6b74"></div><div class=a style="right:0;top:1080px;width:540px;height:270px;display:flex;flex-direction:column;justify-content:center;padding:0 50px;color:{PINK};font-size:28px;line-height:1.25"><span style="font:48px/1.3 G">Favorita News</span>{e(D.get("nota",""))}</div>'''
def solorosa(H):
    im=Image.open(D['foto']).convert('RGB'); k=max(1080/im.width,H/im.height)*D.get('zoom',1); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    x=int((im.width-1080)*D.get('centro',.5)); y=int((im.height-H)*D.get('su',.5)); im=im.crop((x,y,x+1080,y+H)); a=np.asarray(im,float)/255
    h,s,v=[np.asarray(c,float) for c in im.convert('HSV').split()]; m=((h>205)&(h<248)&(s>38)&(v>60)).astype('uint8')*255
    m=np.asarray(Image.fromarray(m).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(1.2)),float)[...,None]/255
    g=(a@[.3,.59,.11])[...,None]; g=np.clip((g-.5)*1.25+.43,0,1)*np.array([1,.97,.98]); l=(a@[.3,.59,.11])[...,None]; ro=np.clip(np.array([1.0,.42,.68])*(.35+l*1.15),0,1)
    b=io.BytesIO(); Image.fromarray(((g*(1-m)+ro*m)*(1-.62*np.clip(1-(np.arange(H)[:,None,None]-(H-1350)/2)/620,0,1))*255).astype('uint8')).save(b,'JPEG',quality=95); u='data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode(); o=-int((H-1350)/2)
    return INK,f'''<img src="{u}" class=a style="left:0;top:{o}px"><div class=a style="left:60px;top:70px;color:#fff">{''.join('<div style="margin-bottom:24px">'+R(t,w,230)+'</div>' for t,w in D["titolo"])}</div><div class=a style="left:0;right:0;bottom:{o}px;height:{170-o}px;background:{INK}"></div><div class=p style="color:{PINK};bottom:34px;max-width:860px;font-size:32px"><b>Favorita News</b>{e(D["frase"])}</div>'''
def targa(H):
    r=''.join(f'<div style="font-size:{s}px;line-height:1.12;margin:{m}px 0">{e(t)}</div>' for t,s,m in D['righe'])
    v=''.join(f'<i class=a style="{p};width:46px;height:46px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fbe2b5,#a8793a 55%,#5b3c14);box-shadow:3px 5px 8px #0007"></i>' for p in('left:34px;top:34px','right:34px;top:34px','left:34px;bottom:34px','right:34px;bottom:34px'))
    return PINK,f'''<svg class=a style="left:0;top:-300px" width=1080 height=1950><filter id=mu><feTurbulence type=fractalNoise baseFrequency=".018 .022" numOctaves=5 seed=8 /><feDiffuseLighting surfaceScale=5 lighting-color="#f3a6c5"><feDistantLight azimuth=235 elevation=62 /></feDiffuseLighting></filter><rect width=1080 height=1950 filter="url(#mu)"/></svg>
<div class=a style="left:84px;top:130px;width:912px;height:960px;box-shadow:10px 16px 26px #2a0618aa,inset 3px 3px 0 #fff,inset -4px -4px 0 #a99a98;background:#efe9e5;overflow:hidden"><svg class=a width=912 height=960 style="left:0;top:0"><filter id=ma><feTurbulence type=turbulence baseFrequency=".004 .009" numOctaves=5 seed=21 /><feColorMatrix values="0 0 0 0 .42  0 0 0 0 .36  0 0 0 0 .4  -5 0 0 0 .78"/></filter><rect width=912 height=960 filter="url(#ma)" opacity=.55 /></svg>{v}
<div class=a style="inset:0;display:flex;flex-direction:column;justify-content:center;text-align:center;font-family:G;color:#35111f;text-shadow:1px 2px 0 #fff,-1px -1px 0 #0005;padding:0 70px">{r}</div></div><div class=p style="color:{INK};font-weight:650"><b>Favorita News</b>{e(D.get("nota",""))}</div>'''

def album(H):
    c=''
    for i,(n,t) in enumerate(D['nomi']):
        x,y=60+(i%2)*492,360+(i//2)*385
        c+=f'''<div class=a style="left:{x}px;top:{y}px;width:468px;height:361px;color:{PINK}"><svg class=a width=468 height=361 style="left:0;top:0"><rect x=3 y=3 width=462 height=355 fill=none stroke="{PINK}" stroke-width=5 stroke-dasharray="22 15"/></svg><div class=a style="left:32px;top:34px">{R(str(i+1),200,190)}</div><div class=a style="left:32px;bottom:72px;color:#fff">{R(n,404,120)}</div><div class=a style="left:32px;bottom:24px;font-size:31px">{e(t)}</div></div>'''
    return INK,f'''<div class=a style="left:60px;top:60px;color:#fff">{''.join('<div style="margin-bottom:22px">'+R(t,960,150)+'</div>' for t in D["titolo"])}</div>{c}<div class=a style="right:60px;bottom:{146 if D.get("nota") else 110}px;width:900px;text-align:right;font-size:36px;font-weight:650;line-height:1.16;color:{PINK}">{e(D["frase"])}</div>'''+piede(PINK)
def trattativa(H):
    # il cognome si riempie quanto e' avanti la trattativa: 1 accostato, 2 contatti, 3 offerta, 4 ufficiale
    st=D['stato']; rosa=st==4; bg,c=(PINK,INK) if rosa else (INK,PINK); q=250; n=''.join(f'<text x={60+i*q} y=905 style="font:{750 if i<st else 500} 32px I" fill="{c}" opacity={1 if i<st else .6}>{t}</text><rect x={60+i*q} y=850 width=226 height=10 fill="{c}" opacity={1 if i<st else .28} />' for i,t in enumerate(['Accostato','Contatti','Offerta','Ufficiale']))
    return bg,f'''<div class=a style="left:60px;top:66px;width:900px;font-size:44px;line-height:1.16;color:{c}">{e(D["sopra"])}</div><svg class=a width=1080 height=1350 style="left:0;top:0"><defs><clipPath id=k><rect x=0 y=0 width={60+960*st/4} height=1350 /></clipPath><clipPath id=k2><rect x={60+960*st/4} y=0 width=1080 height=1350 /></clipPath></defs><g style="font-family:A;font-weight:900;font-stretch:62%"><g clip-path="url(#k2)"><text class=nome x=60 y=790 fill=none stroke="{c}" stroke-width=5 stroke-dasharray="20 13" vector-effect=non-scaling-stroke>{e(D["nome"])}</text></g><g clip-path="url(#k)"><text class=nome x=60 y=790 fill="{INK if rosa else '#fff'}">{e(D["nome"])}</text></g></g>{n}</svg>
<div class=a style="left:60px;right:60px;top:970px;font-size:44px;line-height:1.18;color:{c}">{e(D["frase"])}</div><script>window.dopo=()=>{{for(const t of document.querySelectorAll('.nome')){{t.setAttribute('font-size',200);const w=t.getComputedTextLength(),kx=960/w,ky=Math.min(560/(200*.72),kx*2.6);t.setAttribute('x',0);t.setAttribute('y',0);t.setAttribute('transform',`translate(60 800) scale(${{kx}} ${{ky}})`)}}}}</script>'''+piede(c)
def notizia(H):
    nero=D.get('tema')=='nero'; bg,c=(INK,PINK) if nero else (PINK,INK); t=[x if isinstance(x,list) else [x,960] for x in D['titolo']]
    return bg,f'''<div class=a style="left:60px;right:60px;top:62px;font-size:40px;font-weight:650;color:{c};display:flex;justify-content:space-between"><span>{e(D.get("etichetta",""))}</span><span>{e(D.get("data",""))}</span></div><div class="a alto" data-h=860 style="left:60px;top:170px;color:{'#fff' if nero else INK}">{''.join('<div class=rg>'+R(a,w,520)+'</div>' for a,w in t)}</div><div class=a style="left:60px;right:60px;top:1050px;font-size:44px;line-height:1.16;color:{c}">{e(D["frase"])}</div>'''+piede(c)
def classifica(H):
    o='';i=0
    for k,(n,lab) in enumerate(D['gruppi']):
        for j in range(n):
            x,y=60+i%7*139,590+i//7*139
            o+=(f'<circle cx={x+60} cy={y+60} r=60 fill="{INK}"/>' if k==0 else f'<circle cx={x+60} cy={y+60} r=57 fill=none stroke="{INK}" stroke-width=6 /><path d="M{x+60} {y+3}A57 57 0 0 0 {x+60} {y+117}Z" fill="{INK}"/>' if k==1 else f'<circle cx={x+60} cy={y+60} r=56 fill=none stroke="{INK}" stroke-width=6 stroke-dasharray="20 13"/>'); i+=1
    return PINK,f'''<div class=a style="left:60px;top:70px;color:{INK}">{R(D["cifra"],500,540)}</div><div class=a style="left:540px;top:78px;width:480px;font-size:46px;line-height:1.14;font-weight:650;color:{INK}">{e(D["sopra"])}</div><svg class=a width=1080 height=1350 style="left:0;top:0">{o}</svg><div class=a style="left:60px;right:60px;top:1035px;font-size:42px;line-height:1.18;color:{INK}">{e(D["frase"])}</div>'''+piede(INK)
def listino(H):
    r=''.join(f'<div style="display:flex;align-items:flex-end;justify-content:space-between;border-top:6px solid;padding:32px 0 32px"><span style="font-size:46px;font-weight:650;line-height:1">{e(a)}</span>{R(b,420,210)}</div>' for a,b in D['righe'])
    return PINK,f'''<div class=a style="left:60px;right:60px;top:66px;color:{INK}">{''.join('<div style="margin-bottom:22px">'+R(t,960,170)+'</div>' for t in D["titolo"])}<div style="margin-top:44px">{r}<div style="border-top:6px solid;padding-top:24px;font-size:36px">{e(D["frase"])}</div></div></div>'''+piede(INK)
def pronostico(H):
    b=lambda x:f'<rect x={x} y=430 width=390 height=440 fill=none stroke="{PINK}" stroke-width=7 stroke-dasharray="26 17"/><text x={x+195} y=745 text-anchor=middle font-size=260 fill="{PINK}" style="font-family:A;font-weight:900;font-stretch:62%">?</text>'
    return INK,f'''<div class=a style="left:60px;top:70px;color:#fff">{R(D["titolo"],960,250)}</div><svg class=a width=1080 height=1350 style="left:0;top:0">{b(60)}{b(630)}<rect x=500 y=636 width=80 height=28 fill="{PINK}"/></svg><div class=a style="left:60px;width:390px;top:900px;text-align:center;color:{PINK}">{R(D["casa"],390,90)}</div><div class=a style="left:630px;width:390px;top:900px;text-align:center;color:{PINK}">{R(D["ospiti"],390,90)}</div><div class=a style="left:60px;right:60px;top:1030px;font-size:42px;line-height:1.18;color:{PINK}">{e(D["frase"])}</div>'''+piede(PINK)
JS='''async()=>{await document.fonts.load('900 50px A');await document.fonts.load('50px G');await document.fonts.load('600 50px I');await document.fonts.ready;
for(const x of document.querySelectorAll('.f')){let f=+x.dataset.max;x.style.fontSize=f+'px';while(x.offsetWidth>+x.dataset.w&&f>30){f-=2;x.style.fontSize=f+'px'}}for(const b of document.querySelectorAll('.alto')){const r=[...b.querySelectorAll('.rg')],g=26;let h=0;for(const x of r){const f=x.firstChild,z=parseFloat(f.style.fontSize);h+=z*.72}let k=Math.min(1.5,(+b.dataset.h-g*(r.length-1))/h);let y=0;for(const x of r){const f=x.firstChild,z=parseFloat(f.style.fontSize);x.style.cssText=`position:absolute;left:0;top:${y-z*k*.04}px;transform-origin:0 0;transform:scaleY(${k})`;y+=z*.72*k+g}}if(window.dopo)dopo();await new Promise(r=>setTimeout(r,300))}'''
fn=dict(bicchiere=bicchiere,biglietto=biglietto,folla=folla,scala=scala,tempo=tempo,maioliche=maioliche,solorosa=solorosa,targa=targa,album=album,trattativa=trattativa,notizia=notizia,classifica=classifica,listino=listino,pronostico=pronostico)[D['tipo']]; B0=dict(D)
with sync_playwright() as P:
    b=P.chromium.launch(); pg=b.new_page(); pg.on('pageerror',lambda x:sys.exit(str(x))); tmp=os.path.abspath(out+'-tmp.html')
    for H,n in((1350,''),(1920,'-storia')):
        D=dict(B0,**(B0.get('storia',{}) if H==1920 else {})); c,h=fn(H); bg=c if isinstance(c,str) else f'linear-gradient({c[0]} 50%,{c[1]} 50%)'; pg.set_viewport_size(dict(width=1080,height=H))
        open(tmp,'w',encoding='utf-8').write(f'<!doctype html><meta charset=utf-8><style>{CSS}</style><body style="height:{H}px;background:{bg}"><div class=q style="top:{(H-1350)//2}px">{h}</div>')
        pg.goto('file://'+tmp); pg.evaluate(JS); pg.screenshot(path=f'{out}{n}.jpg',type='jpeg',quality=94)
    os.remove(tmp); b.close(); print('ok',out)
