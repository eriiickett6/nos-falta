# La app de Nos Falta para Android y iPhone

La app es **la misma `index.html` de la web** metida dentro de una app de verdad con [Capacitor](https://capacitorjs.com).
No hay dos versiones: se cambia la web como siempre y la app se rehace con un comando.

| Qué | Dónde |
|---|---|
| Proyecto de Android (Android Studio) | `movil/android` |
| Proyecto de iPhone (Xcode, solo en Mac) | `movil/ios/App/App.xcodeproj` |
| Lo que conecta la web con el móvil (compartir, dictar, botón atrás…) | `movil/nativo.js` |
| Lo que prepara la web para meterla dentro | `movil/preparar.mjs` |
| Iconos y pantalla de carga | `movil/iconos.py` (solo si cambia el logo) |

- Identificador: `es.nosfalta.app` (no se ve en la app). **Después de publicar ya no se puede cambiar.** No depende de tener ese dominio.
- Android 8 o más nuevo. iPhone con iOS 16 o más nuevo.
- Los precios, las listas y las cuentas salen del servidor de siempre: eso no necesita versión nueva. Los cambios de `index.html` **sí**: a la app llegan con la siguiente versión.

## Sin instalar nada: lo hace GitHub

Cada vez que cambia algo (o a mano: **Actions → App móvil → Run workflow**), GitHub compila las dos, las abre en un móvil de prueba y hace capturas.
Abajo del todo de cada ejecución, en **Artifacts**:

- `Nos-Falta-Android`: el APK para instalar en un Android.
- `capturas-android` y `capturas-iphone`: cómo se ven.

## En el ordenador

Hace falta Node 24 y Android Studio (Windows sirve) o Xcode 26 (solo Mac).

```bash
cd movil
npm ci             # la primera vez
npm run android    # prepara la web y abre Android Studio
npm run ios        # prepara la web y abre Xcode (en un Mac)
```

En Android Studio o Xcode: conectar el móvil por cable y darle al botón ▶.

## Publicar

**Antes de cualquier tienda**
- [ ] Dominio propio puesto en la app (ver «Cuando haya dominio propio»).
- [ ] Nombre: en `nosfalta.com` hay otra app de lista de la compra que se llama igual (registrada el 19/12/2026) y dice que prepara las tiendas. Decidir qué se hace antes de publicar.
- [ ] `privacidad.html`: rellenar los huecos en amarillo (titular, NIF, dirección, email) y quitar Supabase y GitHub de los proveedores (ahora es el VPS de Contabo). Las dos tiendas piden esta página.
- [ ] Pasar `servidor/scripts/aplicar_2026-12-31.sh` en el VPS (si no, «Borrar mi cuenta» no funciona y las tiendas rechazan la app).
- [ ] Una cuenta de prueba con una casa ya hecha para quien revise la app.
- [ ] «Nos Falta Plus»: ahora sale como «Próximamente» con precio. Apple puede rechazar funciones a medias; si pasa, esconderlo en la app. Cuando se cobre dentro de la app, tiene que ser con el sistema de pago de Apple y de Google.

**Subir la versión**: cambiar `"version"` en `movil/package.json` (1.0.0 → 1.0.1). Android y iPhone la cogen de ahí.

### Google Play
1. Cuenta de desarrollador (25 $, una vez).
2. Crear la firma una sola vez y **guardarla en dos sitios**. Con otra firma no se puede actualizar la app sin pedírselo a Google:
   ```bash
   keytool -genkeypair -v -keystore nosfalta.jks -alias nosfalta -keyalg RSA -keysize 4096 -validity 10000
   ```
3. Poner `nosfalta.jks` en `movil/android/` y crear `movil/android/firma.properties` (ninguno de los dos se sube al repo):
   ```
   ALMACEN=nosfalta.jks
   ALIAS=nosfalta
   CLAVE=la-contraseña
   ```
4. `npm run sync && cd android && ./gradlew bundleRelease` → `android/app/build/outputs/bundle/release/app-release.aab`. Ese archivo se sube a Play Console.
5. Con una cuenta personal nueva, Google pide una prueba cerrada con **12 personas durante 14 días** antes de dejar publicar.
6. Borrado de cuentas (lo pregunta el formulario): `https://DOMINIO/privacidad.html#borrar-cuenta`

### App Store
1. Cuenta de Apple Developer (99 $ al año). Hace falta un Mac con Xcode 26 para subirla, o que lo haga GitHub (avisar a Claude cuando haya cuenta: faltan los certificados).
2. En Xcode: **App → Signing & Capabilities → Team**, elegir el equipo.
3. **Product → Archive → Distribute App**. Primero a TestFlight para probarla.
4. Apple pide declarar qué datos se guardan. Tiene que coincidir con `ios/App/App/PrivacyInfo.xcprivacy`.

## Cuando haya dominio propio
**En la app no puede salir Vibes Go en ningún sitio** (norma de Eric, 31/12). `preparar.mjs` se para si lo encuentra. Mientras no haya dominio, se invita solo con el código y la privacidad va dentro de la app.
Por dentro la app sigue hablando con el servidor en su dirección actual (no se ve en ninguna pantalla). **El dominio nuevo tiene que estar puesto antes de publicar en las tiendas**, porque las apps ya instaladas se quedan con la dirección que llevaban.

1. En el servidor: registro DNS, `server_name` de Nginx y certificado para el dominio nuevo. **No quitar el antiguo**: que siga funcionando o que redirija.
2. En `movil/package.json`:
   ```json
   "dominio": { "servidor": "https://DOMINIO", "publico": "https://DOMINIO/" }
   ```
   Con eso las invitaciones de la app vuelven a llevar enlace.
3. En la web: las direcciones de `index.html`, `privacidad.html` y `servidor/scripts/publicar_web.sh`.
4. Para que el enlace abra la app: `.well-known/assetlinks.json` (huella SHA-256 que da Play Console) y `.well-known/apple-app-site-association` (Team ID), más un `intent-filter` https con `autoVerify` en `AndroidManifest.xml` y **Associated Domains** en Xcode.

## Para IAs: lo que hay que saber
- `preparar.mjs` busca trozos exactos de `index.html` (las direcciones de las librerías). Si uno cambia, se para y dice cuál: hay que actualizarlo ahí.
- Nada de código cargado desde fuera dentro de la app: Apple y Google no lo dejan. `preparar.mjs` lo comprueba.
- En `index.html`, `window.NF_NATIVA` solo existe dentro de la app. Usarlo lo mínimo; mejor adaptar `nativo.js`.
- Enlaces que se mandan a otros: `WEB_URL`, nunca `location.origin` (en la app es `https://localhost`). En la app puede estar vacío: hay que preverlo (`url?…:…`).
- `android/app/src/main/assets/public` y `ios/App/App/public` se generan: no editarlos.
- Maven Central frena si se le pide mucho de golpe (429): `./gradlew … --max-workers=1` y repetir.
