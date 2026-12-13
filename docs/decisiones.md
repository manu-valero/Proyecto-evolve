# Registro de decisiones

Este documento recoge las decisiones relevantes del proyecto y su motivo. Si una decisión cambia, no se borra: se marca como **Sustituida** y se añade una nueva entrada que la referencia.

**Estados:** `Provisional` (pendiente de confirmar con datos) · `Vigente` · `Pendiente` (aún no redactada) · `Sustituida por D-XX`

| ID | Decisión | Actividad | Estado |
| --- | --- | --- | --- |
| [D-01](#d-01-elección-de-la-idea-reposto-hoy) | Elección de la idea: «¿Reposto hoy?» | 1 | Vigente |
| [D-02](#d-02-alcance-inicial) | Alcance: gasóleo A, provincia de Sevilla, horizonte de 1 día | 1 | Vigente |
| [D-03](#d-03-criterio-de-evaluación) | Criterio de evaluación: sin información futura y con partición temporal | 1 | Vigente |
| [D-04](#d-04-medición-del-valor-para-el-usuario) | Medición del valor: ahorro de «dónde» y «cuándo», pendiente de contrastar con usuarios | 1 | Vigente |
| [D-05](#d-05-brent-y-tipo-de-cambio-a-las-0800) | Incorporación del Brent y del tipo de cambio según lo disponible a las 08:00 | 1 | Pendiente |
| [D-06](#d-06-dominio-de-respaldo-del-ministerio) | Dominio de respaldo del Ministerio | 1 | Sustituida por D-10 |
| [D-07](#d-07-respaldo-del-bce) | Respaldo del BCE ante fallos de la API | 1 | Vigente |
| [D-08](#d-08-alternativa-al-brent-si-sus-condiciones-de-uso-no-se-aclaran) | Alternativa al Brent si sus condiciones de uso no se aclaran | 1 | Provisional |
| [D-09](#d-09-atributos-de-las-estaciones) | Atributos de las estaciones: precio, `Tipo Venta` y `Remisión` por día; el resto, actuales | 1 | Vigente |
| [D-10](#d-10-orden-de-los-dominios-del-ministerio) | Orden de los dominios del Ministerio: primero el alternativo | 1 | Vigente |
| [D-11](#d-11-festivos-locales-fuera-del-alcance-inicial) | Festivos locales fuera del alcance inicial | 1 | Vigente |
| [D-12](#d-12-qué-datos-se-suben-al-repositorio) | Qué datos se suben al repositorio: silver del Ministerio sí; raw no | 1 | Vigente |
| [D-13](#d-13-enfoque-del-producto-el-dónde-como-función-principal) | Enfoque del producto: el «dónde» como función principal | 1 | Vigente |

---

## D-01. Elección de la idea: «¿Reposto hoy?»

**Decisión:** de las tres ideas de la [actividad 0](entregas/00_ideas.md), continuamos con la idea 2, «¿Reposto hoy?». La elección es provisional y se confirmará al cerrar la actividad 1, antes de empezar SQL.

**Motivo:**
- **Idea 2 (elegida):** plantea una decisión acotada (repostar hoy o esperar) y dispone de un histórico oficial diario cuyo acceso hemos comprobado para la provincia de Sevilla. Los datos se siguen publicando cada día, lo que permitirá actualizar el producto en fases posteriores.
- **Idea 1 (descartada):** BDG2 no contiene reformas documentadas. Una reforma simulada permite ensayar el cálculo, pero no demuestra el ahorro de una intervención real, y no tenemos acceso a un edificio con una reforma documentada.
- **Idea 3 (descartada):** los recuentos publicados de sanciones no permiten predecir el riesgo de una empresa sin conocer qué empresas están expuestas o han sido inspeccionadas y sus características.

**Revisar si:** el histórico presenta huecos o fallos que impidan usarlo, o el ahorro potencial medido en la actividad 1 es demasiado pequeño para interesar al usuario (ver D-04).

**Confirmada al cerrar la actividad 1 (13/12/2026):** el histórico es utilizable y el ahorro de elegir gasolinera es suficiente. El del «cuándo» es muy pequeño, así que cambia el enfoque del producto, no la idea ([D-13](#d-13-enfoque-del-producto-el-dónde-como-función-principal)).

---

## D-02. Alcance inicial

**Decisión:**

| Parámetro | Valor |
| --- | --- |
| Carburante | Gasóleo A |
| Zona | Provincia de Sevilla (ID 41), con foco en Sevilla capital y su área metropolitana |
| Momento de la recomendación | 08:00 del día D |
| Horizonte de predicción | 1 día: ¿el precio de mañana será menor que el de hoy? |
| Periodo descargado | Del 01/01/2023 hasta la fecha de descarga. 2023 se usa: el EDA muestra que es comparable con 2024 y 2025 |

**Motivo:**
- **Gasóleo A:** es el carburante de nuestro usuario principal, que trabaja con furgonetas y vehículos diésel.
- **Sevilla:** ya hemos comprobado el acceso a sus datos y el volumen es manejable para revisar el proceso.
- **08:00:** supuesto de producto: el usuario consulta la herramienta antes de empezar la ruta. Se validará en las entrevistas.
- **Horizonte de 1 día:** responde directamente a la pregunta «¿reposto hoy o mañana?» y se compara de forma directa con la referencia «mañana costará lo mismo que hoy». Un horizonte de 2 días queda como posible ampliación.
- **Desde 2023:** priorizamos los años recientes. Con 2024 hasta hoy tenemos casi tres años de datos, suficientes para entrenar y evaluar (ver D-03). Descargamos también 2023, que cuesta poco más, para disponer de un año completo adicional si el EDA muestra que es comparable con los siguientes.
- **Sin 2022:** entre abril y diciembre de 2022 estuvo vigente la bonificación general de 20 céntimos por litro y hubo una subida de precios excepcional, por lo que ese año no representa el mercado actual.

**Revisar si:** en Sevilla hay muy pocos cambios de precio (en ese caso ampliaríamos la zona), o el EDA muestra que 2023 se comporta de forma distinta a 2024–2026 o que el periodo es insuficiente.

**Comprobado en el EDA (13/12/2026):** la zona y el periodo se mantienen. El precio cambia en el 25 % de los días, así que no hace falta ampliar la zona, y 2023 se comporta como 2024 y 2025 en frecuencia de cambios y en ahorro ([apartado 7.1 de `01_python.md`](entregas/01_python.md#71-respuesta-a-las-preguntas-del-apartado-1)). El horizonte de 1 día se mantiene para la función secundaria del «cuándo» ([D-13](#d-13-enfoque-del-producto-el-dónde-como-función-principal)).

---

## D-03. Criterio de evaluación

**Decisión:**
1. **Sin información futura.** Cada previsión usará solo datos que estuvieran publicados a las 08:00 del día D. El histórico del Ministerio guarda para la fecha D el precio al cierre de ese día, por lo que el último precio utilizable a las 08:00 es el de D‑1. Para el Brent y el tipo de cambio se usa el último valor publicado a esa hora, que puede ser más antiguo por su calendario de publicación (ver D-05).
2. **Partición temporal.** Entrenaremos con un periodo y evaluaremos con otro posterior, nunca con días mezclados al azar. Reparto orientativo, a concretar en la actividad 4: entrenamiento 2024–2025 (desde 2023 si el EDA lo justifica), validación del primer semestre de 2026 y test del resto de 2026.
3. **Referencia mínima.** Todo modelo deberá superar la regla «mañana costará lo mismo que hoy».

**Motivo:** el producto real solo dispondrá de datos del pasado en el momento de recomendar. Si se usan precios de cierre del mismo día o se mezclan días al azar, el modelo «ve el futuro» y los resultados parecen mejores de lo que serán en uso real.

**Implementación:** en la actividad 1 documentamos cuándo está disponible cada fuente y conservamos sus fechas originales en silver. Los desfases se construirán en gold (actividad 2) y la partición en el experimento (actividad 4).

**Revisar si:** la comprobación de la hora de publicación del histórico del Ministerio muestra que no está disponible a tiempo para las 08:00, o si el calendario de publicación del Brent o del BCE cambia.

---

## D-04. Medición del valor para el usuario

**Decisión:** mediremos el ahorro potencial en €/L y en €/mes, distinguiendo dos fuentes de ahorro, y lo contrastaremos con 2–3 profesionales.

| Ahorro | Cómo se calcula | Qué indica |
| --- | --- | --- |
| **Dónde** | Cada día y municipio: precio mediano - precio más barato | Lo que se gana eligiendo bien la gasolinera |
| **Cuándo** | Cada día y estación: precio de hoy - precio de mañana, si mañana es más barato (si no, 0) | El máximo que se ganaría acertando siempre; es el techo de lo que puede aportar la predicción |

Para pasarlo a €/mes usaremos como **supuesto inicial** un vehículo de trabajo que consume unos **400 L/mes**. Este supuesto se ajustará con las entrevistas.

**Motivo:** que un modelo supere la referencia no basta para que un profesional cambie su forma de repostar. Necesitamos saber si el ahorro es suficiente para compensar esperar o desplazarse, y cuál de las dos fuentes de ahorro debe destacar el producto.

**Revisar si:** las entrevistas muestran otro consumo típico o que el usuario no esperaría ni se desviaría por ese ahorro.

---

## D-05. Brent y tipo de cambio a las 08:00

**Decisión:** *pendiente de redactar.* Hay que decidir cómo se incorporan el Brent y el tipo de cambio según lo que se conoce a las 08:00 del día D, teniendo en cuenta que el Brent se publica con retraso semanal y que las dos series tienen calendarios distintos.

**Motivo:** pendiente. El Brent y el BCE ya están revisados (fichas 3.2 y 3.3), pero no se procesan en esta entrega. Se redactará cuando se procesen.

---

## D-06. Dominio de respaldo del Ministerio

> **Sustituida por [D-10](#d-10-orden-de-los-dominios-del-ministerio)**: se mantienen los dos dominios, pero se consulta primero el alternativo.

**Decisión:** consultar primero `sedeaplicaciones.minetur.gob.es` y, si falla tras tres reintentos, `energia.serviciosmin.gob.es`, que ofrece el mismo servicio y la misma ruta.

**Motivo:** el dominio oficial cortó las conexiones desde Python el 28/11/2026, aunque respondía en el navegador. El dominio alternativo devolvió la misma lista de estaciones en la consulta del 01/10/2026 (440 estaciones). Su `Nota` llega con la tilde mal codificada, sin efecto en el análisis. El 29/11 a las 23:23 respondió el dominio oficial; el 30/11 y el 01/12, el alternativo.

**Revisar si:** el dominio oficial deja de fallar, o el alternativo cambia su contenido.

---

## D-07. Respaldo del BCE

**Decisión:** la descarga usa la API del Data Portal con reintentos y, si falla, el fichero `eurofxref-hist.zip` de la web principal del BCE.

**Motivo:** la API respondió `503 Service Temporarily Unavailable` el 01/12/2026 hacia las 13:30 (captura `bce_api_503_2026-12-01.png`), y se resolvió minutos después.

**Estado:** Vigente. El respaldo se comprobó el 02/12/2026: el zip se lee correctamente y sus valores del 27/11, 30/11, 01/12 y 02/12 coinciden con la API y con la página de la serie (captura `bce_zip_comprobacion_2026-12-02.png`).

**Revisar si:** la API vuelve a fallar con frecuencia, o el zip no contiene la serie en el mismo formato.

---

## D-08. Alternativa al Brent si sus condiciones de uso no se aclaran

**Decisión:** el Brent se mantiene como variable predictora en el análisis y en el experimento del proyecto académico. Si la EIA o el titular del dato no confirman que puede usarse en el producto y publicarse el extracto del repositorio:
1. se retira del repositorio el extracto `data/revision/brent_eia_publicacion_2026-11-25_desde_2023.csv` y se conservan solo el código de descarga y las instrucciones;
2. la versión del producto usa un modelo sin el Brent, construido solo con fuentes de reutilización clara: el histórico del Ministerio, el tipo de cambio del BCE y el calendario.

Para saber qué supone prescindir del Brent, en la actividad 4 se comparará el modelo con y sin él.

**Motivo:** la EIA publica la serie como dominio público, pero su página de la serie atribuye el dato a Thomson Reuters, y la página *Copyrights and Reuse* advierte de que esos materiales requieren permiso del titular más allá del uso legítimo (ficha 3.2 de [`01_python.md`](entregas/01_python.md#32-precio-del-petróleo-brent-eia)). El enunciado pide que, si las condiciones no están claras, se documente la duda y se proponga una alternativa cuyo uso esté permitido. El Brent es una variable predictora, no el dato central del producto, así que el producto puede funcionar sin él.

**Revisar si:**
- La EIA (`infoctr@eia.gov`) o el titular responden. Si permiten el uso, D-08 queda sin efecto; si lo deniegan, se aplica.
- La comparación de la actividad 4 muestra que el Brent mejora claramente el modelo. En ese caso hay que buscar una fuente de precios del crudo o de los carburantes al por mayor con reutilización permitida, todavía sin identificar.

---

## D-09. Atributos de las estaciones

**Decisión:** en silver, los datos del Ministerio se separan en dos tablas según el momento al que corresponde cada dato:
- `precios_diarios`: una fila por estación y día, con el precio, `Tipo Venta` y `Remisión`, que son de esa fecha;
- `estaciones`: una fila por `IDEESS`, con los atributos descriptivos (rótulo, dirección, municipio, coordenadas, horario y margen) de la descarga más reciente y su fecha de descarga.

El rótulo solo se usará como variable predictora si el EDA lo justifica. En ese caso se declarará que es la marca actual de la estación, no la que tenía en cada fecha.

**Motivo:** el histórico devuelve el precio de la fecha consultada, pero los atributos descriptivos actuales de la estación (apartado 1.8 del [notebook del Ministerio](../notebooks/01_python/01_revision_ministerio.ipynb) y ficha 3.1 de [`01_python.md`](entregas/01_python.md#31-servicio-rest-de-precios-de-carburantes-ministerio)). No hay una historia de esos atributos que conservar. Repetirlos en cada fila diaria daría a entender que sí la hay.

**Revisar si:** el Ministerio publica atributos históricos o aparece otra fuente con la marca de cada estación por fecha.

---

## D-10. Orden de los dominios del Ministerio

**Decisión:** la descarga del histórico (`src/descarga_datos.py`) consulta primero `energia.serviciosmin.gob.es` y, si falla tras tres reintentos, el dominio oficial `sedeaplicaciones.minetur.gob.es`. El notebook de revisión del Ministerio conserva el orden de D-06, porque es la evidencia de la revisión.

**Motivo:** en las pruebas posteriores a D-06 el dominio oficial no respondió y el alternativo sí. Con el oficial primero, cada día de la descarga esperaba a que agotara sus reintentos, y la descarga completa (unos 1.440 días) tardaba demasiado. Los dos dominios devuelven los mismos datos (D-06).

**Revisar si:** el alternativo deja de responder o cambia su contenido, o el oficial vuelve a responder de forma estable.

Sustituye a [D-06](#d-06-dominio-de-respaldo-del-ministerio).

---

## D-11. Festivos locales fuera del alcance inicial

**Decisión:** en esta versión solo se usan los festivos nacionales y autonómicos de Andalucía, tomados de la resolución anual del BOE ([ficha 3.4](entregas/01_python.md#34-festivos)). Los festivos locales (hasta dos por municipio) quedan fuera.

**Motivo:**
- **La zona de datos es toda la provincia** ([D-02](#d-02-alcance-inicial)): 470 estaciones en 97 municipios entre 2023 y 2026. Cada municipio tiene sus propios festivos locales, así que serían unas 800 fechas distintas, y cada una solo afecta a las estaciones de su municipio. Por ejemplo, los de Sevilla capital afectarían a 77 estaciones (16 %). Los nacionales y autonómicos, en cambio, afectan a todas a la vez.
- **Fuente distinta:** los festivos locales no aparecen en la resolución del BOE. Se publican en una orden anual de la Junta de Andalucía en el BOJA, en otro formato, y varios son móviles (por ejemplo, los ligados a la Feria o al Corpus), así que habría que revisarlos año a año.

**Limitación que asumimos:** en las estaciones de cada municipio hay dos días al año que no se marcan como festivos.

**Revisar si (ampliación futura):**
- el EDA o el modelo muestran que los festivos influyen en el precio, de forma que merezca la pena afinar el calendario por municipio. Se empezaría por los municipios con más estaciones: Sevilla capital (77), Alcalá de Guadaíra (28) y Dos Hermanas (25);
- se reduce la zona de datos de D-02 a unos pocos municipios. En ese caso se incorporarían sus festivos locales desde la orden anual de la Junta de Andalucía.

---

## D-12. Qué datos se suben al repositorio

**Decisión:**

| Carpeta | ¿En Git? | Motivo |
| --- | --- | --- |
| `data/raw/` | No | Ocupa 254 MB en 1.438 ficheros, se regenera con `src/descarga_datos.py` y cambia en cada descarga, porque los atributos de las estaciones son los del día en que se descarga ([D-09](#d-09-atributos-de-las-estaciones)) |
| `data/silver/ministerio/` | Sí | Son dos ficheros parquet de alrededor de 1 MB. Permiten ejecutar los análisis sin descargar los 1.440 días. Las condiciones de reutilización del Ministerio permiten redistribuir los datos citando la fuente ([ficha 3.1](entregas/01_python.md#31-servicio-rest-de-precios-de-carburantes-ministerio)) |
| `data/revision/` | Sí, salvo el `.xls` del Brent | Son muestras pequeñas que sirven de evidencia. El `.xls` completo no se sube porque el dato es de Thomson Reuters ([D-08](#d-08-alternativa-al-brent-si-sus-condiciones-de-uso-no-se-aclaran)) |

**Motivo:** Git debe guardar el código, la documentación y lo que no se puede regenerar con facilidad. El raw se regenera con el script y, por su tamaño y porque cambia en cada descarga, solo haría crecer el repositorio. Silver es pequeño, es el resultado de nuestra limpieza y permite revisar el trabajo sin repetir una descarga de 30 a 50 minutos.

**Revisar si:** silver crece mucho (por ejemplo, al añadir más provincias o productos), cambian las condiciones de reutilización de alguna fuente o se incorporan a silver datos que no se puedan redistribuir, como el Brent.

---

## D-13. Enfoque del producto: el «dónde» como función principal

**Decisión:**
- La función principal del producto es **recomendar la gasolinera más barata cercana**, con el ahorro estimado frente al precio habitual de la zona.
- La recomendación «repostar hoy o esperar a mañana» (el «cuándo») queda como **función secundaria**. Su valor se medirá en la actividad 4 frente a la referencia de [D-03](#d-03-criterio-de-evaluación); si no la supera, se descarta.
- Qué se predice para el «dónde» se define en la actividad 3 (por ejemplo, qué gasolineras serán las más baratas en los próximos días).
- **Posible ampliación:** combinar el «dónde» con la ruta prevista del usuario. Si al día siguiente pasa por una zona con gasolineras más baratas, recomendarle esperar. El ahorro seguiría viniendo de elegir gasolinera, y como el precio de cada estación apenas cambia de un día a otro, el de hoy sirve de estimación para mañana. Requiere conocer la ruta del usuario, que no está en nuestros datos; se validará en las entrevistas.
- El nombre «¿Reposto hoy?» se mantiene como provisional y puede cambiar para reflejar el nuevo enfoque.

**Motivo:** en el EDA de la actividad 1 ([apartado 7 de `01_python.md`](entregas/01_python.md#7-conclusiones-de-viabilidad)), elegir bien la gasolinera ahorra entre 36 y 47 €/mes (municipio o 3–5 km, con 400 L/mes), mientras que el «cuándo», aun acertando todos los días, ahorra menos de 1 €/mes: el precio de cada estación cambia en el 25 % de los días y casi siempre en 1 céntimo. El «Revisar si» de [D-01](#d-01-elección-de-la-idea-reposto-hoy) pedía revisar la idea si el ahorro era demasiado pequeño; lo es para el «cuándo», no para el «dónde». Decidido por el equipo el 13/12/2026.

**Revisar si:** las entrevistas muestran que el usuario no se desviaría por ese ahorro, o el modelo de la actividad 4 muestra que el «cuándo» aporta más de lo esperado (por ejemplo, con otro horizonte o en periodos de subidas fuertes).

---

## Plantilla

```markdown
## D-XX. Título breve

**Decisión:** qué se decide.

**Motivo:** por qué, con enlaces a datos, resultados o pruebas cuando existan.

**Revisar si:** qué nos haría cambiarla. (Si sustituye a otra: «Sustituye a D-XX».)
```