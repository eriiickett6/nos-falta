# Lista de ingredientes: trocearla, saber cuánta fruta/verdura/legumbre se puede DEMOSTRAR, qué aditivos lleva y si es ultraprocesado (NOVA 4)
import re,unicodedata,functools
import numpy as np
from scipy.optimize import linprog
def nz(s):
    s=unicodedata.normalize('NFD',unicodedata.normalize('NFC',s or '').lower().replace('ñ','~n~').replace('ç','c')); s=''.join(c for c in s if unicodedata.category(c)!='Mn'); return s.replace('~n~','ñ')
CORTE=re.compile(r'(?:[.;:]|\s-|\s|\()\s*(?:puede[n]? contener|pot contenir|poden conter|pode conter|podria contener|trazas?\b|traces\b|contiene:?\s|cont[eé]\s*:|contiene (?:gluten|leche|soja|huevo|trigo)|elaborado en|fabricado en|envasado en|informaci[oó]n (?:nutri|sobre)|origen\s*:|pa[ií]s de origen|conserv(?:ar|aci)|alergenos?|al·lergens|valores? nutri|modo de|consumir|producto (?:sin|elaborado|proced)|\*+\s*(?:de|proced|ingred|cultiv)|\*\s*agric|de agricultura|procedent|\(?\*\)?\s*(?:de |proced)|sin gluten\.?$|para al[eé]rgenos|ver ingredientes|pesca(?!d)|pescad[oa]s? (?:en|con|mediante|por)\b|zona de|capturad|criad)',re.I)
FRASE=re.compile(r'(?i)^\W*(?:calidad|categor[ií]a|sabor\b|sin\b|sense\b|producto|envasad|100 ?%|apto|contenido|elaborad|origen|variedad|peso|conserv|puede|contiene|cont[eé]\b|preparad|para |no contiene|fuente de|alto en|rico en|unidades|ingredientes de|agitar|servir|mantener|una vez|valor|envase|materia grasa|grasa total|tamaño|calibre)')
def corta(t):
    t=unicodedata.normalize('NFC',t or ''); t=re.sub(r'\s+',' ',t)
    t=re.sub(r'(?i)^\s*\(ver (?:etiqueta|envase)[^)]*\)\s*(?:campaña ?\d+ ?:)?\s*','',t)
    t=re.sub(r'(?i)\.\s*(?:se trata de|no proviene|no procede|zumo 100 ?%|sin (?:az[uú]cares|aditivos|agua) (?:ni |a[ñn]adid)).*$','',t) if re.match(r'(?i)\W*(?:ingredientes?\W+)?(?:zumo|suc|jugo)\b',t) else t
    t=re.sub(r'(?i)^(?:\W*(?:lista de )?ingredien(?:tes?|ts?)\b\W*){2,}','',t); t=re.sub(r'(?i)^[^,;:]{3,140}?[.:]\s*(?:lista de )?ingredientes?\s*:\s*','',t); t=re.sub(r'(?i)^[^:;(%]{3,200}?[.:]\s*(?:lista de )?ingredientes?\s*:\s*(?=[^:]{20})','',t)      # «Preparado de carne con agua añadida. Ingredientes: pechuga de pavo…»
    if len(re.findall(r'%\s*\)?\s*\)?\s*:',t))>=1:
        P=re.split(r'(?<=[a-záéíóúñA-Z)\]%*])\s*\.\s*(?=[A-ZÁÉÍÓÚÑ])',t); Q=[]
        for f in P:
            m=re.match(r'^\W*((?:ingredientes?\W+)?[A-Za-zÁÉÍÓÚÑáéíóúñ][^.,:;()\[\]%]{2,45}?):?\s*\(?\s*(\d+(?:[.,]\d+)?)\s*%\s*\)?\s*:\s*(.{8,})$',f)
            Q.append(f'{m.group(1)} {m.group(2)}% ({m.group(3).strip(" .")})' if m and m.group(3).count(',')>=1 and m.group(3).count('(')==m.group(3).count(')') else f)
        if Q!=P: t='. '.join(Q)
    t=re.sub(r'(?i)(carbonatada|carb[oó]nico|c[ií]trico|naturales)(?=(?:zumo|az[uú]car|jarabe|aroma|edulcorante|acidulante|antioxidante)\w*)',r'\1, ',t)      # «AGUA CARBONATADAZUMO DE…»
    if len(re.findall(r'[a-zñáéíóú ]{3,40}:\s*\d+(?:[.,]\d+)?\s*%',t,re.I))>=2: t=re.sub(r'(?i)([a-zñáéíóú ]{3,40}):\s*(\d+(?:[.,]\d+)?)\s*%\s*,?',r'\1 (\2%), ',t)
    t=re.sub(r'(?i),?\s*en (?:proporci[oó]n(?:es)?|cantidad(?:es)?) variables?','',t)
    t=re.sub(r'(\(\s*\d+(?:[.,]\d+)?\s*%\s*\))\s+(?=[a-záéíóúñA-ZÁÉÍÓÚÑ][^,;(]{2,40}\(\s*\d+(?:[.,]\d+)?\s*%)',r'\1, ',t)      # «Sardinas (70%) tomate (23%)»: falta la coma
    t=re.sub(r'(?i)\(\s*(?:puede[n]? contener|pot contenir|poden contenir|pode conter)\b[^()]*\)(?=\s*[,;.]\s*[a-záéíóúñA-ZÁÉÍÓÚÑ])',' ',t)
    if len(re.findall(r'(?<=[a-záéíóúñA-Z)])\s?\*(?=[A-ZÁÉÍÓÚÑa-z])',t))>=3 and t.count(',')<=len(re.findall(r'(?<=[a-záéíóúñA-Z)])\s?\*(?=[A-ZÁÉÍÓÚÑa-z])',t))+2: t=re.sub(r'(?<=[a-záéíóúñA-Z)])\s?\*(?=[A-ZÁÉÍÓÚÑa-z])',', ',t)      # «Harina de avena*Azúcar de caña*Agua…»
    # frases que van detrás de la lista («Calidad: extra.», «Sabor 100% natural», «Sin gluten»)
    F=re.split(r'(?<=[a-záéíóúñA-Z)%])\.\s+(?=[A-ZÁÉÍÓÚÑ0-9])',t)
    if len(F)>1: t='. '.join(f for k,f in enumerate(F) if k==0 or not (FRASE.match(f) and not re.search(r'^\W*(?:contiene|cont[eé])',f,re.I) and f.count(',')<=1))
    # un paréntesis que se abre y no se cierra deja toda la lista dentro
    d=0; ab=[]
    for k,ch in enumerate(t):
        if ch=='(' : ab.append(k)
        elif ch==')' and ab: ab.pop()
    if ab and t.count(',',ab[0])>=2: t=t[:ab[0]]+' '+t[ab[0]+1:]
    t=re.sub(r'\s+',' ',t); t=re.sub(r'^\W*(lista de )?ingredient?e?s?\*{0,2}\s*[:.\-]?\s*','',t,flags=re.I); t=re.sub(r'^\W*INGREDIENT[SE]*\s*[:.\-]?\s*','',t)
    q=re.search(r'(?i)[\s.,;:*(]+(?:puede contener|pot contenir|contiene trazas|trazas de|may contain|\*+ ?(?:de|procedente) (?:de )?agricultura)',t[3:])
    if q: t=t[:q.start()+3]
    # «(contiene leche)» dentro de un ingrediente no corta la lista
    t=re.sub(r'(?i)\(\s*(?:contiene|cont[eé]|contains|contienen)\b\s*:?\s*([^()]*)\)',lambda m:' (sulfitos)' if 'sulfit' in m.group(1).lower() else ' ',t)
    for m in CORTE.finditer(t,12):
        a=t[:m.start()]; d=a.count('(')+a.count('[')-a.count(')')-a.count(']')
        if d<=0 or re.match(r'(?i)\W*(?:puede|pot |poden|pode|podria|trazas|traces|informaci|valor|conserv(?:ar|aci)|modo de|consumir)',m.group(0)): t=a; break
    # listas separadas por puntos («maíz. habas. garbanzos»)
    if len(re.findall(r'(?<=[a-záéíóúñ)%])\s?\. (?=[a-záéíóúñ(\d])',t))>=2 and t.count(',')<=2*len(re.findall(r'(?<=[a-záéíóúñ)%])\s?\. (?=[a-záéíóúñ(\d])',t)): t=re.sub(r'(?<=[a-záéíóúñA-Z)%])\s?\. (?=[a-záéíóúñA-ZÁÉÍÓÚÑ(\d])',', ',t)
    return t
