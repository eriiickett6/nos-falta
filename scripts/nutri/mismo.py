# Mismo súper, mismo nombre y marca, otro tamaño: ¿llevan la misma tabla? (para rellenar los que no tienen)
import pickle,re,collections,sys
from ingred import nz
U=r'(?:kg|kilos?|g|gr|grs|gramos|ml|cl|l|lt|litros?|uds?|u|unidades|unidad|unitats|und|pack|x|aprox\w*|bolsas?|sobres?|latas?|botes?|bricks?|brik|paquetes?|envase|tarrinas?|botellas?|ampolla|llauna|bossa|caja|estuche|raciones|porciones|rebanadas|lonchas|de|por|pes|peso|granel)'
def clave(r):
    x=nz(r['name']); x=re.sub(r'(\d+(?:[.,]\d+)?)\s*(?:%|º|°|/\d+)',lambda m:' p'+re.sub('[^0-9]','',m.group(0))+' ',x)
    x=re.sub(r'\b(\d+) (quesos?|formatges|frutas|fruites|cereales|cereals|verduras|sabores|sabors|estaciones|pimientas|chocolates|semillas|vitaminas|delicias|hierbas|ingredientes)\b',r'n\1\2',x)      # «3 quesos» no es «4 quesos»
    x=re.sub(r'\bpack (?:de )?\d+\b|\b\d+ pack\b',' ',x)
    N=r'\d+(?:[.,]\d+)?'; x=re.sub(r'(?<![a-z0-9.,])(?:'+N+r'\s*'+U+r'?\s*[x+]\s*)+'+N+r'\s*'+U+r'?\b|(?<![a-z0-9.,])'+N+r'\s*'+U+r'\b|\bt-?\d+\b',' ',x); x=re.sub(r'[^a-zñ0-9%]+',' ',x); x=re.sub(r'\b(?:'+U+r'|producto alcampo|familiar|formato ahorro)\b',' ',x); return ' '.join(x.split())
if __name__=='__main__':
    F,_=pickle.load(open('final.pkl','rb'))
    G=collections.defaultdict(list)
    for r in F: G[(r['src'],clave(r))].append(r)
    c=collections.Counter(); mal=[]; gana=collections.Counter(); ej=[]
    for k,L in G.items():
        if len(k[1].split())<3 or re.search(r'\b(?:atun|tonyina|bonito|sardin\w*|caballa|mejillon\w*|melva|ventresca|anchoa\w*)\b|noodle|yatekomo|yakisoba',k[1]): continue
        if k[0]=='ametller': continue
        P=[r for r in L if r['fin'][0]=='nota' and r['fin'][1]['modo']=='propia']
        for i,a in enumerate(P):
            for b in P[i+1:]:
                d=abs(a['fin'][1]['n']-b['fin'][1]['n']); c['pares']+=1; c['≥8']+=d>=8; c['≥5']+=d>=5
                if d>=8: mal.append((d,a,b))
        S=[r for r in L if r['fin'][0]=='sin datos']; N=[r for r in L if r['fin'][0]=='nota' and r['fin'][1]['modo'] not in('fresco','agua','basico','corte')]
        if S and N: gana[k[0]]+=len(S); ej.append((S[0],N[0]))
    print(dict(c),'gana',sum(gana.values()),dict(gana)); mal.sort(key=lambda z:-z[0])
    for d,a,b in mal[:25]: print(d,a['src'][:3],a['id'],a['name'][:70],a['fin'][1]['n'],'|',b['id'],b['name'][:70],b['fin'][1]['n'])
    import random; random.seed(3); random.shuffle(ej)
    for a,b in ej[:60]: print('  ',a['src'][:3],a['id'],a['name'][:70],a['size'],'←',b['id'],b['name'][:60],b['size'],b['fin'][1]['n'],b['fin'][1]['modo'])
