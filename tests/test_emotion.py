import pytest

from mascotalm.emotion import detect_emotion


@pytest.mark.parametrize("texto, esperada", [
    ("hola! mis orejas se alegraron cuando te vi.", "FELIZ"),
    ("perfecta la comida. justo lo que necesitaba.", "FELIZ"),
    # Antes salían como FELIZ porque contienen "bien" o "me gusta"
    ("no me siento bien. mis orejas están raras.", "ENFERMO"),
    ("no me gusta eso.", "ENOJADO"),
    ("mis patitas dicen que no estoy bien.", "TRISTE"),
    ("nunca estoy feliz cuando te vas.", "TRISTE"),
    ("estoy un poco triste. mis patitas lo notan.", "TRISTE"),
    ("no sé qué es eso de los impuestos. ¿es comida?", "CONFUNDIDO"),
    ("tengo mucho sueño. mis orejas piden descanso.", "DORMIDO"),
    ("te quiero casi tanto como a los churros. casi.", "AMOR"),
    ("gracias. mis mejillas se ruborizan.", "AVERGONZADO"),
    ("estoy enferma. mis patitas se quejan.", "ENFERMO"),
    ("tengo una sorpresa para ti", "SORPRENDIDO"),
    ("¿exploramos? mis patitas están listas para explorar.", "EMOCIONADO"),
    ("hmm.", "NEUTRAL"),
])
def test_detecta_emocion(texto, esperada):
    emocion, limpio = detect_emotion(texto)
    assert emocion == esperada
    assert limpio == texto


def test_etiqueta_explicita():
    assert detect_emotion("[TRISTE] hoy no comí") == ("TRISTE", "hoy no comí")
    assert detect_emotion("[sorpendido] wow") == ("SORPRENDIDO", "wow")
    assert detect_emotion("[INVENTADA] hola") == ("NEUTRAL", "hola")
