"""NO FUNCIONA"""

"""
ANALIZADOR DE ALMAS - VERSIÓN RENOVADA
Con manejo de errores mejorado para DeepFace
"""

import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from PIL import Image, ImageTk
import numpy as np
import cv2
import os
import threading
import warnings
import sys
import subprocess

warnings.filterwarnings('ignore')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

print("🔮 INICIANDO ANALIZADOR DE ALMAS...")
print(f"🐍 Python: {sys.version}")

# ============================================
# IMPORTACIÓN MEJORADA DE DEEPFACE
# ============================================

DEEPFACE_LOADED = False
DEEPFACE_ERROR = None

try:
    # Primero, asegurar que TensorFlow está bien
    import tensorflow as tf
    print(f"✅ TensorFlow: {tf.__version__}")
    
    # Verificar que Keras está disponible
    from tensorflow import keras
    print(f"✅ Keras: {keras.__version__}")
    
    # Parche para LocallyConnected2D en todas las versiones
    if not hasattr(keras.layers, 'LocallyConnected2D'):
        from tensorflow.keras.layers import Layer, Conv2D
        
        class LocallyConnected2D(Layer):
            def __init__(self, filters, kernel_size, strides=(1, 1), 
                         padding='valid', data_format=None, 
                         activation=None, use_bias=True, 
                         kernel_initializer='glorot_uniform', 
                         bias_initializer='zeros', 
                         kernel_regularizer=None, 
                         bias_regularizer=None, 
                         activity_regularizer=None, 
                         kernel_constraint=None, 
                         bias_constraint=None, 
                         implementation=1, **kwargs):
                super().__init__(**kwargs)
                self.filters = filters
                self.kernel_size = kernel_size
                self.strides = strides
                self.padding = padding
                self.data_format = data_format
                self.activation = activation
                self.use_bias = use_bias
                self.kernel_initializer = kernel_initializer
                self.bias_initializer = bias_initializer
                self.kernel_regularizer = kernel_regularizer
                self.bias_regularizer = bias_regularizer
                self.activity_regularizer = activity_regularizer
                self.kernel_constraint = kernel_constraint
                self.bias_constraint = bias_constraint
                self.implementation = implementation
                
            def call(self, inputs):
                conv = Conv2D(
                    filters=self.filters,
                    kernel_size=self.kernel_size,
                    strides=self.strides,
                    padding=self.padding,
                    data_format=self.data_format,
                    activation=self.activation,
                    use_bias=self.use_bias,
                    kernel_initializer=self.kernel_initializer,
                    bias_initializer=self.bias_initializer,
                    kernel_regularizer=self.kernel_regularizer,
                    bias_regularizer=self.bias_regularizer,
                    activity_regularizer=self.activity_regularizer,
                    kernel_constraint=self.kernel_constraint,
                    bias_constraint=self.bias_constraint
                )
                return conv(inputs)
        
        keras.layers.LocallyConnected2D = LocallyConnected2D
        print("✅ Parche para LocallyConnected2D aplicado")
    
    # Ahora importar DeepFace
    print("🔄 Cargando DeepFace...")
    from deepface import DeepFace
    DEEPFACE_LOADED = True
    print("✅ DeepFace cargado correctamente")
    
except ImportError as e:
    DEEPFACE_ERROR = f"ImportError: {str(e)}"
    print(f"❌ Error de importación: {e}")
    
except AttributeError as e:
    DEEPFACE_ERROR = f"AttributeError: {str(e)}"
    print(f"❌ Error de atributo: {e}")
    
except Exception as e:
    DEEPFACE_ERROR = f"Error: {str(e)}"
    print(f"❌ Error inesperado: {e}")

# Mostrar estado final
if DEEPFACE_LOADED:
    print("✅ ANALIZADOR DE ALMAS LISTO")
