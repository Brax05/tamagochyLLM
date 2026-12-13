<p align="center">
  <img src="assets/dog.png" alt="MascotaLM" width="400"/>
</p>

<h1 align="center">MascotaLM — Mochi</h1>
<p align="center"><em>Un LLM de ~9M parámetros que habla como una mascota virtual tipo Tamagotchi.</em></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green" alt="License"/></a>
  <a href="https://github.com/Brax05/tamagochyLLM/actions/workflows/tests.yml"><img src="https://github.com/Brax05/tamagochyLLM/actions/workflows/tests.yml/badge.svg" alt="Tests"/></a>
  <br/>
  <a href="https://colab.research.google.com/github/Brax05/tamagochyLLM/blob/main/train_mascotalm.ipynb"><img src="https://img.shields.io/badge/Entrenar_en-Colab-F9AB00?logo=googlecolab" alt="Train"/></a>
</p>

---

> **Este proyecto existe para demostrar que entrenar tu propio modelo de lenguaje no es magia.**
> Sin doctorado. Sin cluster de GPUs. Un notebook de Colab, unos minutos, y tienes un LLM funcionando que construiste desde cero — generación de datos, tokenizer, arquitectura, loop de entrenamiento e inferencia. Si puedes correr un notebook, puedes entrenar un modelo de lenguaje.
>
> No va a producir un modelo de mil millones de parámetros que escriba ensayos. Pero te va a mostrar exactamente cómo funciona cada pieza — desde texto crudo hasta pesos entrenados hasta output generado.
```text
---
Tú>     hola mochi
Mochi>  hola! estaba pensando en pizza y apareciste. qué bueno que estás aquí.
Tú>     ¿tienes hambre?
Mochi>  tengo MUCHA hambre. necesito chocolate ya.
Tú>     aquí tienes pastel
Mochi>  perfecta la comida. justo lo que necesitaba.
Tú>     ¿qué soñaste?
Mochi>  soñé contigo. y con tacos. las dos mejores cosas.
Tú>     cuéntame un chiste
Mochi>  ¿cómo se llama una mascota con hambre? yo.
Tú>     te quiero mochi
Mochi>  te quiero casi tanto como a los churros. casi.
Tú>     buenas noches
Mochi>  buenas noches. mañana quiero hot cakes de desayuno. avisado.

---
```
## ¿Qué es MascotaLM?

MascotaLM es un modelo de lenguaje pequeño que simula ser una mascota virtual llamada Mochi. Habla en frases cortas y minúsculas sobre comida, juegos, cariño y su mundo digital. No entiende conceptos humanos complejos como impuestos, el trabajo o las redes sociales — y no lo intenta.

Está entrenado desde cero en 60K conversaciones sintéticas en español latinoamericano neutro, con conversaciones de hasta 3 turnos para mantener coherencia de contexto.

---

## Arquitectura

| | |
|---|---|
| **Parámetros** | 8.8M |
| **Capas** | 6 |
| **Dimensión hidden** | 384 |
| **Cabezas de atención** | 6 |
| **FFN** | 768 (ReLU) |
| **Vocabulario** | hasta 4,096 (BPE byte-level; con este dataset aprende ~2,200 tokens) |
| **Contexto máximo** | 256 tokens |
| **Normalización** | LayerNorm |
| **Posición** | Embeddings aprendidos |
| **LM head** | Weight-tied con embeddings |

Transformer vanilla. Sin GQA, sin RoPE, sin SwiGLU. Lo más simple posible.

---

## Personalidad de Mochi

- Habla en frases cortas y minúsculas
- Español latinoamericano neutro
- Muy motivada por la comida
- Dulce y un poco dramática
- Siente hambre, felicidad, aburrimiento y cariño
- No entiende conceptos humanos complejos
- Guarda contexto de los últimos 4 mensajes

**Tópicos (43 categorías en el dataset), entre ellos:** saludos, sentimiento, comida, hambre, jugar, aburrida, despedida, identidad, elogios, abrazos, tristeza, alegría, confusión con cosas humanas, noche, mañana, enferma, cansada, nivel/evolución, cariño, regreso tras ausencia, sueños, clima, curiosidad, aventura, regalos, cuidado, futuro, memoria, amigos, colores, música, tamaño, chistes.

---

## Inicio rápido

### Entrenar desde cero en Colab

