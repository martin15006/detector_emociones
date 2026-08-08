# ÁNIMA — lector de semblantes

Aplicación de escritorio que detecta **emociones faciales** en imágenes estáticas
usando **DeepFace**, con interfaz gráfica en **Tkinter**.

> Actividad 4 (cierre) · *Aplicación de Apps de Inteligencia Artificial*
> SENA — Regional Tolima, Centro de Industria y Construcción · 2026
> App generada con **Claude** para el estudio comparativo de cuatro IAs.

---

## Qué hace

- Carga un retrato desde el sistema de archivos.
- Detecta el rostro y dibuja un **recuadro delimitador** sobre la imagen.
- Muestra la **emoción dominante en español** y el **porcentaje de las siete**.
- Explica errores con lenguaje claro y una acción concreta a tomar.
- **Anota cada prueba en un CSV** para documentar el informe sin transcribir a mano.
- **Exporta una lámina PNG** con el resultado, lista para pegar en el informe.

Las siete emociones son las que reconoce DeepFace: *feliz, triste, enojado,
miedo, sorpresa, disgusto* y *neutral*.

---

## Instalación paso a paso

Probado en **Windows 11 + Python 3.12.10**. Funciona igual en Linux y macOS.

### 1. Comprobar Python

```bash
python --version
```

