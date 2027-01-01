# De un nombre de producto a su «clave»: el conjunto de palabras que lo distinguen (marca, variedad, sabor…) + la cantidad.
# Dos productos son el mismo solo si la clave es IDÉNTICA. Las palabras que no distinguen nada (envase, «producto», «elaborado»…) se quitan.
import re,sys,unicodedata,functools,json,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../i18n/fuentes'))
def sa(s): return ''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn')
from glos_ca import C as CA0
try:
    from glos_es import G as G0
except Exception: G0={}
CA={}
for es,v in G0.items():
    ca=(v[0] or '').lower().strip()
    if ca and ' ' not in ca and ca!=es and sa(ca)!=sa(es): CA.setdefault(sa(ca),sa(es))
for ca,es in CA0.items():
    if sa(ca)!=sa(es): CA[sa(ca)]=sa(es)
CA.update({'llet':'leche','pit':'pechuga','lloms':'lomos','llom':'lomo','mongeta':'judia','xocolates':'chocolates','xoc':'chocolate','blau':'azul','pernil':'jamon','cuixot':'jamon','natura':'natural','torrats':'tostados','torrades':'tostadas','torrada':'tostada','cruixent':'crujiente','cruixents':'crujientes','farcides':'rellenas','farcida':'rellena','arrossos':'arroces','croquetes':'croquetas','mandonguilles':'albondigas','salsitxes':'salchichas','salsitxa':'salchicha','llonganissa':'longaniza','bledes':'acelgas','mel':'miel','gall':'pavo','dindi':'','natilles':'natillas','flams':'flanes','flam':'flan','iogurts':'yogures','petites':'pequenas','bastonets':'palitos','rodanxes':'rodajas','bacallaners':'bacalao','sucre':'azucar','sucres':'azucares','llegum':'legumbre','oliva':'oliva','mediterrani':'mediterraneo','mediterrania':'mediterranea','tropical':'tropical','blanques':'blancas','negres':'negras','farinetes':'papilla','infantil':'infantil','nous':'nueces','nou':'nuez','coco':'coco','cireres':'cerezas','cirera':'cereza','fruites':'frutas','multifruites':'multifrutas','barreja':'mezcla','cuinat':'cocinado','cuinada':'cocinada','cuinats':'cocinados','fumada':'ahumada','fumats':'ahumados','sec':'seco','seques':'secas','tendra':'tierna','cabra':'cabra','vaca':'vaca','crema':'crema','trufat':'trufado','carxofes':'alcachofas','carxofa':'alcachofa','esparrecs':'esparragos','blats':'trigos','segol':'centeno','espelta':'espelta','ordi':'cebada','lleuger':'ligero','lleugers':'ligeros','lleugeres':'ligeras','greix':'grasa','materia':'materia','proteines':'proteinas','vegetariana':'vegetariana','classica':'clasica','pebrots':'pimientos','ruc':'rucula','oliveta':'aceituna','capsules':'capsulas','capsula':'capsula','cafes':'cafes','descafeinat':'descafeinado','soluble':'soluble','mitjanes':'medianas','tallats':'cortados','talladetes':'lonchas','fi':'fino','fina':'fina','extrafi':'extrafino','extrafina':'extrafina','extrafins':'extrafinos','gelatina':'gelatina','galeta':'galleta','neules':'barquillos','torrons':'turrones','torro':'turron','xufa':'chufa','orxata':'horchata','cigro':'garbanzo','vinagreta':'vinagreta','romani':'romero','farigola':'tomillo','orenga':'oregano','llorer':'laurel','aigua':'agua','aigues':'aguas','naturals':'naturales','tonic':'tonica','desnatats':'desnatados','iogur':'yogur','batut':'batido','batuts':'batidos','maduixes':'fresas','plata':'bandeja','pizzes':'pizzas','formatges':'quesos','sobrassada':'sobrasada','integrals':'integrales','cereal':'cereal','trossets':'trocitos','bombons':'bombones','caramels':'caramelos','gominoles':'gominolas','llaminadures':'golosinas','llimones':'limones','gelats':'helados','cons':'conos','con':'cono','tarrines':'tarrinas','postres':'postre','cuinades':'cocinadas','bullides':'cocidas','bullits':'cocidos','bullit':'cocido','bullida':'cocida','salades':'saladas','salada':'salada','salat':'salado','salats':'salados','fregides':'fritas','fregits':'fritos','torrat':'tostado','cuits':'cocidos','cuita':'cocida','cuites':'cocidas','llavor':'semilla','xips':'chips','ous':'huevos','pollastres':'pollos','canelons':'canelones','raviolis':'ravioli','lasanya':'lasana','espaguetis':'espagueti','tallarines':'tallarines','pasta':'pasta','fulla':'hoja','pinya':'pina','mandarina':'mandarina','codony':'membrillo','codonyat':'membrillo','melmelades':'mermeladas','albercoc':'albaricoque','pruna':'ciruela','prunes':'ciruelas','figues':'higos','figa':'higo','datils':'datiles','raim':'uva','cogombrets':'pepinillos','cogombret':'pepinillo','cebetes':'cebollitas','tapenade':'tapenade','mostassa':'mostaza','maionesa':'mayonesa','lleugera':'ligera'})
CA.pop('a',None); CA.pop('la',None)
STOP=set('de del la el los las con y e en a al o u para por un una unos unas lo su sus d l i amb els les per the of and with s c w n x tipo'.split())
UNI=r'(?:kgs?|kilos?|kg\.?|grs?\.?|gramos?|g\.?|gm|mg|litros?|lts?\.?|l\.?|mls?\.?|cls?\.?|cc)'
SIN=[(r'\b(?:sin|s ?/|sense|cero|zero|0 ?%|0,0 ?%?)\s*(?:de )?(?:azucar(?:es)?|sucres?|sugars?)(?: (?:anadidos?|afegits?|added))?(?: ni edulcorantes?)?\b',' sinazucar '),(r'\b(?:azucar(?:es)?|sucres?|sugar) (?:zero|cero|0 ?%|free)',' sinazucar '),(r'\b(?:no added sugar|sugar free)\b',' sinazucar '),(r'\b(?:sin|s ?/|sense|0 ?%)\s*lactosa\b|\blactose free\b',' sinlactosa '),(r'\b(?:sin|s ?/|sense)\s*gluten\b|\bgluten free\b',' singluten '),(r'\b(?:sin|s ?/|sense)\s*sal\b(?: anadida| afegida)?',' sinsal '),(r'\bbaj[oa]s? (?:en|contenido (?:en|de)) sal\b',' bajosal '),(r'\b(?:sin|sense)\s*(?:aceite|oli) de palma\b',' '),(r'\b(?:sin|s ?/|sense)\s*cafeina\b',' sincafeina '),(r'\b(?:0 ?%|sin|sense)\s*(?:de )?(?:materia grasa|materia greixosa|mg\b|m\.? ?g\.?|grasas?)',' 0grasa '),(r'\bmateria grasa 0 ?%',' 0grasa '),(r'\b(?:sin|sense) (?:pulpa|polpa)\b',' sinpulpa '),(r'\b(?:con|amb) gas\b',' congas '),(r'\b(?:sin|sense) gas\b',' singas '),(r'\b(?:sin|sense) alcohol\b|\b0,0(?: ?%)?(?: alcohol)?\b',' sinalcohol '),(r'\b(?:sin|sense) (?:piel|pell)\b',' sinpiel '),(r'\b(?:sin|sense) (?:hueso|os|pinyol|espinas?)\b',' sinhueso '),(r'\b(?:sin|sense) (?:corteza|crosta)\b',' sincorteza '),(r'\b(?:sin|sense) (?:conservantes|colorantes|aditivos|conservants|aditius|nitritos|edulcorantes|edulcorants)\b(?: ni \w+)?',' '),(r'\balt[oa]s? (?:en|contenido (?:en|de)) (?:proteinas?|proteines?)\b|\brico en proteinas?\b|\b\+ ?proteinas?\b|\bprotein\b|\bproteinas?\b|\bproteic[oa]s?\b|\bproteines\b|\bhigh protein\b',' proteina '),(r'\bgust (?:de|a|d )\b|\bsabor (?:a|de)\b|\bgust\b|\bsabor(?:es)?\b|\bflavour\b',' '),
    (r'\b(?:light|ligh|ligero|ligera|ligeros|ligeras|lleugera?)\b',' light '),(r'\b(?:ecologic[oa]s?|ecologiques|ecologics?|bio|eco|organic[oa]?s?|biologic[oa]s?)\b',' eco '),(r'\bcoca ?-? ?cola\b',' cocacola '),(r'\bcola ?-? ?cao\b',' colacao '),(r'\bseven ?-? ?up\b|\b7 ?-? ?up\b',' 7up '),(r'\bkit ?-? ?kat\b',' kitkat '),(r'\bred ?bull\b',' redbull '),(r'\bdon simon\b',' donsimon '),(r'\bcentral lechera asturiana\b|\bc\.? ?l\.? ?asturiana\b',' asturiana '),(r'\bla lechera\b',' lalechera '),(r'\bla vaca que rie\b|\bvaca que rie\b',' vacaquerie '),(r'\bel pozo\b',' elpozo '),(r'\bcasa tarradellas\b',' tarradellas '),(r'\bgallina blanca\b',' gallinablanca '),(r'\bburgo de arias\b',' burgodearias '),(r'\bgarcia baquero\b',' garciabaquero '),(r'\bdr\.? oetker\b',' droetker '),(r'\bl ?\.? ?casei\b',' lcasei '),(r'\bb[ií]fidus\b',' bifidus '),(r'\bextra ?fin[oa]s?\b',' extrafino '),(r'\bsemi ?desnatad[oa]s?\b|\bsemi ?desnatat(?:s|da|des)?\b',' semidesnatada '),(r'\bdesnatad[oa]s?\b|\bdesnatat(?:s|da|des)?\b',' desnatada '),(r'\benter[ao]s?\b|\bsencer[ae]?s?\b',' entera '),(r'\bintegral(?:es)?\b|\bintegrals\b',' integral '),(r'\bmin ?i\b',' mini '),(r'\bvirgen extra\b|\bverge extra\b|\baove\b|\bv\.? ?extra\b',' virgenextra ')]