NUEVA=re.compile(r'nuev[ao] (?:formula|receta)|nova (?:formula|recepta)')
def una(t):
    """hay fichas que traen la lista dos veces (la receta vieja y la nueva, o copiada): una sola, la nueva si lo dicen. Si no, la fruta se contaría dos veces"""
    x=nz(t)
    if len(x)!=len(t) or len(x)<60: return t
    d=0; tr=[]; a=0
    for k,c in enumerate(x):
        if c in '([': d+=1
        if c in ')]': d=max(0,d-1)
        if d==0 and (c in ',;' or c in '.:' and re.match(r'[.:]\W*[a-z]{2}',x[k:k+8]) and re.search(r'[a-z)%]\s*$',x[a:k])): tr.append((a,k)); a=k+1
    tr.append((a,len(x))); N=[]
    for a,b in tr:
        q=re.sub(r'\([^()]*\)|\[[^\[\]]*\]|[\d%*¹²]+',' ',x[a:b]); q=re.sub(r'[^a-zñ ]+',' ',q); q=' '.join(w for w in q.split() if len(w)>2 and w not in('ingredientes','ingredients','del','los','las','con')); N.append(q)
    I=[k for k,q in enumerate(N) if len(q)>=3]
    if len(I)<6: return t
    best=(0,0,None)
    for k in range(3,len(I)-2):
        A=[N[i] for i in I[:k]]; B=[N[i] for i in I[k:]]; m=min(len(A),len(B)); c=len(set(A)&set(B))
        if c>=3 and c>=.7*m: best=max(best,(c,-abs(len(A)-len(B)),I[k]),key=lambda z:z[:2])
    if best[2] is None: return t
    c=tr[best[2]][0]; a,b=t[:c].rstrip(' .:,;-'),t[c:].lstrip(' .:,;-'); pc=lambda z:len(re.findall(r'\d\s*%',z))
    return una(b if NUEVA.search(x[max(0,c-30):c+30]) or pc(b)>=pc(a)+2 and pc(a)<2 else a)
def parte_y(x):
    """corta por « y » solo fuera de los paréntesis"""
    d=0; out=[]; k0=0
    for m in re.finditer(r'[()]|\s+(?:y|e|i|Y|E|I)\s+',x):
        z=m.group(0)
        if z=='(' : d+=1
        elif z==')': d=max(0,d-1)
        elif d==0 and not re.match(r'[^()]*\)',x[m.end():]): out.append(x[k0:m.start()]); k0=m.end()
    return out+[x[k0:]]
def trocea(t):
    """lista de (nombre, % o None, [subingredientes])"""
    t=t.replace('[','(').replace(']',')').replace('{','(').replace('}',')'); out=[]; d=0; a=''
    t=re.sub(r'(?<=[a-záéíóúñA-ZÁÉÍÓÚÑ)%])\.\s+(?=[A-ZÁÉÍÓÚÑ])',', ',t); t=re.sub(r'\be-?\s?(\d{3})',r'E-\1',t,flags=re.I)
    t=re.sub(r'\)\s+(?:y|e|i|Y|E|I)\s+(?=[a-záéíóúñA-ZÁÉÍÓÚÑ])','), ',t)      # «cebolla (cebolla, aceite) y azúcar»
    t=re.sub(r'(\d)\s*,\s*(\d)',r'\1.\2',t); t=re.sub(r'\(\s*\*+\s*\)|\*+',' ',t)
    t=re.sub(r'(?i)(?:con (?:un )?|al )?\d+(?:\.\d+)?\s*%\s*(?:m[ií]n\w*\.? )?(?:de )?(?:materias? |mat\.? ?)?(?:grasas?\b(?! (?:de|vegetal))|greix\w*|m\.?\s?g\b\.?|humedad|alcohol|vol\b)',' ',t)      # «nata 35 % de grasa»: ese % no es la cantidad
    t=re.sub(r'\(\s*(?:m[ií]n\w*\.?|aprox\w*\.?|al menos)?\s*(\d+(?:\.\d+)?)\s*%\s*\)',r' \1% ',t)     # «zumo (45%) (manzana, uva)» → el % es del zumo
    for ch in t+',':
        if ch=='(' : d+=1
        if ch==')': d=max(0,d-1)
        if ch in ',;' and d==0: out.append(a); a=''
        else: a+=ch
    if a.strip(): out.append(a)
    R=[]
    for k,x in enumerate(out):
        x=x.strip(' .')
        if not x: continue
        if k==len(out)-1 or True:   # «sal y ajo» al final de la lista
            p=parte_y(x)
            if len(p)>1 and all(len(q.split())<=6 for q in p) and not any(re.fullmatch(r'\W*(?:verdes?|roj[oa]s?|negr[oa]s?|blanc[oa]s?|amarill[oa]s?|morad[oa]s?|naturales|natural|frescos?|cocid[oa]s?|asad[oa]s?|vermells?|verds?)\s*(?:\d+(?:\.\d+)?\s*%)?\W*',nz(q)) for q in p[1:]) and not re.search(r'a partir de|procedent|de concentrad|mono|di|aroma|sales|aceites? (?:vegetales|de)|acidos?|citrato|fosfato|carbonato|grasas?\b',nz(x)): xs=p
            else: xs=[x]
        for y in xs:
            sub=[]; m=re.search(r'\((.*)\)',y); fuera=re.sub(r'\(.*\)',' ',y) if m else y
            pc=re.search(r'(\d+(?:\.\d+)?)\s*%',fuera)
            gg=re.search(r'(\d{2,4}(?:\.\d+)?)\s*g(?:r|ramos)?\b[^,;]{0,40}?\b(?:por|para|cada|/)\s*(?:elaborar|obtener|hacer|producir|preparar)?\s*(?:cada\s*)?100\s*g',y)
            if gg and not pc and float(gg.group(1))>=100: R.append((re.sub(r'\(.*\)','',fuera).strip() or y,-float(gg.group(1)),[])); continue
            if m:
                den=m.group(1)
                if not pc:
                    q=re.fullmatch(r'\s*(?:min\w*\.?|aprox\w*\.?|al menos|un)?\s*(\d+(?:\.\d+)?)\s*%[^,]*',den)
                    if q and re.search(r'concentra',nz(den)) and not re.search(r'concentra',nz(fuera)): q=None; den=''
                    if q: pc=q; den=''
                if re.search(r',| y | e ',den) or not re.search(r'\d\s*%',den): sub=trocea(den) if len(den)>2 else []
            n=re.sub(r'\d+(?:\.\d+)?\s*%|\bminimo\b|\baprox\w*','',fuera); n=re.sub(r'\s+',' ',n).strip(' .:-')
            if not n and not sub: continue
            R.append((n,float(pc.group(1)) if pc else None,sub))
    return R