else:
    print(f"⚠️ DeepFace NO disponible: {DEEPFACE_ERROR}")
    print("💡 La interfaz funcionará, pero el análisis no estará disponible")

# ============================================
# ESTILO MEDIEVAL
# ============================================

class EstiloMedieval:
    COLORES = {
        'pergamino': '#F4E4BC',
        'pergamino_oscuro': '#D4C4A0',
        'tinta_dorada': '#C9A84C',
        'tinta_purpura': '#4A1A5E',
        'tinta_oscura': '#2C1810',
        'sangre': '#8B0000',
        'fondo_oscuro': '#1A0F0A',
        'marco_dorado': '#D4A843',
        'texto_claro': '#F5E6C8',
        'verde_exito': '#2E8B57'
    }
    
    FUENTES = {
        'titulo': ('Georgia', 18, 'bold'),
        'subtitulo': ('Georgia', 12, 'italic'),
        'normal': ('Palatino Linotype', 10),
        'resultado': ('Georgia', 11, 'bold')
    }
    
    RUNAS = {
        'proteccion': 'ᚨ',
        'fuerza': 'ᚦ',
        'sabiduria': 'ᚱ',
        'alma': 'ᛉ'
    }

# ============================================
# APLICACIÓN PRINCIPAL
# ============================================

