"""
Piezas de interfaz dibujadas sobre un Canvas.

La app no usa ni un solo widget estándar de Tkinter en su cuerpo: un Button gris
del sistema rompe la ambientación y no admite formas achaflanadas, halos ni
estados propios. Todo lo visible son items de Canvas agrupados en clases con
estado.

Cada componente:
  * se dibuja con `dibujar(...)` y se limpia con `destruir()`,
  * expone `tick(...)` si tiene animación,
  * agrupa sus items bajo una etiqueta única para capturar eventos sobre el
    conjunto (el texto tapa al polígono, así que hay que enlazar ambos).
"""

from __future__ import annotations

import itertools
import math
import random
import time
from typing import Callable

import tkinter as tk

from . import config as cfg
from .dominios import CRISTALES, Cristal

_contador = itertools.count()


def _etiqueta(prefijo: str) -> str:
    return f"{prefijo}{next(_contador)}"


def suavizar(t: float) -> float:
    """Curva ease-out cúbica. Arranca rápido y se posa; nada se mueve lineal."""
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def _chaflan(x0, y0, x1, y1, corte=cfg.CHAFLAN) -> list[float]:
    """Rectángulo achaflanado como lista plana de coordenadas para el Canvas."""
    return [x0 + corte, y0, x1 - corte, y0, x1, y0 + corte, x1, y1 - corte,
            x1 - corte, y1, x0 + corte, y1, x0, y1 - corte, x0, y0 + corte]


def _puntos_cristal(cx: float, cy: float, radio: float,
                    giro: float = 0.0) -> list[float]:
    """Hexágono alargado que representa un cristal, opcionalmente rotado."""
    crudos = [(0, -1.0), (0.62, -0.42), (0.62, 0.42),
              (0, 1.0), (-0.62, 0.42), (-0.62, -0.42)]
    cos_g, sin_g = math.cos(giro), math.sin(giro)
    puntos: list[float] = []
    for ux, uy in crudos:
        x = ux * radio
        y = uy * radio
        puntos += [cx + x * cos_g - y * sin_g, cy + x * sin_g + y * cos_g]
    return puntos


# ---------------------------------------------------------------------------
# BOTÓN
# ---------------------------------------------------------------------------

