# Datos

| Carpeta | Contenido | ¿En Git? |
| --- | --- | --- |
| `revision/` | Muestras usadas como evidencia en los notebooks de revisión de la actividad 1 | Sí, salvo el `.xls` del Brent |
| `raw/` | Datos originales descargados, sin modificar | No: se regeneran con el script de descarga *(pendiente)* |
| `silver/` | Datos limpios por fuente | No: se regeneran con el pipeline de limpieza *(pendiente)* |

## Cómo obtener los datos

*(Pendiente: instrucciones del script de descarga y del pipeline de limpieza.)*

## Variables principales

*(Pendiente: variables de silver por fuente.)*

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
