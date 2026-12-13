"""Mochi en una ventana que imita una pantalla OLED de 128x64.

    python -m mascotalm gui            # con el modelo entrenado
    python -m mascotalm gui --demo     # sin modelo, con respuestas fijas
    python -m mascotalm gui --encima   # siempre encima, como widget de escritorio

Doble clic en la pantalla oculta los controles y deja solo la cara.

La cara cambia según la emoción que se detecta en cada respuesta del modelo
(``mascotalm.emotion``). Las caras vienen de ``mascotalm.oled.faces`` y son las
mismas que se pueden exportar a una placa ESP32 con ``tools/export_faces.py``.
"""

import argparse
import os
import queue
import random
import threading
import time

from .emotion import detect_emotion
from .oled import ALTO, ANCHO, CARAS, render
from .oled.estado import ACCIONES, EstadoMochi

COLORES = {
    "blanco": "#eaf4ff",
    "celeste": "#6fe3ff",
    "amarillo": "#ffd75e",
    "verde": "#7dff9b",
}
FONDO = "#141418"
CARCASA = "#26262d"
TEXTO = "#d9d9e0"
TEXTO_SUAVE = "#8a8a96"

RESPUESTAS_DEMO = [
    "hola! estaba pensando en pizza y apareciste.",
    "qué rico. me encanta la comida. gracias.",
    "juguemos! estoy lista para una aventura.",
    "te quiero mucho. eres mi favorito.",
    "no sé qué es eso. ¿se come?",
    "tengo sueño. voy a dormir un ratito.",
    "me siento un poco triste hoy.",
    "wow, en serio? no puede ser.",
]


def _fuente(tk, tam, peso="normal"):
    """Primera fuente legible que exista en el sistema."""
    from tkinter import font as tkfont

    disponibles = set(tkfont.families())
    for nombre in ("Segoe UI", "Ubuntu", "Cantarell", "DejaVu Sans", "Helvetica", "Arial"):
        if nombre in disponibles:
            return (nombre, tam, peso)
    return ("TkDefaultFont", tam, peso)


class Motor:
    """Corre el modelo en un hilo aparte para no congelar la ventana."""

    def __init__(self, checkpoint, tokenizer, demo=False):
        self.salida = queue.Queue()
        self.historial = []
        self.engine = None
        self.demo = demo
        self.error = None
        self.listo = threading.Event()
        if demo:
            self.listo.set()
        else:
            threading.Thread(target=self._cargar, args=(checkpoint, tokenizer), daemon=True).start()

    def _cargar(self, checkpoint, tokenizer):
        try:
            if not os.path.exists(checkpoint):
                raise FileNotFoundError(
                    f"No encontré {checkpoint}. Descárgalo con 'python -m mascotalm download' "
                    "o abre la interfaz con --demo."
                )
            from .inference import MascotaInference
            self.engine = MascotaInference(checkpoint, tokenizer)
        except Exception as e:  # se muestra en la ventana
            self.error = str(e)
            self.demo = True
        self.listo.set()

    def preguntar(self, texto):
        threading.Thread(target=self._responder, args=(texto,), daemon=True).start()

    def _responder(self, texto):
        self.listo.wait()
        self.historial.append({"role": "user", "content": texto})
        if self.engine is None:
            time.sleep(0.6)
            respuesta = random.choice(RESPUESTAS_DEMO)
        else:
            r = self.engine.chat_completion(self.historial[-4:], temperature=0.6, top_k=30, max_tokens=64)
            respuesta = r["choices"][0]["message"]["content"] or "..."
        self.historial.append({"role": "assistant", "content": respuesta})
        self.salida.put(respuesta)


