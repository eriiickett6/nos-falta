# Nota nutricional (1-100)

Al abrir la ficha de un producto sale una pastilla junto al precio («71 · Buena»). Al tocarla se abren los valores, los aditivos y una alternativa mejor si la hay. **En el catálogo no sale nada** (lo pidió Eric).

Este texto no se publica. Sí se publican los `0.json` … `255.json` de esta carpeta: los copia `servidor/scripts/publicar_web.sh` con el resto de la web. No hay nada en la base de datos ni en el servidor.

## Formato

`nutri/<id % 256>.json` → `{ "id de c_items": [ … ] }`

| Posición | Qué es |
|---|---|
| 0 | Nota, de 1 a 100 |
| 1 | En qué van los valores: 0 = por 100 g · 1 = por 100 ml · 2 = no se sabe si g o ml · 3 = por 100 ml ya preparado (sopas de sobre, pastillas de caldo). **+4 si es una bebida**: sus límites de bajo, medio y alto son otros |
| 2 a 7 | kcal, azúcar, grasa saturada, sal, fibra, proteína (`null` = la etiqueta no lo dice, o ese número no cuadra con los demás y no se enseña) |
| 8 | Número de aditivos (`null` = no tenemos la lista de ingredientes en texto) |
| 9 | 1 = ultraprocesado, 0 = no, `null` = no se sabe |
| 10 | De dónde sale: `f` ficha del propio súper · `e` etiqueta del propio súper · `r` valor medio (fresco o de un solo ingrediente) · `w` agua · `o` el mismo producto en otro tamaño · `dia`, `gadis`… el mismo producto en ese súper |
| 11 | Ids de productos parecidos con mejor nota (la app comprueba el precio en vivo antes de enseñarlos) |
| 12 | Huella del nombre que tenía el producto al comprobarlo. Si el súper cambia el nombre, la app no enseña la nota: puede ser otro producto |

Si un producto no está, la ficha no enseña nada. **Al regenerar los datos hay que cambiar `NT_V` en `index.html`.**

## Cómo se calcula

- Fórmula pública de 2023 de los nutrientes por 100 g (energía, azúcar, saturada y sal restan; fibra, proteína y fruta, verdura o legumbre suman), con sus tablas para bebidas, quesos, grasas y frutos secos y carne roja. En vez de letras damos una nota continua de 1 a 100. Está en `scripts/nutri/puntos.py`.
- Niveles: 80 Muy buena · 60 Buena · 40 Regular · 20 Floja · menos, Muy floja. El agua mineral es 100.
- Los **aditivos se enseñan, pero no restan**: no hay una escala científica acordada para puntuarlos.
- No usar los nombres ni los logos de Nutri-Score ni de Yuka: son marcas registradas.
- **No llevan nota**: alcohol, alimentación infantil, complementos y polvos para diluir, especias, sal, vinagre, café e infusiones, chicles, levadura, edulcorantes y algas secas.

## Cuándo NO se pone nota (mejor nada que un dato malo)

1. La tabla no cuadra (las calorías no salen de sus nutrientes), falta la sal, la saturada o el azúcar, o va por ración o en polvo sin preparar. Excepción: si la nota sale igual (4 puntos como mucho) con cualquier valor posible del número malo o que falta, se da la nota y ese número no se enseña (`rango.py`).
2. El producto no tiene ficha legible y no encontramos **el mismo** en otro súper: misma marca, mismas palabras que lo distinguen y mismo tamaño (`filtro.py`, `choque.py`), o emparejado a ojo (`datos/pares.json`).
3. Dos súpers dan valores distintos (8 puntos o más) y no se sabe cuál es el bueno.
4. La etiqueta es **antigua**. HiperDino y Ahorramas publican láminas de etiqueta que a veces son de 2017. Medido: antes de 2024 fallan el 16 % en refrescos, galletas, pan o patatas y el 2 % en quesos, legumbres o chocolate. En las primeras, sin otro súper que lo confirme, no hay nota (`fecha_etq.py`).
5. Faltan los ingredientes y pueden cambiar la nota: refrescos que quizá llevan edulcorante, purés, ketchup y salsas de tomate.
6. El súper le ha cambiado el nombre (la app compara la huella).

Open Food Facts solo se usa para confirmar, nunca como única fuente.

## Súpers donde falta mucho

Alcampo y Bonpreu sí publican la tabla, pero hay que leerlos muy despacio: desde el 01/01/2027 `catalog-ocado` la guarda poco a poco y las notas salen al recalcular. Froiz, Aldi, Lidl y Clarel no publican la tabla en texto o cortan a los robots (AGENTS.md §2). Ahí solo tienen nota los productos que también vende otro súper, los frescos y los básicos. **No subir la velocidad de los lectores por esto.** HiperDino y Ahorramas solo la publican en foto: quedan sin nota las que no se leen bien y las antiguas. Primaprix aún no está.

Cobertura el 01/01/2027, sobre los productos que pueden llevar nota (`sd.py`): Mercadona 94 %, Dia 91, Veritas 89, bonÀrea 87, La Sirena 85, Ametller 78, SPAR 77, Gadis 76, Condis 74, HiperDino 59, Ahorramas 50, Froiz 44, Clarel 34, Bonpreu 32, Alcampo 27, Aldi 8 y Lidl 7. En total, 39.935 productos.

## Actualizar los datos

Está en `scripts/nutri/README.md`. Los productos nuevos no tienen nota hasta que se repita.

## Avisos de la gente

«Este dato está mal» guarda un aviso en `price_reports` con el texto `[Nutrición 71] …`. Si tienen razón, se apunta la corrección en `scripts/nutri/datos/manual.json` y se regenera.