[![Open in Colab](https://img.shields.io/badge/Entrenar_en-Colab-F9AB00?logo=googlecolab)](https://colab.research.google.com/github/Brax05/tamagochyLLM/blob/main/train_mascotalm.ipynb)

1. Selecciona runtime **T4 GPU**
2. **Ejecuta todas las celdas**: clona este repo, genera el dataset, entrena el tokenizer y el modelo, y lo prueba
3. Descarga el modelo al terminar (o súbelo a Hugging Face con `tools/export_model.py`)

### Ejecutar localmente

```bash
pip install -r requirements.txt
pip install -e .

python -m mascotalm prepare   # genera 60K samples + tokenizer (~1 min)
python -m mascotalm train     # entrena 20.000 pasos (config en mascotalm/config.py)
python -m mascotalm chat      # habla con Mochi (si no hay checkpoint local, baja Brax055/mascotalm-9M)
```

### Interfaz con cara OLED

```bash
python -m mascotalm gui            # ventana chica: cara OLED 128x64 + chat, conectada al modelo
python -m mascotalm gui --demo     # sin modelo, con respuestas fijas
python -m mascotalm gui --encima   # siempre encima de las demás ventanas
python -m mascotalm gui --escala 5 # pantalla más grande
```

La cara cambia según la emoción que se detecta en cada respuesta. Debajo está el historial del chat (Enter envía, flecha arriba repite el último mensaje), barras de hambre, ánimo y energía, y botones para dar comida, jugar, dar mimos o dormir. Doble clic en la pantalla oculta todo y deja solo la cara. Usa solo `tkinter` (viene con Python; en Linux puede hacer falta `sudo apt install python3-tk`).

Las mismas caras se pueden exportar para una placa ESP32 con pantalla SSD1306 de 128x64:

```bash
python tools/export_faces.py --salida mochi_faces.h   # arreglos XBM para u8g2.drawXBMP
```

### Tests

```bash
pip install pytest
pytest -q
```

Los tests generan un dataset chico, entrenan el tokenizer y prueban el modelo, la inferencia y el detector de emociones. Corren solos en GitHub Actions en cada push y PR.

---

## Dataset

60,000 conversaciones sintéticas generadas localmente con `mascotalm/generate_data.py`.

| | |
|---|---|
| Samples | 60,000 generados → ~55K train / 3K eval (eval sin textos repetidos en train) |
| Formato | `{"text": "...", "category": "..."}` |
| Categorías | 43 |
| Estructura | 60% multi-turno (2-3 turnos), 40% single-turno |
| Generación | Composición de templates con componentes aleatorios |
| Unicidad | ~66% de textos únicos (los repetidos quedan solo en train) |

---

##  Estructura del proyecto

```text
tamagochyLLM/
├── mascotalm/
│   ├── config.py          # Hiperparámetros (MascotaConfig, TrainConfig)
│   ├── model.py           # Arquitectura Transformer (MascotaLM)
│   ├── dataset.py         # Carga de datos y batching
│   ├── train.py           # Loop de entrenamiento
│   ├── inference.py       # Chat (carga checkpoints propios y formato Hugging Face)
│   ├── emotion.py         # Detecta la emoción de una respuesta (para las interfaces)
│   ├── gui_oled.py        # Ventana con cara OLED: python -m mascotalm gui
│   ├── oled/              # Caras 128x64 por emoción y estado de la mascota
│   ├── generate_data.py   # Generador del dataset sintético (split train/eval sin fugas)
│   ├── prepare_data.py    # Datos + tokenizer BPE
│   └── __main__.py        # CLI: python -m mascotalm [prepare|train|chat]
├── tools/
│   ├── export_dataset.py  # Subida del dataset a Hugging Face
│   ├── export_model.py    # Subida de pesos a Hugging Face
│   ├── export_onnx.py     # Exportación a ONNX cuantizado (uint8)
│   ├── export_faces.py    # Caras OLED como header de C para ESP32 + SSD1306
│   └── smoke_chat.py      # Prueba rápida del checkpoint con frases fijas
├── tests/                 # Tests con pytest
├── train_mascotalm.ipynb  # Notebook para entrenar en Google Colab
├── GUIA.md                # Guía técnica: qué tocar para cambiar a Mochi
├── requirements.txt
└── setup.py
```

## Interfaces

`python -m mascotalm gui` abre la interfaz con cara OLED (inspirada en el estilo minimalista de [esp32s3_oled_dasai_mochi](https://github.com/upiir/esp32s3_oled_dasai_mochi); las caras son dibujos propios).

Las otras interfaces gráficas siguen en ramas aparte:

- `test_ui_Cris`: gato pixel art (tkinter + pygame) con animaciones por emoción
- `matias-ui`: cerdito estilo pantalla OLED (tkinter)
- `test_interfaz`: terminal ASCII (tkinter)

Pueden usar `mascotalm.emotion.detect_emotion(respuesta)` para elegir la animación.

---

## Decisiones de diseño

**¿Por qué multi-turno?** A diferencia del proyecto original que usaba single-turn, Mochi entrena con conversaciones de 2-3 turnos donde el tercer turno referencia lo anterior. Esto le da coherencia de contexto dentro de una conversación corta.

**¿Por qué contexto limitado a 4 mensajes?** Con `max_seq_len=256` y un modelo de 9M params, pasar más de 4 mensajes degrada la calidad. Mochi recuerda lo suficiente para ser coherente sin perder el hilo.

**¿Por qué transformer vanilla?** GQA, SwiGLU, RoPE añaden complejidad que no ayuda a 9M params. Atención estándar + ReLU FFN + LayerNorm produce la misma calidad con código más simple.

**¿Por qué datos sintéticos?** Una mascota con personalidad consistente necesita datos consistentes. La composición de templates con componentes aleatorios (30 comidas, 20 actividades, 8 partes del cuerpo) genera ~66% de textos únicos. Para que la evaluación sea honesta, ningún texto de eval aparece en train.

**¿Por qué español latinoamericano neutro?** Para que Mochi sea accesible en toda Latinoamérica sin regionalismos que confundan al modelo.

---

## Archivos clave para modificar

- **Agregar tópicos o respuestas** → `mascotalm/generate_data.py`
- **Cambiar tamaño del modelo o pasos de entrenamiento** → `mascotalm/config.py`
- **Cambiar temperatura o contexto del chat** → `mascotalm/inference.py`
- **Cambiar cómo se tokeniza** → `mascotalm/prepare_data.py`

---

## Créditos

MascotaLM parte de [GuppyLM](https://github.com/arman-bd/guppylm) (arman-bd): la arquitectura, el loop de entrenamiento y las herramientas de exportación se adaptaron de ese proyecto.

## Licencia

[MIT](LICENSE)
