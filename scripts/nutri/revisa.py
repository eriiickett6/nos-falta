# Repaso de lo que dicen las propias fichas: ¿tiene sentido cada número para ese tipo de producto? Señala lo raro.
import pickle,collections,math,re,sys
import numpy as np
from calcula import *; from compara import *; from clave import *
from ingred import nz
bien0=lambda r:bool(r.get('t')) and any((r['t'].get(k) or 0)>0 for k in('kcal','kj','gra','hc','pro','sal'))
VEC=('gra','sat','hc','az','pro','sal')
def alertas(r,x):
    """fallos que se ven con la lista de ingredientes en la mano"""
    t=r['t']; i=nz(corta(r['ing'] or '')); A=[]; n=nz(r['name']); g=lambda k:t.get(k)
    if g('gra') and g('gra')>=1.5 and g('sat') is not None:
        q=g('sat')/g('gra'); coco=re.search(r'\bcoco\b|palmiste|coprah|grasas? vegetales?|manteca de cacao|chocolate|palma|karite',i+' '+n)
        if g('sat')==0 and g('gra')>=2: A.append('saturadas 0 con grasa')
        elif q<.045 and g('gra')>=6: A.append('saturadas demasiado bajas')
        elif q>.80 and not coco: A.append('saturadas demasiado altas')
        elif q>.55 and re.search(r'cerdo|jamon|pollo|pavo|chorizo|salchich|atun|salmon|anchoa|merluza',n) and not re.search(r'queso|nata|mantequilla|leche|bechamel|coco|hojaldre|palma',i+n): A.append('saturadas altas para carne o pescado')
    if g('az')==0 and re.search(r'(?:^|, ?)(?:azucar|jarabe de glucosa|miel|zumo|leche\b|leche entera|leche desnatada)',i[:90]) and (g('hc') or 0)>=3: A.append('azúcar 0 con azúcar en los ingredientes')
    if g('sal')==0 and re.search(r'(?:^|, ?|\()sal(?:$|,|\.| marina| y |\))',i) and x.get('tipo')!='bebida': A.append('sal 0 con sal en los ingredientes')
    if g('sal') is not None and g('sal')>6 and not re.search(r'anchoa|bacalao|salaz|mojama|hueva|soja|caldo|pastilla|sopa|sazon|jamon|cecina|aceituna|alcaparra|miso|tamari|salsa|sal\b|mostaza|boquer|salmuera|avecrem|lomo|embuch|queso azul|roquefort|chorizo|salami|pimenton|adobo|especia|sobre|umeboshi|encurt|pepinillo|tocino|panceta|paleta|curad|arenque|salad|noodle|yatekomo|ramen',n): A.append('sal muy alta')
    if otro_producto(r): A.append('ingredientes de otro producto')
    if g('sal') is not None and .001<g('sal')<.01 and re.search(r'(?:^|, ?)sal(?:$|,|\.)',i): A.append('sal casi nula con sal en los ingredientes')
    return A