Debe decir **3.10 o superior**. Si el comando no existe, instala Python desde
[python.org](https://www.python.org/downloads/) marcando la casilla
*"Add Python to PATH"* y *"tcl/tk and IDLE"* (esa segunda casilla instala Tkinter).

### 2. Crear el entorno virtual

Desde la carpeta de la app:

```bash
python -m venv venv
```

### 3. Activar el entorno

Windows (PowerShell o CMD):

```bash
venv\Scripts\activate
```

Linux / macOS:

```bash
source venv/bin/activate
```

### 4. Instalar las dependencias

```bash
pip install -r requirements.txt
```

Descarga alrededor de **1,5 GB** (TensorFlow es grande). Tómate un café.

### 5. Ejecutar

```bash
python main.py
```

**La primera ejecución descarga los modelos de DeepFace (~500 MB)** en
`C:\Users\TU_USUARIO\.deepface\weights`. Necesitas internet solo esa vez; después
la app funciona sin conexión.

Al abrir, la ventana se dibuja entera y muestra *"Templando los cristales"*
durante unos **cinco segundos, sin responder**. Es a propósito y está explicado
en `main.py` y en la sección de errores conocidos: cargar TensorFlow fuera del
hilo principal deja el proceso vivo para siempre al cerrar. Después de esos
segundos, cada análisis sí corre en su propio hilo y la ventana no se congela
nunca más.

---

## Cómo se usa

| Acción | Botón | Atajo |
|---|---|---|
| Cargar un retrato | **Convocar retrato** | `Ctrl+O` |
| Analizar la imagen | **Sondear el ánima** | `Enter` |
| Exportar la lámina PNG | **Grabar cristal** | `Ctrl+S` |

Pasando el ratón por cada fila de emoción, la barra inferior explica **qué señal
del rostro** delata esa emoción.

Para que DeepFace detecte bien el rostro: **de frente, bien iluminado y ocupando
al menos un tercio del encuadre**.

---

## Errores conocidos y cómo se resuelven

Estos dos fallos son reales, están verificados en este equipo, y son la causa
más frecuente de que una app de DeepFace no arranque hoy. `requirements.txt` ya
los evita; se documentan por si instalas las dependencias a mano.

### `You have tensorflow X and this requires tf-keras package`

DeepFace usa la API de **Keras 2**. Desde TensorFlow 2.16, Keras pasó a la
versión 3 y la compatibilidad se movió a un paquete aparte:

```bash
pip install tf-keras
```

### `Confirm that opencv is installed on your environment!`

A partir de **opencv-python 5.0.0**, los clasificadores `haarcascade` en formato
`.xml` **ya no se distribuyen dentro del paquete**. El detector `opencv` de
DeepFace los busca en `cv2/data/` y no los encuentra, así que no detecta ningún
rostro. La solución es quedarse en la serie 4:

```bash
pip install "opencv-python>=4.10,<5"
```

### La ventana se cierra pero el proceso sigue vivo (proceso zombi)

Este es el fallo menos evidente de los tres, y el que ninguna prueba detecta si
no se lanza el programa de verdad y se cierra con la X.

**Síntoma:** cierras la ventana, desaparece de la pantalla, y en el Administrador
de tareas sigue habiendo un `python.exe` ocupando cientos de MB. Se acumula uno
por cada vez que abriste la app.

**Causa:** cargar TensorFlow en un hilo secundario. Es lo que uno hace por
instinto para que la ventana abra rápido y no se congele. Pero cuando TensorFlow
se inicializa fuera del hilo principal, el proceso ya no consigue terminar nunca
después de que `mainloop()` retorna. El bloqueo está por debajo de Python, en el
descargue de las DLL, así que **ni `os._exit()` ni `TerminateProcess()` lo matan**.

**Comprobado** el 2026-08-07 con reproducciones mínimas de ~25 líneas (solo
`tkinter` + `deepface`, sin nada de esta app):

| Dónde se inicializa TensorFlow | ¿El proceso muere al cerrar? |
|---|---|
| Hilo principal | Sí |
| Hilo secundario | **No, nunca** |
| Principal, y luego *usado* desde hilos | Sí |

**Solución adoptada:** cargar el modelo en el hilo principal al arrancar
(bloquea unos segundos, con la ventana ya dibujada y un mensaje que lo explica) y
usarlo después desde hilos para cada análisis. Es la razón de que el arranque se
sienta pesado y el uso no.

### La ventana abre pero los botones no responden

Es normal durante los primeros segundos: **Sondear** permanece apagado hasta que
TensorFlow termina de cargar. La barra inferior indica el estado.

### `ModuleNotFoundError: No module named 'tkinter'`

Tkinter no se instala con pip; viene con el instalador oficial de Python.
Reinstala Python marcando *"tcl/tk and IDLE"*.

---

## Arquitectura

```
app_claude/
├── main.py                        punto de entrada
├── requirements.txt               dependencias con rangos seguros
├── requirements-verificado.txt    versiones exactas ya probadas
├── anima/
│   ├── config.py        identidad visual: paleta, tipografías, medidas, textos
│   ├── dominios.py      las 7 emociones: traducción, runa, color, señal facial
│   ├── analisis.py      DeepFace puro — SIN Tkinter, por eso es probable
│   ├── lienzo.py        composición de imágenes con Pillow
│   ├── registro.py      bitácora CSV automática
│   ├── componentes.py   piezas de interfaz dibujadas sobre Canvas
│   └── ventana.py       ensamblaje y orquestación
├── pruebas/
│   └── test_nucleo.py   22 pruebas, biblioteca estándar
└── capturas/            láminas PNG exportadas
```

**Regla de dependencias:** cada módulo solo importa los que están por encima
suyo en esa lista. `analisis.py` no sabe que existe una ventana — por eso se
puede probar sin abrir ninguna, y por eso el mismo núcleo serviría para una
versión web o de línea de comandos.

### Tres decisiones técnicas que no son obvias

**1. La imagen se abre con Pillow y se entrega a DeepFace como arreglo numpy,
no como ruta de texto.** DeepFace usa `cv2.imread` por dentro, y `cv2.imread`
devuelve `None` *en silencio* cuando la ruta contiene tildes o eñes — algo
habitual en un Escritorio en español. Pasar el arreglo elimina el problema.

**2. El análisis corre en un hilo aparte y el resultado vuelve por una `Queue`;
pero la CARGA del modelo, no.** Tkinter no es seguro entre hilos: tocar un widget
desde un hilo secundario produce cuelgues aleatorios. El hilo calcula y deposita;
el bucle `after()` del hilo principal recoge y dibuja. La excepción es la carga
inicial de TensorFlow, que corre en el hilo principal aunque bloquee la ventana:
hacerlo en un hilo deja el proceso vivo para siempre al cerrar (ver la sección de
errores conocidos).

**3. El bucle de animación se cancela antes de destruir la ventana.** Sin eso,
un `after()` pendiente se dispara sobre widgets ya destruidos y Tkinter lanza un
`TclError` al cerrar.

---

## Pruebas

```bash
python -m unittest discover -s pruebas -t . -v
```

22 pruebas que cubren la traducción de emociones, la lectura de archivos (rutas
con tildes incluidas), la conversión de canales RGB→BGR, la composición de
imágenes y la bitácora CSV. No requieren los modelos de DeepFace descargados.

---

## Bitácora automática

Cada análisis —y cada fallo— se anota en `registro_pruebas.csv` con la emoción
dominante, los siete porcentajes, el número de rostros, el tiempo en
milisegundos y el detector usado. Se guarda con BOM y separador `;` para que
Excel en español lo abra en columnas.

Los fallos también se registran: el criterio 4 de la rúbrica evalúa cómo
responde la app cuando **no** hay rostro, así que esos intentos son datos, no
ruido.

---

## Límites de esta tecnología

Conviene decirlo con claridad, porque la app da un número con un decimal y eso
proyecta una precisión que el modelo no tiene:

- El modelo devuelve la **expresión facial aparente**, no el estado emocional
  real de la persona. Alguien puede sonreír sin estar contento.
- Las siete emociones "universales" de Ekman son un marco **discutido** en la
  literatura científica actual.
- El modelo fue entrenado con rostros mayoritariamente frontales, bien
  iluminados y con expresiones actuadas. Fuera de esas condiciones, acierta
  bastante menos.

Un análisis más extenso está en `informe/limites_y_etica.md` del proyecto
comparativo.

---

## Créditos

- [DeepFace](https://github.com/serengil/deepface) — Sefik Ilkin Serengil (MIT)
- Fotos de prueba: [Unsplash](https://unsplash.com/s/photos/face-emotion)
- Runas del Futhark Antiguo, elegidas por su significado histórico documentado.
