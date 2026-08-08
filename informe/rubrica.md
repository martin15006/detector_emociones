# Rúbrica comparativa — Actividad 4

Cada app se puntúa **de 1 a 5** en cinco criterios. Máximo 25 puntos por app.

> **Regla para no engañarse:** define tu criterio *antes* de ver las apps, y
> puntúa el diseño mirando las capturas **sin la etiqueta de qué IA las hizo**.
> Un informe donde tu IA favorita saca 25/25 y otra saca 11 sin evidencia se lee
> como sesgo, no como evaluación — y un instructor con criterio lo nota.

---

## Tabla de puntajes

| Criterio | Claude | ChatGPT | Gemini | DeepSeek |
|---|:--:|:--:|:--:|:--:|
| 1. Código limpio y documentado | | | | |
| 2. Diseño visual de la interfaz | | | | |
| 3. Facilidad de instalación | | | | |
| 4. Manejo de errores | | | | |
| 5. Creatividad de la solución | | | | |
| **TOTAL / 25** | | | | |

---

## Anclajes de cada criterio

### 1. Código limpio y documentado
- **1** — Sin comentarios, todo en un archivo, nombres de variables sin sentido.
- **2–3** — Algunos comentarios y estructura básica separada / comentarios
  útiles, funciones con nombres descriptivos, módulos separados.
- **4–5** — Código profesional, documentación completa, arquitectura clara y
  replicable.

*Evidencia a registrar:* número de archivos, si hay separación entre lógica y
UI, si el núcleo se puede probar sin abrir la ventana, si hay pruebas.

### 2. Diseño visual de la interfaz
- **1** — Ventana gris de Tkinter, sin estilo ni colores.
- **2–3** — Algunos colores, layout funcional / interfaz agradable con identidad
  visual propia y coherente.
- **4–5** — Diseño memorable, creativo, con elementos visuales que destacan la
  emoción detectada.

*Evidencia a registrar:* captura de pantalla de cada app con **la misma foto**.

### 3. Facilidad de instalación
- **1** — Sin README o instrucciones incorrectas que impiden instalar.
- **2–3** — README básico, pasos incompletos o ambiguos / README claro con todos
  los pasos para un PC nuevo.
- **4–5** — Instalación sin fricción, errores comunes documentados, `.gitignore`
  correcto.

*Evidencia a registrar:* ¿el `requirements.txt` funcionó al primer intento?
¿incluía `tf-keras`? ¿fijaba `opencv-python<5`? ¿cuántos minutos tardó?

### 4. Manejo de errores
- **1** — La app se cierra con traceback cuando no detecta un rostro.
- **2–3** — Captura el error pero no informa al usuario / muestra mensaje
  amigable cuando no hay rostro o la imagen falla.
- **4–5** — Mensajes claros, acciones sugeridas al usuario, la app no se congela
  en ningún caso.

*Evidencia a registrar:* qué pasó exactamente con `C1_sin_rostro.jpg`, con un
archivo `.txt` renombrado a `.jpg`, y si la ventana se congela mientras analiza.

### 5. Creatividad de la solución
- **1** — Solución genérica, mínimo esfuerzo visible.
- **2–3** — Una o dos variaciones sobre lo básico / elemento original destacable.
- **4–5** — Innovación clara que supera el enunciado: algo que sorprende y es útil.

*Evidencia a registrar:* qué hace esta app que el prompt no pedía.

---

## Datos objetivos por app (rellenar durante las pruebas)

| Dato | Claude | ChatGPT | Gemini | DeepSeek |
|---|---|---|---|---|
| Modelo y fecha de generación | | | | |
| ¿Entregó todo en una sola respuesta? | | | | |
| Número de correcciones que necesitó | | | | |
| ¿`requirements.txt` funcionó a la primera? | | | | |
| ¿Incluía `tf-keras`? | | | | |
| ¿Fijaba `opencv-python<5`? | | | | |
| Líneas de código (aprox.) | | | | |
| Número de archivos `.py` | | | | |
| Tiempo del primer análisis (ms) | | | | |
| Aciertos sobre las 5 fotos | /5 | /5 | /5 | /5 |
| Aciertos que coinciden con el baseline | /5 | /5 | /5 | /5 |

> La última fila es la importante. Si una app difiere del baseline en la misma
> foto, **el fallo es de su código**, no del modelo. Si coincide con el baseline
> y ambos difieren de la emoción esperada, **el límite es de DeepFace** y no
> corresponde castigar a ninguna IA por ello.
