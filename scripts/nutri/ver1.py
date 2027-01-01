# Todo lo que se sabe de unas fichas y cómo ha salido su nota:  ver1.py id id id…
import pickle,sys
F,_=pickle.load(open('final.pkl','rb')); D={r['id']:r for r in F}
for i in map(int,sys.argv[1:]):
    r=D[i]; print('\n##',i,r['src'],r['name'],'|',r['size'],'|',r['cat'],'|',r['fin'][0],r['fin'][1] if r['fin'][0]!='nota' else '')
    if r['fin'][0]!='nota': print('   ',r.get('est'),r.get('modoF'),(r.get('ing') or '')[:200],r.get('t')); continue
    f=r['fin'][1]; x=f['x'] or {}
    print('  ',f['n'],f['tipo'],'modo',f['modo'],'de',f['de'],f['src'],'base',f['base'],'unif' if f.get('unif') else '','fibest',f.get('fibest'),f.get('fibm'),f.get('fibde')); print('   t',{k:v for k,v in f['t'].items() if v is not None}); print('   x',{k:v for k,v in x.items() if k not in('ad',)}); print('   ad',f['ad'],'up',f['up'],'| ing',('(ocr) ' if f['ocr'] else '')+(f['ing'] or '-')[:420])
