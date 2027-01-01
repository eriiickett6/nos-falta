# Parejas entre súpers que aún no se han mirado a ojo:  ver_par.py [a] [b]
import pickle,json,sys
F,_=pickle.load(open('final.pkl','rb')); PAR=json.load(open('pares.json')); D={r['id']:r for r in F}
L=[r for r in F if r['fin'][0]=='nota' and r['fin'][1]['modo']=='pareja' and str(r['id']) not in PAR]; L.sort(key=lambda r:(r['cat'] or '',r['name']))
a,b=map(int,(sys.argv[1:]+[0,400])[:2]) if len(sys.argv)>2 else (0,400)
for r in L[a:b]:
    d=D[r['fin'][1]['de']]; print(r['id'],r['src'][:3],'|',r['name'][:86],'|',r['size'],'←',d['id'],d['src'][:3],d['name'][:76],'|',d['size'],r['fin'][1]['n'])