FR=(r"manzanas?|manzanitas?|pom(?:a|es)|peras?|peres|melocoton(?:es)?|pressecs?|albaricoques?|albercocs?|ciruelas?|pruna|prunes|cerezas?|cirer(?:a|es)|guindas?|fresas?|fresitas|freson(?:es)?|maduix(?:a|es|ots?)|frambuesas?|gerds?|zarzamoras?|moras?|mores|arandanos?|nabius?|mirtilos?|grosellas?|groselles|uvas?|raims?|limon(?:es)?|llimon(?:a|es)|limas?|naranjas?|naranjitas?|taron(?:ja|ges)|mandarin(?:a|as|es)|clementin(?:a|as|es)|pomelos?|toronjas?|aranj(?:a|es)|platanos?|platans?|bananas?|banana|kiwis?|piñas?|piny(?:a|es)|ananas|melon(?:es)?|melons?|melo|sandias?|sindri(?:a|es)|higos?|fig(?:a|ues)|brevas?|mangos?|maracuyas?|frutas? de la pasion|fruita de la passio|guayabas?|guava|papayas?|granadas?|magran(?:a|es)|caquis?|kakis?|persimons?|datil(?:es)?|datils|membrillos?|codonys?|nectarin(?:a|as|es)|paraguayos?|paraguay(?:as?|ans)|chirimoyas?|guanabanas?|cocos?|lichis?|litchis?|lychees?|gojis?|acai|acerol(?:a|as|es)|sauco|frutas?|frutitas|frutos rojos|frutos? del bosque|frutos? silvestres?|fruits? vermells|fruit(?:a|es)|pasas?|pans(?:a|es)|sultanas?|orejones|orejon|ruibarbo|yuzu|calamondin|calamansi|bergamotas?|nisperos?|nespr(?:a|es)|kumquats?|physalis|uchuvas?|carambolas?|pitahayas?|pitayas?|tamarindos?|rambutan(?:es)?|durian|jackfruit|yaca|higos? chumbos?|escaramujos?|espino amarillo|aronias?|endrinas?|baobab|macedonias?|cranberr(?:y|ies)|blueberr(?:y|ies)|strawberr(?:y|ies)|raspberr(?:y|ies)|apples?|mel[ae]\b|limone|arancia|camu ?camu|noni|mirabeles?|picotas?|grapefruit")
VE=(r"tomates?|tomatitos?|tomaquets?|pomodor[oi]|jitomates?|pimientos?|pebrots?|pimientitos|cebollas?|cebolletas?|cebollitas?|cebollinos?|cebollin(?:es)?|ceb(?:a|es)|cipolla|chalotas?|chalotes?|escalonias?|escalun?y(?:a|es)|ajos?|ajetes?|alls?|aglio|puerros?|porros?|zanahorias?|zanahoritas?|pastanag(?:a|ues)|carot[ae]|calabacin(?:es)?|calabacitas?|carbasso(?:ns)?|carabasso(?:ns)?|zucchin[ei]|carbass(?:a|es)|carabass(?:a|es)|calabazas?|cabello de angel natural|zapallos?|berenjenas?|albergini(?:a|es)|pepinos?|pepinillos?|cogombr(?:e|es|ets?)|lechugas?|enciams?|cogollos?|iceberg|batavias?|lollo(?: ross[oa]| bionda?)?|(?:hojas?|fulla|fulles) de (?:roble|parra|mostaza|espinaca|remolacha)|multihoja|espinacas?|espinacs?|acelgas?|bled(?:a|es)|col(?:es)?|cols|repollos?|lombardas?|llombard(?:a|es)|coliflor(?:es)?|colifl?ors?|brocolis?|brocoli|broquils?|brecol|romanescu|romanesco|bimi|kale|berzas?|rucula|ruca|rucola|canonigos?|canonges?|escarolas?|escarol(?:a|es)|endi[vb]i(?:a|as|es)|achicorias?|xicoi?r(?:a|es)|radicchio|radichio|raddichio|raddicchio|mizuna|mibuna|tatsoi|red chard|berros?|creixens?|apios?|api|apionabos?|apio ?nabos?|hinojos?|fonolls?|esparragos?|esparrecs?|alcachofas?|alcachofitas?|carxof(?:a|es)|palmitos?|bambu|remolachas?|remolatx(?:a|es)|nabos?|nabizas?|naps?|colinabos?|chirivias?|xirivi(?:a|es)|rabanos?|rabanitos?|ravenets?|raves?|daikon|salsifi(?:es|s)?|setas?|champis?|champiñon(?:es)?|champignons?|xampinyo(?:ns)?|bolets?|boletus|ceps?|shii?takes?|shimeji|enoki|eryngii|pleurotus|niscalos?|rovello(?:ns)?|rebozuelos?|cantarel(?:a|as|us)|cantharellus|trompetas? (?:de la muerte|amarillas?)|senderuelas?|moixernons?|girgol(?:a|as|es)|portobellos?|hongos?|colmenillas?|trufas?|tofon(?:a|es)|algas?|algues|wakame|kombu|nori|dulse|espaguetis? de mar|lechuga de mar|musgo de irlanda|aguacates?|paltas?|alvocats?|aceitunas?|olivas?|olives|verduras?|verduritas|hortalizas?|verdur(?:a|es)|hortaliss(?:a|es)|vegetales|vegetals|maiz dulce|maicitos?|mazorc(?:a|as|quitas?)|granos? de maiz (?:dulce|cocidos?|tiernos?)|maiz (?:tierno|cocido|en grano)|blat de moro dolc|panotx(?:a|es)|brotes?|brots?|germinad[oa]s?|germinats?|perejil|julivert|albahacas?|alfabrega|basilico|cilantro|coriandre|menta|hierbabuena|eneldo|estragon|cebollino|hierbas aromaticas|finas hierbas|herbes aromatiques|jalapeños?|chiles|chile (?:verde|rojo|ancho|pasilla|serrano|seco|picante|poblano|jalapeño|habanero|chipotle|en)|chipotles?|habaneros?|guindillas?|piparras?|piparrak|bitxos?|ñoras?|nyor(?:a|es)|choriceros?|piquillos?|quimbombos?|okras?|chucrut|choucroute|kimchi|borrajas?|cardos?|grelos?|pa[ck]k? ?choi|bok ?choy|tirabeques?|flor(?:es)? de calabacin|verdolagas?|acederas?|ortigas?|chayotes?|menestras?|pistos?|crudites")
LE=(r"garbanzos?|garbanzas?|cigro(?:ns)?|ceci|lentejas?|lentejones|lentejon|lentejitas?|lenti(?:cchie|lhas)|llenti(?:a|es)|alubias?|judias?|judion(?:es)?|judias verdes|mongete?s?|monget(?:a|es)|fesols?|fabes|fabas?|habas?|habitas?|fav(?:a|es|etes)|guisantes?|guisantitos?|pesols?|bisaltos?|soja en grano|(?:habas?|granos?|semillas?|judias?|brotes?|germinados?|vainas?) de soja|soja (?:amarilla|verde|blanca|negra|roja)|edamame|altramu(?:z|ces)|tramussos?|frijol(?:es)?|frejoles|azukis?|adzukis?|mungo|garrofo(?:n|ns)?|bajoc(?:a|as|ons)|bajoquetas?|ferrad(?:a|as|ura)|algarrobas?|garrof(?:a|es)|legumbres?|llegums?|cacahuete en verde")
FVLR=re.compile(r'(?<![a-zñ])(?:'+FR+'|'+VE+'|'+LE+r')(?![a-zñ])')
FNO=re.compile(r'polvo|en pols|pols de|liofiliz|confitad|escarchad|glasead|aromas?\b|\baromatiz|extracto|extracte|esencia|colorante|\bfibras?\b|proteinas?|harinas?|farin(?:a|es)|almidon|\bmido\b|fecula|chips|xips|crujiente|cruixent|crocant|snack|mermelad|melmelad|confitura|jalea|gelatina|sabor\b|sabores|gust de|zumo.{0,30}concentrad(?!.{0,30}(?:exprimid))|zumos? concentrad|suc.{0,20}concentrat|concentrad.{0,4} de (?:zumo|suc)|concentrados? de frutas?|pectina|gelificante|espesante|goma|semillas?(?! de soja)|llavors?|pepitas?|pipas|pipes|granillo|licor|kombucha|e-?\d{3}|almibar|texturizad|hidroliz|fermentad[oa] de|\bte\b|\binfusion|edulcor|vitamina|zumo en polvo|patatas?|patates|boniatos?|batatas?|moniatos?|moniat|mandioca|tapioca|\byuca|ñame|castañas?')   # con esto no cuenta nunca
FNO1=re.compile(r'aceites?|\bolis?\b|grasas?|greix|mantecas?|mantequillas?|mantega|margarinas?|azucar(?:es)?|sucre|jarabes?|siropes?|xarops?|melazas?|\bmiel\b|\bmel\b|vinagres?|\bvinos?\b|\bvi\b|sidra|cervezas?|\bsal\b|carnes?\b|\bcarn\b|pollos?|pollastre|pavos?|gall dindi|cerdo|porc\b|ternera|vedella|vacuno|\bbuey|cordero|conejo|\bpato\b|jamon|pernil|chorizo|bacon|beicon|panceta|salchich|botifarr|butifarr|morcill|longaniz|\blomo|magro|higado|\bpates?\b|atun|tonyina|bonito|sardin|anchoa|anxov|boqueron|merluza|\blluc|bacalao|bacalla|salmon|truchas?|mejillon|musclos|almejas?|berberecho|calamar|chipiron|pulpo|\bpota\b|sepia|gambas?|langostin|gambon|mariscos?|moluscos?|crustace|pescados?|\bpeix|surimi|caballa|melva|huevos?|\bous?\b|\bclaras?\b|\byemas?\b(?! de esparr)|leches?|\bllet\b|\bnata\b|cremas?(?! de (?:verdura|calabac|calabaza|champi|esparrag|zanahoria|puerro))|quesos?|formatge|mozzarella|yogur|iogurt|\bsuero|salsas?|caldos?|\bbrou\b|pastas?(?! de (?:tomate|pimiento|aceituna|datil|membrillo|higo|oliva|ajo|judia|alubia|garbanzo))|especias?|especies|pimenton|pebre vermell|bebidas?|begud|copos|cereal|\bpan\b|\bpa\b|galletas?|bizcocho|chocolate|cacao|cacau|mostaza|salvado|maltodextr|trigo|\bblat\b(?! de moro dolc)|arroz|arros|avena|quinoa|cuscus|tortilla|empanad|almendra|avellana|nuez|nueces|anacardo|pistacho|tofu|seitan|heura|hummus|mayonesa|maionesa|sofrito(?! de)|migas|masa\b|relleno|cobertura|baño|helado|sorbete|cafe\b|levadura|caramelo')      # con esto delante de la verdura, el ingrediente es otra cosa
SECO=re.compile(r'desecad|deshidratad|seca|secos?\b|seques|\bpasas?\b|pans(?:a|es)\b|orejon|datil|concentrad|concentrat|sec[ao]s?\b|en copos|liofil|sultanas')
SIMPLE=re.compile(r'aceite|\boli\b|grasa|manteca|mantequilla|mantega|margarina|azucar|\bsucre|jarabe|sirope|xarop|melaza|\bmiel\b|\bmel\b|vinagre|\bvinos?\b|\bvi\b|sidra|cerveza|^sal\b|\bleche\b|\bllet\b|\bnata\b|queso|formatge|mozzarella|suero|especia|pimenton|copos|cereal|chocolate|cacao|cacau|mostaza|salvado|maltodextr|levadura|caramelo|huevo|lecitina|polvo')
GENE=re.compile(r'verdura|hortaliz|hortaliss|vegetal|legumbre|llegum|frut|fruit|mezcla|barreja|mix\b|ensalada|amanida|relleno|sofrito|preparado|menestra|pisto|salsa|crema|pure|guarnicion|salteado|base de|escalivada|hummus|guacamole')
COCOL=re.compile(r'(?:leche|llet|crema|extracto|extracte|bebida|base|nata) (?:\w+ )?(?:de )?coco\b')
def _uno(x):
    """¿el texto de UN ingrediente es fruta, verdura o legumbre? (sin mirar lo que lleve entre paréntesis)"""
    x=re.sub(r'\b(?:de|del|en|origen) (?:chile|peru|españa|marruecos|granada|lima|la rioja)\b|\bchilen[oa]s?\b|mytilus \w+',' ',x); x=re.sub(r'\bcon (?:aroma|un toque|sabor|vitamina).*$','',x).strip()
    x=re.sub(r'(?:sin|sense) (?:piel|semillas?|pepitas?|hueso|llavors?|pell)|en (?:trozos|rodajas|tiras|dados|cubos|mitades)','',x)
    if re.fullmatch(r'(?:zumos?|sucs?|jugos?)(?: natural| exprimid[oa]| directo| \d+ ?%)?',x) or re.fullmatch(r'(?:pulpa|pure|mosto)(?: natural)?(?: y .*)?',x) or re.match(r'mosto (?:de uva|natural|blanco|tinto)',x): return True
    if ':' in x:      # «FRESA: leche…», «Relleno: puré de calabaza»
        a,b=x.split(':',1)
        if re.search(r'sabor|aroma|esencia|extract',a): return False
        if b.strip() and not MENOR.search(a): x=b.strip()
    if re.search(r'maiz.{0,14}(?:frit|tostad|inflad|extrus)|\bkikos|\bquicos|\bcantonesa\b',x): return False
    if re.fullmatch(r'\W*soja(?: (?:ecologica|entera|biologica))?\W*',x): return True
    m=FVLR.search(x)
    if not m: return False
    if re.search(r'(?:zumos?|sucs?|jugos?)\b',x) and re.search(r'a partir de|procedent|de concentrad|reconstitui|exprimid|exprimit|puré|pure',x) and not re.search(r'polvo|aroma',x): return True
    if re.search(r'^(?:tomate|pure|pulpa|pasta de tomate|concentrado de tomate|doble concentrado|triple concentrado|tomaquet)',x) and re.search(r'tomate|tomaquet',x) and not re.search(r'polvo|pols|aroma',x): return True
    if FNO.search(x): return False
    o=FNO1.search(x)
    return not(o and o.start()<m.start())
