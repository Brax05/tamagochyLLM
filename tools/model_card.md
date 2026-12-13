---
language:
- es
license: mit
tags:
- virtual-pet
- tamagotchi
- tiny-lm
- from-scratch
pipeline_tag: text-generation
---

# MascotaLM (Mochi) — modelo de 9M parámetros

Un LLM de ~9M parámetros entrenado desde cero que habla como **Mochi**, una mascota virtual tipo Tamagotchi, en español latinoamericano neutro.

```text
Tú>    hola mochi
Mochi> hola. te estaba esperando.
Tú>    ¿tienes hambre?
Mochi> hambre. es mi estado natural pero hoy está peor.
```

## Arquitectura

| | |
|---|---|
| **Parámetros** | 8.8M |
| **Tipo** | Transformer vanilla (desde cero) |
| **Capas** | 6 |
| **Dimensión hidden** | 384 |
| **Cabezas** | 6 |
| **FFN** | 768 (ReLU) |
| **Vocabulario** | hasta 4.096 (BPE byte-level) |
| **Contexto máximo** | 256 tokens |
| **Normalización** | LayerNorm |
| **Posición** | Embeddings aprendidos |
| **LM head** | Atado a los embeddings |

## Entrenamiento

- **Datos:** 60K conversaciones sintéticas (60% multi-turno) en 33 tópicos — dataset `Brax055/Mascota_virtual`
- **Pasos:** 20.000, AdamW con LR coseno
- **Hardware:** GPU T4
- Sin system prompt: la personalidad está en los pesos

## Uso

```python
from mascotalm.inference import MascotaInference

engine = MascotaInference("checkpoints/best_model.pt", "data/tokenizer.json")
r = engine.chat_completion([{"role": "user", "content": "hola mochi"}])
print(r["choices"][0]["message"]["content"])
```

`python -m mascotalm download` baja `pytorch_model.bin`, `config.json` y `tokenizer.json` de este repo.

## Créditos

Basado en [GuppyLM](https://github.com/arman-bd/guppylm) de arman-bd, adaptado a español, multi-turno y a la personalidad de Mochi.

## Licencia

MIT
