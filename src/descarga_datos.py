"""Descarga del histórico diario de precios del gasóleo A en Sevilla (Ministerio).

Qué hace
    Pide al servicio REST del Ministerio el histórico de cada día y guarda la
    respuesta SIN MODIFICAR en data/raw/ministerio/AAAA-MM-DD.json.

Cómo se usa (desde la raíz del repositorio)
    python src/descarga_datos.py                      # del 01/01/2023 hasta ayer
    python src/descarga_datos.py --hasta 2026-12-10   # periodo de la entrega de la actividad 1

Detalles
    - Se puede interrumpir y volver a lanzar: salta los días ya descargados.
    - Si un día llega vacío (el Ministerio aún no lo ha publicado, o no hay
      histórico), NO se guarda; así, al repetir más tarde, se vuelve a pedir.
    - Dominio alternativo primero y oficial si falla (decisión D-10).
    - Sin claves ni registro: el servicio es público.

Origen de los datos: Ministerio para la Transición Ecológica y el Reto
Demográfico (Geoportal de Hidrocarburos).
"""
import argparse
import json
import logging
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# --- Configuración (alcance: decisión D-02) ---------------------------------
PROVINCIA = 41  # Sevilla
PRODUCTO = 4    # Gasóleo A habitual
DOMINIOS = [  # orden de consulta (D-10)
    "https://energia.serviciosmin.gob.es",      # alternativo
    "https://sedeaplicaciones.minetur.gob.es",  # oficial, como respaldo
]
RUTA = (
    "/ServiciosRESTCarburantes/PreciosCarburantes/EstacionesTerrestresHist/"
    "FiltroProvinciaProducto/{dia}/{provincia}/{producto}"
)
RAIZ = Path(__file__).resolve().parents[1]
CARPETA_RAW = RAIZ / "data" / "raw" / "ministerio"


def crear_sesion():
    """Sesión HTTP que pide JSON y reintenta ante fallos de conexión o 5xx."""
    sesion = requests.Session()
    sesion.headers.update({
        "Accept": "application/json",
        "User-Agent": "ReposteHoy/0.1 (proyecto academico)"
    })
    reintentos = Retry(total=3, backoff_factor=1, status_forcelist=[429,500, 502, 503, 504])
    sesion.mount("https://", HTTPAdapter(max_retries=reintentos))
    return sesion


def consultar_dia(sesion, dia):
    """Devuelve el JSON de un día (dict), o None si ningún dominio responde."""
    ruta = RUTA.format(dia=dia.strftime("%d-%m-%Y"), provincia=PROVINCIA, producto=PRODUCTO)
    for dominio in DOMINIOS:
        try:
            respuesta = sesion.get(dominio + ruta, timeout=60)
            respuesta.raise_for_status()
            return respuesta.json()
        except (requests.RequestException, ValueError) as error:
            logging.warning("%s falló para %s: %s", dominio, dia, error)
    return None


def descargar(desde, hasta, carpeta=CARPETA_RAW, pausa=0.3):
    """Descarga cada día del rango y devuelve un resumen del resultado."""
    carpeta.mkdir(parents=True, exist_ok=True)
    sesion = crear_sesion()
    resumen = {"descargados": 0, "ya_existian": 0, "vacios": [], "fallos": []}
    dia = desde
    while dia <= hasta:
        destino = carpeta / f"{dia:%Y-%m-%d}.json"
        if destino.exists():
            resumen["ya_existian"] += 1
        else:
            datos = consultar_dia(sesion, dia)
            if datos is None:
                resumen["fallos"].append(f"{dia:%Y-%m-%d}")
            elif not datos.get("ListaEESSPrecio"):
                resumen["vacios"].append(f"{dia:%Y-%m-%d}")
            else:
                destino.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
                resumen["descargados"] += 1
            time.sleep(pausa)  # no saturar el servicio
        dia += timedelta(days=1)
    return resumen


def cargar_raw(carpeta=CARPETA_RAW):
    """Lee todos los JSON descargados y devuelve UN DataFrame (todo como texto).

    Añade tres columnas:
      - fecha_consulta: la del nombre del fichero, es decir, el día que pedimos.
      - fecha_cabecera: el campo 'Fecha' que devuelve el servicio (para comprobar
        que coincide con la anterior).
      - fecha_descarga: cuándo se guardó el fichero. Importa por la decisión D-09:
        el histórico solo da el PRECIO (y Tipo Venta y Remisión) de la fecha
        consultada; rótulo, dirección, horario, etc. son los vigentes el día de
        la descarga.
    """
    tablas = []
    for fichero in sorted(carpeta.glob("*.json")):
        datos = json.loads(fichero.read_text(encoding="utf-8"))
        tabla = pd.DataFrame(datos["ListaEESSPrecio"])
        tabla.insert(0, "fecha_consulta", fichero.stem)
        tabla.insert(1, "fecha_cabecera", datos.get("Fecha"))
        tabla.insert(2, "fecha_descarga", datetime.fromtimestamp(fichero.stat().st_mtime).strftime("%Y-%m-%d"))
        tablas.append(tabla)
    if not tablas:
        raise FileNotFoundError(f"No hay JSON en {carpeta}. Ejecuta antes la descarga.")
    return pd.concat(tablas, ignore_index=True)


def _fecha(texto):
    return datetime.strptime(texto, "%Y-%m-%d").date()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--desde", type=_fecha, default=date(2023, 1, 1))
    parser.add_argument("--hasta", type=_fecha, default=date.today() - timedelta(days=1))
    args = parser.parse_args()

    resultado = descargar(args.desde, args.hasta)
    print(f"Descargados ahora:  {resultado['descargados']}")
    print(f"Ya existían:        {resultado['ya_existian']}")
    print(f"Días vacíos ({len(resultado['vacios'])}): {resultado['vacios'][:10]}{' ...' if len(resultado['vacios']) > 10 else ''}")
    print(f"Fallos de conexión ({len(resultado['fallos'])}): {resultado['fallos'][:10]}")
    print(f"Fecha de esta descarga: {date.today():%d/%m/%Y} (apúntala: rótulo, horario, etc. son los de este día)")
