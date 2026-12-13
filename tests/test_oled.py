import importlib
import os
import sys

from mascotalm.emotion import EMOCIONES
from mascotalm.oled import ALTO, ANCHO, CARAS, Lienzo, render, to_xbm
from mascotalm.oled.estado import ACCIONES, DURACION_EMOCION, EstadoMochi


def test_hay_cara_para_cada_emocion():
    assert set(CARAS) == set(EMOCIONES)


def test_cada_cara_dibuja_algo_y_cabe_en_la_pantalla():
    for emo in CARAS:
        for t in (0.0, 0.5, 1.7, 3.3):
            c = render(emo, t)
            assert (c.ancho, c.alto) == (ANCHO, ALTO)
            assert 40 < c.encendidos() < ANCHO * ALTO // 3, emo


def test_caras_distintas_entre_si():
    vistas = {bytes(render(emo, 0.7).pix) for emo in CARAS}
    assert len(vistas) == len(CARAS)


def test_emocion_desconocida_es_neutral():
    assert render("NO_EXISTE", 1.0).pix == render("NEUTRAL", 1.0).pix
    assert render(None, 1.0).pix == render("NEUTRAL", 1.0).pix


def test_parpadeo_y_animacion():
    abierto = render("NEUTRAL", 1.0)
    cerrado = render("NEUTRAL", 4.25)  # dentro del parpadeo
    assert abierto.pix != cerrado.pix
    assert render("DORMIDO", 0.2).pix != render("DORMIDO", 1.4).pix


def test_xbm_formato_u8g2():
    c = Lienzo()
    c.set(0, 0)
    c.set(9, 0)
    c.set(127, 63)
    datos = to_xbm(c)
    assert len(datos) == 1024
    assert datos[0] == 0b00000001          # x=0 es el bit menos significativo
    assert datos[1] == 0b00000010          # x=9 -> byte 1, bit 1
    assert datos[-1] == 0b10000000         # x=127 -> último bit de la última fila


def test_export_faces_header():
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
    export_faces = importlib.import_module("export_faces")
    texto = export_faces.generar_header(fps=2, segundos=1, emociones=["FELIZ", "TRISTE"])
    assert "#define MOCHI_CUADROS 2" in texto
    assert "mochi_feliz_1[] PROGMEM" in texto
    assert 'MOCHI_NOMBRES[] = {"FELIZ", "TRISTE"}' in texto


def test_estado_necesidades_y_acciones():
    e = EstadoMochi(hambre=50, animo=50, energia=50)
    e.tick(100.0)
    e.tick(160.0)                          # pasa un minuto
    assert e.hambre > 50 and e.energia < 50
    assert e.accion("comida", 160.0) == ACCIONES["comida"]
    assert e.hambre < 50
    e.accion("dormir", 170.0)
    assert e.durmiendo and e.cara(171.0) == "DORMIDO"
    e.mensaje(172.0)
    assert not e.durmiendo


def test_estado_cara_segun_respuesta():
    e = EstadoMochi()
    e.tick(10.0)
    e.ultima_interaccion = 10.0
    e.pensando = True
    assert e.cara(10.0) == "CARGANDO"
    e.respuesta("AMOR", 11.0)
    assert e.cara(12.0) == "AMOR"
    assert e.cara(11.0 + DURACION_EMOCION + 1) == "NEUTRAL"
    e.hambre = 95
    assert e.cara(11.0 + DURACION_EMOCION + 1) == "TRISTE"


def test_gui_se_importa_sin_ventana_y_modo_demo_responde():
    from mascotalm.gui_oled import Motor
    m = Motor("no/existe.pt", "no/existe.json", demo=True)
    m.preguntar("hola")
    respuesta = m.salida.get(timeout=5)
    assert isinstance(respuesta, str) and respuesta
