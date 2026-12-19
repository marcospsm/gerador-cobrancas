from services.mensagem_service import mascarar_cpf
import unicodedata

def buscar_clientes(clientes, texto):
    comeca = []
    contem = []

    # prepara o texto digitado uma vez só: sem acentos e sem maiúsculas
    texto_busca = sem_acentos(texto).casefold()

    for cliente in clientes:
        # prepara o nome do cliente da vez do mesmo jeito
        nome_cliente = sem_acentos(cliente.nome).casefold()

        # se o nome do cliente COMEÇA com o texto, vai para comeca
        if nome_cliente.startswith(texto_busca):
            comeca.append(cliente)
        # senão, se CONTÉM o texto, vai para contem
        elif texto_busca in nome_cliente:
            contem.append(cliente)

    return comeca + contem

def sem_acentos(texto):
    decomposto = unicodedata.normalize("NFD", texto)
    resultado = ""
    for letra in decomposto:
        if not unicodedata.combining(letra):
            resultado += letra
    return resultado

def rotulo_cliente(cliente):
    # devolve "Nome - CPF xx*.***.***-xx"
    return f"{cliente.nome} - CPF {mascarar_cpf(cliente.cpf)}"

def exibir_cliente(cliente):
    texto = (
                f"Nome completo: {cliente.nome}\n"
                f"CPF: {cliente.cpf}\n"
                f"Telefone: {cliente.telefone}\n"
                f"Contratos: "
            )
    
    texto += ", ".join(map(str, cliente.contratos))
    
    return texto