ESPERA=[(r'\batun|tonyina',r'atun|tonyina|thunnus|tunid|bonito|katsuwonus'),(r'\bsalmon\b',r'salmon|salmo\b|oncorhyn'),(r'\bmerluza|\blluç',r'merlu|lluç'),(r'\bbacalao|bacalla',r'bacalao|bacalla|gadus|abadejo|carbonero|pescado'),(r'\bpollo\b|pollastre',r'pollo|\bave|pollastre|gallina|chicken'),(r'\bpavo\b',r'pavo|gall dindi|\bave'),(r'^(?:\S+ ){0,2}quesos?\b|formatge',r'leche|queso|cuajo|suero|nata|lacte|formatge|llet|coco|anacardo|soja'),(r'^(?:\S+ ){0,1}leche\b',r'leche|suero|lacte|llet|milk'),(r'^(?:\S+ ){0,1}(?:yogur|kefir|bifidus)',r'leche|yogur|soja|coco|lacte|llet|avena|almendra|anacardo|fermento'),(r'^(?:\S+ ){0,2}arroz\b(?! con)',r'arroz|arro[cs]'),(r'garbanzo',r'gar[bg]an[zg]|cigro'),(r'lenteja',r'lentej'),(r'^(?:\S+ ){0,2}tomate',r'tomate|tomaquet'),(r'aceituna|\bolivas?\b(?! )',r'aceituna|oliva'),(r'^(?:\S+ ){0,1}chocolate',r'cacao|chocolate'),(r'^(?:\S+ ){0,1}galletas?',r'harina|avena|arroz|maiz|trigo|almidon|cereal|semilla|almendra|quinoa|coco|queso|tapioca'),(r'^(?:\S+ ){0,1}pan\b(?! de higo)',r'harina|trigo|centeno|avena|almidon|espelta|cereal|maiz|semilla|masa'),(r'^(?:\S+ ){0,1}miel\b',r'miel'),(r'\bjamon\b',r'jamon|cerdo|pernil|porc|pavo|pollo|iberic|sal\b|pork|aroma'),(r'^(?:\S+ ){0,1}aceite\b',r'aceite|oliva|girasol|semilla|coco|sesamo|orujo|oli\b'),(r'^(?:\S+ ){0,1}patatas\b',r'patat|papa'),(r'\bsardin',r'sardin'),(r'mejillon',r'mejillon|mytilus|musclo'),(r'anchoa|boquer',r'anchoa|boquer|engraulis'),(r'\bgulas?\b|surimi',r'surimi|pescado'),(r'mermelada|confitura',r'azucar|fruta|fresa|melocoton|naranja|edulcor|frambuesa|arandano|albaricoque|ciruela|mora|higo|pectina|maltitol|zumo|tomate|pimiento'),(r'^(?:\S+ ){0,1}(?:macarrones|espaguetis?|spaghetti|fideos|pasta|tallarines|helices|lasa)',r'trigo|semola|harina|maiz|arroz|lentej|garbanz|konjac|huevo|espelta|guisante'),(r'cacahuet',r'cacahuet|mani\b|peanut|frutos secos'),(r'almendra',r'almendra|almond|aroma|frutos'),(r'\bnuez\b|nueces',r'nuez|nueces|nut|aroma|nou'),(r'zumo de (?:naranja|manzana|piña|uva|tomate)',r'naranja|manzana|piña|uva|tomate|zumo|fruta')]
ESPERA=[(re.compile(a),re.compile(b)) for a,b in ESPERA]
def otro_producto(r):
    """¿los ingredientes son de otra cosa? (pasa: fichas de atún con los ingredientes de un pan)"""
    i=nz(corta(r['ing'] or '')); n=nz(r['name'])
    if len(i)<8 or re.search(r'vegan|vegetal|plant|veggie|imitacion|sabor|heura|tofu|el pavo|sazonador|especias?\b|para (?:pollo|pescado|salmon|merluza|asar)|^salsa|fideos (?:de )?(?:chocolate|colores|cacao|vahine)|^pasta de (?!trigo)|leche de coco|macadamia|lechera|condensada|pan de cadiz|papas|bolsa|alga|espagueti de mar|konjac|guayaba|jamon de pato|barrita|callos',n): return False
    if re.search(r'^(?:ver |no contiene|puede contener|sin gluten|producto |informacion|contiene |mezcla|obtenido|variedad|conserv|manten)',i) or 'ver en el embalaje' in i: return False
    return any(a.search(n) and not b.search(nz(r['ing'])) for a,b in ESPERA)
class Vecinos:
    """compara cada tabla con la de los productos de nombre más parecido (de cualquier marca)"""
    def __init__(s,R):
        s.R=R; df=collections.Counter(w for r in R for w in r['kg']); n=len(R); s.idf={w:math.log((n+1)/(c+.5)) for w,c in df.items()}; s.V={w:i for i,w in enumerate(df)}
        import scipy.sparse as sp; s.sp=sp; s.M=s.mat([r['kg'] for r in R]).T.tocsr()
    def mat(s,K):
        I=[];J=[];D=[]
        for i,k in enumerate(K):
            tot=math.sqrt(sum(s.idf.get(w,9.)**2 for w in k)) or 1
            for w in k:
                if w in s.V: I.append(i);J.append(s.V[w]);D.append(s.idf[w]/tot)
        return s.sp.csr_matrix((D,(I,J)),shape=(len(K),len(s.V)),dtype=np.float32)
    def top(s,K,n=24,lote=500):
        A=s.mat(K)
        for a in range(0,len(K),lote):
            X=(A[a:a+lote]@s.M).tocsr()
            for i in range(X.shape[0]):
                l,h=X.indptr[i],X.indptr[i+1]; d=X.data[l:h]; ix=X.indices[l:h]
                if len(d)>n: q=np.argpartition(-d,n)[:n]; d,ix=d[q],ix[q]
                o=np.argsort(-d); yield a+i,ix[o],d[o]
