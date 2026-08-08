import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path

import cv2
from PIL import Image, ImageTk
from deepface import DeepFace


# ============================================================
# EMOCIONES
# ============================================================

EMOTIONS = {
    "happy": {
        "name": "Feliz",
        "color": "#22c55e",
        "icon": "😊"
    },
    "sad": {
        "name": "Triste",
        "color": "#3b82f6",
        "icon": "😢"
    },
    "angry": {
        "name": "Enojado",
        "color": "#ef4444",
        "icon": "😠"
    },
    "fear": {
        "name": "Miedo",
        "color": "#a855f7",
        "icon": "😨"
    },
    "surprise": {
        "name": "Sorpresa",
        "color": "#f59e0b",
        "icon": "😲"
    },
    "disgust": {
        "name": "Disgusto",
        "color": "#84cc16",
        "icon": "🤢"
    },
    "neutral": {
        "name": "Neutral",
        "color": "#64748b",
        "icon": "😐"
    }
}


# ============================================================
# APLICACIÓN
# ============================================================

class EmotionDetectorApp:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "Emotion Vision — Detector de Emociones"
        )

        self.root.geometry(
            "1250x780"
        )

        self.root.minsize(
            1050,
            700
        )

        self.root.configure(
            bg="#0b1120"
        )

        self.image_path = None

        self.display_image = None

        self.create_interface()


    # ========================================================
    # CREAR INTERFAZ
    # ========================================================

    def create_interface(self):

        # ====================================================
        # ENCABEZADO
        # ====================================================

        header = tk.Frame(
            self.root,
            bg="#111827",
            height=105
        )

        header.pack(
            fill="x"
        )

        header.pack_propagate(
            False
        )


        title_frame = tk.Frame(
            header,
            bg="#111827"
        )

        title_frame.pack(
            side="left",
            padx=30,
            pady=17
        )


        tk.Label(
            title_frame,
            text="EMOTION VISION",
            font=("Segoe UI", 25, "bold"),
            fg="white",
            bg="#111827"
        ).pack(
            anchor="w"
        )


        tk.Label(
            title_frame,
            text="Detector de emociones faciales con DeepFace",
            font=("Segoe UI", 11),
            fg="#94a3b8",
            bg="#111827"
        ).pack(
            anchor="w",
            pady=(2, 0)
        )


        # ====================================================
        # CONTENEDOR PRINCIPAL
        # ====================================================

        main = tk.Frame(
            self.root,
            bg="#0b1120"
        )

        main.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=22
        )


        # ====================================================
        # PANEL IZQUIERDO
        # ====================================================

        left_panel = tk.Frame(
            main,
            bg="#172033"
        )

        left_panel.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 12)
        )


        tk.Label(
            left_panel,
            text="Vista previa",
            font=("Segoe UI", 16, "bold"),
            fg="white",
            bg="#172033"
        ).pack(
            anchor="w",
            padx=22,
            pady=(20, 10)
        )


        # ====================================================
        # ÁREA DE IMAGEN
        # ====================================================

        image_container = tk.Frame(
            left_panel,
            bg="#0f172a"
        )

        image_container.pack(
            fill="both",
            expand=True,
            padx=22,
            pady=(0, 15)
        )


        self.image_label = tk.Label(
            image_container,
            text="📷\n\nSeleccione una fotografía\npara comenzar",
            font=("Segoe UI", 15),
            fg="#64748b",
            bg="#0f172a",
            justify="center"
        )

        self.image_label.pack(
            fill="both",
            expand=True
        )


        # ====================================================
        # BOTONES
        # ====================================================

        buttons = tk.Frame(
            left_panel,
            bg="#172033"
        )

        buttons.pack(
            fill="x",
            padx=22,
            pady=(0, 22)
        )


        self.load_button = tk.Button(
            buttons,
            text="📁  Cargar fotografía",
            command=self.load_image,
            font=("Segoe UI", 11, "bold"),
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            relief="flat",
            borderwidth=0,
            cursor="hand2",
            padx=20,
            pady=13
        )

        self.load_button.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 6)
        )


        self.analyze_button = tk.Button(
            buttons,
            text="🔍  Analizar emoción",
            command=self.analyze_image,
            font=("Segoe UI", 11, "bold"),
            bg="#16a34a",
            fg="white",
            activebackground="#15803d",
            activeforeground="white",
            relief="flat",
            borderwidth=0,
            cursor="hand2",
            padx=20,
            pady=13,
            state="disabled"
        )

        self.analyze_button.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(6, 0)
        )


        # ====================================================
        # PANEL DERECHO
        # ====================================================

        right_panel = tk.Frame(
            main,
            bg="#172033",
            width=370
        )

        right_panel.pack(
            side="right",
            fill="y",
            padx=(12, 0)
        )

        right_panel.pack_propagate(
            False
        )


        tk.Label(
            right_panel,
            text="Resultado",
            font=("Segoe UI", 16, "bold"),
            fg="white",
            bg="#172033"
        ).pack(
            anchor="w",
            padx=22,
            pady=(20, 3)
        )


        self.status_label = tk.Label(
            right_panel,
            text="Esperando una fotografía...",
            font=("Segoe UI", 10),
            fg="#94a3b8",
            bg="#172033",
            wraplength=320,
            justify="left"
        )

        self.status_label.pack(
            anchor="w",
            padx=22,
            pady=(0, 18)
        )


        # ====================================================
        # TARJETA DE RESULTADO
        # ====================================================

        self.emotion_card = tk.Frame(
            right_panel,
            bg="#0f172a"
        )

        self.emotion_card.pack(
            fill="x",
            padx=22,
            pady=(0, 20)
        )


        self.emotion_icon = tk.Label(
            self.emotion_card,
            text="😐",
            font=("Segoe UI Emoji", 42),
            fg="white",
            bg="#0f172a"
        )

        self.emotion_icon.pack(
            pady=(18, 0)
        )


        self.emotion_label = tk.Label(
            self.emotion_card,
            text="—",
            font=("Segoe UI", 23, "bold"),
            fg="white",
            bg="#0f172a"
        )

        self.emotion_label.pack()


        self.confidence_label = tk.Label(
            self.emotion_card,
            text="Confianza: —",
            font=("Segoe UI", 11),
            fg="#cbd5e1",
            bg="#0f172a"
        )

        self.confidence_label.pack(
            pady=(3, 18)
        )


        # ====================================================
        # CONFIANZA
        # ====================================================

        tk.Label(
            right_panel,
            text="Confianza por emoción",
            font=("Segoe UI", 12, "bold"),
            fg="#e2e8f0",
            bg="#172033"
        ).pack(
            anchor="w",
            padx=22,
            pady=(0, 10)
        )


        self.emotions_container = tk.Frame(
            right_panel,
            bg="#172033"
        )

        self.emotions_container.pack(
            fill="x",
            padx=22
        )


        # ====================================================
        # ROSTROS
        # ====================================================

        self.faces_label = tk.Label(
            right_panel,
            text="👤  Rostros detectados: —",
            font=("Segoe UI", 10),
            fg="#94a3b8",
            bg="#172033"
        )

        self.faces_label.pack(
            anchor="w",
            padx=22,
            pady=(20, 0)
        )


    # ========================================================
    # CARGAR IMAGEN
    # ========================================================

    def load_image(self):

        path = filedialog.askopenfilename(
            title="Seleccionar fotografía",
            filetypes=[
                (
                    "Imágenes",
                    "*.jpg *.jpeg *.png *.bmp *.webp"
                ),
                (
                    "Todos los archivos",
                    "*.*"
                )
            ]
        )


        if not path:
            return


        image = cv2.imread(
            path
        )


        if image is None:

            messagebox.showerror(
                "Imagen inválida",
                "No se pudo abrir la imagen seleccionada."
            )

            return


        self.image_path = path


        # Mostrar imagen

        self.show_image(
            image
        )


        # Activar análisis

        self.analyze_button.config(
            state="normal"
        )


        self.status_label.config(
            text=(
                "Imagen cargada:\n"
                f"{Path(path).name}\n\n"
                "Presione «Analizar emoción»."
            ),
            fg="#94a3b8"
        )


        self.clear_results()


    # ========================================================
    # ANALIZAR IMAGEN
    # ========================================================

    def analyze_image(self):

        if not self.image_path:

            messagebox.showwarning(
                "Falta una imagen",
                "Primero debe cargar una fotografía."
            )

            return


        self.load_button.config(
            state="disabled"
        )


        self.analyze_button.config(
            state="disabled",
            text="⏳  Analizando..."
        )


        self.status_label.config(
            text=(
                "Analizando rostro...\n\n"
                "DeepFace está procesando la imagen."
            ),
            fg="#fbbf24"
        )


        self.root.update_idletasks()


        try:

            # =================================================
            # PRIMER DETECTOR: RETINAFACE
            # =================================================

            try:

                results = DeepFace.analyze(
                    img_path=self.image_path,
                    actions=["emotion"],
                    detector_backend="retinaface",
                    enforce_detection=True,
                    align=True,
                    silent=True
                )


            # =================================================
            # SI RETINAFACE FALLA, USAR OPENCV
            # =================================================

            except Exception:

                results = DeepFace.analyze(
                    img_path=self.image_path,
                    actions=["emotion"],
                    detector_backend="opencv",
                    enforce_detection=True,
                    align=True,
                    silent=True
                )


            # =================================================
            # NORMALIZAR RESULTADO
            # =================================================

            if isinstance(
                results,
                dict
            ):

                results = [
                    results
                ]


            if not results:

                raise ValueError(
                    "No se detectó ningún rostro."
                )


            # =================================================
            # LEER IMAGEN
            # =================================================

            image = cv2.imread(
                self.image_path
            )


            if image is None:

                raise ValueError(
                    "No se pudo leer nuevamente la imagen."
                )


            # =================================================
            # DIBUJAR ROSTROS
            # =================================================

            for result in results:

                region = result.get(
                    "region",
                    {}
                )


                x = int(
                    region.get(
                        "x",
                        0
                    )
                )


                y = int(
                    region.get(
                        "y",
                        0
                    )
                )


                w = int(
                    region.get(
                        "w",
                        0
                    )
                )


                h = int(
                    region.get(
                        "h",
                        0
                    )
                )


                dominant = result.get(
                    "dominant_emotion",
                    "neutral"
                )


                emotion_info = EMOTIONS.get(
                    dominant,
                    EMOTIONS["neutral"]
                )


                emotion_name = emotion_info["name"]


                # ---------------------------------------------
                # RECTÁNGULO
                # ---------------------------------------------

                if w > 0 and h > 0:

                    cv2.rectangle(
                        image,
                        (x, y),
                        (x + w, y + h),
                        (37, 99, 235),
                        3
                    )


                    # -----------------------------------------
                    # ETIQUETA
                    # -----------------------------------------

                    label_y = max(
                        35,
                        y
                    )


                    cv2.rectangle(
                        image,
                        (
                            x,
                            label_y - 35
                        ),
                        (
                            x + 180,
                            label_y
                        ),
                        (37, 99, 235),
                        -1
                    )


                    cv2.putText(
                        image,
                        emotion_name,
                        (
                            x + 8,
                            label_y - 10
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.65,
                        (255, 255, 255),
                        2,
                        cv2.LINE_AA
                    )


            # =================================================
            # MOSTRAR IMAGEN PROCESADA
            # =================================================

            self.show_image(
                image
            )


            # =================================================
            # RESULTADO
            # =================================================

            first_result = results[0]


            dominant = first_result.get(
                "dominant_emotion",
                "neutral"
            )


            emotion_scores = first_result.get(
                "emotion",
                {}
            )


            self.show_results(
                dominant,
                emotion_scores,
                len(results)
            )


        except ValueError:

            messagebox.showwarning(
                "Rostro no encontrado",
                (
                    "No se detectó ningún rostro en la fotografía.\n\n"
                    "Intente con una fotografía donde:\n\n"
                    "• El rostro esté claramente visible.\n"
                    "• Haya buena iluminación.\n"
                    "• La persona esté mirando hacia la cámara."
                )
            )


            self.status_label.config(
                text="No se detectó ningún rostro.",
                fg="#f87171"
            )


        except Exception as error:

            messagebox.showerror(
                "Error durante el análisis",
                (
                    "No fue posible analizar la imagen.\n\n"
                    "Detalle:\n"
                    f"{error}"
                )
            )


            self.status_label.config(
                text="Ocurrió un error durante el análisis.",
                fg="#f87171"
            )


        finally:

            self.load_button.config(
                state="normal"
            )


            self.analyze_button.config(
                state="normal",
                text="🔍  Analizar emoción"
            )


    # ========================================================
    # MOSTRAR RESULTADOS
    # ========================================================

    def show_results(
        self,
        dominant,
        scores,
        face_count
    ):

        emotion_info = EMOTIONS.get(
            dominant,
            EMOTIONS["neutral"]
        )


        emotion_name = emotion_info["name"]

        emotion_color = emotion_info["color"]

        emotion_icon = emotion_info["icon"]


        confidence = float(
            scores.get(
                dominant,
                0
            )
        )


        # ====================================================
        # EMOCIÓN DOMINANTE
        # ====================================================

        self.emotion_icon.config(
            text=emotion_icon
        )


        self.emotion_label.config(
            text=emotion_name,
            fg=emotion_color
        )


        self.confidence_label.config(
            text=f"Confianza: {confidence:.2f}%"
        )


        # ====================================================
        # ESTADO
        # ====================================================

        self.status_label.config(
            text="✓ Análisis completado correctamente.",
            fg="#4ade80"
        )


        self.faces_label.config(
            text=f"👤  Rostros detectados: {face_count}"
        )


        # ====================================================
        # LIMPIAR BARRAS ANTERIORES
        # ====================================================

        for widget in self.emotions_container.winfo_children():

            widget.destroy()


        # ====================================================
        # ORDENAR EMOCIONES
        # ====================================================

        ordered = sorted(
            scores.items(),
            key=lambda item: float(
                item[1]
            ),
            reverse=True
        )


        # ====================================================
        # CREAR BARRAS
        # ====================================================

        for emotion, score in ordered:

            score = float(
                score
            )


            info = EMOTIONS.get(
                emotion,
                EMOTIONS["neutral"]
            )


            name = info["name"]

            color = info["color"]


            row = tk.Frame(
                self.emotions_container,
                bg="#172033"
            )


            row.pack(
                fill="x",
                pady=5
            )


            # Nombre

            tk.Label(
                row,
                text=name,
                width=10,
                anchor="w",
                font=("Segoe UI", 9),
                fg="#cbd5e1",
                bg="#172033"
            ).pack(
                side="left"
            )


            # Fondo de barra

            bar_background = tk.Frame(
                row,
                bg="#334155",
                height=8
            )


            bar_background.pack(
                side="left",
                fill="x",
                expand=True,
                padx=8
            )


            bar_background.pack_propagate(
                False
            )


            # Barra de progreso

            percentage = max(
                0.01,
                min(
                    score / 100,
                    1
                )
            )


            bar = tk.Frame(
                bar_background,
                bg=color
            )


            bar.place(
                relwidth=percentage,
                relheight=1
            )


            # Porcentaje

            tk.Label(
                row,
                text=f"{score:.1f}%",
                width=7,
                anchor="e",
                font=("Segoe UI", 9, "bold"),
                fg="white",
                bg="#172033"
            ).pack(
                side="right"
            )


    # ========================================================
    # LIMPIAR RESULTADOS
    # ========================================================

    def clear_results(self):

        self.emotion_icon.config(
            text="😐"
        )


        self.emotion_label.config(
            text="—",
            fg="white"
        )


        self.confidence_label.config(
            text="Confianza: —"
        )


        self.faces_label.config(
            text="👤  Rostros detectados: —"
        )


        for widget in self.emotions_container.winfo_children():

            widget.destroy()


    # ========================================================
    # MOSTRAR IMAGEN
    # ========================================================

    def show_image(
        self,
        image
    ):

        # OpenCV BGR → RGB

        rgb_image = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2RGB
        )


        pil_image = Image.fromarray(
            rgb_image
        )


        # Mantener proporción

        pil_image.thumbnail(
            (720, 480),
            Image.Resampling.LANCZOS
        )


        self.display_image = ImageTk.PhotoImage(
            pil_image
        )


        self.image_label.config(
            image=self.display_image,
            text=""
        )


        self.image_label.image = (
            self.display_image
        )


# ============================================================
# EJECUTAR
# ============================================================

def main():

    root = tk.Tk()

    EmotionDetectorApp(
        root
    )

    root.mainloop()


if __name__ == "__main__":

    main()