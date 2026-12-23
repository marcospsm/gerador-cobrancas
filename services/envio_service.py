import re
from urllib.parse import quote


def numero_whatsapp(telefone):
    # pegue só os dígitos
    telefone_limpo = re.sub(r"\D", "", str(telefone))
    # se tiver 10 ou 11 dígitos (DDD + número): devolva "55" + dígitos
    if len(telefone_limpo) == 10 or len(telefone_limpo) == 11:
        return "55" + telefone_limpo
    # se tiver 12 ou 13 dígitos e já começar com "55": devolva os dígitos
    if len(telefone_limpo) in (12, 13) and telefone_limpo.startswith("55"):
        return telefone_limpo
    # senão: devolva ""
    else:
        return ""


def link_whatsapp(telefone, mensagem):
    # Link que abre a conversa no WhatsApp com a mensagem já escrita.
    # Não envia nada: a pessoa confere e aperta Enviar no WhatsApp.
    numero = numero_whatsapp(telefone)
    if not numero:
        return ""

    return f"https://wa.me/{numero}?text={quote(mensagem, safe='')}"


def link_email(mensagem, assunto="Aviso de pendência", destinatario=""):
    # Link "mailto:" que abre o programa de e-mail com o texto no corpo.
    # Programas de e-mail no Windows esperam a quebra de linha como \r\n.
    corpo = mensagem.replace("\r\n", "\n").replace("\n", "\r\n")
    # O destinatário vem da coluna de e-mail; vazio, a pessoa digita.
    para = quote(destinatario.strip(), safe="@")
    return f"mailto:{para}?subject={quote(assunto, safe='')}&body={quote(corpo, safe='')}"
