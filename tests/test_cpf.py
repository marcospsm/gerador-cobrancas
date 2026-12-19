from services.planilha_service import normalizar_cpf


def test_cpf_vazio():
    assert normalizar_cpf(None) == ""

def test_cpf_numero_perde_zero():
    assert normalizar_cpf(1234567032) == "01234567032"

def test_cpf_numero_com_ponto_zero():
    assert normalizar_cpf(1234567032.0) == "01234567032"

def test_cpf_com_mascara():
    assert normalizar_cpf("123.456.780-62") == "12345678062"

def test_cpf_com_espacos():
    assert normalizar_cpf(" 852.963.740-29 ") == "85296374029"