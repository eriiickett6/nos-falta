# Cómo se generan las notas nutricionales

Qué son y qué formato tienen: `nutri/LEEME.md`. Aquí, cómo se calculan y cómo se ponen al día. Nada de esta carpeta se publica en la web.

**Regla de Eric: que no falle en nada. Si no se puede confirmar que la tabla es de ese producto exacto, el producto se queda sin nota.**

## Poner al día (productos nuevos)

Hace falta Python 3 con `numpy`, `scipy` y `requests`. Todo se ejecuta dentro de `trabajo/`, que no se sube al repo.

```bash
cd scripts/nutri && python3 prepara.py && cd trabajo
python3 ../catalogo.py                 # baja nuestro catálogo (nuestra API, solo lectura)
for s in dia gadis condis ametller veritas spargc bonarea lasirena; do python3 ../lee.py $s .8; done   # solo abre las fichas nuevas o que han cambiado de nombre
python3 ../condis27.py                 # Condis: ingredientes largos que la web guarda aparte
python3 ../ocado_lee.py                # Alcampo y Bonpreu: lo que ha ido guardando el lector del servidor (no abre sus webs)
python3 ../merca.py                    # Mercadona: conjunto de datos abierto (datania)
python3 ../pool.py                     # junta lo nuevo con lo guardado
python3 ../resuelve.py                 # qué tablas son buenas, quién confirma a quién (4 min)
python3 ../final.py                    # nota de cada producto (5 min)
python3 ../salida.py                   # escribe nutri/*.json
python3 ../guarda.py                   # guarda lo leído en datos/ para la próxima vez
```

Después: pasar las comprobaciones de abajo, cambiar `NT_V` en `index.html` y publicar. Si un súper responde 202, 403, 429 o 503, el lector para solo: **no insistir** (AGENTS.md §2). **Alcampo y Bonpreu** sí publican ingredientes y tabla, pero frenan a los robots rápidos: no usar `lee.py` con ellos. Los lee `catalog-ocado` en el servidor, dentro de su cupo de siempre, y los guarda en `c_nutri_raw`. Froiz (403), Aldi, Lidl y Clarel no se leen: cortan a los robots o no publican la tabla en texto. **Yuka tampoco:** sus condiciones prohíben recoger sus datos con programas y usarlos con ánimo de lucro.

Las recetas cambian. Una vez al año conviene releerlo todo: `lee.py <súper> .8 --todo`.

### Etiquetas en foto (HiperDino, Ahorramas y Mercadona)

Es lo más lento y solo hace falta si hay muchos productos nuevos de esos súpers. Necesita también `opencv-python`, `rapidocr-onnxruntime`, `pytesseract` y Tesseract en español.

```bash
python3 ../eia.py hiperdino .6; python3 ../eia.py ahorramas .8     # bajan la segunda foto, que es la etiqueta
python3 ../eia_lee.py 0 1                                          # la leen dos motores
python3 ../eia3.py .6 && python3 ../eia_lee3.py 0 1                # HiperDino: a veces la tabla está en la tercera foto
python3 ../segunda.py 'eial_{}.jsonl' eia_hiperdino,eia_ahorramas seg_eial.jsonl
python3 ../segunda.py 'eial3_{}.jsonl' eia_hiperdino3 seg_eial3.jsonl
python3 ../fechas.py; python3 ../fechas3.py; python3 ../fecha_etq.py   # fecha de cada etiqueta: las viejas no valen igual
python3 ../merca_etq.py 0 1                                        # Mercadona
```

### Open Food Facts (opcional)

Solo confirma, nunca es la única fuente: con el mismo código de barras falla 8 puntos o más en un 15 % de los casos. Lo que confirmó la última vez está guardado (`co` en `datos/tablas.jsonl.gz`). Para repetirlo: `curl -L https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz | python3 ../off.py && python3 ../offsub.py` antes de `pool.py`. Sus tablas no se suben al repo. Sí un recuento de palabras de marca sacado de ahí, `datos/marcas_off.json`: © colaboradores de Open Food Facts, licencia ODbL 1.0.

Los valores medios de los frescos (`datos/ref/usda.json`) son de USDA FoodData Central, de dominio público.

## Comprobaciones antes de publicar

