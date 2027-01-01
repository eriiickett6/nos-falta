# ¿Cabe la fibra que declaran en la lista de ingredientes? Techo generoso según lo que lleva y en qué orden:  fibmax.py [a] [b]
import re
from ingred import trocea,corta,nz
D=[(r'\bfibras?\b|inulina|fructooligo|oligofructos|psyllium|psylio|plantago|achicoria|polidextros|dextrina|\bbambu|celulosa|salvado|konjac|glucomanan|alulosa|goma|carragenan|pectina|agar\b|alginato|garrofin|\bguar\b|xantana|e-?4[016]\d',90),(r'especia|pimienta|pimenton|canela|curcuma|comino|oregano|tomillo|romero|hierbas|curry|laurel|\bte\b|cafe|infusion|alga|\bnori\b|wakame|kombu|dulse|espirulina|germen',45),(r'chia|\blino\b|linaza',38),(r'cacao|cacau|algarroba',36),
 (r'chocolate|xocolat',18),(r'legumbre|lentej|llentia|garbanz|garganz|garrofon|cigro|alubia|judia|mongeta|guisante|pesol|soja|haba|altramu|frijol|edamame|azuki',26),(r'seta|champi|boletus|shii?take|hongo|trufa|rovell|niscalo',35),(r'\blevadura',28),(r'agave|atzavara',6),(r'coco\b',20),(r'alme?n?dra|anarcardo|peanut|almond|avellana|nuez|nueces|\bnous?\b|macadami|pistacho|cacahuet|anacardo|(?<!cham)piñon|sesamo|tahin|semilla|pipas?\b|castañ|amapola|girasol(?! alto)|calabaza|frutos? secos?|crema de',15),
 (r'tomate.{0,12}(?:seco|deshidr)',25),(r'integral|centeno|sarraceno|grano|copos|avena|cebada|espelta|quinoa|kamut|teff|mijo|amaranto|bulgur|malta|cereal|muesli|granola|gofio|millo',18),(r'dati|\bdates?\b|\bhigo|pasa|orejon|ciruela|deshidrat|desecad|deshid|liofil|seca\b|secos?\b|polvo',22),(r'maiz|blat de moro',14),(r'harina|farin|trigo|blat|pan\b|galleta|barquillo|bizcocho|masa|semola|pasta|fideo|cuscus|tortita|tostad|oblea',4.5),(r'arroz|arros',3.5),(r'proteina',8),
 (r'almidon.{0,14}resistente|mandioca|yuca',12),(r'almidon|mido|fecula|tapioca',2),(r'patata|boniato|batata',8),(r'tomate concentrado|concentrado de tomate|doble concentrado',6),(r'verdura|hortaliz|tomate|pimiento|cebolla|ajo\b|zanahor|calabac|berenjen|espinac|brocoli|coliflor|alcachof|esparrag|puerro|apio|remolach|col\b|repollo|kale|acelga|aguacate|aceituna|oliva\b(?<!aceite de oliva)|pepinill|alcaparr|palmito|maiz dulce|canonig|rucula|lechuga|endibia|endivia|escarola|berros?\b|achicoria roja|vegetal|\bcoles\b|alvocat|carxof|ortiga|borraja|nabo|chiriv',9),
 (r'frut|fruit|manzana|pera\b|fresa|frambuesa|mora\b|arandan|guindilla|naranja|limon|platano|piña|mango|melocoton|albaricoque|cereza|kiwi|uva|granada|maracuya|grosella|membrill|pulpa|pure',9),(r'mermelada|confitura|relleno|salsa|sofrito|mostaza|ketchup',4)]
D=[(re.compile(p),v) for p,v in D]; LIQ=re.compile(r'aceite|\boli\b|(?<!des)grasa|manteca|vinagre|\bvino|zumo|suc\b|aroma|lecitina|leche|llet|nata\b|queso|mantequilla|jarabe|sirope|azucar|sucre|caramelo|glucosa|maltitol|edulcorant')
def dens(x):
    x=nz(x)
    if LIQ.search(x) and not re.search(r'fibra|inulina|cacao|chocolate|galleta|salvado|coco rallad|^coco|\b(?:uvas )?pasas?\b|orejon|\bdatil|^(?:higos?|ciruelas?|tomates?) sec',x): return 0. if not re.search(r'maltodextrina|lecitina',x) else 1.
    M=[v for p,v in D if p.search(x)]
    if M and max(M)==26 and re.search(r'cocid|cuit|hidrat|remoj|en conserva',x) and not re.search(r'harina|farina|sec[oa]s?\b',x): return 9.      # legumbre ya cocida
    return max(M) if M else 0.
