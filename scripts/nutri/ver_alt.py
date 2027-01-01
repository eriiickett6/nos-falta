# Muestra al azar de las alternativas «con mejor nota» que se van a proponer
import pickle,random,sys
from base import C
N=pickle.load(open('salida.pkl','rb')); random.seed(int(sys.argv[1]))
A=[i for i,v in N.items() if v[11]]; print(len(A))
for i in random.sample(A,int(sys.argv[2])):
    v=N[i]; print(f"{v[0]:3} {C[i]['name'][:52]} [{C[i]['store'][:4]} {C[i]['unit_price']}] →",' | '.join(f"{N[a][0]} {C[a]['name'][:42]} {C[a]['unit_price']}" for a in v[11][:3]))
