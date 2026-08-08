# Emotion Vision — Detector de Emociones

Aplicación de escritorio en Python para detectar emociones faciales en fotografías usando **DeepFace** y una interfaz gráfica desarrollada con **Tkinter**.

## Funcionalidades

- Cargar una fotografía desde el computador.
- Analizar la imagen con DeepFace.
- Detectar el rostro mediante visión computacional.
- Dibujar un bounding box alrededor del rostro.
- Mostrar la emoción dominante en español.
- Mostrar el porcentaje de confianza de las 7 emociones.
- Mostrar cuántos rostros fueron detectados.
- Manejar errores cuando no se encuentra un rostro o la imagen no puede procesarse.
- Interfaz gráfica organizada en panel de imagen y panel de resultados.

## Emociones reconocidas

| DeepFace | Español |
|---|---|
| happy | Feliz |
| sad | Triste |
| angry | Enojado |
| fear | Miedo |
| surprise | Sorpresa |
| disgust | Disgusto |
| neutral | Neutral |

## Requisitos

- Windows, Linux o macOS.
- Python 3.10 o 3.11 recomendado.
- Conexión a internet durante la primera ejecución de DeepFace para descargar los modelos.
- Después de descargar los modelos, DeepFace puede trabajar localmente según la configuración del entorno.

## Instalación en Windows

### 1. Abrir la carpeta del proyecto

Desde PowerShell o CMD:

```powershell
cd ruta\detector_emociones
```

### 2. Crear el entorno virtual

```powershell
python -m venv venv
```

### 3. Activar el entorno virtual

PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

CMD:

```cmd
venv\Scripts\activate
```

Si Windows bloquea la activación de PowerShell, puede utilizar CMD o configurar la política de ejecución correspondiente.

### 4. Instalar dependencias

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

La primera ejecución puede descargar varios cientos de MB correspondientes a los modelos utilizados por DeepFace.

### 5. Ejecutar

```powershell
python main.py
```

## Uso

1. Pulse **Cargar fotografía**.
2. Seleccione una imagen JPG, JPEG, PNG, BMP o WEBP.
3. Pulse **Analizar emoción**.
4. La aplicación procesa el rostro.
5. Se dibuja el rectángulo delimitador.
6. El panel derecho muestra la emoción dominante y la confianza.
7. También se presentan los porcentajes de las emociones detectadas.

## Recomendaciones para las fotografías

Para obtener mejores resultados:

- Use un rostro de frente.
- Utilice buena iluminación.
- Evite que el rostro esté demasiado pequeño.
- Evite imágenes muy borrosas.
- Utilice una sola persona si desea una interpretación sencilla.

## Manejo de errores

La aplicación controla, entre otros, estos casos:

- Archivo que no es una imagen válida.
- Imagen sin rostro detectable.
- Error durante el análisis de DeepFace.
- Problemas de instalación o dependencias.

En caso de no detectar un rostro, la aplicación no se cierra con un traceback: muestra un mensaje al usuario con recomendaciones para intentar nuevamente.

## Estructura

```text
detector_emociones/
│
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## GitHub

Antes de subir el proyecto:

```bash
git init
git add .
git commit -m "Crear detector de emociones con DeepFace"
git branch -M main
git remote add origin URL_DEL_REPOSITORIO
git push -u origin main
```

No subir:

```text
venv/
__pycache__/
.deepface/
```

Los modelos de DeepFace no deben almacenarse dentro del repositorio.

## Nota técnica

La aplicación utiliza DeepFace como modelo preentrenado para el análisis de emociones. La interfaz está construida con Tkinter y el procesamiento/visualización de imágenes utiliza OpenCV y Pillow.
