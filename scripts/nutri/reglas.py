# Emparejado ESTRICTO: mismo producto solo si marca, variedad y tamaño encajan y las fuentes coinciden en la tabla.
from pareja import *
# palabras de categoría o de relleno que unas webs ponen y otras no (no cambian el producto)
CATEG={raiz(w) for w in '''galleta galletas cereal cereales refresco refrescos yogur yogures yogurt iogurt pan panes chocolate_ bombon bombones caramelo_ caramelos salsa pasta queso leche_ postre postres helado helados pizza pizzas snack snacks aperitivo aperitivos patatas_ conserva conservas infusion te_ cafe_ zumo nectar_ agua tableta tabletas chocolatina golosina golosinas gominola gominolas
bebida bebidas lata latas embutido embutidos bolleria bizcocho_ sopa crema_ caldo_ plato platos preparado alimenticio alimenticia vegetal_ vegetales_ producto lacteo lactea fermentada molde rebanada tarrina natural_ humedo pieza grande grandes pequeno pequena mediano mediana media entero_ surtido variado variados variedad horneado horneadas horneada tostado_ tostada_ crujiente crujientes fritas frita frito fritos aceite_ virgen_ extra_ cocido_ cocida_ cocidas_ sin_ gluten_ singluten limpio limpia limpias pelado peladas_ curado_ iberico_ raza parrilla barbacoa_ sarten plancha asar freir hornear recien troceado troceada dado tira tiras filete filetes lomo_ solomillo_ centro trozo trozos medallon medallones porciones vacio envuelto individual individuales practico formato botellita minibotella plastic vidrio mg ml omega_ vitamina_ vitaminas_ calcio_ fibra_ hierro energia energetica energetico deportiva isotonica gaseosa_ carbonica carbonico burbujas bajo baja bajas alta altas fuente ricas rico rica contenido reducido_ grasa_ grasas_ 100% uht temperatura ambiente esterilizada pasteurizada pasteurizado homogeneizada fresca_ cosecha seleccionado seleccionada seleccionados primera primer dulces_ salado_ salados_ salada_ saladas_ lisas_ onduladas_ sabor aroma toque base partir elaborado hecho hecha tradicional artesano_ artesana_ especial original clasico clasica autentico autentica nuevo nueva real_ gran maxi_ xl_ mini_ familiar big_ pocket kids_ doble_ triple_ super rellena_ relleno_ rellenos_ rellenas_ bañada_ cobertura_ trocitos virutas pepitas_ delicioso cremoso_ cremosa_ suave_ intenso_ intensa_ fuerte_ facil abre abrefacil bocabajo dosificador antigoteo tapon rosca spray_ grano_ molido_ entera_ hoja hojas ramas troceadas finos extrafino_ redondo_ largo_ bomba_ aromatico_'''.split() if not w.endswith('_')}|NEUR
def es_neutra(w,cat=None): return w in CATEG
class Casa:
    def __init__(s,R,MK,EST,min_k=2):
        s.B=Banco(R,MK); s.R=R; s.MK=MK; s.EST=EST
    def mk(s,k): return {w for w in k if s.MK.get(w,0)>=.5}
    def decide(s,p,ix,cos,prohibe=None):
        """devuelve (nivel, grupo, motivo). nivel 3 = varias fuentes, 2 = una tienda con clave idéntica, 1 = solo una fuente, 0 = nada"""
        k=p['k']; mp=s.mk(k); 
        if not mp: return 0,None,'sin marca'
        mpm=mp-MADRE or mp; L=[]
        for j,c in zip(ix,cos):
            r=s.R[j]
            if prohibe and prohibe(r): continue
            l=r['k']; mr=s.mk(l); com=mpm&l
            if not com: continue
            # marca del otro que yo no tengo (y no es la casa madre) → otra marca o submarca
            if any(w not in k and w not in MADRE and s.MK[w]>=.6 for w in mr-mp): sub=1
            else: sub=0
            if any(w not in l and w not in MADRE for w in mpm): sub+=1
            q=misma_cant(p['q'],r['q'])
            L.append((float(c),r,sub,q))
        if not L: return 0,None,'sin candidatos de la marca'
        # grupos con la misma tabla
        G=[]
        for c,r,sub,q in sorted(L,key=lambda x:-x[0]):
            for g in G:
                if dif(g[0][1]['t'],r['t'])==0: g.append((c,r,sub,q)); break
            else: G.append([(c,r,sub,q)])
        def vale(g):
            """¿el grupo explica todas mis palabras y no exige ninguna que yo no tenga?"""
            H=[x for x in g if x[2]==0]
            if not H: return None
            un=set().union(*[x[1]['k'] for x in H]); 
            a={w for w in k-un if not es_neutra(w)}
            if a: return None
            # registros «limpios»: sin palabras propias que yo no tenga
            lim=[x for x in H if not {w for w in x[1]['k']-k if not es_neutra(w)}]
            if not lim: return None
            return lim
        V=[(g,v) for g in G for v in [vale(g)] if v]
        if not V: return 0,None,'ninguno encaja'
        # ambigüedad: otra tabla claramente distinta que también encaja
        def fuentes(v): return {x[1]['src'] if x[1]['src']!='off' else 'off' for x in v if x[3] is not False}
        def fuerza(g,v):
            f=fuentes(v); ti=len([z for z in f if z!='off']); of=len([x for x in v if x[1]['src']=='off' and x[3] is not False])
            ex=any(x[3] is True for x in v); return (ti*2+min(of,3)+(1 if ex else 0),max(x[0] for x in v))
        V.sort(key=lambda z:fuerza(*z),reverse=True); g,v=V[0]; f0=fuerza(g,v)
        if f0[0]<=0: return 0,None,'solo de otro tamaño'
        riv=[(gg,vv) for gg,vv in V[1:] if dif(gg[0][1]['t'],g[0][1]['t'])==2]
        if riv and fuerza(*riv[0])[0]>=max(1,f0[0]*.34): return 0,(g,v,riv[0]),'dos tablas posibles'
        f=fuentes(v); ti=[z for z in f if z!='off']; of=[x for x in v if x[1]['src']=='off' and x[3] is not False]; ex=any(x[3] is True for x in v)
        n=len(ti)+len(of)
        if n>=2 and (ti or ex): return 3,(g,v,None),f'{len(ti)} súpers + {len(of)} OFF'
        exacta=any(not((x[1]['k']^k)-NEUR) and x[3] is True for x in v)
        if ti and exacta: return 2,(g,v,None),'un súper, nombre y tamaño idénticos'
        if n>=2: return 2.5,(g,v,None),'varias fichas de OFF'
        return 1,(g,v,None),'una sola fuente'
