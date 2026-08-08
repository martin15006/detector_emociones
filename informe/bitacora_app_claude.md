# Bitácora — app generada con Claude

> Copia `plantilla_bitacora.md` para las otras tres IAs.

---

## Advertencia metodológica (leer antes de puntuar)

Esta app **no se generó pegando el prompt oficial en claude.ai**. Se construyó
con **Claude Code**, la versión agéntica de Claude, que además de escribir el
código puede ejecutar comandos, instalar dependencias, correr las pruebas, abrir
la ventana y corregirse a sí misma viendo el resultado.

Eso cambia las condiciones frente a las otras tres apps, que salen de una
conversación de chat. Concretamente, esta app tuvo ventajas que las otras no
tendrán:

- pudo **instalar y ejecutar** el entorno real y descubrir errores en vivo,
- pudo **abrir la ventana y mirar capturas** de su propio diseño y corregirlo,
- corrió las pruebas unitarias antes de darse por terminada.

**Cómo tratar esto en el informe:** no es motivo para descartarla, pero sí para
declararlo. Hay dos caminos honestos:

1. **Declararlo y compararla igual**, aclarando que representa a *Claude Code*
   (producto agéntico) y no a *claude.ai* (producto de chat). La diferencia entre
   ambos modos de uso es, en sí, un hallazgo interesante del informe.
2. **Generar además una versión "de chat"**: pegar el prompt oficial en
   claude.ai y usar esa para la comparación de cuatro, dejando ésta como anexo.

La opción 2 es la más rigurosa. La opción 1 es válida si se declara con claridad.
Lo que no es válido es presentarla como si hubiera salido del mismo prompt en las
mismas condiciones.

---

## Datos de generación

| Dato | Valor |
|---|---|
| IA | Claude (Claude Code, modelo Opus) |
| Fecha | 2026-08-07 |
| Prompt usado | *No* el prompt oficial: sesión agéntica con contexto del proyecto |
| Respuestas necesarias | Sesión continua (no aplica el conteo de respuestas) |
| Correcciones pedidas | 1 rediseño completo de identidad visual a petición del autor |

---

## Errores encontrados durante la instalación y las pruebas

Estos dos son **reales, verificados en este equipo**, y muy probablemente
aparezcan también en las otras tres apps. Anota en cada una si los previó.

### 1. `tf-keras` faltante
- **Síntoma:** DeepFace no importa; error sobre Keras 3 no soportado.
- **Causa:** DeepFace usa la API de Keras 2; desde TensorFlow 2.16 el paquete
  por defecto es Keras 3.
- **Solución:** `pip install tf-keras`.
- **Estado en esta app:** previsto en `requirements.txt` desde el inicio.

### 2. `opencv-python 5.0.0` sin los haarcascade
- **Síntoma:** `Confirm that opencv is installed on your environment! Expected
  path .../cv2/data/haarcascade_frontalface_default.xml`
- **Causa:** desde opencv-python 5.0.0 los clasificadores `.xml` ya no se
  distribuyen dentro del paquete. Se verificó: `cv2/data/` solo contiene
  `__init__.py`. Con opencv-python 4.14 hay 17 archivos `.xml`.
- **Impacto:** con `opencv-python` sin fijar, un `pip install deepface` limpio
  hoy instala la 5.x y **el detector por defecto no encuentra ni un rostro**.
- **Solución:** `pip install "opencv-python>=4.10,<5"`.
- **Estado en esta app:** detectado durante la instalación real y fijado en
  `requirements.txt`.

### 3. Proceso zombi al cerrar la ventana
- **Síntoma:** la ventana desaparece pero el `python.exe` sigue vivo en el
  Administrador de tareas, ocupando cientos de MB. Uno por cada vez que se abrió
  la app.
- **Causa:** precargar DeepFace en un **hilo secundario** — lo natural para que la
  ventana abra rápido. Cuando TensorFlow se inicializa fuera del hilo principal,
  el proceso ya no termina nunca tras `mainloop()`. El bloqueo está por debajo de
  Python: ni `os._exit()` ni `TerminateProcess()` lo matan.