def parte(n,sub,t=None,P=None):
    """qué parte de este ingrediente es fruta, verdura o legumbre (0 a 1), mirando también lo que lleva entre paréntesis"""
    x=nz(n); u=_uno(x)
    if re.search(r'escarchad|glasead|liofiliz|\bpolvo\b|en pols|\bharinas?\b|\bfarin|extracto|\baromas?\b|colorante|proteina|\bfibras?\b|almidon|fecula|\bchips|\bsnack|jalea|mermelada|confitura|melmelada',x) and not COCOL.search(x) and not u: return 0.
    if re.search(r'confitad',x) and not re.match(r'(?:\w+ )?(?:tomat|cebolla|ceba|ajo|alcachof|carxof|pimient|pebrot|berenjen|puerro|seta|zanahor)',x): return 0.
    if t and (t.get('az') or 0)>25 and re.search(r'(?:zumo|suc|jugo).{0,30}concentrad|concentrad.{0,6}(?:de )?(?:zumo|suc|jugo|frut)',x): return 0.      # zumo concentrado que endulza una mermelada: no cuenta
    if COCOL.search(x) and not re.search(r'polvo|aroma|aceite',x):      # leche o crema de coco: cuenta el coco, no el agua
        if sub:
            pc=[(q[1] if q[1] else None) for q in sub]; w=sum(q[1] or 0 for q in sub if re.search(r'coco',nz(q[0])) and q[1])
            if w: return min(1.,w/100 if w>1 else w)
        return .6
    TOPE={}
    if not sub: return 1. if u else 0.
    if not u and not GENE.search(x) and (FNO.search(x) or MENOR.search(x) or SIMPLE.search(x)): return 0.      # «lecitina (soja)», «aceites (girasol, oliva)», «aroma (limón)»
    if not u and re.search(r'\bsemillas?\b(?! de soja)|frutos? secos?|\bpipas\b|\bcereales\b',x): return 0.
    if not u and re.search(r'^(?:especias?|especies|aromas?|fibras?|proteinas?|harinas?|farin(?:a|es)|almidon|aceites?|grasas?|concentrados?|extractos?|colorantes?|vinagre|azucar)\b',x): return 0.
    H=[]; otra=False      # otra: dentro de «mezcla de hortalizas (…)» hay algo que no es fruta ni verdura (patata, boniato, arroz…)
    for k,(a,p,s) in enumerate(sub):
        y=nz(a)
        if not y and not s: continue
        if (u and not GENE.search(x) or 'tempe' in x) and re.fullmatch(r'(?:agua|aigua)(?: .{0,14})?',y): continue      # el agua de cocción de una legumbre ya es legumbre cocida
        f=parte(a,s,t,P)
        com=not MENOR.search(y) and bool(COMIDA.search(y))
        if f==0 and com and GENE.search(x): otra=True
        if f==0 and not s and (MENOR.search(y) or not COMIDA.search(y)): 
            if not MENOR.search(y): continue        # «origen España», «variedad X»: no es un ingrediente
            H.append((p or .5,f)); continue
        if f==0 and t and not(p and p>0):      # el aceite, el azúcar o la harina de dentro no pueden pasar de lo que dice la tabla
            z=next(((q,c) for q,c in NUTR if re.search(q,y)),None)
            if z:
                M=[(t[k]+.6)/v*(100/(P if P and P>=10 else 70)) for k,v in z[1].items() if t.get(k) is not None]
                if M: TOPE[len(H)]=min(M)
        H.append((p if p and p>0 else None,f))
    if not H: return 1. if u else 0.
    if u and not otra and all(f==0 and (w or 0)<=1 for w,f in H): return 1.      # «puré de manzana (con antioxidante…)»
    if u and not GENE.search(x) and not any(f>0 for _,f in H): return 1.      # «Tomate (acidulante…)», «judías (sal)»
    if not u and not GENE.search(x) and not any(f>0 for _,f in H): return 0.
    if not u and not GENE.search(x) and FNO1.search(x) is None and FNO.search(x): return 0.
    if u and not GENE.search(x) and all(f>0 or (w or 0)<=1 for w,f in H): return 1.
    dado=sum(w for w,_ in H if w); libres=[k for k,(w,_) in enumerate(H) if not w]
    if libres:
        lo=[max([H[z][0] for z in range(k+1,len(H)) if H[z][0]],default=0.) for k in range(len(H))]; hi=[min([H[z][0] for z in range(k) if H[z][0]],default=100.) for k in range(len(H))]; hi=[min(h,TOPE.get(k,100.)) for k,h in enumerate(hi)]; lo=[min(l,h) for l,h in zip(lo,hi)]
        W={k:min(lo[k],hi[k]) for k in libres}; resto=max(0.,100-dado-sum(W.values()))
        for q in range(40):                         # lo que falta hasta 100 se reparte de más a menos, sin pasar del que va delante
            cap=[k for k in libres if W[k]<min(hi[k],100.)-1e-6]
            if not cap or resto<.05: break
            z=[.62**q2 for q2 in range(len(cap))]; tz=sum(z); usado=0.
            for k,zz in zip(cap,z): a=min(resto*zz/tz,hi[k]-W[k]); W[k]+=a; usado+=a
            resto-=usado
        H=[(W[k] if k in W else w,f) for k,(w,f) in enumerate(H)]
    tot=sum(w or 0 for w,_ in H); num=sum((w or 0)*f for w,f in H)
    return round(num/tot,3) if tot else (1. if u else 0.)
