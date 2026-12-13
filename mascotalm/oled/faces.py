"""Caras de Mochi para una pantalla OLED monocromo de 128x64.

Todo se dibuja con primitivas simples (elipses, curvas y polígonos) sobre un
lienzo de 1 bit, sin dependencias. Así las mismas caras sirven para la ventana
del PC (``mascotalm.gui_oled``) y para exportarlas como mapas de bits XBM y
mostrarlas en una placa con pantalla SSD1306 (``tools/export_faces.py``).

Uso::

    from mascotalm.oled.faces import render
    lienzo = render("FELIZ", t=1.3)   # t = segundos, para animar
    lienzo.get(10, 20)                # True si el pixel está encendido
"""

import math

ANCHO = 128
ALTO = 64

# Centro de cada ojo y de la boca en la cara base.
OJO_IZQ = (36, 27)
OJO_DER = (92, 27)
BOCA = (64, 47)


class Lienzo:
    """Mapa de bits de 1 bit, ANCHO x ALTO."""

    def __init__(self, ancho=ANCHO, alto=ALTO):
        self.ancho = ancho
        self.alto = alto
        self.pix = bytearray(ancho * alto)

    def set(self, x, y, on=True):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.ancho and 0 <= y < self.alto:
            self.pix[y * self.ancho + x] = 1 if on else 0

    def get(self, x, y):
        return bool(self.pix[y * self.ancho + x])

    def encendidos(self):
        return sum(self.pix)

    def filas(self):
        """Lista de filas, cada una una lista de 0/1."""
        a = self.ancho
        return [list(self.pix[y * a:(y + 1) * a]) for y in range(self.alto)]

    # ── primitivas ────────────────────────────────────────────────────────
    def elipse(self, cx, cy, rx, ry, on=True):
        """Elipse rellena (se prueban los centros de pixel, sin puntas sueltas)."""
        if rx <= 0 or ry <= 0:
            return
        for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
            dy = (y - cy) / ry
            if dy * dy >= 0.96:
                continue
            w = rx * math.sqrt(1 - dy * dy) - 0.3
            for x in range(int(math.ceil(cx - w)), int(math.floor(cx + w)) + 1):
                self.set(x, y, on)

    def anillo(self, cx, cy, rx, ry, grosor=2, on=True):
        """Contorno de elipse."""
        self.elipse(cx, cy, rx, ry, on)
        self.elipse(cx, cy, rx - grosor, ry - grosor, not on)

    def rect(self, x0, y0, x1, y1, on=True):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.set(x, y, on)

    def punto_grueso(self, x, y, r, on=True):
        if r <= 0.5:
            self.set(x, y, on)
        else:
            self.elipse(x, y, r, r, on)

    def linea(self, x0, y0, x1, y1, grosor=2, on=True):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(n + 1):
            k = i / n
            self.punto_grueso(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, grosor / 2, on)

    def curva(self, p0, p1, p2, grosor=2, on=True):
        """Curva de Bézier cuadrática de p0 a p2 con control p1."""
        n = 40
        for i in range(n + 1):
            k = i / n
            x = (1 - k) ** 2 * p0[0] + 2 * (1 - k) * k * p1[0] + k * k * p2[0]
            y = (1 - k) ** 2 * p0[1] + 2 * (1 - k) * k * p1[1] + k * k * p2[1]
            self.punto_grueso(x, y, grosor / 2, on)

    def poligono(self, puntos, on=True):
        """Polígono relleno (relleno por líneas de barrido)."""
        ys = [p[1] for p in puntos]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            yc = y + 0.5
            xs = []
            for (xa, ya), (xb, yb) in zip(puntos, puntos[1:] + puntos[:1]):
                if (ya <= yc < yb) or (yb <= yc < ya):
                    xs.append(xa + (yc - ya) * (xb - xa) / (yb - ya))
            xs.sort()
            for a, b in zip(xs[0::2], xs[1::2]):
                for x in range(int(math.ceil(a)), int(math.floor(b)) + 1):
                    self.set(x, y, on)

    def glifo(self, nombre, x, y, escala=1, on=True):
        """Dibuja un glifo de GLIFOS con su esquina superior izquierda en (x, y)."""
        for fy, fila in enumerate(GLIFOS[nombre]):
            for fx, c in enumerate(fila):
                if c == "#":
                    self.rect(x + fx * escala, y + fy * escala,
                              x + fx * escala + escala - 1, y + fy * escala + escala - 1, on)