class VentanaOLED:
    def __init__(self, root, motor, escala=3, color="blanco", encima=False):
        import tkinter as tk

        self.tk = tk
        self.root = root
        self.motor = motor
        self.escala = escala
        self.color = COLORES.get(color, color)
        self.estado = EstadoMochi()
        self.t0 = time.monotonic()
        self.cara_forzada = None
        ahora = self._ahora()
        self.estado.tick(ahora)
        self.estado.ultima_interaccion = ahora

        root.title("Mochi")
        root.configure(bg=FONDO)
        root.resizable(False, False)
        if encima:
            root.attributes("-topmost", True)

        carcasa = tk.Frame(root, bg=CARCASA, padx=6, pady=6)
        carcasa.pack(padx=8, pady=(8, 4))
        self.pantalla_chica = tk.PhotoImage(width=ANCHO, height=ALTO)
        self.pantalla = tk.Label(carcasa, bg="#000000", bd=0, cursor="hand2")
        self.pantalla.pack()
        # doble clic en la pantalla: muestra u oculta los controles (queda solo la cara)
        self.pantalla.bind("<Double-Button-1>", lambda e: self._alternar_controles())

        ancho_px = ANCHO * escala
        fuente_chat = _fuente(tk, 10)
        fuente_chica = _fuente(tk, 8)
        self.controles = tk.Frame(root, bg=FONDO)
        self.controles.pack(padx=8, pady=(0, 8), fill="both", expand=True)
        ctl = self.controles

        # necesidades: tres barras finas
        barras = tk.Frame(ctl, bg=FONDO)
        barras.pack(pady=(0, 4), fill="x")
        self.barras = {}
        for nombre in ("Hambre", "Ánimo", "Energía"):
            col = tk.Frame(barras, bg=FONDO)
            col.pack(side="left", expand=True, fill="x", padx=3)
            tk.Label(col, text=nombre, bg=FONDO, fg=TEXTO_SUAVE, font=fuente_chica).pack(anchor="w")
            c = tk.Canvas(col, width=60, height=5, bg="#000000", highlightthickness=1,
                          highlightbackground="#3a3a44")
            c.pack(fill="x")
            self.barras[nombre] = c

        # historial del chat
        marco = tk.Frame(ctl, bg="#0d0d10")
        marco.pack(fill="both", expand=True, pady=(2, 4))
        self.chat = tk.Text(marco, width=1, height=11, bg="#0d0d10", fg=TEXTO, font=fuente_chat,
                            wrap="word", relief="flat", padx=8, pady=6, cursor="arrow",
                            highlightthickness=0, spacing1=1, spacing3=1)
        barra = tk.Scrollbar(marco, command=self.chat.yview, width=8, bd=0,
                             troughcolor="#0d0d10", bg=CARCASA, activebackground="#3a3a44",
                             highlightthickness=0, relief="flat")
        self.chat.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self.chat.pack(side="left", fill="both", expand=True)
        margen = max(40, ancho_px // 5)
        self.chat.tag_configure("quien_tu", foreground=TEXTO_SUAVE, font=fuente_chica,
                                justify="right", spacing1=6)
        self.chat.tag_configure("tu", foreground=TEXTO, justify="right", lmargin1=margen, lmargin2=margen)
        self.chat.tag_configure("quien_mochi", foreground=self.color, font=fuente_chica, spacing1=6)
        self.chat.tag_configure("mochi", foreground=self.color, rmargin=margen)
        self.chat.tag_configure("sistema", foreground=TEXTO_SUAVE, font=fuente_chica,
                                justify="center", spacing1=4, spacing3=4)
        self.chat.configure(state="disabled")

        # entrada
        fila = tk.Frame(ctl, bg=FONDO)
        fila.pack(fill="x")
        self.entrada = tk.Entry(fila, width=10, bg="#0d0d10", fg=TEXTO, insertbackground=TEXTO,
                                relief="flat", font=fuente_chat, highlightthickness=1,
                                highlightbackground="#3a3a44", highlightcolor=self.color)
        self.entrada.pack(side="left", expand=True, fill="x", ipady=5)
        self.entrada.bind("<Return>", lambda e: self._enviar())
        self.entrada.bind("<Up>", lambda e: self._repetir_ultimo())
        tk.Button(fila, text="Enviar", command=self._enviar, bg=self.color, fg="#000000",
                  activebackground=TEXTO, relief="flat", font=_fuente(tk, 9, "bold"),
                  padx=10, pady=3, bd=0, cursor="hand2").pack(side="left", padx=(4, 0), fill="y")

        # acciones rápidas
        botones = tk.Frame(ctl, bg=FONDO)
        botones.pack(pady=(5, 3), fill="x")
        etiquetas = {"comida": "Comida", "jugar": "Jugar", "mimos": "Mimos", "dormir": "Dormir"}
        for clave in ACCIONES:
            tk.Button(botones, text=etiquetas[clave], command=lambda k=clave: self._accion(k),
                      bg=CARCASA, fg=TEXTO, activebackground="#3a3a44", activeforeground=TEXTO,
                      relief="flat", font=_fuente(tk, 9), padx=2, pady=2, bd=0, cursor="hand2"
                      ).pack(side="left", expand=True, fill="x", padx=2)

        abajo = tk.Frame(ctl, bg=FONDO)
        abajo.pack(fill="x")
        self.info = tk.Label(abajo, text="", bg=FONDO, fg=TEXTO_SUAVE, font=fuente_chica, anchor="w")
        self.info.pack(side="left")
        self.var_cara = tk.StringVar(value="auto")
        opciones = ["auto"] + list(CARAS)
        menu = tk.OptionMenu(abajo, self.var_cara, *opciones, command=self._forzar_cara)
        menu.configure(bg=FONDO, fg=TEXTO_SUAVE, activebackground=CARCASA, highlightthickness=0,
                       relief="flat", font=fuente_chica, padx=2, pady=0, bd=0)
        menu.pack(side="right")
        tk.Label(abajo, text="probar cara:", bg=FONDO, fg=TEXTO_SUAVE, font=fuente_chica).pack(side="right")
        self.ultimo_mensaje = ""

        self.entrada.focus_set()
        self.saludo_pendiente = True
        if not motor.listo.is_set():
            self.estado.pensando = True
            self._escribir("sistema", "despertando a Mochi...")
        self._cuadro()
        self._revisar_respuestas()

    # ── helpers ───────────────────────────────────────────────────────────
    def _ahora(self):
        return time.monotonic()

    def _alternar_controles(self):
        if self.controles.winfo_ismapped():
            self.controles.pack_forget()
        else:
            self.controles.pack(padx=8, pady=(0, 8), fill="both", expand=True)

    def _escribir(self, quien, texto):
        """Agrega una línea al historial. quien: 'tu', 'mochi' o 'sistema'."""
        self.chat.configure(state="normal")
        if quien == "tu":
            self.chat.insert("end", "tú\n", "quien_tu")
            self.chat.insert("end", texto + "\n", "tu")
        elif quien == "mochi":
            self.chat.insert("end", "Mochi\n", "quien_mochi")
            self.chat.insert("end", texto + "\n", "mochi")
        else:
            self.chat.insert("end", texto + "\n", "sistema")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def _repetir_ultimo(self):
        if self.ultimo_mensaje and not self.entrada.get():
            self.entrada.insert(0, self.ultimo_mensaje)

    def _forzar_cara(self, valor):
        self.cara_forzada = None if valor == "auto" else valor

    def _accion(self, clave):
        texto = self.estado.accion(clave, self._ahora())
        self._preguntar(texto)

    def _enviar(self):
        texto = self.entrada.get().strip()
        if not texto:
            return
        self.entrada.delete(0, "end")
        self.ultimo_mensaje = texto
        self.estado.mensaje(self._ahora())
        self._preguntar(texto)

    def _preguntar(self, texto):
        self.estado.pensando = True
        self._escribir("tu", texto)
        self.motor.preguntar(texto)

    def _revisar_respuestas(self):
        if self.saludo_pendiente and self.motor.listo.is_set():
            self.saludo_pendiente = False
            if not self.motor.historial and self.motor.salida.empty():
                self.estado.pensando = False
                aviso = self.motor.error or ("modo demo: respuestas fijas" if self.motor.demo else "")
                self._escribir("sistema", aviso or "Mochi está despierta. escríbele algo.")
        try:
            while True:
                respuesta = self.motor.salida.get_nowait()
                emocion, limpio = detect_emotion(respuesta)
                self.estado.respuesta(emocion, self._ahora())
                self._escribir("mochi", limpio)
        except queue.Empty:
            pass
        self.root.after(100, self._revisar_respuestas)

    def _pintar_barras(self):
        valores = {"Hambre": self.estado.hambre, "Ánimo": self.estado.animo,
                   "Energía": self.estado.energia}
        for nombre, c in self.barras.items():
            c.delete("all")
            w = max(c.winfo_width(), 2)
            v = valores[nombre]
            c.create_rectangle(1, 1, 1 + (w - 3) * v / 100, 9, fill=self.color, width=0)

    def _cuadro(self):
        ahora = self._ahora()
        self.estado.tick(ahora)
        cara = self.cara_forzada or self.estado.cara(ahora)
        lienzo = render(cara, ahora - self.t0)
        on, off = self.color, "#000000"
        filas = []
        for fila in lienzo.filas():
            filas.append("{" + " ".join(on if p else off for p in fila) + "}")
        self.pantalla_chica.put(" ".join(filas))
        self.pantalla_grande = self.pantalla_chica.zoom(self.escala)
        self.pantalla.configure(image=self.pantalla_grande)
        self._pintar_barras()
        modo = "demo" if self.motor.demo else "modelo"
        self.info.configure(text=f"{cara.lower()} · {modo}")
        self.root.after(80, self._cuadro)


def main(argv=None):
    p = argparse.ArgumentParser(description="Mochi con cara de pantalla OLED")
    p.add_argument("--checkpoint", default="checkpoints/best_model.pt")
    p.add_argument("--tokenizer", default="data/tokenizer.json")
    p.add_argument("--demo", action="store_true", help="sin modelo, con respuestas fijas")
    p.add_argument("--escala", type=int, default=3,
                   help="pixeles de pantalla por pixel OLED (3 = ventana chica, 5 = grande)")
    p.add_argument("--encima", action="store_true", help="ventana siempre encima de las demás")
    p.add_argument("--color", default="blanco", help="blanco, celeste, amarillo, verde o #rrggbb")
    args = p.parse_args(argv)

    import tkinter as tk

    root = tk.Tk()
    motor = Motor(args.checkpoint, args.tokenizer, demo=args.demo)
    VentanaOLED(root, motor, escala=args.escala, color=args.color, encima=args.encima)
    root.mainloop()


if __name__ == "__main__":
    main()