def es_fvl(n,sub): return parte(n,sub)>=.5
# contenido mínimo de nutrientes por 1 g de cada tipo de ingrediente (para acotar cuánto puede haber como mucho)
NUTR=[(r'aceite|\boli\b|grasa vegetal|grasas vegetales|manteca de (?:cerdo|cacao|palma)|sebo',dict(gra=.98)),(r'mantequilla|mantega|margarina',dict(gra=.58)),(r'\bnata\b|crema de leche|\bcrema\b',dict(gra=.15)),(r'^azucar|^sucre|azucar (?:de caña|moreno|blanco|blanquilla)|fructosa|dextrosa|glucosa$|sacarosa|panela',dict(az=.9)),(r'miel|\bmel\b',dict(az=.7)),
 (r'jarabe|sirope|xarop|caramelo|maltodextrina|almibar',dict(hc=.55)),(r'^sal\b|sal marina|sal yodada|sal de',dict(sal=.93)),(r'almidon|fecula|mido|maicena|harina|farina|semola|pan rallado|galleta',dict(hc=.6)),(r'pasta(?! de (?:tomate|pimiento|datil))|arroz|arros|cuscus|quinoa|bulgur|trigo|avena|maiz(?! dulce)|cebada|fideos|macarrones|pan\b',dict(hc=.18)),
 (r'patata',dict(hc=.12)),(r'queso|formatge|mozzarella|parmesano|emmental',dict(pro=.08)),(r'huevo|\bous?\b|clara|yema',dict(pro=.08)),(r'leche en polvo|llet en pols|suero.{0,12}polvo|proteina',dict(pro=.1)),(r'carne|pollo|pavo|cerdo|ternera|vacuno|jamon|bacon|panceta|chorizo|atun|bonito|salmon|merluza|bacalao|gamba|langostino|pescado|marisco|surimi|anchoa|pernil|tonyina',dict(pro=.1)),
 (r'almendra|nuez|nueces|avellana|cacahuete|anacardo|pistacho|(?<!cham)piñon|semillas|sesamo|tahini|pipas|coco rallado|cacao',dict(gra=.1)),(r'\bleche\b|\bllet\b|yogur|iogurt',dict(pro=.025))]
MENOR=re.compile(r'secuestrante|guanilat|inosinat|glutamat|\bdisodic|monosodic|plantas aromaticas|e-?\d{3}|acidulante|corrector|regulador|antioxidante|conservador|conservant|colorante|colorant|emulgente|emulsion|estabilizante|estabilitzant|espesante|espessidor|gelificante|aroma|potenciador|edulcorante|edulcorant|gasificante|antiaglomerante|endurecedor|vitamina|cloruro|acido|acid |fermento|cuajo|goma|pectina|citrato|sorbato|benzoato|sulfito|lecitina|extracto|especias?|especies|pimienta|oregano|comino|pimenton|laurel|canela|nuez moscada|curcuma|jengibre|perejil|albahaca|hierbas|mostaza|levadura|enzima|minerales|\bhierro\b|niacina|riboflavina|tiamina|biotina|\bfolic|pantoten|\bfolat|carbonatos?\b(?<!agua carbonato)|\bcarbonats? d|fosfatos?\b|fosfat[os] d|gluconat|\bsal(?:es)? (?:de (?:calcio|magnesio|potasio|hierro|fundido|sodio)|mineral|potasic|calcic|magnesic)|\byodo\b|yoduro|\bzinc\b|\bselen[iu]|\bsulfatos?\b|\blactatos?\b|malatos?\b|hidroxido|^calcio|^magnesio|ascorbat|ascorbic')
@functools.lru_cache(100000)
def fvl_rango(txt,tkey,escurrido=False):
    """(mínimo, máximo) de % de fruta+verdura+legumbre que permite la lista (en orden de mayor a menor) y la tabla nutricional"""
    m=re.search(r'(?:elaborad[oa]s? con|preparad[oa]s? con|contenido (?:total )?(?:en|de) (?:fruta|tomate|verdura)s?|fruta utilizada|elaborat amb|preparat amb)\D{0,30}(\d{2})(?:[.,]\d+)? ?(?:g|%)\b[^.]{0,45}(?:100 ?g|\.|$)',nz(txt))   # «elaborado con 45 g de fruta por 100 g»
    if m and re.search(r'pectina|gelificante|mermelada|confitura|azucar',nz(txt)) and 20<=int(m.group(1))<=95 and FVLR.search(nz(txt)): return (float(m.group(1)),float(m.group(1)))
    L=trocea(una(corta(txt)))
    if escurrido:
        L1=[q for q in L if not re.search(r'^(?:agua|aigua|vinagre|vinagre de \w+|salmuera|jugo|zumo|suc|liquido de gobierno|agua potable|caldo (?:residual|de coccion)|almibar)\b',nz(q[0]))]
        if L1 and len(L1)<len(L) and escurrido=='entera' and sum(p or 0 for _,p,_ in L1)<=92 and any((p or 0)>=20 and es_fvl(a,z) for a,p,z in L1): L1=[(a,None if p is None or es_fvl(a,z) else min(100.,p*1.5),z) for a,p,z in L1]      # el % declarado cuenta el líquido, que no se come: sin él ya no vale
        L=L1 or L
    if not L: return None
    if len(L)>=3 and any(re.search(r'lechuga|escarola|canonigo|zanahoria|enciam|\batun',nz(q[0])) for q in L): L=[('maiz dulce',p,z) if re.fullmatch(r'maiz|blat de moro',nz(a).strip()) else (a,p,z) for a,p,z in L]      # en una ensalada, «maíz» es maíz dulce
    t=dict(tkey); n=len(L); S=[parte(a,s,t,p) for a,p,s in L]; F=[x>0 for x in S]
    if not any(F): return (0.,0.)
    if all(x>=.97 for x in S): return (100.,100.)
    # si hay % declarados con anidamientos raros (suman más de 100) no se usan
    P=[p for _,p,_ in L]
    # el ingrediente n.º k no puede pasar de 100/k (van de más a menos): si pasa, ese % es «de la cebolla» o «100 % natural», no del producto
    P=[None if p is not None and i>=2 and p>100/(i+1)+12 else p for i,p in enumerate(P)]
    if any(p is not None and p<0 for p in P):     # más de 100 g de ingrediente por cada 100 g de producto (se ha concentrado al cocer)
        g=sum(-p for (a,p,s),f in zip(L,F) if p is not None and p<0 and f); o=sum(-p if p<0 else p for (a,p,s),f in zip(L,F) if p is not None and not f)+3*sum(p is None and not f for (_,p,_),f in zip(L,F))
        # lo demás pesa, como poco, lo que la tabla no puede sacar de la verdura (azúcar, aceite, sal, almidón…) y el vinagre
        seco=sum(t.get(k) or 0 for k in('gra','hc','pro','sal')); vin=sum(7 for (a,p,_),f in zip(L,F) if not f and p is None and re.search(r'vinagre|\bvino\b|\bagua\b',nz(a)))
        sol=.055 if any(re.search(r'tomate|tomaquet',nz(a)) for (a,p,_),f in zip(L,F) if f and p is not None and p<0) else .09
        o=max(o,seco-sol*g+vin)
        if g>0: v=round(100*g/(g+max(o,3)),1); return (v,v)
        P=[None if p is not None and p<0 else p for p in P]
    
    if sum(p for p in P if p)>101: P=[None]*n
    W=[2. if (f and SECO.search(nz(a)) and not re.search(r'zumo|suc\b|sucs\b|jugo|pure|a partir de|partir de',nz(a))) else 1. for (a,_,_),f in zip(L,F)]
    A=[];b=[];lo=[0.]*n;hi=[100.]*n
    for i,(a,_,s) in enumerate(L):
        x=nz(a)
        if P[i] is not None: lo[i]=max(0,P[i]-.6); hi[i]=min(100,P[i]+.6)
        elif MENOR.search(x) and not F[i]: hi[i]=3.
        if not F[i] and P[i] is None:
            for p,c in NUTR:
                if re.search(p,x):
                    for k,v in c.items():
                        q=t.get(k)
                        if q is not None: hi[i]=min(hi[i],(q+.6)/v)
                    break
        if not F[i] and re.fullmatch(r'(?:agua|aigua|agua potable|agua mineral.*)',x):
            seco=sum(t.get(k) or 0 for k in('gra','hc','pro','sal')); hi[i]=min(hi[i],max(0,100-seco))
    for i in range(n-1):     # orden de mayor a menor (los que van al 2 % o menos pueden ir en cualquier orden)
        r=[0.]*n; r[i]=-1; r[i+1]=1; A.append(r); b.append(2.)
    tot=[1.]*n; cF=S
    def res(s):
        R=linprog([s*c for c in cF],A_ub=A or None,b_ub=b or None,A_eq=[tot],b_eq=[100.],bounds=list(zip(lo,hi)),method='highs')
        if R.status!=0: return None
        x=R.x; num=sum(w*v*f for w,v,f in zip(W,x,S)); return 100*num/(num+sum(v*(1-f) for v,f in zip(x,S)))
    m,M=res(1),res(-1)
    if m is None:   # las cotas no cuadran (tabla del escurrido, etc.): sin las de nutrientes
        for i,(a,_,s) in enumerate(L):
            if P[i] is None: hi[i]=3. if MENOR.search(nz(a)) and not F[i] else 100.
        m,M=res(1),res(-1)
    if m is None:   # ni así: sin exigir el orden de la lista
        A.clear(); b.clear(); m,M=res(1),res(-1)
    if m is None:   # con lo que diga la lista de porcentajes
        v=sum((P[i] or 0)*S[i] for i in range(n)); return (min(100.,v),min(100.,v)) if v>0 else None
    return None if m is None or M is None else (round(min(m,M),1),round(max(m,M),1))
