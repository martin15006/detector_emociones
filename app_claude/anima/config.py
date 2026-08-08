"""
Identidad visual de ÁNIMA.

Concepto: un instrumento de cristal, no un libro de hechizos. La app no imita
pergamino ni oro medieval; imita un aparato arcano de precisión — vidrio,
luz fría de las profundidades y un único acento cálido que solo se enciende
cuando el instrumento acierta.

Tres decisiones sostienen todo lo demás:

  1. FONDO OCEÁNICO, NO NEGRO. Un azul de abismo tiene temperatura; el negro
     puro no. Todos los grises de la app son azules desaturados.

  2. UNA SOLA LUZ CÁLIDA. El ámbar aparece únicamente en el cristal dominante
     y en la acción principal. Si algo más brilla en cálido, deja de leerse
     como "esto es lo importante".

  3. TIPOGRAFÍA DE INSTRUMENTO. Bahnschrift (geométrica, condensada) con mucho
     interletraje para títulos y cifras, y una serif en cursiva solo para las
     glosas. Nada de serif de inscripción: eso es un tomo, y esto es un aparato.

Aquí vive TODA la identidad: paleta, tipografías, medidas y textos. Ningún otro
módulo define un color a mano.
"""

from __future__ import annotations

from tkinter import font as tkfont

# ---------------------------------------------------------------------------
# PALETA
# ---------------------------------------------------------------------------

ABISMO = "#050810"      # fondo de la ventana
NOCHE = "#0a1020"       # fondo de los paneles
BRUMA = "#111a2e"       # relieve sobre el panel
SIMA = "#0d1424"        # pozos y pistas hundidas

CRISTAL = "#7fe3ff"     # luz fría principal
CRISTAL_PALIDO = "#d6f6ff"
ETER = "#4a9fd8"        # azul medio, para trazos
ETER_HONDO = "#26527a"  # azul apagado, para bordes

AMBAR = "#ffb545"       # ÚNICO acento cálido
AMBAR_PALIDO = "#ffd79a"

ARCANO = "#e05fa8"      # magenta, para lo excepcional
ALARMA = "#ff5c4d"      # errores

PLATA_FRIA = "#8fa5c4"
TEXTO = "#cfe0f0"
TEXTO_TENUE = "#6d829e"

# Colores por emoción (definidos aquí para que la paleta viva en un solo sitio)
COLOR_FELIZ = "#ffb545"
COLOR_TRISTE = "#4a86c8"
COLOR_ENOJADO = "#ff5c4d"
COLOR_MIEDO = "#9d7cd8"
COLOR_SORPRESA = "#e05fa8"
COLOR_DISGUSTO = "#4fc99a"
COLOR_NEUTRAL = "#8fb8d8"


# ---------------------------------------------------------------------------
# MEZCLA DE COLOR  (Tkinter no tiene canal alfa; lo simulamos)
# ---------------------------------------------------------------------------

def mezclar(color: str, fondo: str, alfa: float) -> str:
    """Devuelve `color` pintado sobre `fondo` con opacidad `alfa` (0.0 a 1.0).

    El Canvas de Tkinter no acepta rgba: un borde "al 20 %" no existe. Precalcular
    la mezcla es lo que permite que la interfaz tenga penumbra y profundidad en
    vez de bloques planos.
    """
    alfa = max(0.0, min(1.0, alfa))
    c = a_rgb(color)
    f = a_rgb(fondo)
    return "#%02x%02x%02x" % tuple(
        round(c[i] * alfa + f[i] * (1 - alfa)) for i in range(3))


def a_rgb(hexa: str) -> tuple[int, int, int]:
    h = hexa.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def a_hex(rgb) -> str:
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in rgb)


# ---------------------------------------------------------------------------
# TIPOGRAFÍA
# ---------------------------------------------------------------------------
#
# Sondeo real de este Windows (330 familias):
#   - Las runas del Futhark Antiguo (U+16A0..U+16FF) SOLO existen en
#     "Segoe UI Historic".
#   - Los símbolos geométricos (◈ ◇ ⬡) SOLO en "Segoe UI Symbol".
#   - Ninguna fuente de texto cubre ni runas ni símbolos.
# Por eso los roles están separados: mezclar una runa dentro de un texto latino
# en el mismo item de Canvas produce cuadritos vacíos.

_CADENAS = {
    # Título e indicadores: geométrica condensada, muy interletrada.
    "instrumento": ["Bahnschrift Light", "Bahnschrift SemiLight", "Bahnschrift",
                    "Segoe UI Light", "Corbel Light", "Segoe UI"],
    "instrumento_fuerte": ["Bahnschrift SemiBold", "Bahnschrift", "Segoe UI Semibold",
                           "Segoe UI"],
    # Cifras: misma familia geométrica, para que los números parezcan lectura
    # de aparato y no texto corrido.
    "cifra": ["Bahnschrift", "Bahnschrift SemiLight", "Segoe UI", "Consolas"],
    # Glosas y frases: serif en cursiva, el único guiño cálido de la tipografía.
    "glosa": ["Constantia", "Sitka Text", "Georgia", "Times New Roman"],
    # Runas grabadas en los cristales. Sin alternativa real en Windows.
    "runa": ["Segoe UI Historic", "Segoe UI Symbol", "Segoe UI"],
    # Símbolos geométricos de los botones.
    "simbolo": ["Segoe UI Symbol", "Segoe UI Emoji", "Segoe UI"],
    # Texto funcional pequeño: aquí manda la legibilidad, no la ambientación.
    "llano": ["Segoe UI", "Corbel", "Tahoma", "Arial"],
}

