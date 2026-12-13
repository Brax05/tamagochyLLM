import json

import pytest
import torch

from mascotalm.config import MascotaConfig
from mascotalm.inference import MascotaInference, config_from_dict
from mascotalm.model import MascotaLM


def test_config_formato_entrenamiento():
    cfg = config_from_dict({"d_model": 64, "n_layers": 2, "max_seq_len": 256, "otra_cosa": 1})
    assert (cfg.d_model, cfg.n_layers, cfg.max_seq_len) == (64, 2, 256)


def test_config_formato_huggingface():
    cfg = config_from_dict({
        "model_type": "mascotalm", "vocab_size": 4096,
        "max_position_embeddings": 256, "hidden_size": 384,
        "num_hidden_layers": 6, "num_attention_heads": 6,
        "intermediate_size": 768, "eos_token_id": 2,
    })
    assert cfg == MascotaConfig(vocab_size=4096, max_seq_len=256, d_model=384,
                                n_layers=6, n_heads=6, ffn_hidden=768, eos_id=2)


def _guardar_modelo(tmp_path, tiny_config, formato):
    torch.manual_seed(0)
    model = MascotaLM(tiny_config)
    ckpt_dir = tmp_path / formato
    ckpt_dir.mkdir()
    ckpt = ckpt_dir / "best_model.pt"
    if formato == "entrenamiento":
        torch.save({"model_state_dict": model.state_dict(), "config": vars(tiny_config)}, ckpt)
        (ckpt_dir / "config.json").write_text(json.dumps({"model": vars(tiny_config)}))
    else:  # lo que publica tools/export_model.py en HuggingFace
        torch.save(model.state_dict(), ckpt)
        c = tiny_config
        (ckpt_dir / "config.json").write_text(json.dumps({
            "vocab_size": c.vocab_size, "max_position_embeddings": c.max_seq_len,
            "hidden_size": c.d_model, "num_hidden_layers": c.n_layers,
            "num_attention_heads": c.n_heads, "intermediate_size": c.ffn_hidden,
        }))
    return ckpt


@pytest.mark.parametrize("formato", ["entrenamiento", "huggingface"])
def test_carga_y_responde(tmp_path, small_data, tiny_config, formato):
    ckpt = _guardar_modelo(tmp_path, tiny_config, formato)
    engine = MascotaInference(str(ckpt), str(small_data / "tokenizer.json"))
    assert engine.config.max_seq_len == tiny_config.max_seq_len
    r = engine.chat_completion([{"role": "user", "content": "hola mochi"}], max_tokens=10)
    msg = r["choices"][0]["message"]
    assert msg["role"] == "assistant"
    assert "<|im_start|>" not in msg["content"] and "<|im_end|>" not in msg["content"]


def test_formato_del_prompt():
    engine = MascotaInference.__new__(MascotaInference)
    prompt = engine._format_prompt([
        {"role": "system", "content": "se ignora"},
        {"role": "user", "content": "hola"},
        {"role": "assistant", "content": "hola. te estaba esperando."},
        {"role": "user", "content": "¿tienes hambre?"},
    ])
    assert prompt == (
        "<|im_start|>user\nhola<|im_end|>\n"
        "<|im_start|>assistant\nhola. te estaba esperando.<|im_end|>\n"
        "<|im_start|>user\n¿tienes hambre?<|im_end|>\n"
        "<|im_start|>assistant\n"
    )
