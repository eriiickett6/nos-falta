# De tabla + ingredientes + nombre → nota y todo lo que enseña la ficha
from tipo import tipo; from ingred import *; from puntos import *; from elige import cal; from fibmax import fibra_imposible,techo
import re
ESCU=re.compile(r'\bpn\b|p\.n|neto|escurrid|conserva|frasco|tarro|lata|bote|al natural|en agua|cocid[oa]s?')
def fibra_minima(t,ing):
    """si no declaran fibra pero las calorías no salen sin ella, la que como mínimo tiene que haber"""
    if t.get('fib') is not None or t.get('kcal') is None or t.get('kj') is None or abs(t['kj']-4.184*t['kcal'])>max(6,.02*t['kj']): return None
    c=9*(t.get('gra') or 0)+4*(t.get('hc') or 0)+4*(t.get('pro') or 0); ex=t['kcal']-c-max(4,.02*t['kcal'])
    if ex<=5 or not ing: return None
    if not re.search(r'integral|salvado|semilla|avena|centeno|trigo|legumbre|lenteja|garbanzo|alubia|judia|guisante|soja|almendra|avellana|nuez|nueces|cacahuete|pistacho|anacardo|chia|lino|sesamo|cacao|fibra|inulina|achicoria|coco|fruta|verdura|maiz|quinoa|espelta|cebada|algarroba|psyllium|datil|ciruela|higo|aguacate|pipas|girasol|calabaza',nz(ing)): return None
    if re.search(r'alcohol|vino|licor|ron\b|brandy|whisky|kirsch',nz(ing)) or (t.get('sal') or 0)>=5 and re.search(r'\bsoja\b',nz(ing)) and not re.search(r'koji|miso|guindilla|chile',nz(ing)): return None      # en la salsa de soja lo que sobra es el alcohol de la fermentación
    m=min(ex/2,techo(ing,t.get('sal'))); return round(m,1) if m>=1.5 else None      # nunca más de la que cabe en lo que lleva
