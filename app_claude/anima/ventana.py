"""
La ventana: ensamblaje de todo lo anterior.

Este módulo orquesta. No sabe cómo hablarle a DeepFace (eso es `analisis`), ni
cómo se dibuja un halo (eso es `lienzo`), ni de qué color es la tristeza (eso es
`dominios`). Solo decide qué se muestra y cuándo.

Sobre los hilos: Tkinter no es seguro entre hilos. Tocar un widget desde un hilo
que no es el principal produce cuelgues aleatorios muy difíciles de reproducir.
El patrón usado aquí es el correcto y el único que se usa en toda la app:

    hilo de trabajo  ──►  queue.Queue  ──►  bucle after() del hilo principal

El hilo calcula y deposita el resultado; el hilo de la interfaz lo recoge y
dibuja. Ningún hilo secundario toca un solo píxel.
"""

from __future__ import annotations

import math
import queue
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog

from PIL import Image, ImageTk

from . import analisis, config as cfg, lienzo, registro
from .componentes import AnilloDeCristales, BotonCristal, Esquirla, PolvoEstelar
from .dominios import CRISTALES, por_clave


class Anima:
    """Aplicación completa. Una instancia por ventana."""

    def __init__(self, raiz: tk.Tk):
        self.raiz = raiz
        self.raiz.title(cfg.TITULO_VENTANA)
        self.raiz.geometry(f"{cfg.VENTANA_ANCHO}x{cfg.VENTANA_ALTO}")
        self.raiz.minsize(cfg.VENTANA_MIN_ANCHO, cfg.VENTANA_MIN_ALTO)
        self.raiz.configure(bg=cfg.ABISMO)

        self.lienzo = tk.Canvas(raiz, bg=cfg.ABISMO, highlightthickness=0, bd=0)
        self.lienzo.pack(fill="both", expand=True)

        # --- estado ---
        self.ruta_actual: Path | None = None
        self.imagen_actual: Image.Image | None = None
        self.lectura_actual: analisis.Lectura | None = None
        self.motor_listo = False
        self.cargando = True
        self.analizando = False
        self.error_actual: tuple[str, str, str] | None = None

        self._buzon: queue.Queue = queue.Queue()
        self._foto_espejo: ImageTk.PhotoImage | None = None
        self._item_espejo: int | None = None
        self._items_veredicto: list[int] = []
        self._id_bucle: str | None = None
        self._id_redibujo: str | None = None
        self._ultimo_tick = time.perf_counter()
        self._inicio = time.perf_counter()
        self._tam_espejo = (0, 0)
        self._mensaje = ""
        self._tono = cfg.TEXTO_TENUE

        # --- componentes ---
        self.polvo = PolvoEstelar(self.lienzo)
        self.anillo = AnilloDeCristales(self.lienzo)
        self.esquirlas = [Esquirla(self.lienzo, c, self._susurrar)
                          for c in CRISTALES]
        self.boton_cargar = BotonCristal(
            self.lienzo, cfg.BOTON_CARGAR, "◇", self.convocar_retrato, cfg.CRISTAL)
        self.boton_analizar = BotonCristal(
            self.lienzo, cfg.BOTON_ANALIZAR, "◈", self.sondear, cfg.AMBAR,
            principal=True)
        self.boton_grabar = BotonCristal(
            self.lienzo, cfg.BOTON_GRABAR, "⬡", self.grabar_cristal, cfg.PLATA_FRIA)
        self.boton_analizar.habilitado = False
        self.boton_grabar.habilitado = False

        # --- enlaces ---
        self.raiz.bind("<Configure>", self._al_redimensionar)
        self.raiz.bind("<Control-o>", lambda _e: self.convocar_retrato())
        self.raiz.bind("<Return>", lambda _e: self.sondear())
        self.raiz.bind("<Control-s>", lambda _e: self.grabar_cristal())
        self.raiz.protocol("WM_DELETE_WINDOW", self.cerrar)

        self.raiz.after(60, self._primer_dibujo)

    # ------------------------------------------------------------------ #
    # ARRANQUE
    # ------------------------------------------------------------------ #

    def _primer_dibujo(self) -> None:
        self._maquetar()
        self._decir(cfg.DESPERTANDO, cfg.TEXTO_TENUE)
        self.raiz.config(cursor="watch")
        # update_idletasks() fuerza el repintado sin procesar eventos: la ventana
        # queda COMPLETAMENTE pintada antes de bloquearse. Con update() a secas
        # habría reentrada del bucle de eventos, que en Tk trae sorpresas.
        self.raiz.update_idletasks()
        self.raiz.after(50, self._templar_motor)

    def _templar_motor(self) -> None:
        """Carga TensorFlow y los pesos. **En el hilo principal, a propósito.**

        Esto bloquea la interfaz unos segundos al arrancar, y es deliberado.

        La versión anterior lo hacía en un hilo secundario, que es lo que uno
        haría por instinto para no congelar nada. El problema: cuando TensorFlow
        se inicializa fuera del hilo principal, el proceso ya no consigue
        terminar nunca. La ventana se cierra y el proceso sigue vivo consumiendo
        RAM — un zombi por cada vez que se abre la app. Ni `os._exit()` ni
        `TerminateProcess()` lo matan, porque el bloqueo está por debajo de
        Python, en el descargue de las DLL de TensorFlow.

        Comprobado el 2026-08-07 con reproducciones mínimas de ~25 líneas:
            TF en el hilo principal   -> el proceso muere solo.
            TF en un hilo secundario  -> el proceso NO muere jamás.
            TF iniciado en el principal y USADO desde hilos -> muere solo.

        Por eso el arranque bloquea una vez, y a partir de ahí cada análisis sí
        corre en su propio hilo sin congelar nada.

        Mientras tanto la ventana ya está dibujada, con el cursor de espera y un
        mensaje explícito: una pantalla quieta que anuncia que está cargando se
        lee como carga; una animación congelada se lee como cuelgue. Por eso el
        bucle de animación no arranca hasta el final de este método.
        """
        try:
            analisis.importar_motor()
        except Exception as exc:
            self._fallo_al_templar(exc)
            return
        # Respiro entre los dos tramos: la ventana se repinta y Windows vuelve a
        # contar desde cero antes de declararla "no responde".
        self._decir(cfg.DESPERTANDO_PASO2, cfg.TEXTO_TENUE)
        self.raiz.update_idletasks()
        self.raiz.after(50, self._calentar_motor)

    def _calentar_motor(self) -> None:
        """Segundo tramo de la carga: pesos y grafo del modelo."""
        try:
            analisis.calentar_motor()
            self.motor_listo = True
            self._decir("Instrumento listo. Convoca un retrato.", cfg.ETER)
        except Exception as exc:
            self._fallo_al_templar(exc)
            return
        self._terminar_carga()

    def _fallo_al_templar(self, exc: Exception) -> None:
        self.motor_listo = False
        self._mostrar_error(cfg.ERR_MODELO_TITULO, cfg.ERR_MODELO_CUERPO, str(exc))
        self._decir("Los cristales no responden.", cfg.ALARMA)
        self._terminar_carga()

    def _terminar_carga(self) -> None:
        """Cierra el estado de carga y arranca el bucle de animación.

        La animación no empieza antes a propósito: una animación congelada se
        lee como un cuelgue, mientras que una pantalla quieta que dice "cargando"
        se lee como lo que es.
        """
        self.cargando = False
        self.raiz.config(cursor="")
        self.boton_analizar.habilitar(self.motor_listo
                                      and self.ruta_actual is not None)
        self._pintar_veredicto()
        ahora = time.perf_counter()
        self._ultimo_tick = ahora
        self._inicio = ahora
        self._id_bucle = self.raiz.after(cfg.FPS, self._bucle)

    # ------------------------------------------------------------------ #
    # BUCLE PRINCIPAL
    # ------------------------------------------------------------------ #

    def _bucle(self) -> None:
        ahora = time.perf_counter()
        dt = min(0.1, ahora - self._ultimo_tick)
        self._ultimo_tick = ahora

        self.polvo.tick(dt)
        self.anillo.tick(ahora, dt)
        for esquirla in self.esquirlas:
            esquirla.tick(ahora)
        self._latir_titulo(ahora)
        self._vaciar_buzon()

        self._id_bucle = self.raiz.after(cfg.FPS, self._bucle)

    def _vaciar_buzon(self) -> None:
        """Recoge lo que dejaron los hilos de trabajo. Solo aquí se dibuja."""
        while True:
            try:
                clase, carga = self._buzon.get_nowait()
            except queue.Empty:
                return

            if clase == "lectura":
                self._recibir_lectura(carga)
            elif clase == "fallo":
                self._recibir_fallo(carga)

    def _latir_titulo(self, ahora: float) -> None:
        """Respiración lentísima del título. 7 segundos por ciclo."""
        if not hasattr(self, "_item_titulo"):
            return
        fase = (math.sin((ahora - self._inicio) * 2 * math.pi / 7) + 1) / 2
        self.lienzo.itemconfig(
            self._item_titulo,
            fill=cfg.mezclar(cfg.CRISTAL_PALIDO, cfg.CRISTAL, fase))

    # ------------------------------------------------------------------ #
    # MAQUETACIÓN
    # ------------------------------------------------------------------ #

    def _al_redimensionar(self, evento) -> None:
        if evento.widget is not self.raiz:
            return
        # Rehacer la maqueta en cada píxel de arrastre recompondría imágenes con
        # Pillow decenas de veces por segundo. Se espera a que el usuario suelte.
        if self._id_redibujo is not None:
            self.raiz.after_cancel(self._id_redibujo)
        self._id_redibujo = self.raiz.after(140, self._maquetar)

    def _maquetar(self) -> None:
        self._id_redibujo = None
        c = self.lienzo
        c.delete("all")
        self._item_espejo = None
        self._items_veredicto.clear()

        ancho = max(self.raiz.winfo_width(), cfg.VENTANA_MIN_ANCHO)
        alto = max(self.raiz.winfo_height(), cfg.VENTANA_MIN_ALTO)

        self.polvo.dibujar(ancho, alto)
        self._dibujar_bordes(ancho, alto)
        cima = self._dibujar_cabecera(ancho) + 16

        alto_pie = 108
        fondo_cuerpo = alto - alto_pie
        alto_cuerpo = fondo_cuerpo - cima

        util = ancho - 2 * cfg.MARGEN - cfg.CANAL
        ancho_espejo = int(util * 0.49)
        ancho_lectura = util - ancho_espejo
        x_espejo = cfg.MARGEN
        x_lectura = x_espejo + ancho_espejo + cfg.CANAL

        self._caja_espejo = (x_espejo, cima, ancho_espejo, alto_cuerpo)
        self._caja_lectura = (x_lectura, cima, ancho_lectura, alto_cuerpo)

        self._dibujar_espejo()
        self._dibujar_lectura()
        self._dibujar_pie(ancho, fondo_cuerpo, alto)

    def _dibujar_bordes(self, ancho: int, alto: int) -> None:
        """Encuadre de la ventana: dos líneas finas con las esquinas cortadas.

        Sustituye a cualquier ornamento de esquina. La app se presenta como una
        pieza de vidrio recortada, no como una página enmarcada.
        """
        c = self.lienzo
        m, corte = 10, 26
        borde = cfg.mezclar(cfg.ETER, cfg.ABISMO, 0.42)
        tenue = cfg.mezclar(cfg.ETER, cfg.ABISMO, 0.16)
        puntos = [m + corte, m, ancho - m - corte, m, ancho - m, m + corte,
                  ancho - m, alto - m - corte, ancho - m - corte, alto - m,
                  m + corte, alto - m, m, alto - m - corte, m, m + corte]
        c.create_polygon(puntos, fill="", outline=borde, width=1)
        # Muescas de esquina: cuatro trazos claros que sugieren facetas.
        for x, y, dx, dy in ((m, m, 1, 1), (ancho - m, m, -1, 1),
                             (m, alto - m, 1, -1), (ancho - m, alto - m, -1, -1)):
            c.create_line(x + corte * dx, y, x + (corte + 34) * dx, y,
                          fill=cfg.CRISTAL, width=1)
            c.create_line(x, y + corte * dy, x, y + (corte + 34) * dy, fill=tenue)

    def _dibujar_cabecera(self, ancho: int) -> int:
        c = self.lienzo
        cx = ancho // 2

        c.create_text(cx, 36, text=cfg.espaciar(cfg.SELLO),
                      font=cfg.fuente("llano", 7),
                      fill=cfg.mezclar(cfg.PLATA_FRIA, cfg.ABISMO, 0.38))

        self._item_titulo = c.create_text(
            cx, 72, text=cfg.espaciar(cfg.TITULO, 4),
            font=cfg.fuente("instrumento", 38), fill=cfg.CRISTAL_PALIDO)

        # Regla partida por un cristal: separa el título del subtítulo sin
        # recurrir a una línea corrida, que sería plana.
        y = 104
        for signo in (-1, 1):
            c.create_line(cx + signo * 18, y, cx + signo * 168, y,
                          fill=cfg.mezclar(cfg.ETER, cfg.ABISMO, 0.5))
            c.create_line(cx + signo * 176, y, cx + signo * 210, y,
                          fill=cfg.mezclar(cfg.ETER, cfg.ABISMO, 0.22))
        c.create_polygon(
            cx, y - 7, cx + 5, y, cx, y + 7, cx - 5, y,
            fill=cfg.mezclar(cfg.CRISTAL, cfg.ABISMO, 0.55), outline=cfg.CRISTAL)

        c.create_text(cx, 124, text=cfg.espaciar(cfg.SUBTITULO),
                      font=cfg.fuente("llano", 8),
                      fill=cfg.mezclar(cfg.PLATA_FRIA, cfg.ABISMO, 0.62))
        c.create_text(cx, 148, text=cfg.DIVISA,
                      font=cfg.fuente("glosa", 12, estilo="italic"),
                      fill=cfg.mezclar(cfg.TEXTO, cfg.ABISMO, 0.5))
        return 158

    def _rotulo(self, x: int, y: int, ancho: int, texto: str) -> None:
        """Rótulo de panel: un cristal pequeño, el nombre y una regla."""
        c = self.lienzo
        c.create_polygon(x + 4, y - 5, x + 8, y, x + 4, y + 5, x, y,
                         fill=cfg.mezclar(cfg.CRISTAL, cfg.ABISMO, 0.5),
                         outline=cfg.CRISTAL)
        c.create_text(x + 20, y, text=cfg.espaciar(texto), anchor="w",
                      font=cfg.fuente("instrumento_fuerte", 9), fill=cfg.CRISTAL)
        ancho_texto = len(cfg.espaciar(texto)) * 6 + 30
        c.create_line(x + ancho_texto, y, x + ancho, y,
                      fill=cfg.mezclar(cfg.ETER, cfg.ABISMO, 0.24))

    # ------------------------------------------------------------------ #
    # PANEL IZQUIERDO: EL ESPEJO
    # ------------------------------------------------------------------ #

    def _dibujar_espejo(self) -> None:
        x, y, ancho, alto = self._caja_espejo
        self._rotulo(x, y, ancho, cfg.PANEL_ESPEJO)
        self._tam_espejo = (ancho, alto - 20)
        self._pintar_espejo()

    def _pintar_espejo(self) -> None:
        """Recompone la plancha del retrato y la coloca en el Canvas."""
        x, y, _, _ = self._caja_espejo
        p_ancho, p_alto = self._tam_espejo
        if p_ancho <= 0 or p_alto <= 0:
            return

        cristal = rostro = None
        pct = 0.0
        if self.lectura_actual is not None:
            cristal = por_clave(self.lectura_actual.dominante)
            rostro = self.lectura_actual.rostro
            pct = self.lectura_actual.confianza

        plancha = lienzo.componer_espejo(self.imagen_actual, p_ancho, p_alto,
                                         cfg.NOCHE, rostro, cristal, pct)
        self._foto_espejo = ImageTk.PhotoImage(plancha)

        if self._item_espejo is not None:
            self.lienzo.delete(self._item_espejo)
        self._item_espejo = self.lienzo.create_image(
            x, y + 20, image=self._foto_espejo, anchor="nw")
        self.lienzo.tag_lower(self._item_espejo)
        self.lienzo.tag_lower("polvo")

    # ------------------------------------------------------------------ #
    # PANEL DERECHO: VEREDICTO + CRISTALES
    # ------------------------------------------------------------------ #

    def _dibujar_lectura(self) -> None:
        x, y, ancho, alto = self._caja_lectura
        c = self.lienzo

        alto_esquirlas = len(self.esquirlas) * Esquirla.ALTO
        y_esquirlas = y + alto - alto_esquirlas - 34
        y_rotulo_cristales = y_esquirlas - 20

        # --- zona del veredicto ---
        self._rotulo(x, y, ancho, cfg.PANEL_VEREDICTO)
        cima = y + 20
        fondo_veredicto = y_rotulo_cristales - 26
        c.create_polygon(
            lienzo_chaflan(x, cima, x + ancho, fondo_veredicto),
            fill=cfg.NOCHE, outline=cfg.mezclar(cfg.ETER, cfg.ABISMO, 0.3))

        alto_zona = fondo_veredicto - cima
        orbita = max(52, min(84, alto_zona // 2 - 16))
        anillo_cx = x + 24 + orbita
        anillo_cy = cima + alto_zona // 2
        self.anillo.dibujar(anillo_cx, anillo_cy, orbita)

        self._zona_texto = (anillo_cx + orbita + 26, cima,
                            x + ancho - (anillo_cx + orbita + 26) - 16, alto_zona)

        # --- zona de los siete ---
        self._rotulo(x, y_rotulo_cristales, ancho, cfg.PANEL_CRISTALES)
        c.create_polygon(
            lienzo_chaflan(x, y_esquirlas - 8, x + ancho,
                           y_esquirlas + alto_esquirlas + 8),
            fill=cfg.NOCHE, outline=cfg.mezclar(cfg.ETER, cfg.ABISMO, 0.22))
        for i, esquirla in enumerate(self.esquirlas):
            esquirla.dibujar(x + 12, y_esquirlas + i * Esquirla.ALTO, ancho - 24)

        self._item_meta = c.create_text(
            x + 4, y + alto - 8, anchor="w", text="",
            font=cfg.fuente("llano", 9),
            fill=cfg.mezclar(cfg.TEXTO, cfg.ABISMO, 0.38))

        self._pintar_veredicto()
        self._refrescar_meta()

    def _pintar_veredicto(self) -> None:
        """Texto a la derecha del anillo: vacío, error o emoción dominante."""
        for i in self._items_veredicto:
            self.lienzo.delete(i)
        self._items_veredicto.clear()
        if not hasattr(self, "_zona_texto"):
            return

        c = self.lienzo
        x, y, ancho, alto = self._zona_texto
        medio = y + alto // 2

        # Todo se apila desde arriba con anclaje "nw". Con anclaje al centro, un
        # texto que envuelve en tres líneas crece hacia arriba y se come al
        # título que tiene encima: eso es exactamente lo que pasaba antes.
        if self.error_actual is not None:
            titulo, cuerpo, pista = self.error_actual
            self._items_veredicto.append(c.create_text(
                x, y + 16, anchor="nw", text=titulo, width=ancho,
                font=cfg.fuente("instrumento_fuerte", 15), fill=cfg.ALARMA))
            self._items_veredicto.append(c.create_text(
                x, y + 48, anchor="nw", text=cuerpo, width=ancho,
                font=cfg.fuente("glosa", 12),
                fill=cfg.mezclar(cfg.TEXTO, cfg.NOCHE, 0.72)))
            if pista:
                self._items_veredicto.append(c.create_text(
                    x, y + alto - 20, anchor="nw", text=pista[:110], width=ancho,
                    font=cfg.fuente("llano", 8),
                    fill=cfg.mezclar(cfg.TEXTO, cfg.NOCHE, 0.3)))
            return

        if self.cargando:
            self._items_veredicto.append(c.create_text(
                x, y + 22, anchor="nw", text=cfg.espaciar(cfg.DESPERTANDO_TITULO),
                font=cfg.fuente("instrumento_fuerte", 13), fill=cfg.CRISTAL))
            self._items_veredicto.append(c.create_text(
                x, y + 54, anchor="nw", text=cfg.DESPERTANDO_CUERPO, width=ancho,
                font=cfg.fuente("glosa", 12),
                fill=cfg.mezclar(cfg.TEXTO, cfg.NOCHE, 0.55)))
            return

        if self.lectura_actual is None:
            self._items_veredicto.append(c.create_text(
                x, medio, anchor="w", text=cfg.VEREDICTO_VACIO, width=ancho,
                font=cfg.fuente("glosa", 13),
                fill=cfg.mezclar(cfg.TEXTO, cfg.NOCHE, 0.45)))
            return

        cristal = por_clave(self.lectura_actual.dominante)
        self._items_veredicto.append(c.create_text(
            x, y + 14, anchor="nw", text=cristal.nombre.upper(),
            font=cfg.fuente("instrumento", 34), fill=cfg.CRISTAL_PALIDO))
        self._items_veredicto.append(c.create_text(
            x, y + 62, anchor="nw",
            text=f"{cristal.runa_nombre} · {cristal.runa_sentido}",
            font=cfg.fuente("glosa", 12, estilo="italic"), fill=cristal.color))
        self._items_veredicto.append(c.create_text(
            x, y + 88, anchor="nw", text=cristal.senal, width=ancho,
            font=cfg.fuente("llano", 10),
            fill=cfg.mezclar(cfg.TEXTO, cfg.NOCHE, 0.55)))

        if self.lectura_actual.rostros_totales > 1:
            self._items_veredicto.append(c.create_text(
                x, y + alto - 22, anchor="nw", width=ancho,
                text=(f"{self.lectura_actual.rostros_totales} rostros detectados; "
                      "se leyó el de mayor tamaño."),
                font=cfg.fuente("llano", 9), fill=cfg.ARCANO))

    def _refrescar_meta(self) -> None:
        if not hasattr(self, "_item_meta"):
            return
        if self.lectura_actual is not None:
            l = self.lectura_actual
            texto = (f"{l.ruta.name}   ·   {l.tamano_imagen[0]}×{l.tamano_imagen[1]} px"
                     f"   ·   {l.rostros_totales} rostro(s)   ·   {l.milisegundos} ms"
                     f"   ·   detector opencv")
        elif self.ruta_actual is not None:
            texto = f"{self.ruta_actual.name}   ·   sin sondear"
        else:
            texto = "Sin retrato en el espejo"
        self.lienzo.itemconfig(self._item_meta, text=texto)

    # ------------------------------------------------------------------ #
    # PIE
    # ------------------------------------------------------------------ #

    def _dibujar_pie(self, ancho: int, cima: int, alto: int) -> None:
        y = cima + 20
        for boton, w, x in ((self.boton_cargar, 228, cfg.MARGEN),
                            (self.boton_analizar, 240, cfg.MARGEN + 246),
                            (self.boton_grabar, 216, cfg.MARGEN + 504)):
            boton.dibujar(x, y, w, 42)

        self._item_mensaje = self.lienzo.create_text(
            cfg.MARGEN + 2, alto - 28, anchor="w", text=self._mensaje,
            font=cfg.fuente("llano", 10), fill=self._tono)
        self.lienzo.create_text(
            ancho - cfg.MARGEN, alto - 28, anchor="e",
            text="Ctrl+O convocar   ·   Enter sondear   ·   Ctrl+S grabar",
            font=cfg.fuente("llano", 9),
            fill=cfg.mezclar(cfg.TEXTO, cfg.ABISMO, 0.26))

    def _decir(self, texto: str, tono: str = cfg.TEXTO_TENUE) -> None:
        self._mensaje = texto
        self._tono = tono
        if hasattr(self, "_item_mensaje"):
            self.lienzo.itemconfig(self._item_mensaje, text=texto, fill=tono)

    def _susurrar(self, senal: str | None) -> None:
        """Al pasar el ratón por una fila se explica la señal facial."""
        if senal:
            self._decir("Señal en el rostro:   " + senal,
                        cfg.mezclar(cfg.PLATA_FRIA, cfg.ABISMO, 0.9))
        elif self.lectura_actual is not None:
            c = por_clave(self.lectura_actual.dominante)
            self._decir(f"Runa {c.runa_nombre}: {c.runa_sentido}.", cfg.ETER)
        else:
            self._decir("Convoca un retrato para comenzar.", cfg.TEXTO_TENUE)

    # ------------------------------------------------------------------ #
    # ACCIONES
    # ------------------------------------------------------------------ #

    def convocar_retrato(self) -> None:
        if self.analizando:
            return
        ruta = filedialog.askopenfilename(
            title="Convocar un retrato",
            filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.bmp *.webp"),
                       ("Todos los archivos", "*.*")])
        if not ruta:
            return
        try:
            self.imagen_actual = analisis.abrir_imagen(ruta)
        except analisis.ImagenInvalida as exc:
            registro.registrar_fallo(ruta, "IMAGEN_INVALIDA", str(exc))
            self.imagen_actual = None
            self.ruta_actual = None
            self.lectura_actual = None
            self.anillo.reiniciar()
            self._mostrar_error(cfg.ERR_IMAGEN_TITULO, cfg.ERR_IMAGEN_CUERPO,
                                str(exc))
            self.boton_analizar.habilitar(False)
            self.boton_grabar.habilitar(False)
            self._pintar_espejo()
            self._refrescar_meta()
            self._decir("El archivo no pudo leerse como imagen.", cfg.ALARMA)
            return

        self.ruta_actual = Path(ruta)
        self.lectura_actual = None
        self.error_actual = None
        self.anillo.reiniciar()
        for esquirla in self.esquirlas:
            esquirla.reiniciar()
        self._pintar_espejo()
        self._pintar_veredicto()
        self._refrescar_meta()
        self.boton_grabar.habilitar(False)
        self.boton_analizar.habilitar(self.motor_listo)
        if self.motor_listo:
            self._decir(f"Retrato en el espejo: {self.ruta_actual.name}. "
                        "Pulsa Sondear.", cfg.ETER)
        else:
            self._decir("Retrato listo. Esperando a que templen los cristales…",
                        cfg.TEXTO_TENUE)

    def sondear(self) -> None:
        if self.analizando or self.ruta_actual is None or not self.motor_listo:
            return
        self.analizando = True
        self.error_actual = None
        self.lectura_actual = None
        for esquirla in self.esquirlas:
            esquirla.reiniciar()
        self.anillo.sondear()
        self._pintar_veredicto()
        self._items_veredicto.append(self.lienzo.create_text(
            self._zona_texto[0], self._zona_texto[1] + self._zona_texto[3] // 2,
            anchor="w", text=cfg.espaciar(cfg.SONDEO_EN_CURSO),
            font=cfg.fuente("instrumento_fuerte", 13), fill=cfg.CRISTAL))
        self.boton_cargar.habilitar(False)
        self.boton_analizar.habilitar(False)
        self.boton_grabar.habilitar(False)
        self._decir("Sondeando el ánima…", cfg.CRISTAL)

        threading.Thread(target=self._trabajar, args=(self.ruta_actual,),
                         daemon=True).start()

    def _trabajar(self, ruta: Path) -> None:
        """Se ejecuta FUERA del hilo de la interfaz. No toca ni un widget."""
        try:
            self._buzon.put(("lectura", analisis.analizar(ruta)))
        except Exception as exc:
            self._buzon.put(("fallo", (ruta, exc)))

    def _recibir_lectura(self, lectura: analisis.Lectura) -> None:
        self.analizando = False
        self.lectura_actual = lectura
        self.error_actual = None

        self.anillo.fijar(lectura.emociones, lectura.dominante)
        for esquirla in self.esquirlas:
            pct = lectura.emociones.get(esquirla.cristal.clave, 0.0)
            esquirla.fijar(pct, esquirla.cristal.clave == lectura.dominante)

        self._pintar_espejo()
        self._pintar_veredicto()
        self._refrescar_meta()
        self.boton_cargar.habilitar(True)
        self.boton_analizar.habilitar(True)
        self.boton_grabar.habilitar(True)

        destino = registro.registrar(lectura)
        cristal = por_clave(lectura.dominante)
        self._decir(f"{cristal.nombre} al {lectura.confianza:.1f} %   ·   "
                    f"anotado en {destino.name}", cristal.color)

    def _recibir_fallo(self, carga) -> None:
        ruta, exc = carga
        self.analizando = False
        self.lectura_actual = None
        self.anillo.fallar()
        for esquirla in self.esquirlas:
            esquirla.reiniciar()
        self.boton_cargar.habilitar(True)
        self.boton_analizar.habilitar(True)
        self.boton_grabar.habilitar(False)

        if isinstance(exc, analisis.SinRostro):
            motivo = "SIN_ROSTRO"
            self._mostrar_error(cfg.ERR_SIN_ROSTRO_TITULO,
                                cfg.ERR_SIN_ROSTRO_CUERPO, "")
            self._decir("No se halló ningún rostro en el retrato.", cfg.ALARMA)
        elif isinstance(exc, analisis.ImagenInvalida):
            motivo = "IMAGEN_INVALIDA"
            self._mostrar_error(cfg.ERR_IMAGEN_TITULO, cfg.ERR_IMAGEN_CUERPO,
                                str(exc))
            self._decir("El archivo no es una imagen válida.", cfg.ALARMA)
        elif isinstance(exc, analisis.ModeloNoDisponible):
            motivo = "MODELO_NO_DISPONIBLE"
            self._mostrar_error(cfg.ERR_MODELO_TITULO, cfg.ERR_MODELO_CUERPO,
                                str(exc))
            self._decir("Los modelos de DeepFace no están disponibles.", cfg.ALARMA)
        else:
            motivo = "ERROR_INESPERADO"
            self._mostrar_error(cfg.ERR_DESCONOCIDO_TITULO,
                                cfg.ERR_DESCONOCIDO_CUERPO, str(exc))
            self._decir("Fallo inesperado durante el sondeo.", cfg.ALARMA)

        registro.registrar_fallo(ruta, motivo, str(exc))
        self._pintar_espejo()

    def _mostrar_error(self, titulo: str, cuerpo: str, pista: str) -> None:
        self.error_actual = (titulo, cuerpo, pista)
        for esquirla in self.esquirlas:
            esquirla.reiniciar()
        self._pintar_veredicto()
        # Sin esto, la línea de metadatos sigue anunciando el tamaño y el tiempo
        # de la lectura ANTERIOR mientras el panel dice que no hubo lectura.
        self._refrescar_meta()

    def grabar_cristal(self) -> None:
        """Exporta la lámina PNG de la lectura actual."""
        if self.lectura_actual is None or self.imagen_actual is None:
            return
        destino = Path(__file__).resolve().parent.parent / "capturas"
        destino.mkdir(parents=True, exist_ok=True)
        cristal = por_clave(self.lectura_actual.dominante)
        try:
            lamina = lienzo.componer_lamina(self.lectura_actual,
                                            self.imagen_actual, cristal)
            nombre = (f"lamina_{self.lectura_actual.ruta.stem}_"
                      f"{cristal.nombre.lower()}.png")
            lamina.save(destino / nombre)
        except OSError as exc:
            self._decir(f"No se pudo guardar la lámina: {exc}", cfg.ALARMA)
            return
        self._decir(f"Lámina grabada en capturas/{nombre}", cfg.AMBAR)

    # ------------------------------------------------------------------ #
    # CIERRE
    # ------------------------------------------------------------------ #

    def cerrar(self) -> None:
        """Cancela el bucle antes de destruir la ventana.

        Sin esto, un after() pendiente se dispara sobre widgets ya destruidos y
        Tkinter escupe un TclError al cerrar. Es el fallo clásico de cierre en
        aplicaciones animadas.
        """
        for identificador in (self._id_bucle, self._id_redibujo):
            if identificador is not None:
                try:
                    self.raiz.after_cancel(identificador)
                except Exception:
                    pass
        self._id_bucle = None
        self._id_redibujo = None

        # Soltar la imagen ANTES de destruir el intérprete de Tk.
        # ImageTk.PhotoImage libera su recurso en __del__, y ese __del__ llama a
        # Tk. Si el recolector de basura llega cuando Tk ya no existe, la llamada
        # se queda esperando para siempre y el PROCESO no muere aunque la ventana
        # haya desaparecido: un zombi por cada vez que se abre la app.
        try:
            self.lienzo.delete("all")
        except Exception:
            pass
        self._foto_espejo = None
        self._item_espejo = None

        self.raiz.destroy()


def lienzo_chaflan(x0, y0, x1, y1, corte: int = cfg.CHAFLAN) -> list[float]:
    """Rectángulo achaflanado en coordenadas planas para el Canvas."""
    return [x0 + corte, y0, x1 - corte, y0, x1, y0 + corte, x1, y1 - corte,
            x1 - corte, y1, x0 + corte, y1, x0, y1 - corte, x0, y0 + corte]