GLIFOS = {
    "Z": ["#####", "...#.", "..#..", ".#...", "#####"],
    "?": [".###.", "#...#", "...#.", "..#..", ".....", "..#.."],
    "!": ["#", "#", "#", ".", "#"],
    "brillo": ["..#..", "..#..", "#####", "..#..", "..#.."],
}


# ── piezas de la cara ─────────────────────────────────────────────────────
def _parpadea(t, periodo=4.2, duracion=0.14):
    return (t % periodo) < duracion


def _ojos_ovalo(c, dy=0, rx=8, ry=9, mirada=(0, 0), parpadeo=False):
    for (ox, oy) in (OJO_IZQ, OJO_DER):
        x, y = ox + mirada[0], oy + dy + mirada[1]
        if parpadeo:
            c.linea(x - rx, y + 2, x + rx, y + 2, grosor=3)
        else:
            c.elipse(x, y, rx, ry)
            # brillo: un hueco pequeño arriba a la izquierda
            c.elipse(x - rx * 0.35, y - ry * 0.4, 2, 2, on=False)


def _ojos_felices(c, dy=0, ancho=9):
    """Ojos ^ ^ (arcos hacia arriba)."""
    for (ox, oy) in (OJO_IZQ, OJO_DER):
        y = oy + dy + 3
        c.curva((ox - ancho, y), (ox, y - 14), (ox + ancho, y), grosor=4)


def _ojos_cerrados(c, dy=0, ancho=9):
    """Ojos dormidos: arcos hacia abajo."""
    for (ox, oy) in (OJO_IZQ, OJO_DER):
        y = oy + dy
        c.curva((ox - ancho, y), (ox, y + 8), (ox + ancho, y), grosor=3)


def _sonrisa(c, dy=0, ancho=12, alto=8, grosor=3):
    x, y = BOCA
    c.curva((x - ancho, y + dy - alto / 2), (x, y + dy + alto), (x + ancho, y + dy - alto / 2), grosor)


def _puchero(c, dy=0, ancho=9, alto=6, grosor=3):
    x, y = BOCA
    c.curva((x - ancho, y + dy + alto / 2), (x, y + dy - alto), (x + ancho, y + dy + alto / 2), grosor)


def _boca_ondulada(c, dy=0, ancho=12, amp=2, fase=0.0):
    x0, y = BOCA[0] - ancho, BOCA[1] + dy
    prev = None
    for i in range(ancho * 2 + 1):
        p = (x0 + i, y + amp * math.sin(i * 0.9 + fase))
        if prev:
            c.linea(prev[0], prev[1], p[0], p[1], grosor=2)
        prev = p


def _corazon(c, cx, cy, s):
    """Corazón relleno de tamaño s (aprox. ancho total 2s)."""
    r = s * 0.52
    c.elipse(cx - s * 0.48, cy - s * 0.25, r, r)
    c.elipse(cx + s * 0.48, cy - s * 0.25, r, r)
    c.poligono([(cx - s, cy - s * 0.1), (cx + s, cy - s * 0.1), (cx, cy + s)])


def _gota(c, x, y, s=3):
    c.elipse(x, y, s, s)
    c.poligono([(x - s, y), (x + s, y), (x, y - s * 2.4)])


def _mejillas(c, dy=0):
    for (ox, oy) in (OJO_IZQ, OJO_DER):
        cx, cy = ox + (-6 if ox < 64 else 6), oy + dy + 14
        for x in range(cx - 7, cx + 8, 3):
            c.linea(x + 1, cy - 2, x - 1, cy + 2, grosor=1)


# ── caras ─────────────────────────────────────────────────────────────────
def _neutral(c, t, dy):
    # mira a los lados de vez en cuando
    fase = t % 9
    mx = -3 if 3 < fase < 4.5 else (3 if 6 < fase < 7.5 else 0)
    _ojos_ovalo(c, dy, mirada=(mx, 0), parpadeo=_parpadea(t))
    _sonrisa(c, dy, ancho=7, alto=4, grosor=2)


def _feliz(c, t, dy):
    _ojos_felices(c, dy)
    _sonrisa(c, dy, ancho=14, alto=10)


