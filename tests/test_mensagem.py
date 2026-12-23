from models.cliente import Cliente
from services.mensagem_service import gerar_mensagem, verificar_problemas

def test_mensagem_gerada_mesmo_com_cpf_invalido():
    cliente = Cliente("Diego Rocha", "12345678900", "31 999990000", "CT-5")
    assert "Diego" in gerar_mensagem(cliente)

def test_cliente_ok_nao_tem_problemas():
    cliente = Cliente("Ana Silva", "12345678062", "11 912345678", "CT-1", "ana@exemplo.com")
    assert verificar_problemas(cliente) == []

def test_cpf_invalido_gera_aviso():
    cliente = Cliente("Diego Rocha", "12345678900", "31 999990000", "CT-5", "diego@exemplo.com")
    assert len(verificar_problemas(cliente)) == 1

def test_sem_telefone_gera_aviso():
    cliente = Cliente("Ana Silva", "12345678062", "", "CT-1", "ana@exemplo.com")
    assert len(verificar_problemas(cliente)) == 1

def test_cpf_invalido_e_sem_telefone_geram_dois_avisos():
    cliente = Cliente("Diego Rocha", "12345678900", "", "CT-5", "diego@exemplo.com")
    assert len(verificar_problemas(cliente)) == 2

def test_mensagem_usa_modelo_personalizado():
    cliente = Cliente("Ana Silva", "12345678062", "11 912345678", "CT-1")
    modelo = "Oi {nome|primeiro}, CPF {cpf|mascara}, fone {telefone}"
    assert gerar_mensagem(cliente, modelo) == "Oi Ana, CPF 12*.***.***-62, fone 11 912345678"

def test_mensagem_lista_todos_os_contratos():
    cliente = Cliente("Ana Silva", "12345678062", "11 912345678", "CT-1")
    cliente.adicionar_contrato("CT-2")
    assert gerar_mensagem(cliente, "{contratos}") == "CT-1\nCT-2"

def test_modelo_padrao_nao_tem_dados_do_banco():
    cliente = Cliente("Ana Silva", "12345678062", "11 912345678", "CT-1")
    assert "caixa" not in gerar_mensagem(cliente).casefold()

def test_sem_email_gera_aviso():
    cliente = Cliente("Ana Silva", "12345678062", "11 912345678", "CT-1")
    assert verificar_problemas(cliente) == ["Cliente sem e-mail."]

def test_variavel_email_no_modelo():
    cliente = Cliente("Ana Silva", "12345678062", "11 912345678", "CT-1", "ana@exemplo.com")
    assert gerar_mensagem(cliente, "E-mail: {email}") == "E-mail: ana@exemplo.com"
