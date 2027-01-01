# ¿De qué clase de cosa habla el nombre? Para no juntar «queso de cabra X» con «yogur de cabra X»
import re
from ingred import nz
CL=[('ques',r'quesos?|quesitos?|formatges?|mozzarella|burrata|parmesano|gouda|edam|cheddar|brie|camembert|requeson|mato\b'),('yog',r'yogur\w*|iogurts?|kefir|bifidus|skyr|activia|actimel|danacol|petit'),('post',r'postres?|natillas?|natilles|flan(?:es)?|flams?|mousses?|cuajadas?|gelatinas?|copas?|panna|tiramisu|crema catalana|arroz con leche'),
('beb',r'leches?|llet|batidos?|batuts?|bebidas?|begudes?|beguda|refrescos?|refresc\w*|zumos?|sucs?|nectar|horchata|orxata|kombucha|tonica|gaseosa|gasosa|limonada|agua|aigua|cerveza|cervesa'),('hel',r'helados?|gelats?|sorbetes?|polos?|granizado|bombon helado|conos?'),('gall',r'galletas?|galetes?|galeta|cookies?|barquillos?|neules|bizcochos?|magdalenas?|magdalenes|pastel\w*|tartas?|croissants?|bolleria|donuts?|napolitanas?|sobaos?|palmeras?|rosquill\w*|gofres?|brownie|muffins?'),
('choc',r'chocolates?|chocolatinas?|xocolat\w*|bombon(?:es|s)?|tabletas?|turron(?:es)?|torrons?|trufas'),('car',r'caramelos?|caramels?|gominolas?|golosinas?|regaliz|chicles?|piruletas?|nubes'),('pan',r'pan(?:es|ecillos)?|pa\b|barra|baguettes?|molde|tostadas?|torrades|biscotes?|picatostes|crackers?|picos|colines|regañas|tortitas?|tortillas?|chapata|hogaza'),
('cer',r'cereales|cereals|muesli|copos|granola|avena|barritas?|barretes'),('pas',r'pasta\b|macarron\w*|espagueti\w*|spaghetti|fideos?|fideus|tallarines|helices|penne|fusilli|lasañ\w*|canelon\w*|ravioli\w*|tortellini|gnocchi|ñoqui\w*|noodles?|arroz|arros|cuscus|quinoa'),
('sals',r'salsas?|mayonesa|maionesa|ketchup|mostaza|mostassa|alioli|allioli|vinagreta|pesto|guacamole|hummus|tomate frito|tomaquet fregit|sofrito'),('sop',r'sopas?|cremas? de|caldos?|brous?|gazpacho|salmorejo|pures?|consome'),('sna',r'patatas? fritas?|patates|snacks?|aperitivos?|palomitas|nachos|chips|cortezas|ganchitos|gusanitos'),('fs',r'almendras?|ametlles?|nueces|cacahuetes?|cacauets|pistachos?|anacardos?|avellanas?|pipas|frutos secos|fruits secs|coctel|cocktail'),
('pizz',r'pizzas?|empanada\w*|croquetas?|croquetes|san jacobos?|nuggets|lasaña|hamburg\w*|burgers?|albondigas?'),('emb',r'jamon|pernil|pechuga|pit de|chorizo|xoriç\w*|salchichon|fuet|mortadela|salami|lomo|llom|bacon|panceta|sobrasada|salchichas?|salsitxes|pate|longaniza|butifarra'),('pez',r'atun|tonyina|sardin\w*|mejillon\w*|musclos|anchoas?|anxov\w*|bonito|salmon|salmo|merluza|lluç|bacalao|bacalla|calamar\w*|gambas?|langostin\w*|surimi|pulpo|berberechos?'),
('gra',r'mantequilla|mantega|margarina|aceite|oli\b|nata\b'),('merm',r'mermeladas?|melmelad\w*|confituras?|miel|mel\b|compota'),('leg',r'garbanzos?|cigrons?|lentejas?|llenties|alubias?|mongetes?|judias?|guisantes?|pesols'),('ace',r'aceitunas?|olives|olivas|pepinillos?|encurtid\w*|banderillas?')]
CL=[(k,re.compile(r'(?<![a-zñ])(?:'+p+r')(?![a-zñ])')) for k,p in CL]
COMP=[{'yog','post'},{'yog','beb'},{'post','beb'},{'gall','pan'},{'gall','cer'},{'pan','cer'},{'pan','sna'},{'sna','fs'},{'sna','cer'},{'sals','sop'},{'pizz','emb'},{'sals','ace'},{'hel','post'},{'gall','post'},{'cer','fs'},{'pas','sop'},{'choc','car'}]
def nucleo(n):
    """la primera cosa que nombra (lo demás suelen ser sabores)"""
    x=nz(n); x=re.sub(r'crema (?:de|d) ?(?=cacahuet|cacauet|almendr|cacao|avellan|leche|queso|formatge|coco|anacard)','',x); M=[]
    for k,p in CL:
        m=p.search(x)
        if m: M.append((m.start(),k))
    return min(M)[1] if M else None
def choca(a,b):
    A,B=nucleo(a),nucleo(b)
    return not(A is None or B is None or A==B or {A,B} in COMP)
