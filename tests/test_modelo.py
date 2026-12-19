from services.mensagem_service import preencher_modelo, mascarar_telefone


def test_troca_uma_variavel():
    assert preencher_modelo("Olá {nome}!", {"nome": "Ana"}) == "Olá Ana!"

def test_troca_varias_variaveis():
    variaveis = {"nome": "Ana", "cpf": "12*.***.***-62"}
    assert preencher_modelo("{nome} - {cpf}", variaveis) == "Ana - 12*.***.***-62"

def test_variavel_repetida():
    assert preencher_modelo("{nome}, {nome}", {"nome": "Ana"}) == "Ana, Ana"

def test_texto_sem_variaveis_fica_igual():
    assert preencher_modelo("Bom dia", {"nome": "Ana"}) == "Bom dia"

def test_variavel_desconhecida_fica_como_esta():
    assert preencher_modelo("Olá {apelido}", {"nome": "Ana"}) == "Olá {apelido}"

def test_filtro_mascara():
    assert preencher_modelo("CPF {cpf|mascara}", {"cpf": "12345678062"}) == "CPF 12*.***.***-62"

def test_filtro_primeiro():
    assert preencher_modelo("Oi {nome|primeiro}", {"nome": "MARIANA EXEMPLO PRADO"}) == "Oi Mariana"

def test_filtro_maiusculas():
    assert preencher_modelo("{nome|maiusculas}", {"nome": "Ana Silva"}) == "ANA SILVA"

def test_variavel_com_e_sem_filtro():
    assert preencher_modelo("{cpf} / {cpf|mascara}", {"cpf": "12345678062"}) == "12345678062 / 12*.***.***-62"

def test_filtro_desconhecido_fica_como_esta():
    assert preencher_modelo("{nome|xyz}", {"nome": "Ana"}) == "{nome|xyz}"

def test_mascara_fone_celular():
    assert mascarar_telefone("11 912345678") == "(11) *****-5678"

def test_mascara_fone_fixo():
    assert mascarar_telefone("81 33332222") == "(81) ****-2222"

def test_mascara_fone_formato_estranho():
    assert mascarar_telefone("011 034567890") == "********7890"

def test_mascara_fone_vazio():
    assert mascarar_telefone("") == ""

def test_mascara_no_telefone_pelo_modelo():
    modelo = "fone {telefone|mascara}"
    assert preencher_modelo(modelo, {"telefone": "11 912345678"}) == "fone (11) *****-5678"

def test_mascara_em_variavel_sem_mascara_fica_como_esta():
    assert preencher_modelo("{nome|mascara}", {"nome": "Ana"}) == "{nome|mascara}"