from services.mensagem_service import tag_valida


def test_variavel_simples():
    assert tag_valida("nome")

def test_variavel_desconhecida():
    assert not tag_valida("apelido")

def test_filtro_valido():
    assert tag_valida("nome|primeiro")

def test_filtro_desconhecido():
    assert not tag_valida("nome|xyz")

def test_mascara_em_variavel_com_mascara():
    assert tag_valida("cpf|mascara")

def test_mascara_em_variavel_sem_mascara():
    assert not tag_valida("nome|mascara")

def test_dois_filtros_nao_suportado():
    assert not tag_valida("nome|primeiro|maiusculas")