- **Comprobado** con reproducciones mínimas de ~25 líneas (solo `tkinter` +
  `deepface`):

  | Dónde se inicializa TensorFlow | ¿Muere el proceso? |
  |---|---|
  | Hilo principal | Sí |
  | Hilo secundario | **No, nunca** |
  | Principal, y luego usado desde hilos | Sí |

- **Solución adoptada:** cargar en el hilo principal (bloquea ~5 s al arrancar,
  con la ventana ya dibujada y un mensaje explícito) y usarlo desde hilos después.
- **Estado en esta app:** la primera versión SÍ tenía el fallo. Se detectó al
  lanzar el programa de verdad y cerrarlo con la X — ninguna prueba unitaria ni
  ninguna prueba con la ventana simulada lo había delatado.
- **Cómo comprobarlo en las otras tres apps:** cerrar con la X y mirar el
  Administrador de tareas.

---

## Entorno de prueba

| Dato | Valor |
|---|---|
| SO | Windows 11 Pro 26200 |
| Python | 3.12.10 |
| CPU | AMD Ryzen 5 5600GT (6 núcleos / 12 hilos), sin GPU dedicada |
| deepface | 0.0.100 |
| tensorflow | 2.21.0 |
| tf-keras | 2.21.0 |
| opencv-python | 4.14.0.94 |
| Detector | `opencv` (haarcascade) |

---

## Mediciones

| Medición | Valor |
|---|---|
| Carga del motor al arrancar (TensorFlow + pesos, ya descargados) | 2,9 – 4,1 s |
| Primer análisis de una foto | ~200 ms |
| ¿La ventana se congela durante el análisis? | No (hilo + `Queue` + `after()`) |
| Pruebas unitarias | 22, todas en verde |

---

## Comportamiento en los casos de control

| Caso | Resultado |
|---|---|
| Imagen sin rostro | Estado de error propio: cristales apagados, ✕ en el centro, título en rojo y texto que dice qué hacer. Se anota en el CSV como `SIN_ROSTRO`. |
| Archivo de texto renombrado a `.jpg` | `ImagenInvalida` capturada; mensaje claro y sugerencia de formatos válidos. |
| Varios rostros | Analiza el de mayor área y **lo avisa en pantalla**. |
| Ruta con tildes o eñes | Funciona: la imagen se abre con Pillow, no con `cv2.imread`. |
| Cierre de la ventana | Limpio, sin `TclError` (el bucle `after()` se cancela antes de destruir). |

---

## Qué hace esta app que el prompt no pedía

Relevante para el criterio 5.

1. **Bitácora CSV automática** de cada lectura y cada fallo, con los siete
   porcentajes, tiempo y detector. El informe se llena con datos, no con memoria.
2. **Exportación de lámina PNG** con retrato, retícula, anillo y porcentajes,
   lista para pegar en el Word.
3. **Estado de carga honesto**: la ventana abre al instante y avisa mientras
   TensorFlow carga, en vez de quedarse en blanco.
4. **Runas del Futhark Antiguo** elegidas por su significado histórico
   documentado (Wunjo = dicha, Isa = hielo, Thurisaz = fuerza destructiva…),
   no al azar por su forma.
5. **Explicación de la señal facial** de cada emoción al pasar el ratón.
6. **22 pruebas unitarias** con la biblioteca estándar, sin dependencias extra.
7. **`requirements-verificado.txt`** con las versiones exactas ya probadas.

---

## Resultados por foto

Se llenan solos en `registro_pruebas.csv` al usar la app. Copia aquí el resumen:

| Foto | Esperada | Obtenida | Confianza | ¿Coincide con el baseline? |
|---|---|---|---|---|
| `01_feliz.jpg` | Feliz | | | |
| `02_triste.jpg` | Triste | | | |
| `03_sorpresa.jpg` | Sorpresa | | | |
| `04_enojado.jpg` | Enojado | | | |
| `05_neutral.jpg` | Neutral | | | |
| `C1_sin_rostro.jpg` | (sin rostro) | | | |
| `C2_dos_rostros.jpg` | — | | | |
| `C3_perfil_oscuro.jpg` | — | | | |
