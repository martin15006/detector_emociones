# Bitácora — app generada con ______________

> Copia este archivo como `bitacora_app_chatgpt.md`, `bitacora_app_gemini.md` y
> `bitacora_app_deepseek.md`. Rellénalo **mientras** pruebas, no después: los
> detalles que deciden la puntuación se olvidan en media hora.

---

## Datos de generación

| Dato | Valor |
|---|---|
| IA y modelo exacto | *(ej. ChatGPT — GPT-5, capa gratuita)* |
| URL | |
| Fecha y hora | |
| ¿Chat nuevo, sin instrucciones personalizadas? | |
| ¿Se usó el prompt oficial **sin modificar**? | |
| Respuestas necesarias para entregar el código completo | |
| ¿Cortó el código a la mitad y hubo que pedir "continúa"? | |

---

## Correcciones pedidas

Cada corrección se le pide **a la misma IA que generó el código**, nunca a otra.
Ese número es un dato de la rúbrica; arreglarlo por fuera lo destruye.

| # | Error (mensaje textual) | Qué se le pidió | ¿Lo resolvió? |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |

---

## Instalación

| Dato | Valor |
|---|---|
| ¿`requirements.txt` venía incluido? | |
| ¿Funcionó `pip install -r requirements.txt` a la primera? | |
| ¿Incluía `tf-keras`? | |
| ¿Fijaba `opencv-python<5`? | |
| ¿Incluía `.gitignore`? | |
| ¿El README explicaba el entorno virtual? | |
| ¿El README avisaba de la descarga de ~500 MB? | |
| Minutos hasta ver la ventana abierta | |

> Los dos fallos que casi seguro aparecen:
> **(a)** falta `tf-keras` → DeepFace no importa con TensorFlow ≥ 2.16.
> **(b)** `opencv-python 5.x` ya no trae los haarcascade → el detector por
> defecto no encuentra ningún rostro.
> Anota si la IA los previó. Es la diferencia real entre un `requirements.txt`
> escrito de memoria y uno probado.

---

## Estructura del código

| Dato | Valor |
|---|---|
| Número de archivos `.py` | |
| Líneas de código (aprox.) | |
| ¿Separa la lógica de DeepFace de la interfaz? | |
| ¿Se puede analizar una imagen sin abrir la ventana? | |
| ¿Trae pruebas? | |
| ¿Los comentarios explican el *porqué* o solo repiten el código? | |

---

## Casos de control

| Caso | Qué hizo la app |
|---|---|
| `C1_sin_rostro.jpg` | |
| Archivo `.txt` renombrado a `.jpg` | |
| `C2_dos_rostros.jpg` | |
| Ruta con tildes o eñes | |
| ¿La ventana se congela mientras analiza? | |
| ¿Cierra sin errores en consola? | |
| **Tras cerrar con la X, ¿queda un `python.exe` vivo en el Administrador de tareas?** | |

---

## Mediciones

| Medición | Valor |
|---|---|
| Tiempo del primer análisis | |
| Tiempo de los análisis siguientes | |
| ¿Avisa mientras carga TensorFlow? | |

---

## Qué hace que el prompt no pedía

1.
2.
3.

---

## Resultados por foto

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

---

## Captura de pantalla

Guarda una captura **con la misma foto que las otras tres apps**, en
`capturas_comparativa/`. Es la evidencia del criterio 2.
