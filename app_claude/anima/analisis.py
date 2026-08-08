"""
El núcleo de lectura: DeepFace, y nada más.

Este módulo NO importa Tkinter ni sabe que existe una interfaz. Se puede probar
desde una terminal, desde un test o desde otro programa. Toda la conversación
con el modelo pasa por aquí; la ventana solo consume `Lectura` y excepciones.

Tres decisiones técnicas que conviene conocer:

1. La imagen se abre con Pillow y se entrega a DeepFace como arreglo numpy, NO
   como ruta de texto. DeepFace usa cv2.imread por dentro, y cv2.imread devuelve
   None en silencio cuando la ruta contiene tildes o eñes — algo habitual en un
   Escritorio en español. Pasar el arreglo elimina el problema de raíz.

2. Pillow entrega RGB y OpenCV asume BGR. Se invierte el orden de canales antes
   de entregar la imagen, para que el detector reciba lo que espera.

3. La orientación EXIF se aplica a mano: una foto tomada con celular puede venir
   acostada, y sobre una imagen girada el detector no encuentra el rostro.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from . import dominios

EXTENSIONES = (".jpg", ".jpeg", ".png", ".bmp", ".webp")


# ---------------------------------------------------------------------------
# ERRORES  (uno por causa; la interfaz decide cómo narrar cada uno)
# ---------------------------------------------------------------------------

class ErrorDeAnima(Exception):
    """Base de todos los fallos previstos de la lectura."""


class ImagenInvalida(ErrorDeAnima):
    """El archivo no existe, no es imagen o está corrupto."""


class SinRostro(ErrorDeAnima):
    """La imagen es válida pero no contiene ningún rostro detectable."""


class ModeloNoDisponible(ErrorDeAnima):
    """DeepFace no pudo cargarse o descargar sus pesos."""


# ---------------------------------------------------------------------------
# RESULTADO
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Rostro:
    """Recuadro de un rostro detectado, en píxeles de la imagen original."""

    x: int
    y: int
    ancho: int
    alto: int

    @property
    def area(self) -> int:
        return self.ancho * self.alto


@dataclass(frozen=True)
class Lectura:
    """Lo que el instrumento leyó en un retrato."""

    ruta: Path
    emociones: dict[str, float]   # clave de DeepFace -> porcentaje 0..100
    dominante: str                # clave de la emoción más fuerte
    rostro: Rostro                # rostro principal (el de mayor área)
    rostros_totales: int
    milisegundos: int
    tamano_imagen: tuple[int, int] = field(default=(0, 0))

    @property
    def confianza(self) -> float:
        """Porcentaje de la emoción dominante."""
        return self.emociones.get(self.dominante, 0.0)

    def ordenadas(self) -> list[tuple[dominios.Cristal, float]]:
        """Los siete cristales de mayor a menor porcentaje."""
        pares = [(dominios.por_clave(k), v) for k, v in self.emociones.items()]
        return sorted(pares, key=lambda p: p[1], reverse=True)

    def en_orden_canonico(self) -> list[tuple[dominios.Cristal, float]]:
        """Los siete cristales en el orden fijo de `dominios.CRISTALES`.

        Se usa para el CSV: columnas estables entre corridas y entre apps.
        """
        return [(c, self.emociones.get(c.clave, 0.0))
                for c in dominios.CRISTALES]


# ---------------------------------------------------------------------------
# CARGA DE IMAGEN
# ---------------------------------------------------------------------------

def abrir_imagen(ruta: str | Path) -> Image.Image:
    """Abre un archivo como imagen RGB con la orientación EXIF ya aplicada.

    Lanza ImagenInvalida ante cualquier archivo que no se pueda interpretar.
    """
    ruta = Path(ruta)
    if not ruta.exists():
        raise ImagenInvalida(f"El archivo no existe: {ruta}")
    try:
        img = Image.open(ruta)
        img.load()                            # fuerza la lectura: detecta truncados
        img = ImageOps.exif_transpose(img)    # los celulares guardan la rotación aquí
        return img.convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImagenInvalida(f"No se pudo leer la imagen: {exc}") from exc


def _a_bgr(img: Image.Image) -> np.ndarray:
    """Pillow (RGB) -> arreglo numpy en BGR, que es lo que espera OpenCV."""
    return np.asarray(img)[:, :, ::-1].copy()


# ---------------------------------------------------------------------------
# MOTOR
# ---------------------------------------------------------------------------

_DeepFace = None  # se importa perezosamente: importar TensorFlow tarda segundos


def preparar_motor() -> None:
    """Importa DeepFace y calienta el modelo de emociones.

    Equivale a `importar_motor()` seguido de `calentar_motor()`. La interfaz usa
    los dos tramos por separado; el baseline y las pruebas, este atajo.
    Es seguro llamarla varias veces.
    """
    importar_motor()
    calentar_motor()


def importar_motor() -> None:
    """Primer tramo: importar DeepFace (y con él, TensorFlow).

    Es el tramo caro, unos tres segundos. Está separado del calentamiento para
    que la interfaz pueda repintarse entre ambos: un bloqueo largo y continuo
    hace que Windows declare la ventana "no responde" y la reemplace por un
    rectángulo vacío, tapando justo el mensaje que explica la espera.
    """
    global _DeepFace
    if _DeepFace is not None:
        return
    try:
        from deepface import DeepFace  # import perezoso a propósito
    except Exception as exc:           # ImportError, y también fallos de TF/Keras
        raise ModeloNoDisponible(str(exc)) from exc
    _DeepFace = DeepFace


def calentar_motor() -> None:
    """Segundo tramo: construir el grafo del modelo y descargar los pesos.

    Un lienzo negro de 224x224 basta para forzarlo, sin depender de ninguna foto
    del usuario.
    """
    if _DeepFace is None:
        importar_motor()
    try:
        lienzo = np.zeros((224, 224, 3), dtype=np.uint8)
        _DeepFace.analyze(img_path=lienzo, actions=["emotion"],
                          enforce_detection=False, silent=True)
    except Exception as exc:
        raise ModeloNoDisponible(str(exc)) from exc


def motor_listo() -> bool:
    return _DeepFace is not None


def analizar(ruta: str | Path, detector: str = "opencv") -> Lectura:
    """Lee las emociones de un retrato.

    Args:
        ruta: archivo de imagen a analizar.
        detector: backend de detección facial de DeepFace. 'opencv' es el más
            rápido en CPU y suficiente para retratos frontales, que es el caso
            de uso de la actividad.

    Returns:
        Una `Lectura` con los siete porcentajes, la emoción dominante y el
        recuadro del rostro principal.

    Raises:
        ImagenInvalida: el archivo no se pudo abrir como imagen.
        SinRostro: la imagen es válida pero no hay rostro detectable.
        ModeloNoDisponible: DeepFace no pudo cargarse o descargar sus pesos.
    """
    imagen = abrir_imagen(ruta)
    preparar_motor()

    inicio = time.perf_counter()
    try:
        crudo = _DeepFace.analyze(
            img_path=_a_bgr(imagen),
            actions=["emotion"],
            detector_backend=detector,
            enforce_detection=True,   # sin rostro -> error, que es lo que queremos
            silent=True,
        )
    except ValueError as exc:
        # DeepFace comunica la ausencia de rostro con un ValueError de texto
        # libre. Distinguimos ese caso concreto para poder dar un mensaje útil
        # en vez de un traceback genérico.
        if "face could not be detected" in str(exc).lower():
            raise SinRostro(str(exc)) from exc
        raise ModeloNoDisponible(str(exc)) from exc
    except ErrorDeAnima:
        raise
    except Exception as exc:
        raise ModeloNoDisponible(str(exc)) from exc
    transcurrido = int((time.perf_counter() - inicio) * 1000)

    if not crudo:
        raise SinRostro("DeepFace no devolvió ningún rostro.")

    # DeepFace devuelve una LISTA (una entrada por rostro) desde la versión
    # 0.0.79. Tomamos el rostro de mayor área como principal, que es el criterio
    # natural cuando hay varias personas en la foto.
    caras = crudo if isinstance(crudo, list) else [crudo]
    principal = max(caras, key=lambda c: _area_de(c.get("region", {})))

    region = principal.get("region", {}) or {}
    rostro = Rostro(x=int(region.get("x", 0)), y=int(region.get("y", 0)),
                    ancho=int(region.get("w", 0)), alto=int(region.get("h", 0)))
    if rostro.area <= 0:
        raise SinRostro("El rostro detectado no tiene área válida.")

    emociones = {str(k).lower(): round(float(v), 2)
                 for k, v in (principal.get("emotion") or {}).items()}
    if not emociones:
        raise ModeloNoDisponible("DeepFace no devolvió porcentajes de emoción.")

    dominante = str(principal.get("dominant_emotion")
                    or max(emociones, key=emociones.get)).lower()

    return Lectura(ruta=Path(ruta), emociones=emociones, dominante=dominante,
                   rostro=rostro, rostros_totales=len(caras),
                   milisegundos=transcurrido, tamano_imagen=imagen.size)


def _area_de(region: dict) -> int:
    return int(region.get("w", 0)) * int(region.get("h", 0))
