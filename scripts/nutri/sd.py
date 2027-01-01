# Cobertura: cuántos productos tienen nota, cuántos no llevan y cuántos no tienen datos, por súper y por categoría
import pickle,collections,sys
T,conf=pickle.load(open('final.pkl','rb'))
c=collections.Counter(); tot=collections.Counter(); ex=collections.Counter()
for r in T:
    tot[r['src']]+=1; c[(r['src'],r['fin'][0])]+=1
S=sorted(tot,key=lambda s:-tot[s])
print('super total nota exento sindatos conflicto otros %nota sobre comida no exenta')
for s in S:
    n=c[(s,'nota')]; e=c[(s,'exento')]; d=c[(s,'sin datos')]; k=c[(s,'conflicto')]; o=tot[s]-n-e-d-k
    print(f"{s:12} {tot[s]:6} {n:6} {e:5} {d:6} {k:4} {o:4}  {100*n/max(1,tot[s]-e):.0f}%")
cc=collections.Counter((str(r['cat']).split('.')[0]) for r in T if r['fin'][0]=='sin datos'); tt=collections.Counter((str(r['cat']).split('.')[0]) for r in T)
print([(k,v,tt[k]) for k,v in cc.most_common(40)])
cc=collections.Counter(str(r['cat']) for r in T if r['fin'][0]=='sin datos'); tt=collections.Counter(str(r['cat']) for r in T)
print([(k,v,tt[k]) for k,v in cc.most_common(90)])
