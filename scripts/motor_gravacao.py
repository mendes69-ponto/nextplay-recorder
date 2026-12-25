import re

def _escolher_encoder_h264():
    import subprocess
    try:
        out = subprocess.check_output(
            ["ffmpeg", "-hide_banner", "-encoders"],
            stderr=subprocess.DEVNULL,
            text=True,
        )
        if "libx264" in out:
            return "libx264"
        if "libopenh264" in out:
            return "libopenh264"
    except Exception:
        pass
    return "libx264"

from scripts.captura_janelas import CapturaJanelas
# NextPlay Studios
# Motor de gravacao de tela - Versao 0.6.0 (Pro & Leve)

import os
import shutil
import subprocess
import time

from datetime import datetime
from pathlib import Path


class MotorGravacao:

    def __init__(self):
        self.processo = None
        self.inicio = None
        self.arquivo = None
        self.arquivo_temp = None
        self.log = None
        self.caminho_log = None
        self.usando_vaapi = False

    def ativo(self):
        return (
            self.processo is not None
            and self.processo.poll() is None
        )

    def detectar_tela(self):
        try:
            resultado = subprocess.check_output(
                ["xdpyinfo"],
                stderr=subprocess.DEVNULL,
                text=True
            )
            match = re.search(r"dimensions:\s+(\d+x\d+)", resultado)
            if match:
                return match.group(1)
        except Exception:
            pass

        try:
            import gi
            gi.require_version("Gdk", "3.0")
            from gi.repository import Gdk
            display = Gdk.Display.get_default()
            if display:
                monitor = display.get_primary_monitor() or display.get_monitor(0)
                if monitor:
                    geo = monitor.get_geometry()
                    return f"{int(geo.width)}x{int(geo.height)}"
        except Exception:
            pass

        return "1280x720"

    def vaapi_disponivel(self, dispositivo="/dev/dri/renderD128"):
        if not Path(dispositivo).exists():
            return False
        if not shutil.which("ffmpeg"):
            return False
        try:
            proc = subprocess.run(
                [
                    "ffmpeg", "-hide_banner", "-loglevel", "error",
                    "-vaapi_device", dispositivo,
                    "-f", "lavfi", "-i", "color=c=black:s=64x64:d=0.1",
                    "-vf", "format=nv12,hwupload",
                    "-c:v", "h264_vaapi",
                    "-f", "null", "-"
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=3
            )
            return proc.returncode == 0
        except Exception:
            return False

    def detectar_audio(self):
        if not shutil.which("pactl"):
            raise RuntimeError("pactl não encontrado.")

        dispositivo = subprocess.check_output(
            ["pactl", "get-default-sink"],
            text=True,
            timeout=5
        ).strip()

        fontes = subprocess.check_output(
            ["pactl", "list", "short", "sources"],
            text=True,
            timeout=5
        )

        monitor = dispositivo + ".monitor"

        for linha in fontes.splitlines():
            campos = linha.split()
            if len(campos) > 1 and campos[1] == monitor:
                return monitor

        raise RuntimeError(
            "Não foi possível localizar o áudio do sistema."
        )

    def listar_microfones(self):
        fontes = subprocess.check_output(
            ["pactl", "list", "short", "sources"],
            text=True,
            timeout=5
        )

        dispositivos = []

        for linha in fontes.splitlines():
            campos = linha.split()
            if len(campos) > 1:
                nome = campos[1]
                if not nome.endswith(".monitor"):
                    dispositivos.append(nome)

        return dispositivos

    def iniciar(
        self, pasta, resolucao, fps,
        audio=False, microfone=False,
        fonte_microfone=None,
        volume_sistema=100,
        volume_microfone=100,
        janela=None,
        regiao=None,
        usar_hardware=False
    ):
        if self.ativo():
            raise RuntimeError("Já existe uma gravação ativa.")

        if not shutil.which("ffmpeg"):
            raise RuntimeError("FFmpeg não encontrado.")

        if not os.environ.get("DISPLAY"):
            raise RuntimeError("Sessão X11 não encontrada.")

        pasta = Path(pasta)
        pasta.mkdir(parents=True, exist_ok=True)

        if shutil.disk_usage(pasta).free < 1024**3:
            raise RuntimeError("É necessário pelo menos 1 GB livre.")

        offset_x = 0
        offset_y = 0
        if regiao:
            rx, ry, rw, rh = regiao
            rw = max(2, int(rw) - (int(rw) % 2))
            rh = max(2, int(rh) - (int(rh) % 2))
            offset_x = max(0, int(rx))
            offset_y = max(0, int(ry))
            tela = f"{rw}x{rh}"
        elif janela:
            largura_janela, altura_janela = CapturaJanelas.dimensoes(janela)
            tela = f"{largura_janela}x{altura_janela}"
        else:
            tela = self.detectar_tela()

        largura_str, altura_str = resolucao.split(" x ")
        largura = int(largura_str) - (int(largura_str) % 2)
        altura = int(altura_str) - (int(altura_str) % 2)

        data = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")

        self.arquivo = pasta / f"Gravacao_{data}.mp4"
        self.arquivo_temp = pasta / f".tmp_Gravacao_{data}.mkv"
        self.caminho_log = pasta / "ultimo_erro.log"

        self.usando_vaapi = bool(usar_hardware and self.vaapi_disponivel())

        comando = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel", "warning",
            "-y",
            "-filter_threads", "1",
        ]

        if self.usando_vaapi:
            comando.extend(["-vaapi_device", "/dev/dri/renderD128"])

        comando.extend([
            "-f", "x11grab",
            "-framerate", str(fps),
            "-video_size", tela
        ])

        if janela:
            comando.extend(["-window_id", str(int(janela, 16))])

        if regiao:
            comando.extend(["-i", f"{os.environ['DISPLAY']}+{offset_x},{offset_y}"])
        else:
            comando.extend(["-i", os.environ["DISPLAY"]])

        entradas_audio = []
        indice = 1

        if audio:
            fonte = self.detectar_audio()
            comando.extend([
                "-thread_queue_size", "128",
                "-f", "pulse",
                "-i", fonte
            ])
            entradas_audio.append((indice, volume_sistema))
            indice += 1

        if microfone:
            if not fonte_microfone:
                fonte_microfone = subprocess.check_output(
                    ["pactl", "get-default-source"],
                    text=True,
                    timeout=5
                ).strip()

            if fonte_microfone not in self.listar_microfones():
                raise RuntimeError("Microfone indisponível.")

            comando.extend([
                "-thread_queue_size", "128",
                "-f", "pulse",
                "-i", fonte_microfone
            ])
            entradas_audio.append((indice, volume_microfone))

        vf_base = (
            f"scale={largura}:{altura}:"
            "force_original_aspect_ratio=decrease:"
            "force_divisible_by=2:"
            "flags=fast_bilinear,"
            f"pad={largura}:{altura}:"
            "(ow-iw)/2:(oh-ih)/2:black,"
            "setsar=1"
        )

        if self.usando_vaapi:
            comando.extend([
                "-map", "0:v:0",
                "-vf", f"{vf_base},format=nv12,hwupload",
                "-c:v", "h264_vaapi",
                "-qp", "25",
                "-fps_mode", "vfr"
            ])
        else:
            encoder = _escolher_encoder_h264()
            comando.extend([
                "-map", "0:v:0",
                "-vf", vf_base,
                "-c:v", encoder,
            ])
            if encoder == "libx264":
                comando.extend([
                    "-preset", "ultrafast",
                    "-tune", "zerolatency",
                    "-crf", "25",
                ])
            else:
                comando.extend([
                    "-b:v", "2500k",
                ])
            comando.extend([
                "-threads", "2",
                "-pix_fmt", "yuv420p",
                "-fps_mode", "vfr"
            ])

        if entradas_audio:
            filtros = []
            canais = []

            for numero, (entrada, volume) in enumerate(entradas_audio):
                ganho = max(0, min(100, volume)) / 100
                filtros.append(
                    f"[{entrada}:a]"
                    "aresample=48000:async=1,"
                    "aformat=channel_layouts=stereo,"
                    f"volume={ganho}[a{numero}]"
                )
                canais.append(f"[a{numero}]")

            if len(canais) == 2:
                filtros.append(
                    "".join(canais)
                    + "amix=inputs=2:duration=longest:"
                    "normalize=0,"
                    "alimiter=limit=0.95:level=0:"
                    "latency=1[saida]"
                )
            else:
                filtros.append(
                    canais[0]
                    + "alimiter=limit=0.95:level=0:"
                    "latency=1[saida]"
                )

            comando.extend([
                "-filter_complex_threads", "1",
                "-filter_complex", ";".join(filtros),
                "-map", "[saida]",
                "-c:a", "aac",
                "-b:a", "128k",
                "-ar", "48000",
                "-ac", "2"
            ])
        else:
            comando.append("-an")

        comando.extend(["-f", "matroska", str(self.arquivo_temp)])

        self.log = open(self.caminho_log, "w")

        try:
            self.processo = subprocess.Popen(
                comando,
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=self.log
            )
        except Exception:
            self.log.close()
            self.log = None
            raise

        self.inicio = time.monotonic()
        return self.arquivo

    def _remux_para_mp4(self):
        if not self.arquivo_temp or not self.arquivo_temp.exists():
            return
        try:
            proc = subprocess.run(
                [
                    "ffmpeg", "-hide_banner", "-loglevel", "error",
                    "-y", "-i", str(self.arquivo_temp),
                    "-c", "copy",
                    "-movflags", "+faststart",
                    str(self.arquivo)
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=60
            )
            if proc.returncode == 0 and self.arquivo.exists() and self.arquivo.stat().st_size > 0:
                self.arquivo_temp.unlink(missing_ok=True)
        except Exception:
            pass

    def tempo(self):
        if self.inicio is None:
            return "00:00:00"

        segundos = int(time.monotonic() - self.inicio)
        horas, resto = divmod(segundos, 3600)
        minutos, segundos = divmod(resto, 60)
        return f"{horas:02d}:{minutos:02d}:{segundos:02d}"

    def parar(self):
        if self.ativo():
            try:
                self.processo.stdin.write(b"q\n")
                self.processo.stdin.flush()
            except (BrokenPipeError, OSError):
                pass

    def resultado(self):
        if self.processo is None:
            return None
        return self.processo.poll()

    def limpar(self):
        if self.processo is not None:
            if self.processo.poll() is None:
                return
            if self.processo.stdin:
                self.processo.stdin.close()

        if self.log is not None:
            self.log.close()

        self._remux_para_mp4()

        self.log = None
        self.processo = None
        self.inicio = None
        self.arquivo_temp = None
