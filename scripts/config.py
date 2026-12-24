import json
from pathlib import Path

CONFIG_FILE = Path.home() / ".config" / "NextPlayRecorder" / "config.json"

DEFAULTS = {
    "resolucao": "1280 x 720",
    "fps": 30,
    "audio_sistema": False,
    "microfone": False,
    "fonte_microfone": None,
    "volume_sistema": 100,
    "volume_microfone": 100,
    "flutuante_ativo": False,
    "usar_hardware": False,
    "modo": "Tela inteira"
}


def carregar_config():
    try:
        if CONFIG_FILE.exists():
            dados = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(dados, dict):
                return {**DEFAULTS, **dados}
    except Exception:
        pass
    return DEFAULTS.copy()


def salvar_config(dados):
    try:
        CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        temp = CONFIG_FILE.with_suffix(".tmp")
        temp.write_text(
            json.dumps(dados, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )
        temp.replace(CONFIG_FILE)
    except Exception:
        pass
