from services.planilha_service import carregar_planilha
from services.mensagem_service import validar_cpf
from controller.cliente_controller import buscar_clientes

def test_planilha_vazia():
    clientes = carregar_planilha("tests/dados/cobrancas_vazia.xlsx")
    assert clientes == []


def test_linha_vazia_nao_vira_cliente():
    clientes = carregar_planilha("tests/dados/cobrancas_teste.xlsx")
    for cliente in clientes:
        assert cliente.nome is not None

def test_cliente_sem_telefone_nao_mostra_none():
    clientes = carregar_planilha("tests/dados/cobrancas_teste.xlsx")
    for cliente in clientes:
        assert "None" not in cliente.telefone

def test_cpf_com_zero_inicial_continua_valido():
    clientes = carregar_planilha("tests/dados/cobrancas_teste.xlsx")
    gabriel = buscar_clientes(clientes, "Gabriel")[0]
    assert validar_cpf(gabriel.cpf)

def test_nome_sem_espacos_sobrando():
    clientes = carregar_planilha("tests/dados/cobrancas_teste.xlsx")
    for cliente in clientes:
        assert cliente.nome == cliente.nome.strip()

def test_telefone_vem_da_linha_seguinte_se_primeira_vazia():
    clientes = carregar_planilha("tests/dados/cobrancas_teste.xlsx")
    fabio = buscar_clientes(clientes, "Fabio")[0]
    assert fabio.telefone == "51 977776666"