from tokenizers import Tokenizer


def test_tokenizer_tokens_especiales(small_data):
    tok = Tokenizer.from_file(str(small_data / "tokenizer.json"))
    assert tok.token_to_id("<pad>") == 0
    assert tok.token_to_id("<|im_start|>") == 1
    assert tok.token_to_id("<|im_end|>") == 2


def test_tokenizer_ida_y_vuelta_con_tildes(small_data):
    tok = Tokenizer.from_file(str(small_data / "tokenizer.json"))
    texto = "¿qué opinas de los impuestos? ñandú, pingüino y acción"
    assert tok.decode(tok.encode(texto).ids) == texto
