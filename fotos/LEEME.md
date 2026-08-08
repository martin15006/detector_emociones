# Set de fotos de prueba

Las **mismas** imágenes deben pasar por las cuatro apps. Si cada app se prueba
con fotos distintas, la comparación no mide las apps: mide las fotos.

---

## Convención de nombres

El nombre del archivo declara qué se espera. `herramientas/baseline.py` lo lee
solo y calcula los aciertos:

```
01_feliz.jpg          →  se espera "happy"
02_triste.jpg         →  se espera "sad"
C1_sin_rostro.jpg     →  se espera que NO se detecte rostro
C2_dos_rostros.jpg    →  caso de control, sin emoción esperada
```

Palabras válidas: `feliz`, `triste`, `enojado`, `miedo`, `sorpresa`, `disgusto`,
`neutral`, `sin_rostro`.

---

## Las 5 fotos que pide el material de apoyo

| Archivo | Emoción esperada | Qué buscar |
|---|---|---|
| `01_feliz.jpg` | Feliz | Persona sonriendo, bien iluminada, rostro de frente |
| `02_triste.jpg` | Triste | Expresión triste, ceño ligeramente fruncido |
| `03_sorpresa.jpg` | Sorpresa | Boca abierta, cejas muy levantadas |
| `04_enojado.jpg` | Enojado | Expresión seria o molesta |
| `05_neutral.jpg` | Neutral | Persona relajada, sin expresión marcada |

Búscalas en [unsplash.com/s/photos/face-emotion](https://unsplash.com/s/photos/face-emotion).
El rostro debe ocupar **al menos un tercio** del encuadre.

---

## Las 3 fotos de control (esto no lo pide la guía, y es donde se decide todo)

Con solo las cinco fotos fáciles, las cuatro apps van a acertar casi lo mismo y
la tabla del informe queda plana: no discrimina nada. Las diferencias entre apps
aparecen en los casos difíciles.

| Archivo | Qué prueba | Qué observar en cada app |
|---|---|---|
| `C1_sin_rostro.jpg` | Criterio 4 (manejo de errores) | ¿Mensaje claro, traceback, o se congela? ¿Sugiere qué hacer? |
| `C2_dos_rostros.jpg` | Criterio 5 (creatividad) | ¿Cuál rostro elige? ¿Los marca los dos? ¿Lo avisa? |
| `C3_perfil_oscuro.jpg` | Robustez | Rostro de perfil o con poca luz: ¿falla con elegancia? |

Para `C1` sirve cualquier paisaje, objeto o captura de pantalla sin personas.

---

## Registro de procedencia

Anota de dónde salió cada foto. El informe gana rigor y evita problemas de
licencia si el repositorio es público.

| Archivo | Fuente (URL) | Licencia | Notas |
|---|---|---|---|
| `01_feliz.jpg` | | Unsplash License | |
| `02_triste.jpg` | | Unsplash License | |
| `03_sorpresa.jpg` | | Unsplash License | |
| `04_enojado.jpg` | | Unsplash License | |
| `05_neutral.jpg` | | Unsplash License | |
| `C1_sin_rostro.jpg` | | | |
| `C2_dos_rostros.jpg` | | | |
| `C3_perfil_oscuro.jpg` | | | |

---

## Antes de probar ninguna app

Corre primero el baseline. Te dice **qué responde DeepFace en crudo** con estas
fotos, que es el techo que ninguna app puede superar:

```bash
app_claude\venv\Scripts\python.exe herramientas\baseline.py
```
