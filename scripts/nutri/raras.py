# Fichas con algún número raro para lo que son y que aún no se han mirado a ojo (se quedan sin nota). Si están bien, "ok" en manual.json
import pickle,json
MAN=json.load(open('manual.json')); T=pickle.load(open('final.pkl','rb'))[0]; A={r['id']:r for r in pickle.load(open('res.pkl','rb'))[0]}
L=[r for r in T if r.get('est')=='rara' and str(r['id']) not in MAN]; print(len(L))
for r in L:
    a=A[r['id']]; print('\n',r['id'],r['src'],r['name'],'|',r['cat'],'| saldría',a['x'].get('n'),a['x'].get('tipo'),'| avisos',a['al'],a['raro']); print('  ',{k:v for k,v in a['t'].items() if v is not None}); print('  ',(a['ing'] or '')[:220])