| Programa | Qué mira |
|---|---|
| `cambios.py final_ant.pkl final.pkl 3` | Qué notas han cambiado desde la última vez (guardar antes una copia de `final.pkl`) |
| `ver_par.py` | Parejas nuevas entre súpers sin mirar. Se decide a ojo y se apunta en `datos/pares.json` |
| `misma_tabla.py 4` | Fichas con la misma tabla y nota distinta: hay un tipo o unos ingredientes mal |
| `coherencia.py` | Mismo nombre y marca con notas distintas |
| `extremos.py 40`, `uno.py 9` | Notas que se salen de lo normal para lo que es el producto |
| `racion.py`, `fibrara.py 5`, `fibmax.py` | Tablas por ración que se hacen pasar por 100 g y fibras imposibles |
| `ing_tabla.py`, `copiada.py`, `contra_off.py` | Tabla e ingredientes que no son del mismo producto: el súper copió la tabla de otro |
| `raras.py` | Fichas con un número raro para lo que son. Se quedan sin nota hasta que alguien las mire y ponga `"ok"` |
| `recortes.py` | Recorta la tabla de las etiquetas que el lector no entendió, para leerlas a ojo (van en `datos/leidas.json`) |
| `sd.py` | Cobertura por súper |
| `vivo.py <semilla> 30` | Vuelve a abrir una muestra de fichas reales y comprueba que los números están ahí |
| `ver1.py <ids>` | Todo lo que se sabe de un producto |

### Correcciones a mano (`datos/`)

`manual.json`, por id de producto:

| Valor | Qué hace |
|---|---|
| `"ok"` | Mirada: la tabla es buena aunque el programa dude |
| `"no"` | La tabla no vale |
| `{"sal": 0.1}`, `{"tipo": "general"}`, `{"ing": "…"}` | Valor, tipo o ingredientes corregidos mirando el envase |
| `"<id>x": "x"` | No usar la tabla de otra ficha |
| `"<id>x": "nada"` | Además, tampoco el valor medio |

`pares.json`: `"<id>": "123"` el mismo producto es el 123 (`"123!"` solo ese, `"no:1,2"` esos no, `"no"` ninguno por parecido). `leidas.json`: tablas leídas a ojo en la foto de la etiqueta.

Desde dónde hay que volver a ejecutar: `pares.json`, desde `final.py`. `manual.json`, desde `resuelve.py`. `leidas.json`, desde `pool.py`.

## Qué hace cada pieza

1. **Leer**: `lee.py`, `merca.py`, `eia*.py`, `merca_etq.py`. `tabla.py` y `etq.py` entienden los formatos de cada súper. `elige.py` comprueba que las calorías salen de los nutrientes (9 por grasa, 4 por hidratos y proteína, 2 por fibra).
2. **Qué es**: `tipo.py` (bebida, queso, grasa o fruto seco, carne roja, general, o sin nota) e `ingred.py` (cuánta fruta, verdura y legumbre lleva y qué aditivos).
3. **¿Es el mismo producto?**: `clave.py` saca las palabras que distinguen un producto. `reglas.py`, `filtro.py`, `choque.py` y `pareja.py` deciden si dos fichas son lo mismo.
4. **Decidir**: `resuelve.py` y `final.py`. Orden: tabla propia, el mismo producto en otro súper, el mismo en otro tamaño, valor medio (solo frescos y alimentos de un ingrediente: `frescos.py`, `cortes.py`, `estandar.py`, `unofib.py`).
5. **Nota**: `puntos.py` (la fórmula) y `calcula.py`.

## Errores medidos (01/01/2027)

- **Fichas reales reabiertas** (`vivo.py`, dos muestras): 464. Ningún número equivocado. En 452 están todos los números en la página. Las otras 12 son redondeos o un dato que esa ficha no trae (casi siempre la fibra) y que sí trae el mismo producto en otro súper.
- **Mismo producto en otro súper**: la nota falla 8 puntos o más en el 1 % si lo confirman tres súpers y en el 4 % si solo hay uno. Casi siempre es la receta, que cambió en uno de ellos.
- **Mismo producto en otro tamaño**: 4 %.
- **Etiquetas de antes de 2024** en los productos en que se aceptan: 2 %.
- Se han mirado a ojo más de 6.000 fichas y parejas: todas las parejas con palabras distintas, los frescos, las notas extremas y todo lo que marcan los programas de arriba.
