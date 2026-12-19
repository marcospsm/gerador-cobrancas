import os
import sys

from services.mensagem_service import MODELO_PADRAO

NOME_ARQUIVO = "modelo_mensagem.txt"


def pasta_do_programa():
    # Empacotado com PyInstaller: o modelo fica ao lado do .exe.
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)

    # Rodando com "python main.py": o modelo fica na pasta do projeto.
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def caminho_modelo(pasta=None):
    if pasta is None:
        pasta = pasta_do_programa()

    return os.path.join(pasta, NOME_ARQUIVO)


def salvar_modelo(texto, caminho=None):
    if caminho is None:
        caminho = caminho_modelo()

    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(texto)


def carregar_modelo(caminho=None):
    if caminho is None:
        caminho = caminho_modelo()

    # Primeira vez (ou outro computador): cria o arquivo com o modelo fictício.
    if not os.path.exists(caminho):
        salvar_modelo(MODELO_PADRAO, caminho)
        return MODELO_PADRAO

    with open(caminho, encoding="utf-8") as arquivo:
        return arquivo.read()