# ---- aditivos ----
ADN=[('E950',r'acesulfam'),('E951',r'aspartam'),('E952',r'ciclamat'),('E954',r'sacarin'),('E955',r'sucralos'),('E957',r'taumatin'),('E959',r'neohesperid'),('E960',r'esteviol|stevia|estevia'),('E961',r'neotam'),('E969',r'advantam'),('E420',r'sorbitol'),('E421',r'manitol'),('E953',r'isomalt(?!ulos)'),('E965',r'maltitol'),('E966',r'lactitol'),('E967',r'xilitol'),('E968',r'eritritol')]
NOCAL={'E950','E951','E952','E954','E955','E957','E959','E960','E961','E962','E969'}     # los que cuentan en bebidas (los polioles no)
def edulcorantes(txt):
    x=nz(txt); S={e for e,p in ADN if re.search(p,x)}|{'E'+m for m in re.findall(r'\be[ -]?(9[56]\d|42[01])[a-z]?\b',x)}
    return S
AD=[('E100',r'curcumin'),('E101',r'colorantes?[^.;]{0,50}riboflavin'),('E102',r'tartrazin'),('E104',r'amarillo (?:de )?quinolein'),('E110',r'amarillo (?:anaranjado|ocaso)'),('E120',r'(?<!rojo )cochinilla|carmin(?!o)|acido carminico'),('E122',r'azorrubin'),('E124',r'rojo cochinilla|ponceau'),('E127',r'eritrosin'),('E129',r'rojo allura'),('E131',r'azul patente'),('E132',r'indigotin'),('E133',r'azul brillante'),('E140',r'clorofil\w*(?! ?cupri)'),('E141',r'clorofil\w* cupri|clorofilinas? cupri|complejos? cupric'),('E150',r'caramelo (?:natural|amonic|sulfit|de sulfito|colorante)|colorantes?[^,]{0,14}caramelo|caramelo e-?150'),('E151',r'negro brillante'),('E153',r'carbon vegetal'),('E160a',r'(?<!vitamina a \()(?<!provitamina a \()caroten'),('E160b',r'annato|bixina|achiote'),('E160c',r'capsantin|oleorresina de pimenton|(?:colorantes?|antioxidantes?)[^,]{0,10}extracto de pimenton'),('E160d',r'licopeno'),('E160e',r'apo-?carotenal'),('E161b',r'lutein'),('E162',r'rojo (?:de )?remolacha|betanin'),('E163',r'antocian'),('E170',r'carbonatos? calcico'),('E171',r'dioxido de titanio'),('E172',r'oxidos?(?: e hidroxidos)? de hierro'),
('E200',r'acido sorbico'),('E202',r'sorbatos?(?: potasico|\b)'),('E210',r'acido benzoico'),('E211',r'benzoatos?'),('E220',r'dioxido de azufre|anhidrido sulfuroso'),('E221',r'(?<!bi)(?<!meta)(?<!metabi)sulfito sodico'),('E222',r'(?<!meta)bisulfito sodico|sulfito acido (?:de )?sodico|hidrogenosulfito sodico'),('E223',r'metabisul(?:fi)?to(?! potasico)|disulfito sodico'),('E224',r'metabisulfito potasico'),('E228',r'sulfito acido (?:de )?potasico|(?<!meta)bisulfito potasico'),('E234',r'nisina'),('E235',r'natamicin'),('E242',r'dicarbonato de dimetilo'),('E249',r'nitrito potasico'),('E250',r'nitritos?(?: sodico|(?! potasico)\b)'),('E251',r'nitratos? sodico'),('E252',r'nitratos? (?:y nitritos? )?potasico'),('E260',r'acido acetico'),('E262',r'(?:di)?acetatos? (?:acido )?sodico|diacetato'),('E263',r'acetatos? calcico'),('E270',r'acido lactico'),('E280',r'acido propionico'),('E281',r'propionato sodico'),('E282',r'propionato calcico'),('E290',r'dioxido de carbono|anhidrido carbonico|gas carbonico'),('E296',r'acido (?:l-|dl-)?malico'),('E297',r'acido fumarico'),('E300',r'acido (?:l-?)?ascorbico'),('E301',r'(?<!iso)ascorbatos? sodico'),('E302',r'ascorbatos? calcico'),('E304',r'palmitato de ascorbilo|ascorbil palmitato|esteres de acidos grasos (?:de|del) acido ascorbico'),('E306',r'(?<!alfa-)(?<!alfa)(?<!alfa )tocoferol'),('E307',r'alfa-? ?tocoferol'),('E310',r'galato de propilo'),('E315',r'acido eritorbico'),('E316',r'eritorbato|isoascorbato'),('E319',r'\btbhq\b|butilhidroquinona'),('E320',r'\bbha\b|butilhidroxianisol'),('E321',r'\bbht\b|butilhidroxitoluen'),('E322',r'lecitin'),('E325',r'lactatos? sodico'),('E326',r'lactatos? potasico'),('E327',r'lactatos? calcico'),('E330',r'acido citrico'),('E331',r'citratos? (?:tri|di|mono)?sodico'),('E332',r'citratos? (?:tri|mono)?potasico'),('E333',r'citratos? (?:tri)?calcico'),('E334',r'acido tartarico'),('E335',r'tartratos? sodico'),('E336',r'tartratos? potasico|cremor tartaro'),('E338',r'acido (?:orto)?fosforico'),('E339',r'(?<!di)(?<!tri)(?<!poli)(?<!piro)(?<!tripoli)(?:orto)?fosfatos? (?:tri|di|mono)?sodico'),('E340',r'(?<!di)(?<!tri)(?<!poli)fosfatos? (?:tri|di|mono)?potasico'),('E341',r'(?<!di)(?<!tri)(?<!poli)fosfatos? (?:tri|di|mono)?calcico'),('E385',r'\bedta\b|etilen ?diamino|e385'),('E392',r'antioxidantes?[^,;]{0,45}extracto?s? ?(?:natural )?(?:de )?romero'),
('E400',r'acido alginico'),('E401',r'alginatos?(?: sodico|\b(?! de propil))'),('E405',r'alginato de propilenglicol'),('E406',r'\bagar(?!ic)'),('E407',r'carr?agh?en|carragee?n'),('E407a',r'euchem|eucheum'),('E410',r'garrofin|goma (?:de )?(?:algarrob|garrof)|semillas? de algarrob'),('E412',r'\bguar\b'),('E413',r'tragacanto'),('E414',r'goma arabiga|goma de acacia|goma acacia'),('E415',r'xantan'),('E416',r'karaya'),('E417',r'goma (?:de )?tara'),('E418',r'gellan|\bgelan'),('E422',r'glicerol|glicerina'),('E425',r'goma (?:de )?konjac|glucomanano'),('E427',r'goma (?:de )?cassia'),('E433',r'polisorbato'),('E440',r'pectina'),('E442',r'fosfatidos? (?:de )?amoni'),('E444',r'acetato isobutirato'),('E445',r'colofonia'),('E450',r'difosfato|pirofosfato'),('E451',r'trifosfato|tripolifosfato|\btri-? ?(?:y|e|,) ?(?:di-? ?(?:y|e) ?)?polifosfato'),('E452',r'(?<!tri)polifosfato'),('E460',r'(?<!metil)(?<!metil )(?<!de )(?<!propil )\bcelulosa(?! gum)'),('E461',r'(?<!i)(?<!carboxi)metil ?celulosa'),('E464',r'hidroxipropil ?metil'),('E466',r'carboxi ?metil ?celulosa|goma de celulosa'),('E470',r'sales .{0,24}acidos grasos'),('E471',r'mono-? ?(?:y|i|e) ?di-? ?gliceridos|monogliceridos|digliceridos'),('E472',r'esteres (?!de (?:poliglicerol|propil|sorbitan|sacarosa)).{0,46}(?:mono|gliceridos)|\bdatem\b'),('E473',r'sucroesteres'),('E475',r'esteres (?:de )?poliglic\w+'),('E476',r'polirr?icinoleato'),('E477',r'esteres .{0,20}propano'),('E481',r'estearoil-?2?-? ?lactil\w* sodico'),('E482',r'estearoil-?2?-? ?lactil\w* calcico'),('E491',r'monoestearato de sorbitan'),('E492',r'triestearato de sorbitan'),
('E500',r'(?<!calcio )(?:bi)?carbonatos? (?:acidos? )?(?:de )?sodico|hidrogenocarbonatos?(?: sodico)?|bicarbonato\b(?! (?:amonico|potasico))'),('E501',r'carbonatos? (?:acidos? )?potasico'),('E503',r'carbonatos? (?:acidos? )?(?:de )?amonico'),('E504',r'carbonatos? magnesico'),('E507',r'acido clorhidrico'),('E508',r'cloruro potasico'),('E509',r'cloruro calcico'),('E511',r'cloruro magnesico|\bnigari'),('E516',r'sulfatos? calcico'),('E524',r'hidroxido sodico'),('E526',r'hidroxido calcico'),('E535',r'ferrocianuro'),('E551',r'dioxido de silicio|silice\b'),('E552',r'silicato calcico'),('E553',r'\btalco\b'),('E574',r'acido gluconico'),('E575',r'glucono|gluconolacton'),('E576',r'gluconato sodico'),('E579',r'gluconato ferroso'),('E585',r'lactato ferroso'),('E620',r'acido glutamico'),('E621',r'glutamatos?\b'),('E627',r'guanilato'),('E631',r'inosinato'),('E635',r'ribonucleotido'),('E640',r'glicina\b'),('E900',r'dimetil ?polisiloxano'),('E901',r'cera de abejas?'),('E903',r'carnauba'),('E904',r'shellac|goma laca'),('E920',r'cistein'),('E938',r'\bargon\b'),('E941',r'\bnitrogeno\b'),('E942',r'protoxido|oxido nitroso'),('E1103',r'invertasa'),('E1105',r'lisozima'),('E14xx',r'(?:almidon|fecula|mido)\w*[^,;()]{0,22}modific|almidon\w* oxidad|fosfato de (?:di)?almidon|adipato de dialmidon'),('E1200',r'polidextrosa'),('E1505',r'citrato de trietilo'),('E1518',r'triacet'),('E1520',r'propilenglicol')]
CLASE=re.compile(r'(?<!sin )(?<!ni )(?<!sin adicion de )(?<!efecto )(?<!poder )(?<!alimento )(?<!alimentos )(?<!funcion )(?<!propiedades )\b(emulgente|emulsionante|emulsionant|estabilizante|estabilizador|espesante|gelificante|conservador|conservante|antioxidante|acidulante|corrector(?:es)? de (?:la )?acidez|regulador(?:es)? de (?:la )?acidez|colorante|edulcorante|potenciador(?:es)? del? sabor|gasificante|impulsor(?:es)? de masa|antiaglomerante|humectante|endurecedor|agentes? de recubrimiento|agentes? de tratamiento|antiespumante|sales fundentes|sal fundente|espumante|gas propulsor)(?:e?s)?\b')
def normaliza_sales(x):
    x=re.sub(r'\b(?:de )?(sodi|potasi)(?:o|co|ca|cos|cas)\b',lambda m:'sodico' if m.group(1)=='sodi' else 'potasico',re.sub(r'\bsodi(?:co|ca|cos|cas)\b','sodico',re.sub(r'\bpotasi(?:co|ca|cos|cas)\b','potasico',x)))
    x=re.sub(r'\b(?:de )?calcio\b(?=$|[ ,.;:)\]])',' calcico',re.sub(r'\bcalcic[oa]s?\b','calcico',x)); x=re.sub(r'\b(?:de )?magnesio\b',' magnesico',re.sub(r'\bmagnesic[oa]s?\b','magnesico',x)); x=re.sub(r'\b(?:de )?amonio\b',' amonico',re.sub(r'\bamonic[oa]s?\b','amonico',x))
    x=re.sub(r'\b(tri|di|mono|penta|tetra|hexa)?(sodic|potasic|calcic)[oa]s?\b',lambda m:(m.group(1) if m.group(1) in('tri','di','mono') else '' if m.group(1) is None else 'tri')+m.group(2)+'o',x)
    return re.sub(r'\s+',' ',x)
