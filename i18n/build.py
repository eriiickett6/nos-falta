# Genera i18n.js (lo que carga la app) a partir de las fuentes de i18n/fuentes/*.py.
# Uso: python3 i18n/build.py   (desde la carpeta del proyecto)
import json, importlib.util, os, sys
sys.dont_write_bytecode = True
B = os.path.dirname(os.path.abspath(__file__))
def load(p, name):
    spec = importlib.util.spec_from_file_location(name + p, os.path.join(B, 'fuentes', p)); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return getattr(m, name)
ui = {}
for f in ['ui1.py', 'ui2.py', 'ui3.py', 'ui4.py', 'ui5.py', 'cats.py', 'priv.py']:
    for k, v in load(f, 'T').items(): ui[k] = list(v)
es = {k: list(v) for k, v in load('glos_es.py', 'G').items()}; es['para'] = ['per a', '', 'para', 'for']
ca = load('glos_ca.py', 'C')
json.dump(ui, open(os.path.join(B, 'ui.json'), 'w'), ensure_ascii=False, indent=0)
json.dump({'es': es, 'ca': ca}, open(os.path.join(B, 'glosario.json'), 'w'), ensure_ascii=False, indent=0)
data = 'window.NF_I18N_DATA=' + json.dumps({'ui': ui, 'es': es, 'ca': ca}, ensure_ascii=False, separators=(',', ':')) + ';\n'
open(os.path.join(B, '..', 'i18n.js'), 'w').write('/* Generado por i18n/build.py: no editar a mano. */\n' + data + open(os.path.join(B, 'runtime.js')).read())
print('i18n.js:', len(ui), 'textos,', len(es), 'palabras es,', len(ca), 'palabras ca')
