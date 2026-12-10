# Actividad 1: Python. Fuentes de datos, EDA y limpieza

**Estado:** en curso (actualizado el 10/12/2026)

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
| Tipo de venta | tipo_venta (`P`, `R` o `A`; significado en la [ficha 3.1](#31-servicio-rest-de-precios-de-carburantes-ministerio)) | Filtro | Excluir estaciones con venta restringida, a las que el usuario no puede acceder. Qué hacer con el código `A` se decidirá en el EDA | Ministerio |
| Precio actual por estación | id_estacion, precio (€/L), fecha y hora de actualización | Variable objetivo (en producción) | Ranking del día en el MVP; no se usa para entrenar | Ministerio, precios actuales |
| Precio del petróleo Brent | fecha, precio ($/barril) | Predictora | Coste de la materia prima: sus variaciones suelen trasladarse al precio en gasolinera con unos días de retraso | EIA |
| Tipo de cambio euro/dólar | fecha, dólares por euro | Predictora | Convertir el Brent a euros: un euro más débil encarece el combustible aunque el Brent no cambie | BCE |
| Calendario | fecha, día de la semana, festivo (nacional, autonómico, local) | Predictora | Recoger patrones semanales y efectos de festivos y puentes | BOE (festivos); el día de la semana se calcula a partir de la fecha |
| Consumo mensual del usuario | litros al mes | Conversión | Pasar el ahorro de €/L a €/mes | Supuesto inicial de 400 L/mes, a validar en entrevistas |

**Limitación de partida:** la recomendación se emite a las 08:00, pero el histórico recoge el precio vigente al cierre de cada día (verificado en el [notebook de revisión](../../notebooks/01_python/01_revision_ministerio.ipynb), apartado 1.6). El precio de «hoy a las 08:00» se aproximará con el cierre de D‑1. En las dos noches observadas, esta aproximación fue exacta en el 85,2 % de las estaciones (de sábado a domingo, 28-29/11/2026) y en el 93,7 % (laborable, 01-02/12/2026); el resto cambió de madrugada, casi siempre en 1 céntimo y como máximo en 5. En producción, el producto usará los precios actuales, que se actualizan cada media hora según la nota del servicio (no verificado, ver ficha 3.1).

### Datos obtenidos y datos pendientes

| Dato | Estado | Qué falta |
| --- | --- | --- |
| Precio histórico por estación y atributos de la estación | Acceso confirmado y estructura revisada ([ficha 3.1](#31-servicio-rest-de-precios-de-carburantes-ministerio)) | Descargar el periodo completo |
| Precio actual por estación | Acceso confirmado; mismos campos que el histórico | — |
| Brent | Acceso confirmado y estructura revisada ([ficha 3.2](#32-precio-del-petróleo-brent-eia)). Calendario y hora de publicación observados el 02/12 y el 09/12/2026 | Aclarar las condiciones de uso comercial (dato de Thomson Reuters) |
| Tipo de cambio euro/dólar | Acceso confirmado y estructura revisada ([ficha 3.3](#33-tipo-de-cambio-eurodólar-bce)) | Descarga completa con el script |
| Festivos | Fuente identificada | Reunir las resoluciones de 2023 a 2026 y decidir el alcance de los festivos locales |
| Consumo mensual del usuario | Hipótesis | Validar con 2–3 profesionales, junto con su disposición a esperar o desplazarse ([D-04](../decisiones.md#d-04-medición-del-valor-para-el-usuario)) |

## 3. Fichas de fuentes

Una ficha por fuente. Las comprobaciones en las que se basan están en los notebooks de revisión de cada fuente ([Ministerio](../../notebooks/01_python/01_revision_ministerio.ipynb), [Brent](../../notebooks/01_python/02_revision_brent.ipynb) y [BCE](../../notebooks/01_python/03_revision_bce.ipynb)) y las capturas, en [`docs/evidencias/01_python/`](../evidencias/01_python/).

### 3.1 Servicio REST de precios de carburantes (Ministerio)

**Estado:** en revisión. Hay muestra real (Sevilla, gasóleo A habitual). Quedan por cerrar las comprobaciones sobre el periodo completo (ver Pendiente). Las condiciones de uso solo habrá que revisarlas si vuelve a publicarse la ficha del conjunto en datos.gob.es (ver Condiciones de uso).

#### Origen y acceso

| Apartado | Contenido |
| --- | --- |
| Proveedor | Ministerio para la Transición Ecológica y el Reto Demográfico (MITECO), a través del Geoportal de Hidrocarburos. La página [Precios de carburantes y recargas eléctricas](https://www.miteco.gob.es/es/energia/servicios/consultas-de-carburantes.html), en la sección Energía > Servicios de la web del Ministerio, remite al Geoportal de Hidrocarburos para consultar los precios (captura `miteco_carburantes_2026-12-08.png`). Más abajo, en la misma página, lo llama «Geoportal de Hidrocarburos del Ministerio para la Transición Ecológica y el Reto Demográfico». El dominio `minetur` del servicio procede del ministerio que lo creó (Industria, Energía y Turismo) |
| Servicio | API REST pública de precios de carburantes, sin clave ni registro. Responde en JSON si la petición indica `Accept: application/json`; en el navegador devuelve XML. Ayuda del servicio: `sedeaplicaciones.minetur.gob.es/ServiciosRESTCarburantes/PreciosCarburantes/help` y `energia.serviciosmin.gob.es/ServiciosRestCarburantes/PreciosCarburantes/help` |
| Consultas usadas | Histórico por día: `EstacionesTerrestresHist/FiltroProvinciaProducto/{dd-mm-aaaa}/41/4`<br>Precios actuales: `EstacionesTerrestres/FiltroProvinciaProducto/41/4`<br>Listados de referencia: `Listados/ProductosPetroliferos/` y `Listados/Provincias/` |
| Parámetros | Producto 4 (gasóleo A habitual) y provincia 41 (Sevilla) |
| Dominios | La función `consultar()` prueba primero el dominio oficial, `sedeaplicaciones.minetur.gob.es`, y si falla tras tres reintentos, el alternativo, `energia.serviciosmin.gob.es`. El oficial tuvo cortes intermitentes (`ConnectionResetError`) el 28/11/2026. El alternativo devolvió la misma lista de estaciones (440 en la consulta del 01/10/2026); solo cambia la tilde de la `Nota`. Ambas ayudas describen las mismas operaciones, aunque el alternativo escribe la ruta con «Rest» en minúsculas; el código usa la forma de la ruta del dominio oficial en los dos |
| Método | `consultar()` en el notebook de revisión, con reintentos y registro del dominio que responde en cada consulta |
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

Los datos describen estaciones de servicio: dirección, municipio, coordenadas, horario, marca y precio. No recogen datos de clientes. [PENDIENTE: comprobar si algún campo identifica a una persona física, por ejemplo una estación a nombre de un autónomo, y anotar el resultado.]

Los datos completos se guardan en `data/raw/`, excluida de Git. En el repositorio solo quedan las muestras de revisión citadas en Evidencias.

#### Frecuencia

- **Precios actuales:** la nota del servicio indica que se actualizan cada media hora. No lo hemos verificado: la hora de la cabecera de los precios actuales es la de la consulta, no la de la última actualización, y no tenemos consultas separadas por más de media hora en las que comparar cambios.
- **Histórico:** una fila por estación y día, con el precio vigente al cierre del día. Verificado dos veces: el histórico del 28/11/2026 coincide con los precios actuales de las 23:55 en las 438 estaciones presentes en ambas fuentes, y el del 01/12/2026, en las 441. La cabecera solo indica el día, no la hora.
- **Cambios de madrugada:** entre las 23:55 del 28/11 y las 08:00 del 29/11, el precio cambió en 65 de 438 estaciones (14,8 %; 60 bajaron y 5 subieron). En la noche laborable del 01/12 (23:55) al 02/12 (08:00), cambió en 28 de 441 (6,3 %; 13 bajaron y 15 subieron). Son dos noches: describen el fenómeno, pero no bastan para estimar su frecuencia.
- **Hora de publicación del histórico del día anterior:** entre las 00:08 y las 01:45. El 08/12/2026, la consulta del histórico del 07/12 devolvió una lista vacía a las 00:08 y 442 estaciones a las 01:45; a las 08:00 (festivo) seguía con 442. El 10/12/2026 (laborable), el histórico del 09/12 ya tenía 441 estaciones a las 07:50. En las dos mañanas, por tanto, la recomendación de las 08:00 podía usar el cierre de D‑1. Son dos observaciones: la descarga diaria del producto deberá comprobar igualmente que la respuesta no llegue vacía.

#### Cobertura

- **Geográfica:** provincia de Sevilla (41). Entre 440 y 444 estaciones con gasóleo A en octubre de 2026, y 419 en enero de 2023.
- **Producto:** solo gasóleo A habitual (ID 4). Quedan fuera los demás gasóleos del listado (Premium, B, C) y el resto de carburantes.
- **Número de estaciones:** varía de un día a otro. En el histórico del 28/11/2026 hay 439 estaciones; 438 de ellas tienen precio en los precios actuales de esa misma noche. Entre el 28 y el 30/11 los precios actuales devolvieron 438 estaciones, el 01/12 devolvieron 443, el 07/12 devolvieron 442 y el 10/12, 441. Una estación (IDEESS 9701) aparece en el histórico del 28/11 y no en los precios actuales de ese día.
- **Temporal:** [PENDIENTE: inicio real del histórico en el servicio. Comprobado solo desde el 10/01/2023.]

#### Periodo

Consultas comprobadas: 10/01/2023, 01/10/2026, 04/10/2026 (domingo) y 28/11/2026. La estructura es la misma en todas. Periodo que se descarga para el proyecto: del 01/01/2023 a la fecha de descarga ([D-02](../decisiones.md#d-02-alcance-inicial)).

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
  - `Tipo Venta`: «P: venta al público en general» y «R: venta restringida a los asociados o cooperativistas». Existe también el código A: «El código A se pondrá en el caso donde venda productos diferentes al público en general y a sus asociados o cooperativistas» (tabla 1, nota 4). La orden prevé un campo aparte con los productos de venta restringida (`XTOS_VTA_RGDA_COOP`) que el servicio REST no incluye, así que con `A` no se sabe si el gasóleo A de la estación se vende al público.
  - `Remisión` (`OM`, `dm`): los códigos no aparecen en la orden. **Interpretación no confirmada:** indican quién comunica el precio. La orden obliga a comunicarlo a los «operadores al por mayor» por las estaciones de su red y a los distribuidores al por menor que no forman parte de ella. `OM` sería el operador mayorista y `dm`, el distribuidor minorista. Que cambie de una fecha a otra (apartado 1.8 del notebook) encaja con esta interpretación, pero no la confirma. No se usa como variable del producto, así que esta duda no afecta al análisis.
  - Los anexos se modificaron en 2020 y en diciembre de 2025 ([BOE-A-2025-25592](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-25592)), pero esas versiones se publican en la sede electrónica del Ministerio y no las hemos consultado. Los valores que aparecen en los datos coinciden con los de 2007.
- **Calidad en las fechas revisadas:** sin precios vacíos ni valores no numéricos, sin `IDEESS` duplicados. [AMPLIAR con el periodo completo cuando esté descargado.]

#### Pendiente

1. Valores de `Tipo Venta` y cambios de `Remisión` en el periodo completo (en el histórico del 10/01/2023 aparece `A` en 2 estaciones), en el EDA.
2. Inicio real del histórico y periodo descargado.
3. Comprobación de privacidad (campos que identifiquen a personas físicas).

#### Evidencias

- Notebook de revisión: `notebooks/01_python/01_revision_ministerio.ipynb`.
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

*Pendiente*

### 3.5 Disponibilidad de las fuentes a las 08:00

Qué dato de cada fuente está disponible cuando se emite la recomendación, a las 08:00 del día D ([D-03](../decisiones.md#d-03-criterio-de-evaluación)).

| Fuente | Fecha del dato | Cuándo se publica | Último dato disponible a las 08:00 de D |
| --- | --- | --- | --- |
| Ministerio, histórico | Precio vigente al cierre del día | De madrugada: entre las 00:08 y las 01:45 del día siguiente (observado el 08/12). Disponible antes de las 08:00 en festivo (08/12) y en laborable (10/12) | Cierre de D‑1 (o anterior si aún no está publicado) |
| Ministerio, precios actuales | Precio en el momento de la consulta | Cada media hora, según la nota del servicio | Precio de las 08:00 de D |
| Brent (EIA) | Precio *spot* de cada día de mercado (lunes a viernes) | Semanal: miércoles hacia las 19:00 CET (observado el 02/12 y el 09/12/2026, entre las 18:55 y las 19:10), con datos hasta el martes | Brent del martes de la última semana publicada: entre 2 (jueves) y 8 días (miércoles) de antigüedad |
| Tipo de cambio (BCE) | Tipo de referencia del día hábil (concertación de las 14:10–14:15 CET) | Diaria, hacia las 16:00 CET, salvo cierres de TARGET | Tipo del último día hábil publicado (de 1 a 5 días de antigüedad) |
| Festivos | — | [PENDIENTE, notebook 04 y ficha 3.4] | [PENDIENTE, notebook 04 y ficha 3.4] |

## 4. EDA y diagnóstico de calidad

*Pendiente*

## 5. Decisiones de limpieza

*Pendiente*

## 6. Validación y comparación antes/después

*Pendiente*

## 7. Conclusiones de viabilidad

*Pendiente*

## 8. Cómo ejecutar

*Pendiente*