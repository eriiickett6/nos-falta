# Alimentos de UN SOLO ingrediente o con composición fijada por ley (aceite, azúcar, arroz seco, legumbre seca, harina, leche, pasta seca, mantequilla, miel, fruto seco, verdura y pescado congelados al natural…).
# Cuando la ficha del súper no trae tabla, se usa la mediana de los productos iguales que SÍ la traen. Solo se aceptan familias en las que esa mediana acierta (se mide dejando fuera cada producto).
import re,statistics,collections
from clave import sa,CA
from reglas import *; from filtro import *
def R(s): return re.compile(s)
KS=('kj','kcal','gra','sat','hc','az','fib','pro','sal')
MARCAS_OK=set('''hacendado veritas dia gallo froiz auchan spar vegecampo asturiana gispert pascual coosur findus ybarra puleva artiq natura luengo carbonell girolomoni diante naturmundo bona almazara olivar masia leyma borges abril gaza pescanova barilla lauki koipe castello larsa maremundi kerrygold granero segador fallera nomen mundial molisana granja francisco koipesol amagoldi irlandesa alteza ametller estrelles xanceda unicla celta armando hc acor deleite feiraco seleccionadas asua santa cal valls luna alemany rincon segura pano montsia garofalo isola rocio president flor hiperdino raul sundari nogal negrita rita genave village equimercado sucrebo arrullo tilda madriz huerta sos jaencoop sandra buitoni naturtierra koifer reina sirena prunita harimsa ucasol nos vegas banezanas aligator beeliz sol kaiku alcampo emicela escogido muria selectas sk cantero letur naturgreen clearspring biogra castagno zealia fattoria soster finestra sul cielo rummo bargallo urzante haricaman jae pons cadi norway seafood coosol molino oxfam intermon condis pardas diat radisson guillen fuensantica europea juncal sendra albufera cabanes garrigues germanor latino ferrer janiroc olicastello primo gancedo pesquera cruz delaviuda arias jauja bens sibarita iznaoliva apicultor lorenzana frumesa maragato azzurra percaoliva olivares sierra mitjans excelencia seleccionados seleccionado seleccionada salvador ricardo parda milflors dehesa foraster casa bonpreu bonarea gadis ifa eliges alipende aldi lidl milbona fontasol comeztier dulzan santa rita la isleña islena finca gourmet pani panaeras campina eroski el corte ingles maheso el buen pasto feiraco rio ato president elle vire lurpak covap hipercor saman cigala brillante oro fidelio la cochura maragata el hostal legumbres huerta penelas sabroz negrin borja casa amella torrons vicens can bech verleal la sirena frudel bonduelle florette ultima ardo pasapesca artiq angulas iglo gelagri dardo naturcesta ecocesta biocesta el granero integral biocop sol natural bonvita'''.split())-set('de la el con'.split())
def nn(n): return re.sub(r'\s+',' ',sa(n.lower().replace('ñ','n').replace('ç','c').replace('·','').replace("'",' '))).strip()
# palabras que nunca cambian la composición: variedad, origen, envase, calidad
V=set('''de del la el los las y e en con para a al por d l i o u amb per els les the lo mi tu su sus un una unas unos
bolsa bolsas paquete paq pack bote lata latas botella pet brick brik carton cartro garrafa ampolla frasco tarro caja estuche envase bandeja saco malla granel cubo formato tamano familiar ahorro unidad unidades ud uds u kg kilo kilos g gr grs gramos l litro litros lt ml cl aprox aproximado aproximadamente pne pn x antigoteo dosificador facil abre abrefacil apertura llauna llaunes pot
primera categoria i ii 1a extra calidad seleccion selecta selecto gourmet premium especial especialidad clasico clasica tradicional tradicion original autentico autentica natural naturales 100 100% nuestro nuestra nacional espana espanol espanola origen catalunya andalucia aragon navarra galicia castilla leon rioja valencia murcia extremadura mancha canarias huelva sevilla cordoba jaen granada toledo lleida tarragona girona europa italia italiana italiano francia portugal peru argentina
eco ecologico ecologica ecologicos ecologicas ecologic bio biologico biologica organico organica sostenible fairtrade comercio justo km0 km
nuevo nueva mejor nuestros gluten sin sense certificado igp dop do producto productos marca blanca gama serie oro plata reserva familia hogar casa cocina cocinar mesa diario diaria uso usos todo todos ideal recetas elaborado elaborada procedente agricultura cultivo cultivado cultivada cosecha campana gratis oferta promocion ahorro regalo de'''.split())
F=[] # (familia, patrón que debe cumplir el nombre, palabras permitidas además de V, palabras prohibidas en el nombre completo, categorías, tipo, ingrediente único)
def fam(nom,debe,permite,no=None,cat=None,tipo=None,ing=None): F.append((nom,R(debe),set(permite.split()),R(no) if no else None,cat,tipo,ing or ING.get(nom)))
ING={'azúcar':'azúcar','miel':'miel','arroz blanco':'arroz','arroz integral':'arroz integral','garbanzos secos':'garbanzos','lentejas secas':'lentejas','lentejas rojas peladas':'lentejas','alubias secas':'alubias','harina de trigo':'harina de trigo','harina de trigo integral':'harina de trigo integral','harina de maíz':'harina de maíz','harina de garbanzo':'garbanzos','pasta seca de trigo':'sémola de trigo duro','leche entera':'leche','leche semidesnatada':'leche','leche desnatada':'leche','mantequilla sin sal':'mantequilla','mantequilla con sal':'mantequilla, sal'}
AC='despensa.aceite'
fam('aceite de oliva virgen extra',r'\b(?:aceite|oli|aove)\b.*\b(?:virgen extra|verge extra|aove)\b|\baove\b|virgen extra.*aceite','aceite oli aove oliva virgen verge extra arbequina arbequin picual hojiblanca cornicabra empeltre koroneiki manzanilla verdial royal coupage frutado frutada afrutado intenso intens suave suau temprana temprano primera prensada presion frio fred filtrar filtrado refrigerada jaen spray esprai pulverizador monodosis sobres',r'ajo|trufa|albahaca|guindill|limon|romero|boletus|aromatiz|condiment|picant|atun|bonito|sardin|caball|anchoa|queso|girasol|mayones|vinagre|picual y miel',cat=(AC,'despensa'),tipo='grasa')
fam('aceite de oliva',r'\b(?:aceite|oli)\b.*\boliv','aceite oli oliva olivo virgen verge suave suau intenso intens sabor sabor 0,4 0.4 04 1 1o 0 4 refinado refinada grado grados acidez spray esprai',r'ajo|trufa|albahaca|guindill|limon|romero|atun|bonito|sardin|caball|anchoa|queso|girasol|mayones|vinagre|extra|orujo|pinyolada|sansa|light|virgen extra',cat=(AC,'despensa'),tipo='grasa')
fam('aceite de orujo de oliva',r'orujo|pinyolada','aceite oli orujo pinyolada oliva',r'atun|sardin',cat=(AC,'despensa'),tipo='grasa')
fam('aceite de girasol alto oleico',r'girasol|gira-sol','aceite oli girasol gira-sol alto oleico oleic refinado semillas freir fritura especial freidora',r'atun|sardin|bonito|caball|oliva|pipas|vitamin|(?!)',cat=(AC,'despensa'),tipo='grasa')
fam('aceite de girasol',r'girasol|gira-sol','aceite oli girasol gira-sol refinado semillas aceitera',r'atun|sardin|bonito|caball|oliva|pipas|oleic|virgen|freir|fregir|frito|fritura|freidora|vitamin',cat=(AC,'despensa'),tipo='grasa')
fam('aceite de maíz',r'(?:aceite|oli).*\b(?:maiz|blat de moro)','aceite oli maiz blat moro refinado',None,cat=(AC,'despensa'),tipo='grasa')
AZ=('despensa.azucar','despensa','desayuno')
fam('azúcar',r'\b(?:azucar|sucre|azucaritos|azucarillos|panela|sucres)\b','azucar sucre sucres azucaritos azucarillos blanco blanca blanc moreno morena more moren cana cañya canya cana blanquilla blanquillo terrones terros terrossos terron glace glas glac fino fina refinado refinada no sobres sobre stick sticks integral panela pulverizada papel granulado granulada molido polvo dulce azucarada azucarera remolacha rubio claro oscuro demerara mascabado muscovado',r'avainill|vainill|coco|abedul|fondant|gelific|mermelad|sin azucar|invertid|light|stevia|estevia|vainilla|decor|colores|perlad|algodon|caramel|0 ?%|fructos|dextros',cat=AZ,tipo='general')
fam('miel',r'^(?:\S+ )*(?:miel|mel)\b','miel mel flores flors mil milflores romero romani azahar taronger naranjo tomillo farigola eucalipto eucaliptus castano castana castanyer brezo bruc acacia encina alzina bosque bosc lavanda espliego montana muntanya cruda crua pura monofloral multifloral cristalizada cremosa squeeze oveja abeja abejas artesana artesanal limonero retama alfalfa zarzamora roble azahares',r'limon\b|jalea|propol|polen|jengibr|gingebr|nuec|almendr|avellan|truf|jamon|yogur|galleta|cereal|canela|cacao|chocolate|mostaz|cacahuet|caramel|sirope|agave|cana|avena|salsa|barrita|queso|pollo|corn|pops|muesli|granola|leche|arroz|\bpan\b|bizcoch|croissant|costill|infusion|toffe|chupa|snack|kikos|anacard|aliñ|vinagr',cat=('desayuno','despensa'),tipo='general')
AR=('despensa.arroz','despensa','despensa.legumbres')
NOAR=r'vasit|\bvas[oi]|microond|cocid|cuit\b|\bmin(?:uto)?s?\b|listo|listos|tres delicias|leche|bebida|beguda|tortit|galleta|noodle|fideo|pasta|harina|farina|vinagre|salsa|paella|risotto|konjac|sushi preparado|congelad|ultracong|ensalad|curry|setas|verdur|pollo|marisc|negro|rojo|salvaje|venere|quinoa|lentej|chocolate|inflad|crema|pudding|postre|barrita|snack|copos|marinera|frito|caldoso|hojas|papel|obleas|gallet|integral|integrales|2 ?x ?1[0-9]{2}|1[0-9]{2} ?g'
fam('arroz blanco',r'\b(?:arroz|arros)\b','arroz arros largo llarg redondo rodo bomba basmati jazmin jasmin thai tailandes vaporizado vaporitzat grano gra suelto calasparra valencia ebro delta sos brillante aromatico aromatic sushi campana guisar freir medio blanco blanc senia bahia j.sendra carnaroli arborio parboiled fragante perfumado',NOAR,cat=AR,tipo='general')
fam('arroz integral',r'\b(?:arroz|arros)\b.*integral|integral.*arro[sz]','arroz arros integral integrales largo llarg redondo rodo basmati jazmin thai grano vaporizado',NOAR.replace('|integral|integrales',''),cat=AR,tipo='general')
LG=('despensa.legumbres','despensa.arroz','despensa')
NOLG=r'cocid|cuit|frasco|tarro|\bbote\b|\bpne\b|\bpn\b|p\.n|lata|conserva|escurrid|vasit|listo|fabad|chorizo|verdur|cocido|estofad|ensalad|hummus|harina|pasta|snack|chips|frit|tostad|crema|potaj|callos|espinac|arroz|quinoa|bacalao|a la |riojana|vegetal|plato|sopa|guisad|curry|macarron|fusilli|espiral|brote|germinad|congelad|(?<!\d)(?:2[0-9]{2}|3[0-9]{2}|4[0-4][0-9]|5[4-9][0-9]|6[0-9]{2}|7[0-9]{2}) ?g\b'
fam('garbanzos secos',r'\b(?:garbanzos?|cigrons?|garbanza)\b','garbanzo garbanzos garbanza cigro cigrons pedrosillano pedrosillanos lechoso lechosos lechosa castellano castellanos mejicano mexicano blanco fuentesauco seco secos remojo gordo gordos zamorano pequeno',NOLG,cat=LG,tipo='general')
fam('lentejas secas',r'\b(?:lentejas?|llent(?:ia|ies))\b','lenteja lentejas llentia llenties pardina pardinas castellana castellanas verde verdes rapida rapidas armuna caviar beluga urdina seca secas remojo morena plana gruesa',NOLG+r'|roja|vermell|pelad',cat=LG,tipo='general')
fam('lentejas rojas peladas',r'\blentejas? (?:rojas?|peladas?|coral)','lenteja lentejas roja rojas pelada peladas coral partida partidas',NOLG,cat=LG,tipo='general')
fam('alubias secas',r'\b(?:alubias?|mongetes?|judiones?|judion|fabes|judias? (?:blancas?|pintas?|negras?|rojas?|rinon|canela))\b','alubia alubias mongeta mongetes judia judias judion judiones fabes blanca blancas pinta pintas negra negras roja rojas rinon rinonada canela canellini planchada planchadas arrocina arrocinas morada moradas carilla carillas verdina verdinas ganxet granja fabada garrofon garrofo seca secas remojo tolosa barco bola manteca redonda caparron',NOLG.replace('fabad|','')+r'|verde|tendra|fina',cat=LG,tipo='general')
HA=('despensa.harina','despensa')
NOHA=r'integral|maiz|blat de moro|garbanzo|avena|civada|arroz|centeno|espelta|almendra|coco|preparad|tempura|sin gluten|sense gluten|rebozar|tortit|buñuel|bunuel|algarroba|quinoa|sarraceno|bizcoch|levadura|croqueta|pizza|gofio|yuca|mandioca|lino|cebada|kamut|mijo|teff|pan |masa|freir|frito|fregir|fritura|churro'
fam('harina de trigo',r'\b(?:harina|farina)\b','harina farina trigo blat fuerza forca reposteria rebosteria panificable panaderia blando blanda candeal molida piedra fina floja',NOHA,cat=HA,tipo='general')
fam('harina de trigo integral',r'\b(?:harina|farina)\b.*integral|integral.*harina','harina farina trigo blat integral integrales fuerza molida piedra',NOHA.replace('integral|',''),cat=HA,tipo='general')
fam('harina de maíz',r'(?:harina|farina).*(?:maiz|blat de moro|panis)|\bmaizena\b(?! express)','harina farina maiz blat moro panis maizena fina almidon precocida amarilla blanca pan',r'tortit|preparad|chocolate|crema|salsa|espes|expres',cat=HA,tipo='general')
fam('harina de garbanzo',r'(?:harina|farina).*(?:garbanzo|cigro)','harina farina garbanzo garbanzos cigro cigrons',None,cat=HA,tipo='general')
LE=('lacteos.leche','lacteos')
NOLE=r'proteic|protein|omega|cacao|choco|evaporad|condensad|polvo|\bpols\b|oveja|ovella|cabra|crecim|infantil|continuacion|soja|avena|almendra|coco|arroz|batido|cafe|fibra|esterol|ferment|kefir|energia|nuec|ultrafiltr|jalea|colageno|merengad|frita|dulce|capuccino|preparado|bebida lactea|beguda lactia|folic|max\b|crecer|crece|peque|barista|mazzafiat|movit|sueros|yogur|activa|mejor digest'
PL='leche llet vaca uht sin lactosa sense lactosa calcio calci vitamina vitaminas vitaminada a d e enriquecida enriquida enriquit fresca pasteurizada pasteuritzada granja pastoreo pastos bienestar animal garantizado garantizada certificado a2 a2a2 digestiva ligera facil digerir homogeneizada gallega asturiana lactea del dia mas'
fam('leche entera',r'\b(?:leche|llet)\b.*\b(?:entera|sencera)\b',PL+' entera sencera',NOLE+r'|desnat|semi',cat=LE,tipo='bebida')
fam('leche semidesnatada',r'\b(?:leche|llet)\b.*\b(?:semidesnatada|semi)\b',PL+' semidesnatada semi desnatada',NOLE+r'|\bentera|sencera',cat=LE,tipo='bebida')
fam('leche desnatada',r'\b(?:leche|llet)\b.*\bdesnatada\b',PL+' desnatada 0% 0 materia grasa grassa mg',NOLE+r'|semi|\bentera|sencera',cat=LE,tipo='bebida')
PA=('despensa.pasta','despensa')
FO='pasta pastas espagueti espaguetis espaguetti espaguettis spaghetti spaguetti spaghettini espagueti macarron macarrones macarrons maccheroni penne rigate rigati rigatoni plumas pluma plomes helices helice helix espirales espiral espirals fusilli tallarines tallarin tagliatelle linguine linguini bavette fetuccine fettuccine fideo fideos fideu fideus cabellin cabello cabell angel fino fina finos gordo gordos grueso gruesos mediano entrefino estrellas estrellitas estrella letras letra maravilla galets galet tiburon tiburones caracolas caracola lazos lacitos farfalle pajaritas margaritas codos codo coditos conchas concha nidos nido casarecce trofie orecchiette ziti bucatini capellini vermicelli perciatelli tortiglioni mezze maniche paccheri orzo puntalette ditali hueca rizada rayado rayados lisos corta larga bronce trigo duro semola durum n no num numero lasagna lasana placas canelones placa'
NOPA=r'\bsopa (?!de letras)|huevo|\bou\b|sin gluten|sense gluten|integral|vegetal|espinac|tomat|tricolor|colores|lentej|garbanz|maiz|arroz|quinoa|espelta|fresc|relleno|oriental|instantane|pollo|ternera|bolones|carbonar|atun|queso|formatge|salsa|precocid|sepia|konjac|proteic|proteina|kamut|yatekomo|noodle|listo|microond|congelad|ensalad|curry|verdur|gluten|trufa|ajo|plato|\b[5-9]\d g\b|centeno|avena|sarraceno|guisante|soja|alforfon|pescado|marisc|cresta|crestes|gazpacho|slim'
fam('pasta seca de trigo',r'\b(?:pasta|espagu\w*|spag\w*|macarr\w*|macch\w*|penne|rigat\w*|plumas?|plomes|helices?|helix|espiral\w*|fusilli|tallarin\w*|tagliat\w*|lingu\w*|bavette|fett?uc\w*|fideos?|fideus?|cabellin|estrell\w*|letras?|maravilla|galets?|tiburon\w*|caracola\w*|farfalle|pajarit\w*|margarit\w*|cod(?:os|itos)|conchas?|casarecce|trofie|orecchiette|ziti|bucatini|capellini|tortiglioni|paccheri|orzo|puntalette|ditali|lasan\w*|placas|canelon\w*)\b',FO+' 0 1 2 3 4 5 6 7 8 9 13 15 20 00',NOPA,cat=PA,tipo='general')
MA=('lacteos.mantequilla',)
NOMA=r'light|ligera|margarin|vegetal|plant|untar|cacahuet|galleta|ajo|hierbas|trufa|clarificad|ghee|facil|girasol|oliva|cabra|oveja|bufala|cacao|croissant|baja|spread|\b[2-7]\d ?%'
fam('mantequilla sin sal',r'\b(?:mantequilla|mantega)\b','mantequilla mantega sin sense sal dulce pastilla pastillas porciones tarrina barqueta rulo bloque leche vaca nata lactosa',NOMA+r'|\bcon sal|salada|amb sal|semisal|con algas|cristales',cat=MA,tipo='grasa')
fam('mantequilla con sal',r'\b(?:mantequilla|mantega)\b.*(?:con sal|salada|amb sal)\b','mantequilla mantega con amb sal salada pastilla porciones tarrina barqueta rulo leche vaca nata',NOMA+r'|sin sal|sense sal|semisal',cat=MA,tipo='grasa')
FS=('snacks.frutos-secos','despensa.harina','fruta-verdura.fruta','fruta-verdura.otros')
NOFS=r'chocolate|xocolata|garrapi|caramel|\bmiel\b|\bmel\b|sal\b(?<!sin sal)(?<!sense sal)|salad|salat|fregi|frit|picant|barbacoa|bbq|yogur|recubiert|bañad|banad|crema|bebida|harina|farina|molid|mix|mezcla|coctel|cocktail|surtid|turron|aceite|snack|queso|especia|limon|wasabi|sabor|gust |ahumad|trufa|barrita|pasas|arandan|relleno|galleta|pan |helado|postre|aguasal|tijuana|grefus|facundo|churruca|romero|azucar|pasta de|mantequilla|garrapin|miguelanez|peladill'
def fs(nom,p,al): fam(nom,p,al+' natural naturales crudo cruda crudos crudas cru crua crues tostado tostada tostados tostadas torrat torrada torrades torrats sin sense sal cascara closca clova pelado pelada pelados peladas pelat pelades repelada repeladas repelado repelados piel pell entero entera enteros enteras laminada laminadas filetes grano granos mitades mondado mondada mondadas mondades troceada troceadas granillo cubitos palitos bastones california chile americana marcona largueta comuna mollar gorda gordo cataluna usa',NOFS,cat=FS,tipo='grasa',ing=nom.replace(' sin sal',''))
fs('almendra sin sal',r'\b(?:almendras?|ametll\w*)\b','almendra almendras ametlla ametlles')
fs('nuez',r'\b(?:nuez|nueces|nous?)\b','nuez nueces nou nous mariposa')
fs('avellana sin sal',r'\bavellan\w*\b','avellana avellanas avellanes')
fs('pistacho sin sal',r'\b(?:pistachos?|festucs?|pistatxos?)\b','pistacho pistachos festuc festucs')
fs('anacardo sin sal',r'\banacards?o?s?\b','anacardo anacardos anacard anacards')
fs('cacahuete sin sal',r'\b(?:cacahuetes?|cacauets?|cacahues?|manis(?:es)?)\b','cacahuete cacahuetes cacauet cacauets manis manises')
fs('piñones',r'\b(?:pinon(?:es)?|pinyons?)\b','pinon pinones pinyo pinyons nacional pino')
fs('nueces de macadamia sin sal',r'\bmacadamias?\b','macadamia macadamias nuez nueces nous')
fs('nueces pecanas',r'\bpecan\w*\b','pecan pecana pecanas pacana nuez nueces nous')
CV=('congelados.verdura','congelados.platos')
NOCV=r'salsa|crema|rebozad|empanad|arrebossat|frit|bechamel|queso|jamon|pollo|atun|rellen|croquet|hamburg|burger|pasta|arroz|quinoa|sofrit|salte|asad|brasa|plancha|curry|soja|aceite|mantequilla|pure|sopa|tortit|bocadit|nugget|pizza|gamba|bacon|setas y|mezcla para|snack|chips|tempura|especia|ajillo|alla|napolitan|lasan|conserva|frasco|tarro|bote|lata|\bpne?\b'
def cv(nom,p,al): fam(nom,p,al+' congelado congelada congelados congeladas congelat congelada congelats congelades ultracongelado ultracongelada ultracongelados ultracongeladas verdura verduras hortalizas fino fina finos finas superfino superfinos extrafino extrafina extrafinos extrafinas muy redonda redondas plana planas troceado troceada troceados troceadas trozos cortada cortadas entero entera enteros enteras picado picada picados picadas dados tiras rodajas hojas hoja porciones baby mini tierno tiernos tierna tiernas dulce dulces floretes ramilletes laminado laminada laminados',NOCV,cat=CV,tipo='general',ing=nom.replace(' congelados','').replace(' congeladas','').replace(' congelada','').replace(' congelado',''))
cv('guisantes congelados',r'\b(?:guisantes?|pesols?)\b','guisante guisantes pesol pesols verde verdes')
cv('judías verdes congeladas',r'\b(?:judias? (?:verdes?|planas?|redondas?|finas?)|mongetes? (?:verdes?|tendres?|tendra|planes?|rodones?))\b','judia judias verde verdes mongeta mongetes tendra tendres')
cv('espinacas congeladas',r'\b(?:espinacas?|espinacs)\b','espinaca espinacas espinacs')
cv('brócoli congelado',r'\b(?:brocoli|broquil|brecol)\b','brocoli broquil brecol')
cv('coliflor congelada',r'\bcoliflor\b','coliflor')
cv('cebolla congelada',r'\b(?:cebolla|ceba)\b','cebolla ceba')
cv('alcachofas congeladas',r'\b(?:alcachofas?|carxofes)\b','alcachofa alcachofas carxofa carxofes corazones cors cuartos')
cv('habas congeladas',r'\b(?:habas?|habitas?|faves|favetes)\b','haba habas habitas faves favetes')
cv('menestra de verduras congelada',r'\b(?:menestra|menestres?)\b','menestra menestres')
cv('ensaladilla de verduras congelada',r'\b(?:ensaladilla|verdura(?:s)? para ensaladilla|barreja de verdures)\b','ensaladilla rusa preparado verdures barreja guisantes judias verdes zanahoria zanahorias patata patatas ensaladillas')
cv('zanahoria congelada',r'\b(?:zanahorias?|pastanag\w*)\b','zanahoria zanahorias pastanaga pastanagues')
cv('pimiento congelado',r'\b(?:pimientos?|pebrots?)\b','pimiento pimientos pebrot pebrots rojo rojos verde verdes tricolor amarillo')
cv('acelgas congeladas',r'\b(?:acelgas?|bledes)\b','acelga acelgas bledes')
cv('edamame congelado',r'\bedamames?\b','edamame edamames vaina vainas soja')
CP=('congelados.pescado','congelados.marisco')
NOCP=r'salsa|rebozad|empanad|enharin|romana|rellen|croquet|hamburg|burger|salad|desalad|ahumad|marinad|adobad|cocid|cuit|aceite|escabech|palito|varita|figurit|nugget|crujient|bocadit|gula|angula|sucedan|surimi|huevas|migas|brandada|al punto|plancha|limon|ajillo|vapor|crema|sopa|paella|preparado|pil|verdur|patata|bunuel|buñuel|frit|canel|pincho|brocheta|glasead|kentucky|sal\b|mix|cap de cangrejo|tartar|carpaccio'
def cp(nom,p,al): fam(nom,p,al+' congelado congelada congelados congeladas congelat congelats congelada ultracongelado ultracongelada ultracongelados ultracongeladas filete filetes filets filet lomo lomos lloms llom rodaja rodajas rodanxes medallon medallones medallons porcion porciones racion raciones tronco tronquitos centro centros cola colas ventresca suprema supremas pieza piezas entero entera limpio limpia limpios limpias net neta sin sense piel pell espinas espines con amb cabeza salvaje msc pesca sostenible atlantico atlantic pacifico cabo cap argentina argentino austral noruega noruego norueg chile alaska groenlandia sudafrica namibia mar grande grandes pequeno pequena pequenos mediano mediana trozos dados tiras fresco envasado vacio individual',NOCP,cat=CP,tipo='general',ing=nom.replace(' congelada','').replace(' congelado','').replace(' crudo',''))
cp('merluza congelada',r'\b(?:merluza|merluzas|merlucita|lluc|llucet|pescadilla)\b','merluza merlucita lluc llucet pescadilla pijota pijotas')
cp('salmón congelado',r'\bsalmon(?:es)?\b|\bsalmo\b','salmon salmo')
cp('rape congelado',r'\brape\b|\brap\b','rape rap')
cp('sepia congelada',r'\b(?:sepias?|sipia|sepietas?|choco|chocos)\b','sepia sepias sipia sepieta choco chocos')
cp('calamar congelado',r'\b(?:calamar(?:es)?|calamars?|chipiron(?:es)?|pota|potas|potarro)\b','calamar calamares calamars chipiron chipirones pota anillas anella anelles tubo tubos patagonico')
cp('atún congelado',r'\b(?:atun|tonyina)\b','atun tonyina aleta amarilla claro rojo')
cp('bacalao congelado',r'\b(?:bacalao|bacalla)\b','bacalao bacalla')
cp('langostino crudo congelado',r'\b(?:langostinos?|gambon(?:es)?|gambas?|llagosti(?:ns)?|gambes|gambo)\b.*\b(?:crudos?|crudas?|crus?|crues)\b|\bcrudos?\b.*(?:langostin|gamb)','langostino langostinos gamba gambas gambon gambones llagosti llagostins gambes crudo cruda crudos crudas cru crus crues pelado pelada pelados peladas vannamei salvaje austral 20 30 40 60 80 piezas')
def limpia_nombre(nombre,marca,k=None):
    n=nn(nombre); m=nn(marca or '')
    if m and len(m)>2:
        n=re.sub(r'(?<!\w)'+re.escape(m)+r'(?!\w)',' ',n)
    return re.sub(r'\s+',' ',n).strip()
