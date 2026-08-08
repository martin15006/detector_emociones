"""
ANIMA - lector de semblantes. Punto de entrada.

Uso:
    python main.py

Actividad 4 (cierre) - Aplicacion de Apps de IA - SENA Regional Tolima, 2026.

Nota: este archivo evita tildes a proposito. Es el unico modulo que imprime en
la consola, y una consola de Windows sin UTF-8 activado revienta al imprimir
caracteres acentuados. El resto de la app si usa espanol completo, porque
escribe en la ventana y no en la terminal.
"""

from __future__ import annotations

import os
import sys

# TensorFlow escupe avisos de compilacion y de oneDNN en cada arranque. Se
# silencian ANTES de que cualquier modulo lo importe; despues ya no sirve.
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

import tkinter as tk


def _nitidez_en_windows() -> None:
    """Evita que Tk se vea borroso en pantallas con escalado (125 %, 150 %).

    Sin esto, Windows estira la ventana como si fuera una imagen y el texto
    pierde definicion. Falla en silencio en cualquier otro sistema operativo.
    """
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


def main() -> int:
    _nitidez_en_windows()

    try:
        from anima.ventana import Anima
    except ImportError as exc:
        print("No se pudieron cargar las dependencias de ANIMA.")
        print(f"Detalle: {exc}\n")
        print("Instalalas con:")
        print("    pip install -r requirements.txt")
        return 1

    raiz = tk.Tk()
    Anima(raiz)
    raiz.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
