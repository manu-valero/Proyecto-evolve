# Actividad 1: Python. Fuentes de datos, EDA y limpieza

**Estado:** entregada (13/12/2026)

## Índice

1. [Idea candidata y alcance](#1-idea-candidata-y-alcance)
2. [Datos necesarios](#2-datos-necesarios)
3. [Fichas de fuentes](#3-fichas-de-fuentes)
4. [EDA y diagnóstico de calidad](#4-eda-y-diagnóstico-de-calidad)
5. [Decisiones de limpieza](#5-decisiones-de-limpieza)
6. [Validación y comparación antes/después](#6-validación-y-comparación-antesdespués)
7. [Conclusiones de viabilidad](#7-conclusiones-de-viabilidad)
8. [Cómo ejecutar](#8-cómo-ejecutar)

---

## 1. Idea candidata y alcance

### Idea candidata

Trabajamos con la idea 2 de la [actividad 0](00_ideas.md), **«¿Reposto hoy?»**: una herramienta que muestra a autónomos y pequeñas empresas con vehículos de trabajo las gasolineras más baratas de su zona y les recomienda **repostar hoy o esperar a mañana**, según la previsión del precio.

La elección es provisional: esta actividad sirve para comprobar si los datos la hacen viable antes de confirmarla en SQL. El motivo de la elección y el descarte de las otras dos ideas están en [D-01](../decisiones.md#d-01-elección-de-la-idea-reposto-hoy).

> **Cambio de enfoque tras el EDA (13/12/2026):** mantenemos la idea, pero la función principal pasa a ser recomendar **dónde** repostar; el «cuándo» queda como función secundaria. Este apartado conserva el planteamiento con el que empezamos la actividad; el motivo del cambio está en la [conclusión de viabilidad](#74-conclusión-de-viabilidad) y en [D-13](../decisiones.md#d-13-enfoque-del-producto-el-dónde-como-función-principal).

### Alcance

| Parámetro | Valor |
| --- | --- |
| Usuario principal | Profesional con vehículo de trabajo diésel que reposta varias veces por semana en una zona conocida (supuesto, por validar en entrevistas)|
| Carburante | Gasóleo A |
| Zona | Provincia de Sevilla, con foco en Sevilla capital y su área metropolitana |
| Momento de la recomendación | 08:00 del día D |
| Horizonte | 1 día: ¿el precio de mañana será menor que el de hoy? |
| Periodo descargado | Del 01/01/2023 hasta la fecha de descarga |

La justificación de cada parámetro está en [D-02](../decisiones.md#d-02-alcance-inicial).

### Qué parte del producto abordamos con los datos

En esta actividad preparamos los datos que necesitan las dos funciones principales del MVP:

- **Ranking de gasolineras más baratas de la zona:** precios por estación, con su ubicación y sus características.
- **Recomendación «repostar hoy o esperar»:** el histórico de precios por estación y las variables que pueden ayudar a anticipar su evolución (coste del petróleo, tipo de cambio y calendario).

La predicción y la recomendación se desarrollarán en las actividades 3 y 4. Aquí solo comprobamos que los datos existen, se pueden usar y tienen la calidad suficiente.

Tras el EDA, el ranking de gasolineras pasa a ser la función principal y la recomendación «repostar hoy o esperar», la secundaria ([D-13](../decisiones.md#d-13-enfoque-del-producto-el-dónde-como-función-principal)).

### Qué queremos comprobar en esta actividad

Al terminar, la actividad debe responder a estas preguntas, que se contestan en las [conclusiones](#7-conclusiones-de-viabilidad):

1. **¿El histórico es utilizable?** Cobertura de días y estaciones, huecos y calidad de los precios.
2. **¿El precio cambia lo suficiente?** Con qué frecuencia y en qué magnitud varía de un día a otro el precio de cada estación. Si apenas cambia, no hay nada que predecir.
3. **¿Cuánto puede ahorrar el usuario?** Ahorro de «dónde» (elegir estación) frente a ahorro de «cuándo» (esperar un día), en €/L y €/mes ([D-04](../decisiones.md#d-04-medición-del-valor-para-el-usuario)).
4. **¿Qué información está disponible a las 08:00?** Retraso de publicación de cada fuente, para no usar información futura ([D-03](../decisiones.md#d-03-criterio-de-evaluación)).

---

## 2. Datos necesarios

### Información que necesita el producto

Cada dato cumple uno de estos papeles en el producto:

- **Variable objetivo:** lo que el producto muestra y el modelo intentará predecir.
- **Variable predictora:** información que puede ayudar a anticipar si el precio bajará.
- **Filtro o contexto:** lo que el usuario necesita para poder actuar con el resultado.
- **Conversión:** lo que traduce el resultado a una magnitud útil para el usuario.

| Dato | Variables principales | Papel | Para qué lo usa el producto | Fuente |
| --- | --- | --- | --- | --- |
| Precio del gasóleo A por estación y día | fecha, id_estacion, precio (€/L) | Variable objetivo | Ranking de estaciones más baratas, variable que se predice y base para medir el ahorro | Ministerio, histórico |
| Ubicación de la estación | municipio, dirección, latitud, longitud | Filtro o contexto | Filtrar por zona, mostrar el mapa y comparar estaciones del mismo municipio (ahorro de «dónde») | Ministerio |
| Marca de la estación | rótulo | Predictora y contexto | Las marcas pueden fijar y cambiar precios de forma diferente; además ayuda al usuario a identificar la estación. El histórico solo da la marca actual de cada estación, no la que tenía en cada fecha ([ficha 3.1](#31-servicio-rest-de-precios-de-carburantes-ministerio), [D-09](../decisiones.md#d-09-atributos-de-las-estaciones)) | Ministerio |
| Horario | horario | Filtro o contexto | Descartar estaciones que no estén abiertas cuando el usuario puede repostar | Ministerio |
| Tipo de venta | tipo_venta (`P`, `R` o `A`; significado en la [ficha 3.1](#31-servicio-rest-de-precios-de-carburantes-ministerio)) | Filtro | Excluir estaciones con venta restringida, a las que el usuario no puede acceder. En los datos solo aparecen `P` y `A` (3 estaciones); las de `A` se conservan en silver y en gold se decidirá si se excluyen ([apartado 5](#5-decisiones-de-limpieza)) | Ministerio |
| Precio actual por estación | id_estacion, precio (€/L), fecha y hora de actualización | Variable objetivo (en producción) | Ranking del día en el MVP; no se usa para entrenar | Ministerio, precios actuales |
| Precio del petróleo Brent | fecha, precio ($/barril) | Predictora | Coste de la materia prima: sus variaciones suelen trasladarse al precio en gasolinera con unos días de retraso | EIA |
| Tipo de cambio euro/dólar | fecha, dólares por euro | Predictora | Convertir el Brent a euros: un euro más débil encarece el combustible aunque el Brent no cambie | BCE |
| Calendario | fecha, día de la semana, festivo (nacional o autonómico; los locales, fuera del alcance por [D-11](../decisiones.md#d-11-festivos-locales-fuera-del-alcance-inicial)) | Predictora | Recoger patrones semanales y efectos de festivos y puentes | BOE (festivos); el día de la semana se calcula a partir de la fecha |
| Consumo mensual del usuario | litros al mes | Conversión | Pasar el ahorro de €/L a €/mes | Supuesto inicial de 400 L/mes, a validar en entrevistas |

**Limitación de partida:** la recomendación se emite a las 08:00, pero el histórico recoge el precio vigente al cierre de cada día (verificado en el [notebook de revisión](../../notebooks/01_python/01_revision_ministerio.ipynb), apartado 1.6). El precio de «hoy a las 08:00» se aproximará con el cierre de D‑1. En las dos noches observadas, esta aproximación fue exacta en el 85,2 % de las estaciones (de sábado a domingo, 28-29/11/2026) y en el 93,7 % (laborable, 01-02/12/2026); el resto cambió de madrugada, casi siempre en 1 céntimo y como máximo en 5. En producción, el producto usará los precios actuales, que se actualizan cada media hora según la nota del servicio (no verificado, ver ficha 3.1).

### Datos obtenidos y datos pendientes

| Dato | Estado | Qué falta |
| --- | --- | --- |
| Precio histórico por estación y atributos de la estación | Periodo completo descargado con `src/descarga_datos.py` (01/01/2023 a 10/12/2026: 1.438 días de 1.440 y 611.886 filas), limpiado y guardado en silver ([ficha 3.1](#31-servicio-rest-de-precios-de-carburantes-ministerio), apartados 4 a 6) | — |
| Precio actual por estación | Acceso confirmado; mismos campos que el histórico | — |
| Brent | Acceso confirmado y estructura revisada ([ficha 3.2](#32-precio-del-petróleo-brent-eia)). Calendario y hora de publicación observados el 02/12 y el 09/12/2026 | Aclarar las condiciones de uso comercial (dato de Thomson Reuters) |
| Tipo de cambio euro/dólar | Acceso confirmado y estructura revisada ([ficha 3.3](#33-tipo-de-cambio-eurodólar-bce)) | Descarga completa con el script |
| Festivos | Acceso confirmado y estructura revisada ([ficha 3.4](#34-festivos)): festivos nacionales y autonómicos de Andalucía de 2023 a 2026 | Construir la tabla en gold (actividad 2). Festivos locales fuera del alcance ([D-11](../decisiones.md#d-11-festivos-locales-fuera-del-alcance-inicial)) |
| Consumo mensual del usuario | Hipótesis | Validar con 2–3 profesionales, junto con su disposición a esperar o desplazarse ([D-04](../decisiones.md#d-04-medición-del-valor-para-el-usuario)) |

## 3. Fichas de fuentes

Una ficha por fuente. Las comprobaciones en las que se basan están en los notebooks de revisión de cada fuente ([Ministerio](../../notebooks/01_python/01_revision_ministerio.ipynb), [Brent](../../notebooks/01_python/02_revision_brent.ipynb) y [BCE](../../notebooks/01_python/03_revision_bce.ipynb)) y las capturas, en [`docs/evidencias/01_python/`](../evidencias/01_python/).

### 3.1 Servicio REST de precios de carburantes (Ministerio)

**Estado:** descarga completa del periodo (01/01/2023 a 10/12/2026), EDA, limpieza y guardado en silver finalizados (apartados 4 a 6). Las condiciones de uso solo habrá que revisarlas si vuelve a publicarse la ficha del conjunto en datos.gob.es (ver Condiciones de uso).

#### Origen y acceso

| Apartado | Contenido |
| --- | --- |
| Proveedor | Ministerio para la Transición Ecológica y el Reto Demográfico (MITECO), a través del Geoportal de Hidrocarburos. La página [Precios de carburantes y recargas eléctricas](https://www.miteco.gob.es/es/energia/servicios/consultas-de-carburantes.html), en la sección Energía > Servicios de la web del Ministerio, remite al Geoportal de Hidrocarburos para consultar los precios (captura `miteco_carburantes_2026-12-08.png`). Más abajo, en la misma página, lo llama «Geoportal de Hidrocarburos del Ministerio para la Transición Ecológica y el Reto Demográfico». El dominio `minetur` del servicio procede del ministerio que lo creó (Industria, Energía y Turismo) |
| Servicio | API REST pública de precios de carburantes, sin clave ni registro. Responde en JSON si la petición indica `Accept: application/json`; en el navegador devuelve XML. Ayuda del servicio: `sedeaplicaciones.minetur.gob.es/ServiciosRESTCarburantes/PreciosCarburantes/help` y `energia.serviciosmin.gob.es/ServiciosRestCarburantes/PreciosCarburantes/help` |
| Consultas usadas | Histórico por día: `EstacionesTerrestresHist/FiltroProvinciaProducto/{dd-mm-aaaa}/41/4`<br>Precios actuales: `EstacionesTerrestres/FiltroProvinciaProducto/41/4`<br>Listados de referencia: `Listados/ProductosPetroliferos/` y `Listados/Provincias/` |
| Parámetros | Producto 4 (gasóleo A habitual) y provincia 41 (Sevilla) |
| Dominios | Dos dominios con el mismo servicio y la misma ruta: el oficial, `sedeaplicaciones.minetur.gob.es`, y el alternativo, `energia.serviciosmin.gob.es`. El oficial tuvo cortes intermitentes (`ConnectionResetError`) desde el 28/11/2026. El alternativo devolvió la misma lista de estaciones (440 en la consulta del 01/10/2026); solo cambia la tilde de la `Nota`. Ambas ayudas describen las mismas operaciones, aunque el alternativo escribe la ruta con «Rest» en minúsculas; el código usa la forma de la ruta del dominio oficial en los dos. La revisión probó primero el oficial ([D-06](../decisiones.md#d-06-dominio-de-respaldo-del-ministerio)); la descarga prueba primero el alternativo ([D-10](../decisiones.md#d-10-orden-de-los-dominios-del-ministerio)) |
| Método | Revisión: `consultar()` en el notebook de revisión, con reintentos y registro del dominio que responde en cada consulta. Descarga del periodo: `consultar_dia()` en [`src/descarga_datos.py`](../../src/descarga_datos.py), con reintentos y respaldo entre dominios |
| Fechas de acceso | Del 28/11/2026 al 10/12/2026 |

#### Condiciones de uso

La ficha del conjunto de datos en el catálogo de datos.gob.es no estaba disponible el 28/11/2026 (error 404), y la búsqueda «precio carburantes gasolineras» no devolvió ningún conjunto de precios. Se aplican, por tanto, las condiciones generales de reutilización de la información del sector público estatal (Ley 37/2007 y RD 1495/2011), recogidas en el aviso legal de datos.gob.es. Evidencias: capturas del aviso legal, del error 404 y de la búsqueda, del 28/11/2026.

| Uso | ¿Permitido? |
| --- | --- |
| Uso en el producto (comercial y no comercial) | Sí, según el aviso general |
| Transformación y combinación con otras fuentes | Sí, según el aviso general |
| Redistribución y publicación de muestras en el repositorio | Sí, según el aviso general, citando la fuente |

Condiciones que cumplimos:
- **No desnaturalizar** la información: las transformaciones se limitan a tipos, formatos y limpieza justificada.
- **Citar la fuente** y mencionar la fecha de los datos: «Origen de los datos: Ministerio para la Transición Ecológica y el Reto Demográfico (Geoportal de Hidrocarburos). Fecha de los datos: dd/mm/aaaa», con la fecha de los datos mostrados.
- **Conservar los metadatos:** se guarda el JSON original de cada día, con su `Fecha` y su `Nota`.
- **No sugerir respaldo** del organismo: el producto se presentará como un proyecto independiente.

El aviso general es el que aplica mientras la ficha del conjunto no esté disponible. Si reaparece, hay que revisar si indica condiciones particulares.

La cita nombra al MITECO, responsable de los datos, y no al organismo que publica el catálogo de datos.gob.es, que es el que aparece en el ejemplo de cita del aviso general.

#### Protección y privacidad

Los datos describen estaciones de servicio: dirección, municipio, coordenadas, horario, marca y precio. No recogen datos de clientes.

Comprobado en el EDA sobre las 470 estaciones: 152 rótulos aparecen en una sola estación y corresponden a marcas, razones sociales (S.L., S.C.A., S.COOP.AND), localidades o siglas. No aparece ningún nombre con apellidos; casos como E.S. IÑIGO, HIJOS DE OLIVA o NUEVA CALONGE no identifican a una persona física concreta, y la dirección corresponde al establecimiento comercial publicado oficialmente.

Los datos descargados se guardan en `data/raw/`, excluida de Git. En el repositorio quedan las muestras de revisión citadas en Evidencias y las tablas limpias de `data/silver/ministerio/` ([D-12](../decisiones.md#d-12-qué-datos-se-suben-al-repositorio)).

#### Frecuencia

- **Precios actuales:** la nota del servicio indica que se actualizan cada media hora. No lo hemos verificado: la hora de la cabecera de los precios actuales es la de la consulta, no la de la última actualización, y no tenemos consultas separadas por más de media hora en las que comparar cambios.
- **Histórico:** una fila por estación y día, con el precio vigente al cierre del día. Verificado dos veces: el histórico del 28/11/2026 coincide con los precios actuales de las 23:55 en las 438 estaciones presentes en ambas fuentes, y el del 01/12/2026, en las 441. La cabecera solo indica el día, no la hora.
- **Cambios de madrugada:** entre las 23:55 del 28/11 y las 08:00 del 29/11, el precio cambió en 65 de 438 estaciones (14,8 %; 60 bajaron y 5 subieron). En la noche laborable del 01/12 (23:55) al 02/12 (08:00), cambió en 28 de 441 (6,3 %; 13 bajaron y 15 subieron). Son dos noches: describen el fenómeno, pero no bastan para estimar su frecuencia.
- **Hora de publicación del histórico del día anterior:** entre las 00:08 y las 01:45. El 08/12/2026, la consulta del histórico del 07/12 devolvió una lista vacía a las 00:08 y 442 estaciones a las 01:45; a las 08:00 (festivo) seguía con 442. El 10/12/2026 (laborable), el histórico del 09/12 ya tenía 441 estaciones a las 07:50. En las dos mañanas, por tanto, la recomendación de las 08:00 podía usar el cierre de D‑1. Son dos observaciones: la descarga diaria del producto deberá comprobar igualmente que la respuesta no llegue vacía.

#### Cobertura

- **Geográfica:** provincia de Sevilla (41). Entre 440 y 444 estaciones con gasóleo A en octubre de 2026, y 419 en enero de 2023.
- **Producto:** solo gasóleo A habitual (ID 4). Quedan fuera los demás gasóleos del listado (Premium, B, C) y el resto de carburantes.
- **Número de estaciones:** varía de un día a otro. En el histórico del 28/11/2026 hay 439 estaciones; 438 de ellas tienen precio en los precios actuales de esa misma noche. Entre el 28 y el 30/11 los precios actuales devolvieron 438 estaciones, el 01/12 devolvieron 443, el 07/12 devolvieron 442 y el 10/12, 441. Una estación (IDEESS 9701) aparece en el histórico del 28/11 y no en los precios actuales de ese día.
- **Temporal:** de los 1.440 días entre el 01/01/2023 y el 10/12/2026, hay datos en 1.438; faltan el 21/05/2025 y el 22/05/2025 (el servicio responde con lista vacía). En el periodo completo hay 470 estaciones distintas, entre 399 y 445 por día (mediana 424) ([apartado 4.1](#41-resumen-de-hallazgos-por-bloque)).

#### Periodo

Consultas comprobadas en la revisión: 10/01/2023, 01/10/2026, 04/10/2026 (domingo) y 28/11/2026. La estructura es la misma en todas. Periodo descargado para el proyecto: del 01/01/2023 al 10/12/2026 ([D-02](../decisiones.md#d-02-alcance-inicial)).

Inicio del histórico: en la fase de ideas el servicio devolvió datos para el 01/01/2007 ([`00_ideas.md`](00_ideas.md), probado el 02/11/2026). No se ha vuelto a comprobar porque el alcance empieza el 01/01/2023.

#### Granularidad y variables

- **Registro:** una estación en un día, con su precio de gasóleo A al cierre. `IDEESS` identifica la estación; no hay `IDEESS` duplicados en las fechas revisadas.
- **Atributos de la fecha y atributos actuales:** el precio, `Tipo Venta` y `Remisión` corresponden a la fecha consultada. `Rótulo`, `Horario`, `Dirección`, `Margen`, coordenadas, `C.P.` y `Municipio` son los actuales de la estación, aunque se consulte una fecha pasada. Evidencia (notebook de revisión, apartado 1.8):
  - el histórico del 10/01/2023 incluye 22 estaciones MOEVE, marca que CEPSA adoptó a finales de 2024;
  - las 2 estaciones que cambiaron de horario entre el 02/12 y el 10/12/2026 aparecen con el horario nuevo en los históricos de 2023 y 2026.

  Consecuencias: no hay historia de rótulos ni horarios, y volver a descargar un día reproduce su precio, pero no necesariamente sus atributos ([D-09](../decisiones.md#d-09-atributos-de-las-estaciones)).
- **Cabecera:** `Fecha` (solo día), `Nota`, `ResultadoConsulta` y `ListaEESSPrecio`.
- **Variables de cada estación (17 columnas):** `IDEESS`, `PrecioProducto`, `Rótulo`, `Dirección`, `C.P.`, `Municipio`, `IDMunicipio`, `Localidad`, `Latitud`, `Longitud (WGS84)`, `Horario`, `Tipo Venta`, `Margen`, `Remisión`, `Provincia`, `IDProvincia` e `IDCCAA`.
- **Tipos:** todo llega como texto. El precio y las coordenadas usan coma decimal y deben convertirse a número. `C.P.` se mantiene como texto.
- **Constantes en el alcance:** `Provincia`, `IDProvincia` e `IDCCAA`.
- **Significado de los códigos**, según los anexos de la [Orden ITC/2308/2007](https://www.boe.es/buscar/act.php?id=BOE-A-2007-14592), que regula cómo comunican los precios las estaciones (anexo I.1.1, tabla 1 y sus notas):
  - `Margen`: «D, I o N (Derecho, Izquierdo, No aplicable)». «El margen D se definirá en sentido creciente del kilometraje de la carretera, siendo I el opuesto y N cuando no sea aplicable».
  - `Tipo Venta`: «P: venta al público en general» y «R: venta restringida a los asociados o cooperativistas». Existe también el código A: «El código A se pondrá en el caso donde venda productos diferentes al público en general y a sus asociados o cooperativistas» (tabla 1, nota 4). La orden prevé un campo aparte con los productos de venta restringida (`XTOS_VTA_RGDA_COOP`) que el servicio REST no incluye, así que con `A` no se sabe si el gasóleo A de la estación se vende al público. En el periodo completo solo aparecen `P` (609.767 filas) y `A` (2.119 filas de 3 estaciones, 2 de las cuales cambian de valor); `R` no aparece ([apartado 4.1](#41-resumen-de-hallazgos-por-bloque)).
  - `Remisión` (`OM`, `dm`): los códigos no aparecen en la orden. **Interpretación no confirmada:** indican quién comunica el precio. La orden obliga a comunicarlo a los «operadores al por mayor» por las estaciones de su red y a los distribuidores al por menor que no forman parte de ella. `OM` sería el operador mayorista y `dm`, el distribuidor minorista. Que cambie de una fecha a otra (apartado 1.8 del notebook; en el periodo completo, en 56 estaciones) encaja con esta interpretación, pero no la confirma. No se usa como variable del producto, así que esta duda no afecta al análisis.
  - Los anexos se modificaron en 2020 y en diciembre de 2025 ([BOE-A-2025-25592](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-25592)), pero esas versiones se publican en la sede electrónica del Ministerio y no las hemos consultado. Los valores que aparecen en los datos coinciden con los de 2007.
- **Calidad en el periodo completo:** sin nulos ni textos vacíos, sin duplicados en (fecha, `IDEESS`), todos los precios numéricos (entre 1,021 y 2,199 €/L) y todas las coordenadas dentro de la provincia. Detalle en el [apartado 4.1](#41-resumen-de-hallazgos-por-bloque); problemas y tratamiento, en el [4.2](#42-resumen-de-problemas-detectados-y-tratamiento).

#### Pendiente

Nada en la revisión. Los tres puntos que quedaban se cerraron con el EDA ([apartado 4](#4-eda-y-diagnóstico-de-calidad)): valores de `Tipo Venta` y `Remisión` (ver Granularidad), inicio del histórico y periodo descargado (ver Periodo) y privacidad (ver Protección y privacidad).

#### Evidencias

- Notebook de revisión: `notebooks/01_python/01_revision_ministerio.ipynb`.
- EDA, limpieza y silver del periodo completo: `notebooks/01_python/05_eda_limpieza_ministerio.ipynb`.
- Precios actuales usados en las comparaciones de 1.6: `data/revision/actual_20261128_2355.json` y `data/revision/actual_20261129_0800.json` (noche de sábado a domingo), y `data/revision/actual_20261201_2355.json` y `data/revision/actual_20261202_0800.json` (noche laborable).
- Capturas en `docs/evidencias/01_python/`:
  - `datosgob_aviso_legal_2026-11-28.png`: condiciones generales de reutilización de datos.gob.es.
  - `datosgob_busqueda_carburantes_2026-11-28.png`: búsqueda «precio carburantes gasolineras» en el catálogo.
  - `datosgob_ficha_carburantes_404_2026-11-28.png`: error 404 de la ficha del conjunto.
  - `minetur_help_sedeaplicaciones_2026-11-28.png`: operaciones del servicio en el dominio oficial.
  - `minetur_help_serviciosmin_2026-11-28.png`: operaciones del servicio en el dominio alternativo.
  - `miteco_carburantes_2026-12-08.png`: página del Ministerio que remite al Geoportal de Hidrocarburos (responsable de los datos).
- Salidas de 1.7: 08/12 a las 00:08 (vacía), a las 01:45 (442) y a las 08:00 (442), transcritas en las observaciones del notebook. Salidas del 10/12 (laborable), también transcritas: 07:50 (ejecución manual) y 07:53 (ejecución completa), con 441 estaciones.

### 3.2 Precio del petróleo Brent (EIA)

Comprobaciones en [`02_revision_brent.ipynb`](../../notebooks/01_python/02_revision_brent.ipynb).

**Estado:** acceso confirmado y estructura revisada (30/11 y 02/12/2026). Calendario y hora de publicación observados dos miércoles (02/12 y 09/12/2026). Pendiente: condiciones de uso ([D-08](../decisiones.md#d-08-alternativa-al-brent-si-sus-condiciones-de-uso-no-se-aclaran)).

#### Origen y acceso

| Apartado | Contenido |
| --- | --- |
| Proveedor | Administración de Información Energética de EE. UU. (EIA), a partir de datos de Thomson Reuters |
| Serie | *Europe Brent Spot Price FOB* (código `RBRTE`), diaria. Página de la serie: [eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s=RBRTE&f=D](https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s=RBRTE&f=D) |
| Fichero utilizado | [`RBRTEd.xls`](https://www.eia.gov/dnav/pet/hist_xls/RBRTEd.xls): serie completa en un Excel con dos hojas, `Contents` (metadatos) y `Data 1` (datos) |
| Método de obtención | Descarga desde Python con una sesión con reintentos y lectura con pandas (requiere `python-calamine`). El notebook trabaja con un extracto de la publicación del 25/11/2026 (datos desde 2023 y hoja `Contents`) guardado en `data/revision/`, y hace una descarga en vivo en el apartado 1.4. El extracto lo genera el propio notebook (apartado 1.1) a partir del `.xls` completo, que solo se conserva en local |
| Formato | Excel (`.xls`). En `Data 1`, tres filas de cabecera y después dos columnas: fecha y precio |
| Requisitos | Ninguno: acceso público, sin registro ni clave |
| Fecha de acceso | 29/11/2026 (primeras consultas), 30/11/2026 (comprobación del calendario), 02/12/2026 (descarga en vivo del notebook) y 09/12/2026 (segunda observación de la hora de publicación) |
| Incidencias | Ninguna en el acceso. Las descargas de las 18:52 del 02/12 y de las 19:01 del 09/12 todavía mostraban la publicación anterior (ver Frecuencia y cobertura) |

#### Condiciones de uso

Según la página [Copyrights and Reuse](https://www.eia.gov/about/copyrights_reuse.php) de la EIA, sus publicaciones son de **dominio público** y pueden usarse y distribuirse libremente, citando la fuente con la fecha de publicación. La misma página advierte de que puede incluir **materiales aportados o licenciados por empresas**, protegidos por derechos de autor, cuya reproducción más allá del uso legítimo requiere permiso del titular. El Brent es uno de esos casos: la página de la serie lo atribuye a **Thomson Reuters**.

| Uso | ¿Permitido? |
| --- | --- |
| Análisis y entrenamiento del modelo en el proyecto académico | Sí |
| Transformación y combinación con otras fuentes | Sí |
| Uso en un producto comercial | Por confirmar (dato de origen de terceros) |
| Redistribución de la serie | Solo el extracto del periodo usado (desde 2023) de la publicación del 25/11/2026, en `data/revision/`, como evidencia de la comprobación. El dato es de Thomson Reuters, y su reproducción más allá del uso legítimo requiere permiso del titular: por confirmar con `infoctr@eia.gov` |

Condiciones que cumplimos:
- **Citar la fuente con la fecha de publicación:** «Fuente: U.S. Energy Information Administration (25/11/2026), *Europe Brent Spot Price FOB*, a partir de datos de Thomson Reuters».
- **No redistribuir** la serie completa: el repositorio contiene el código, el notebook de revisión y el extracto desde 2023 de la publicación del 25/11/2026. El `.xls` completo (serie desde 1987) queda solo en local, excluido de Git.

**Alternativa si las condiciones no se aclaran** ([D-08](../decisiones.md#d-08-alternativa-al-brent-si-sus-condiciones-de-uso-no-se-aclaran)). El Brent es una variable predictora, no el dato central del producto. Si la EIA o el titular no confirman que puede usarse en el producto o publicarse el extracto, haremos dos cosas:
- quitar el extracto del repositorio y conservar solo el código de descarga y las instrucciones;
- mantener el Brent únicamente en el análisis y el experimento del proyecto académico, que es el uso que la página de la EIA admite dentro del uso legítimo.

Para la versión del producto, el modelo se construiría sin el Brent. Usaría solo fuentes con condiciones de reutilización claras: el histórico de precios del Ministerio, el tipo de cambio del BCE y el calendario. En la actividad 4 compararemos el modelo con y sin el Brent para medir cuánto aporta. Si la diferencia es pequeña, prescindir de él no afecta al producto. Si es grande, buscaremos una fuente de precios del crudo o de los carburantes al por mayor cuya reutilización esté permitida (pendiente de identificar).

#### Protección y privacidad

- **No contiene datos personales:** es un precio de mercado por día.
- **Qué se sube al repositorio:** el extracto desde 2023 de la publicación del 25/11/2026 (`data/revision/brent_eia_publicacion_2026-11-25_desde_2023.csv`) y sus metadatos (`..._contents.csv`). El resto de la serie se descarga con el script y no se versiona (`data/raw/`, excluido de Git).
- No se necesitan credenciales.

#### Frecuencia y cobertura

| Apartado | Contenido |
| --- | --- |
| Generación del dato | Un precio *spot* por día de mercado (lunes a viernes) |
| Publicación | **Semanal**, los miércoles hacia las 19:00 CET, con datos hasta el martes. Observado dos semanas: el 02/12/2026 entre las 18:55 y las 19:10 (último dato del 01/12) y el 09/12/2026 entre las 19:01 y las 19:07 (último dato del 08/12). La página de la EIA solo indica la fecha. La marca horaria de `Contents` (10:41 y 11:39 en Washington) es la hora de generación del fichero, no la de publicación |
| Retraso a las 08:00 | El último Brent disponible tiene entre **2 días** (jueves) y **8 días** (miércoles) de antigüedad. El rango no cambia con la hora de publicación del miércoles, porque siempre es posterior a las 08:00 |
| Periodo disponible | Desde el 20/05/1987. Usamos desde el 01/01/2023 ([D-02](../decisiones.md#d-02-alcance-inicial)): 986 días con dato en el extracto de la publicación del 25/11/2026 (hasta el 24/11). La descarga en vivo del 09/12/2026 llega hasta el 08/12/2026 |
| Días sin dato | Fines de semana y festivos bancarios del Reino Unido (31 laborables desde 2023). No hay huecos en la serie |
| Cobertura geográfica | Precio de referencia internacional: el mismo para toda la zona |
| ¿Sirve para el producto? | Sí, como predictora del coste de la materia prima, una vez convertida a euros con el tipo de cambio del BCE. Limitación: con publicación semanal, a las 08:00 solo se conoce el Brent de días anteriores, y el fichero no guarda la fecha de publicación de cada dato. Para reconstruir el pasado sin información futura hay que aplicar el calendario observado (apartado 1.2 del notebook) |

#### Granularidad y variables

**Qué representa un registro:** un día de mercado con el precio *spot* del Brent. **Identificador:** la fecha; sin fechas duplicadas.

| Campo original | Nombre en silver | Significado | Tipo | Unidad | Uso |
| --- | --- | --- | --- | --- | --- |
| `Date` | `fecha` | Día de mercado | Fecha | — | Clave temporal |
| `Europe Brent Spot Price FOB (Dollars per Barrel)` | `brent_usd_barril` | Precio *spot* del Brent | Decimal | $/barril | Predictora (tras convertirla a €) |

Rango desde 2023 en el extracto de la publicación del 25/11/2026: entre 59,93 y 138,21 $/barril (máximo el 07/04/2026), sin valores vacíos ni imposibles.

#### Pendiente

- Aclarar las condiciones de uso comercial del dato de Thomson Reuters y si el extracto de revisión puede versionarse (consulta a `infoctr@eia.gov`). Si no se aclaran, se aplica la alternativa descrita en Condiciones de uso.
- Decidir cómo se incorpora el Brent con su retraso de publicación al construir las variables, en [D-05](../decisiones.md#d-05-brent-y-tipo-de-cambio-a-las-0800).

#### Evidencias

Capturas en [`docs/evidencias/01_python/`](../evidencias/01_python/):
- `eia_brent_grafico_fuente_2026-11-29.png`: página de la serie con el logotipo de Thomson Reuters y la indicación de acceso por API (29/11/2026).
- `eia_brent_publicacion_2026-11-29.png`: tabla de la serie con `Release Date` 11/25/2026 y `Next Release Date` 12/2/2026 (29/11/2026).
- `eia_copyright_2026-11-29.png`: página *Copyrights and Reuse*, con la advertencia sobre materiales protegidos (29/11/2026).

### 3.3 Tipo de cambio euro/dólar (BCE)

Comprobaciones en [`03_revision_bce.ipynb`](../../notebooks/01_python/03_revision_bce.ipynb).

**Estado:** acceso confirmado y estructura revisada (01 y 02/12/2026).

#### Origen y acceso

| Apartado | Contenido |
| --- | --- |
| Proveedor | Banco Central Europeo (BCE), a través de su Data Portal |
| Serie | *US dollar/Euro ECB reference exchange rate, Daily* (`EXR.D.USD.EUR.SP00.A`). Página de la serie: [data.ecb.europa.eu/data/datasets/EXR/EXR.D.USD.EUR.SP00.A](https://data.ecb.europa.eu/data/datasets/EXR/EXR.D.USD.EUR.SP00.A) |
| Operación utilizada | API: `https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A`, con los parámetros `format=csvdata` y `startPeriod=2023-01-01` |
| Método de obtención | Petición HTTP GET desde Python (`requests`) con una sesión propia con reintentos; lectura con `pd.read_csv` |
| Formato | CSV, 32 columnas |
| Requisitos | Ninguno: acceso público, sin registro ni clave |
| Fecha de acceso | 01/12/2026 (primera descarga) y 02/12/2026 (ejecución definitiva del notebook) |
| Incidencias | El 01/12/2026, hacia las 13:30, la API respondió `503 Service Temporarily Unavailable`. Se resolvió minutos después (captura [`bce_api_503_2026-12-01.png`](../evidencias/01_python/bce_api_503_2026-12-01.png)). Como respaldo, la descarga puede usar el fichero `eurofxref-hist.zip` de la web principal del BCE. El 02/12/2026 se comprobó que se lee correctamente. El dato del 30/11 (1,0894) coincide con la API, y los datos del 27/11, 30/11, 01/12 y 02/12 coinciden con la página de la serie. |

#### Condiciones de uso

Según el apartado *Disclaimer & copyright* del BCE ([captura `bce_condiciones_2026-11-30.png`](../evidencias/01_python/bce_condiciones_2026-11-30.png)), el uso de sus contenidos es libre si se cita al BCE de forma exacta. Los tipos de referencia son informativos y no se recomiendan para transacciones; esa advertencia no afecta a nuestro uso.

| Uso | ¿Permitido? |
| --- | --- |
| Análisis y modelo del proyecto | Sí, citando al BCE |
| Uso en el producto, incluido el comercial | Sí, citando al BCE y avisando de que la información es gratuita en su web |
| Transformación (conversión del Brent a euros) | Sí, indicando la modificación |
| Redistribución | Sí, citando al BCE. No la incluimos en el repositorio: se descarga con el script |

Condiciones que cumplimos:
- **Citar la fuente:** «Fuente: Banco Central Europeo, tipo de cambio de referencia US dollar/Euro (datos consultados el 02/12/2026)».
- **Indicar las modificaciones:** el Brent en euros será «elaboración propia a partir de datos de la EIA y del BCE».
- **Aviso de gratuidad:** solo si el producto se vende, hay que indicar que el dato es gratuito en la web del BCE.

#### Protección y privacidad

- **No contiene datos personales.** Es un tipo de cambio de mercado.
- **Qué se sube al repositorio:** nada de la serie. El script la descarga y no se versiona (`data/raw/`, excluido de Git).
- No se necesitan credenciales.

#### Frecuencia y cobertura

| Apartado | Contenido |
| --- | --- |
| Generación del dato | Concertación diaria entre bancos centrales, hacia las 14:10 CET según la página de los tipos de referencia ([captura `bce_tipos_referencia_2026-11-30.png`](../evidencias/01_python/bce_tipos_referencia_2026-11-30.png)); el metadato `TITLE_COMPL` indica 14:15 CET |
| Publicación | Diaria en días hábiles, hacia las 16:00 CET, salvo cierres de TARGET. El dato del 01/12/2026 se publicó a las 15:57 CET: la página lo mostraba como «Last updated» a las 18:01 (`bce_serie_usd_2026-12-01_tarde.png`), y a las 13:21 aún no estaba publicado (`bce_serie_usd_2026-12-01.png`) |
| Periodo disponible | La serie empieza el 04/01/1999 ([captura `bce_serie_inicio_2026-12-02.png`](../evidencias/01_python/bce_serie_inicio_2026-12-02.png)). Descargamos desde el 02/01/2023 ([D-02](../decisiones.md#d-02-alcance-inicial)): 1.001 días con dato, hasta el 01/12/2026, en la descarga del 02/12/2026 |
| Días sin dato | 21 laborables desde 2023, todos cierres de TARGET. No hay huecos |
| Cobertura geográfica | Un único tipo de referencia para toda la zona euro |
| Retraso a las 08:00 | A las 08:00 del día D, el último tipo disponible es el de D‑1: 1 día de antigüedad entre semana, 3 tras un fin de semana y hasta 5 tras cierres de TARGET |
| ¿Sirve para el producto? | Sí, como variable predictora del Brent convertido a euros. Su calendario no coincide con el del Brent, por lo que el cruce necesita una regla ([D-05](../decisiones.md#d-05-brent-y-tipo-de-cambio-a-las-0800)) |

#### Granularidad y variables

**Qué representa un registro:** un día hábil con el tipo de referencia del euro frente al dólar. **Identificador:** la fecha (`TIME_PERIOD`), sin fechas duplicadas.

| Campo original | Nombre en silver | Significado | Tipo | Unidad | Uso |
| --- | --- | --- | --- | --- | --- |
| `TIME_PERIOD` | `fecha` | Día de la observación | Fecha | — | Clave temporal |
| `OBS_VALUE` | `usd_por_eur` | Tipo de cambio de referencia | Decimal, 4 decimales | dólares por euro | Conversión del Brent a euros |

La descarga tiene 32 columnas: 13 vacías, 17 constantes y 2 que cambian de una fila a otra (las dos de la tabla). Entre las constantes están `CURRENCY` (USD), `CURRENCY_DENOM` (EUR), `UNIT` (USD), `OBS_STATUS` (A, valor normal), `OBS_CONF` (F, difusión libre) y `DECIMALS` (4). El rango desde 2023 es de 1,0198 a 1,1974 dólares por euro, con media 1,1106 y desviación típica 0,0425.

#### Pendiente

- Cruce del tipo de cambio con el Brent, según sus calendarios de publicación ([D-05](../decisiones.md#d-05-brent-y-tipo-de-cambio-a-las-0800)). Pendiente de redactar D-05.

#### Evidencias

- `bce_condiciones_2026-11-30.png`: condiciones de uso (*Disclaimer & copyright*).
- `bce_tipos_referencia_2026-11-30.png`: concertación hacia las 14:10 CET y publicación hacia las 16:00 CET.
- `bce_serie_inicio_2026-12-02.png`: vista de la serie con «Full range», que muestra el inicio el 04/01/1999 y el valor del 02/12/2026 (1,0856).
- `bce_serie_usd_2026-12-01.png`: a las 13:21 del 01/12, «Last updated: 30 November 2026 15:57 CET».
- `bce_serie_usd_2026-12-01_tarde.png`: a las 18:01 del 01/12, «Last updated: 1 December 2026 15:57 CET».
- `bce_serie_tabla_2026-12-02.png`: tabla de la serie con 1,0957 para el 27/11, 1,0894 para el 30/11 y 1,0907 para el 01/12. Es la comprobación del dato del notebook.
- `bce_api_503_2026-12-01.png`: error 503 de la API del 01/12/2026.
- `bce_zip_comprobacion_2026-12-02.png`: salida de la comprobación del respaldo `eurofxref-hist.zip` (02/12/2026): fichero ordenado del dato más reciente al más antiguo, con el 02/12 (1,0856), el 01/12 (1,0907), el 30/11 (1,0894) y el 27/11 (1,0957).

### 3.4 Festivos

Comprobaciones en [`04_revision_festivos.ipynb`](../../notebooks/01_python/04_revision_festivos.ipynb).

**Estado:** acceso confirmado y estructura revisada (13/12/2026). Alcance: festivos nacionales y autonómicos de Andalucía de 2023 a 2026. Los festivos locales quedan fuera ([D-11](../decisiones.md#d-11-festivos-locales-fuera-del-alcance-inicial)).

#### Origen y acceso

| Apartado | Contenido |
| --- | --- |
| Proveedor | Dirección General de Trabajo (Ministerio de Trabajo y Economía Social), que publica cada año en el BOE la relación de fiestas laborales comunicada por las comunidades autónomas (artículo 45.4 del Real Decreto 2001/1983) |
| Documentos | Una resolución por año: 2023, [BOE-A-2022-16755](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2022-16755); 2024, [BOE-A-2023-22014](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2023-22014); 2025, [BOE-A-2024-21316](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2024-21316); 2026, [BOE-A-2025-21667](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-21667) |
| Método de obtención | Petición HTTP GET desde Python a la versión XML de cada resolución (`https://www.boe.es/diario_boe/xml.php?id=<identificador>`) y lectura del anexo con la librería estándar (`xml.etree`) |
| Formato | XML: metadatos (fechas de disposición y de publicación) y texto, con el anexo como tabla (una fila por fecha festiva y una columna por comunidad autónoma) |
| Requisitos | Ninguno: acceso público, sin registro ni clave |
| Fecha de acceso | 13/12/2026 |
| Incidencias | Ninguna |

#### Condiciones de uso

Según las [condiciones de reutilización](https://www.boe.es/informacion/aviso_legal/index.php) del aviso legal del BOE (licencia tipo aprobada por resolución de la Agencia Estatal BOE de 27/06/2024; captura [`boe_condiciones_reutilizacion_2026-12-13.png`](../evidencias/01_python/boe_condiciones_reutilizacion_2026-12-13.png)), sus documentos pueden reutilizarse con fines comerciales y no comerciales.

| Uso | ¿Permitido? |
| --- | --- |
| Uso en el producto (comercial y no comercial) | Sí |
| Transformación y combinación con otras fuentes | Sí, citando la fuente |
| Redistribución y publicación de muestras en el repositorio | Sí, citando la fuente |

Condiciones que cumplimos:
- **No desnaturalizar** la información: se copian las fechas, nombres y códigos tal como aparecen en el anexo.
- **Citar la fuente** con un enlace a boe.es: «Basado en datos de la Agencia Estatal Boletín Oficial del Estado (https://www.boe.es)».

#### Protección y privacidad

- **No contiene datos personales:** son fechas y nombres de fiestas.
- **Qué se sube al repositorio:** el extracto de los festivos de Andalucía (`data/revision/festivos_andalucia_2023_2026.csv`, 48 filas), que las condiciones permiten redistribuir.
- No se necesitan credenciales.

#### Frecuencia y cobertura

| Apartado | Contenido |
| --- | --- |
| Generación y publicación | Anual. Cada resolución se publica en octubre del año anterior: 14/10/2022, 27/10/2023, 18/10/2024 y 28/10/2025, entre 65 y 79 días antes de empezar el año |
| Periodo disponible | Una resolución por año. Usamos las de 2023 a 2026 ([D-02](../decisiones.md#d-02-alcance-inicial)); en producción habrá que añadir la de cada año nuevo |
| Cobertura geográfica | Festivos nacionales y de cada comunidad autónoma. Usamos la columna de Andalucía. No incluye los festivos locales (hasta dos por municipio), que se publican aparte en el BOJA. Quedan fuera porque la zona de datos es toda la provincia (97 municipios) y cada uno tiene los suyos ([D-11](../decisiones.md#d-11-festivos-locales-fuera-del-alcance-inicial)) |
| Retraso a las 08:00 | Ninguno: el calendario del año se conoce con meses de antelación |
| ¿Sirve para el producto? | Sí, como variable de calendario: si el día D, o el día siguiente, es festivo |

#### Granularidad y variables

**Qué representa un registro:** un día festivo en Andalucía. **Identificador:** la fecha, sin fechas duplicadas.

| Campo | Significado | Tipo | Ejemplo |
| --- | --- | --- | --- |
| `fecha` | Día festivo, ya trasladado cuando corresponde | Fecha | 2026-11-02 |
| `nombre` | Nombre de la fiesta en el anexo | Texto | Día siguiente a Todos los Santos |
| `codigo` | Código del anexo: `*` fiesta nacional no sustituible, `**` fiesta nacional que la comunidad no ha sustituido, `***` fiesta de la comunidad autónoma | Texto | `**` |
| `ambito` | Nacional (`*` y `**`) o autonómico (`***`) | Texto | nacional |
| `resolucion` | Identificador de la resolución del BOE de origen | Texto | BOE-A-2025-21667 |

Resultados de la revisión (apartado 1.3 del notebook):
- **12 festivos al año** en Andalucía (48 en total): 31 con código `*`, 13 con `**` y 4 con `***` (el Día de Andalucía).
- **Traslados:** cuando una fiesta nacional cae en domingo, Andalucía la pasa al lunes. Ocurre 5 veces en el periodo (02/01/2023, 09/12/2024, 13/10/2025, 02/11/2026 y 07/12/2026). Por eso se usa la fecha del anexo y no la de la celebración original.
- **Festivos en sábado:** 6 en el periodo, que no se trasladan. Como variable, un festivo en sábado se parece más a un sábado normal que a un festivo entre semana; habrá que tenerlo en cuenta al construirla en gold.
- **Compatibilidad con el Ministerio:** la fecha es el mismo nivel de detalle que el histórico de precios (una fila por día), así que el cruce es directo por fecha.
- **Limitación:** sin los festivos locales, en las estaciones de cada municipio hay dos días al año que no se marcan como festivos. Por ejemplo, en Sevilla capital afecta a 77 de las 470 estaciones (16 %) ([D-11](../decisiones.md#d-11-festivos-locales-fuera-del-alcance-inicial)).

#### Pendiente

- Construir la tabla de festivos y las variables de calendario en gold (actividad 2).
- Añadir cada año la resolución nueva. La de 2027 no se ha revisado porque el periodo descargado termina en 2026.

#### Evidencias

- Notebook de revisión: `notebooks/01_python/04_revision_festivos.ipynb`.
- Extracto: `data/revision/festivos_andalucia_2023_2026.csv`.
- Capturas en `docs/evidencias/01_python/`:
  - `boe_festivos_2026_anexo_2026-12-13.png`: anexo de la resolución de 2026, con la columna de Andalucía y los códigos de las fiestas.
  - `boe_condiciones_reutilizacion_2026-12-13.png`: condiciones de reutilización del aviso legal del BOE.

### 3.5 Disponibilidad de las fuentes a las 08:00

Qué dato de cada fuente está disponible cuando se emite la recomendación, a las 08:00 del día D ([D-03](../decisiones.md#d-03-criterio-de-evaluación)).

| Fuente | Fecha del dato | Cuándo se publica | Último dato disponible a las 08:00 de D |
| --- | --- | --- | --- |
| Ministerio, histórico | Precio vigente al cierre del día | De madrugada: entre las 00:08 y las 01:45 del día siguiente (observado el 08/12). Disponible antes de las 08:00 en festivo (08/12) y en laborable (10/12) | Cierre de D‑1 (o anterior si aún no está publicado) |
| Ministerio, precios actuales | Precio en el momento de la consulta | Cada media hora, según la nota del servicio | Precio de las 08:00 de D |
| Brent (EIA) | Precio *spot* de cada día de mercado (lunes a viernes) | Semanal: miércoles hacia las 19:00 CET (observado el 02/12 y el 09/12/2026, entre las 18:55 y las 19:10), con datos hasta el martes | Brent del martes de la última semana publicada: entre 2 (jueves) y 8 días (miércoles) de antigüedad |
| Tipo de cambio (BCE) | Tipo de referencia del día hábil (concertación de las 14:10–14:15 CET) | Diaria, hacia las 16:00 CET, salvo cierres de TARGET | Tipo del último día hábil publicado (de 1 a 5 días de antigüedad) |
| Festivos (BOE) | Día festivo del año | Anual, en octubre del año anterior (entre 65 y 79 días antes) | Calendario completo del año: sin retraso |

## 4. EDA y diagnóstico de calidad

El diagnóstico completo sobre los JSON descargados del Ministerio (`data/raw/ministerio/`, 01/01/2023 a 10/12/2026) está en el notebook [`05_eda_limpieza_ministerio.ipynb`](../../notebooks/01_python/05_eda_limpieza_ministerio.ipynb) (apartados 1 a 11, sin modificar los datos crudos). La limpieza, la validación y el guardado en silver están en los apartados 12 a 15 del mismo notebook (apartados 5 y 6 de este documento).

### 4.1 Resumen de hallazgos por bloque

1. **Carga y vista general:** 611.886 filas y 20 columnas (las 17 del servicio más `fecha_consulta`, `fecha_cabecera` y `fecha_descarga`), unos 207 MB en memoria. Todos los campos llegan como texto (`str`), incluidos precios y coordenadas con coma decimal.
2. **Cobertura temporal:** 1.438 días con datos de 1.440 posibles (01/01/2023 a 10/12/2026). Faltan el 21/05/2025 y el 22/05/2025, en los que el servicio responde OK con 0 estaciones. Cada día contiene entre 399 y 445 estaciones (mediana 424). La mediana por año sube de 420 (2023) y 419 (2024) a 427 (2025) y 439 (2026). El mínimo, 399, es el 05/11/2023 y es un día suelto (los siguientes valores más bajos son 408 y 409), así que se conserva.
3. **Coherencia de fechas:** 0 cabeceras ilegibles y 0 discrepancias entre `fecha_cabecera` y `fecha_consulta` (la cabecera incluye siempre `0:00:00`).
4. **Valores ausentes y vacíos:** 0 nulos (`NaN`) y 0 cadenas vacías en las 20 columnas. En esta fuente, la ausencia de reporte de una estación en un día se refleja como ausencia de fila, no como campo vacío. Sin embargo, existen valores sin información codificados como texto en `Rótulo` (`NINGUNO`, `SIN NOMBRE` y el número `7267`, en 3 estaciones).
5. **Duplicados:** 0 filas duplicadas y 0 pares `(fecha_consulta, IDEESS)` repetidos.
6. **Precios:** el 100 % de los valores se convierte correctamente a número decimal. El rango va de 1,021 a 2,199 €/L (media 1,546 €/L; mediana 1,529 €/L), sin valores fuera del intervalo de control 1,00–2,50 €/L. Se observa un tramo bajo sostenido en 2024–2025 (donde se sitúa el mínimo de 1,021 €/L) y un repunte pronunciado de la mediana en el primer trimestre de 2026. Como el nivel del precio cambia tanto, el rango absoluto solo detecta errores groseros, así que se añaden tres controles relativos al mercado:
   - **Distancia a la mediana del día:** el 98 % de los precios está entre −0,25 y +0,14 €/L. Hay 1.618 filas de 75 estaciones a más de 0,30 €/L, sobre todo estaciones que mantienen precios bajos y estaciones que tardan en subir en marzo de 2026. No son errores.
   - **Saltos respecto al mercado:** 32 saltos de más de 0,30 €/L. Seis forman 3 casos de ida y vuelta (4 filas), con el patrón de un error de tecleo: la 11245 pasa de 1,589 a 1,079 el 19/06/2024 y vuelve a 1,599; la 12819, de 1,989 a 1,609 el 11/03/2026 y vuelve a 1,989; la 7330, de 1,589 a 1,219 el 14 y 15/08/2023 y vuelve a 1,619. Los otros 26 no vuelven: son estaciones que suben días después que el resto en la subida de marzo de 2026.
   - **Rachas con el mismo precio:** 96 de 470 estaciones tienen una racha de 60 días o más (mediana de la racha más larga: 37 días). Casi todas coinciden con un mercado estable (mediados de 2025, con la mediana moviéndose menos de 0,07 €/L). La excepción es la 7266: 238 días (09/11/2023 a 03/07/2024) mientras el mercado bajó 0,11 €/L.
7. **Ubicación geográfica:** todas las coordenadas se convierten a decimal. Latitud entre 36,85 y 38,09 y longitud entre −6,32 y −4,68 (0 filas fuera de la caja envolvente de Sevilla, sin coordenadas a cero ni intercambiadas).
8. **Columnas categóricas y constantes:**
   - **Constantes:** `Provincia` (`SEVILLA`), `IDProvincia` (`41`) e `IDCCAA` (`01`) tienen un único valor en todo el dataset.
   - **Variables del día consultado ([D-09](../decisiones.md#d-09-atributos-de-las-estaciones)):** `Tipo Venta` presenta `P` (609.767 filas) y `A` (2.119 filas en 3 estaciones; 2 estaciones cambian de valor). `Remisión` presenta `dm` (432.043 filas) y `OM` (179.843 filas; 56 estaciones cambian de valor). `Margen` toma los valores `D`, `N` e `I`.
   - **Municipios y rótulos:** 97 municipios distintos. En `Rótulo`, la marca más frecuente es `REPSOL` (124.296 filas), seguida de `SHELL` y `CEPSA`, con espacios sobrantes y variantes tipográficas (p. ej., `'REPSOL '`, `PERTROPRIX`).
9. **Estabilidad de estaciones:** hay 470 estaciones (`IDEESS`) distintas. 226 están presentes los 1.438 días; la mediana de presencia es de 1.437 días y el mínimo es de 15 días (244 estaciones tienen presencia parcial por aperturas, cierres o días sin reporte). Todos los ficheros se descargaron el 12/12/2026 y 0 estaciones muestran más de un valor en `Rótulo`, `Dirección`, `Municipio`, `Localidad` u `Horario`. Es lo esperable, porque todo se descargó el mismo día y los atributos son los de ese día ([D-09](../decisiones.md#d-09-atributos-de-las-estaciones)).
10. **Privacidad:** no existen datos de personas físicas; los rótulos individuales corresponden a marcas comerciales, razones sociales o denominaciones locales, y las direcciones son ubicaciones públicas de establecimientos comerciales.

### 4.2 Resumen de problemas detectados y tratamiento

| Problema detectado | Alcance | Naturaleza | Tratamiento en limpieza (silver) / modelado (gold) |
| --- | --- | --- | --- |
| Días 21 y 22/05/2025 sin datos | 2 días | Hueco de la fuente | No rellenar en silver; documentar y gestionar desfases en gold |
| `PrecioProducto` con coma decimal en texto | 611.886 filas | Formato | Convertir a decimal (`float`) |
| `Latitud` y `Longitud (WGS84)` con coma decimal | 611.886 filas | Formato | Convertir a decimal (`float`) |
| `fecha_consulta` y `fecha_cabecera` como texto | 611.886 filas | Formato | Convertir `fecha_consulta` a fecha; descartar `fecha_cabecera` |
| `Provincia`, `IDProvincia`, `IDCCAA` constantes | 611.886 filas | Sin variabilidad | No pasan a silver; documentar el alcance |
| Atributos de estación repetidos diariamente | 611.886 filas | Estructura ([D-09](../decisiones.md#d-09-atributos-de-las-estaciones)) | Separar en dos tablas: `precios_diarios` y `estaciones` (470 filas) |
| `Rótulo` con espacios y variantes tipográficas | 13.716 filas (10 est.) con espacios | Inconsistencia | Aplicar `strip` y colapso de espacios; no agrupar marcas en silver |
| `Dirección` y `Localidad` con espacios sobrantes | 20.975 filas (16 est.) y 596.346 filas (459 est.) | Inconsistencia | Aplicar `strip` y colapso de espacios |
| `Rótulo` sin información (`NINGUNO`, `SIN NOMBRE` y el número `7267`) | 3 estaciones | Ausente disfrazado | Convertir a nulo (`NaN`) |
| `Tipo Venta = A` | 2.119 filas (3 est.) | Raro pero válido | Conservar en silver; decidir filtrado en gold |
| Estaciones con presencia parcial (< 1.438 días) | 244 de 470 est. | Raro pero válido | Conservar sin imputar filas; calcular primera/última aparición en gold si procede |
| Precios en saltos de ida y vuelta (estaciones 11245, 12819 y 7330) | 4 filas (3 est.) | Error de captura | Eliminar la fila |
| Precios a más de 0,30 €/L de la mediana del día | 1.618 filas (75 est.) | Raro pero válido | Conservar |
| Rachas largas con el mismo precio | 96 est. con 60 días o más | Raro pero válido (la 7266, dudosa) | Conservar; limitación para la frecuencia de cambio |
| Precios extremos (1,021 y 2,199 €/L) | 0 fuera de 1,00–2,50 €/L | Raro pero válido | Conservar sin recorte por umbral |
| Nulos, duplicados, incoherencia de cabecera | 0 filas | Sin problema | Mantener como aserciones de validación en el pipeline a silver |

## 5. Decisiones de limpieza

A partir del diagnóstico anterior, la transformación de `raw` a `silver` para los datos del Ministerio sigue estas reglas:

1. **Separación de entidades ([D-09](../decisiones.md#d-09-atributos-de-las-estaciones)):**
   - **`precios_diarios`:** recoge las observaciones diarias por estación (`fecha`, `id_estacion`, `precio`, `tipo_venta`, `remision`), dado que precio, `Tipo Venta` y `Remisión` corresponden a la fecha consultada.
   - **`estaciones`:** tabla maestra con 470 filas (una por `IDEESS`) con los atributos estáticos vigentes en la fecha de descarga (12/12/2026): `id_estacion`, `rotulo`, `direccion`, `cp`, `municipio`, `id_municipio`, `localidad`, `latitud`, `longitud`, `horario`, `margen` y `fecha_descarga`. Las fechas de primera y última aparición con precio se derivarán en `gold` si son necesarias.
   - Las columnas quedan en minúsculas, sin tildes ni espacios. Las que no se nombran (`fecha_cabecera`, los textos originales del precio y las coordenadas y las constantes del punto 3) no pasan a silver.
2. **Tipado de datos:**
   - `PrecioProducto`, `Latitud` y `Longitud (WGS84)`: sustitución de coma por punto decimal y conversión a tipo numérico (`float`). No se aplican recortes ni eliminación por umbrales de precio.
   - `fecha_consulta` y `fecha_descarga`: conversión a fecha. Se guardan con el tipo de fecha y hora de pandas (`datetime64`), con la hora siempre a 00:00: solo cuenta el día. Es el tipo que permiten los cálculos por días (día siguiente, calendario completo, agrupación por semana o mes). Se elimina `fecha_cabecera` tras comprobar su coincidencia exacta al 100 %.
   - Identificadores (`IDEESS`, `IDMunicipio`, `C.P.`): se conservan como texto (`str`) para preservar los ceros a la izquierda.
3. **Eliminación de redundancias y columnas constantes:**
   - Se eliminan `Provincia`, `IDProvincia` e `IDCCAA` por ser constantes dentro del alcance del proyecto (Sevilla, `41`, `01`).
4. **Limpieza de texto y nulos semánticos:**
   - En `Rótulo`, `Dirección` y `Localidad`, se eliminan espacios iniciales/finales y espacios múltiples internos.
   - En `Rótulo`, además, se convierten a nulo (`NaN`) los marcadores sin información (`NINGUNO`, `SIN NOMBRE` y el rótulo numérico `7267` de la estación 9186). No se normalizan ni agrupan marcas (p. ej., `CEPSA`/`MOEVE` o erratas como `PERTROPRIX`): silver conserva el valor publicado, y agrupar marcas es una interpretación que corresponde a gold.
5. **Precios erróneos:** se eliminan las filas cuyo precio se aleja más de 0,30 €/L del mercado (la mediana del día) y vuelve en 3 días como máximo, deshaciendo al menos el 80 % del salto (función `saltos_ida_vuelta()` del notebook). Son 4 filas de 3 estaciones (apartado 4.1, punto 6). Se elimina la fila en lugar de dejar el precio vacío, para que ese día quede igual que un día sin dato, que es como la fuente representa la ausencia. Los precios alejados de la mediana sin vuelta y las rachas largas con el mismo precio se conservan.
6. **Tratamiento de huecos y casos especiales:**
   - No se imputan filas para los días ausentes de la fuente (21 y 22/05/2025) ni para los días sin reporte de las 244 estaciones con presencia parcial.
   - Se conservan las filas con `Tipo Venta = A` en `silver`, dejando para `gold` la decisión de filtrarlas o etiquetarlas al calcular rankings para público general.

La limpieza del Brent y del BCE no forma parte de esta entrega: el mínimo de la actividad pide el proceso completo de al menos una fuente, y de las demás basta con su ficha (3.2 y 3.3). Los festivos no necesitan limpieza en esta actividad: la revisión no encontró problemas (ficha 3.4) y la tabla se construirá en gold.

## 6. Validación y comparación antes/después

Las reglas del apartado 5 se aplican en los apartados 12 a 15 del notebook [`05_eda_limpieza_ministerio.ipynb`](../../notebooks/01_python/05_eda_limpieza_ministerio.ipynb).

### 6.1 Validación

Antes de guardar, el notebook comprueba 13 condiciones. Si alguna falla, se detiene y no guarda nada en silver. Se cumplen todas:

| Control | Resultado |
| --- | --- |
| Clave `(fecha, id_estacion)` única en `precios_diarios` | ✅ |
| `id_estacion` única en `estaciones` | ✅ |
| Las dos tablas tienen las mismas estaciones | ✅ |
| Sin nulos en `precios_diarios` | ✅ |
| Sin nulos en `estaciones`, salvo el rótulo | ✅ |
| Rótulo nulo solo en las 3 estaciones sin información | ✅ |
| Solo faltan los días documentados (21 y 22/05/2025) | ✅ |
| Precio entre 1,00 y 2,50 €/L | ✅ |
| Coordenadas dentro de la provincia | ✅ |
| Ningún salto de ida y vuelta | ✅ |
| `tipo_venta` y `remision` con valores conocidos | ✅ |
| Textos sin espacios sobrantes | ✅ |
| Filas de silver = filas de raw − filas eliminadas | ✅ |

### 6.2 Comparación antes y después

| | raw | `precios_diarios` | `estaciones` |
| --- | --- | --- | --- |
| Filas | 611.886 | 611.882 | 470 |
| Columnas | 20 | 5 | 12 |
| Memoria | 206,6 MB | 29,2 MB | 0,1 MB |
| Celdas nulas | 0 | 0 | 3 (rótulos sin información) |
| Estaciones | 470 | 470 | 470 |
| Días | 1.438 | 1.438 | — |
| Tipo del precio | texto | número | — |

Los estadísticos del precio no cambian al redondear a milésimas (mínimo 1,021, mediana 1,529, media 1,546 y máximo 2,199 €/L). La limpieza corrige formato, estructura y 4 errores puntuales, sin alterar la distribución.

### 6.3 Resultado

Silver se guarda en `data/silver/ministerio/`: `precios_diarios.parquet` (unos 1.000 KB) y `estaciones.parquet` (unos 37 KB). Se suben al repositorio ([D-12](../decisiones.md#d-12-qué-datos-se-suben-al-repositorio)), y sus columnas están descritas en [`data/README.md`](../../data/README.md#variables-principales).

## 7. Conclusiones de viabilidad

Las cifras salen del [notebook 05](../../notebooks/01_python/05_eda_limpieza_ministerio.ipynb) (diagnóstico, limpieza y validación) y del [notebook 06](../../notebooks/01_python/06_eda_preguntas_producto.ipynb) (cambios de precio y ahorro), y la disponibilidad, de la [tabla 3.5](#35-disponibilidad-de-las-fuentes-a-las-0800).

### 7.1 Respuesta a las preguntas del apartado 1

**1. ¿El histórico es utilizable? Sí.**

- **Días:** 1.438 de 1.440. Faltan el 21 y el 22/05/2025, que vienen vacíos en el origen.
- **Estaciones:** entre 399 y 445 por día, 470 en total.
- **Errores:** sin nulos ni duplicados en el precio. Solo 4 filas tienen precios erróneos y se eliminan.
- **Validación:** silver pasa los 13 controles ([apartado 6](#6-validación-y-comparación-antesdespués)).
- **2023:** se comporta como 2024 y 2025 en frecuencia de cambios y en ahorro, así que se usa ([D-02](../decisiones.md#d-02-alcance-inicial)). El año distinto es 2026, por la subida del primer trimestre.

**2. ¿El precio cambia lo suficiente? Cambia a menudo, pero poco.**

- **Frecuencia:** una estación cambia el precio en el 25 % de los días.
- **Magnitud:** cuando cambia, lo normal es 1 céntimo (el 90 % de los cambios es de 3,4 céntimos o menos). Sube y baja casi por igual.
- **Por día de la semana:** cambia más entre semana (~30 %) que en fin de semana (domingo, 13 %).
- **Por estación:** varía mucho. 20 estaciones cambian menos del 5 % de los días y 65, más de la mitad.

**3. ¿Cuánto puede ahorrar el usuario?** Con el supuesto de 400 L/mes ([D-04](../decisiones.md#d-04-medición-del-valor-para-el-usuario)):

| Ahorro | €/L | €/mes |
| --- | --- | --- |
| «Dónde», dentro del municipio | 0,089 | 36 |
| «Dónde», en un radio de 3 / 5 / 10 km | 0,100 / 0,117 / 0,148 | 40 / 47 / 59 |
| «Cuándo» (techo: acertar todos los días) | 0,002 | 0,9 |

El «dónde» ahorra unas 40 veces más. Mañana es más barato que hoy solo en el 13 % de los días, y la diferencia suele ser de 1 céntimo.

**4. ¿Qué está disponible a las 08:00?** Lo resume la tabla 3.5:

- **Ministerio:** el cierre de D‑1, publicado de madrugada.
- **Brent:** con 2 a 8 días de retraso.
- **BCE:** con 1 a 5 días.
- **Festivos:** todo el año, sin retraso.

### 7.2 Información que falta

- **El precio a las 08:00:** el histórico guarda el precio al cierre del día. Solo se puede obtener guardando cada mañana los precios actuales, desde ahora en adelante.
- **Los atributos históricos de las estaciones** (rótulo, horario): solo tenemos los del día de la descarga ([D-09](../decisiones.md#d-09-atributos-de-las-estaciones)).
- **Los festivos locales** ([D-11](../decisiones.md#d-11-festivos-locales-fuera-del-alcance-inicial)).
- **El Brent y el tipo de cambio procesados**, y las condiciones de uso del Brent ([D-08](../decisiones.md#d-08-alternativa-al-brent-si-sus-condiciones-de-uso-no-se-aclaran)). No hacen falta para el mínimo de esta actividad.
- **Datos del usuario:**
  - el consumo real (los 400 L/mes son un supuesto);
  - si se desviaría por ese ahorro;
  - dónde está.

  Esto se valida con las entrevistas (D-04).

### 7.3 Limitaciones y sesgos

- **Precio al cierre en lugar de las 08:00:** entre el cierre de D‑1 y las 08:00 de D cambia el precio en el 6–15 % de las estaciones.
- **Marca y horario actuales**, aplicados a todo el periodo (D-09).
- **Cobertura:** solo están las estaciones que comunican su precio, y solo la provincia de Sevilla. Los resultados no se pueden generalizar a otras provincias.
- **Rachas sin cambios conservadas:** por ejemplo, la estación 7266, con 238 días al mismo precio mientras el mercado bajaba.
- **Las 3 estaciones con venta restringida (`A`)** quedan fuera del cálculo del ahorro.
- **El ahorro de «dónde» es optimista:**
  - supone que el usuario normalmente reposta al precio mediano;
  - las distancias son en línea recta, no por carretera;
  - en Sevilla capital (102 €/mes) supone cruzar la ciudad.
- **El ahorro de «cuándo» es un techo:** un modelo real ahorraría menos.
- **2026** es un año atípico, por la subida del primer trimestre.

### 7.4 Conclusión de viabilidad

**Los datos hacen viable el producto, con el foco en el «dónde».**

- **Qué sirve:** el histórico del Ministerio es completo y fiable, y el precio varía lo suficiente entre gasolineras como para que elegir bien ahorre entre 36 y 47 €/mes (dentro del municipio o a 5 km a la redonda). Es un ahorro que puede interesar a un profesional.
- **Qué no sirve como función principal:** el «cuándo». Aun acertando todos los días si mañana será más barato, el ahorro no llega a 1 €/mes, porque el precio de cada estación apenas se mueve de un día a otro.
- **Qué cambia:** mantenemos la idea ([D-01](../decisiones.md#d-01-elección-de-la-idea-reposto-hoy)), pero la función principal pasa a ser recomendar la gasolinera más barata cercana, con su ahorro estimado. El «cuándo» queda como función secundaria ([D-13](../decisiones.md#d-13-enfoque-del-producto-el-dónde-como-función-principal)).
- **Qué se mantiene del alcance:** gasóleo A, provincia de Sevilla, datos desde 2023 y recomendación a las 08:00 ([D-02](../decisiones.md#d-02-alcance-inicial)). No hace falta cambiar de fuente.
- **Qué queda para las actividades siguientes:**
  - **Actividad 3:** definir qué se predice para el «dónde» (por ejemplo, qué gasolineras serán las más baratas en los próximos días) y contrastar los ahorros con pruebas estadísticas.
  - **Actividad 4:** medir si el modelo del «cuándo» supera la referencia «mañana costará lo mismo que hoy» ([D-03](../decisiones.md#d-03-criterio-de-evaluación)). Si no aporta, se descarta, y esa también es una conclusión válida.
  - **Entrevistas:** confirmar el consumo de 400 L/mes y si el usuario se desviaría por ese ahorro ([D-04](../decisiones.md#d-04-medición-del-valor-para-el-usuario)), y si conoce su ruta del día siguiente. Con la ruta, el producto podría recomendar esperar cuando mañana pase por una zona con gasolineras más baratas (posible ampliación de [D-13](../decisiones.md#d-13-enfoque-del-producto-el-dónde-como-función-principal)).

## 8. Cómo ejecutar

Todo se ejecuta desde la raíz del repositorio, con **Python 3.14** y las dependencias de [`requirements.txt`](../../requirements.txt).

### 8.1 Preparar el entorno

En Windows (PowerShell):

```powershell
py -3.14 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

En macOS o Linux, crear el entorno con `python3.14 -m venv .venv` y activarlo con `source .venv/bin/activate`. En VS Code, seleccionar el kernel `.venv` en cada notebook.

### 8.2 Opción rápida: análisis desde silver

Las tablas limpias del Ministerio están en el repositorio ([D-12](../decisiones.md#d-12-qué-datos-se-suben-al-repositorio)), así que [`06_eda_preguntas_producto.ipynb`](../../notebooks/01_python/06_eda_preguntas_producto.ipynb) se puede ejecutar directamente (*Run All*), sin descargar nada. Tarda unos segundos.

### 8.3 Pipeline completo del Ministerio

1. **Descargar el histórico** en `data/raw/ministerio/`, un JSON sin modificar por día:

   ```bash
   python src/descarga_datos.py --hasta 2026-12-10
   ```

   - `--hasta 2026-12-10` reproduce el periodo de esta entrega; sin él, descarga hasta ayer. `--desde` vale por defecto 01/01/2023.
   - La primera vez tarda entre 30 y 50 minutos. Si se interrumpe, se vuelve a lanzar el mismo comando: salta los días ya descargados.
   - Al terminar muestra un resumen. Los días vacíos esperados son el 21 y el 22/05/2025, que no se guardan. Si hay fallos de conexión, basta con repetir el comando.
2. **Ejecutar [`05_eda_limpieza_ministerio.ipynb`](../../notebooks/01_python/05_eda_limpieza_ministerio.ipynb)** (*Restart* y *Run All*): diagnóstico, limpieza, validación y guardado en `data/silver/ministerio/`. Si algún control de validación falla, se detiene sin guardar.
3. **Ejecutar [`06_eda_preguntas_producto.ipynb`](../../notebooks/01_python/06_eda_preguntas_producto.ipynb)**.

Una descarga nueva debería dar los mismos precios, salvo que el Ministerio corrija su histórico, pero los atributos de las estaciones (rótulo, horario, dirección…) serán los del día en que se descargue ([D-09](../decisiones.md#d-09-atributos-de-las-estaciones)), así que `estaciones.parquet` puede cambiar.

### 8.4 Notebooks de revisión de fuentes

Los notebooks 01 a 04 documentan la revisión de cada fuente y no forman parte del pipeline. Conservan la ejecución de su fecha de revisión: algunas celdas consultan servicios en vivo (precios actuales del Ministerio, publicación semanal del Brent o últimos tipos del BCE) y, si se ejecutan otro día, sus salidas cambian. El de festivos sí da el mismo resultado, porque las resoluciones del BOE no cambian. El notebook del Brent usa los extractos de `data/revision/` cuando no encuentra el `.xls` completo, que solo está en local ([D-08](../decisiones.md#d-08-alternativa-al-brent-si-sus-condiciones-de-uso-no-se-aclaran)).
