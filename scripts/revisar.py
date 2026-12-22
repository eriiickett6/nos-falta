#!/usr/bin/env python3
"""Revisa la app antes de publicar: abre la casa de ejemplo con los archivos de esta carpeta (los datos son los reales, solo lectura)
en móvil, pantalla estrecha, ordenador y modo oscuro, y avisa de errores, textos rotos, desbordes, imágenes rotas y botones sin nombre.
Uso: pip install playwright && python3 scripts/revisar.py   (necesita Chrome; tarda unos 4 min)"""
import json, os, sys, asyncio, tempfile
from playwright.async_api import async_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H='https://nosfalta.vibesgoagency.com'
CT={'.html':'text/html','.js':'application/javascript','.jpg':'image/jpeg','.png':'image/png','.json':'application/json','.webmanifest':'application/manifest+json','.css':'text/css','.svg':'image/svg+xml','.woff2':'font/woff2'}
async def mk(b,w=390,hh=844,lang='es',dark=False,ls={},state=None,theme=None):
    ctx=await b.new_context(viewport={'width':w,'height':hh},locale='es-ES',color_scheme='dark' if dark else 'light',service_workers='block')
    d={'nf-lang':lang,**ls}
    await ctx.add_init_script("try{const d="+json.dumps(d)+";for(const k in d)localStorage.setItem(k,d[k])}catch(e){}")
    pg=await ctx.new_page();errs=[];calls=[]
    pg.on('pageerror',lambda e:errs.append('JS '+str(e)[:200]))
    pg.on('console',lambda m:errs.append('con '+m.text[:200]) if m.type=='error' else None)
    pg.on('response',lambda r:errs.append(f'{r.status} {r.url[:140]}') if r.status>=400 and 'sw.js' not in r.url else None)
    mem={}
    async def route(rt):
        path=rt.request.url.split(H,1)[1].split('?')[0].split('#')[0]
        f=os.path.join(R,'index.html' if path=='/' else path.lstrip('/'))
        if not path.startswith('/api') and os.path.isfile(f): return await rt.fulfill(path=f,content_type=CT.get(os.path.splitext(f)[1],'application/octet-stream'))
        if '/rpc/' in path: calls.append((path.split('/rpc/')[1],rt.request.post_data))
        if path.endswith('/rpc/hh_photos'):
            return await rt.fulfill(status=200,content_type='application/json',body=json.dumps({m['id']:'img/demo/'+m['name'].lower()+'.jpg' for m in mem.get('m',[])}))
        try: r=await rt.fetch()
        except Exception as e: return await rt.abort()
        if path.endswith('/rpc/hh_state') and r.ok:
            j=await r.json(); mem['m']=j.get('members',[])
            if state: j=state(j) or j; return await rt.fulfill(status=200,content_type='application/json',body=json.dumps(j))
        await rt.fulfill(response=r)
    await pg.route(H+'/**',route)
    return pg,errs,calls
CHROME=os.environ.get('CHROME','/usr/bin/google-chrome')
OUT=os.environ.get('CAPTURAS',tempfile.mkdtemp(prefix='nosfalta-'))
PAGES=['inicio','lista','catalogo','comparar','familia','zona','supers','ahorro','compra','plus','facil']
AUD="""()=>{const W=innerWidth,o=[];const de=document.documentElement;if(de.scrollWidth>W+1)o.push('DESBORDA '+de.scrollWidth);
const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!='hidden'};
const small=[...document.querySelectorAll('button,a[href]')].filter(vis).filter(e=>{const r=e.getBoundingClientRect();return r.height<28&&!e.closest('p,.leaflet-container')}).map(e=>(e.textContent.trim()||e.getAttribute('aria-label')||e.className).slice(0,22)+' '+Math.round(e.getBoundingClientRect().height));
if(small.length)o.push('PEQUEÑOS('+small.length+') '+[...new Set(small)].slice(0,6).join('; '));
const nn=[...document.querySelectorAll('button,a[href],input,select')].filter(vis).filter(e=>!(e.textContent.trim()||e.getAttribute('aria-label')||e.title||e.placeholder||e.closest('label')||(e.id&&document.querySelector('label[for="'+e.id+'"]')))).map(e=>e.outerHTML.slice(0,90));if(nn.length)o.push('SIN NOMBRE '+nn.slice(0,3).join(' || '));
const bad=[...document.querySelectorAll('.screen')].filter(vis).map(e=>e.innerText).join(' ').match(/undefined|NaN|null|\\[object/g);if(bad)o.push('TEXTO MALO '+bad.join(','));
const br=[...document.images].filter(i=>i.complete&&!i.naturalWidth&&vis(i)).map(i=>i.src.slice(0,80));if(br.length)o.push('IMG ROTAS '+br.length+' '+br[0]);return o}"""
async def main():
    mal=0
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME)
        for name,kw in [('movil',{}),('estrecho',{'w':320,'hh':640}),('pc',{'w':1366,'hh':850}),('oscuro',{'theme':1,'ls':{'nf-theme':'dark'},'dark':True})]:
            pg,errs,calls=await mk(b,**kw)
            for q in PAGES:
                errs.clear()
                await pg.goto('about:blank');await pg.goto(f'{H}/?demo#{q}')
                try: await pg.wait_for_load_state('networkidle',timeout=9000)
                except Exception: pass
                await pg.wait_for_timeout(700)
                r=await pg.evaluate(AUD);await pg.screenshot(path=f'{OUT}/{name}_{q}.png')
                if r or errs:
                    mal+=1;print(name,q,r,list(dict.fromkeys(errs))[:4])
        await b.close()
    print('Capturas en',OUT);print('FALLOS:',mal);sys.exit(1 if mal else 0)
asyncio.run(main())
