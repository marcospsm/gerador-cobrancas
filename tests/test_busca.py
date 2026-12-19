from models.cliente import Cliente
from controller.cliente_controller import buscar_clientes, rotulo_cliente, sem_acentos


def criar_lista():
    return [
        Cliente("Mariana Prado", "74185296002", "", "CT-1"),
        Cliente("Ana Silva", "12345678062", "", "CT-2"),
        Cliente("Ana Silva", "98765432029", "", "CT-3"),
        Cliente("Bruno Souza", "11122233043", "", "CT-4"),
    ]

def test_busca_sem_resultado():
    assert buscar_clientes(criar_lista(), "zeca") == []

def test_busca_traz_todos_que_contem():
    assert len(buscar_clientes(criar_lista(), "ana")) == 3

def test_busca_quem_comeca_vem_primeiro():
    resultado = buscar_clientes(criar_lista(), "ana")
    assert resultado[0].nome == "Ana Silva"
    assert resultado[-1].nome == "Mariana Prado"

def test_busca_ignora_maiusculas():
    assert len(buscar_clientes(criar_lista(), "BRUNO")) == 1

def test_rotulo_mostra_nome_e_cpf_mascarado():
    cliente = Cliente("Ana Silva", "12345678062", "", "CT-2")
    assert rotulo_cliente(cliente) == "Ana Silva - CPF 12*.***.***-62"

def test_sem_acentos():
    assert sem_acentos("Fábio Conceição") == "Fabio Conceicao"

def test_busca_sem_acento_acha_nome_com_acento():
    lista = [Cliente("Fábio Nunes", "45678912011", "", "CT-7")]
    assert len(buscar_clientes(lista, "fabio")) == 1

def test_busca_com_acento_acha_nome_sem_acento():
    lista = [Cliente("Joao Silva", "12345678062", "", "CT-8")]
    assert len(buscar_clientes(lista, "João")) == 1