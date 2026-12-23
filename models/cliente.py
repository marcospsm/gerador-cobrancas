class Cliente():
    def __init__(self, nome, cpf, telefone, contratos, email=""):
        self.nome = nome
        self.cpf = cpf
        self.telefone = telefone
        self.contratos = [contratos]
        self.email = email

    def adicionar_contrato(self, novo_contrato):
        if novo_contrato not in self.contratos:
            self.contratos.append(novo_contrato)

    def primeiro_nome(self):
        return self.nome.split()[0].title()

    def quantidade_contratos(self):
        return len(self.contratos)

    def resumo(self):
        texto = (
            f"Nome Completo: {self.nome}\n"
            f"CPF: {self.cpf}\n"
            f"Telefone: {self.telefone}\n"
            f"Contratos: "
        )

        texto += ", ".join(map(str, self.contratos))

        return texto