class BotonCristal:
    """Botón achaflanado con glifo, halo y cuatro estados.

    El estado deshabilitado no se limita a ignorar el clic: se apaga
    visualmente, para que nadie pierda tiempo intentando pulsarlo.
    """

    def __init__(self, canvas: tk.Canvas, texto: str, glifo: str,
                 al_pulsar: Callable[[], None], acento: str = cfg.CRISTAL,
                 principal: bool = False):
        self.canvas = canvas
        self.texto = texto
        self.glifo = glifo
        self.al_pulsar = al_pulsar
        self.acento = acento
        self.principal = principal

        self.tag = _etiqueta("boton")
        self.habilitado = True
        self._hover = False
        self._caja = (0, 0, 0, 0)
        self._items: list[int] = []

    def dibujar(self, x: int, y: int, ancho: int, alto: int) -> None:
        self.destruir()
        self._caja = (x, y, x + ancho, y + alto)
        self._pintar()

    def _pintar(self) -> None:
        c = self.canvas
        fondo = cfg.ABISMO
        x0, y0, x1, y1 = self._caja
        activo = self._hover and self.habilitado

        if not self.habilitado:
            borde = cfg.mezclar(self.acento, fondo, 0.18)
            relleno = fondo
            tinta = cfg.mezclar(cfg.TEXTO, fondo, 0.24)
        elif activo:
            borde = cfg.mezclar(self.acento, fondo, 1.0)
            relleno = cfg.mezclar(self.acento, fondo, 0.88)
            tinta = cfg.ABISMO
        else:
            borde = cfg.mezclar(self.acento, fondo, 0.80 if self.principal else 0.45)
            relleno = cfg.mezclar(self.acento, fondo, 0.11 if self.principal else 0.05)
            tinta = cfg.mezclar(self.acento, fondo, 1.0 if self.principal else 0.82)

        if self.habilitado:
            capas = (0.30, 0.17, 0.08) if activo else (0.10, 0.05, 0.02)
            for i, alfa in enumerate(capas):
                g = 3 + i * 3
                self._items.append(c.create_polygon(
                    _chaflan(x0 - g, y0 - g, x1 + g, y1 + g, cfg.CHAFLAN + g),
                    fill="", width=2, outline=cfg.mezclar(self.acento, fondo, alfa),
                    tags=self.tag))

        self._items.append(c.create_polygon(
            _chaflan(x0, y0, x1, y1), fill=relleno, outline=borde, width=1.4,
            tags=self.tag))

        cy = (y0 + y1) // 2
        self._items.append(c.create_text(
            x0 + 24, cy, text=self.glifo, fill=tinta, anchor="w",
            font=cfg.fuente("simbolo", 13), tags=self.tag))
        self._items.append(c.create_text(
            x0 + 46, cy, text=cfg.espaciar(self.texto.upper()), fill=tinta,
            anchor="w", font=cfg.fuente("instrumento_fuerte", 10), tags=self.tag))

        c.tag_bind(self.tag, "<Enter>", self._entrar)
        c.tag_bind(self.tag, "<Leave>", self._salir)
        c.tag_bind(self.tag, "<Button-1>", self._clic)

    def _repintar(self) -> None:
        for i in self._items:
            self.canvas.delete(i)
        self._items.clear()
        self._pintar()

    def _entrar(self, _e=None) -> None:
        if not self.habilitado or self._hover:
            return
        self._hover = True
        self.canvas.configure(cursor="hand2")
        self._repintar()

    def _salir(self, _e=None) -> None:
        if not self._hover:
            return
        self._hover = False
        self.canvas.configure(cursor="")
        self._repintar()

    def _clic(self, _e=None) -> None:
        if self.habilitado:
            self.al_pulsar()

    def habilitar(self, valor: bool) -> None:
        if self.habilitado == valor:
            return
        self.habilitado = valor
        if not valor:
            self._hover = False
            self.canvas.configure(cursor="")
        self._repintar()

    def destruir(self) -> None:
        for i in self._items:
            self.canvas.delete(i)
        self._items.clear()


# ---------------------------------------------------------------------------
# ANILLO DE CRISTALES  (pieza central)
# ---------------------------------------------------------------------------

