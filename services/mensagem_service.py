import re

def validar_cpf(cpf):
    if cpf is None:
        return False

    if isinstance(cpf, float) and cpf.is_integer():
        cpf = int(cpf)

    cpf_limpo = re.sub(r"\D", "", str(cpf))

    if len(cpf_limpo) != 11:
        return False

    # Rejeita CPFs com todos os dígitos iguais
    if cpf_limpo == cpf_limpo[0] * 11:
        return False

    digitos = [int(digito) for digito in cpf_limpo]

    # Calcula o primeiro dígito verificador
    soma = sum(
        digitos[i] * (10 - i)
        for i in range(9)
    )

    resto = (soma * 10) % 11
    primeiro_digito = 0 if resto == 10 else resto

    if digitos[9] != primeiro_digito:
        return False

    # Calcula o segundo dígito verificador
    soma = sum(
        digitos[i] * (11 - i)
        for i in range(10)
    )

    resto = (soma * 10) % 11
    segundo_digito = 0 if resto == 10 else resto

    if digitos[10] != segundo_digito:
        return False

    return True

def mascarar_cpf(cpf):
    if cpf is None:
        return ""

    if isinstance(cpf, float) and cpf.is_integer():
        cpf = int(cpf)

    cpf_limpo = re.sub(r"\D", "", str(cpf))

    if len(cpf_limpo) == 11:
        return f"{cpf_limpo[:2]}*.***.***-{cpf_limpo[-2:]}"

    return str(cpf).strip()

def primeira_palavra(texto):
    partes = texto.split()
    if not partes:
        return ""
    return partes[0].title()

def mascarar_telefone(telefone):
    # pegue só os dígitos
    telefone_limpo = re.sub(r"\D", "", str(telefone))
    # se não sobrou nenhum dígito, devolva ""
    if not telefone_limpo:
        return ""
    # se tiver 10 ou 11 dígitos:
    if len(telefone_limpo) == 10 or len(telefone_limpo) == 11:
        # devolva "(DDD) " + asteriscos + "-" + 4 últimos
        return f"({telefone_limpo[:2]}) {'*' * (len(telefone_limpo) - 6)}-{telefone_limpo[-4:]}"
    # senão: asteriscos no lugar de tudo, menos os 4 últimos
    else:
        return f"{'*' * (len(telefone_limpo) - 4)}{telefone_limpo[-4:]}"


FILTROS = {
    "primeiro": primeira_palavra,
    "maiusculas": str.upper,
}

MASCARAS = {
    "cpf": mascarar_cpf,
    "telefone": mascarar_telefone,
}

VARIAVEIS = ["nome", "cpf", "telefone", "email", "contratos"]

def tag_valida(tag):
    # separa a tag pelo "|"  ->  "nome|primeiro" vira ["nome", "primeiro"]
    partes = tag.split("|")
    # se a variável (o primeiro pedaço) não está em VARIAVEIS, devolva False
    if partes[0] not in VARIAVEIS:
        return False
    # se só tem um pedaço (sem filtro), devolva True
    if len(partes) == 1:
        return True
    # se tem mais de dois pedaços, devolva False
    if len(partes) > 2:
        return False
    # se o filtro está em FILTROS, devolva True
    if partes[1] in FILTROS:
        return True
    # se o filtro é "mascara" e a variável está em MASCARAS, devolva True
    if partes[1] == "mascara" and partes[0] in MASCARAS:
        return True
    # em qualquer outro caso, devolva False
    else:
        return False

def preencher_modelo(modelo, variaveis):
    for chave, valor in variaveis.items():
        # troca "{chave}" pelo valor dentro do modelo
        modelo = modelo.replace("{" + chave + "}", valor)
        for nome_filtro, funcao in FILTROS.items():
            # troca "{chave|nome_filtro}" pelo resultado de funcao(valor)
            modelo = modelo.replace("{" + chave + "|" + nome_filtro + "}", funcao(valor))
        if chave in MASCARAS:
            modelo = modelo.replace("{" + chave + "|mascara}", MASCARAS[chave](valor))
    return modelo

MODELO_PADRAO = (
    "BANCO EXEMPLO: Campanha Fique em Dia\n\n"
    "Prezado(a) {nome|primeiro}\n\n"
    "CPF {cpf|mascara}\n\n"
    "Telefone: {telefone|mascara}\n\n"
    "Contratos:\n\n"
    "{contratos}\n\n"
    "Seu contrato foi selecionado para uma condição especial de quitação.\n\n"
    "Responda SIM e entraremos em contato.\n\n"
    "Desconsidere esta mensagem caso o pagamento já tenha sido feito.\n\n"
    "Atenciosamente,\n"
    "Banco Exemplo"
)

def gerar_mensagem(cliente, modelo=MODELO_PADRAO):
    variaveis = {
        "nome": cliente.nome,
        "cpf": cliente.cpf,
        "telefone": cliente.telefone,
        "email": cliente.email,
        "contratos": "\n".join(str(contrato) for contrato in cliente.contratos),
    }
    return preencher_modelo(modelo, variaveis)

def verificar_problemas(cliente):
    problemas = []
    # se o CPF NÃO for válido, adicione "CPF inválido. Confira a planilha."
    if not validar_cpf(cliente.cpf):
        problemas.append("CPF inválido. Confira a planilha.")
    # se o cliente NÃO tiver telefone, adicione "Cliente sem telefone."
    if not cliente.telefone:
        problemas.append("Cliente sem telefone.")
    # se o cliente NÃO tiver e-mail, adicione "Cliente sem e-mail."
    if not cliente.email:
        problemas.append("Cliente sem e-mail.")
    return problemas