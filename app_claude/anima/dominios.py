"""
Los siete cristales.

DeepFace devuelve etiquetas en inglés ("happy", "sad", …). Este módulo es la
única frontera entre ese vocabulario técnico y lo que ve el usuario: nombre en
español, color del cristal, runa grabada y la señal facial que delata la emoción.

La correspondencia rúnica no es decorativa al azar: cada runa se eligió por su
significado histórico documentado en el Futhark Antiguo, no por su forma.
"""

from __future__ import annotations

from dataclasses import dataclass

from . import config as cfg


@dataclass(frozen=True)
class Cristal:
    """Una de las siete emociones universales, en el idioma del instrumento."""

    clave: str          # etiqueta cruda de DeepFace
    nombre: str         # nombre en español para el usuario
    runa: str           # glifo del Futhark Antiguo grabado en el cristal
    runa_nombre: str
    runa_sentido: str
    color: str
    senal: str          # señal clave en el rostro (del material de apoyo)


# Orden canónico: el mismo en la interfaz, en el CSV y en la lámina exportada,
# para que las comparaciones entre apps sean fila a fila.
CRISTALES: tuple[Cristal, ...] = (
    Cristal(
        clave="happy", nombre="Feliz",
        runa="ᚹ", runa_nombre="Wunjo", runa_sentido="la dicha",
        color=cfg.COLOR_FELIZ,
        senal="Comisuras hacia arriba, mejillas elevadas.",
    ),
    Cristal(
        clave="sad", nombre="Triste",
        runa="ᛁ", runa_nombre="Isa", runa_sentido="el hielo, lo detenido",
        color=cfg.COLOR_TRISTE,
        senal="Comisuras hacia abajo, ceño suavemente fruncido.",
    ),
    Cristal(
        clave="angry", nombre="Enojado",
        runa="ᚦ", runa_nombre="Thurisaz", runa_sentido="la fuerza que destruye",
        color=cfg.COLOR_ENOJADO,
        senal="Cejas juntas y bajas, labios apretados.",
    ),
    Cristal(
        clave="fear", nombre="Miedo",
        runa="ᚺ", runa_nombre="Hagalaz", runa_sentido="el granizo, la ruina súbita",
        color=cfg.COLOR_MIEDO,
        senal="Cejas elevadas y juntas, ojos muy abiertos.",
    ),
    Cristal(
        clave="surprise", nombre="Sorpresa",
        runa="ᛈ", runa_nombre="Perthro", runa_sentido="lo oculto, el azar",
        color=cfg.COLOR_SORPRESA,
        senal="Cejas elevadas, boca abierta, ojos grandes.",
    ),
    Cristal(
        clave="disgust", nombre="Disgusto",
        runa="ᚾ", runa_nombre="Nauthiz", runa_sentido="la aflicción, la carencia",
        color=cfg.COLOR_DISGUSTO,
        senal="Nariz arrugada, labio superior elevado.",
    ),
    Cristal(
        clave="neutral", nombre="Neutral",
        runa="ᛃ", runa_nombre="Jera", runa_sentido="el ciclo, el equilibrio",
        color=cfg.COLOR_NEUTRAL,
        senal="Sin expresión marcada, estado base.",
    ),
)

_POR_CLAVE = {c.clave: c for c in CRISTALES}
CLAVES = tuple(c.clave for c in CRISTALES)


def por_clave(clave: str) -> Cristal:
    """Cristal correspondiente a una etiqueta de DeepFace.

    Si una versión futura de la librería añadiera una emoción, la app no debe
    reventar: se devuelve un cristal genérico en vez de lanzar KeyError.
    """
    conocido = _POR_CLAVE.get(clave.lower())
    if conocido is not None:
        return conocido
    return Cristal(clave=clave, nombre=clave.capitalize(), runa="ᛉ",
                   runa_nombre="Algiz", runa_sentido="lo desconocido",
                   color=cfg.PLATA_FRIA, senal="Sin descripción registrada.")


def nombre_es(clave: str) -> str:
    """Atajo de lectura para el CSV y la lámina exportada."""
    return por_clave(clave).nombre
