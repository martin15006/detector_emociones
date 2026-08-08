"""
Pruebas del núcleo, sin abrir ninguna ventana.

Se ejecutan con la biblioteca estándar para no añadir dependencias solo para
probar:

    python -m unittest discover -s pruebas -t . -v

Qué se cubre aquí: la traducción de emociones, la lectura de archivos, la
composición de imágenes y la bitácora. El análisis real con DeepFace se prueba
aparte con `herramientas/baseline.py`, porque necesita los modelos descargados.
"""

from __future__ import annotations

import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from PIL import Image

from anima import analisis, dominios, lienzo, registro
from anima.analisis import Lectura, Rostro


class PruebaDominios(unittest.TestCase):

    def test_son_siete_y_sin_repetir(self):
        self.assertEqual(len(dominios.CRISTALES), 7)
        self.assertEqual(len({c.clave for c in dominios.CRISTALES}), 7)
        self.assertEqual(len({c.runa for c in dominios.CRISTALES}), 7)
        self.assertEqual(len({c.color for c in dominios.CRISTALES}), 7)

    def test_cubre_las_etiquetas_de_deepface(self):
        de_deepface = {"angry", "disgust", "fear", "happy",
                       "sad", "surprise", "neutral"}
        self.assertEqual({c.clave for c in dominios.CRISTALES}, de_deepface)

    def test_traduce_al_espanol(self):
        self.assertEqual(dominios.nombre_es("happy"), "Feliz")
        self.assertEqual(dominios.nombre_es("SAD"), "Triste")

    def test_etiqueta_desconocida_no_revienta(self):
        """Si una versión futura añade una emoción, la app debe seguir viva."""
        c = dominios.por_clave("contempt")
        self.assertEqual(c.nombre, "Contempt")
        self.assertTrue(c.runa)


class PruebaLectura(unittest.TestCase):

    def _lectura(self) -> Lectura:
        return Lectura(
            ruta=Path("retrato.jpg"),
            emociones={"happy": 71.5, "sad": 4.0, "angry": 1.5, "fear": 2.0,
                       "surprise": 15.0, "disgust": 0.0, "neutral": 6.0},
            dominante="happy",
            rostro=Rostro(10, 20, 100, 120),
            rostros_totales=1,
            milisegundos=850,
            tamano_imagen=(640, 480),
        )

    def test_confianza_es_el_porcentaje_dominante(self):
        self.assertAlmostEqual(self._lectura().confianza, 71.5)

    def test_ordenadas_va_de_mayor_a_menor(self):
        pares = self._lectura().ordenadas()
        valores = [v for _, v in pares]
        self.assertEqual(valores, sorted(valores, reverse=True))
        self.assertEqual(pares[0][0].nombre, "Feliz")

    def test_orden_canonico_es_estable(self):
        """El CSV necesita columnas fijas; el orden no puede depender del valor."""
        claves = [c.clave for c, _ in self._lectura().en_orden_canonico()]
        self.assertEqual(claves, [c.clave for c in dominios.CRISTALES])

    def test_area_del_rostro(self):
        self.assertEqual(Rostro(0, 0, 30, 40).area, 1200)


class PruebaImagenes(unittest.TestCase):

    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.carpeta = Path(self.temporal.name)

    def tearDown(self):
        self.temporal.cleanup()

    def test_archivo_inexistente(self):
        with self.assertRaises(analisis.ImagenInvalida):
            analisis.abrir_imagen(self.carpeta / "no_existe.jpg")

    def test_archivo_que_no_es_imagen(self):
        falso = self.carpeta / "documento.jpg"
        falso.write_text("esto no es una imagen", encoding="utf-8")
        with self.assertRaises(analisis.ImagenInvalida):
            analisis.abrir_imagen(falso)

    def test_ruta_con_tildes_y_enes(self):
        """El motivo real de abrir con Pillow: cv2.imread falla con estas rutas."""
        carpeta = self.carpeta / "años de reflexión"
        carpeta.mkdir()
        ruta = carpeta / "retrato_niña.png"
        Image.new("RGB", (40, 30), (120, 40, 200)).save(ruta)
        img = analisis.abrir_imagen(ruta)
        self.assertEqual(img.size, (40, 30))
        self.assertEqual(img.mode, "RGB")

    def test_conversion_a_bgr_invierte_los_canales(self):
        img = Image.new("RGB", (2, 2), (10, 20, 30))       # R=10, G=20, B=30
        bgr = analisis._a_bgr(img)
        self.assertEqual(tuple(bgr[0][0]), (30, 20, 10))   # B, G, R
        self.assertEqual(bgr.dtype, np.uint8)

    def test_ajustar_conserva_proporcion(self):
        vista, escala = lienzo.ajustar(Image.new("RGB", (800, 400)), 400, 400)
        self.assertEqual(vista.size, (400, 200))
        self.assertAlmostEqual(escala, 0.5)

    def test_ajustar_no_agranda_imagenes_pequenas(self):
        vista, escala = lienzo.ajustar(Image.new("RGB", (100, 80)), 600, 600)
        self.assertEqual(vista.size, (100, 80))
        self.assertEqual(escala, 1.0)


