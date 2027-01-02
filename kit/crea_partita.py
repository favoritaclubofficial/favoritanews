# Grafiche del giorno partita: gol, numeri (intervallo o finale), analisi.
# uso: python3 kit/crea_partita.py dati.json prefisso   -> prefisso-1.jpg, -2.jpg ... (post 1080x1350) e prefisso-1-storia.jpg ... (1080x1920)
# dati: {"casa":"PALERMO","ospiti":"EMPOLI","data":"9 gennaio 2027","gara":"Serie B, 20ª giornata","slide":[...]}
# gol:     {"tipo":"gol","ris":[1,0],"giocatore":"COGNOME","numero":9,"minuto":"36","testo":"Assist di ...","foto":"foto/giuseppe/x.jpg","giocatore_foto":""}
#          giocatore_foto: PNG scontornato in foto/giocatori/ (solo foto date dal proprietario). Se manca si disegna la maglia di spalle.
# numeri:  {"tipo":"numeri","titolo":"INTERVALLO|FINALE","ris":[0,1],"marcatori":[["casa|ospiti","36′ Cognome"]],"stat":[["Possesso",61,39,"%"], 3-5 righe],"nota":"Dati: ..."}
# analisi: {"tipo":"analisi","etichetta":"L’analisi","titolo":"","punti":[["Titolo breve","spiegazione"], 3],"chiusa":"","nota":"Fonti: ..."}
# Se un testo non entra, lo script si ferma e dice quale: accorcialo.
import json,sys,os,html
from playwright.sync_api import sync_playwright
K=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(sys.argv[1],encoding='utf-8')); out=sys.argv[2]
e=lambda s:html.escape(str(s).replace("'",'’'))
url=lambda p:'file://'+os.path.abspath(p)
CSS='''@font-face{font-family:A;src:url("file://%s/archivo.ttf");font-weight:100 900;font-stretch:62%% 125%%}@font-face{font-family:G;src:url("file://%s/gloock.ttf")}
*{box-sizing:border-box;margin:0}body{width:1080px;font-family:A;background:#180810;color:#fff;overflow:hidden;position:relative}
.pag{position:absolute;inset:0;padding:60px;display:flex;flex-direction:column}.storia .pag{padding:260px 60px 330px}
.testa{display:flex;justify-content:space-between;align-items:center;font-size:31px;font-weight:600;color:#ffdde6;z-index:5}.testa b{font:54px G}
.grande{font-weight:900;font-stretch:62%%;line-height:.8;white-space:nowrap}.fit{display:inline-block;white-space:nowrap}
.tab{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;font-weight:800;font-stretch:80%%;font-size:50px}.tab>:last-child{text-align:right}
.tab .r{font-weight:900;font-size:104px;line-height:1;font-stretch:75%%;padding:0 30px;font-variant-numeric:tabular-nums}
@font-face{font-family:I;src:url("file://%s/instrument.ttf");font-weight:400 700}.nota{font:500 27px/1.25 I;text-align:right;padding-left:400px}'''%(K,K,K)
def testa(): return f'<div class=testa><b>Favorita News</b><span>{e(D["data"])}</span></div>'
def maglia(nome,num):
    n=len(nome); fs=min(92,int(620/max(n,1)/.52))
    return f'''<svg viewBox="0 0 1000 1000" width="100%" height="100%"><defs>
<linearGradient id=b x1=0 x2=1><stop offset=0 stop-color="#c9628f"/><stop offset=.2 stop-color="#f29cc0"/><stop offset=.5 stop-color="#fbc4da"/><stop offset=.8 stop-color="#f29cc0"/><stop offset=1 stop-color="#b9527f"/></linearGradient>
<linearGradient id=sl x1=0 x2=1 y1=1 y2=0><stop offset=0 stop-color="#a8446f"/><stop offset=1 stop-color="#f3a3c5"/></linearGradient>
<linearGradient id=sr x1=1 x2=0 y1=1 y2=0><stop offset=0 stop-color="#8f3860"/><stop offset=1 stop-color="#f0a0c2"/></linearGradient>
<linearGradient id=g x1=0 x2=0 y1=0 y2=1><stop offset=0 stop-color="#fff" stop-opacity=".22"/><stop offset=.35 stop-color="#fff" stop-opacity="0"/><stop offset=1 stop-color="#5a1236" stop-opacity=".45"/></linearGradient>
<filter id=f x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="16"/></filter>
<clipPath id=c><path d="M350 52C420 92 580 92 650 52L815 118C800 260 790 420 800 1000L200 1000C210 420 200 260 185 118Z"/></clipPath></defs>
<path d="M185 118C110 160 62 300 12 520L190 580C205 500 212 440 214 380Z" fill="url(#sl)"/><path d="M12 520L190 580L197 545L21 486Z" fill="#180810"/>
<path d="M815 118C890 160 938 300 988 520L810 580C795 500 788 440 786 380Z" fill="url(#sr)"/><path d="M988 520L810 580L803 545L979 486Z" fill="#180810"/>
<g clip-path="url(#c)"><rect width=1000 height=1000 fill="url(#b)"/>
<g filter="url(#f)" fill=none stroke-linecap=round><path d="M215 330C300 420 300 620 250 1000" stroke="#8f2d5a" stroke-opacity=.5 stroke-width=34 /><path d="M785 330C700 430 715 640 760 1000" stroke="#8f2d5a" stroke-opacity=.55 stroke-width=36 /><path d="M300 180C380 250 400 300 395 400" stroke="#a03a68" stroke-opacity=.35 stroke-width=26 /><path d="M700 180C640 250 615 300 620 380" stroke="#a03a68" stroke-opacity=.35 stroke-width=26 /><path d="M345 560C360 720 350 860 330 1000" stroke="#fff" stroke-opacity=.4 stroke-width=26 /><path d="M655 600C640 760 655 880 668 1000" stroke="#fff" stroke-opacity=.32 stroke-width=24 /></g>
<rect width=1000 height=1000 fill="url(#g)"/></g>
<path d="M350 52C420 92 580 92 650 52L634 34C570 64 430 64 366 34Z" fill="#180810"/>
<path d="M185 118C200 260 212 340 214 400M815 118C800 260 788 340 786 400" fill=none stroke="#7c2950" stroke-opacity=.6 stroke-width=4 />
<text x=500 y=252 text-anchor=middle font-family=A font-weight=800 font-size={fs} style="font-stretch:78%;letter-spacing:3px" fill="#180810">{e(nome)}</text>
<text x=500 y=690 text-anchor=middle font-family=A font-weight=900 font-size=560 style="font-stretch:72%" fill="#180810">{e(num)}</text></svg>'''
def tab(ris): return f'<div class=tab><span>{e(D["casa"])}</span><span class=r>{ris[0]}-{ris[1]}</span><span>{e(D["ospiti"])}</span></div>'
def gol(s,st):
    H=1920 if st else 1350; top=245 if st else 0
    prot=f'<img src="{url(s["giocatore_foto"])}" style="width:100%;height:100%;object-fit:contain;object-position:bottom">' if s.get('giocatore_foto') else maglia(s['giocatore'],s['numero'])
    base=1530 if st else 1350; ph=430 if st else 505
    return f'''<div style="position:absolute;inset:0;background:url('{url(s["foto"])}') center/cover;filter:grayscale(1) contrast(1.15) brightness(.55)"></div>
<div style="position:absolute;inset:0;background:linear-gradient(#18081099,#d1437f88 45%,#180810 88%)"></div>
<div style="position:absolute;left:60px;right:60px;top:{top+50}px">{testa()}</div>
<div style="position:absolute;left:0;right:0;top:{top+150}px;text-align:center"><span class="grande fit" data-w=960 data-max=700 style="color:#fff;line-height:.74">GOL!</span></div>
<div style="position:absolute;left:{180 if st else 150}px;width:{720 if st else 780}px;height:{720 if st else 780}px;top:{top+330}px;filter:drop-shadow(0 20px 50px #000b)">{prot}</div>
<div class=pan style="position:absolute;left:0;right:0;top:{base-ph}px;height:{H-base+ph}px;background:#f7b2cf;color:#180810;padding:40px 60px">
<div style="display:flex;align-items:center;gap:30px;height:150px"><span style="background:#180810;color:#f7b2cf;font-weight:900;font-stretch:75%;font-size:92px;line-height:1;padding:24px 26px">{e(s["minuto"])}′</span><span class="grande fit" data-w={960-250} data-max=190>{e(s["giocatore"])}</span></div>
<div class=uno style="font-size:36px;font-weight:600;margin:22px 0 20px">{e(s["testo"])}</div><div style="border-top:5px solid #180810;padding-top:16px">{tab(s["ris"])}</div></div>'''
def numeri(s,st):
    c=''.join(f'<div>{e(t)}</div>' for q,t in s['marcatori'] if q=='casa'); o=''.join(f'<div>{e(t)}</div>' for q,t in s['marcatori'] if q=='ospiti')
    rosa=0 if D['casa']=='PALERMO' else 1; r=''
    for n,a,b,*u in s['stat']:
        u=u[0] if u else ''; t=(a+b) or 1; col=lambda i:'#f7b2cf' if i==rosa else '#7b5567'
        r+=f'''<div><div style="display:flex;justify-content:space-between;align-items:baseline;font-weight:850;font-size:50px;font-stretch:82%"><span>{a}{u}</span><span style="font-size:33px;font-weight:550;font-stretch:95%;color:#ffdde6">{e(n)}</span><span>{b}{u}</span></div>
<div style="display:flex;gap:8px;height:18px;margin-top:8px"><i style="flex:{a/t};background:{col(0)}"></i><i style="flex:{b/t};background:{col(1)}"></i></div></div>'''
    return f'''<div class=pag>{testa()}<div style="margin:44px -60px 0;padding:36px 60px 34px;background:#f7b2cf;color:#180810"><div style="text-align:center"><span class="grande fit" data-w=960 data-max=230>{e(s["titolo"])}</span></div>
<div style="border-top:5px solid;margin-top:34px;padding-top:16px">{tab(s["ris"])}</div><div style="display:flex;justify-content:space-between;font-size:33px;font-weight:600;line-height:1.3;min-height:43px"><div>{c}</div><div style="text-align:right">{o}</div></div></div>
<div style="flex:1;display:flex;flex-direction:column;justify-content:space-evenly;padding:24px 0">{r}</div><div class=nota style="color:#ffdde6">{e(D["gara"])}. {e(s["nota"])}</div></div>'''
def analisi(s,st):
    r=''.join(f'<div style="border-top:4px solid #180810;padding-top:20px"><div style="font-weight:850;font-stretch:82%;font-size:50px;line-height:1.05">{e(a)}</div><div style="font-size:36px;font-weight:480;line-height:1.28;margin-top:10px">{e(b)}</div></div>' for a,b in s['punti'])
    return f'''<div style="position:absolute;inset:0;background:#f7b2cf"></div><div class=pag style="color:#180810"><div class=testa style="color:#180810"><b>Favorita News</b><span>{e(s["etichetta"])}</span></div>
<h1 style="font-weight:900;font-stretch:66%;font-size:118px;line-height:.92;margin:46px 0 34px;text-wrap:balance">{e(s["titolo"])}</h1>
<div style="flex:1;display:flex;flex-direction:column;justify-content:space-evenly;gap:18px">{r}</div>
<div style="background:#180810;color:#f7b2cf;padding:26px 30px;font-size:38px;font-weight:700;line-height:1.2;margin:26px 0 22px">{e(s["chiusa"])}</div><div class=nota>{e(s["nota"])}</div></div>'''
JS='''async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode().catch(()=>0)));
for(const x of document.querySelectorAll('.fit')){let f=+x.dataset.max;x.style.fontSize=f+'px';while(x.offsetWidth>+x.dataset.w&&f>40){f-=2;x.style.fontSize=f+'px'}}
const g=[];for(const p of document.querySelectorAll('.pag,.pan'))if(p.scrollHeight>p.clientHeight+2||p.scrollWidth>p.clientWidth+2)g.push(p.className);
for(const p of document.querySelectorAll('.uno'))if(p.offsetHeight>60)g.push('testo del gol');return g}'''
with sync_playwright() as P:
    b=P.chromium.launch(); pg=b.new_page(); tmp=os.path.abspath(out+'-tmp.html')
    for i,s in enumerate(D['slide'],1):
        for st in (0,1):
            H=1920 if st else 1350; pg.set_viewport_size(dict(width=1080,height=H))
            open(tmp,'w',encoding='utf-8').write(f'<!doctype html><meta charset=utf-8><style>{CSS}</style><body class="{"storia" if st else ""}" style="height:{H}px">'+dict(gol=gol,numeri=numeri,analisi=analisi)[s['tipo']](s,st))
            pg.goto('file://'+tmp); g=pg.evaluate(JS)
            if g: os.remove(tmp); sys.exit(f'Slide {i}: testo troppo lungo ({", ".join(g)}), accorcialo')
            o=f'{out}-{i}{"-storia" if st else ""}.jpg'; pg.screenshot(path=o,type='jpeg',quality=94); print('ok',o)
    os.remove(tmp); b.close()