class AnilloDeCristales:
    """Los siete cristales en órbita. El porcentaje se lee antes por tamaño y
    brillo que por el número.

    Tres modos:
      dormido  — todos pequeños y apagados, rotación muy lenta.
      sondeo   — la órbita se acelera y los cristales laten por turnos.
      lectura  — cada cristal crece hasta su porcentaje; el dominante arde.
    """

    def __init__(self, canvas: tk.Canvas):
        self.canvas = canvas
        self.cristales = CRISTALES
        self.centro = (0, 0)
        self.orbita = 84
        self.angulo = 0.0
        self.modo = "dormido"
        self.dominante: str | None = None

        self.objetivos = {c.clave: 0.0 for c in self.cristales}
        self.actuales = {c.clave: 0.0 for c in self.cristales}
        self._desde = dict(self.actuales)
        self._inicio = 0.0
        self._items: dict[str, list[int]] = {}
        self._centro_items: list[int] = []

    def dibujar(self, cx: int, cy: int, orbita: int) -> None:
        self.destruir()
        self.centro = (cx, cy)
        self.orbita = orbita
        c = self.canvas

        # Disco central: sin él, la cifra flota en el vacío y el anillo se lee
        # como puntos sueltos en vez de como una esfera.
        r_disco = orbita - 26
        c.create_oval(cx - r_disco, cy - r_disco, cx + r_disco, cy + r_disco,
                      fill=cfg.mezclar(cfg.ETER, cfg.NOCHE, 0.07), outline="",
                      tags="anillo_base")
        c.create_oval(cx - orbita, cy - orbita, cx + orbita, cy + orbita,
                      outline=cfg.mezclar(cfg.ETER, cfg.NOCHE, 0.30),
                      tags="anillo_base")
        c.create_oval(cx - r_disco, cy - r_disco, cx + r_disco, cy + r_disco,
                      outline=cfg.mezclar(cfg.ETER, cfg.NOCHE, 0.14),
                      tags="anillo_base")

        # Graduación: 28 muescas en la circunferencia. Es lo que convierte el
        # círculo en la esfera de un instrumento.
        for i in range(28):
            ang = i * (2 * math.pi / 28)
            larga = i % 4 == 0
            r0 = orbita - (7 if larga else 4)
            c.create_line(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0,
                          cx + math.cos(ang) * orbita, cy + math.sin(ang) * orbita,
                          fill=cfg.mezclar(cfg.ETER, cfg.NOCHE,
                                           0.42 if larga else 0.18),
                          tags="anillo_base")

        for cristal in self.cristales:
            radio_linea = c.create_line(cx, cy, cx, cy, fill="", tags="anillo_radio")
            halo = [c.create_polygon(_puntos_cristal(cx, cy, 1), fill="",
                                     outline="", width=2) for _ in range(2)]
            cuerpo = c.create_polygon(_puntos_cristal(cx, cy, 1), fill="",
                                      outline="", width=1.6)
            runa = c.create_text(cx, cy, text="", font=cfg.fuente("runa", 10),
                                 fill="")
            self._items[cristal.clave] = [radio_linea] + halo + [cuerpo, runa]

        self._pintar_centro()

    def fijar(self, emociones: dict[str, float], dominante: str) -> None:
        self.modo = "lectura"
        self.dominante = dominante
        self._desde = dict(self.actuales)
        self.objetivos = {c.clave: emociones.get(c.clave, 0.0)
                          for c in self.cristales}
        self._inicio = time.perf_counter()
        self._pintar_centro()

    def sondear(self) -> None:
        self.modo = "sondeo"
        self.dominante = None
        self._desde = dict(self.actuales)
        self.objetivos = {c.clave: 24.0 for c in self.cristales}
        self._inicio = time.perf_counter()
        self._pintar_centro()

    def reiniciar(self) -> None:
        self.modo = "dormido"
        self.dominante = None
        self._desde = dict(self.actuales)
        self.objetivos = {c.clave: 0.0 for c in self.cristales}
        self._inicio = time.perf_counter()
        self._pintar_centro()

    def fallar(self) -> None:
        """Los cristales se apagan y el centro marca el fallo.

        Un estado de error propio evita el peor patrón posible: dejar el
        resultado anterior en pantalla mientras un mensaje dice que algo salió
        mal. El usuario debe ver de inmediato que no hay lectura válida.
        """
        self.modo = "fallo"
        self.dominante = None
        self._desde = dict(self.actuales)
        self.objetivos = {c.clave: 0.0 for c in self.cristales}
        self._inicio = time.perf_counter()
        self._pintar_centro()

    def _pintar_centro(self) -> None:
        for i in self._centro_items:
            self.canvas.delete(i)
        self._centro_items.clear()
        cx, cy = self.centro
        if self.modo == "lectura" and self.dominante:
            cristal = next(c for c in self.cristales if c.clave == self.dominante)
            pct = self.objetivos[self.dominante]
            self._centro_items.append(self.canvas.create_text(
                cx, cy - 9, text=f"{pct:.0f}", font=cfg.fuente("cifra", 30),
                fill=cristal.color))
            self._centro_items.append(self.canvas.create_text(
                cx, cy + 15, text="POR CIENTO", font=cfg.fuente("llano", 7),
                fill=cfg.mezclar(cfg.TEXTO, cfg.NOCHE, 0.42)))
        elif self.modo == "sondeo":
            self._centro_items.append(self.canvas.create_text(
                cx, cy, text="◈", font=cfg.fuente("simbolo", 20), fill=cfg.CRISTAL))
        elif self.modo == "fallo":
            self._centro_items.append(self.canvas.create_text(
                cx, cy, text="✕", font=cfg.fuente("simbolo", 22), fill=cfg.ALARMA))
        else:
            self._centro_items.append(self.canvas.create_text(
                cx, cy, text="—", font=cfg.fuente("instrumento", 20),
                fill=cfg.mezclar(cfg.TEXTO, cfg.NOCHE, 0.28)))

    def tick(self, ahora: float, dt: float) -> None:
        if not self._items:
            return
        velocidad = {"dormido": 0.055, "sondeo": 1.5,
                     "lectura": 0.075, "fallo": 0.02}[self.modo]
        self.angulo += dt * velocidad

        t = suavizar((ahora - self._inicio) / 0.8)
        cx, cy = self.centro

        for i, cristal in enumerate(self.cristales):
            clave = cristal.clave
            self.actuales[clave] = (self._desde[clave]
                                    + (self.objetivos[clave] - self._desde[clave]) * t)
            pct = self.actuales[clave]
            ang = -math.pi / 2 + i * (2 * math.pi / 7) + self.angulo
            px = cx + math.cos(ang) * self.orbita
            py = cy + math.sin(ang) * self.orbita

            es_dom = clave == self.dominante
            # El salto de tamaño entre el cristal apagado y el dominante es lo
            # que hace legible el resultado de un vistazo: con un rango estrecho
            # los siete parecen iguales y el anillo no comunica nada.
            radio = 11 + 26 * (pct / 100)
            if self.modo == "sondeo":
                # Latido por turnos: cada cristal pulsa con un desfase.
                radio += 5 * (math.sin(ahora * 4 - i * 0.9) + 1) / 2

            intensidad = 0.16 + 0.84 * (pct / 100)
            giro = self.angulo * (1.6 if es_dom else 0.5)
            radio_linea, halo_a, halo_b, cuerpo, runa = self._items[clave]

            # Radio: une el centro con cada cristal. Convierte siete manchas
            # sueltas en una sola figura.
            self.canvas.coords(radio_linea,
                               cx + math.cos(ang) * (self.orbita - 26),
                               cy + math.sin(ang) * (self.orbita - 26),
                               px - math.cos(ang) * radio,
                               py - math.sin(ang) * radio)
            self.canvas.itemconfig(radio_linea, fill=cfg.mezclar(
                cristal.color, cfg.NOCHE, 0.10 + 0.45 * (pct / 100)))

            self.canvas.coords(cuerpo, *_puntos_cristal(px, py, radio, giro))
            self.canvas.itemconfig(
                cuerpo,
                fill=cfg.mezclar(cristal.color, cfg.NOCHE, 0.12 + 0.46 * intensidad),
                outline=cfg.mezclar(cristal.color, cfg.NOCHE, 0.42 + 0.58 * intensidad))

            if es_dom:
                pulso = (math.sin(ahora * 2.4) + 1) / 2
                for j, item in enumerate((halo_a, halo_b)):
                    g = radio + 7 + j * 7
                    self.canvas.coords(item, *_puntos_cristal(px, py, g, giro))
                    self.canvas.itemconfig(item, outline=cfg.mezclar(
                        cristal.color, cfg.NOCHE, (0.30 - j * 0.12) * (0.45 + 0.55 * pulso)))
                self.canvas.coords(runa, px, py)
                self.canvas.itemconfig(runa, text=cristal.runa, fill=cfg.mezclar(
                    cfg.CRISTAL_PALIDO, cfg.NOCHE, 0.9),
                    font=cfg.fuente("runa", max(10, int(radio * 0.9))))
            else:
                for item in (halo_a, halo_b):
                    self.canvas.itemconfig(item, outline="")
                self.canvas.itemconfig(runa, text="")

    def destruir(self) -> None:
        self.canvas.delete("anillo_base")
        self.canvas.delete("anillo_radio")
        for grupo in self._items.values():
            for i in grupo:
                self.canvas.delete(i)
        self._items.clear()
        for i in self._centro_items:
            self.canvas.delete(i)
        self._centro_items.clear()


