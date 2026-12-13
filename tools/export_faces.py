"""Exporta las caras de Mochi como mapas de bits para una placa con OLED 128x64.

Genera un header de C con un arreglo de cuadros por emoción, en el formato que
usa ``u8g2.drawXBMP(0, 0, 128, 64, cuadro)`` (Arduino / ESP32 + SSD1306).

    python tools/export_faces.py --fps 8 --segundos 2 --salida mochi_faces.h
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from mascotalm.oled import ALTO, ANCHO, CARAS, render, to_xbm  # noqa: E402


def generar_header(fps=8, segundos=2.0, emociones=None):
    emociones = list(emociones or CARAS)
    n = max(1, int(round(fps * segundos)))
    lineas = [
        "// Caras de Mochi generadas por tools/export_faces.py. No editar a mano.",
        f"// {ANCHO}x{ALTO}, formato XBM, {n} cuadros por emocion a {fps} fps.",
        "#pragma once",
        "#include <Arduino.h>",
        "",
        f"#define MOCHI_ANCHO {ANCHO}",
        f"#define MOCHI_ALTO {ALTO}",
        f"#define MOCHI_CUADROS {n}",
        f"#define MOCHI_FPS {fps}",
        f"#define MOCHI_EMOCIONES {len(emociones)}",
        "",
    ]
    for emo in emociones:
        for i in range(n):
            datos = to_xbm(render(emo, i / fps))
            hexa = ", ".join(f"0x{b:02x}" for b in datos)
            lineas.append(f"static const unsigned char mochi_{emo.lower()}_{i}[] PROGMEM = {{{hexa}}};")
        refs = ", ".join(f"mochi_{emo.lower()}_{i}" for i in range(n))
        lineas.append(f"static const unsigned char* const mochi_{emo.lower()}[] = {{{refs}}};")
        lineas.append("")
    nombres = ", ".join(f'"{e}"' for e in emociones)
    tablas = ", ".join(f"mochi_{e.lower()}" for e in emociones)
    lineas.append(f"static const char* const MOCHI_NOMBRES[] = {{{nombres}}};")
    lineas.append(f"static const unsigned char* const* const MOCHI_CARAS[] = {{{tablas}}};")
    return "\n".join(lineas) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--fps", type=int, default=8)
    p.add_argument("--segundos", type=float, default=2.0)
    p.add_argument("--salida", default="mochi_faces.h")
    args = p.parse_args()
    texto = generar_header(args.fps, args.segundos)
    with open(args.salida, "w", encoding="utf-8") as f:
        f.write(texto)
    print(f"Escrito {args.salida} ({len(texto) / 1024:.0f} KB de texto)")


if __name__ == "__main__":
    main()
