# Monitor de precios y stock para tiendas Shopify

Script en Python que lee el catálogo público de una o varias tiendas Shopify, guarda un historial diario y avisa qué cambió respecto a la corrida anterior: productos nuevos, productos eliminados, cambios de precio y cambios de disponibilidad.

## Qué hace

1. Lee las tiendas desde `tiendas.csv`.
2. Para cada tienda pide `https://<dominio>/products.json` de a 250 productos por página, hasta agotar el catálogo.
3. Arma una fila por variante (por ejemplo, cada talla de un zapato) con tienda, moneda, producto, variante, precio, disponibilidad, link e id.
4. Agrega la corrida de hoy a `historial.csv`, sin repetir filas del mismo día.
5. Compara hoy contra la última fecha anterior que haya en el historial:
   - **Nuevos y eliminados:** por producto (el link).
   - **Cambios de precio y de disponibilidad:** por variante (el id).
6. Deja un reporte en Excel y una línea en la bitácora.

Si una tienda falla (no existe, no responde, cambió su formato), el script la anota en `fallaron` y sigue con las demás.

## Requisitos

- Python 3.12 o similar
- Paquetes: `requests`, `pandas`, `openpyxl`, `matplotlib`

```
pip install requests pandas openpyxl matplotlib
```

## Cómo se usa

1. Creá un archivo `tiendas.csv` en la misma carpeta que el script, con estas tres columnas. El dominio va **sin** `https://`:

   ```
   nombre,dominio,moneda
   allbirds,www.allbirds.com,USD
   kulala,www.kulalaliving.com.au,AUD
   ```

   La moneda no viene en el JSON de Shopify, por eso se anota a mano comparando con el precio de la página.

2. Corré el script:

   ```
   python monitor_precios.py
   ```

La primera corrida no tiene con qué comparar, así que todos los cambios salen en 0. La comparación empieza a ser útil desde el segundo día.

Está pensado para correrse una vez al día. Se puede programar con el Programador de tareas de Windows.

## Qué archivos genera

Todos quedan en la carpeta del script.

| Archivo | Contenido |
|---|---|
| `historial.csv` | Todas las corridas acumuladas, con las columnas `tienda`, `moneda`, `producto`, `variante`, `precio`, `disponible`, `link`, `id` y `fecha`. |
| `bitacora.txt` | Una línea por corrida, con el resultado y los números de control. |
| `Reporte_AAAA-MM-DD.xlsx` | Reporte del día, con cinco pestañas. |

Pestañas del reporte:

- **Resumen:** productos leídos, productos con precio, nuevos, eliminados, cambios de precio, cambios de disponibilidad y tiendas que fallaron.
- **Nuevos:** variantes de los productos que no estaban en la corrida anterior.
- **Eliminados:** variantes de los productos que estaban y ya no están.
- **Cambios de precio:** variantes cuyo precio cambió, con el valor anterior y el actual.
- **Cambios de disponibilidad:** variantes que pasaron de disponibles a agotadas, o al revés.

Ejemplo de línea de bitácora:

```
2026-11-24 19:12:11 OK filas en el CSV: 8982 - fallaron: ['tiendainventada'] - leídos: 755 - con precio: 755 - nuevos: 1 - eliminados: 5 - precio cambió: 1 - disponibilidad cambió: 25
```

Los números de `nuevos` y `eliminados` cuentan productos. Los de `precio cambió` y `disponibilidad cambió` cuentan variantes.

## Uso responsable

- Hace una petición por segundo como máximo, con una pausa entre páginas y entre tiendas.
- Solo lee catálogos públicos, sin login ni captcha.
- Antes de agregar una tienda, abrí `dominio/products.json` en el navegador y revisá su `robots.txt` y sus términos de uso. Algunas tiendas piden expresamente que no se acceda de forma automatizada.
- Si el monitor se usa para un cliente, el dueño de la tienda es quien debe autorizarlo.

## Limitaciones conocidas

- Lee hasta 19 páginas por tienda (unos 4750 productos).
- Si una tienda reordena o cambia su catálogo, aparecen nuevos y eliminados reales, pero también puede haber productos que simplemente se movieron.
- La moneda se carga a mano en `tiendas.csv`.
- Si una tienda deja de publicar `products.json`, queda en `fallaron`.
