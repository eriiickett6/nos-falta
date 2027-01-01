# Leer el trozo guardado de Open Food Facts
import json
def f(r,k):
    try: return float(r[k])
    except Exception: return None
def valores(r):
    """tabla de Open Food Facts en nuestro formato"""
    v=dict(kj=f(r,'energy-kj_100g'),kcal=f(r,'energy-kcal_100g'),gra=f(r,'fat_100g'),sat=f(r,'saturated-fat_100g'),hc=f(r,'carbohydrates_100g'),az=f(r,'sugars_100g'),fib=f(r,'fiber_100g'),pro=f(r,'proteins_100g'),sal=f(r,'salt_100g'))
    if v['kj'] is None and v['kcal'] is None and f(r,'energy_100g') is not None: v['kj']=f(r,'energy_100g')
    if v['sal'] is None and f(r,'sodium_100g') is not None: v['sal']=round(2.5*f(r,'sodium_100g'),4)
    return v
def carga(path='off_sub.jsonl'):
    O={}
    for l in open(path):
        r=json.loads(l); O[r['code'].lstrip('0')]=r
    return O
