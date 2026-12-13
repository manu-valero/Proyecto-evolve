# Datos

| Carpeta | Contenido | ¿En Git? |
| --- | --- | --- |
| `revision/` | Muestras usadas como evidencia en los notebooks de revisión de la actividad 1 | Sí, salvo el `.xls` del Brent |
| `raw/` | Datos originales descargados, sin modificar | No: se regeneran con `src/descarga_datos.py` ([D-12](../docs/decisiones.md#d-12-qué-datos-se-suben-al-repositorio)) |
| `silver/` | Datos limpios por fuente | Solo `silver/ministerio/` ([D-12](../docs/decisiones.md#d-12-qué-datos-se-suben-al-repositorio)); se regenera con `05_eda_limpieza_ministerio.ipynb` |

## Cómo obtener los datos

- **`silver/ministerio/`** ya está en el repositorio: no hace falta generarlo para ejecutar los análisis.
- **`raw/ministerio/`** se descarga con `python src/descarga_datos.py --hasta 2026-12-10` (periodo de la entrega de la actividad 1; sin `--hasta`, hasta ayer).
- **`silver/ministerio/`** se regenera a partir de raw con el notebook `notebooks/01_python/05_eda_limpieza_ministerio.ipynb`.

Los pasos completos, con la preparación del entorno, están en el [apartado 8 de `01_python.md`](../docs/entregas/01_python.md#8-cómo-ejecutar).

## Variables principales

### `silver/ministerio/precios_diarios.parquet`

Una fila por estación y día con precio de gasóleo A (611.882 filas, del 01/01/2023 al 10/12/2026). Clave: `fecha` + `id_estacion`.

| Columna | Tipo | Descripción |
| --- | --- | --- |
| `fecha` | fecha y hora | Día al que corresponde el precio (precio al cierre del día). La hora es siempre 00:00 y no tiene significado |
| `id_estacion` | texto | Identificador de la estación en el Ministerio (`IDEESS`) |
| `precio` | número | Precio del gasóleo A, en €/L |
| `tipo_venta` | texto | `P` (venta al público) o `A` (ver ficha 3.1); es el valor de ese día |
| `remision` | texto | `dm` u `OM`; es el valor de ese día |

### `silver/ministerio/estaciones.parquet`

Una fila por estación (470). Los atributos son los vigentes el día de la descarga, no los de cada fecha ([D-09](../docs/decisiones.md#d-09-atributos-de-las-estaciones)).

| Columna | Tipo | Descripción |
| --- | --- | --- |
| `id_estacion` | texto | Identificador de la estación (`IDEESS`) |
| `rotulo` | texto | Marca o nombre comercial; nulo en 3 estaciones sin información |
| `direccion`, `cp`, `municipio`, `id_municipio`, `localidad` | texto | Ubicación |
| `latitud`, `longitud` | número | Coordenadas (WGS84) |
| `horario` | texto | Horario de apertura |
| `margen` | texto | Lado de la vía: `D`, `I` o `N` (ver ficha 3.1) |
| `fecha_descarga` | fecha y hora | Día en que se descargaron los datos (12/12/2026), con la hora a 00:00 |

**Origen de los datos:** Ministerio para la Transición Ecológica y el Reto Demográfico (Geoportal de Hidrocarburos). Datos del 01/01/2023 al 10/12/2026, limpiados según el apartado 5 de [`01_python.md`](../docs/entregas/01_python.md#5-decisiones-de-limpieza).

## `revision/`

| Fichero | Qué es | Se usa en |
| --- | --- | --- |
| `actual_20261128_2355.json`, `actual_20261129_0800.json` | Precios actuales del Ministerio (gasóleo A, Sevilla) a las 23:55 del 28/11/2026 y a las 08:00 del 29/11/2026 | `01_revision_ministerio.ipynb`, apartado 1.6 |
| `actual_20261201_2355.json`, `actual_20261202_0800.json` | Lo mismo, la noche del 01 al 02/12/2026 (laborable) | `01_revision_ministerio.ipynb`, apartado 1.6 (noche laborable) |
| `brent_eia_publicacion_2026-11-25_desde_2023.csv` | Extracto de la serie del Brent de la EIA (publicación del 25/11/2026), desde el 01/01/2023 y con las columnas originales: `Date`, `Europe Brent Spot Price FOB (Dollars per Barrel)`. 986 filas, del 03/01/2023 al 24/11/2026 | `02_revision_brent.ipynb` |
| `brent_eia_publicacion_2026-11-25_contents.csv` | Hoja `Contents` del mismo fichero: metadatos de la publicación (`Release Date`, `Next Release Date`…) | `02_revision_brent.ipynb` |
| `festivos_andalucia_2023_2026.csv` | Festivos nacionales y autonómicos de Andalucía de 2023 a 2026 (48 filas): `fecha`, `nombre`, `codigo`, `ambito` y `resolucion` del BOE de origen | `04_revision_festivos.ipynb`, apartado 1.4, que lo genera |
| `RBRTEd_publicacion_2026-11-25.xls` | Fichero completo de la EIA (serie desde 1987). **Solo en local**: el dato es de Thomson Reuters y no se redistribuye (ver la ficha 3.2 de [`01_python.md`](../docs/entregas/01_python.md#32-precio-del-petróleo-brent-eia)) | Origen de los dos extractos anteriores |

Los dos extractos del Brent los genera el apartado 1.1 de `02_revision_brent.ipynb` cuando existe el `.xls` local. Sin él, el notebook usa los extractos versionados, así que cualquier integrante puede ejecutarlo de principio a fin.
