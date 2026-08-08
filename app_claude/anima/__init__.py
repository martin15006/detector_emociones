"""
ÁNIMA — lector de semblantes
Detección de emociones faciales con DeepFace + Tkinter.

Actividad 4 (cierre) · Aplicación de Apps de IA · SENA Regional Tolima, 2026.
App generada con Claude.

Mapa del paquete (de adentro hacia afuera, sin dependencias circulares):

    config.py       identidad visual: paleta, tipografías, medidas, textos
    dominios.py     los 7 cristales: traducción, runa, color, señal facial
    analisis.py     DeepFace puro. No importa Tkinter. Es el núcleo probable.
    lienzo.py       composición de imágenes con Pillow (halos, biseles, retícula)
    registro.py     bitácora CSV automática de cada lectura y cada fallo
    componentes.py  piezas de interfaz dibujadas sobre Canvas
    ventana.py      ensamblaje y orquestación

Regla de dependencias: cada módulo solo importa los que están por encima suyo en
esa lista. `analisis` no sabe que existe una ventana, y por eso se puede probar
sin abrir ninguna.
"""

__version__ = "1.0.0"
__all__ = ["analisis", "componentes", "config", "dominios", "lienzo",
           "registro", "ventana"]