SIN=[(re.compile(p),r) for p,r in SIN]
NEU=set('''pack paquete paq bolsa bols bote lata botella bot brick brik tarrina tarr caja estuche frasco envase bandeja pieza formato aprox aproximado aproximadamente unidad unidades ud uds u und unds uni unid unit unitats tarro vaso vasos botellin botellines multipack duo tripack minibrick cj cja lt pet vidrio cristal carton plastico doypack garrafa sobre sobres monodosis monodosi bric tetrabrik tetra latas botellas bolsas bolsita bolsitas estuches blister malla barqueta barquetas cubo saco sacos
producto alimento surtido elaborado elaboracion envasado envasada seleccion calidad gourmet premium selecta selecto autentico autentica exclusivo delicioso deliciosos receta nuestro nuestra categoria origen procedente espana espanol espanola nacional marca oferta nuevo nueva formato ahorro familiar gratis regalo promocion lote unitario kilo granel peso escurrido neto net pne aproximados racion raciones porciones porcion refrigerado refrigerada refrigerados congelado congelada congelados ultracongelado ultracongelada fresco fresca frescos loncha lonchas loncheado loncheada loncheados finas fina fino finos cortado cortada tajadas rebanadas rebanada rodajas taco tacos dados daditos cuna cunas pastilla
sabor refresco bebida refrescante base certificado denominacion proteccion protegida dop igp do km0 km halal kosher apto palma aceite0 fuente rico alto contenido natural0 muy mas que sin0 solo todo dia0 ideal listo lista horno microondas calentar servir comer beber untar cocinar minutos min preparar tomar disfrutar'''.split())
NEU-={'dia','natural','premium','especial'}|{'fresco','fresca','frescos'}
# marcas «madre» que unas webs ponen y otras no
MADRE=set('nestle danone pascual kraft mondelez unilever bimbo idilia nutrexpa kellogg kelloggs lu cuetara siro pepsico heineken lactalis campofrio calidad pascual quely grupo fabricante casa la el los las'.split())
def raiz(w):
    if re.search(r'\d',w) or len(w)<=4: return w
    w=re.sub(r'(?:es|s)$','',w) if len(w)>5 else re.sub(r's$','',w)
    return re.sub(r'[aeo]$','',w) if len(w)>4 else w