class PruebaComposicion(unittest.TestCase):

    def test_espejo_vacio_tiene_el_tamano_pedido(self):
        plancha = lienzo.componer_espejo(None, 420, 380)
        self.assertEqual(plancha.size, (420, 380))
        self.assertEqual(plancha.mode, "RGB")

    def test_espejo_con_retrato_y_reticula(self):
        img = Image.new("RGB", (300, 240), (90, 90, 110))
        plancha = lienzo.componer_espejo(
            img, 420, 380, rostro=Rostro(40, 30, 120, 140),
            cristal=dominios.CRISTALES[0], porcentaje=88.0)
        self.assertEqual(plancha.size, (420, 380))

    def test_reticula_no_se_sale_cuando_el_rostro_toca_el_borde(self):
        """La cartela debe reubicarse sola si no cabe encima del recuadro."""
        img = Image.new("RGB", (300, 240), (40, 60, 90))
        plancha = lienzo.componer_espejo(
            img, 360, 320, rostro=Rostro(0, 0, 290, 60),
            cristal=dominios.CRISTALES[2], porcentaje=51.0)
        self.assertEqual(plancha.size, (360, 320))

    def test_lamina_se_compone(self):
        img = Image.new("RGB", (320, 320), (60, 40, 80))
        lectura = Lectura(
            ruta=Path("foto1.jpg"),
            emociones={c.clave: 100 / 7 for c in dominios.CRISTALES},
            dominante="neutral", rostro=Rostro(20, 20, 160, 180),
            rostros_totales=1, milisegundos=730, tamano_imagen=(320, 320))
        lamina = lienzo.componer_lamina(lectura, img,
                                        dominios.por_clave("neutral"))
        self.assertEqual(lamina.size, (1120, 680))

    def test_chaflan_tiene_ocho_vertices(self):
        self.assertEqual(len(lienzo.chaflan((0, 0, 100, 60))), 8)


class PruebaRegistro(unittest.TestCase):

    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.destino = Path(self.temporal.name)
        self._original = registro.carpeta_registro
        registro.carpeta_registro = lambda: self.destino

    def tearDown(self):
        registro.carpeta_registro = self._original
        self.temporal.cleanup()

    def _leer(self):
        with (self.destino / "registro_pruebas.csv").open(
                encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f, delimiter=";"))

    def test_escribe_cabecera_una_sola_vez(self):
        lectura = Lectura(
            ruta=Path("foto1.jpg"),
            emociones={c.clave: 100 / 7 for c in dominios.CRISTALES},
            dominante="happy", rostro=Rostro(1, 1, 10, 10),
            rostros_totales=1, milisegundos=500, tamano_imagen=(100, 100))
        registro.registrar(lectura)
        registro.registrar(lectura)
        filas = self._leer()
        self.assertEqual(len(filas), 3)            # cabecera + 2 lecturas
        self.assertEqual(filas[0][0], "fecha_hora")
        self.assertEqual(filas[1][3], "OK")
        self.assertEqual(filas[1][4], "Feliz")

    def test_los_fallos_tambien_quedan_anotados(self):
        registro.registrar_fallo("paisaje.jpg", "SIN_ROSTRO", "no face detected")
        filas = self._leer()
        self.assertEqual(filas[1][2], "paisaje.jpg")
        self.assertEqual(filas[1][3], "SIN_ROSTRO")

    def test_las_columnas_siguen_el_orden_canonico(self):
        cabecera = self._cabecera_tras_escribir()
        esperado = [f"pct_{c.nombre.lower()}" for c in dominios.CRISTALES]
        self.assertEqual(cabecera[7:14], esperado)

    def _cabecera_tras_escribir(self):
        registro.registrar_fallo("x.jpg", "SIN_ROSTRO")
        return self._leer()[0]


if __name__ == "__main__":
    unittest.main(verbosity=2)
