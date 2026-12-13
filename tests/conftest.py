import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="session")
def small_data(tmp_path_factory):
    """Dataset chico + tokenizer, generados una vez para toda la sesión."""
    from mascotalm.prepare_data import prepare

    data_dir = tmp_path_factory.mktemp("data")
    prepare(data_dir=str(data_dir), n_samples=3000, eval_ratio=0.05)
    return data_dir


@pytest.fixture(scope="session")
def tiny_config():
    from mascotalm.config import MascotaConfig

    return MascotaConfig(vocab_size=4096, max_seq_len=128, d_model=32,
                         n_layers=2, n_heads=2, ffn_hidden=64, dropout=0.0)
