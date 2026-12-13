---
language:
- es
license: mit
tags:
- virtual-pet
- tamagotchi
- conversational
- tiny-lm
- character
size_categories:
- 10K<n<100K
---

# Mascota Virtual — Dataset de conversación para MascotaLM

Dataset sintético de conversaciones con **Mochi**, una mascota virtual tipo Tamagotchi.

## Descripción

Mochi es una pequeña criatura digital que vive en una pantalla. Habla en frases cortas y minúsculas. Siente hambre, felicidad, energía, aburrimiento y cariño. No entiende muy bien las abstracciones humanas. Es dulce, un poco dramática y muy motivada por la comida.

## Tópicos cubiertos

| Categoría | Descripción |
|-----------|-------------|
| greeting | Saludos y bienvenidas |
| food / hungry | Alimentación y hambre |
| feeling | Estado emocional general |
| play / bored | Juego y aburrimiento |
| affection / praise / hug | Afecto y cariño |
| sad / happy / sick | Estados emocionales específicos |
| tired / night / morning | Ciclo de sueño |
| levelup | Evolución y crecimiento |
| ignore | Volver tras ausencia |
| confused | Conceptos humanos que no entiende |
| dream / memory | Sueños y recuerdos |
| adventure / future | Imaginación y metas |
| gift / care | Regalos y cuidado |
| friends / size / joke | Personalidad y humor |
| weather / music / colors | Mundo exterior |
| bye | Despedidas |

## Formato

Cada sample contiene:
- `text`: conversación completa en formato ChatML (`<|im_start|>user ... <|im_end|>`), de 1 a 3 turnos
- `category`: categoría temática

Los splits `train` y `test` no comparten ninguna conversación idéntica.

## Uso

```python
from datasets import load_dataset
ds = load_dataset("Brax055/Mascota_virtual")
```

## Estadísticas

- ~60,000 conversaciones generadas (60% multi-turno, 40% de un turno)
- ~3,000 conversaciones únicas en evaluación, excluidas de entrenamiento
- 33 categorías temáticas
- Generado con `mascotalm/generate_data.py` (composición de templates aleatorios); alrededor de 2 de cada 3 conversaciones son únicas
