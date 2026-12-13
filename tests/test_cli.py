import os

import mascotalm.__main__ as cli


def test_descarga_apunta_al_repo_del_modelo(monkeypatch, tmp_path):
    urls = []

    def fake_retrieve(url, dest):
        urls.append(url)
        with open(dest, "wb") as f:
            f.write(b"x")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("urllib.request.urlretrieve", fake_retrieve)
    cli.download_model()

    assert urls, "no se descargó nada"
    for url in urls:
        assert url.startswith("https://huggingface.co/Brax055/mascotalm-9M/resolve/main/")
    assert os.path.exists("checkpoints/best_model.pt")
    assert os.path.exists("checkpoints/config.json")
    assert os.path.exists("data/tokenizer.json")


def test_importar_no_ejecuta_la_cli(capsys):
    # Importar el módulo (arriba) no debe imprimir el menú de uso.
    import importlib
    importlib.reload(cli)
    assert "Uso:" not in capsys.readouterr().out
