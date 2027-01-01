# Cuándo NO son el mismo producto: atributos que tienen que coincidir (light, sin lactosa, integral, sin sal, sabores, tamaño…)
import re
from clave import raiz,sa
SINO=[({'zero','cero','sinazucar','0%','0','zer'},'~az0'),({'light','liger'},'~light'),({'virgenextra','virgenextr'},'~aove'),({'coctel','cocktail','mix','combinad','surtid'},'~mix'),({'recubiert','cubiert','banad','baniad'},'~cub'),({'sandwich','bocadill'},'~sand'),({'tostad','torrad','horn'},'~tost'),({'crujient','cruixent'},'~cruj'),({'burger','burguer','hamburgues'},'~burg'),({'dor','d´or','dro'},'~dor'),({'bbq','barbaco'},'~bbq'),({'choco','choc','chocolat','cacao','caca'},'~choc'),({'spaghetti','espagueti','spaguetti'},'~espag'),({'artesan','artesanal'},'~artes'),({'mejican','mexican','mexic'},'~mex'),({'cooki','cookies'},'~cooki'),({'jugo','zumo','suc'},'~zumo'),({'nectar','nectars'},'~nectar'),({'chip','chips'},'~chip'),({'aceit','oli'},'~aceit'),({'deshidratad','sec','seca'},'~seco'),({'rellen','farcit'},'~rell'),({'festuc','pistach','pistacchi'},'~pist'),({'pechug','fiambr'},'~pech'),({'finisim','extrafin','fino','fin'},'~fino'),({'instantane','instant','soluble','solubl'},'~instant'),({'tova','bland','tiern'},'~tova'),({'palit','bastoncit','barrit','stick','bastonet'},'~palit'),({'aperitiv','aperitiu','snack'},'~aper'),({'premium','suprem','superior','selecc','gourmet','especial','especialidad','gold','oro'},'~prem'),({'probiotic','bifidu','bifidus'},'~bif'),({'protein','proteic'},'~prot'),({'0grasa','desnatad','desnatada'},'~desn')]
SIN={w:c for S,c in SINO for w in S}
NEUT={raiz(w) for w in 'danone nestle bonarea eliges matutano spar hacendado ametller sirena kg mm vasito vasitos maletin grageas ingrediente ingredientes especialidad natur estilo cocinar apertura hacer montar pika simpson mostrador forma numero edicion favorito favoritos sabrosisimo agradable origen casa pack tarrina bipack ahorro nueva receta calidad textura cremosa cremoso crema_ suave_ liquido liquida elpozo gallinablanca pascual unilever kraft heinz_ bimbo grefusa_ campofrio_ gullon_ fontaneda_ cuetara_ siro familiar pequeno grande mediano mini_ pn pne neto escurrido horno sarten freir parrilla plancha wok micro microondas troceado trozos taquitos tiras lonchas rodajas corte cortado cortada cort loncheado fileteado filetes porciones raciones dosificador bocabajo antigoteo spray_ grande maxi_ xl_ vuelca abrefacil facil tradicional clasico clasica original classic autentico horneado horneadas seleccion premium supremo superior gourmet plus_ gold_ vegano_ vegetal_ mediterraneo_ refrigerado refrigerada congelado congelada temperatura ambiente fresca_ fresco_ fresquibolsa bandeja formato envase tetrabrik mostrador agricultura cultivo gama marca surtido variedad sabor gusto refresco bebida refrescante refrescantes producto alimento preparado elaborado apto ideal rico rica fuente alto contenido con sin_ de para calentar listo comer servir tomar base postre aperitivo aperitivos snack galletas_ galleta_ yogur_ queso_ leche_ salsa_ pasta_ sopa_ caldo_ patatas fritas frita caramelos caramelo golosinas gominolas dulces chocolate_ tableta barra bombones helado helados pizza conserva conservas embutido infantil ninos'.split() if not w.endswith('_')}
NEUT|={'acut','eacut','eacute','iacut','oacut','ntild','039','apos','quot','svalor','fresc','~instant','frig','droetker','oetker','fundid','mayones','papa','~sand','bierz','~bif','~cub','huert','lisa','redond','~mex','barquill','%','dark','navidad','tgt','cola','colesterol','drink','fusian','goma','max','preparat','separador','vita','mezcl','te','~aceit','petit','wafer','waffer','grage','pn','ud','uds','un','uni','lata','lat','brik','tarr','pet','vas','bot','boc'}
CRIT={'~nectar','azucarad','cherry','jamon','ques','pica','diet','~forma','~az0','~light','integral','sinlactos','sinlactosa','eco','sinalcohol','sinalcohol','sinsal','bajosal','~prot','~desn','semidesnatada','semidesnatad','entera','enter','0grasa','singluten','sing','negr','blanc','leche','lech','picant','sincafeina','sincafein','descafeinad','vegan','ahumad','pavo','poll','cerd','terner','cabr','ovej','caca_','trufad','truf','crud','cocid','congas','singas','sinpulpa','sinpulp','sinhueso','sinpiel','calci','omega','enriquecid','mantequill','aceituna_','girasol','~aove','virgen','refinad','almendr','avellan','coco','limon','naranj','fres','platan','melocoton','pina','mang','pera','manzan','frambues','arandan','tropical','vainill','caramelizad','miel','menta','ment','atun','salmon','merluz','bacalao'}
from nucleo import CL,nucleo,choca
from ingred import nz
import functools
@functools.lru_cache(20000)
def clase(w):
    """clase de comida a la que pertenece una palabra ya recortada («yogur», «gallet»…)"""
    for f in('','s','a','o','e','as','os','es','ta','tas'):
        for k,p in CL:
            if p.fullmatch(w+f): return k
    return None
