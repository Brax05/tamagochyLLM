import torch

from mascotalm.model import MascotaLM


def test_forma_de_la_salida(tiny_config):
    model = MascotaLM(tiny_config)
    x = torch.randint(3, tiny_config.vocab_size, (2, 10))
    logits, loss = model(x, x)
    assert logits.shape == (2, 10, tiny_config.vocab_size)
    assert loss.ndim == 0 and torch.isfinite(loss)


def test_pesos_atados(tiny_config):
    model = MascotaLM(tiny_config)
    assert model.lm_head.weight.data_ptr() == model.tok_emb.weight.data_ptr()


def test_mascara_causal(tiny_config):
    """Cambiar tokens futuros no puede cambiar las predicciones del pasado."""
    torch.manual_seed(0)
    model = MascotaLM(tiny_config).eval()
    x = torch.randint(3, tiny_config.vocab_size, (1, 12))
    y = x.clone()
    y[0, 8:] = torch.randint(3, tiny_config.vocab_size, (4,))
    with torch.no_grad():
        a, _ = model(x)
        b, _ = model(y)
    assert torch.allclose(a[0, :8], b[0, :8], atol=1e-5)


def test_loss_ignora_padding(tiny_config):
    torch.manual_seed(0)
    model = MascotaLM(tiny_config).eval()
    x = torch.randint(3, tiny_config.vocab_size, (1, 6))
    y = torch.randint(3, tiny_config.vocab_size, (1, 6))
    pad = torch.zeros((1, 3), dtype=torch.long)
    with torch.no_grad():
        _, l1 = model(x, y)
        _, l2 = model(torch.cat([x, pad], 1), torch.cat([y, pad], 1))
    assert torch.allclose(l1, l2, atol=1e-5)


def test_generate_para_en_eos(tiny_config, monkeypatch):
    model = MascotaLM(tiny_config)

    def siempre_eos(idx, targets=None):
        logits = torch.full((idx.shape[0], idx.shape[1], tiny_config.vocab_size), -10.0)
        logits[..., tiny_config.eos_id] = 10.0
        return logits, None

    monkeypatch.setattr(model, "forward", siempre_eos)
    x = torch.tensor([[1, 5, 6]])
    out, _ = model.generate(x, max_new_tokens=20, temperature=1.0, top_k=1)
    assert out[0].tolist() == [1, 5, 6, tiny_config.eos_id]


def test_generate_respeta_max_new_tokens(tiny_config):
    torch.manual_seed(0)
    model = MascotaLM(tiny_config)
    x = torch.tensor([[1, 5, 6]])
    out, _ = model.generate(x, max_new_tokens=5)
    assert out.shape[1] <= 8