# ---------------------------------------------------------------------------
# ESQUIRLA  (fila de porcentaje)
# ---------------------------------------------------------------------------

class Esquirla:
    """Una de las siete filas numéricas, con relleno animado.

    El anillo comunica la forma del resultado de un vistazo; estas filas dan la
    cifra exacta, que es lo que el informe necesita transcribir.
    """

    ALTO = 30

    def __init__(self, canvas: tk.Canvas, cristal: Cristal,
                 al_pasar: Callable[[str | None], None] | None = None):
        self.canvas = canvas
        self.cristal = cristal
        self.al_pasar = al_pasar
        self.tag = _etiqueta("esquirla")

        self.objetivo = 0.0
        self.actual = 0.0
        self.dominante = False
        self._inicio = 0.0
        self._desde = 0.0
        self._items: dict[str, int] = {}
        self._pista = (0, 0, 0)

    def dibujar(self, x: int, y: int, ancho: int) -> None:
        self.destruir()
        c = self.canvas
        fondo = cfg.NOCHE
        cy = y + self.ALTO // 2
        x_pista = x + 122
        ancho_pista = ancho - 122 - 66

        self._items["fondo"] = c.create_rectangle(
            x, y, x + ancho, y + self.ALTO, fill=fondo, outline="", tags=self.tag)
        self._items["runa"] = c.create_text(
            x + 10, cy, text=self.cristal.runa, anchor="w",
            font=cfg.fuente("runa", 15), tags=self.tag,
            fill=cfg.mezclar(self.cristal.color, fondo, 0.45))
        self._items["nombre"] = c.create_text(
            x + 34, cy, text=self.cristal.nombre, anchor="w",
            font=cfg.fuente("llano", 11), tags=self.tag,
            fill=cfg.mezclar(cfg.TEXTO, fondo, 0.58))
        self._items["pista"] = c.create_rectangle(
            x_pista, cy - 4, x_pista + ancho_pista, cy + 4,
            fill=cfg.mezclar(cfg.PLATA_FRIA, fondo, 0.09), outline="", tags=self.tag)
        self._items["relleno"] = c.create_rectangle(
            x_pista, cy - 4, x_pista, cy + 4,
            fill=self.cristal.color, outline="", tags=self.tag)
        self._items["pct"] = c.create_text(
            x + ancho - 8, cy, text="—", anchor="e",
            font=cfg.fuente("cifra", 12), tags=self.tag,
            fill=cfg.mezclar(cfg.TEXTO, fondo, 0.4))

        self._pista = (x_pista, ancho_pista, cy)

        if self.al_pasar is not None:
            c.tag_bind(self.tag, "<Enter>",
                       lambda _e: self.al_pasar(self.cristal.senal))
            c.tag_bind(self.tag, "<Leave>", lambda _e: self.al_pasar(None))

    def fijar(self, porcentaje: float, dominante: bool) -> None:
        self._desde = self.actual
        self.objetivo = porcentaje
        self.dominante = dominante
        self._inicio = time.perf_counter()
        self._estilo()

    def reiniciar(self) -> None:
        self._desde = self.actual
        self.objetivo = 0.0
        self.dominante = False
        self._inicio = time.perf_counter()
        self._estilo(vacio=True)

    def _estilo(self, vacio: bool = False) -> None:
        c = self.canvas
        fondo = cfg.NOCHE
        col = self.cristal.color
        if not self._items:
            return
        if vacio:
            c.itemconfig(self._items["runa"], fill=cfg.mezclar(col, fondo, 0.45),
                         font=cfg.fuente("runa", 15))
            c.itemconfig(self._items["nombre"], font=cfg.fuente("llano", 11),
                         fill=cfg.mezclar(cfg.TEXTO, fondo, 0.58))
            c.itemconfig(self._items["pct"], text="—", font=cfg.fuente("cifra", 12),
                         fill=cfg.mezclar(cfg.TEXTO, fondo, 0.4))
            c.itemconfig(self._items["fondo"], fill=fondo)
            c.itemconfig(self._items["relleno"], fill=cfg.mezclar(col, fondo, 0.5))
            return

        c.itemconfig(self._items["runa"],
                     fill=cfg.mezclar(col, fondo, 1.0 if self.dominante else 0.55),
                     font=cfg.fuente("runa", 17 if self.dominante else 15))
        c.itemconfig(self._items["nombre"],
                     fill=cfg.TEXTO if self.dominante
                     else cfg.mezclar(cfg.TEXTO, fondo, 0.58),
                     font=cfg.fuente("llano", 11,
                                     "bold" if self.dominante else "normal"))
        c.itemconfig(self._items["pct"],
                     fill=col if self.dominante
                     else cfg.mezclar(cfg.TEXTO, fondo, 0.5),
                     font=cfg.fuente("cifra", 14 if self.dominante else 12))
        c.itemconfig(self._items["fondo"],
                     fill=cfg.mezclar(col, fondo, 0.10) if self.dominante else fondo)
        c.itemconfig(self._items["relleno"],
                     fill=col if self.dominante else cfg.mezclar(col, fondo, 0.5))

    def tick(self, ahora: float) -> None:
        if not self._items or abs(self.actual - self.objetivo) < 0.05:
            return
        t = suavizar((ahora - self._inicio) / 0.7)
        self.actual = self._desde + (self.objetivo - self._desde) * t
        x_pista, ancho_pista, cy = self._pista
        largo = ancho_pista * max(0.0, self.actual) / 100
        self.canvas.coords(self._items["relleno"],
                           x_pista, cy - 4, x_pista + largo, cy + 4)
        if self.objetivo > 0:
            self.canvas.itemconfig(self._items["pct"], text=f"{self.actual:.1f}%")

    def destruir(self) -> None:
        for i in self._items.values():
            self.canvas.delete(i)
        self._items.clear()


