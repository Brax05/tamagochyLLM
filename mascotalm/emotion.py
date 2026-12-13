"""Detección de emociones en las respuestas de Mochi.

Mochi no genera etiquetas de emoción, así que las interfaces las deducen del
texto. Reglas, en orden:

1. Si la respuesta empieza con una etiqueta como ``[FELIZ]``, se usa esa.
2. Se revisan las emociones en orden de prioridad (las más específicas
   primero) y gana la primera que tenga una frase o raíz en el texto.
3. Una palabra positiva negada ("no me siento bien", "no me gusta") no
   cuenta como positiva: se trata como triste.
"""

import re

EMOCIONES = (
    "FELIZ", "TRISTE", "ENOJADO", "NEUTRAL", "CARGANDO", "AMOR", "CONFUNDIDO",
    "NERVIOSO", "EMOCIONADO", "AVERGONZADO", "ENFERMO", "DORMIDO",
    "PRESUMIDO", "GUINO", "SORPRENDIDO",
)

# Orden = prioridad. Las frases (con espacio) se buscan completas; las raíces
# (una palabra) se buscan como inicio de palabra.
REGLAS = [
    ("ENOJADO", ["no me gusta", "molest", "enojad", "fastidi", "harta", "harto",
                 "basta", "irritad", "furios"]),
    ("ENFERMO", ["no me siento bien", "me siento mal", "enferm", "me duele",
                 "cuidados intensivos", "fiebre"]),
    ("CONFUNDIDO", ["no sé", "no entiendo", "no tengo idea", "qué es eso",
                    "es comida?", "complicad", "confundid", "cosa de humanos"]),
    ("DORMIDO", ["sueño", "dormir", "duerm", "buenas noches", "bostez",
                 "siesta", "descans"]),
    ("TRISTE", ["triste", "tristeza", "llor", "soledad", "me extrañaste",
                "te extrañé", "necesito un mimo", "caídas", "pesad"]),
    ("AVERGONZADO", ["ruboriz", "tímida", "tímido", "vergüenza", "no aguantan tanta ternura"]),
    ("AMOR", ["te quiero", "te adoro", "cariño", "abrazo", "amor", "mi favorit",
              "corazón"]),
    ("SORPRENDIDO", ["sorpresa", "wow", "en serio?", "no puede ser"]),
    ("EMOCIONADO", ["emocion", "vibrand", "saltito", "aventura", "explorar",
                    "juguemos", "listas"]),
    ("NERVIOSO", ["nervios", "ansios", "inquiet"]),
    ("PRESUMIDO", ["adorable", "ya lo sabía", "soy la mejor"]),
    ("FELIZ", ["alegr", "feliz", "encanta", "genial", "perfect", "divertid",
               "contenta", "contento", "me gusta", "bien", "delicios", "rico",
               "lindo", "linda", "gracias"]),
]

# Emociones positivas: si su palabra está negada, la respuesta cuenta como triste.
POSITIVAS = {"FELIZ", "AMOR", "EMOCIONADO"}
NEGACIONES = {"no", "nunca", "ni", "tampoco", "nada"}

_TAG_RE = re.compile(r"^\s*\[(\w+)\]\s*", re.IGNORECASE)
_WORD_RE = re.compile(r"\w+")


def _buscar(texto, clave):
    """Devuelve la posición (en caracteres) donde aparece la clave, o -1."""
    if " " in clave or not clave.isalpha():
        patron = r"(?<!\w)" + re.escape(clave)
    else:
        patron = r"\b" + re.escape(clave)
    m = re.search(patron, texto)
    return m.start() if m else -1


def _negada(texto, pos, ventana=3):
    """True si alguna de las `ventana` palabras anteriores a `pos` es una negación."""
    previas = _WORD_RE.findall(texto[:pos])[-ventana:]
    return any(p in NEGACIONES for p in previas)


def detect_emotion(text):
    """Devuelve ``(emocion, texto_limpio)`` para una respuesta de Mochi."""
    m = _TAG_RE.match(text)
    if m:
        tag = m.group(1).upper()
        if tag == "SORPENDIDO":  # typo heredado de versiones anteriores
            tag = "SORPRENDIDO"
        clean = text[m.end():].strip()
        return (tag if tag in EMOCIONES else "NEUTRAL"), clean

    lower = text.lower()
    for emocion, claves in REGLAS:
        for clave in claves:
            pos = _buscar(lower, clave)
            if pos < 0:
                continue
            if emocion in POSITIVAS and " " not in clave and _negada(lower, pos):
                return "TRISTE", text
            return emocion, text

    return "NEUTRAL", text
