"""
Bitácora automática de pruebas.

Cada lectura y cada fallo quedan escritos en un CSV. No es un adorno: el informe
comparativo de la actividad exige documentar el resultado de las mismas fotos en
cada una de las cuatro apps, y transcribir eso a mano invita a equivocarse y a
redondear a favor de la app que uno ya prefiere. Aquí la evidencia se escribe
sola, en el momento, con el porcentaje exacto y el tiempo real.

El archivo se guarda con BOM (utf-8-sig) y separador de punto y coma para que
Excel en español lo abra en columnas y con las tildes correctas.
"""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from .analisis import Lectura
from .dominios import CRISTALES, nombre_es

_RAIZ_APP = Path(__file__).resolve().parent.parent   # .../app_claude


def carpeta_registro() -> Path:
    """Dónde vive el CSV.

    Si la app está dentro del proyecto comparativo, la bitácora va a la carpeta
    compartida `informe/`, para que las cuatro apps escriban en el mismo sitio y
    la tabla del informe salga de un solo archivo. Si alguien clona solo esta app
    desde GitHub, cae en `registro/` y funciona igual sin configurar nada.
    """
    compartida = _RAIZ_APP.parent / "informe"
    destino = compartida if compartida.is_dir() else _RAIZ_APP / "registro"
    destino.mkdir(parents=True, exist_ok=True)
    return destino


def ruta_csv() -> Path:
    return carpeta_registro() / "registro_pruebas.csv"


_CABECERA = (
    ["fecha_hora", "app", "foto", "resultado", "emocion_es", "emocion_en",
     "confianza_pct"]
    + [f"pct_{c.nombre.lower()}" for c in CRISTALES]
    + ["rostros_detectados", "milisegundos", "ancho_px", "alto_px",
       "detector", "detalle"]
)


def _escribir(fila: list) -> Path:
    destino = ruta_csv()
    nuevo = not destino.exists()
    with destino.open("a", newline="", encoding="utf-8-sig") as f:
        escritor = csv.writer(f, delimiter=";")
        if nuevo:
            escritor.writerow(_CABECERA)
        escritor.writerow(fila)
    return destino


def registrar(lectura: Lectura, app: str = "app_claude",
              detector: str = "opencv") -> Path:
    """Anota una lectura exitosa."""
    fila = [
        datetime.now().isoformat(timespec="seconds"),
        app,
        lectura.ruta.name,
        "OK",
        nombre_es(lectura.dominante),
        lectura.dominante,
        f"{lectura.confianza:.2f}",
    ]
    fila += [f"{pct:.2f}" for _, pct in lectura.en_orden_canonico()]
    fila += [lectura.rostros_totales, lectura.milisegundos,
             lectura.tamano_imagen[0], lectura.tamano_imagen[1], detector, ""]
    return _escribir(fila)


def registrar_fallo(ruta: Path | str, motivo: str, detalle: str = "",
                    app: str = "app_claude", detector: str = "opencv") -> Path:
    """Anota un intento fallido.

    Los fallos son datos, no ruido: el criterio 4 de la rúbrica evalúa
    exactamente cómo responde cada app cuando no hay rostro.
    """
    fila = ([datetime.now().isoformat(timespec="seconds"), app,
             Path(ruta).name, motivo, "", "", ""]
            + ["" for _ in CRISTALES]
            + ["", "", "", "", detector, detalle[:300].replace("\n", " ")])
    return _escribir(fila)
