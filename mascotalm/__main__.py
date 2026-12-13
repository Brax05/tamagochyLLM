"""Entry point for: python -m mascotalm"""

import os
import sys

CHECKPOINT_PATH = "checkpoints/best_model.pt"
TOKENIZER_PATH = "data/tokenizer.json"
# Repo del MODELO (el dataset vive aparte, en datasets/Brax055/Mascota_virtual)
HF_REPO = "Brax055/mascotalm-9M"
HF_BASE = f"https://huggingface.co/{HF_REPO}/resolve/main"


def download_model():
    """Download pre-trained MascotaLM from HuggingFace."""
    import urllib.request

    files = [
        (f"{HF_BASE}/pytorch_model.bin", CHECKPOINT_PATH),
        (f"{HF_BASE}/tokenizer.json", TOKENIZER_PATH),
        (f"{HF_BASE}/config.json", "checkpoints/config.json"),
    ]

    print(f"Downloading MascotaLM from {HF_REPO}...\n")
    for url, dest in files:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        name = os.path.basename(dest)
        print(f"  {name}...", end=" ", flush=True)
        urllib.request.urlretrieve(url, dest)
        size_mb = os.path.getsize(dest) / 1e6
        print(f"{size_mb:.1f} MB")

    print("\nDone! Run: python -m mascotalm chat")


def main():
    if len(sys.argv) < 2:
        print("MascotaLM — Mochi, tu mascota virtual")
        print()
        print("Uso:")
        print("  python -m mascotalm train        Entrenar el modelo")
        print("  python -m mascotalm prepare      Generar datos y tokenizer")
        print("  python -m mascotalm chat         Chatear con Mochi")
        print("  python -m mascotalm gui          Mochi con cara de pantalla OLED (--demo sin modelo)")
        print("  python -m mascotalm download     Descargar modelo desde HuggingFace")
        return

    cmd = sys.argv[1]
    sys.argv = sys.argv[1:]

    if cmd == "prepare":
        from .prepare_data import prepare
        prepare()

    elif cmd == "train":
        from .train import train
        train()

    elif cmd == "gui":
        from .gui_oled import main as gui_main
        gui_main(sys.argv[1:])

    elif cmd == "download":
        download_model()

    elif cmd == "chat":
        if not os.path.exists(CHECKPOINT_PATH):
            print("Modelo no encontrado. Descarga el modelo pre-entrenado:\n")
            print("  python -m mascotalm download\n")
            print("O entrénalo tú:\n")
            print("  python -m mascotalm prepare")
            print("  python -m mascotalm train")
            return

        from .inference import main as inference_main
        inference_main()

    else:
        print(f"Comando desconocido: {cmd}")
        print("Ejecuta 'python -m mascotalm' para ver las opciones.")


if __name__ == "__main__":
    main()