SALOK=re.compile(r'azucar|\bsucre|\barroz|\barros\b|alubia|garbanz|cigro|lentej|llent|judi[ao]|legumbre|harina|farina|semola|\bmiel\b|\bmel\b|confitura|mermelada|melmelada|caramel|gominol|golosin|algodon|turron|torro|mazapan|figuritas|polvoron|bañad|sin sal|sense sal|fruta|avena|quinoa|\bmijo|espelta|trigo|maizena|almidon|datil|pasas|orejon|ciruela|membrillo|gelatina')
SALNO=re.compile(r'atun|tonyina|bonito|sardin|caballa|mejillon|anchoa|salmon|tortita|galleta|salsa|queso|jamon|cocid|\bpan\b|snack|chips|sopa|caldo|crema de|pure')
NOFV=r'\bharinas?\b|\bfarin(?:a|es)\b|texturizad|texturitzad|palomit|crispet|popcorn|liofiliz|\bchips de (?:verdur|zanahor|remolach|chiriv|boniat|manzan|platan|kale|vegetal)|\bchips .{0,14}(?:chirivi|remolach|zanahor|boniat|moniato|vegetales)|chips vegetales|\bgofio\b'
GOLO=re.compile(r'\bcaramel[oa]s?\b|gominola|golosina|regaliz|\bharibo\b|chupa ?chups|piruleta|\bnubes\b|marshmallow|\bfini\b|sugus|\btoffees?\b|masticable|\bllaminadures?\b|\bcaramels\b')
REFR=re.compile(r'refresc|gaseosa|\bcolas?\b|energetic|energy|isoton|\btonica|nestea|limonada|\bfanta\b|\bkas\b|\bsprite\b|\b7 ?up\b|seven ?up|schweppes|aquarius|powerade|\btrina\b|\bsani\b|\bsanmy\b|bitter|clipper')
NOREF=re.compile(r'kombucha|100 ?%|leche|llet|soja|avena|civada|almendra|ametlla|vegetal|agua mineral|agua con gas|coco\b|ecolog|\bbio\b')
FALTAN=re.compile(r'ketchup|catsup|\bcremas? (?:\S+ ){0,3}(?:calaba|verdur|zanahor|puerro|esparrag|champi|setas|boletus|tomate|guisant|hortaliz|brocol|espinac|alcachof|coliflor|legumbr|lentej|garbanz)|salsa (?:de )?tomate|salsa (?:\S+ )?(?:bolo|napolit|arrab|basil|marinar|puttanesc)|tomate (?:\S+ )?frito|\bpisto|sofrito|gazpach|salmorej|salteado|menestra|hummus|guacamol|smoothie|nectar|\bzumos?\b|\bsucs?\b|escalivad|ratatouill|samfaina')
ALFA=.25   # cuando no declaran el %, estimación prudente dentro del margen posible (medido con 1.305 productos que sí lo declaran)
def en_liquido(nombre,ing):
    """conserva de verdura o legumbre en su líquido: el líquido no se come y no cuenta"""
    LIQ_=r'(?:agua|aigua|vinagre|salmuera|jugo|zumo|suc|almibar|caldo|liquido)\b'
    L=[q for q in trocea(corta(ing or '')) if (q[0] or q[2])]
    if L and re.match(LIQ_,nz(L[0][0])) and len(L)>=3 and re.search(r'aceitun|oliva|pepinill|encurtid|alcapar|altramuc|cebollit|banderill|esparrag|alcachof|champi|garbanz|lentej|alubia|judia|maiz|remolach|zanahor|piment|pimient|palmit',nz(nombre)) and es_fvl(L[1][0],L[1][2]): L=[L[1],L[0]]+L[2:]      # «Agua, aceitunas, sal»
    if len(L)<2 or not es_fvl(L[0][0],L[0][2]) or re.search(r'sopa|crema|pure|gazpacho|zumo|suc\b|salsa|caldo|bebida|nectar|smoothie|frito|helado|sorbete|mermelad|melmelad|confitura|compota|pate\b|ketchup|catsup|rapsodia|hummus|dalfour',nz(nombre)): return False
    if not any(re.match(LIQ_,nz(a)) for a,_,_ in L[1:4]): return False
    from ingred import COMIDA
    ok=lambda a,s:not nz(a) or es_fvl(a,s) or re.match(LIQ_+r'|sal\b|azucar|sucre|especias?\b|hierbas|plantas arom|aromas?\b',nz(a)) or MENOR.search(nz(a)) or re.search(r'e-?\s?\d{3}',nz(a)) or not COMIDA.search(nz(a))
    return all(ok(a,s) for a,_,s in L)