def aditivos(txt):
    """códigos E distintos que declara la lista (E471 y «mono y diglicéridos» cuentan una vez). Una función sin nombre («emulgentes») cuenta como uno"""
    x=nz(corta(txt)); S=set(); x2=re.sub(r'(?<=\d)[ -]?\(?(?:i{1,3}|iv|v)\)?(?=\W|$)','',re.sub(r'\be[ .-]{0,2}(\d)[ .]?(\d)[o0](?=\W|[a-f]\b|$)',r'e\g<1>\g<2>0',x))
    def codigos(z):
        C=set()
        for m in re.findall(r'\be[ .-]{0,3}(\d{3,4})\s?([a-f])?\b',z):
            n=int(m[0])
            if 100<=n<=1521: C.add('E14xx' if 1400<=n<=1452 else 'E150' if n==150 else 'E'+m[0]+(m[1] if n in(160,161) and m[1] else ''))
        return C
    def nombres(z):
        C={e for e,p in ADC if p.search(z)}
        C|=edulcorantes(re.sub(r'(?:hojas?|infusion|extracto) (?:de )?(?:hojas? de )?(?:stevia|estevia)(?! ?rebaudiana ?\()',' ',z)); return C
    S|=codigos(x2); xn=normaliza_sales(x); S|=nombres(xn)
    # sulfitos sin apellido («conservante: sulfitos», «vino (contiene sulfitos)»)
    if re.search(r'sulfit|sulphit',x) and not S&{'E220','E221','E222','E223','E224','E225','E226','E227','E228'}: S.add('E220')
    if 'E160' in S and any(e.startswith('E160') and len(e)>4 for e in S): S.discard('E160')
    # función declarada sin decir cuál
    y=normaliza_sales(x2); M=list(CLASE.finditer(y))
    for k,m in enumerate(M):
        fin=min(M[k+1].start() if k+1<len(M) else len(y),m.end()+70); z=y[m.end():fin]; z0=y[m.start():fin]
        if m.group(1).startswith('edulcor') and S&set(e for e,_ in ADN)|(S&{'E962','E950','E951','E952','E954','E955','E960','E965'} if m.group(1).startswith('edulcor') else set()): continue
        if re.match(r'\s*\)',z) or re.search(r'(?:e-?\d{3,4}[a-f]?|goma \w+|citrico|lecitinas?)\W{0,3}$',y[max(0,m.start()-22):m.start()]) and re.match(r'\s*[,.;)]|\s*$',z): continue          # «E415 (espesante)»
        if re.match(r'\s*[(:]*\s*$',z) and k+1<len(M): continue          # «emulgente y estabilizante: …»
        if codigos(z) or nombres(z0) or re.search(r'sulfit',z): continue
        if re.search(r'^\W{0,4}(?:almidon|fecula|harina|fibra|proteina|zumo|vinagre|yema|jugo|extracto de (?:levadura|malta)|azucar|gelatina|miel|clara)',z): continue
        S.add('?'+re.sub(r'(?:e?s)$','',m.group(1))[:9])
    return S
