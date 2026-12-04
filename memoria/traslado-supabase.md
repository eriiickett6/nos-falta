# Traslado de Supabase al Lenovo

La web de Nos Falta ya se sirve desde el Lenovo. Desde el navegador sigue usando dos proyectos gestionados de Supabase. Se ensayará la restauración en privado antes de cambiar las direcciones que usa la web.

| Proyecto | Qué hay que conservar |
|---|---|
| App | Cuentas, casas, listas, compras, gastos, despensa y zona. Políticas de acceso y funciones que utiliza la web. |
| Catálogo | Productos y sus identificadores, precios, historial, ofertas, comparaciones y vistas de búsqueda. Funciones Edge y trabajos que actualizan los datos. Mantener los identificadores es importante porque la app los guarda en listas y seguimientos. |

## 1. Copias de origen · Claude

- Sacar por separado los roles, el esquema y los datos de cada proyecto con la [guía de restauración de Supabase](https://supabase.com/docs/guides/self-hosting/restore-from-platform). Anotar fecha, versión de PostgreSQL, extensiones y tamaño de cada proyecto y de su copia. Verificar los archivos y que incluyen lo necesario de Auth, los roles, permisos, políticas y las publicaciones de Realtime que use la web.
- Inventariar la configuración de Auth (métodos de inicio de sesión, correo, redirecciones y plantillas), los objetos de Storage si los hay, las versiones de las funciones Edge y los trabajos programados. Los objetos de Storage se [copian por separado](https://supabase.com/docs/guides/self-hosting/copy-storage-from-platform). Para el catálogo, incluir los horarios de `pg_cron`, las llamadas de `ops.call_fn` y la configuración que usan las funciones, con nombres de secretos solamente en el inventario.
- Dejar en el tablón el resultado, el tamaño, las versiones y lo que falte. Eric custodia las exportaciones cifradas y decide con Claude la entrega privada al Supabase de destino y la retirada de las copias temporales. Las copias, los datos personales y las credenciales se quedan fuera del repositorio y del chat. En el ensayo de la app se usan cuentas y casas ficticias.

## 2. Restauración privada · Codex y Claude

La VM se creó con 2 GB de RAM. La última medición disponible del Lenovo mostraba 7,6 GiB de RAM total. Supabase [indica 4 GB de RAM, dos núcleos y 40 GB de SSD como mínimo](https://supabase.com/docs/guides/self-hosting/docker#system-requirements) para una instalación completa. Antes de instalar, medir la RAM disponible y el espacio en el anfitrión y en la VM. Si hay margen para los servicios existentes, dimensionar una instancia de ensayo y restaurar un proyecto cada vez. La decisión de cómo ejecutar ambos a la vez se toma con el consumo y tiempos medidos.

1. Preparar una versión de PostgreSQL y extensiones compatibles con la copia. Mantener el acceso a la instancia de ensayo por túnel SSH. PostgreSQL y el panel de administración quedan en la red privada.
2. Restaurar en una base vacía. Mantener las tareas programadas desactivadas desde el arranque del destino y limitar su salida de red durante el ensayo. Revisar funciones, disparadores y destinos de webhooks antes de permitir que el clon envíe correos, haga importaciones o invoque servicios de fuera.
3. Comparar objetos, recuentos y tiempos de respuesta. Probar con dos cuentas de ensayo el registro o inicio de sesión, la invitación a una casa, la lista compartida, la recuperación de una compra hecha sin conexión y los gastos. Verificar con una tercera cuenta que no puede leer ni cambiar datos de esa casa.
4. Probar catálogo, búsqueda, atributos de productos en listas, comparador, historial, ofertas y «solo en tienda». Comprobar `c_list2`, `c_item`, `c_hist` y `search_groups` como visitante. Validar las funciones y el refresco de vistas por separado antes de activar la programación del catálogo.

## 3. Cambio de producción · Eric y Claude

Con ambas pruebas superadas y capacidad confirmada, acordar una ventana que contemple las escrituras y las colas sin conexión. Durante esa ventana, pausar las escrituras en el origen y sacar la copia final, o aplicar un mecanismo de sincronización ya ensayado. Validar los datos del destino, configurar Auth con los dominios públicos y cambiar las dos direcciones y sus claves públicas en la web. Comprobar la actualización de la PWA en clientes ya instalados y confirmar desde fuera que funcionan inicio de sesión, lista y catálogo.

Conservar los proyectos gestionados durante la transición. Si hay que volver a ellos después de aceptar escrituras en el Lenovo, conciliar primero los cambios que entraron allí. Antes de reactivar la actualización de precios, confirmar que solo una instalación programa cada lector y mantener las pausas y reglas de robots.txt de `AGENTS.md`.