def calcula(nombre,cat,size,t,ing=None,base='100g',fuerza=None,fv=None):
    """t: tabla por 100 g/ml · devuelve dict con nota o {'no':motivo}"""
    ti,mot=(fuerza,'a mano') if fuerza else tipo(nombre,cat,ing,size,t)
    if ti is None: return {'no':mot}
    if ti=='agua': return {'tipo':'agua','n':100,'p':0,'mot':mot}
    if not t: return {'no':'sin tabla','tipo':ti}
    t=dict(t)
    if t.get('kj') is None and t.get('kcal') is None:
        if any(t.get(k) is None for k in('gra','hc','pro')): return {'no':'tabla incompleta','tipo':ti}
        t['kcal']=round(cal(t),1)
    if t.get('sal') is None and ti not in('grasa','bebida') and (SALNO.search(nz(nombre)) or not SALOK.search(nz(nombre))): return {'no':'falta la sal','tipo':ti}
    if t.get('sat') is None and (t.get('gra') or 0)>=1 or t.get('az') is None and (t.get('hc') or 0)>=1.5 or t.get('gra') is None: return {'no':'tabla incompleta','tipo':ti}
    mala=fibra_imposible(t,ing) is not None and not re.search(r'deshidrat|desecad|\bsec[oa]s?\b|polvo|liofil',nz(nombre))
    if mala: t['fib']=None      # fibra que no cabe en los ingredientes ni en las calorías: como si no la declararan
    fm=fibra_minima(t,ing); t2=dict(t)
    if fm: t2['fib']=fm
    f=None; r=None
    if ing:
        esc=ti not in('bebida','grasa','queso') and en_liquido(nombre,ing); esc='entera' if esc and re.search(r'champi|\bsetas?\b|aceitun|\boliv|pepinill|cogombr|encurtid|banderill|cebollit|esparrag|alcachof|garbanz|cigron|lentej|alubia|judi[ao]|mongeta|\bhab(?:as?|itas?)\b|guisant|pesol|\bmaiz|macedonia (?:\S+ )*de verd|menestra|zanahor|remolach|piment|pimient|palmit|altramu|tomates? (?:\S+ )*(?:pelad|enter)|brotes|cardo|acelga|espinac|fabes|edamame',nz(nombre)) else esc
        try: r=fvl_rango(ing,tuple(sorted((k,v) for k,v in t.items() if v is not None and k in('gra','hc','az','pro','sal','sat'))),esc)
        except Exception: r=None
        if r: f=round(r[0]+ALFA*(r[1]-r[0]),1)
    if re.search(NOFV,nz(nombre)) or ti=='general' and re.search(r'\bcaldos?\b|\bbrou\b|\bfumet\b|consome',nz(nombre)) and (t.get('kcal') or (t.get('kj') or 0)/4.184)<40: f=0.; r=None      # harinas, soja texturizada, palomitas, chips finas o liofilizados no cuentan; en un caldo la verdura se cuela
    if r and r[1]>12 and GOLO.search(nz(nombre)) and re.search(r'azucar|glucosa|sacarosa|isomalt|maltitol|sorbitol',nz(ing)[:110]): r=(min(r[0],3.),10.); f=min(f,5.)      # caramelos y gominolas: el zumo es para dar sabor
    if fv is not None: f=float(fv); r=None
    if f is None: f=0.
    if ti=='grasa' and re.search(r'oliva|aguacate|virgen extra|verge extra|\baove\b',nz(nombre)) and re.search(r'aceit|\boli\b|\baove\b',nz(nombre)) and not re.search(r'margarin|mantequ|mantega',nz(nombre)): f=100.
    if ti=='bebida' and re.search(r'\bzumos?\b|\bsucs?\b|\bjugos?\b',nz(nombre)) and fv is None:
        # «zumo de manzana concentrado» como único ingrediente de un zumo listo para beber es zumo hecho a partir de concentrado; y sin ingredientes, lo que diga el nombre
        Z=[nz(a) for a,_,_ in trocea(corta(ing or '')) if nz(a)]
        if Z and f<50 and all(re.match(r'(?:zumos?|jugos?|sucs?|pures?|pulpa|mosto)\b|vitamina|acido (?:citrico|ascorbico)|antioxidante',z) for z in Z) and re.match(r'(?:zumos?|jugos?|sucs?)\b.*concentrad',Z[0]) and (t.get('kcal') or (t.get('kj') or 0)/4.184)<=75: f=100.; r=None
        elif not Z and re.search(r'100 ?%|exprimid|espremu',nz(nombre)) and not re.search(r'nectar|bebida|beguda|leche|llet|free|sin azucar|sense sucre|light|zero|agua',nz(nombre)): f=100.
    if not ing and ti=='general':      # sin ingredientes: solo si el nombre deja claro que no hay nada más que verdura, fruta o setas
        nn=nz(nombre); cc=str(cat or ''); kc=t.get('kcal') if t.get('kcal') is not None else (t.get('kj') or 0)/4.184; g=t2.get('gra') or 0; hc=t.get('hc') or 0
        otra=re.search(r'sopa|crema|salsa|ensalada (?:de pasta|cesar|completa|rusa|de col|coleslaw|de arroz|de pollo|de atun)|gazpach|rellen|rebozad|tortilla|zumo|chips|snack|mermelad|confitura|almibar|helad|patata|papas?\b|boniat|batata|moniat|yuca|frit|\bsalad[oa]s?\b|aliñad|escabech|pate|hummus|guacamol|\bcon (?!pie\b|hueso|piel|tallo|hojas)|\bamb\b|\by (?:queso|jamon|atun|pollo)',nn)
        if cc.startswith(('fruta-verdura','congelados.verdura')) and es_fvl(nombre,[]) and g<=3 and not otra: f=100.
        elif cc.startswith('fruta-verdura') and re.search(r'germinad|\bbrot|\bsetas?\b|shii?take|boletus|champi|rebozuel|trompeta|colmenill|senderuel|deshidratad',nn) and es_fvl(re.sub(r'deshidratad[oa]s?|laminad[oa]s?','',nn),[]) and not otra: f=100.
        elif cc.startswith('fruta-verdura') and re.search(r'ensalada|amanida|mezclum|mesclun|mezcla|brotes|mostaza verde|\bmix\b|hojas',nn) and not otra and kc<=45 and g<=1.2 and hc<=5: f=100.
        elif cc.startswith(('despensa.conservas-veg','congelados.verdura')) and not re.sub(r'\bverduras? para sopas?|\bcon hueso|\bsin (?:sal|hueso)','',nn)!=nn and not otra and es_fvl(re.sub(r'corazon(?:es)? de|en rodajas|al natural|a la parrilla|en mitades|enter[oa]s?|troceado','',nn),[]) and g<=1.5 and hc<=16 and not re.search(r'macedonia|menestra|coctel|cocktail|parrillada|pisto|frita',nn): f=100.
        elif re.search(r'\bverduras? para sopa|preparado de verduras',nn) and kc<=45 and g<=1: f=100.
        elif cc.startswith(('despensa.conservas-veg','congelados.verdura')) and re.search(r'macedonia (?:\S+ ){0,2}de verdura|menestra',nn) and kc<=60 and g<=1.5: f=75.
    ed=bool(ing) and bool({e for e in edulcorantes(corta(ing)) if e in NOCAL})
    if ing and ti=='bebida' and not ed and not edulcorantes(corta(ing)) and re.search(r'(?<!sin )(?<!sense )edulcorante',nz(ing)): ed=True      # «con azúcar y edulcorantes», sin decir cuáles
    if not ing and ti=='bebida' and re.search(r'zero|light|\bcero\b|(?:sin|sense|0 ?%) ?(?:de )?(?:azucar|sucre)|max\b',nz(nombre)) and (t.get('az') or 0)<=.6 and (t.get('kcal') or 0)<=6 and not re.search(r'agua|aigua|infusion|\bte\b|cafe',nz(nombre)): ed=True
    pend=None      # por qué no se puede dar la nota si al final no aparecen los ingredientes en otra ficha (final.py)
    if not ing and ti=='bebida' and not ed and REFR.search(nz(nombre)) and not NOREF.search(nz(nombre)) and t.get('az') is not None:
        if t['az']<=5: ed=True      # refresco con poco azúcar del que no tenemos los ingredientes: el 97 % de los 826 que sí los traen lleva edulcorante
        elif t['az']<=7: pend='puede llevar edulcorante'      # aquí ya es el 81 %: no se sabe
    p=puntos_c(t2,ti,f,ed); n=nota_c(p,ti)
    if not ing and fv is None and not f and FALTAN.search(nz(nombre)) and not re.search(r'atun|tonyina|sardin|caball|mejill|musclo|bonito|albondig|mandong|calamar|pulpo|pollo|cerdo|ternera|carne|merluza|bacalao',nz(nombre)) and nota_c(puntos_c(t2,ti,100.,ed),ti)-n>=10: pend='faltan los ingredientes'      # sin saber cuánta verdura o fruta lleva, la nota puede bailar
    out={'tipo':ti,'mot':mot,'p':round(p,2),'n':n,'l':nivel(puntos(t2,ti,f,ed),ti),'fv':f,'fvr':r,'ed':ed,'fm':fm,'fibmala':mala,'pend':pend}
    if ing:
        out['ad']=len(aditivos(ing)); out['up']=nova4(ing); out['ads']=sorted(aditivos(ing))
    if r and r[1]-r[0]>1:
        out['nmax']=nota_c(puntos_c(t2,ti,r[1],ed),ti); out['nmin']=nota_c(puntos_c(t2,ti,r[0],ed),ti)
    return out
