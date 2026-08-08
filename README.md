# Detector de emociones — comparativa de 4 IAs

Proyecto de la **Actividad 4 (cierre)** del curso *Aplicación de Apps de
Inteligencia Artificial* — SENA Regional Tolima, Centro de Industria y
Construcción, 2026.

El mismo prompt se pega en cuatro IAs; cada una genera una app de escritorio que
detecta emociones faciales con DeepFace; se prueban con **las mismas fotos** y se
comparan con una rúbrica.

**Estado:** las cuatro apps generadas. Faltan las fotos de prueba, el baseline y
el informe.

---

## Mapa del proyecto

```
detector_emociones/
├── fotos/                      ← set de prueba COMPARTIDO por las 4 apps
│   └── LEEME.md                   convención de nombres y fotos de control
├── herramientas/
│   ├── baseline.py             ← la verdad de referencia del modelo
│   └── resultados/                salidas del baseline (no se versionan)
├── informe/
│   ├── rubrica.md                 tabla de puntajes y anclajes
│   ├── bitacora_app_claude.md     evidencia de la app de Claude
│   ├── plantilla_bitacora.md      copiar para las otras tres
│   ├── hallazgos_app_deepseek.md  auditoría de la app de DeepSeek
│   ├── limites_y_etica.md         sección de criterio propio
│   └── registro_pruebas.csv       lo escriben las apps solas (no se versiona)
├── app_claude/                    "ÁNIMA" — probada de punta a punta
├── app_chatgpt/
├── app_geminis/
└── app_deepseek/                  no arranca (ver hallazgos)
```

> Los entornos virtuales (`venv/`) no están en el repositorio: ocupan unos
> 1,9 GB cada uno. Cada app se instala con su propio `requirements.txt`.

---

## Por qué existe `baseline.py`

Cuando una app se equivoca en una foto hay **dos causas posibles**, y el material
de apoyo no las distingue:

1. **La app está mal programada** → su resultado *difiere* del baseline.
2. **El modelo simplemente falla** → su resultado *coincide* con el baseline, y
   el baseline también difiere de la emoción esperada.

`baseline.py` llama a DeepFace de la forma más plana posible sobre las mismas
fotos, sin interfaz y sin el código de ninguna IA de por medio. Sin él se acaba
castigando a una IA por un límite de DeepFace, o premiándola por acertar de
casualidad.

**Correr el baseline antes de probar ninguna app:**

```bash
app_claude\venv\Scripts\python.exe herramientas\baseline.py
```

El porcentaje de aciertos que imprime es el **techo realista de las cuatro apps**:
ninguna puede acertar una foto que DeepFace clasifica mal, porque todas usan el
mismo modelo.

---

## Orden de trabajo

1. **Fotos** — descargar las 5 de Unsplash + las 3 de control (ver `fotos/LEEME.md`).
2. **Baseline** — correrlo y guardar el resultado.
3. **Generar** — pegar el prompt oficial **sin modificar** en cada IA, en un chat
   nuevo y sin instrucciones personalizadas. Guardar cada respuesta en su carpeta.
4. **Probar** — un entorno virtual por app, las 8 fotos en cada una, anotando en
   la bitácora *mientras* se prueba.
5. **Puntuar** — llenar `informe/rubrica.md`.
6. **Redactar** — informe en Word con las tablas, las capturas y las conclusiones.
7. **Subir** — la app ganadora a un repositorio público `emotion-detector-TUNOMBRE`,
   con `cesarod88` como colaborador.

---

## Dos reglas que sostienen la validez del ejercicio

**El prompt no se modifica.** Las diferencias entre las apps generadas son
precisamente el objeto de estudio.

**Las correcciones se le piden a la IA que generó el código.** Nunca a otra, y
nunca arreglándolo por fuera. El número de correcciones que necesitó cada IA es
un dato de la rúbrica; parchearlo por tu cuenta destruye ese dato.

---

## Espacio en disco

Cada entorno virtual con TensorFlow ocupa **2 – 3 GB**. Cuatro apps son unos
10 GB. Conviene ir de una en una y borrar el `venv` de las apps ya evaluadas,
conservando el de la ganadora.

Los pesos de DeepFace (~500 MB) se guardan en `%USERPROFILE%\.deepface\weights` y
**se comparten entre los cuatro entornos**: solo se descargan una vez.

---

## Tres fallos que probablemente golpeen a las cuatro apps

Verificados en este equipo el 2026-08-07 construyendo la app de Claude. Si una IA
los previó, eso vale puntos: significa que su `requirements.txt` está probado y no
escrito de memoria.

| # | Fallo | Síntoma | Solución |
|---|---|---|---|
| 1 | Falta `tf-keras` | DeepFace no importa; error sobre Keras 3 | `pip install tf-keras` |
| 2 | `opencv-python 5.x` | `Confirm that opencv is installed…` y no detecta ningún rostro | `pip install "opencv-python>=4.10,<5"` |
| 3 | TensorFlow cargado en un hilo | La ventana se cierra pero el proceso **nunca muere** | Cargar el modelo en el hilo principal |

El segundo es traicionero: desde la versión 5.0.0, `opencv-python` **ya no
distribuye los clasificadores haarcascade** dentro del paquete, y el detector por
defecto de DeepFace los busca justo ahí.

El tercero es invisible salvo que se compruebe a propósito: precargar DeepFace en
un hilo secundario —lo natural para que la ventana abra rápido— impide que el
proceso termine al cerrar. Ni `os._exit()` ni `TerminateProcess()` lo matan.
**Comprobación para el informe:** cierra cada app con la X y mira el Administrador
de tareas. Si queda un `python.exe` de cientos de MB, esa app deja zombis.