_resueltas: dict[str, str] = {}


def familia(rol: str) -> str:
    """Primera fuente instalada para ese rol. Se resuelve una sola vez.

    Necesita una raíz de Tk viva, porque tkfont.families() la requiere.
    """
    if rol not in _resueltas:
        disponibles = set(tkfont.families())
        _resueltas[rol] = next((f for f in _CADENAS[rol] if f in disponibles),
                               _CADENAS[rol][-1])
    return _resueltas[rol]


def fuente(rol: str, tam: int, peso: str = "normal", estilo: str = "roman"):
    """Tupla de fuente lista para un item de Canvas."""
    return (familia(rol), tam, peso, estilo)


def espaciar(texto: str, huecos: int = 1) -> str:
    """Simula interletraje insertando espacios.

    Tkinter no tiene tracking tipográfico, y una geométrica condensada en
    mayúsculas sin aire se lee apretada y barata. Se falsifica a mano.
    """
    return (" " * huecos).join(texto)


# ---------------------------------------------------------------------------
# MEDIDAS
# ---------------------------------------------------------------------------

VENTANA_ANCHO = 1220
VENTANA_ALTO = 790
VENTANA_MIN_ANCHO = 1060
VENTANA_MIN_ALTO = 720

MARGEN = 30
CANAL = 24
CHAFLAN = 12        # esquina cortada de paneles y botones
FPS = 33            # ms por fotograma (~30 fps)


# ---------------------------------------------------------------------------
# TEXTOS  (toda la voz de la app en un solo lugar)
# ---------------------------------------------------------------------------

TITULO_VENTANA = "ÁNIMA · lector de semblantes"
TITULO = "ÁNIMA"
SUBTITULO = "LECTOR DE ALMAS  ·  SIETE CRISTALES"
DIVISA = "Siete cristales duermen en todo rostro. Solo uno arde."
SELLO = "VISIÓN COMPUTACIONAL · DEEPFACE"

PANEL_ESPEJO = "EL ESPEJO"
PANEL_VEREDICTO = "EL VEREDICTO"
PANEL_CRISTALES = "LOS SIETE CRISTALES"

BOTON_CARGAR = "Convocar retrato"
BOTON_ANALIZAR = "Sondear el ánima"
BOTON_GRABAR = "Grabar cristal"

ESPEJO_VACIO_TITULO = "El espejo está en calma"
ESPEJO_VACIO_CUERPO = ("Ningún rostro se refleja todavía.\n"
                       "Convoca un retrato para encender los cristales.")

VEREDICTO_VACIO = ("Los siete cristales duermen.\n"
                   "Ninguno arderá hasta que sondees un rostro.")

SONDEO_EN_CURSO = "SONDEANDO EL ÁNIMA"
DESPERTANDO = "Templando los cristales…  la ventana no responderá unos segundos."
DESPERTANDO_PASO2 = "Cristales cargados. Encendiendo el modelo de visión…"
DESPERTANDO_TITULO = "TEMPLANDO LOS CRISTALES"
DESPERTANDO_CUERPO = ("Cargando los modelos de visión. Tarda unos segundos y solo "
                      "ocurre al abrir la app.\nLa primera vez de todas descarga "
                      "unos 500 MB y necesita internet.")

# Mensajes de error: ambientados, pero SIEMPRE con la acción concreta a tomar.
ERR_SIN_ROSTRO_TITULO = "Ningún rostro en el espejo"
ERR_SIN_ROSTRO_CUERPO = ("El instrumento no encuentra un semblante que sondear.\n"
                         "Prueba con una imagen donde el rostro esté de frente, "
                         "bien iluminado y ocupe al menos un tercio del encuadre.")

ERR_IMAGEN_TITULO = "El reflejo está roto"
ERR_IMAGEN_CUERPO = ("El archivo no pudo leerse como imagen.\n"
                     "Usa un archivo .jpg, .jpeg, .png, .bmp o .webp válido.")

ERR_MODELO_TITULO = "Los cristales no responden"
ERR_MODELO_CUERPO = ("No se pudieron cargar los modelos de DeepFace.\n"
                     "Revisa tu conexión a internet en la primera ejecución, o "
                     "instala el paquete que falta con:   pip install tf-keras")

ERR_DESCONOCIDO_TITULO = "El sondeo se quebró"
ERR_DESCONOCIDO_CUERPO = ("Ocurrió un fallo no previsto durante el análisis.\n"
                          "El detalle quedó anotado en la bitácora del proyecto.")