def _triste(c, t, dy):
    _ojos_ovalo(c, dy + 3, rx=7, ry=7, mirada=(0, 1), parpadeo=_parpadea(t, 5.0))
    for (ox, oy), s in ((OJO_IZQ, 1), (OJO_DER, -1)):
        y = oy + dy - 9
        c.linea(ox - 9 * s, y + 1, ox + 7 * s, y - 4, grosor=2)
    _puchero(c, dy + 2)
    # lágrima que cae del ojo izquierdo
    k = (t * 0.8) % 1.0
    _gota(c, OJO_IZQ[0] - 6, OJO_IZQ[1] + dy + 12 + k * 18, 2)


def _enojado(c, t, dy):
    tiembla = 1 if int(t * 12) % 2 else 0
    for (ox, oy), s in ((OJO_IZQ, 1), (OJO_DER, -1)):
        x, y = ox + tiembla, oy + dy + 2
        c.elipse(x, y, 8, 7)
        # ceja en diagonal que corta el ojo por arriba
        c.poligono([(x - 12 * s, y - 14), (x + 12 * s, y - 14),
                    (x + 12 * s, y - 2), (x - 12 * s, y - 9)], on=False)
        c.linea(x - 11 * s, y - 10, x + 10 * s, y - 3, grosor=3)
    _puchero(c, dy + 1, ancho=10, alto=3)


def _amor(c, t, dy):
    s = 9 + 1.5 * math.sin(t * 6)
    for (ox, oy) in (OJO_IZQ, OJO_DER):
        _corazon(c, ox, oy + dy, s)
    _sonrisa(c, dy, ancho=10, alto=7)


def _confundido(c, t, dy):
    ox, oy = OJO_IZQ
    c.elipse(ox, oy + dy, 8, 9)
    c.elipse(ox - 3, oy + dy - 4, 2, 2, on=False)
    ox, oy = OJO_DER
    c.linea(ox - 8, oy + dy + 1, ox + 8, oy + dy - 1, grosor=3)
    _boca_ondulada(c, dy, ancho=9, amp=1.5, fase=t * 3)
    sube = int((t * 2) % 2)
    c.glifo("?", 108, 2 - sube + dy, escala=2)


def _nervioso(c, t, dy):
    temblor = (int(t * 10) % 3) - 1
    _ojos_ovalo(c, dy, rx=5, ry=6, mirada=(temblor, 0), parpadeo=_parpadea(t, 1.6))
    _boca_ondulada(c, dy, ancho=11, amp=2.2, fase=t * 6)
    k = (t * 0.5) % 1.0
    _gota(c, 116, 12 + k * 16 + dy, 3)


def _emocionado(c, t, dy):
    for (ox, oy) in (OJO_IZQ, OJO_DER):
        c.elipse(ox, oy + dy, 9, 10)
        c.elipse(ox - 3, oy + dy - 4, 3, 3, on=False)
        c.elipse(ox + 3, oy + dy + 3, 1, 1, on=False)
    x, y = BOCA
    c.elipse(x, y + dy - 1, 10, 7)
    c.rect(x - 11, y + dy - 9, x + 11, y + dy - 2, on=False)
    destello = int(t * 3) % 2
    c.glifo("brillo", 6 if destello else 116, 4 + dy)
    c.glifo("brillo", 116 if destello else 6, 50 + dy)


def _avergonzado(c, t, dy):
    for (ox, oy) in (OJO_IZQ, OJO_DER):
        c.elipse(ox, oy + dy + 3, 7, 6)
        c.rect(ox - 8, oy + dy - 4, ox + 8, oy + dy + 1, on=False)
    _mejillas(c, dy)
    _boca_ondulada(c, dy, ancho=7, amp=1.2, fase=t * 2)


def _espiral(c, cx, cy, r, giro):
    prev = None
    n = 60
    for i in range(n + 1):
        k = i / n
        ang = giro + k * math.pi * 4
        p = (cx + math.cos(ang) * r * k, cy + math.sin(ang) * r * k)
        if prev:
            c.linea(prev[0], prev[1], p[0], p[1], grosor=2)
        prev = p


def _enfermo(c, t, dy):
    for (ox, oy) in (OJO_IZQ, OJO_DER):
        _espiral(c, ox, oy + dy, 9, -t * 3)
    _boca_ondulada(c, dy + 1, ancho=10, amp=1.5, fase=t * 2)
    k = (t * 0.4) % 1.0
    _gota(c, 14, 10 + k * 14 + dy, 3)


