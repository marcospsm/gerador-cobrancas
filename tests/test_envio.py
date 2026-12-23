from services.envio_service import numero_whatsapp


def test_celular_ganha_codigo_do_brasil():
    assert numero_whatsapp("11 912345678") == "5511912345678"

def test_telefone_com_mascara():
    assert numero_whatsapp("(51) 97777-6666") == "5551977776666"

def test_telefone_fixo():
    assert numero_whatsapp("81 33332222") == "558133332222"

def test_numero_que_ja_tem_55():
    assert numero_whatsapp("5511912345678") == "5511912345678"

def test_telefone_vazio():
    assert numero_whatsapp("") == ""

def test_formato_desconhecido():
    assert numero_whatsapp("011 034567890") == ""


from services.envio_service import link_whatsapp, link_email


def test_link_whatsapp():
    assert link_whatsapp("11 912345678", "Olá Ana") == "https://wa.me/5511912345678?text=Ol%C3%A1%20Ana"

def test_link_whatsapp_sem_telefone():
    assert link_whatsapp("", "Olá") == ""

def test_link_email_com_quebra_de_linha():
    assert link_email("Linha 1\nLinha 2", "Aviso") == "mailto:?subject=Aviso&body=Linha%201%0D%0ALinha%202"

def test_link_email_com_destinatario():
    link = link_email("Oi", "Aviso", "ana.teste@exemplo.com")
    assert link == "mailto:ana.teste@exemplo.com?subject=Aviso&body=Oi"
