from services.mensagem_service import MODELO_PADRAO
from services.modelo_service import caminho_modelo, carregar_modelo, salvar_modelo


def test_caminho_fica_na_pasta_indicada(tmp_path):
    assert caminho_modelo(str(tmp_path)) == str(tmp_path / "modelo_mensagem.txt")

def test_carregar_cria_arquivo_com_modelo_padrao(tmp_path):
    caminho = tmp_path / "modelo_mensagem.txt"
    assert carregar_modelo(str(caminho)) == MODELO_PADRAO
    assert caminho.exists()

def test_salvar_e_carregar_devolve_o_mesmo_texto(tmp_path):
    caminho = str(tmp_path / "modelo_mensagem.txt")
    salvar_modelo("Oi {nome|primeiro}\nCPF {cpf|mascara}", caminho)
    assert carregar_modelo(caminho) == "Oi {nome|primeiro}\nCPF {cpf|mascara}"

def test_carregar_nao_troca_modelo_existente(tmp_path):
    caminho = str(tmp_path / "modelo_mensagem.txt")
    salvar_modelo("Meu modelo", caminho)
    carregar_modelo(caminho)
    assert carregar_modelo(caminho) == "Meu modelo"

def test_acentos_sobrevivem_ao_salvar(tmp_path):
    caminho = str(tmp_path / "modelo_mensagem.txt")
    salvar_modelo("Atenção: quitação", caminho)
    assert carregar_modelo(caminho) == "Atenção: quitação"