NEUR={raiz(w) for w in NEU}
CANTIDAD=re.compile(r'(?:(\d+)\s*(?:u(?:ds?|nidades?|nitats?)?\.?|sobres|bolsas|botes|latas|botellas|bricks?|briks?|tarrinas|vasitos|vasos|capsulas|barritas|botellines)?\s*(?:x|\*|de|por)\s*)?(\d+(?:[.,]\d+)?)\s*('+UNI+r')(?![a-z])(?:\s*(?:x|\*)\s*(\d+)(?:\s*(?:u(?:ds?|nidades?)?\.?))?)?')
FACT={'k':1000.,'g':1.,'m':1.,'l':1000.,'c':10.}
def unidad(u):
    u=u.strip('.'); 
    if u.startswith('k'): return 1000.,'g'
    if u=='mg': return .001,'g'
    if u.startswith('g'): return 1.,'g'
    if u.startswith('ml') or u=='cc': return 1.,'ml'
    if u.startswith('cl'): return 10.,'ml'
    if u.startswith('l'): return 1000.,'ml'
    return 1.,'g'
def cantidad(*txt):
    """(por unidad, nº unidades, total, 'g'|'ml') de la primera cantidad que aparezca"""
    for s in txt:
        s=sa((s or '').lower()); s=re.sub(r'(\d) ?[.] ?(\d{3})(?= ?(?:g|ml)\b)',r'\1\2',s)
        L=list(CANTIDAD.finditer(s))
        if not L: continue
        m=L[0]
        # «750 g (6 x 125 g)»: mejor la que trae nº de unidades
        for q in L:
            if q.group(1) or q.group(4): m=q; break
        f,u=unidad(m.group(3)); v=float(m.group(2).replace(',','.'))*f; n=int(m.group(1) or m.group(4) or 1)
        if n==1:
            p=re.search(r'(?:pack|pk|lote|paq\w*\.?)\s*(?:de|x)?\s*(\d+)\b(?!\s*(?:g|ml|cl|l|k))|(\d+)\s*(?:u\b|uds?\b|unidades|latas|botellas|bricks?|briks?)',s)
            if p and 1<int(p.group(1) or p.group(2))<=48 and not m.group(1): n=int(p.group(1) or p.group(2)); return (round(v,2),n,None,u)   # no se sabe si es por unidad o el total
        return (round(v,2),n,round(v*n,2),u)
    return None
