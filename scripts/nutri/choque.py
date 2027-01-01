# Palabras que, si las lleva un nombre y el otro no, dicen que NO es el mismo producto (aunque la marca y lo demás coincidan)
import re
from ingred import nz
R=re.compile
def sale(p,a,b): return bool(p.search(a))!=bool(p.search(b))
MONTAR=R(r'\bmontar\b|\bmuntar\b|chantilly'); CARAM=R(r'\bcaramelo\b|\bcaramel\b|\btoffee\b|dulce (?:de )?leche|dolc de llet|butterscotch'); FRITO=R(r'\bfrit[oa]s?\b|sofregit|\bfregi(?:t|da|des|ts)\b|sofrit'); HORTA=R(r'cebolla|\bceba|\bajos?\b|\ball\b|tomate|tomaquet|berenjena|calabacin')
DULCE=R(r'\bdulces?\b|\bdolc(?:os|a|es)?\b'); DULCEOK=R(r'chistorra|bagel|arandan|nabiu|datil|chili|maiz|blat de moro|membrill|codony|chorizo|xoric|pimient|pebrot|carbon|carbo\b|golosin|gominol|deseos|sardin|pimenton|boniato|moscatel|dolca|naturaleza|salsa dulce|agridulce|batata')
PREPA=R(r'(?:preparad[oa]|preparat|mezcla|mix|base) (?:panificable )?(?:para|per(?: a)?) '); PREPAOK=R(r'royal|oetker|vahine|microondas|preparad|barreja|masa\b|preparat|mezcla|\bmix\b|harina|farina|polvo|pols|base|beber|beure|cocinar|cuinar|untar')
TE=R(r'\bte\b|\btea\b|\btes\b'); TEOK=R(r'kombucha|monster|president|nata|nestea|fuze|lipton|aquarade|arizona|pompadour|hornimans|infusi'); AGUA=R(r'\bagua\b|\baigua\b'); AGUAOK=R(r'tonica|firgas|vitamin|hohes|sifon|soda|coco|gazpacho|well')
NATI=R(r'natillas?|natilles'); YOG=R(r'yogur\w*|yoghour|iogurt'); BEB=R(r'\bbebida|\bbeguda|\bbatido|\bbatut|\bbrik\b|\bbrick\b|\bbeber\b|\bbeure\b|bebible|\bdrink\b|horchata|orxata'); POST=R(r'postre|yogur|iogurt|especialidad|skyr|natilla|natilles|\bflan|\bflam|mousse|cuajada|gelatina|producte vegetal|producto vegetal|preparado de soja|preparado soja|petit')
POLVO=R(r'\bpolvo\b|\bpols\b|soluble|instantane|granulado'); POLVOK=R(r'cacao|fideo|noodle|pasta|yakisoba|yatekomo|espesante|maizena|nesquik|royal|postre|brownie|bizcocho|parmesan|padano|reggian|natilla|budin|pudin|\bcacau|soluble|polvo|pols|instantan|granulad|gelatina|cafe|leche|llet|flan|flam|pure|levadura|sopa|crema|caldo|queso|formatge|cola ?cao|azucar glas|sucre')
TOQUE=R(r'\btoque\b|\btoc d'); TOQUEOK=R(r'doritos|marisco|zanahoria|gourmet|napolitana|tortita|arroz con leche|agua|aigua|calabaza|carabassa|nata|limon'); BARB=R(r'barbacoa|\bbbq\b|barbecue'); GOFIO=R(r'gofio'); RALL=R(r'rallad|ratllat'); PAN=R(r'\bpan\b|\bpa\b')
DARK=R(r'\bdark\b|\bnoir\b'); DARKOK=R(r'negro|negra|\bdark\b|fondant|noir|\b(?:7|8|9)\d ?%|intens'); HEL=R(r'helad|gelat\b|gelats|sorbete|\bpolos?\b|\bconos?\b'); HELOK=R(r'helad|gelat\b|gelats|sorbet|\bpolos?\b|\bconos?\b|cornet|magnum|maxibon|haagen|pirul|frigo|menorquina|ben ?& ?jerry|tarrina|calippo|twister|solero|almendrado|sandwich')
CERE=R(r'\bcereales\b|\bcereals\b'); GALL=R(r'galleta|galeta|galetes|cookies?'); SURT=R(r'surtid|assortit|assortid'); VEGC=R(r'\bvegetal\b'); MOLDE=R(r'molde|motlle'); COCINAR=R(r'\bcocinar\b|\bcuinar\b')
FHIER=R(r'finas hierbas|fines herbes|\bf ?\. ?h\b'); LIMP=R(r'\s+')
SALSAS=[(k,R(p)) for k,p in[('mayo',r'mayones|maiones|salsa fina|ligeresa|veganesa|lactones'),('most',r'\bmostaza|\bmostassa'),('ketc',r'ketchup|quetxup|catsup'),('sopa',r'\bsopa|\bcaldo|\bbrou\b|\bcrema de (?:verd|cala|cham|pue|zana|esp)'),('frito',r'tomate frito|tomaquet fregit'),('pesto',r'pesto'),('alioli',r'all?ioli'),('vinag',r'vinagreta|vinagre')]]
SALN=R(r'salsa|pisto|sofregit|mayones|maiones|ligeresa|ketchup|quetxup|mostaza|mostassa|all?ioli|pesto|tomate frito|tomaquet fregit|vinagreta|guacamol|hummus|bolognes|boloñes|bolonyes|carbonar|barbacoa|\bbbq|brava|tabasco|sriracha|teriyaki|worcester|perrins|soja|curry|chovi|romesco|calçot|bechamel|besamel|solis|orlando|raviol|tortellin|canelon|lasa|rotllet|rollit|mejillon|musclos|albondig|nugget|patatas|sofrito|chimichurri|tartar|cesar|yogur|barilla|heinz|knorr|calve|hellmann|pimientos? asado|pizza|alubia|atun|tonyina|calamar|sardin|membrill|carne|costill|ternera|pollo|fideo|noodle|pasta|macarron|espagueti|spaghetti|risketos|doritos|palitos|calendari|dulce|caramel|toffee|tomate|tomaquet')
BARQ=R(r'barquillo|\bneul[ae]'); BARQOK=R(r'barquillo|cigarrill|\bneul|wafer|waffer|artinata|cubes|round|neula|kit ?kat|cucuruch|cono|quickbury|tirma|ambros')
GRANO=R(r'\barroz|\barros\b|quinoa|cous|cus ?cus|avena|civada|bulgur|espelta|trigo sarraceno|lentej|garbanz|alubia|judion')
PASTI=R(r'pastillas?|cubitos?|\bdados?\b|comprimid|granulad'); LIQUI=R(r'\b\d+(?:[.,]\d+)? ?(?:l|lt|litros?|ml|cl)\b|\bbrik\b|\bbrick\b|cartro'); CALDO=R(r'caldo|\bbrou\b|avecrem|fumet|consome')
DUO=R(r'\bduo\b|\bdos sabores|\b2 (?:sabores|colores|gustos)|doble crema|chocoleche|chocomix'); BLANCA=R(r'(?:leche|llet) (?:y |con |amb |de |i )?(?:avellana|avellanes)|crema de (?:leche|llet)'); CACAO=R(r'cacao|cacau|choco')
BARRA=R(r'\bbarras?\b|barrit|barret'); UNTA=R(r'\buntar|\buntable|per untar|spread'); MANTE=R(r'mantequilla|mantega'); PURO=R(r'\b100 ?%|exprimid|espremu|\bpremium\b'); MEZCL=R(r'\bnectar|\bclasico\b|\bbebida\b|\bbeguda\b')
def grano(a,b,qa,qb):
    """arroz, quinoa… cocidos en vasito frente a crudos en paquete: por el nombre o por el tamaño de cada envase"""
    a,b=nz(a),nz(b)
    if not(GRANO.search(a) and GRANO.search(b)) and 'gelatina' not in a+b: return False
    if 'gelatina' in a and 'gelatina' in b and qa and qb and qa[0] and qb[0] and min(qa[2] or qa[0],qb[2] or qb[0])<=70<90<=max(qa[2] or qa[0],qb[2] or qb[0]): return True      # el sobre en polvo no es la gelatina ya hecha
    v=lambda z,q:True if re.search(r'vasit|\bvasos?\b|microondas|1 minuto|listo|cocid|tarrina',z) or re.search(r'lentej|garbanz|alubia|judion',z) and re.search(r'frasco|\bbotes?\b|\blatas?\b|\btarros?\b|\bcon\b|\bamb\b|\ba la\b|litoral|espinac|verdur|chorizo|guisad|estofad|riojana|vasca',z) or re.search(r'\barroz|\barros',z) and re.search(r'\bxl\b|pack 2\b',z) or q and q[0] and q[3]=='g' and q[0]<=260 and q[1]>1 else False if q and q[0] and q[3]=='g' and q[0]>=400 else None
    x,y=v(a,qa),v(b,qb); return x is not None and y is not None and x!=y
