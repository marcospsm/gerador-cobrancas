# Gerador de Cobranças

Aplicativo de desktop em Python que lê uma planilha de contratos em atraso, agrupa os contratos por cliente e monta uma mensagem de cobrança pronta para revisão, cópia ou envio pelo WhatsApp e pelo e-mail.

Ele automatiza uma tarefa que era feita à mão: procurar o cliente na planilha, juntar todos os contratos dele e escrever a mensagem. A pessoa continua no controle, porque o programa **não envia nada sozinho**. Ele gera o texto, mostra avisos quando algo parece errado e a pessoa revisa antes de copiar ou enviar.

O texto da mensagem não fica no código: é um **modelo editável no próprio app**, com variáveis como `{nome}` e `{cpf|mascara}`, então cada pessoa usa a mensagem que quiser.

## Funcionalidades

- Lê planilhas `.xlsx` (openpyxl) e `.xls` (xlrd).
- Agrupa vários contratos do mesmo cliente pelo CPF, mesmo que o CPF esteja escrito com ou sem máscara, ou salvo como número.
- Busca por nome sem diferenciar maiúsculas e acentos ("fabio" encontra "Fábio"). Quem começa com o texto digitado aparece primeiro.
- Quando há mais de um resultado, mostra um menu com o nome e o CPF mascarado, para diferenciar pessoas com o mesmo nome.
- Mensagem montada a partir de um modelo editável, com variáveis e filtros (veja abaixo).
- Editor de modelo com botões que inserem as variáveis e destaque das tags: válidas em azul, desconhecidas em vermelho.
- Máscara de CPF (`12*.***.***-62`) e de telefone (`(11) *****-5678`).
- Botões para abrir a mensagem no **WhatsApp**, já na conversa com o cliente, e no **e-mail**, já com o e-mail do cliente como destinatário. O programa só abre a conversa preenchida: a pessoa confere e aperta Enviar.
- Lembra a última planilha usada e a carrega sozinho ao abrir, mostrando qual planilha está carregada.
- Gera a mensagem mesmo com dados problemáticos, mas mostra um aviso em vermelho (CPF inválido, cliente sem telefone ou sem e-mail).
- Trata dados sujos comuns em planilhas: linhas vazias, espaços sobrando, números com `.0`, zeros à esquerda perdidos e telefone ou e-mail em branco na primeira linha do cliente.

## Formato da planilha

O programa lê a **primeira aba**, a partir da **linha 2** (a linha 1 é o cabeçalho), usando as colunas por posição:

| Coluna | Conteúdo |
|---|---|
| A | Contrato |
| B | Nome |
| C | CPF/CNPJ |
| D | DDD |
| E | Telefone |
| F | E-mail |

Há planilhas de exemplo, com dados 100% fictícios, em `tests/dados/`.

A leitura segue esse formato fixo de propósito: agrupar contratos por CPF é uma regra de negócio desta planilha, e não dá para adivinhá-la numa planilha qualquer. A parte flexível do programa é a mensagem.

## Modelo de mensagem

O texto fica no arquivo `modelo_mensagem.txt`, ao lado do programa, e pode ser editado pelo botão **Editar modelo de mensagem**. Se o arquivo não existir, o app cria um com um modelo de exemplo, de um banco fictício.

Variáveis disponíveis:

| Variável | Conteúdo |
|---|---|
| `{nome}` | nome completo |
| `{cpf}` | CPF (só dígitos) |
| `{telefone}` | telefone |
| `{email}` | e-mail |
| `{contratos}` | contratos do cliente, um por linha |

Filtros, escritos depois de uma barra vertical:

| Exemplo | Resultado |
|---|---|
| `{nome\|primeiro}` | primeiro nome (`Ana`) |
| `{nome\|maiusculas}` | nome em maiúsculas |
| `{cpf\|mascara}` | `12*.***.***-62` |
| `{telefone\|mascara}` | `(11) *****-5678` |

O filtro `mascara` escolhe a máscara pelo nome da variável, porque um CPF e um celular têm a mesma quantidade de dígitos. Uma variável ou filtro desconhecido fica no texto como está, e o editor destaca em vermelho.

## Envio pelo WhatsApp e pelo e-mail

Na janela da mensagem, ao lado de **Copiar mensagem**:

- **Abrir no WhatsApp** monta um link `https://wa.me/` com o número do cliente (com o código do Brasil, `55`) e o texto da mensagem. Se o telefone estiver vazio ou num formato desconhecido, o programa avisa em vez de abrir uma conversa com o número errado.
- **Abrir no e-mail** monta um link `mailto:` com o e-mail do cliente (coluna F) como destinatário e a mensagem no corpo. Se o cliente não tiver e-mail na planilha, o e-mail abre sem destinatário, para a pessoa preencher.

Os dois usam o texto que está na tela, com as edições feitas antes do clique. Nada é enviado automaticamente.

## Como executar

Requer Python 3.12 no Windows.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## Testes

O projeto tem testes automatizados com pytest, usando apenas dados fictícios:

```powershell
python -m pytest
```

Eles cobrem a leitura da planilha, a limpeza de telefone e CPF, a busca (inclusive com acentos), o preenchimento do modelo com variáveis, filtros e máscaras, a leitura e gravação do modelo e da configuração, os links de WhatsApp e e-mail e os avisos da mensagem.

## Gerar o executável

```powershell
pyinstaller GeradorCobrancas.spec
```

O `.exe` fica na pasta `dist/`. O `modelo_mensagem.txt` e o `configuracao.json` (que guarda a última planilha usada) são criados ao lado dele quando o programa roda.

## Estrutura

```
models/       classe Cliente
services/     planilha, modelo de mensagem, configuração e links de envio
controller/   busca de clientes
view/         interface em Tkinter
tests/        testes automatizados e planilhas fictícias
main.py       ponto de entrada
```

## Privacidade

O programa lida com dados pessoais (nome, CPF e telefone). Por isso:

- nenhum dado real faz parte deste repositório; os testes e os exemplos usam dados inventados;
- o modelo de mensagem real, a configuração local e as planilhas reais ficam fora do repositório (`.gitignore`);
- o CPF aparece mascarado no menu de busca, e o modelo pode mascarar CPF e telefone na mensagem;
- a mensagem é gerada para revisão humana; os botões de WhatsApp e e-mail só abrem a conversa, sem envio automático.

## Tecnologias

Python, Tkinter, openpyxl, xlrd, pytest e PyInstaller.
