# ¿Qué súper tiene las fichas más al día? Cuando dos o más súpers independientes dicen lo mismo, ¿cuántas veces dice otra cosa cada uno?
import pickle,collections
from final import grupos,notas_de,pesos
T,conf=pickle.load(open('final1.pkl','rb')); FU=lambda s:'eia' if s in('hiperdino','ahorramas') else s
c=collections.defaultdict(collections.Counter); trio=collections.Counter()
for r in T:
    if r['est'] not in('buena','sola') or not r.get('L'): continue
    M=[l for l in r['L'] if l[0] is True and l[1]['id']!=r['id'] and FU(l[1]['src'])!=FU(r['src'])]
    if not M: continue
    G=grupos(M); G.sort(key=lambda g:-len({FU(s['src']) for _,s in g})); g=G[0]; S={FU(s['src']) for _,s in g}
    if len(S)<2 or len(G)>1 and len({FU(s['src']) for _,s in G[1]})>=len(S): continue
    n0,n1=notas_de(r,[(True,r)],g,r['L'])
    if n0 is None or n1 is None: continue
    c[r['src']]['n']+=1; c[r['src']]['dif']+=abs(n0-n1)>=8; c[r['src']]['dif4']+=abs(n0-n1)>=4
for s,v in sorted(c.items(),key=lambda z:-z[1]['dif']/z[1]['n']): print(f"{s:12} {v['n']:5}  ≥8 puntos {100*v['dif']/v['n']:.1f}%   ≥4 {100*v['dif4']/v['n']:.1f}%")
import sys
if len(sys.argv)>1:
    f=lambda t:'/'.join('-' if t.get(k) is None else f'{t[k]:g}' for k in('kcal','gra','sat','hc','az','fib','pro','sal'))
    for r in T:
        if r['src']!=sys.argv[1] or r['est'] not in('buena','sola') or not r.get('L'): continue
        M=[l for l in r['L'] if l[0] is True and l[1]['id']!=r['id'] and FU(l[1]['src'])!=FU(r['src'])]
        if not M: continue
        G=grupos(M); G.sort(key=lambda g:-len({FU(s['src']) for _,s in g})); g=G[0]; S={FU(s['src']) for _,s in g}
        if len(S)<2 or len(G)>1 and len({FU(s['src']) for _,s in G[1]})>=len(S): continue
        n0,n1=notas_de(r,[(True,r)],g,r['L'])
        if n0 is None or n1 is None or abs(n0-n1)<8: continue
        print(r['id'],r['name'][:60],r['size'],r['est'],r['conf'],'\n   ',n0,f(r['t']),'\n   ',n1,f(g[0][1]['t']),sorted(S),g[0][1]['name'][:60])
