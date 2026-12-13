"""Estado de Mochi como mascota: hambre, ánimo, energía y qué cara mostrar.

No depende de la interfaz, así que se puede probar sin ventana.
"""

from dataclasses import dataclass, field

# Mensajes que mandan los botones al modelo (el modelo fue entrenado con frases así).
ACCIONES = {
    "comida": "aquí tienes comida",
    "jugar": "juguemos un rato",
    "mimos": "te quiero mochi",
    "dormir": "buenas noches mochi",
}

DURACION_EMOCION = 8.0   # segundos que se muestra la emoción de una respuesta
SIESTA_SI_INACTIVO = 120.0


def _limitar(v):
    return max(0.0, min(100.0, v))


@dataclass
class EstadoMochi:
    hambre: float = 30.0     # 0 = llena, 100 = muerta de hambre
    animo: float = 70.0      # 0 = triste, 100 = feliz
    energia: float = 80.0    # 0 = agotada, 100 = descansada
    durmiendo: bool = False
    pensando: bool = False
    emocion: str = "NEUTRAL"
    emocion_desde: float = -1e9
    ultima_interaccion: float = 0.0
    _ultimo_tick: float = field(default=0.0, repr=False)

    # ── tiempo ────────────────────────────────────────────────────────────
    def tick(self, ahora):
        """Avanza las necesidades según los segundos pasados desde el último tick."""
        dt = max(0.0, ahora - self._ultimo_tick) if self._ultimo_tick else 0.0
        self._ultimo_tick = ahora
        minutos = dt / 60.0
        self.hambre = _limitar(self.hambre + 3.0 * minutos)
        if self.durmiendo:
            self.energia = _limitar(self.energia + 12.0 * minutos)
            if self.energia >= 100:
                self.durmiendo = False
        else:
            self.energia = _limitar(self.energia - 1.5 * minutos)
        penalidad = 2.0 if self.hambre > 70 else 0.5
        self.animo = _limitar(self.animo - penalidad * minutos)

    # ── eventos ───────────────────────────────────────────────────────────
    def accion(self, nombre, ahora):
        """Aplica un botón. Devuelve el mensaje que se le manda al modelo."""
        self.ultima_interaccion = ahora
        if nombre == "comida":
            self.hambre = _limitar(self.hambre - 35)
            self.animo = _limitar(self.animo + 5)
            self.durmiendo = False
        elif nombre == "jugar":
            self.animo = _limitar(self.animo + 20)
            self.energia = _limitar(self.energia - 10)
            self.hambre = _limitar(self.hambre + 5)
            self.durmiendo = False
        elif nombre == "mimos":
            self.animo = _limitar(self.animo + 12)
            self.durmiendo = False
        elif nombre == "dormir":
            self.durmiendo = True
        else:
            raise ValueError(f"acción desconocida: {nombre}")
        return ACCIONES[nombre]

    def mensaje(self, ahora):
        """El usuario escribió algo: Mochi despierta y empieza a pensar."""
        self.ultima_interaccion = ahora
        if self.durmiendo:
            self.durmiendo = False
        self.animo = _limitar(self.animo + 2)

    def respuesta(self, emocion, ahora):
        """Llegó la respuesta del modelo con su emoción detectada."""
        self.pensando = False
        self.emocion = emocion
        self.emocion_desde = ahora
        if emocion == "DORMIDO" and self.energia < 60:
            self.durmiendo = True

    # ── cara ──────────────────────────────────────────────────────────────
    def cara(self, ahora):
        """Qué cara mostrar ahora."""
        if self.pensando:
            return "CARGANDO"
        if ahora - self.emocion_desde < DURACION_EMOCION:
            return self.emocion
        if self.durmiendo:
            return "DORMIDO"
        if self.energia < 15:
            return "DORMIDO"
        if self.hambre > 80:
            return "TRISTE"
        if self.animo < 25:
            return "TRISTE"
        if ahora - self.ultima_interaccion > SIESTA_SI_INACTIVO:
            return "DORMIDO"
        if self.animo > 85:
            return "FELIZ"
        return "NEUTRAL"