def choque(a,b,ca=None,cb=None):
    """a, b: nombres · ca, cb: categorías. Devuelve por qué no pueden ser el mismo (o None)"""
    a,b=(re.sub(r'dulce noel',' ',nz(z)) for z in(a,b)); ca,cb=str(ca or ''),str(cb or '')
    if sale(MONTAR,a,b) and re.search(r'nata|crema|nada',a+' '+b): return 'montar'
    if sale(CARAM,a,b) and not re.search(r'\bcaramel[·.]?l?i?t?z',a+' '+b) and not all(re.search(r'caramel|gominol|golosin|chupa|smint|halls|respiral|werther|solano|sugus|midel|miguela|twix|snickers|mars\b|lion\b|macadamia',x) for x in(a,b)): return 'caramelo'
    if sale(FRITO,a,b) and HORTA.search(a) and HORTA.search(b) and not re.search(r'salsa|solis|orlando|chips|patat',a+' '+b): return 'frito'
    if sale(DULCE,a,b) and not DULCEOK.search(a+' '+b): return 'dulce'
    for x,y in((a,b),(b,a)):
        if PREPA.search(x) and not PREPAOK.search(y): return 'preparado para'
        if POLVO.search(x) and not POLVOK.search(y): return 'en polvo'
        if re.search(r'\bpolvo\b|\bpols\b|soluble|instantane',x) and BEB.search(y) and not re.search(r'polvo|pols|soluble|instantan',y): return 'polvo/bebida'
        if BEB.search(x) and not POST.search(x) and POST.search(y) and not BEB.search(y) and not re.search(r'liquid|100 ?ml|actimel|danacol|activia',x+' '+y): return 'bebida/postre'
        if NATI.search(x) and YOG.search(y) and not NATI.search(y): return 'natillas/yogur'
        if DARK.search(x) and not DARKOK.search(y): return 'dark'
        if HEL.search(x) and not re.search(r'bombon(?:es)? en cono',x) and not HELOK.search(y) and cb+ca and not (cb if x is a else ca).startswith('congelados'): return 'helado'
        if CERE.search(x) and not CERE.search(y) and GALL.search(y) and not GALL.search(x) and 'flakes' not in x+y: return 'cereales/galletas'
        if re.match(r'(?:\S+ )?cereales de galleta',x) and not CERE.search(y): return 'cereales/galletas'
        if CERE.search(x) and not CERE.search(y) and re.search(r'cacao|soluble|polvo',y): return 'cereales/cacao'
        if CALDO.search(x) and CALDO.search(y) and PASTI.search(x) and not PASTI.search(y) and LIQUI.search(y): return 'pastillas/caldo'
        if BARRA.search(x) and not BARRA.search(y) and re.match(r'(?:\S+ ){0,2}(?:cereales|cereals|muesli|granola)\b',y) and not re.search(r'snack|unidades|\buds?\b',y): return 'barrita/cereales'
        if (ca if x is a else cb)=='congelados.helados' and (cb if x is a else ca).startswith('lacteos.') and not HELOK.search(y) and re.search(r'yogur|iogurt|natilla|cuajad',y): return 'helado/yogur'
        if PURO.search(x) and not MEZCL.search(x) and MEZCL.search(y) and not PURO.search(y) and re.search(r'zumo|\bsuc\b|granini|juver|don simon',x+' '+y) and not re.search(r'\bfree\b|bebida (?:de|vegetal)',x+' '+y): return 'zumo/néctar'
    if MANTE.search(a) and MANTE.search(b) and sale(UNTA,a,b): return 'fácil de untar'
    if re.search(r'nocilla|crema (?:de |al )?(?:cacao|cacau)',a+' '+b):
        if sale(DUO,a,b) and not all(DUO.search(z) or re.search(r'cacao y leche|cacau i (?:crema de )?llet|cacaco y leche',z) for z in(a,b)): return 'dúo'
        if (BLANCA.search(a) and not CACAO.search(a))!=(BLANCA.search(b) and not CACAO.search(b)): return 'nocilla blanca'
    if sale(R(r'\bgourmet\b'),a,b) and CALDO.search(a) and CALDO.search(b) and 'gallina blanca' in a+b and not re.search('navidad|nadal',a+b): return 'gourmet/clásico'
    if sale(R(r'\bsin (?=pet\b|lata\b|botella|brik|brick|\d|$)|\bsin [a-z]+ \d'),a,b) and re.search(r'nestea|refresc|granini|juver|don simon|fanta|kas\b|trina',a+' '+b) and not re.search(r'sin (?:azucar|gas|gluten|lactosa|pulpa|cafeina|alcohol)',a+' '+b): return 'sin azúcar'
    if sale(TE,a,b) and not TEOK.search(a+' '+b): return 'té'
    if sale(AGUA,a,b) and not AGUAOK.search(a+' '+b): return 'agua'
    if sale(TOQUE,a,b) and not TOQUEOK.search(a+' '+b): return 'toque'
    if sale(BARB,a,b) and not re.search(r'gublins|vaqueros',a+' '+b): return 'barbacoa'
    if sale(FHIER,a,b): return 'finas hierbas'
    SA=[k for k,p in SALSAS if p.search(a)]; SB=[k for k,p in SALSAS if p.search(b)]
    if SA and SB and not set(SA)&set(SB): return 'otra salsa'
    if GOFIO.search(a) and GOFIO.search(b) and {k for k in('trigo','millo','maiz','mezcla','cebada','garbanzo','espelta') if k in a}!={k for k in('trigo','millo','maiz','mezcla','cebada','garbanzo','espelta') if k in b}: return 'gofio'
    if PAN.search(a) and PAN.search(b) and sale(RALL,a,b): return 'pan rallado'
    if re.search(r'\bpimientos?\b|\bpebrots?\b',a+' '+b) and re.search(r'\bpimienta\b|\bpebre\b',a+' '+b) and (bool(re.search(r'\bpimientos?\b|\bpebrots?\b',a))!=bool(re.search(r'\bpimientos?\b|\bpebrots?\b',b))): return 'pimiento/pimienta'
    for x,y in((a,b),(b,a)):
        if re.search(r'\bsalsas?\b',x) and not SALN.search(y): return 'salsa'
        if re.search(r'fiambre',x) and re.search(r'filete|fresc|troce|solomillo|entera?\b|contramuslo|muslo|alitas',y) and not re.search(r'fiambre|lonch|braseada|cocid|asad',y): return 'fiambre/carne'
        if re.search(r'lomo alto|chuleton',x) and re.search(r'lomo bajo|entrecot',y): return 'lomo alto/bajo'
        if re.search(r'muslo',x) and re.search(r'muslo',y) and re.search(r'filete|deshuesad|sin piel|sense pell|sin hueso',x) and not re.search(r'filete|deshuesad|sin piel|sense pell|sin hueso|pavo asado',y): return 'muslo sin piel'
        if 'bifidus' in x and 'bifidus' not in y and not re.search(r'activia|actimel|danone|kefir',x+' '+y): return 'bífidus'
        if re.search(r'preparad[oa] (?:de|para) (?:crema|verdura|caldo|sopa|pure)',x) and not re.search(r'preparad',y): return 'preparado de'
        if re.search(r'\bcola\b',x) and not re.search(r'\bcola\b|coca|pepsi|cao\b|colacao',y) and not re.search(r'refresc|coca|pepsi|gamba|langostin|colas? de|gambon|rape|dracula',x+' '+y): return 'cola'
        if re.search(r'\bpockets?\b',x) and not re.search(r'\bpockets?\b',y) and 'tortilla' in x+y: return 'pocket'
        if re.search(r'pequen[oa]s? nesquik|petit|postres?\b',x) and re.search(r'soluble|instantan|\bpolvo\b|cacao nesquik',y): return 'postre/cacao'
        if POLVO.search(x) and re.search(r'\bchocolate|xocolata',y) and not re.search(r'polvo|pols\b|soluble|instantan|a la taza|paladin|nescafe|cafe',y) and not re.search(r'cacao(?! ?(?:\d|especial))|cacau',re.sub(r'\d+ ?% (?:de )?(?:cacao|cacau)','',y)): return 'tableta/polvo'
        if GALL.search(x) and MOLDE.search(y) and not GALL.search(y): return 'galletas/pan'
        if re.search(r'postre lacteo',x) and re.search(r'yogur|iogurt',y) and not re.search(r'danone|yopro|alpro|oikos',x+y): return 'postre/yogur'
        if re.match(r'(?:\S+ ){0,3}(?:queso|formatge) (?:\S+ ){0,2}fresc[oa]?\b',x) and not re.search(r'lasa|pizza',x) and not re.search(r'fresc|boursin|cottage|burgo|mozzarella|mascarpone|ricotta|requeson|\bmato\b|feta|untar|batido|batut|quark|philadelphia|kiri|saint moret|0 ?%',y): return 'queso fresco'
        if MOLDE.search(y) and re.search(r'\bpan\b|\bpa\b',y) and not re.search(r'\bpan(?:es|ecillos?)?\b|\bpa\b|\bpanets?\b|molde|motlle|rebanad|bimbo|hogaza|oroweat|silueta|bagel|artesano',x): return 'pan de molde'
        if BARQ.search(x) and not BARQOK.search(y): return 'barquillo'
        if re.search(r'gourmet',x) and re.search(r'cla[s]+ic|original|tradicional',y) and not re.search(r'cla[s]+ic|original|tradicional',x) and not re.search(r'gourmet',y): return 'gourmet/clásico'
        if 'gran reserva' in x and 'reserva' in y and 'gran reserva' not in y: return 'gran reserva'
        if re.search(r'frasco|tarro|vidrio',x) and re.search(r'lata|\b\d x \d\d|pack|\d ?x ?\d\d',y) and re.search(r'atun|bonito|tonyina|sardin|caballa|melva|ventresca',x) and not re.search(r'frasco|tarro|vidrio',y): return 'frasco/lata'
    ma,mb=[set(re.findall(r'\b(\d) (?=choco|quesos|formatges|formaggi|sabores|cereales|cereals|semillas|estaciones|leches|frutas|fruits)',z)) for z in(a,b)]
    if ma and mb and ma!=mb: return 'otro número'
    if SA and SB and ('mayo' in SA)!=('mayo' in SB): return 'otra salsa'
    if sale(SURT,a,b) and not all(re.search(r'surtid|assortit|assortid|variad|\bmix\b|coctel|cocktail|seleccion|selection|mini(?:s|atur)|calendari|caja roja|collection|rapsod|mezcl|mescl|barreja|multi',z) for z in(a,b)) and not re.search(r'sugus|reglero|danesita|mazapan|garcinuez|chupa|champs|dulces deseos|tropifrut|happy party|m(?:iste)?r ?corn|caga tio|discos? (?:de )?regaliz',a+' '+b): return 'surtido'
    if sale(R(r'\bmax\b'),a,b) and not re.search(r'pepsi|coca|zero|monster|funciona',a+' '+b): return 'max'
    if (HEL.search(a) or HEL.search(b) or ca=='congelados.helados' or cb=='congelados.helados') and not re.search(r'tarrina.*cono',a+b):
        FA,FB=[{k for k,p in(('sand',r'sandwich|sandvitx|sandwitch'),('cono',r'\bconos?\b|cornet|cucuruch|cucurutx|extreme'),('palo',r'bombon|\bpalos?\b|stick|\bpolos?\b|magnum|almendrado|pirulo|\bmini\b'),('tarr',r'tarrinas?|tarro|\b(?:4[0-9]\d|5\d\d|[6-9]\d\d|1000) ?(?:ml|g)\b|\b1 ?l\b|litro|cubo|barra|bloque')) if re.search(p,z)} for z in(a,b)]
        if not re.search('maxibon',a+b) and (FA and FB and not FA&FB or ('sand' in FA)!=('sand' in FB)): return 'forma de helado'
    return None
if __name__=='__main__':
    # las parejas que se están usando ahora mismo y chocan
    import pickle,json,collections
    T,conf=pickle.load(open('final.pkl','rb')); PAR=json.load(open('pares.json')); c=collections.Counter(); own={r['id']:r for r in T}
    for r in T:
        if r['fin'][0]!='nota' or not r.get('g') or r['modoF']=='propia': continue
        s=max((s for _,s in r['g']),key=lambda s:(choque(r['name'],s['name'],r['cat'],s['cat']) is None,len(r['k']&s['k'])/len(r['k']|s['k']))); m=choque(r['name'],s['name'],r['cat'],s['cat'])
        if m: c[m]+=1; print(m,'|',r['id'],r['src'][:5],r['name'][:58],'↔',s['src'][:5],s['name'][:58],'|',r['modoF'],'PAR' if str(r['id']) in PAR else '')
    print(c)
