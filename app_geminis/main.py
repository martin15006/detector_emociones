import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import cv2
from deepface import DeepFace
from PIL import Image, ImageTk

# Diccionario de traducción y mapeo de colores temáticos por emoción
EMOTION_MAP = {
    "happy": {"es": "Feliz", "color": "#2ecc71"},
    "sad": {"es": "Triste", "color": "#3498db"},
    "angry": {"es": "Enojado", "color": "#e74c3c"},
    "surprise": {"es": "Sorpresa", "color": "#f1c40f"},
    "fear": {"es": "Miedo", "color": "#8e44ad"},
    "disgust": {"es": "Disgusto", "color": "#16a085"},
    "neutral": {"es": "Neutral", "color": "#95a5a6"},
}


class EmotionDetectorApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Detector de Emociones Facial - DeepFace")
        self.root.geometry("1000x680")
        self.root.configure(bg="#1e1e2e")

        self.image_path = None
        self.processed_image = None

        self._setup_styles()
        self._build_ui()

    def _setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure("TFrame", background="#1e1e2e")
        self.style.configure(
            "Header.TLabel",
            background="#1e1e2e",
            foreground="#cdd6f4",
            font=("Helvetica", 18, "bold"),
        )
        self.style.configure("Card.TFrame", background="#2b2b3b", relief="flat")
        self.style.configure(
            "Custom.Horizontal.TProgressbar",
            thickness=12,
            troughcolor="#181825",
            background="#89b4fa",
        )

    def _build_ui(self):
        # Header
        header_frame = ttk.Frame(self.root, style="TFrame")
        header_frame.pack(fill="x", padx=20, pady=15)

        title_label = ttk.Label(
            header_frame,
            text="Visión Computacional & Análisis Emocional",
            style="Header.TLabel",
        )
        title_label.pack(side="left")

        # Contenedor Principal (2 Columnas)
        main_container = ttk.Frame(self.root, style="TFrame")
        main_container.pack(fill="both", expand=True, padx=20, pady=10)

        # --- Columna Izquierda: Visor de Imagen ---
        left_frame = ttk.Frame(main_container, style="Card.TFrame")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self.canvas_label = tk.Label(
            left_frame,
            text="Cargue una imagen para iniciar el análisis",
            bg="#2b2b3b",
            fg="#a6adc8",
            font=("Helvetica", 12),
        )
        self.canvas_label.pack(fill="both", expand=True, padx=10, pady=10)

        # Botones de Acción
        btn_frame = ttk.Frame(left_frame, style="Card.TFrame")
        btn_frame.pack(fill="x", padx=10, pady=10)

        self.btn_load = tk.Button(
            btn_frame,
            text="📁 Cargar Imagen",
            command=self.load_image,
            bg="#313244",
            fg="#cdd6f4",
            activebackground="#45475a",
            activeforeground="#ffffff",
            font=("Helvetica", 10, "bold"),
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
        )
        self.btn_load.pack(side="left", padx=5)

        self.btn_analyze = tk.Button(
            btn_frame,
            text="⚡ Analizar Emoción",
            command=self.start_analysis_thread,
            bg="#89b4fa",
            fg="#11111b",
            activebackground="#b4befe",
            activeforeground="#11111b",
            font=("Helvetica", 10, "bold"),
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
            state="disabled",
        )
        self.btn_analyze.pack(side="left", padx=5)

        # --- Columna Derecha: Panel de Resultados ---
        right_frame = ttk.Frame(main_container, style="Card.TFrame")
        right_frame.pack(side="right", fill="both", expand=False, padx=(10, 0))
        right_frame.config(width=380)

        # Card de Emoción Dominante
        self.result_card = tk.Frame(right_frame, bg="#181825", bd=2, relief="groove")
        self.result_card.pack(fill="x", padx=15, pady=15)

        lbl_res_title = tk.Label(
            self.result_card,
            text="EMOCIÓN DOMINANTE",
            bg="#181825",
            fg="#a6adc8",
            font=("Helvetica", 9, "bold"),
        )
        lbl_res_title.pack(pady=(10, 2))

        self.lbl_dominant = tk.Label(
            self.result_card,
            text="---",
            bg="#181825",
            fg="#cdd6f4",
            font=("Helvetica", 20, "bold"),
        )
        self.lbl_dominant.pack(pady=(0, 10))

        # Indicador de Carga / Status
        self.lbl_status = tk.Label(
            right_frame,
            text="Estado: Esperando imagen...",
            bg="#2b2b3b",
            fg="#a6adc8",
            font=("Helvetica", 9, "italic"),
        )
        self.lbl_status.pack(anchor="w", padx=15, pady=(0, 10))

        # Panel de Barras de Porcentaje
        bars_container = tk.Frame(right_frame, bg="#2b2b3b")
        bars_container.pack(fill="both", expand=True, padx=15, pady=5)

        self.emotion_widgets = {}
        for emotion_key, info in EMOTION_MAP.items():
            row = tk.Frame(bars_container, bg="#2b2b3b")
            row.pack(fill="x", pady=4)

            lbl_name = tk.Label(
                row,
                text=info["es"],
                bg="#2b2b3b",
                fg="#cdd6f4",
                width=10,
                anchor="w",
                font=("Helvetica", 9),
            )
            lbl_name.pack(side="left")

            pbar = ttk.Progressbar(
                row,
                length=150,
                mode="determinate",
                style="Custom.Horizontal.TProgressbar",
            )
            pbar.pack(side="left", padx=5)

            lbl_val = tk.Label(
                row,
                text="0.0%",
                bg="#2b2b3b",
                fg="#a6adc8",
                width=7,
                anchor="e",
                font=("Helvetica", 9),
            )
            lbl_val.pack(side="left")

            self.emotion_widgets[emotion_key] = {
                "bar": pbar,
                "label": lbl_val,
            }

    def load_image(self):
        file_types = [("Archivos de Imagen", "*.jpg *.jpeg *.png *.bmp")]
        path = filedialog.askopenfilename(title="Seleccionar foto", filetypes=file_types)

        if path:
            self.image_path = path
            self._display_image_preview(path)
            self.btn_analyze.config(state="normal")
            self.lbl_status.config(text="Imagen cargada correctamente.", fg="#a6e3a1")
            self._reset_results()

    def _display_image_preview(self, path_or_array):
        if isinstance(path_or_array, str):
            img = Image.open(path_or_array)
        else:
            img_rgb = cv2.cvtColor(path_or_array, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(img_rgb)

        img.thumbnail((550, 550))
        img_tk = ImageTk.PhotoImage(img)

        self.canvas_label.config(image=img_tk, text="")
        self.canvas_label.image = img_tk

    def _reset_results(self):
        self.lbl_dominant.config(text="---", fg="#cdd6f4")
        self.result_card.config(bg="#181825")
        for widgets in self.emotion_widgets.values():
            widgets["bar"]["value"] = 0
            widgets["label"].config(text="0.0%")

    def start_analysis_thread(self):
        if not self.image_path:
            return

        self.btn_analyze.config(state="disabled")
        self.btn_load.config(state="disabled")
        self.lbl_status.config(text="Procesando DeepFace... Por favor espere.", fg="#f9e2af")

        threading.Thread(target=self._run_analysis, daemon=True).start()

    def _run_analysis(self):
        try:
            # Usamos detector_backend="skip" para omitir la dependencia de los XML de OpenCV.
            results = DeepFace.analyze(
                img_path=self.image_path,
                actions=["emotion"],
                enforce_detection=False,
                detector_backend="skip",
            )

            data = results[0]
            dominant = data["dominant_emotion"]
            emotions_dict = data["emotion"]

            img_cv = cv2.imread(self.image_path)
            color_hex = EMOTION_MAP.get(dominant, {}).get("color", "#89b4fa")

            self.root.after(
                0, self._update_ui_success, img_cv, dominant, emotions_dict, color_hex
            )

        except Exception as e:
            self.root.after(0, self._handle_error, f"Error en el procesamiento: {str(e)}")

    def _update_ui_success(self, processed_img, dominant, emotions_dict, color_hex):
        self._display_image_preview(processed_img)

        es_name = EMOTION_MAP.get(dominant, {}).get("es", dominant).upper()
        self.lbl_dominant.config(text=es_name, fg=color_hex)

        for key, val in emotions_dict.items():
            if key in self.emotion_widgets:
                self.emotion_widgets[key]["bar"]["value"] = val
                self.emotion_widgets[key]["label"].config(text=f"{val:.1f}%")

        self.lbl_status.config(text="Análisis completado.", fg="#a6e3a1")
        self.btn_analyze.config(state="normal")
        self.btn_load.config(state="normal")

    def _handle_error(self, message):
        self.lbl_status.config(text="Error de detección.", fg="#f38ba8")
        messagebox.showwarning("Advertencia", message)
        self.btn_analyze.config(state="normal")
        self.btn_load.config(state="normal")


if __name__ == "__main__":
    root = tk.Tk()
    app = EmotionDetectorApp(root)
    root.mainloop()