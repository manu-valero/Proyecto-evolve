# Proyecto-evolve

Proyecto transversal (TFM) del máster de Data Science e IA de Evolve.

## Equipo

| Nombre y apellidos | Usuario de GitHub |
| --- | --- |
| Nerea Núñez Zarza | nernunnzar |
| Alberto Dávila de los Ríos | albertodavila95-byte |
| Manuel Valero Cayón | manu-valero |

## Producto

**«¿Reposto hoy?»** (nombre provisional): una herramienta que ayuda a profesionales con vehículo diésel a ahorrar en combustible recomendándoles la gasolinera más barata cercana, con los precios oficiales. La recomendación de repostar hoy o esperar a mañana queda como función secundaria. Alcance inicial: gasóleo A en la provincia de Sevilla, con datos desde el 01/01/2023 ([D-01](docs/decisiones.md#d-01-elección-de-la-idea-reposto-hoy), [D-02](docs/decisiones.md#d-02-alcance-inicial), [D-13](docs/decisiones.md#d-13-enfoque-del-producto-el-dónde-como-función-principal)).

## Estado

**Actividad 1 completada (13/12/2026).** Hemos confirmado el acceso a las fuentes, descargado y limpiado el histórico de precios del Ministerio (611.882 precios diarios de 470 gasolineras) y medido el ahorro potencial. Los datos hacen viable el producto con el foco en elegir gasolinera, que ahorra entre 36 y 47 €/mes frente a menos de 1 €/mes de esperar a mañana ([conclusiones de viabilidad](docs/entregas/01_python.md#74-conclusión-de-viabilidad)).

| Actividad | Documento | Código y resultados |
| --- | --- | --- |
| 0. Equipo e ideas | [`00_ideas.md`](docs/entregas/00_ideas.md) | — |
| 1. Python: fuentes, EDA y limpieza | [`01_python.md`](docs/entregas/01_python.md) | [Notebooks](notebooks/01_python/), [script de descarga](src/descarga_datos.py), [silver](data/silver/ministerio/) |

## Índice

- **Decisiones del proyecto:** [`docs/decisiones.md`](docs/decisiones.md)
- **Datos:** fuentes, obtención, variables y qué se sube al repositorio, en [`data/README.md`](data/README.md)
- **Evidencias** (capturas citadas en los documentos): [`docs/evidencias/`](docs/evidencias/)
- **Notebooks de la actividad 1:**
  - [`01_revision_ministerio`](notebooks/01_python/01_revision_ministerio.ipynb), [`02_revision_brent`](notebooks/01_python/02_revision_brent.ipynb), [`03_revision_bce`](notebooks/01_python/03_revision_bce.ipynb) y [`04_revision_festivos`](notebooks/01_python/04_revision_festivos.ipynb): revisión de cada fuente
  - [`05_eda_limpieza_ministerio`](notebooks/01_python/05_eda_limpieza_ministerio.ipynb): diagnóstico, limpieza, validación y silver
  - [`06_eda_preguntas_producto`](notebooks/01_python/06_eda_preguntas_producto.ipynb): cambios de precio y ahorro, sobre silver

## Cómo ejecutarlo

Requiere Python 3.14 y las dependencias de [`requirements.txt`](requirements.txt). Los pasos (entorno, descarga, limpieza y análisis) están en el [apartado 8 de `01_python.md`](docs/entregas/01_python.md#8-cómo-ejecutar).

## Fuentes de datos

- **Precios de carburantes:** Ministerio para la Transición Ecológica y el Reto Demográfico (Geoportal de Hidrocarburos).
- **Festivos:** basado en datos de la Agencia Estatal Boletín Oficial del Estado ([boe.es](https://www.boe.es)).
- **Tipo de cambio euro/dólar:** Banco Central Europeo.
- **Precio del Brent:** U.S. Energy Information Administration (EIA), con datos de Thomson Reuters; solo se suben extractos de revisión ([D-08](docs/decisiones.md#d-08-alternativa-al-brent-si-sus-condiciones-de-uso-no-se-aclaran)).

Condiciones de uso de cada fuente: [apartado 3 de `01_python.md`](docs/entregas/01_python.md#3-fichas-de-fuentes).