def techo(ing,sal=None):
    """gramos de fibra por 100 g que como mucho puede llevar"""
    def baja(L,cap):
        tot=0.; tope=cap; k=0; usado=0.
        for a,p,s in L:
            if not nz(a) and not s: continue
            k+=1; m=min(tope,cap/k)
            if p and p>0: m=min(cap,cap*(p+.6)/100 if cap<100 else p+.6); tope=min(tope,max(m,2.))
            x=nz(a)
            if re.search(r'\bsal\b',x): tope=min(tope,3. if sal is None else min(3.,sal+.3))
            if re.search(r'goma|carragen|pectina|agar\b|alginat|garrofin|\bguar\b|xantana|e-?4[016]\d|estabiliz|espesant|gelific|emulg|especia|aroma',x) and not(p and p>0): m=min(m,2.5)
            d=max(dens(a),0.)
            if s: tot+=max(baja(s,m),d*m/100)
            else: tot+=d*m/100
        return tot
    return baja(trocea(corta(ing)),100.)
POLI=re.compile(r'maltitol|sorbitol|isomalt|xilitol|eritritol|lactitol|manitol|poliol|edulcorante|e-?(?:42[01]|95[356]|96[5678])')
def descuadre(t):
    k=t.get('kcal') or (t.get('kj') or 0)/4.184
    return (k-9*(t.get('gra') or 0)-4*(t.get('hc') or 0)-4*(t.get('pro') or 0)-2*(t.get('fib') or 0),k) if k else (0,0)
def fibra_imposible(t,ing):
    """la fibra declarada no cabe en los ingredientes Y además las calorías dicen que no está: se usa como mucho la que cabe (si no, None)"""
    if (t.get('fib') or 0)<1.5 or not ing or len(ing)<8 or POLI.search(nz(ing)) or re.match(r'\W*(?:ingredientes\W+)?(?:cacao|cacau|salvado|fibra|psyllium|semillas de (?:chia|lino))',nz(ing)): return None
    e,k=descuadre(t)
    if not k or e>-max(6,.02*k): return None
    z=techo(ing,t.get('sal')); return round(z,1) if t['fib']>z*1.1+.5 else None
if __name__=='__main__':
    import pickle,sys; from calcula import calcula
    F,_=pickle.load(open('final.pkl','rb')); a,b=(list(map(int,sys.argv[1:3]))+[0,80])[:2] if len(sys.argv)>2 else (0,80); L=[]
    for r in F:
        if r['fin'][0]!='nota': continue
        f=r['fin'][1]; t=f['t']
        if f['modo'] in('agua','fresco','basico','corte') or (t.get('fib') or 0)<1.5 or not f['ing']: continue
        z=fibra_imposible(t,f['ing'])
        if z is None: continue
        u=dict(t); u['fib']=z; n=calcula(r['name'],r['cat'],r['size'],u,f['ing'],f['base'] or '100g',fuerza=f['tipo']).get('n')
        if n is not None and f['n']-n>=1: 
            k=t.get('kcal') or (t.get('kj') or 0)/4.184; c=9*(t.get('gra') or 0)+4*(t.get('hc') or 0)+4*(t.get('pro') or 0); L.append((str(r['cat']),f['n']-n,r,f,z,k-c-2*t['fib']))
    print(len(L)); L.sort(key=lambda z:(z[0],-z[1]))
    for c,d,r,f,z,e in L[a:b]: print(f"{c[:20]:20} {r['id']} {r['src'][:3]} {r['name'][:56]:56} {f['n']}→-{d} fib{f['t']['fib']} techo{z:.1f} descuadre{e:.0f} | {(f['ing'] or '-')[:150]}")
