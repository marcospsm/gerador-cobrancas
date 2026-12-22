import json
import os

from services.modelo_service import pasta_do_programa

NOME_ARQUIVO = "configuracao.json"


def caminho_configuracao(pasta=None):
    if pasta is None:
        pasta = pasta_do_programa()

    return os.path.join(pasta, NOME_ARQUIVO)


def carregar_configuracao(caminho=None):
    if caminho is None:
        caminho = caminho_configuracao()

    # Sem arquivo (primeira vez) ou arquivo estragado: começa do zero.
    try:
        with open(caminho, encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except (OSError, ValueError):
        return {}

    if not isinstance(dados, dict):
        return {}

    return dados


def salvar_configuracao(dados, caminho=None):
    if caminho is None:
        caminho = caminho_configuracao()

    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=2)
