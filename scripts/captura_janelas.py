import os
import re
import subprocess


class CapturaJanelas:

    @staticmethod
    def listar():
        resultado = subprocess.check_output(
            ["wmctrl", "-lG"],
            text=True,
            timeout=5
        )

        janelas = []

        for linha in resultado.splitlines():
            campos = linha.split(maxsplit=7)
            if len(campos) < 8:
                continue

            identificador = campos[0]
            area = campos[1]
            titulo = campos[7]

            if area == "-1":
                continue

            if "nextplay recorder" in titulo.lower():
                continue

            try:
                largura = int(campos[4])
                altura = int(campos[5])
            except ValueError:
                continue

            if largura < 100 or altura < 100:
                continue

            largura -= largura % 2
            altura -= altura % 2

            janelas.append({
                "id": identificador,
                "titulo": titulo,
                "largura": largura,
                "altura": altura
            })

        return sorted(
            janelas,
            key=lambda janela: janela["titulo"].lower()
        )

    @staticmethod
    def dimensoes(identificador):
        resultado = subprocess.check_output(
            ["xwininfo", "-id", identificador],
            text=True,
            timeout=5,
            env={
                **os.environ,
                "LC_ALL": "C"
            }
        )

        largura = re.search(r"Width:\s+(\d+)", resultado)
        altura = re.search(r"Height:\s+(\d+)", resultado)

        if not largura or not altura:
            raise RuntimeError(
                "Não foi possível identificar a janela."
            )

        if "Map State: IsViewable" not in resultado:
            raise RuntimeError(
                "A janela precisa estar aberta e visível."
            )

        w = int(largura.group(1))
        h = int(altura.group(1))

        w -= w % 2
        h -= h % 2

        if w < 2 or h < 2:
            raise RuntimeError("Dimensões da janela inválidas para gravação.")

        return w, h

    @staticmethod
    def ativar(identificador):
        subprocess.run(
            ["wmctrl", "-ia", identificador],
            check=True,
            timeout=5
        )