FORMA=[('lon',r'lonchas?|loncheado|llesques|tallat|lonxes|fileteado|sandwich'),('por',r'porciones|porcions|quesitos|triangulos'),('ral',r'rallad[oa]|ratllat|hilos'),('bol',r'\bbolas?\b|perlas|mini bolas'),('cun',r'cuña|cuñas|tascon'),('tac',r'tacos|taquitos|dados|daus'),('unt',r'untar|untable|crema de queso')]
FORMA=[(k,re.compile(r'(?<![a-zñ])(?:'+p+r')(?![a-zñ])')) for k,p in FORMA]
@functools.lru_cache(200000)
def forma(n):
    x=nz(n); return frozenset(k for k,p in FORMA if p.search(x))
TRIGO=re.compile(r'\bpastas?\b|macarr|espagu|spagu|spaghe|fide[ou]|plumas?\b|plomes|penne|helice|espiral|tallar|tagliat|lasa[ñn]|canelon|fusilli|tiburon|farfalle|estrellita|\bpan\b|\bpa\b|panecillo|panet|baguet|chapata|\bmolde\b|motlle|tostad|torrad|biscot|\bpicos\b|colines|regaña|bastonet|galleta|galet|cookie|cracker|bizcoch|pa de pessic|magdalena|croissant|donut|palmera|napolitana|sobao|muffin|brownie|\btarta|pastel|pizza|\bmasa\b|hojaldre|harina|farina|rebozad|empanad|arrebossat|croquet|nugget|san jacobo|ñoqui|gnocchi|ravioli|tortellini|wafer|barquillo|gofre|crep|churro|cuscus|cous|bollo|ensaimada|roscon|panettone|tortita|tortillas?|wrap|rosquill')
def norm(k): return {SIN.get(w,w) for w in k}
def difs(p,r,neutra,np_=None,nr=None):
    """palabras que distinguen: las que tiene uno y el otro no. Un nombre de comida («yogur») solo es relleno si es la propia cosa, no un sabor"""
    a,b=norm(p),norm(r)
    def neu(w,n):
        if w=='~prem' or re.fullmatch(r'\d{1,2}',w): return True
        if w=='trig' and n and nucleo(n) in('pan',None) : return True
        if w=='carn' and n and nucleo(n) in('pizz','emb'): return True
        if w=='vegetal' and n and re.search(r'^(?:\S+ )?(?:bebida|beguda|preparad|alternativa|crema)',nz(n)): return True
        if w=='vac' and n and nucleo(n) in('beb','yog'): return True
        if w=='vaca' and n and nucleo(n) in('beb','yog','gra'): return True
        if w=='soja' and n and 'alpro' in nz(n): return True
        if w=='grieg' and n and re.search('oikos|feta',nz(n)): return True
        if w in('polv','~seco') and n and re.search('gelatina|sopa|cacao|flan|pure',nz(n)): return True
        if not(w in NEUT or neutra(w)): return False
        if n is None: return True
        c=clase(w); return c is None or c==nucleo(n) or nucleo(n) is None
    A={w for w in a-b if not neu(w,np_)}; B={w for w in b-a if not neu(w,nr)}
    if np_ and nr and re.search(r'patat|papas?\b|lay.?s',nz(np_+' '+nr)) and bool(re.search(r'\bhorno|\bforn\b|al horno|hornead',nz(np_)))!=bool(re.search(r'\bhorno|\bforn\b|al horno|hornead',nz(nr))): A.add('~horno')
    if ('singluten' in a)!=('singluten' in b) and (TRIGO.search(nz(np_ or '')) or TRIGO.search(nz(nr or ''))): (A if 'singluten' in a else B).add('singluten')
    if np_ and nr:
        f,g=forma(np_),forma(nr)
        if f and g and not f&g: A.add('~forma')
        elif (f^g)&{'lon','ral','por','unt'} and ('mozzarella' in nz(np_) or 'queso' in nz(np_) or 'formatge' in nz(np_)): A.add('~forma')
    return A,B