def misma_cant(a,b,tol=.04):
    """True iguales · False distintas · None no se sabe"""
    if not a or not b: return None
    if a[3]!=b[3] and not (abs(a[0]-b[0])<=.12*max(a[0],b[0])): return False
    A={x for x in(a[0],a[2],a[0]/a[1] if a[2] is None else None,a[0]*a[1] if a[2] is None else None) if x}; B={x for x in(b[0],b[2],b[0]/b[1] if b[2] is None else None,b[0]*b[1] if b[2] is None else None) if x}
    return any(abs(x-y)<=tol*max(x,y) for x in A for y in B)
@functools.lru_cache(400000)
def palabras(nombre,ca=False):
    s=sa((nombre or '').lower().replace('ñ','n').replace('·','').replace('’',"'").replace('`',"'").replace('´',"'")); s=re.sub(r'\b([dl])\'',r'\1 ',s); s=re.sub(r"'s\b",'s',s); s=s.replace("'",'')
    if ca: s=' '.join(CA.get(w,w) for w in re.findall(r'[a-z0-9%.,/+&-]+|\S',s))
    s=re.sub(r'(?<=\d),(?=\d)','.',s); s=re.sub(r'(\d)\s+%',r'\1%',s)
    s=s.replace('0.0','0,0')
    for p,r in SIN: s=p.sub(r,s)
    s=CANTIDAD.sub(' ',s); s=re.sub(r'\b(?:pack|pk|paq\w*|lote|caja|bandeja|bolsa|estuche|x)\.?\s*(?:de|x)?\s*\d+\b(?!%)',' ',s); s=re.sub(r'\b\d+\s*(?:u|ud|uds|un|und|unid|unidad|unidades|unitats|latas?|botellas?|bricks?|briks?|bolsitas?|sobres?|capsulas?|porciones|lonchas|lavados|rebanadas|raciones|piezas|pz|pcs|tarrinas|vasitos)\b\.?',' ',s)
    s=re.sub(r'(?<=[a-z])[.](?=[a-z ]|$)',' ',s); s=re.sub(r'[^a-z0-9%.]+',' ',s); s=re.sub(r'(?<!\d)\.|\.(?!\d)',' ',s)
    return tuple(w for w in s.split() if w not in STOP)
def clave(nombre,marca=None,ca=False,neutras=NEUR):
    W=[raiz(w) for w in palabras(nombre,ca)]; M=[raiz(w) for w in palabras(marca or '',False)] if marca and marca.lower() not in('sin marca','clarel') else []
    T={w for w in W+M if w not in neutras and not re.fullmatch(r'\d{5,}|[a-z]',w)}
    m={w for w in T if w in MADRE}
    return frozenset(T-m if len(T-m)>=2 else T)
if __name__=='__main__':
    for n,m,ca in [('CAMPOFRÍO Naturarte Pechuga de pavo cocida, en lonchas finas 150 g. Producto sin gluten','CAMPOFRÍO',False),('Pechuga de pavo en lonchas Campofrío Naturarte 150 g',None,False),('DANONE Iogurt amb gust de llimona','DANONE',True),('Yogur de limón Danone 4x120 g',None,False),('Leche semidesnatada Central Lechera Asturiana 6 x 1,5 L',None,False),('PULEVA Llet semidesnatada sense lactosa 6x1L en cartró','PULEVA',True),('Coca-Cola Zero lata pack 12x33 cl',None,False),('Galletas digestive avena choco Gullón 425 g',None,False),('Chocolate negro 85% cacao Valor 100g',None,False)]:
        print(sorted(clave(n,m,ca)),cantidad(n),'|',n)
