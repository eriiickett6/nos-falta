# Copia completa de Open Food Facts → solo columnas útiles y solo productos con tabla nutricional (todos los países)
import sys,csv,gzip,json
csv.field_size_limit(10**9)
f=gzip.open(sys.stdin.buffer,'rt',encoding='utf8',errors='replace',newline='')
r=csv.reader(f,delimiter='\t',quoting=csv.QUOTE_NONE); H=next(r); json.dump(H,open('cols.json','w'))
want=['code','last_modified_datetime','last_image_datetime','product_name','generic_name','quantity','product_quantity','serving_size','brands','brands_tags','categories_tags','labels_tags','countries_tags','ingredients_text','additives_n','additives_tags','nutriscore_score','nutriscore_grade','nova_group','food_groups_en','main_category','completeness','no_nutrition_data','data_quality_errors_tags','energy-kj_100g','energy-kcal_100g','energy_100g','fat_100g','saturated-fat_100g','carbohydrates_100g','sugars_100g','fiber_100g','proteins_100g','salt_100g','sodium_100g','added-sugars_100g','polyols_100g','alcohol_100g','fruits-vegetables-nuts_100g','fruits-vegetables-nuts-estimate_100g','stores','unique_scans_n','states_tags']
ix=[(w,H.index(w)) for w in want if w in H]; print('faltan',[w for w in want if w not in H],file=sys.stderr)
ci=H.index('countries_tags'); need=[H.index(x) for x in('fat_100g','sugars_100g','proteins_100g')]
n=k=0
with gzip.open('off_todo.jsonl.gz','wt',encoding='utf8',compresslevel=3) as o:
    for row in r:
        n+=1
        if len(row)<=max(need): continue
        es='en:spain' in row[ci]
        if not es and not all(row[i] for i in need): continue
        k+=1; o.write(json.dumps({w:row[i] for w,i in ix if i<len(row) and row[i]},ensure_ascii=False)+'\n')
        if n%500000==0: print(n,k,file=sys.stderr,flush=True)
print('FIN',n,k,file=sys.stderr)