ADC=[(e,re.compile(p)) for e,p in AD]
# ---- NOVA 4 (definición de Monteiro et al. 2019): sustancias de uso industrial o aditivos «cosméticos»
COSM=set('E100 E101 E102 E104 E110 E120 E122 E123 E124 E127 E129 E131 E132 E133 E140 E141 E142 E150 E151 E153 E155 E160a E160b E160c E160d E160e E161b E161g E162 E163 E171 E172 E322 E339 E400 E401 E402 E403 E404 E405 E406 E407 E407a E410 E412 E413 E414 E415 E416 E417 E418 E420 E421 E425 E426 E427 E432 E433 E435 E440 E442 E444 E445 E450 E451 E452 E460 E461 E463 E464 E465 E466 E468 E469 E470 E471 E472 E473 E474 E475 E476 E477 E481 E482 E491 E492 E494 E495 E620 E621 E622 E623 E627 E631 E635 E640 E900 E901 E902 E903 E904 E905 E950 E951 E952 E953 E954 E955 E957 E959 E960 E961 E962 E964 E965 E966 E967 E968 E969 E999 E1103 E1200 E14xx E1505 E1520'.split())
INDU=re.compile(r'\baromas?\b|aroma |jarabe de (?:glucosa|fructosa|maiz)|glucosa-fructosa|glucosa y fructosa|azucar(?: liquido)? invertid|dextrosa|maltodextrina|lactosa\b|suero (?:de leche )?(?:lacteo )?en polvo|proteinas? (?:de |del |lactea|vegetal|aislad|concentrad|hidroliz|texturiz)|aislado de proteina|caseinato|hidrogenad|hidrolizad|gluten de trigo|fibra de (?:avena|guisante|trigo|achicoria|bambu)|interesterific|emulgente|emulsionante|edulcorante|potenciador del sabor|colorante|espesante|gelificante|agente de recubrimiento|humectante|xarop de glucosa|extracto de malta')
def nova4(txt):
    x=nz(corta(txt)); x=re.sub(r'aromas? natural(?:es)?(?= de vainilla$)','',x)
    return bool(INDU.search(re.sub(r'sin (?:\w+,? (?:ni |y )?){0,3}(?:edulcorantes?|colorantes?|emulgentes?)','',x)) or (aditivos(txt)&COSM))
if __name__=='__main__':
    ej=[("Tomate, aceite de girasol, azúcar, sal, almidón modificado de maíz y ajo.",dict(gra=3.0,hc=11.6,az=7.2,sal=1,pro=1.4)),("Garbanzos cocidos, agua, sal y antioxidante (E-385).",dict(gra=2,hc=14,az=.5,sal=.6,pro=6)),("Zumo de naranja a partir de concentrado (50%), agua, azúcar",dict(gra=0,hc=11,az=11,sal=0,pro=.3)),("Tomate (76%), pepino, pimiento, aceite de oliva virgen extra (2%), vinagre de vino, sal, ajo y zumo de limón",dict(gra=2.2,hc=3.5,az=3,sal=.6,pro=.8)),("Ciruelas pasas",dict(gra=.4,hc=57,az=38,sal=0,pro=2)),("Harina de TRIGO, azúcar, aceite de girasol, jarabe de glucosa y fructosa, gasificantes (bicarbonato sódico y bicarbonato amónico), sal, emulgente (lecitina de SOJA), aroma, antioxidante (metabisulfito sódico).",dict(gra=12,hc=70,az=22,sal=.7,pro=7)),("Espinacas",dict(gra=.4,hc=1,az=.5,sal=.1,pro=2.8)),("Fresas (50%), azúcar, gelificante (pectina), acidulante (ácido cítrico)",dict(gra=.1,hc=52,az=51,sal=0,pro=.3))]
    for t,k in ej: print(fvl_rango(t,tuple(sorted(k.items()))),sorted(aditivos(t)),nova4(t),t[:60]); 
    print(trocea(corta(ej[5][0])))

COMIDA=re.compile(r'gambon|alistado|langostin|abadejo|marisc|molusc|crustac|aloe|panga|perca|fletan|dorada|lubina|trucha|sepia|pota|pulpo|chipiron|almeja|berberecho|rape|besugo|palometa|cangrejo|buey|vacuno|conejo|cordero|pato|mango|kiwi|papaya|aguacate|pistacho|anacardo|sesamo|chia|lino|confiter|agua|aigua|sal\b|azucar|sucre|leche|llet|harina|farina|aceite|\boli\b|trigo|blat|maiz|arroz|arros|avena|cacao|huevo|\bou|almidon|\bmido\b|carne|carn\b|cerdo|porc|ternera|pollo|pavo|atun|salmon|pescad|peix|tomate|patata|boniato|moniato|batata|yuca|castaña|tapioca|chufa|cebolla|ajo|pimient|aceituna|oliva|vinagre|vino|lecitina|aroma|jarabe|glucosa|fructosa|nata|queso|mantequilla|cuajo|fermento|soja|almendra|avellana|nuez|cacahuet|girasol|garbanzo|lentej|alubia|judia|guisante|zumo|suc\b|fruta|manzana|naranja|limon|fresa|melocoton|piña|platano|uva|edulcorante|especia|levadura|semilla|quinoa|centeno|espelta|mejillon|gamba|calamar|bacalao|merluza|sardina|anchoa|caballa|bonito|jamon|tocino|manteca|caldo|verdura|hortaliza|miel|cafe|\bte\b|coco|datil|higo|pasa|setas|champi|alga|espinaca|brocoli|zanahoria|calabac|esparrago|alcachofa|mostaza|yema|clara|gelatina|proteina|fibra|\be-?\d{3}')
NOLISTA=re.compile(r'ver en el embalaje|ver (?:envase|etiqueta|ingredientes)|consultar|no contiene ingredientes|listadode|informacion nutricional|no disponible|en el envase')
LEYENDA=re.compile(r'^\W*(?:contenido elevado de cafe|con azucar|con edulcorante|sin azucar|bajo en |\d+ ?% de zumo|amb sucre|contiene una fuente)')
def leyenda(ing):
    """«Con azúcar y edulcorantes», «10% de zumo»: una frase del envase, no la lista de ingredientes"""
    return bool(ing) and bool(LEYENDA.search(nz(ing))) and ing.count(',')<=2
def valida(ing,nombre=''):
    """¿esto es de verdad una lista de ingredientes? Si no lo es (avisos de alérgenos, «ver en el embalaje»…) devuelve None"""
    if not ing: return None
    x=nz(ing)
    if NOLISTA.search(x[:60]) and len(x)<140: return None
    if re.match(r'\W*contenido elevado de cafe',x) or re.search(r'receta mejorada|mas tomate.{0,12}menos azucar',x[:120]): return None
    y=nz(corta(ing)); y=re.sub(r'^(?:puede contener|contiene|sin gluten|sin lactosa|trazas|producto (?!de confit|lacteo|a base|de panad|de reposter|alimenticio)|variedad|categoria|mantener|conserv|origen|con edulcorantes?|una fuente|se recomienda|la exposicion|apto|alergenos?|para alergenos|obtenido).*','',y).strip(' .,:;*')
    if len(y)<2: return None
    if COMIDA.search(y): return ing
    k={w[:5] for w in re.findall(r'[a-zñ]{4,}',nz(nombre))}
    return ing if len(y)<60 and any(w[:5] in k for w in re.findall(r'[a-zñ]{4,}',y)) else None