class AnalizadorAlmas:
    def __init__(self, root):
        self.root = root
        self.root.title("🔮 Analizador de Almas")
        self.root.geometry("1200x800")
        self.root.configure(bg=EstiloMedieval.COLORES['fondo_oscuro'])
        self.root.resizable(True, True)
        
        self.ruta_imagen = None
        self.imagen_original = None
        self.imagen_tk = None
        self.resultados_analisis = None
        self.analisis_en_progreso = False
        
        self.construir_interfaz()
        self.mostrar_bienvenida()
        
        # Mostrar estado de DeepFace
        if not DEEPFACE_LOADED:
            self.emocion_label.config(
                text="⚠️ DeepFace no disponible",
                fg=EstiloMedieval.COLORES['sangre']
            )
            self.detalles_label.config(
                text=f"Error: {DEEPFACE_ERROR[:100]}..."
            )
            self.barra_estado.config(text="❌ Análisis no disponible - Revisa la instalación")
            
            # Mostrar ventana de diagnóstico
            self.mostrar_diagnostico()
    
    def mostrar_diagnostico(self):
        """Muestra información de diagnóstico"""
        mensaje = f"""🔮 DIAGNÓSTICO DEL ANALIZADOR DE ALMAS

🐍 Python: {sys.version}

📦 TensorFlow: {tf.__version__ if 'tf' in dir() else 'No disponible'}

⚠️ DeepFace: No disponible
Error: {DEEPFACE_ERROR}

💡 SOLUCIONES:
1. Ejecuta en terminal:
   pip uninstall deepface -y
   pip install deepface==0.0.75

2. Si persiste, prueba:
   pip install tensorflow==2.15.0
   pip install deepface==0.0.79

3. Verifica la instalación:
   python -c "from deepface import DeepFace"
"""
        
        # Mostrar en consola
        print(mensaje)
    
    def construir_interfaz(self):
        # Marco principal
        self.marco_principal = tk.Frame(
            self.root,
            bg=EstiloMedieval.COLORES['pergamino'],
            relief='raised',
            bd=5
        )
        self.marco_principal.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Cabecera
        cabecera = tk.Frame(self.marco_principal, bg=EstiloMedieval.COLORES['pergamino'])
        cabecera.pack(fill=tk.X, pady=(0, 10))
        
        runas = tk.Label(
            cabecera,
            text=f"{EstiloMedieval.RUNAS['proteccion']} {EstiloMedieval.RUNAS['fuerza']} {EstiloMedieval.RUNAS['sabiduria']} {EstiloMedieval.RUNAS['alma']}",
            font=('Segoe UI Symbol', 14),
            bg=EstiloMedieval.COLORES['pergamino'],
            fg=EstiloMedieval.COLORES['tinta_dorada']
        )
        runas.pack()
        
        titulo = tk.Label(
            cabecera,
            text="🔮 ANALIZADOR DE ALMAS 🔮",
            font=EstiloMedieval.FUENTES['titulo'],
            bg=EstiloMedieval.COLORES['pergamino'],
            fg=EstiloMedieval.COLORES['tinta_purpura']
        )
        titulo.pack()
        
        subtitulo = tk.Label(
            cabecera,
            text="~ Descubre las emociones ocultas en el rostro ~",
            font=EstiloMedieval.FUENTES['subtitulo'],
            bg=EstiloMedieval.COLORES['pergamino'],
            fg=EstiloMedieval.COLORES['tinta_dorada']
        )
        subtitulo.pack()
        
        # Área de imagen
        contenido = tk.Frame(
            self.marco_principal,
            bg=EstiloMedieval.COLORES['pergamino_oscuro']
        )
        contenido.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.canvas = tk.Canvas(
            contenido,
            bg=EstiloMedieval.COLORES['pergamino_oscuro'],
            highlightthickness=3,
            highlightbackground=EstiloMedieval.COLORES['marco_dorado']
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.canvas.bind('<Configure>', self.on_canvas_resize)
        self.mostrar_mensaje_inicial()
        
        # Panel de control
        panel = tk.Frame(self.marco_principal, bg=EstiloMedieval.COLORES['pergamino'])
        panel.pack(fill=tk.X, pady=10, padx=10)
        
        estilo_boton = {
            'font': ('Georgia', 11, 'bold'),
            'bg': EstiloMedieval.COLORES['tinta_purpura'],
            'fg': EstiloMedieval.COLORES['texto_claro'],
            'activebackground': EstiloMedieval.COLORES['tinta_dorada'],
            'activeforeground': EstiloMedieval.COLORES['fondo_oscuro'],
            'relief': 'raised',
            'bd': 3,
            'padx': 25,
            'pady': 10,
            'cursor': 'hand2'
        }
        
        self.btn_cargar = tk.Button(
            panel,
            text="📜 CONJURAR IMAGEN",
            command=self.cargar_imagen,
            **estilo_boton
        )
        self.btn_cargar.pack(side=tk.LEFT, padx=5)
        
        self.btn_analizar = tk.Button(
            panel,
            text="🔮 ANALIZAR ALMA",
            command=self.analizar_imagen,
            **estilo_boton
        )
        self.btn_analizar.pack(side=tk.LEFT, padx=5)
        
        if not DEEPFACE_LOADED:
            self.btn_analizar.config(state=tk.DISABLED)
        
        self.btn_limpiar = tk.Button(
            panel,
            text="✨ PURIFICAR",
            command=self.limpiar_todo,
            **estilo_boton
        )
        self.btn_limpiar.pack(side=tk.LEFT, padx=5)
        
        self.btn_salir = tk.Button(
            panel,
            text="🚪 SALIR",
            command=self.root.quit,
            bg=EstiloMedieval.COLORES['sangre'],
            fg=EstiloMedieval.COLORES['texto_claro'],
            activebackground=EstiloMedieval.COLORES['tinta_dorada'],
            activeforeground=EstiloMedieval.COLORES['fondo_oscuro'],
            font=('Georgia', 10, 'bold'),
            relief='raised',
            bd=3,
            padx=25,
            pady=10,
            cursor='hand2'
        )
        self.btn_salir.pack(side=tk.RIGHT, padx=5)
        
        self.progreso = ttk.Progressbar(panel, mode='indeterminate', length=150)
        self.progreso.pack(side=tk.RIGHT, padx=10)
        self.progreso.pack_forget()
        
        # Panel de resultados
        panel_resultados = tk.Frame(
            self.marco_principal,
            bg=EstiloMedieval.COLORES['pergamino_oscuro'],
            relief='sunken',
            bd=2
        )
        panel_resultados.pack(fill=tk.X, padx=10, pady=5)
        
        self.marco_resultados = tk.Frame(
            panel_resultados,
            bg=EstiloMedieval.COLORES['pergamino'],
            relief='groove',
            bd=2
        )
        self.marco_resultados.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.emocion_label = tk.Label(
            self.marco_resultados,
            text="🕯️ Esperando el veredicto del alma...",
            font=('Georgia', 14, 'bold'),
            bg=EstiloMedieval.COLORES['pergamino'],
            fg=EstiloMedieval.COLORES['tinta_purpura']
        )
        self.emocion_label.pack(pady=5)
        
        self.marco_porcentajes = tk.Frame(
            self.marco_resultados,
            bg=EstiloMedieval.COLORES['pergamino']
        )
        self.marco_porcentajes.pack(fill=tk.X, pady=5, padx=20)
        
        self.detalles_label = tk.Label(
            self.marco_resultados,
            text="",
            font=('Palatino Linotype', 10),
            bg=EstiloMedieval.COLORES['pergamino'],
            fg=EstiloMedieval.COLORES['tinta_oscura']
        )
        self.detalles_label.pack(pady=5)
        
        # Barra de estado
        self.barra_estado = tk.Label(
            self.marco_principal,
            text="🏰 Listo para el análisis",
            font=('Palatino Linotype', 9, 'italic'),
            bg=EstiloMedieval.COLORES['pergamino'],
            fg=EstiloMedieval.COLORES['tinta_oscura'],
            anchor='w'
        )
        self.barra_estado.pack(fill=tk.X, padx=10, pady=(5, 0))
    
    def mostrar_mensaje_inicial(self):
        self.canvas.delete("all")
        self.canvas.create_text(
            self.canvas.winfo_width() // 2 if self.canvas.winfo_width() > 100 else 300,
            self.canvas.winfo_height() // 2 if self.canvas.winfo_height() > 100 else 200,
            text="⚔️ Carga un rostro para\nanalizar su esencia emocional ⚔️",
            font=('Georgia', 16, 'italic'),
            fill=EstiloMedieval.COLORES['texto_claro'],
            justify=tk.CENTER
        )
    
    def on_canvas_resize(self, event):
        if self.imagen_original:
            self.mostrar_imagen_en_canvas(self.imagen_original)
        else:
            self.mostrar_mensaje_inicial()
    
    def mostrar_bienvenida(self):
        self.emocion_label.config(text="🕯️ Bienvenido, buscador del conocimiento 🕯️")
        self.detalles_label.config(text="Carga un rostro y descubre sus emociones ocultas")
    
    def cargar_imagen(self):
        archivo = filedialog.askopenfilename(
            title="🔮 Selecciona un rostro",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp *.gif")]
        )
        
        if archivo:
            try:
                self.ruta_imagen = archivo
                self.imagen_original = Image.open(archivo)
                self.mostrar_imagen_en_canvas(self.imagen_original)
                
                self.emocion_label.config(text="⚡ Imagen cargada. Invoca el análisis. ⚡")
                self.detalles_label.config(text=f"📜 Origen: {os.path.basename(archivo)}")
                self.barra_estado.config(text=f"📸 Imagen cargada: {os.path.basename(archivo)}")
                self.limpiar_resultados()
                
            except Exception as e:
                messagebox.showerror("Error Mágico", f"¡El conjuro falló!\n{str(e)}")
    
    def mostrar_imagen_en_canvas(self, imagen):
        try:
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            
            if canvas_width < 50:
                canvas_width = 500
                canvas_height = 400
            
            img_copy = imagen.copy()
            img_copy.thumbnail((canvas_width - 20, canvas_height - 20), Image.Resampling.LANCZOS)
            
            self.imagen_tk = ImageTk.PhotoImage(img_copy)
            
            self.canvas.delete("all")
            self.canvas.create_image(
                canvas_width // 2,
                canvas_height // 2,
                image=self.imagen_tk,
                anchor=tk.CENTER
            )
        except Exception as e:
            print(f"Error al mostrar imagen: {e}")
            self.mostrar_mensaje_inicial()
    
    def analizar_imagen(self):
        if not self.ruta_imagen:
            messagebox.showwarning("¡Alerta!", "Primero debes conjurar una imagen.")
            return
        
        if self.analisis_en_progreso:
            return
        
        if not DEEPFACE_LOADED:
            messagebox.showerror(
                "Error", 
                f"DeepFace no está disponible.\n\nError: {DEEPFACE_ERROR}\n\nRevisa la instalación."
            )
            return
        
        self.analisis_en_progreso = True
        self.progreso.pack(side=tk.RIGHT, padx=10)
        self.progreso.start(10)
        self.deshabilitar_botones(True)
        self.barra_estado.config(text="🔮 Analizando el alma...")
        
        hilo = threading.Thread(target=self._ejecutar_analisis)
        hilo.daemon = True
        hilo.start()
    
    def _ejecutar_analisis(self):
        try:
            resultado = DeepFace.analyze(
                img_path=self.ruta_imagen,
                actions=['emotion'],
                enforce_detection=False,
                detector_backend='opencv'
            )
            
            if isinstance(resultado, list):
                resultado = resultado[0]
            
            emociones = resultado.get('emotion', {})
            emocion_dominante = resultado.get('dominant_emotion', 'neutral')
            
            traduccion = {
                'angry': 'Enojo 😡',
                'disgust': 'Disgusto 🤢',
                'fear': 'Miedo 😨',
                'happy': 'Felicidad 😊',
                'sad': 'Tristeza 😢',
                'surprise': 'Sorpresa 😮',
                'neutral': 'Neutral 😐'
            }
            
            emocion_es = traduccion.get(emocion_dominante, emocion_dominante)
            
            self.resultados_analisis = {
                'dominante': emocion_es,
                'dominante_en': emocion_dominante,
                'porcentajes': emociones,
                'traduccion': traduccion
            }
            
            self.root.after(0, self._mostrar_resultados)
            self.root.after(0, self._dibujar_bounding_box)
            
        except Exception as e:
            self.root.after(0, lambda: self._mostrar_error(str(e)))
        
        finally:
            self.root.after(0, self._finalizar_analisis)
    
    def _mostrar_resultados(self):
        if not self.resultados_analisis:
            return
        
        emocion = self.resultados_analisis['dominante']
        self.emocion_label.config(
            text=f"🌟 Alma revelada: {emocion} 🌟",
            fg=EstiloMedieval.COLORES['tinta_purpura']
        )
        
        self.mostrar_porcentajes()
        self.detalles_label.config(text="📜 El oráculo ha hablado.")
        self.barra_estado.config(text="✅ Análisis completado")
    
    def mostrar_porcentajes(self):
        for widget in self.marco_porcentajes.winfo_children():
            widget.destroy()
        
        if not self.resultados_analisis:
            return
        
        porcentajes = self.resultados_analisis['porcentajes']
        traduccion = self.resultados_analisis['traduccion']
        
        emociones_ordenadas = sorted(porcentajes.items(), key=lambda x: x[1], reverse=True)
        
        for emotion, porcentaje in emociones_ordenadas:
            emocion_es = traduccion.get(emotion, emotion)
            
            frame = tk.Frame(self.marco_porcentajes, bg=EstiloMedieval.COLORES['pergamino'])
            frame.pack(fill=tk.X, pady=2)
            
            label = tk.Label(
                frame,
                text=f"{emocion_es}:",
                font=('Palatino Linotype', 9, 'bold'),
                bg=EstiloMedieval.COLORES['pergamino'],
                fg=EstiloMedieval.COLORES['tinta_oscura'],
                width=15,
                anchor='e'
            )
            label.pack(side=tk.LEFT, padx=5)
            
            barra = ttk.Progressbar(frame, length=250, mode='determinate', maximum=100)
            barra.pack(side=tk.LEFT, padx=5)
            barra['value'] = porcentaje
            
            porc_label = tk.Label(
                frame,
                text=f"{porcentaje:.1f}%",
                font=('Courier New', 9, 'bold'),
                bg=EstiloMedieval.COLORES['pergamino'],
                fg=EstiloMedieval.COLORES['tinta_dorada'],
                width=8
            )
            porc_label.pack(side=tk.LEFT, padx=5)
    
    def _dibujar_bounding_box(self):
        try:
            img_cv = cv2.imread(self.ruta_imagen)
            if img_cv is None:
                return
            
            img_rgb = cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)
            
            try:
                from deepface.detectors import FaceDetector
                face_objs = FaceDetector.detect_faces('opencv', img_rgb, align=False)
                
                if face_objs and len(face_objs) > 0:
                    x, y, w, h = face_objs[0][1]
                    cv2.rectangle(img_rgb, (x, y), (x + w, y + h), (201, 168, 67), 3)
                    cv2.putText(
                        img_rgb,
                        f"Alma: {self.resultados_analisis['dominante_en']}",
                        (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (201, 168, 67),
                        2
                    )
                    img_pil = Image.fromarray(img_rgb)
                    self.mostrar_imagen_en_canvas(img_pil)
            except:
                pass
                
        except Exception as e:
            print(f"Error en bounding box: {e}")
    
    def _mostrar_error(self, mensaje):
        self.emocion_label.config(text="❌ El conjuro ha fallado ❌", fg=EstiloMedieval.COLORES['sangre'])
        self.detalles_label.config(text=f"Error: {mensaje[:150]}...")
        self.barra_estado.config(text="❌ Error en el análisis")
        
        self.canvas.delete("all")
        self.canvas.create_text(
            self.canvas.winfo_width() // 2,
            self.canvas.winfo_height() // 2,
            text="❌ Error en el análisis\nVerifica que la imagen contenga un rostro",
            font=('Georgia', 14, 'bold'),
            fill=EstiloMedieval.COLORES['sangre'],
            justify=tk.CENTER
        )
    
    def _finalizar_analisis(self):
        self.progreso.stop()
        self.progreso.pack_forget()
        self.deshabilitar_botones(False)
        self.analisis_en_progreso = False
    
    def deshabilitar_botones(self, deshabilitar):
        estado = tk.DISABLED if deshabilitar else tk.NORMAL
        self.btn_cargar.config(state=estado)
        if DEEPFACE_LOADED:
            self.btn_analizar.config(state=estado)
        self.btn_limpiar.config(state=estado)
    
    def limpiar_todo(self):
        self.ruta_imagen = None
        self.imagen_original = None
        self.resultados_analisis = None
        self.analisis_en_progreso = False
        
        self.mostrar_mensaje_inicial()
        self.emocion_label.config(text="🕯️ Esperando el veredicto del alma...", fg=EstiloMedieval.COLORES['tinta_purpura'])
        self.detalles_label.config(text="")
        self.barra_estado.config(text="🏰 Listo para el análisis")
        
        for widget in self.marco_porcentajes.winfo_children():
            widget.destroy()
        
        self.progreso.stop()
        self.progreso.pack_forget()
        self.deshabilitar_botones(False)
    
    def limpiar_resultados(self):
        self.resultados_analisis = None
        for widget in self.marco_porcentajes.winfo_children():
            widget.destroy()

# ============================================
# EJECUCIÓN
# ============================================

if __name__ == "__main__":
    root = tk.Tk()
    app = AnalizadorAlmas(root)
    root.mainloop()