def _dormido(c, t, dy):
    respira = 1 if (t % 3) < 1.5 else 0
    _ojos_cerrados(c, dy + respira)
    x, y = BOCA
    c.anillo(x, y + dy + respira, 4 + respira, 3 + respira, grosor=2)
    for i in range(3):
        k = ((t * 0.35) + i / 3) % 1.0
        escala = 1 + int(k * 2)
        c.glifo("Z", 106 + k * 12, 18 - k * 18, escala=escala)


def _presumido(c, t, dy):
    for (ox, oy) in (OJO_IZQ, OJO_DER):
        c.elipse(ox, oy + dy + 2, 9, 8)
        c.rect(ox - 10, oy + dy - 7, ox + 10, oy + dy - 1, on=False)
        c.linea(ox - 10, oy + dy - 1, ox + 10, oy + dy - 1, grosor=2)
    x, y = BOCA
    c.curva((x - 10, y + dy), (x + 2, y + dy + 6), (x + 12, y + dy - 5), grosor=3)
    if int(t * 2) % 2:
        c.glifo("brillo", 112, 6 + dy)


def _guino(c, t, dy):
    ox, oy = OJO_IZQ
    c.elipse(ox, oy + dy, 8, 9)
    c.elipse(ox - 3, oy + dy - 4, 2, 2, on=False)
    ox, oy = OJO_DER
    c.curva((ox - 9, oy + dy + 3), (ox, oy + dy - 11), (ox + 9, oy + dy + 3), grosor=4)
    _sonrisa(c, dy, ancho=12, alto=8)


def _sorprendido(c, t, dy):
    for (ox, oy) in (OJO_IZQ, OJO_DER):
        c.anillo(ox, oy + dy, 11, 11, grosor=3)
        c.elipse(ox, oy + dy, 4, 4)
    x, y = BOCA
    c.anillo(x, y + dy + 2, 5, 6, grosor=2)
    if int(t * 4) % 2:
        c.glifo("!", 112, 6 + dy, escala=2)


def _cargando(c, t, dy):
    _ojos_ovalo(c, dy, rx=7, ry=8, mirada=(3, -3), parpadeo=_parpadea(t, 3.0))
    activos = int(t * 3) % 4
    for i in range(3):
        x = BOCA[0] - 10 + i * 10
        if i < activos:
            c.elipse(x, BOCA[1] + dy + 2, 2.5, 2.5)
        else:
            c.anillo(x, BOCA[1] + dy + 2, 2.5, 2.5, grosor=1)


CARAS = {
    "NEUTRAL": _neutral,
    "FELIZ": _feliz,
    "TRISTE": _triste,
    "ENOJADO": _enojado,
    "AMOR": _amor,
    "CONFUNDIDO": _confundido,
    "NERVIOSO": _nervioso,
    "EMOCIONADO": _emocionado,
    "AVERGONZADO": _avergonzado,
    "ENFERMO": _enfermo,
    "DORMIDO": _dormido,
    "PRESUMIDO": _presumido,
    "GUINO": _guino,
    "SORPRENDIDO": _sorprendido,
    "CARGANDO": _cargando,
}

# Cuánto rebota la cara (pixeles) según el ánimo.
_REBOTE = {"FELIZ": 2, "EMOCIONADO": 3, "AMOR": 1, "DORMIDO": 0, "ENFERMO": 0,
           "TRISTE": 0, "ENOJADO": 0}


def render(emocion, t=0.0):
    """Devuelve un Lienzo 128x64 con la cara de `emocion` en el instante `t` (s).

    Una emoción desconocida se dibuja como NEUTRAL.
    """
    emocion = (emocion or "NEUTRAL").upper()
    dibujar = CARAS.get(emocion, _neutral)
    amp = _REBOTE.get(emocion, 1)
    vel = 6 if emocion in ("FELIZ", "EMOCIONADO") else 2
    dy = round(amp * math.sin(t * vel)) if amp else 0
    c = Lienzo()
    dibujar(c, t, dy)
    return c


def to_xbm(lienzo):
    """Bytes en formato XBM (filas, bit menos significativo a la izquierda).

    Es el formato que espera ``u8g2.drawXBMP`` en Arduino: 128x64 -> 1024 bytes.
    """
    a = lienzo.ancho
    bytes_fila = (a + 7) // 8
    out = bytearray(bytes_fila * lienzo.alto)
    for y in range(lienzo.alto):
        for x in range(a):
            if lienzo.pix[y * a + x]:
                out[y * bytes_fila + x // 8] |= 1 << (x % 8)
    return bytes(out)
