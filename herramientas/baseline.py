"""
BASELINE — la verdad de referencia del modelo.

Este script NO pertenece a ninguna de las cuatro apps. Llama a DeepFace de la
forma mas plana posible sobre las mismas fotos de prueba y guarda lo que el
modelo responde, sin interfaz, sin adornos y sin el codigo de ninguna IA de por
medio. Por eso no importa nada de `app_claude/`: si dependiera de una app, ya no
seria una referencia neutral.

Para que sirve en el informe comparativo
----------------------------------------
Cuando una app se equivoca en una foto hay dos causas posibles, y el material de
apoyo de la actividad no las distingue:

  1. La app la programaron mal  ->  su resultado DIFIERE del baseline.
  2. El modelo simplemente falla ->  su resultado COINCIDE con el baseline, y
     el baseline tambien difiere de la emocion esperada.

Sin este archivo se termina castigando a una IA por un limite de DeepFace, o
premiandola por acertar de casualidad. Con el, cada punto de la rubrica se puede
justificar con un dato.

Uso
---
    python herramientas/baseline.py
    python herramientas/baseline.py --detector retinaface
    python herramientas/baseline.py --fotos ruta/a/otra/carpeta

Se ejecuta con cualquier entorno que tenga deepface instalado; por ejemplo el de
la app de Claude:

    app_claude\\venv\\Scripts\\python.exe herramientas\\baseline.py

Convencion de nombres de las fotos
----------------------------------
    01_feliz.jpg        ->  se espera "happy"
    02_triste.jpg       ->  se espera "sad"
    C1_sin_rostro.jpg   ->  se espera que NO haya rostro
    C2_dos_rostros.jpg  ->  caso de control, sin emocion esperada
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

RAIZ = Path(__file__).resolve().parent.parent
FOTOS = RAIZ / "fotos"
RESULTADOS = Path(__file__).resolve().parent / "resultados"

EXTENSIONES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

# Orden canonico de las siete emociones. El mismo que usa la app, para poder
# comparar columna con columna.
EMOCIONES = ("happy", "sad", "angry", "fear", "surprise", "disgust", "neutral")

ES_A_EN = {
    "feliz": "happy", "alegre": "happy",
    "triste": "sad",
    "enojado": "angry", "enfadado": "angry", "molesto": "angry",
    "miedo": "fear", "temor": "fear",
    "sorpresa": "surprise", "sorprendido": "surprise",
    "disgusto": "disgust", "asco": "disgust",
    "neutral": "neutral", "neutro": "neutral",
}
EN_A_ES = {
    "happy": "Feliz", "sad": "Triste", "angry": "Enojado", "fear": "Miedo",
    "surprise": "Sorpresa", "disgust": "Disgusto", "neutral": "Neutral",
}

SIN_ROSTRO = "__sin_rostro__"


# ---------------------------------------------------------------------------

def esperado_de(nombre: str) -> str | None:
    """Deduce la emocion esperada a partir del nombre del archivo.

    Devuelve la etiqueta en ingles, SIN_ROSTRO si la foto es un control sin
    rostro, o None si el nombre no declara ninguna expectativa.
    """
    tallo = Path(nombre).stem.lower()
    partes = tallo.split("_", 1)
    if len(partes) < 2:
        return None
    token = partes[1].strip()
    if token in ("sin_rostro", "sinrostro", "paisaje"):
        return SIN_ROSTRO
    return ES_A_EN.get(token.split("_")[0])


def abrir_bgr(ruta: Path) -> tuple[np.ndarray, tuple[int, int]]:
    """Abre con Pillow y devuelve un arreglo BGR.

    Se abre con Pillow y no con cv2.imread porque cv2.imread devuelve None en
    silencio cuando la ruta tiene tildes o enes, cosa habitual en Windows en
    espanol. Ademas se aplica la rotacion EXIF, que las fotos de celular traen.
    """
    img = Image.open(ruta)
    img.load()
    img = ImageOps.exif_transpose(img).convert("RGB")
    return np.asarray(img)[:, :, ::-1].copy(), img.size


# ---------------------------------------------------------------------------

def analizar_carpeta(carpeta: Path, detector: str) -> list[dict]:
    from deepface import DeepFace

    archivos = sorted(p for p in carpeta.iterdir()
                      if p.suffix.lower() in EXTENSIONES)
    if not archivos:
        print(f"No hay imagenes en {carpeta}")
        return []

    filas: list[dict] = []
    for ruta in archivos:
        esperada = esperado_de(ruta.name)
        fila = {"archivo": ruta.name, "esperada": esperada or "",
                "resultado": "", "dominante": "", "dominante_es": "",
                "confianza": None, "rostros": 0, "milisegundos": 0,
                "ancho": 0, "alto": 0, "detector": detector, "detalle": ""}

        try:
            lienzo, tamano = abrir_bgr(ruta)
        except (UnidentifiedImageError, OSError, ValueError) as exc:
            fila["resultado"] = "IMAGEN_INVALIDA"
            fila["detalle"] = str(exc)[:200]
            filas.append(fila)
            continue

        fila["ancho"], fila["alto"] = tamano
        inicio = time.perf_counter()
        try:
            crudo = DeepFace.analyze(img_path=lienzo, actions=["emotion"],
                                     detector_backend=detector,
                                     enforce_detection=True, silent=True)
        except ValueError as exc:
            fila["resultado"] = ("SIN_ROSTRO"
                                 if "face could not be detected" in str(exc).lower()
                                 else "ERROR")
            fila["detalle"] = str(exc)[:200]
            fila["milisegundos"] = int((time.perf_counter() - inicio) * 1000)
            filas.append(fila)
            continue
        except Exception as exc:
            fila["resultado"] = "ERROR"
            fila["detalle"] = f"{type(exc).__name__}: {exc}"[:200]
            filas.append(fila)
            continue

        fila["milisegundos"] = int((time.perf_counter() - inicio) * 1000)
        caras = crudo if isinstance(crudo, list) else [crudo]
        principal = max(caras, key=lambda c: (c.get("region", {}).get("w", 0)
                                              * c.get("region", {}).get("h", 0)))
        emociones = {k.lower(): round(float(v), 2)
                     for k, v in (principal.get("emotion") or {}).items()}
        dominante = str(principal.get("dominant_emotion", "")).lower()

        fila.update({
            "resultado": "OK",
            "dominante": dominante,
            "dominante_es": EN_A_ES.get(dominante, dominante),
            "confianza": emociones.get(dominante, 0.0),
            "rostros": len(caras),
            "region": principal.get("region", {}),
        })
        for e in EMOCIONES:
            fila[f"pct_{e}"] = emociones.get(e, 0.0)
        filas.append(fila)

    return filas


# ---------------------------------------------------------------------------

def veredicto(fila: dict) -> str:
    """Compara lo obtenido con lo esperado segun el nombre del archivo."""
    esperada = fila["esperada"]
    if not esperada:
        return "sin expectativa"
    if esperada == SIN_ROSTRO:
        return "ACIERTA" if fila["resultado"] == "SIN_ROSTRO" else "FALLA"
    if fila["resultado"] != "OK":
        return "FALLA"
    return "ACIERTA" if fila["dominante"] == esperada else "FALLA"


def imprimir_tabla(filas: list[dict]) -> None:
    print()
    print(f"{'ARCHIVO':<26} {'ESPERADA':<10} {'OBTENIDA':<11} {'CONF':>7} "
          f"{'ROSTROS':>8} {'MS':>7}  VEREDICTO")
    print("-" * 92)
    aciertos = evaluables = 0
    for f in filas:
        esperada = ("(sin rostro)" if f["esperada"] == SIN_ROSTRO
                    else EN_A_ES.get(f["esperada"], f["esperada"] or "—"))
        obtenida = f["dominante_es"] or f["resultado"] or "—"
        conf = f"{f['confianza']:.1f}%" if f["confianza"] is not None else "—"
        v = veredicto(f)
        if v in ("ACIERTA", "FALLA"):
            evaluables += 1
            aciertos += v == "ACIERTA"
        print(f"{f['archivo']:<26} {esperada:<10} {obtenida:<11} {conf:>7} "
              f"{f['rostros']:>8} {f['milisegundos']:>7}  {v}")
    print("-" * 92)
    if evaluables:
        print(f"Aciertos del MODELO (no de ninguna app): {aciertos}/{evaluables} "
              f"= {100 * aciertos / evaluables:.0f} %")
    print("\nEste porcentaje es el techo realista para las cuatro apps: ninguna\n"
          "puede acertar una foto que DeepFace clasifica mal, porque todas usan\n"
          "el mismo modelo. Las diferencias entre apps estan en el codigo, la\n"
          "interfaz y el manejo de errores, no en la precision del modelo.\n")


def guardar(filas: list[dict], detector: str) -> tuple[Path, Path]:
    RESULTADOS.mkdir(parents=True, exist_ok=True)
    csv_destino = RESULTADOS / f"baseline_{detector}.csv"
    json_destino = RESULTADOS / f"baseline_{detector}.json"

    columnas = (["archivo", "esperada", "resultado", "dominante", "dominante_es",
                 "confianza"]
                + [f"pct_{e}" for e in EMOCIONES]
                + ["rostros", "milisegundos", "ancho", "alto", "detector",
                   "veredicto", "detalle"])
    with csv_destino.open("w", newline="", encoding="utf-8-sig") as f:
        escritor = csv.DictWriter(f, fieldnames=columnas, delimiter=";",
                                  extrasaction="ignore")
        escritor.writeheader()
        for fila in filas:
            escritor.writerow({**fila, "veredicto": veredicto(fila)})

    json_destino.write_text(
        json.dumps([{**f, "veredicto": veredicto(f)} for f in filas],
                   indent=2, ensure_ascii=False), encoding="utf-8")
    return csv_destino, json_destino


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("--fotos", default=str(FOTOS),
                        help="carpeta con las fotos de prueba")
    parser.add_argument("--detector", default="opencv",
                        choices=["opencv", "ssd", "mtcnn", "retinaface", "dlib"],
                        help="backend de deteccion facial de DeepFace")
    args = parser.parse_args()

    carpeta = Path(args.fotos)
    if not carpeta.is_dir():
        print(f"No existe la carpeta {carpeta}")
        return 1

    print(f"Leyendo {carpeta}  ·  detector: {args.detector}")
    print("La primera ejecucion descarga los modelos (~500 MB). Paciencia.\n")

    filas = analizar_carpeta(carpeta, args.detector)
    if not filas:
        return 1

    imprimir_tabla(filas)
    csv_destino, json_destino = guardar(filas, args.detector)
    print(f"Guardado en:\n  {csv_destino}\n  {json_destino}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
