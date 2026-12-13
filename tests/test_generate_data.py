import json
import re

from mascotalm.generate_data import generate_dataset


def _read(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def test_eval_no_aparece_en_train(tmp_path):
    generate_dataset(4000, eval_ratio=0.05, data_dir=str(tmp_path))
    train = {s["text"] for s in _read(tmp_path / "train.jsonl")}
    eval_ = [s["text"] for s in _read(tmp_path / "eval.jsonl")]
    assert eval_, "eval no puede quedar vacío"
    assert not set(eval_) & train
    assert len(eval_) == len(set(eval_)), "eval no debe tener repetidos"


def test_respeta_data_dir(tmp_path):
    generate_dataset(500, data_dir=str(tmp_path / "otro"))
    for name in ("train.jsonl", "eval.jsonl", "train_openai.jsonl", "eval_openai.jsonl"):
        assert (tmp_path / "otro" / name).exists()


def test_es_reproducible(tmp_path):
    generate_dataset(300, data_dir=str(tmp_path / "a"))
    generate_dataset(300, data_dir=str(tmp_path / "b"))
    assert (tmp_path / "a" / "train.jsonl").read_text(encoding="utf-8") == \
        (tmp_path / "b" / "train.jsonl").read_text(encoding="utf-8")


def test_formato_chatml(tmp_path):
    generate_dataset(500, data_dir=str(tmp_path))
    for s in _read(tmp_path / "train.jsonl"):
        assert s["text"].startswith("<|im_start|>user\n")
        assert s["text"].endswith("<|im_end|>")
        assert s["text"].count("<|im_start|>") == s["text"].count("<|im_end|>")
        assert s["category"]


# Errores de concordancia que el generador producía antes ("mis nariz",
# "mis cuerpito están caídas", "qué es los trámites", "sus el tráfico").
MALAS = [
    re.compile(r"\bmis (nariz|cola|cabeza|cuerpito|carita|pancita)\b"),
    re.compile(r"\bqué es (los|las|el|la) "),
    re.compile(r"\bsus (los|las|el|la) "),
    re.compile(r"\bmuy estresante\b.*\b(impuestos|reuniones)\b es\b"),
]


def test_sin_errores_de_concordancia(tmp_path):
    generate_dataset(6000, data_dir=str(tmp_path))
    textos = [s["text"] for s in _read(tmp_path / "train.jsonl")]
    textos += [s["text"] for s in _read(tmp_path / "eval.jsonl")]
    for t in textos:
        for patron in MALAS:
            assert not patron.search(t), f"concordancia rota: {t!r}"
