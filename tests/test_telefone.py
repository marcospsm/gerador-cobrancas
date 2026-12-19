from services.planilha_service import formatar_telefone


def test_telefone_vazio():
    assert formatar_telefone(None, None) == ""

def test_telefone_numeros_inteiros():
    assert formatar_telefone(11, 912345678) == "11 912345678"

def test_telefone_numeros_com_ponto_zero():
    assert formatar_telefone(11.0, 912345678.0) == "11 912345678"

def test_telefone_misturado():
    assert formatar_telefone(91.0, "9 8765-4321") == "91 9 8765-4321"

def test_telefone_texto_com_zero():
    assert formatar_telefone("011", "034567890") == "011 034567890"