def familia(nombre,cat,marca=None,size=None,exige=False):
    """→ (familia, tipo) solo si en el nombre no sobra NINGUNA palabra que no sepamos qué es"""
    if not cat: return None
    n0=nn(nombre)+' '+nn(size or ''); n=limpia_nombre(nombre,marca)
    n=re.sub(r"\b\d+(?:[.,]\d+)? ?(?:x|\*) ?\d+(?:[.,]\d+)? ?(?:kg|g|gr|grs|ml|cl|l|ud|uds|u)?\b",' ',n)
    n=re.sub(r'\b\d+(?:[.,/]\d+)* ?(?:kgs?|kilos?|grs?|g|gramos|mls?|cls?|l|lts?|litros?|uds?|u|unidades|unitats|ml|sobres|sticks|raciones|piezas)\b\.?',' ',n)
    for nom,debe,per,no,cats,ti,ing in F:
        if not cat.startswith(cats) or not debe.search(n0) or no and no.search(n0): continue
        if nom=='aceite de girasol alto oleico' and not re.search(r'oleic|freir|fregir|fritura|freidora',n0): continue
        resto=[w for w in re.findall(r'[a-z0-9%.,ñ-]+',n) if w.strip('.,-') and w.strip('.,-') not in V and w.strip('.,-') not in per and not re.fullmatch(r'[\d.,%-]+',w) and w.strip('.,-') not in MARCAS_OK]
        if resto: continue
        if exige and cats is FS and not re.search(r'crud[oa]|\bcru[ae]?s?\b|natural|sin sal|sense sal|nuez|nueces|\bnous?\b|pinon|pinyo|laminad|filete|granillo|repelad',n0): continue
        return nom,ti,ing
    return None
def medianas(L):
    """L: [(familia, tabla, nota, id, marca)] → {familia:(tabla mediana, n, marcas, error)}"""
    G=collections.defaultdict(list)
    for z in L: G[z[0]].append(z)
    out={}
    for f,Z in G.items():
        T={k:[z[1].get(k) for z in Z if z[1].get(k) is not None] for k in KS}
        t={k:(round(statistics.median(v),2) if len(v)>=max(2,.3*len(Z)) else None) for k,v in T.items()}
        out[f]=(t,Z)
    return out
