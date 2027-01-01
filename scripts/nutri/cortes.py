# Carne fresca sin etiqueta: valor medio de ese mismo corte, solo si las fichas que sí traen tabla coinciden entre ellas
import pickle,re,collections,statistics,sys
from clave import sa
from frescos import trad
AN=[('ternera/vacuno',r'ternera|vacuno|anojo|vedella|buey|\bvaca\b|angus|wagyu|\bbou\b|xarda'),('cordero',r'cordero|xai|corder|lechal|cabrit|cabrito'),('cerdo ibérico',r'(?:cerdo|porc).*iberic|iberic.*(?:cerdo|porc|presa|pluma|secreto|solomillo|lomo|panceta|costilla)|presa iberic|pluma iberic|secreto iberic'),('cerdo',r'cerdo|porc\b|porcell|duroc|cochinillo'),('pavo',r'\bpavo|indiot'),('pollo',r'pollo|pollastre|pollito'),('conejo',r'conejo|conill')]
CO=[('solomillo',r'solomillo|filet mignon|solomillitos|\bfilet de (?:porc|vedella)'),('entrecot/chuletón',r'entrecot|entrecotte|chuleton|chuletero|\bt-?bone|tomahawk|txuleta|lomo alto|lomo bajo|entrecostilla|mitjana|mediana'),('chuletas',r'chuletas?|chuletitas|costelletes'),('costillas',r'costill|costella|churrasco|xurrasco|asado de tira'),('panceta',r'panceta|cansalada|beicon fresco|ventresca'),('secreto/pluma/presa',r'secreto|pluma|presa|lagarto|abanico'),('lomo/cinta',r'\blomo|cinta|\bllom'),('carrilleras',r'carriller|carrillada|galtes|galta'),('codillo/jarrete/osobuco',r'codillo|jarrete|osobuco|ossobuco|morcillo|garron|jarret|manitas|manos|pies'),('picada',r'picada|picad[oa]'),('estofado/guisar',r'estof|guisar|ragut|ragout|tacos|dados|trozos|caldereta|daus'),('bistec/filetes',r'bistec|filetes?|escalop|tapa|babilla|(?<!sin )cadera|contra(?!muslo)|redondo|aguja|espaldilla|milanesa|fricando'),('paletilla/pierna',r'paletilla|pierna|espatlla|espalda|cuixa|paleta'),('hígado',r'higado|fetge|higaditos'),('muslo',r'muslo|contramuslo|jamoncit|cuixe|cuarto|traser'),('alas',r'\balas?\b|alitas|alons'),('pechuga',r'pechuga|\bpit\b'),('entero',r'entero|entera|sencer')]
NO=re.compile(r'morun|paprika|buffalo|wings|\bbrasa\b(?! x2)|milanes|elaboracion propia|\blacon\b|cortado a cuchil|mezcla|mixt|hamburg|burger|burguer|albond|mandong|salchich|butifarr|botifarr|longaniz|chorizo|morcill|adobad|marinad|rebozad|empanad|rellen|farcit|salsa|cocid|asad[oa]\b(?! de tira)|rostit|curad|salad|ahumad|preparat|preparado|preparada|croquet|kebab|brochet|pincho|nugget|san jacobo|libritos|cachopo|caldo|callos|pate|ajillo|especias|finas hierbas|barbacoa|teriyaki|arreglo|lote|fuet|jamon curado|extratierno|pizza|canelon|lasa|sopa|avecrem|pastilla|flamenquin|roti|sajonia|carpaccio|steak tartar|vaqueta|bacon|mechad|braseada|al horno|confit|escabech|a la brasa|sangre|manteca|tocino|hueso|espinazo|careta|oreja|rabo|papada|pastrami|pulled|torrezn|estilo|sabor|fajita|romero|tomillo|oregano|provenzal|provencal|curry|mostaza|\bmiel\b|\bsoja\b|limon|llimona|pimienta|pimenton|\bpebre|(?:\bcon|\bamb) (?!(?:la |su |el )?(?:piel|pell|hueso|os\b|ossos|cabeza|cap\b|costilla|menudillo|menuts|alas|ales|indicacion|igp|denominacion|d\.?o|certificad|sello|garantia|un \d))')
def corte(n,store):
    n=trad(n) if store=='bonpreu' else sa(n.lower().replace('ñ','n'))
    if NO.search(n): return None
    a=next((k for k,p in AN if re.search(p,n)),None)
    if a in('pollo','pavo') and re.search(r'contra|muslo|cuix|traser|jamoncit',n) and not re.search(r'pechug|\bpit\b|ala\b|alas\b|alita',n): return (a,'muslo')      # «filete de contra», «muslo sin cadera»
    c=next((k for k,p in CO if re.search(p,n)),None)
    return (a,c) if a and c else None
if __name__=='__main__':
    T,conf=pickle.load(open('final.pkl','rb'))
    G=collections.defaultdict(list); S=collections.Counter(); ej={}
    for r in T:
        k=str(r['cat'] or '')
        if not k.startswith('carne.'): continue
        z=corte(r['name'],r['src'])
        if not z: continue
        if r['fin'][0]=='nota' and r['modoF'] in('propia',): G[z].append(r)
        elif r['fin'][0]=='sin datos': S[z]+=1; ej.setdefault(z,[]).append(r['name'][:45])
    print(sum(S.values()))
    for z,v in S.most_common():
        N=sorted(r['fin'][1]['n'] for r in G[z]); m=statistics.median(N) if N else None
        ok=sum(abs(x-m)<=8 for x in N)/len(N) if N else 0
        print(z,'sin datos',v,'| con etiqueta',len(N),'mediana',m,'rango',N[:3],N[-3:],f'{ok:.0%} a ≤8','|',ej[z][:3])
