import os
import signal
from pathlib import Path

# Localiza somente a instancia do NextPlay Recorder.
pasta = Path(
    os.environ.get(
        "XDG_RUNTIME_DIR",
        str(Path.home() / ".cache")
    )
)

arquivo = pasta / "nextplay-recorder.pid"

try:

    pid = int(arquivo.read_text().strip())

    processo = Path(f"/proc/{pid}")

    argumentos = (
        processo / "cmdline"
    ).read_bytes().split(b"\0")

    diretorio = (
        processo / "cwd"
    ).resolve()

    projeto = Path(__file__).resolve().parent.parent

    caminhos = []

    for argumento in argumentos[1:]:

        caminho = Path(os.fsdecode(argumento))

        caminhos.append(
            (diretorio / caminho).resolve()
        )

    if projeto / "main.py" in caminhos:

        if processo.stat().st_uid == os.getuid():

            os.kill(pid, signal.SIGUSR1)

except (OSError, ValueError):
    pass