# ---------------------------------------------------------------------------
# POLVO ESTELAR  (fondo animado)
# ---------------------------------------------------------------------------

class PolvoEstelar:
    """Motas de luz que ascienden por el fondo de la ventana.

    Deliberadamente lentas y tenues: el movimiento debe percibirse solo de reojo.
    Una animación de fondo que reclama atención compite con el contenido.
    """

    def __init__(self, canvas: tk.Canvas, cantidad: int = 34):
        self.canvas = canvas
        self.cantidad = cantidad
        self.rnd = random.Random(9)
        self.motas: list[dict] = []
        self._ancho = 1
        self._alto = 1

    def dibujar(self, ancho: int, alto: int) -> None:
        self.destruir()
        self._ancho, self._alto = ancho, alto
        for _ in range(self.cantidad):
            self.motas.append(self._nacer(y=self.rnd.uniform(0, alto)))

    def _nacer(self, y: float | None = None) -> dict:
        r = self.rnd
        tam = r.uniform(0.7, 2.1)
        brillo = r.uniform(0.10, 0.42)
        color = cfg.CRISTAL_PALIDO if r.random() < 0.78 else cfg.AMBAR
        x = r.uniform(0, self._ancho)
        y = self._alto + 8 if y is None else y
        item = self.canvas.create_oval(
            x - tam, y - tam, x + tam, y + tam,
            fill=cfg.mezclar(color, cfg.ABISMO, brillo), outline="",
            tags="polvo")
        self.canvas.tag_lower(item)
        return {"item": item, "x": x, "y": y, "r": tam,
                "vel": r.uniform(4.0, 13.0), "deriva": r.uniform(-3, 3)}

    def tick(self, dt: float) -> None:
        for m in self.motas:
            m["y"] -= m["vel"] * dt
            m["x"] += m["deriva"] * dt
            if m["y"] < -10:
                self.canvas.delete(m["item"])
                m.update(self._nacer())
            else:
                r = m["r"]
                self.canvas.coords(m["item"], m["x"] - r, m["y"] - r,
                                   m["x"] + r, m["y"] + r)

    def destruir(self) -> None:
        for m in self.motas:
            self.canvas.delete(m["item"])
        self.motas.clear()
