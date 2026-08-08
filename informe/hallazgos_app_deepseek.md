# Hallazgos — app generada con DeepSeek

Auditoría del 2026-08-08 sobre `app_deepseek/` (`analizador_almas.py`, 24 KB,
un solo archivo). **No se modificó nada**: solo se leyó el código y se ejecutaron
comprobaciones de sólo lectura sobre su propio entorno virtual.

Entorno realmente instalado en `app_deepseek/venv`:
`deepface 0.0.80` · `tensorflow 2.16.2` · `keras 3.15.1` · `opencv-python 4.10.0.84`
· `numpy 1.26.4` · `pillow 10.4.0` · **sin `tf-keras`**

---

## 🔴 El error que bloquea la app

Reproducido tal cual con el intérprete de esa carpeta:

```
File "...\deepface\basemodels\FbDeepFace.py", line 27, in <module>
    from tensorflow.keras.layers import (
ImportError: cannot import name 'LocallyConnected2D' from 'tensorflow.keras.layers'
```

**Causa raíz.** `deepface 0.0.80` importa la capa `LocallyConnected2D` en el
momento de cargarse. TensorFlow 2.16 en adelante trae **Keras 3**, y Keras 3
**eliminó esa capa**. Comprobado:

```
keras 3.15.1  ->  hasattr(keras.layers, 'LocallyConnected2D') = False
tf_keras 2.21 ->  hasattr(tf_keras.layers, 'LocallyConnected2D') = True
```

La pieza que falta es el paquete de compatibilidad **`tf-keras`**, que no está en
el `requirements.txt` ni instalado en el entorno.

---

## 🔴 Por qué las respuestas de DeepSeek nunca funcionaron

Esto es lo más importante del informe, y explica las vueltas que diste.

### 1. El parche que escribió es un no-op

Las líneas 42–94 definen una clase `LocallyConnected2D` de reemplazo y la
asignan con `keras.layers.LocallyConnected2D = LocallyConnected2D`. Suena
razonable. No sirve para nada:

```
tensorflow.keras.layers ES el mismo objeto que keras.layers  ->  False
tras aplicar el parche, tensorflow.keras.layers tiene la capa ->  False
from deepface import DeepFace                                 ->  SIGUE FALLANDO
```

`from tensorflow import keras` y `import tensorflow.keras.layers` devuelven
**objetos de módulo distintos**. El parche modifica uno y DeepFace importa del
otro. Por eso, por más veces que le pidieras arreglarlo, el error salía idéntico:
el código del parche se ejecuta, imprime *"✅ Parche aplicado"* y no cambia nada.

### 2. La solución que la propia app te sugiere es imposible

El método `mostrar_diagnostico()` (líneas 199–209) te dice:

```
2. Si persiste, prueba:
   pip install tensorflow==2.15.0
```

Comprobado con pip en este equipo:

```
ERROR: Could not find a version that satisfies the requirement tensorflow==2.15.0
(from versions: 2.16.0rc0, 2.16.1, 2.16.2, 2.17.0, ...)
```

**TensorFlow 2.15 no existe para Python 3.12.** La primera serie con ruedas para
3.12 es la 2.16. Seguir esa instrucción no podía llevar a ningún lado.

### 3. Aunque el parche hubiera llegado al módulo correcto, era falso

La clase de reemplazo envuelve un `Conv2D`. No es lo mismo: la capa real tiene
pesos **distintos en cada posición** de la imagen; `Conv2D` **comparte** los
mismos pesos en todas. Además crea la capa dentro de `call()`, así que los pesos
se recrean en cada llamada y nunca quedan registrados, y no implementa `build()`
ni `get_config()`. Resultado esperable: fallo al cargar los pesos del modelo, o
peor, números sin sentido presentados como un resultado válido.

---

## 🟠 Fallos que seguirían ahí aunque se arreglara el import

### 4. El recuadro delimitador NUNCA se dibuja

Línea 591:

```python
face_objs = FaceDetector.detect_faces('opencv', img_rgb, align=False)
```

La firma real en deepface 0.0.80 pide **cuatro** argumentos:

```
detect_faces(face_detector, detector_backend, img, align=True)
```

Ejecutado tal cual:

```
TypeError: detect_faces() missing 1 required positional argument: 'img'
```

Y está dentro de un `except: pass` **desnudo** (líneas 607–608), así que el
error se traga en silencio: no hay caja, no hay mensaje, no hay pista.

El enunciado pide explícitamente *"mostrar la imagen procesada con un rectángulo
delimitador dibujado alrededor del rostro detectado"*. **Ese requisito no se
cumple**, y ni el usuario ni la IA podían enterarse.

### 5. `enforce_detection=False`: la app inventa emociones

Línea 486. Con ese parámetro, DeepFace **nunca avisa que no hay rostro**.
Comprobado con una imagen de paisaje, sin ninguna persona:

```
rostros devueltos: 1
emoción dominante: sad 97.0 %
region: {'x': 0, 'y': 0, 'w': 899, 'h': 599}   <- la imagen entera
```

O sea: le pasas una foto de unas montañas y te responde **"Tristeza 😢 97 %"**
con total seguridad. Es el fallo más grave de correctitud: no se cae, miente.
El criterio 4 de la rúbrica evalúa justo esto.

### 6. Otros fallos de la ruta de análisis

