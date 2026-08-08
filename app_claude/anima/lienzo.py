"""
Composición de imágenes con Pillow.

Tkinter dibuja rectángulos duros: no tiene desenfoque, ni sombras, ni canal alfa.
Todo lo que necesite penumbra, halo, resplandor o borde suave se compone aquí con
Pillow y llega al Canvas como una sola imagen ya terminada.

Se genera una plancha nueva solo cuando cambia el retrato o el tamaño de la
ventana; las animaciones viven en el Canvas, no aquí. De lo contrario la app
recompondría imágenes treinta veces por segundo y se arrastraría.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import config as cfg
from .analisis import Lectura, Rostro
from .dominios import CRISTALES, Cristal

# ---------------------------------------------------------------------------
# FUENTES PARA PILLOW
# ---------------------------------------------------------------------------
# Pillow necesita la RUTA del .ttf, no el nombre de familia que usa Tkinter.

_FUENTES = Path("C:/Windows/Fonts")
_ARCHIVOS = {
    "instrumento": ["bahnschrift.ttf", "segoeuil.ttf", "segoeui.ttf", "arial.ttf"],
    "cifra": ["bahnschrift.ttf", "segoeui.ttf", "consola.ttf", "arial.ttf"],
    "glosa": ["constani.ttf", "georgiai.ttf", "timesi.ttf", "arial.ttf"],
    "runa": ["seguihis.ttf", "seguisym.ttf"],
    "llano": ["segoeui.ttf", "arial.ttf"],
    "llano_fuerte": ["segoeuisb.ttf", "segoeuib.ttf", "arialbd.ttf"],
}
_cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _f(rol: str, tam: int) -> ImageFont.FreeTypeFont:
    clave = (rol, tam)
    if clave not in _cache:
        elegida = None
        for nombre in _ARCHIVOS[rol]:
            ruta = _FUENTES / nombre
            if ruta.exists():
                try:
                    elegida = ImageFont.truetype(str(ruta), tam)
                    break
                except OSError:
                    continue
        _cache[clave] = elegida or ImageFont.load_default()
    return _cache[clave]


def _centro(d: ImageDraw.ImageDraw, xy, texto, fuente, color):
    d.text(xy, texto, font=fuente, fill=color, anchor="mm")


# ---------------------------------------------------------------------------
# GEOMETRÍA BÁSICA
# ---------------------------------------------------------------------------

def chaflan(caja, corte: int = cfg.CHAFLAN) -> list[tuple[int, int]]:
    """Rectángulo con las cuatro esquinas cortadas en diagonal.

    Es la forma que estructura toda la app: paneles, botones y cartelas. Una
    esquina cortada lee como pieza tallada; una esquina recta, como caja de
    formulario.
    """
    x0, y0, x1, y1 = caja
    c = corte
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c),
            (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def _campo_estelar(tamano: tuple[int, int], fondo: str, semilla: int = 5,
                   estrellas: int = 120) -> Image.Image:
    """Fondo de abismo: nebulosa difusa y polvo de estrellas.

    Sustituye a cualquier textura de papel o pergamino. El objetivo es que el
    fondo tenga profundidad sin pedir atención: nada aquí debe leerse como
    contenido.
    """
    ancho, alto = tamano
    base = Image.new("RGB", tamano, fondo)

    # Nebulosa: dos manchas suaves, luego un desenfoque grande.
    niebla = Image.new("RGB", tamano, fondo)
    dn = ImageDraw.Draw(niebla)
    rnd = random.Random(semilla)
    for color, alfa in ((cfg.ETER, 0.16), (cfg.ARCANO, 0.07)):
        cx = rnd.randint(0, ancho)
        cy = rnd.randint(0, alto)
        r = max(ancho, alto) // 2
        dn.ellipse([cx - r, cy - r, cx + r, cy + r],
                   fill=cfg.mezclar(color, fondo, alfa))
    base = Image.blend(base, niebla.filter(ImageFilter.GaussianBlur(90)), 0.9)

    d = ImageDraw.Draw(base)
    for _ in range(estrellas):
        x, y = rnd.randint(0, ancho), rnd.randint(0, alto)
        brillo = rnd.uniform(0.10, 0.55)
        tam = 0 if rnd.random() < 0.82 else 1
        color = cfg.mezclar(
            cfg.CRISTAL_PALIDO if rnd.random() < 0.8 else cfg.AMBAR, fondo, brillo)
        d.ellipse([x - tam, y - tam, x + tam, y + tam], fill=color)
    return base


def _halo(tamano, forma, color: str, fuerza: float = 1.0,
          radio: int = 24, ancho_linea: int = 3) -> Image.Image:
    """Capa RGBA con resplandor difuso alrededor de una forma.

    `forma` puede ser una caja (x0,y0,x1,y1) o una lista de puntos de polígono.
    Es el truco que da profundidad: se dibuja, se desenfoca y se compone debajo
    del elemento nítido.
    """
    capa = Image.new("RGBA", tamano, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    r, g, b = cfg.a_rgb(color)
    for i, alfa in enumerate((80, 50, 28)):
        crecer = i * 6
        tinte = (r, g, b, int(alfa * fuerza))
        if isinstance(forma, (list,)):
            d.polygon([(x, y) for x, y in forma], outline=tinte, width=ancho_linea)
        else:
            d.rectangle([forma[0] - crecer, forma[1] - crecer,
                         forma[2] + crecer, forma[3] + crecer],
                        outline=tinte, width=ancho_linea)
    return capa.filter(ImageFilter.GaussianBlur(radio))


def _bisel(d: ImageDraw.ImageDraw, caja, fondo: str, color: str = cfg.CRISTAL,
           corte: int = cfg.CHAFLAN) -> None:
    """Marco de vidrio: doble contorno achaflanado con luz arriba y sombra abajo.

    La sensación de "cristal" no viene del color sino de la asimetría de la luz:
    el borde superior izquierdo es más claro que el inferior derecho, como en
    cualquier objeto iluminado desde arriba.
    """
    puntos = chaflan(caja, corte)
    d.polygon(puntos, outline=cfg.mezclar(color, fondo, 0.30))

    x0, y0, x1, y1 = caja
    interior = chaflan((x0 + 4, y0 + 4, x1 - 4, y1 - 4), max(2, corte - 4))
    d.polygon(interior, outline=cfg.mezclar(color, fondo, 0.11))

    # Luz cenital sobre el borde superior; sombra en el inferior.
    d.line([(x0 + corte, y0), (x1 - corte, y0)],
           fill=cfg.mezclar(cfg.CRISTAL_PALIDO, fondo, 0.45))
    d.line([(x0 + corte, y1), (x1 - corte, y1)],
           fill=cfg.mezclar(color, fondo, 0.16))

    # Aristas cortas en las esquinas, como facetas talladas.
    for ex, ey, dx, dy in ((x0, y0, 1, 1), (x1, y0, -1, 1),
                           (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(ex + corte * dx, ey), (ex, ey + corte * dy)],
               fill=cfg.mezclar(color, fondo, 0.55), width=2)


def dibujar_cristal(d: ImageDraw.ImageDraw, cx: float, cy: float, radio: float,
                    color: str, fondo: str, intensidad: float = 1.0,
                    runa: str | None = None) -> None:
    """Un cristal facetado: hexágono alargado con una faceta clara.

    `intensidad` (0..1) controla cuánto arde. Es el vocabulario visual central de
    la app: el porcentaje de cada emoción se lee antes por el brillo del cristal
    que por el número.
    """
    puntos = [(cx, cy - radio), (cx + radio * 0.62, cy - radio * 0.42),
              (cx + radio * 0.62, cy + radio * 0.42), (cx, cy + radio),
              (cx - radio * 0.62, cy + radio * 0.42),
              (cx - radio * 0.62, cy - radio * 0.42)]
    d.polygon(puntos, fill=cfg.mezclar(color, fondo, 0.10 + 0.35 * intensidad),
              outline=cfg.mezclar(color, fondo, 0.35 + 0.65 * intensidad))
    # Faceta interna: la arista que hace que se lea como volumen y no como sello.
    d.line([(cx, cy - radio), (cx - radio * 0.62, cy + radio * 0.42)],
           fill=cfg.mezclar(cfg.CRISTAL_PALIDO, fondo, 0.20 + 0.55 * intensidad))
    d.line([(cx, cy - radio), (cx, cy + radio)],
           fill=cfg.mezclar(color, fondo, 0.20 + 0.40 * intensidad))
    if runa and radio >= 13:
        _centro(d, (cx, cy), runa, _f("runa", int(radio * 0.95)),
                cfg.mezclar(cfg.CRISTAL_PALIDO, fondo, 0.35 + 0.6 * intensidad))


# ---------------------------------------------------------------------------
# EL ESPEJO  (panel del retrato)
# ---------------------------------------------------------------------------

def ajustar(imagen: Image.Image, max_ancho: int, max_alto: int
            ) -> tuple[Image.Image, float]:
    """Escala la imagen para que quepa sin deformarse. Devuelve (imagen, escala)."""
    escala = min(max_ancho / imagen.width, max_alto / imagen.height, 1.0)
    if escala >= 1.0:
        return imagen.copy(), 1.0
    nuevo = (max(1, int(imagen.width * escala)), max(1, int(imagen.height * escala)))
    return imagen.resize(nuevo, Image.LANCZOS), escala


def _reticula(base: Image.Image, rostro: Rostro, escala: float,
              desplazamiento: tuple[int, int], cristal: Cristal,
              porcentaje: float) -> None:
    """Recuadro delimitador con forma de retícula de instrumento.

    Sigue siendo, sin ambigüedad, un bounding box alrededor del rostro: un
    rectángulo completo. Lo que cambia es el lenguaje — marcas de esquina,
    muescas en los ejes y una cartela conectada — para que se lea como la mira
    de un aparato de medición y no como un adorno.
    """
    dx, dy = desplazamiento
    x0 = int(rostro.x * escala) + dx
    y0 = int(rostro.y * escala) + dy
    x1 = int((rostro.x + rostro.ancho) * escala) + dx
    y1 = int((rostro.y + rostro.alto) * escala) + dy
    caja = (x0, y0, x1, y1)

    base.alpha_composite(_halo(base.size, caja, cristal.color, 1.0, 16))

    d = ImageDraw.Draw(base)
    r, g, b = cfg.a_rgb(cristal.color)

    d.rectangle(caja, outline=(r, g, b, 110), width=1)

    # Marcas de esquina: lo que comunica "seleccionado".
    brazo = max(12, min(30, (x1 - x0) // 4))
    for ex, ey, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1),
                           (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(ex, ey), (ex + brazo * sx, ey)], fill=(r, g, b, 255), width=2)
        d.line([(ex, ey), (ex, ey + brazo * sy)], fill=(r, g, b, 255), width=2)

    # Muescas en el centro de cada lado: los ejes de la mira.
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    for px, py, ex, ey in ((mx, y0, mx, y0 - 7), (mx, y1, mx, y1 + 7),
                           (x0, my, x0 - 7, my), (x1, my, x1 + 7, my)):
        d.line([(px, py), (ex, ey)], fill=(r, g, b, 190))

    # Cartela con el veredicto, unida a la caja por una línea guía.
    etiqueta = cristal.nombre.upper()
    cifra = f"{porcentaje:.1f}%"
    f_et = _f("llano_fuerte", 12)
    f_cifra = _f("cifra", 14)
    ancho_cartela = int(d.textlength(etiqueta, font=f_et)
                        + d.textlength(cifra, font=f_cifra)) + 62
    alto_cartela = 26

    cy = y0 - alto_cartela - 12
    arriba = cy >= 4
    if not arriba:
        cy = min(y1 + 12, base.height - alto_cartela - 4)
    cx = max(4, min(x0, base.width - ancho_cartela - 4))

    d.line([(cx + 14, cy + (alto_cartela if arriba else 0)),
            (cx + 14, y0 if arriba else y1)], fill=(r, g, b, 150))

    d.polygon(chaflan((cx, cy, cx + ancho_cartela, cy + alto_cartela), 8),
              fill=(5, 8, 16, 232), outline=(r, g, b, 210))
    d.text((cx + 14, cy + alto_cartela // 2), cristal.runa, font=_f("runa", 15),
           fill=(r, g, b, 255), anchor="mm")
    d.text((cx + 27, cy + alto_cartela // 2), etiqueta, font=f_et,
           fill=(215, 232, 245, 255), anchor="lm")
    d.text((cx + ancho_cartela - 12, cy + alto_cartela // 2), cifra, font=f_cifra,
           fill=(r, g, b, 255), anchor="rm")


def componer_espejo(imagen: Image.Image | None, ancho: int, alto: int,
                    fondo: str = cfg.NOCHE, rostro: Rostro | None = None,
                    cristal: Cristal | None = None,
                    porcentaje: float = 0.0) -> Image.Image:
    """Plancha completa del panel izquierdo: fondo, bisel, retrato y retícula.

    Si `imagen` es None devuelve el estado vacío, que es una pantalla de pleno
    derecho y no un hueco gris.
    """
    ancho = max(200, ancho)
    alto = max(200, alto)

    plancha = _campo_estelar((ancho, alto), fondo, semilla=5,
                             estrellas=ancho * alto // 2600).convert("RGBA")
    d = ImageDraw.Draw(plancha)
    _bisel(d, (8, 8, ancho - 8, alto - 8), fondo)

    if imagen is None:
        _espejo_vacio(plancha, ancho, alto, fondo)
        return plancha.convert("RGB")

    hueco_ancho = ancho - 60
    hueco_alto = alto - 60
    vista, escala = ajustar(imagen, hueco_ancho, hueco_alto)
    dx = (ancho - vista.width) // 2
    dy = (alto - vista.height) // 2

    color_halo = cristal.color if cristal is not None else cfg.CRISTAL
    plancha.alpha_composite(
        _halo((ancho, alto), (dx, dy, dx + vista.width, dy + vista.height),
              color_halo, 0.5, 26))
    plancha.paste(vista, (dx, dy))
    ImageDraw.Draw(plancha).rectangle(
        [dx - 1, dy - 1, dx + vista.width, dy + vista.height],
        outline=cfg.mezclar(cfg.CRISTAL, fondo, 0.45), width=1)

    if rostro is not None and cristal is not None:
        _reticula(plancha, rostro, escala, (dx, dy), cristal, porcentaje)

    return plancha.convert("RGB")


def _espejo_vacio(plancha: Image.Image, ancho: int, alto: int, fondo: str) -> None:
    """Estado vacío: un cristal mayor apagado, rodeado por los siete dormidos.

    El bloque de texto se ancla al PIE del panel y el sello se centra en el hueco
    que queda encima. Anclarlo al sello, como estaba antes, hacía que en paneles
    bajos la última línea se cortara contra el borde.
    """
    d = ImageDraw.Draw(plancha)
    lineas = cfg.ESPEJO_VACIO_CUERPO.split("\n")

    base_texto = alto - 34 - (len(lineas) - 1) * 23   # última línea del cuerpo
    y_titulo = base_texto - (len(lineas) - 1) * 23 - 34

    # El sello ocupa el espacio que sobra por encima del texto.
    cy = max(alto // 4, (y_titulo - 30) // 2)
    radio = max(26, min(min(ancho, alto) // 7, (y_titulo - 60) // 5))
    orbita = radio * 2.05

    dibujar_cristal(d, ancho // 2, cy, radio, cfg.CRISTAL, fondo, 0.16)
    for i, c in enumerate(CRISTALES):
        ang = -math.pi / 2 + i * (2 * math.pi / len(CRISTALES))
        dibujar_cristal(d, ancho // 2 + math.cos(ang) * orbita,
                        cy + math.sin(ang) * orbita, 10, c.color, fondo, 0.28)

    _centro(d, (ancho // 2, y_titulo),
            cfg.espaciar(cfg.ESPEJO_VACIO_TITULO.upper()),
            _f("instrumento", 15), cfg.mezclar(cfg.CRISTAL, fondo, 0.75))
    f_cuerpo = _f("glosa", 14)
    for i, linea in enumerate(lineas):
        _centro(d, (ancho // 2, y_titulo + 34 + i * 23), linea, f_cuerpo,
                cfg.mezclar(cfg.TEXTO, fondo, 0.5))


# ---------------------------------------------------------------------------
# LÁMINA  (exportación para el informe)
# ---------------------------------------------------------------------------

def componer_lamina(lectura: Lectura, imagen: Image.Image, cristal: Cristal,
                    app: str = "app_claude") -> Image.Image:
    """Ficha PNG de una lectura, lista para pegar en el informe de Word.

    Reúne en una sola imagen el retrato con su retícula, el anillo de los siete
    cristales, los porcentajes y los metadatos de la corrida. Sin esto, documentar
    cada prueba obliga a recortar capturas de pantalla a mano.
    """
    ancho, alto = 1120, 680
    fondo = cfg.ABISMO
    lamina = _campo_estelar((ancho, alto), fondo, semilla=11,
                            estrellas=260).convert("RGBA")
    d = ImageDraw.Draw(lamina)
    _bisel(d, (14, 14, ancho - 14, alto - 14), fondo, corte=18)

    # --- cabecera ---
    _centro(d, (ancho // 2, 54), cfg.espaciar(cfg.TITULO, 3),
            _f("instrumento", 30), cfg.CRISTAL_PALIDO)
    _centro(d, (ancho // 2, 84), cfg.espaciar(cfg.SUBTITULO),
            _f("llano", 9), cfg.mezclar(cfg.PLATA_FRIA, fondo, 0.7))
    d.line([(ancho // 2 - 230, 100), (ancho // 2 + 230, 100)],
           fill=cfg.mezclar(cfg.ETER, fondo, 0.45))

    # --- retrato con retícula ---
    espejo = componer_espejo(imagen, 430, 440, fondo, lectura.rostro,
                             cristal, lectura.confianza)
    lamina.paste(espejo, (44, 124))

    # --- anillo de cristales ---
    anillo_cx, anillo_cy, orbita = 640, 240, 88
    r_disco = orbita - 26
    d.ellipse([anillo_cx - r_disco, anillo_cy - r_disco,
               anillo_cx + r_disco, anillo_cy + r_disco],
              fill=cfg.mezclar(cfg.ETER, fondo, 0.07),
              outline=cfg.mezclar(cfg.ETER, fondo, 0.14))
    d.ellipse([anillo_cx - orbita, anillo_cy - orbita,
               anillo_cx + orbita, anillo_cy + orbita],
              outline=cfg.mezclar(cfg.ETER, fondo, 0.30))
    # Misma graduación que en la app: la lámina y la ventana deben leerse como
    # el mismo instrumento, no como dos diseños parecidos.
    for i in range(28):
        ang = i * (2 * math.pi / 28)
        larga = i % 4 == 0
        r0 = orbita - (7 if larga else 4)
        d.line([(anillo_cx + math.cos(ang) * r0, anillo_cy + math.sin(ang) * r0),
                (anillo_cx + math.cos(ang) * orbita,
                 anillo_cy + math.sin(ang) * orbita)],
               fill=cfg.mezclar(cfg.ETER, fondo, 0.42 if larga else 0.18))
    for i, (c, pct) in enumerate(lectura.en_orden_canonico()):
        ang = -math.pi / 2 + i * (2 * math.pi / 7)
        px = anillo_cx + math.cos(ang) * orbita
        py = anillo_cy + math.sin(ang) * orbita
        dominante = c.clave == lectura.dominante
        radio = 10 + 20 * (pct / 100)
        if dominante:
            lamina.alpha_composite(_halo(
                lamina.size, (px - radio, py - radio, px + radio, py + radio),
                c.color, 1.0, 14))
            d = ImageDraw.Draw(lamina)
        dibujar_cristal(d, px, py, radio, c.color, fondo,
                        0.25 + 0.75 * (pct / 100), c.runa if dominante else None)

    # --- veredicto, a la derecha del anillo ---
    x = 770
    d.text((x, 168), cristal.nombre.upper(), font=_f("instrumento", 38),
           fill=cfg.CRISTAL_PALIDO, anchor="lt")
    d.text((x, 216), f"{lectura.confianza:.1f} %", font=_f("cifra", 30),
           fill=cristal.color, anchor="lt")
    d.text((x, 258), f"{cristal.runa_nombre} — {cristal.runa_sentido}",
           font=_f("glosa", 14), fill=cfg.mezclar(cfg.TEXTO, fondo, 0.72),
           anchor="lt")
    d.text((x, 284), cristal.senal, font=_f("llano", 11),
           fill=cfg.mezclar(cfg.TEXTO, fondo, 0.5), anchor="lt")

    # --- barras ---
    y = 372
    x_barra = 512
    ancho_barra = 400
    for c, pct in lectura.en_orden_canonico():
        dominante = c.clave == lectura.dominante
        d.text((x_barra, y + 8), c.runa, font=_f("runa", 17),
               fill=cfg.mezclar(c.color, fondo, 1.0 if dominante else 0.55),
               anchor="lm")
        d.text((x_barra + 26, y + 8), c.nombre,
               font=_f("llano_fuerte" if dominante else "llano", 12),
               fill=cfg.TEXTO if dominante else cfg.mezclar(cfg.TEXTO, fondo, 0.55),
               anchor="lm")
        bx = x_barra + 110
        pista = ancho_barra - 110
        d.rectangle([bx, y + 4, bx + pista, y + 12],
                    fill=cfg.mezclar(cfg.PLATA_FRIA, fondo, 0.09))
        relleno = int(pista * pct / 100)
        if relleno > 0:
            d.rectangle([bx, y + 4, bx + relleno, y + 12],
                        fill=c.color if dominante
                        else cfg.mezclar(c.color, fondo, 0.5))
        d.text((bx + pista + 46, y + 8), f"{pct:5.1f}%",
               font=_f("cifra", 13),
               fill=c.color if dominante else cfg.mezclar(cfg.TEXTO, fondo, 0.55),
               anchor="rm")
        y += 28

    # --- pie con los metadatos de la corrida ---
    pie = (f"{app}   ·   {lectura.ruta.name}   ·   "
           f"{lectura.tamano_imagen[0]}×{lectura.tamano_imagen[1]} px   ·   "
           f"{lectura.rostros_totales} rostro(s)   ·   {lectura.milisegundos} ms   "
           f"·   detector opencv")
    _centro(d, (ancho // 2, alto - 38), pie, _f("llano", 10),
            cfg.mezclar(cfg.TEXTO, fondo, 0.42))

    return lamina.convert("RGB")
