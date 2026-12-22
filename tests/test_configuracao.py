from services.configuracao_service import carregar_configuracao, salvar_configuracao


def test_sem_arquivo_devolve_vazio(tmp_path):
    assert carregar_configuracao(str(tmp_path / "configuracao.json")) == {}

def test_salvar_e_carregar(tmp_path):
    caminho = str(tmp_path / "configuracao.json")
    salvar_configuracao({"ultima_planilha": "C:/Planilhas/cobrança.xlsx"}, caminho)
    assert carregar_configuracao(caminho) == {"ultima_planilha": "C:/Planilhas/cobrança.xlsx"}

def test_arquivo_estragado_devolve_vazio(tmp_path):
    caminho = tmp_path / "configuracao.json"
    caminho.write_text("isso não é json", encoding="utf-8")
    assert carregar_configuracao(str(caminho)) == {}
