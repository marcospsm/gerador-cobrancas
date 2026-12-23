from services.planilha_service import carregar_planilha, criar_clientes
from controller.cliente_controller import buscar_clientes


def test_email_lido_da_coluna_f():
    clientes = carregar_planilha("tests/dados/cobrancas_teste.xlsx")
    assert buscar_clientes(clientes, "Ana Teste")[0].email == "ana.teste@exemplo.com"

def test_email_no_xls():
    clientes = carregar_planilha("tests/dados/cobrancas_teste.xls")
    assert buscar_clientes(clientes, "Ana Teste")[0].email == "ana.teste@exemplo.com"

def test_cliente_sem_email():
    clientes = carregar_planilha("tests/dados/cobrancas_teste.xlsx")
    assert buscar_clientes(clientes, "Carla")[0].email == ""

def test_email_vem_da_linha_seguinte_se_primeira_vazia():
    clientes = carregar_planilha("tests/dados/cobrancas_teste.xlsx")
    assert buscar_clientes(clientes, "Fabio")[0].email == "fabio.nunes@exemplo.com"

def test_email_sem_espacos_sobrando():
    clientes = carregar_planilha("tests/dados/cobrancas_teste.xlsx")
    assert buscar_clientes(clientes, "Helena")[0].email == "helena.reis@exemplo.com"

def test_planilha_antiga_sem_coluna_de_email():
    linhas = [("CT-1", "Ana Silva", "123.456.780-62", 11, 912345678)]
    assert criar_clientes(linhas)[0].email == ""
