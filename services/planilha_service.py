from pathlib import Path
from models.cliente import Cliente
import openpyxl, xlrd, re

def limpar_valor(valor):
    #se valor for None, devolve ""
    if valor is None:
        return ""
    #se for float inteiro (ex: 11.0), transforma em int
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    #devolve como texto, sem espaços nas pontas
    return str(valor).strip()

def formatar_telefone(ddd, numero):
    #junta limpar_valor(ddd) e limpar_valor(numero) com um espaço
    telefone = limpar_valor(ddd) + " " + limpar_valor(numero)
    #tira espaços sobrando do resultado
    return telefone.strip()

def normalizar_cpf(cpf):
    #limpa o valor (None vira "", 11.0 vira "11", tira espaços)
    cpf = limpar_valor(cpf)
    #remove tudo que não for dígito
    cpf_limpo = re.sub(r"\D", "", cpf)
    #se ficou vazio, devolve ""
    if not cpf_limpo:
        return ""
    #completa com zeros à esquerda até ter 11 dígitos
    return cpf_limpo.zfill(11)


def criar_clientes(linhas):
    clientes_por_cpf = {}
    
    for dados_linha in linhas:
        if not any(dados_linha[:6]):
            continue
        
        contrato = dados_linha[0]
        nome = limpar_valor(dados_linha[1])
        cpf_cnpj = normalizar_cpf(dados_linha[2])
        ddd = dados_linha[3]
        numero = dados_linha[4]
        telefone = formatar_telefone(ddd, numero)
        email = limpar_valor(dados_linha[5]) if len(dados_linha) > 5 else ""

        # buscar por cpf
        if cpf_cnpj not in clientes_por_cpf:
            cliente_novo = Cliente(nome, cpf_cnpj, telefone, contrato, email)
            clientes_por_cpf[cpf_cnpj] = cliente_novo
        else:
            cliente_existente = clientes_por_cpf[cpf_cnpj]
            cliente_existente.adicionar_contrato(contrato)
            if not cliente_existente.telefone:
                cliente_existente.telefone = telefone
            if not cliente_existente.email:
                cliente_existente.email = email
    clientes = list(clientes_por_cpf.values())
    
    return clientes

def carregar_planilha(caminho_arquivo):
    # se o usuário não selecionou nada
    if not caminho_arquivo:
        print("Nenhum arquivo foi selecionado!")
        return None

    arquivo = Path(caminho_arquivo)

    if not arquivo.exists():
        print(f"Erro: O arquivo não foi encontrado em: {arquivo.resolve()}")
        return None

    # arquivo xls

    if arquivo.suffix.lower() == ".xls":
        workbook = xlrd.open_workbook(arquivo)
        print("Planilha .xls carregada com sucesso!")

        aba = workbook.sheet_by_index(0)

        linhas = []

        for i in range(1, aba.nrows):
            linhas.append(aba.row_values(i))

        return criar_clientes(linhas)

    # arquivo xlsx
    
    elif arquivo.suffix.lower() == ".xlsx":
        workbook = openpyxl.load_workbook(arquivo)
        print("Planilha .xlsx carregada com sucesso!")

        aba = workbook.active

        linhas = aba.iter_rows(min_row=2, values_only=True)

        return criar_clientes(linhas)

    else:
        print("Formato de arquivo não suportado.")
        return None
