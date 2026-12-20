# Vídeo de presentación

Graba `memoria/nos-falta-video.mp4` (vertical 1080×1920, ~80 s): Inicio, ahorro, ofertas, lista, búsqueda, comparar, catálogo y casa/gastos.

No necesita el VPS: la app se abre en local (`?demo`) y Playwright contesta a las llamadas de la base con datos de ejemplo (`mock.js`, casa «Piso de Gràcia», productos inventados con emojis en vez de fotos).

```sh
cd scripts/video
npm pack @supabase/supabase-js@2.45.4 && tar xzf supabase-supabase-js-2.45.4.tgz && cp package/dist/umd/supabase.js .
node grabar.js            # deja los cuadros en raw/ y la lista frames.txt
ffmpeg -f concat -safe 0 -i frames.txt -vf "scale=-2:1920:flags=lanczos,pad=1080:1920:(ow-iw)/2:0:color=0x0f3d2c,fps=30,format=yuv420p" \
  -c:v libx264 -crf 20 -movflags +faststart -an ../../memoria/nos-falta-video.mp4
```

Para cambiar el guion (rótulos, orden, tiempos) se edita `grabar.js`.

Se graba con el screencast de Chrome (CDP) a 780×1688 (2×). No uses `recordVideo` de Playwright: con `deviceScaleFactor: 2` solo graba un cuarto de la pantalla y el resto sale gris.