| Línea | Problema | Consecuencia |
|---|---|---|
| 583 | `cv2.imread()` con la ruta de texto | Devuelve `None` **en silencio** si la ruta tiene tildes o eñes. Sin caja y sin error |
| 420 | `Image.open()` sin `.load()` ni `convert("RGB")` | PNG con transparencia o archivos truncados fallan más tarde y en otro sitio |
| — | No aplica orientación EXIF | Las fotos de celular llegan acostadas y no se detecta el rostro |
| 595 | Dibuja el color `(201,168,67)` sobre una imagen ya convertida a RGB | Ese valor está en orden BGR: el "dorado" saldría azulado |
| 402 | `on_canvas_resize` redibuja `self.imagen_original` | Si la caja llegara a dibujarse, **desaparecería** al redimensionar la ventana |

### 7. El diagnóstico está roto y además no se ve

Línea 194:

```python
📦 TensorFlow: {tf.__version__ if 'tf' in dir() else 'No disponible'}
```

`dir()` sin argumentos dentro de un método devuelve los nombres **locales**, no
los globales. `'tf' in dir()` es **siempre False**, así que el diagnóstico
siempre dice *"TensorFlow: No disponible"* aunque TensorFlow haya cargado bien.

Y `mostrar_diagnostico()` termina en un `print()`: si abres la app con doble clic
o sin consola visible, **no ves nada de eso**.

### 8. Los mensajes de error se cortan justo donde importa

Líneas 181 y 615: `DEEPFACE_ERROR[:100]` y `mensaje[:150]`, con `"..."` al final.
En los errores de import de Python la causa concreta está **al final** de la
línea (`from '...\keras\_tf_keras\keras\layers\__init__.py'`). Truncar por delante
te deja justo sin el dato que resuelve el problema.

---

## 🟡 Fallos de entrega (rúbrica de la actividad)

| # | Hallazgo | Criterio afectado |
|---|---|---|
| 9 | **El `readme.md` está cortado a la mitad**: termina dentro de un bloque de código, en el "Paso 1: Crear entorno virtual". No hay pasos de instalación completos ni instrucciones de ejecución | 3 — facilidad de instalación |
| 10 | **No hay `.gitignore`**, que el enunciado pide explícitamente | 3 |
| 11 | **Todo en un solo archivo de 24 KB**: tema, interfaz, análisis e hilos mezclados. No se puede analizar una imagen sin abrir la ventana | 1 — código limpio |
| 12 | El `requirements.txt` pide `tensorflow==2.17.0` pero lo instalado es **2.16.2**: el archivo no describe el entorno real | 3 |
| 13 | El `requirements.txt` fija `setuptools` y `wheel`, que no son dependencias del proyecto y sí una fuente de conflictos | 3 |
| 14 | **El archivo se entregó con `"""NO FUNCIONA"""` como primera línea** | — |
| 15 | Sin pruebas, sin registro de resultados, sin exportación | 5 — creatividad |

---

## 🟢 Detalles menores

- **Las runas no se ven.** Línea 232 usa la fuente `Segoe UI Symbol` para
  `ᚨ ᚦ ᚱ ᛉ`. Esa fuente **no contiene el Futhark Antiguo** (comprobado leyendo el
  cmap del `.ttf`): en Windows solo lo tiene `Segoe UI Historic`. Salen cuadritos.
- `filetypes` acepta `*.gif` pero no `*.webp`.
- El color `verde_exito` se define y no se usa nunca.
- El botón Salir usa `root.quit()` en vez de `root.destroy()`. Funciona de
  casualidad porque el script termina justo después.

---

## ✅ Lo que sí hizo bien

Para puntuar con justicia, no todo está mal:

- **El patrón de hilos es correcto.** Lanza el análisis en un hilo y vuelve al
  hilo de la interfaz con `self.root.after(0, ...)`, que es exactamente como se
  debe hacer en Tkinter.
- **Carga DeepFace en el hilo principal** (al importar el módulo). Sin buscarlo,
  eso la libra del fallo del proceso zombi que sí tenía mi primera versión.
- **No revienta si el import falla:** captura el error, deja la interfaz abierta y
  desactiva el botón de analizar en vez de mostrar un traceback.
- Traduce las siete emociones al español y **ordena las barras** de mayor a menor.
- Barra de progreso durante el análisis, botón de limpiar y barra de estado.
- Tiene una identidad visual propia y coherente (pergamino medieval).

---

## Resumen para el informe

> La app de DeepSeek **no llega a ejecutarse**: falla al importar DeepFace porque
> fija `deepface 0.0.80` contra TensorFlow ≥ 2.16 sin incluir `tf-keras`, y Keras 3
> eliminó la capa `LocallyConnected2D` que esa versión necesita.
>
> Lo destacable no es el fallo —lo tuvieron varias— sino que **las dos soluciones
> que la propia app propone son inviables**: el parche que escribe modifica un
> objeto de módulo distinto al que DeepFace importa (comprobado: no cambia nada), y
> la instrucción `pip install tensorflow==2.15.0` que muestra en su diagnóstico es
> imposible, porque esa versión no existe para Python 3.12.
>
> Por debajo del error de arranque hay dos fallos más graves que solo se ven al
> leer el código: el recuadro delimitador **nunca se dibuja** (llamada con un
> argumento de menos, silenciada por un `except: pass`), y `enforce_detection=False`
> hace que la app **reporte una emoción con 97 % de confianza sobre una foto sin
> ningún rostro**.
