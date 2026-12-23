
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import re
import webbrowser

from services.planilha_service import carregar_planilha
from services.mensagem_service import (
    gerar_mensagem,
    verificar_problemas,
    tag_valida,
    MODELO_PADRAO,
    VARIAVEIS,
    FILTROS,
    MASCARAS,
)
from services.modelo_service import carregar_modelo, salvar_modelo, caminho_modelo
from services.envio_service import link_whatsapp, link_email
from services.configuracao_service import carregar_configuracao, salvar_configuracao
from controller.cliente_controller import buscar_clientes, rotulo_cliente


def criar_janela():
    clientes = None
    resultados = []

    # -------------------- FUNÇÕES --------------------

    def selecionar_arquivo():
        caminho = filedialog.askopenfilename(
            title="Selecionar Planilha",
            filetypes=[("Arquivos do Excel", "*.xlsx *.xls")],
            parent=janela
        )

        if caminho:
            caminho_arquivo.set(caminho)
            status.set("Planilha selecionada. Clique em Carregar planilha.")

    def disparar_processamento():
        nonlocal clientes, resultados

        caminho_atual = caminho_arquivo.get().strip()

        if not caminho_atual:
            messagebox.showwarning(
                "Aviso",
                "Por favor, selecione uma planilha.",
                parent=janela
            )
            return

        if not os.path.exists(caminho_atual):
            messagebox.showerror(
                "Erro",
                "O arquivo não foi encontrado.",
                parent=janela
            )
            return

        try:
            clientes = carregar_planilha(caminho_atual)
        except Exception as erro:
            clientes = None
            planilha_atual.set("Nenhuma planilha carregada")
            status.set("Não foi possível carregar a planilha.")
            messagebox.showerror(
                "Erro",
                f"Não foi possível carregar a planilha:\n{erro}",
                parent=janela
            )
            return

        if not clientes:
            clientes = None
            planilha_atual.set("Nenhuma planilha carregada")
            status.set("Nenhum cliente encontrado.")
            messagebox.showwarning(
                "Aviso",
                "Nenhum cliente foi encontrado na planilha.",
                parent=janela
            )
            return

        resultados = []
        combo_resultados["values"] = []
        combo_resultados.set("")

        planilha_atual.set(f"Planilha atual: {os.path.basename(caminho_atual)}")
        status.set(f"Planilha carregada • {len(clientes)} clientes encontrados")

        # Lembra esta planilha para a próxima vez que o programa abrir.
        try:
            configuracao = carregar_configuracao()
            configuracao["ultima_planilha"] = caminho_atual
            salvar_configuracao(configuracao)
        except OSError:
            pass

    def carregar_ultima_planilha():
        ultima = carregar_configuracao().get("ultima_planilha", "")

        if not ultima:
            return

        if not os.path.exists(ultima):
            status.set(
                f"A última planilha usada não foi encontrada: {os.path.basename(ultima)}"
            )
            return

        caminho_arquivo.set(ultima)
        disparar_processamento()

    def buscar_cliente_na_interface():
        nonlocal resultados

        if not clientes:
            messagebox.showwarning(
                "Aviso",
                "Carregue uma planilha primeiro.",
                parent=janela
            )
            return

        texto = entry_buscar_clientes.get().strip()

        if not texto:
            messagebox.showwarning(
                "Aviso",
                "Digite o nome do cliente.",
                parent=janela
            )
            return

        resultados = buscar_clientes(clientes, texto)

        if not resultados:
            combo_resultados["values"] = []
            combo_resultados.set("")
            messagebox.showerror(
                "Erro",
                "Cliente não encontrado.",
                parent=janela
            )
            return

        rotulos = []
        for cliente in resultados:
            rotulos.append(rotulo_cliente(cliente))

        combo_resultados["values"] = rotulos
        combo_resultados.current(0)
        status.set(f"{len(resultados)} cliente(s) encontrado(s). Confira antes de gerar.")

    def gerar_cobranca():
        if not clientes:
            messagebox.showwarning(
                "Aviso",
                "Carregue uma planilha primeiro.",
                parent=janela
            )
            return

        indice = combo_resultados.current()

        if indice == -1:
            messagebox.showwarning(
                "Aviso",
                "Busque e selecione um cliente primeiro.",
                parent=janela
            )
            return

        resultado = resultados[indice]

        try:
            modelo = carregar_modelo()
        except OSError as erro:
            messagebox.showerror(
                "Erro",
                f"Não foi possível ler o modelo de mensagem.\n\n{erro}",
                parent=janela
            )
            return

        mensagem = gerar_mensagem(resultado, modelo)
        problemas = verificar_problemas(resultado)

        janela_mensagem = tk.Toplevel(janela)
        janela_mensagem.title("Mensagem de cobrança")
        janela_mensagem.geometry("640x650")
        janela_mensagem.minsize(560, 400)
        janela_mensagem.configure(bg="#f4f6f8")

        cabecalho = ttk.Frame(
            janela_mensagem,
            padding=(18, 16, 18, 8)
        )
        cabecalho.pack(fill="x")

        ttk.Label(
            cabecalho,
            text="Mensagem de cobrança",
            style="Titulo.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            cabecalho,
            text="Confira o conteúdo antes de copiar.",
            style="Subtitulo.TLabel"
        ).pack(anchor="w", pady=(4, 0))

        if problemas:
            ttk.Label(
                cabecalho,
                text="Atenção: " + " ".join(problemas),
                style="Aviso.TLabel",
                wraplength=540
            ).pack(anchor="w", pady=(8, 0))

        area_texto = ttk.Frame(
            janela_mensagem,
            padding=(18, 8, 18, 12)
        )
        area_texto.pack(fill="both", expand=True)

        texto = tk.Text(
            area_texto,
            height=16,
            wrap="word",
            font=("Segoe UI", 10),
            padx=12,
            pady=12,
            undo=True,
            relief="solid",
            borderwidth=1,
            background="#ffffff",
            foreground="#263238",
            insertbackground="#263238"
        )

        barra_rolagem = ttk.Scrollbar(
            area_texto,
            orient="vertical",
            command=texto.yview
        )
        texto.configure(yscrollcommand=barra_rolagem.set)

        barra_rolagem.pack(side="right", fill="y")
        texto.pack(side="left", fill="both", expand=True)
        texto.insert("1.0", mensagem)
        # O texto inicial não entra no histórico do Ctrl+Z.
        texto.edit_reset()

        status_mensagem = tk.StringVar(value="")

        def texto_atual():
            # Usa o que está na tela, com as edições feitas pela pessoa.
            return texto.get("1.0", "end-1c")

        def copiar_para_area_de_transferencia(conteudo):
            janela_mensagem.clipboard_clear()
            janela_mensagem.clipboard_append(conteudo)
            janela_mensagem.update()

        agendamento_copiar = None

        def restaurar_botao_copiar():
            nonlocal agendamento_copiar
            agendamento_copiar = None
            botao_copiar.configure(text="Copiar mensagem")

        def copiar_mensagem():
            nonlocal agendamento_copiar
            copiar_para_area_de_transferencia(texto_atual())
            botao_copiar.configure(text="Copiado!")

            # Cancela a volta agendada por um clique anterior e conta
            # os 2 segundos de novo a partir deste clique.
            if agendamento_copiar is not None:
                janela_mensagem.after_cancel(agendamento_copiar)

            agendamento_copiar = janela_mensagem.after(2000, restaurar_botao_copiar)

        def abrir_whatsapp():
            link = link_whatsapp(resultado.telefone, texto_atual())

            if not link:
                status_mensagem.set(
                    "Telefone ausente ou em formato desconhecido. "
                    "Use Copiar mensagem e envie manualmente."
                )
                return

            webbrowser.open(link)
            status_mensagem.set("Abrindo o WhatsApp. Confira a conversa e envie por lá.")

        def abrir_email():
            destinatario = resultado.email
            link = link_email(texto_atual(), destinatario=destinatario)

            # O Windows não abre links "mailto:" muito longos.
            # Nesse caso, a mensagem vai para a área de transferência.
            if len(link) > 2000:
                copiar_para_area_de_transferencia(texto_atual())
                webbrowser.open(link_email("", destinatario=destinatario))
                status_mensagem.set(
                    "Mensagem longa: ela foi copiada. Cole no corpo do e-mail."
                )
                return

            webbrowser.open(link)

            if destinatario:
                status_mensagem.set(f"Abrindo o e-mail para {destinatario}. Confira e envie.")
            else:
                status_mensagem.set(
                    "Cliente sem e-mail na planilha: preencha o destinatário e envie."
                )

        rodape = ttk.Frame(
            janela_mensagem,
            padding=(18, 0, 18, 16)
        )
        # Empacotado antes da área de texto, para os botões
        # nunca serem espremidos quando a janela for menor.
        rodape.pack(side="bottom", fill="x", before=area_texto)

        ttk.Label(
            rodape,
            textvariable=status_mensagem,
            style="Subtitulo.TLabel",
            wraplength=600
        ).pack(anchor="w", pady=(0, 8))

        botoes = ttk.Frame(rodape)
        botoes.pack(fill="x")

        botao_copiar = ttk.Button(
            botoes,
            text="Copiar mensagem",
            style="Destaque.TButton",
            width=16,  # largura fixa: não muda quando vira "Copiado!"
            command=copiar_mensagem
        )
        botao_copiar.pack(side="right")

        ttk.Button(
            botoes,
            text="Abrir no WhatsApp",
            command=abrir_whatsapp
        ).pack(side="right", padx=(0, 8))

        ttk.Button(
            botoes,
            text="Abrir no e-mail",
            command=abrir_email
        ).pack(side="right", padx=(0, 8))

        texto.focus_set()

    def abrir_editor_modelo():
        try:
            modelo = carregar_modelo()
        except OSError as erro:
            messagebox.showerror(
                "Erro",
                f"Não foi possível ler o modelo de mensagem.\n\n{erro}",
                parent=janela
            )
            return

        editor = tk.Toplevel(janela)
        editor.title("Editar modelo de mensagem")
        editor.geometry("740x720")
        editor.minsize(700, 450)
        editor.configure(bg="#f4f6f8")

        cabecalho_editor = ttk.Frame(
            editor,
            padding=(18, 16, 18, 8)
        )
        cabecalho_editor.pack(fill="x")

        ttk.Label(
            cabecalho_editor,
            text="Modelo de mensagem",
            style="Titulo.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            cabecalho_editor,
            text="Clique numa tag para inserir no ponto onde está o cursor.",
            style="Subtitulo.TLabel"
        ).pack(anchor="w", pady=(4, 0))

        # Tags montadas a partir das regras do mensagem_service:
        # um filtro ou máscara novo lá aparece aqui sozinho.
        tags_variaveis = list(VARIAVEIS)
        tags_filtros = [f"nome|{filtro}" for filtro in FILTROS]
        tags_filtros += [f"{variavel}|mascara" for variavel in MASCARAS]

        def criar_linha_de_tags(titulo, tags):
            linha = ttk.Frame(cabecalho_editor)
            linha.pack(anchor="w", pady=(8, 0))

            ttk.Label(
                linha,
                text=titulo,
                width=12
            ).pack(side="left")

            for tag in tags:
                ttk.Button(
                    linha,
                    text="{" + tag + "}",
                    style="Tag.TButton",
                    command=lambda tag=tag: inserir_tag(tag)
                ).pack(side="left", padx=(0, 6))

        criar_linha_de_tags("Variáveis:", tags_variaveis)
        criar_linha_de_tags("Com filtro:", tags_filtros)

        area_editor = ttk.Frame(
            editor,
            padding=(18, 8, 18, 12)
        )
        area_editor.pack(fill="both", expand=True)

        texto_modelo = tk.Text(
            area_editor,
            height=14,
            wrap="word",
            font=("Segoe UI", 10),
            padx=12,
            pady=12,
            undo=True,
            relief="solid",
            borderwidth=1,
            background="#ffffff",
            foreground="#263238",
            insertbackground="#263238"
        )

        rolagem_editor = ttk.Scrollbar(
            area_editor,
            orient="vertical",
            command=texto_modelo.yview
        )
        texto_modelo.configure(yscrollcommand=rolagem_editor.set)

        rolagem_editor.pack(side="right", fill="y")
        texto_modelo.pack(side="left", fill="both", expand=True)
        texto_modelo.insert("1.0", modelo)
        # O texto inicial não entra no histórico do Ctrl+Z.
        texto_modelo.edit_reset()

        texto_modelo.tag_configure(
            "tag_ok",
            foreground="#1769aa",
            background="#e8f1fb"
        )
        texto_modelo.tag_configure(
            "tag_erro",
            foreground="#b42318",
            background="#fdecea",
            underline=True
        )

        status_editor = tk.StringVar(value=f"Arquivo: {caminho_modelo()}")
        aviso_tags = tk.StringVar(value="")

        def destacar_tags():
            texto_modelo.tag_remove("tag_ok", "1.0", "end")
            texto_modelo.tag_remove("tag_erro", "1.0", "end")

            conteudo = texto_modelo.get("1.0", "end-1c")
            desconhecidas = []

            # Procura tudo que está entre chaves, como {nome|primeiro}
            for encontrada in re.finditer(r"\{([^{}]*)\}", conteudo):
                inicio = f"1.0+{encontrada.start()}c"
                fim = f"1.0+{encontrada.end()}c"

                if tag_valida(encontrada.group(1)):
                    texto_modelo.tag_add("tag_ok", inicio, fim)
                else:
                    texto_modelo.tag_add("tag_erro", inicio, fim)
                    if encontrada.group(0) not in desconhecidas:
                        desconhecidas.append(encontrada.group(0))

            if desconhecidas:
                aviso_tags.set("Tag desconhecida: " + ", ".join(desconhecidas))
            else:
                aviso_tags.set("")

        def ao_modificar(evento=None):
            destacar_tags()
            texto_modelo.edit_modified(False)

        def inserir_tag(tag):
            texto_modelo.insert("insert", "{" + tag + "}")
            texto_modelo.focus_set()

        texto_modelo.bind("<<Modified>>", ao_modificar)
        destacar_tags()

        def salvar():
            try:
                salvar_modelo(texto_modelo.get("1.0", "end-1c"))
            except OSError as erro:
                status_editor.set(f"Erro ao salvar: {erro}")
                return

            status_editor.set("Modelo salvo. As próximas cobranças já usam este texto.")

        def restaurar_padrao():
            # Agrupa apagar + inserir num passo só: um Ctrl+Z desfaz tudo.
            texto_modelo.configure(autoseparators=False)
            texto_modelo.edit_separator()
            texto_modelo.delete("1.0", "end")
            texto_modelo.insert("1.0", MODELO_PADRAO)
            texto_modelo.edit_separator()
            texto_modelo.configure(autoseparators=True)
            status_editor.set("Modelo de exemplo carregado. Clique em Salvar para usar.")

        rodape_editor = ttk.Frame(
            editor,
            padding=(18, 0, 18, 16)
        )
        # Empacotado antes da área de texto, para o rodapé (botões)
        # nunca ser espremido quando a janela for menor.
        rodape_editor.pack(side="bottom", fill="x", before=area_editor)

        ttk.Label(
            rodape_editor,
            textvariable=aviso_tags,
            style="Aviso.TLabel",
            wraplength=680
        ).pack(anchor="w")

        ttk.Label(
            rodape_editor,
            textvariable=status_editor,
            style="Subtitulo.TLabel",
            wraplength=680
        ).pack(anchor="w", pady=(0, 8))

        ttk.Button(
            rodape_editor,
            text="Salvar",
            style="Destaque.TButton",
            command=salvar
        ).pack(side="right")

        ttk.Button(
            rodape_editor,
            text="Restaurar padrão",
            command=restaurar_padrao
        ).pack(side="right", padx=(0, 8))

        texto_modelo.focus_set()

    # -------------------- JANELA PRINCIPAL --------------------

    janela = tk.Tk()
    janela.title("Gerador de Cobranças")
    janela.geometry("600x590")
    janela.minsize(540, 590)
    janela.resizable(True, True)
    janela.configure(bg="#f4f6f8")

    estilo = ttk.Style(janela)
    estilo.theme_use("clam")

    estilo.configure(
        "TFrame",
        background="#ffffff"
    )
    estilo.configure(
        "TLabel",
        background="#ffffff",
        foreground="#263238",
        font=("Segoe UI", 10)
    )
    estilo.configure(
        "Titulo.TLabel",
        font=("Segoe UI", 17, "bold"),
        foreground="#17365d",
        background="#ffffff"
    )
    estilo.configure(
        "Subtitulo.TLabel",
        font=("Segoe UI", 9),
        foreground="#667085",
        background="#ffffff"
    )
    estilo.configure(
        "Aviso.TLabel",
        font=("Segoe UI", 10, "bold"),
        foreground="#b42318",
        background="#ffffff"
    )
    estilo.configure(
        "Atual.TLabel",
        font=("Segoe UI", 10, "bold"),
        foreground="#1e7b45",
        background="#ffffff"
    )
    estilo.configure(
        "TButton",
        font=("Segoe UI", 10),
        padding=(12, 7)
    )
    estilo.configure(
        "Tag.TButton",
        font=("Consolas", 9),
        padding=(6, 3)
    )
    estilo.configure(
        "Destaque.TButton",
        font=("Segoe UI", 10, "bold"),
        padding=(14, 9),
        background="#1769aa",
        foreground="#ffffff"
    )
    estilo.map(
        "Destaque.TButton",
        background=[("active", "#12558a"), ("pressed", "#104675")],
        foreground=[("active", "#ffffff"), ("pressed", "#ffffff")]
    )
    estilo.configure(
        "TLabelframe",
        background="#ffffff",
        borderwidth=1,
        relief="solid"
    )
    estilo.configure(
        "TLabelframe.Label",
        background="#ffffff",
        foreground="#17365d",
        font=("Segoe UI", 10, "bold")
    )
    estilo.configure(
        "TEntry",
        padding=7
    )

    caminho_arquivo = tk.StringVar()
    planilha_atual = tk.StringVar(value="Nenhuma planilha carregada")
    status = tk.StringVar(value="Nenhuma planilha carregada.")

    # Área principal
    conteudo = ttk.Frame(janela, padding=20)
    conteudo.pack(fill="both", expand=True)

    # Cabeçalho
    ttk.Label(
        conteudo,
        text="Gerador de Cobranças",
        style="Titulo.TLabel"
    ).pack(anchor="w")

    ttk.Label(
        conteudo,
        text="Carregue a planilha e encontre o cliente desejado.",
        style="Subtitulo.TLabel"
    ).pack(anchor="w", pady=(3, 16))

    # Seleção da planilha
    quadro_planilha = ttk.LabelFrame(
        conteudo,
        text="  1. Planilha de clientes  ",
        padding=12
    )
    quadro_planilha.pack(fill="x", pady=(0, 12))

    ttk.Label(
        quadro_planilha,
        textvariable=planilha_atual,
        style="Atual.TLabel"
    ).pack(anchor="w", pady=(0, 8))

    linha_arquivo = ttk.Frame(quadro_planilha)
    linha_arquivo.pack(fill="x")

    entry_arquivo = ttk.Entry(
        linha_arquivo,
        textvariable=caminho_arquivo
    )
    entry_arquivo.pack(side="left", fill="x", expand=True, padx=(0, 8))

    ttk.Button(
        linha_arquivo,
        text="Procurar...",
        command=selecionar_arquivo
    ).pack(side="right")

    ttk.Button(
        quadro_planilha,
        text="Carregar planilha",
        style="Destaque.TButton",
        command=disparar_processamento
    ).pack(fill="x", pady=(10, 0))

    # Busca do cliente
    quadro_cliente = ttk.LabelFrame(
        conteudo,
        text="  2. Cliente  ",
        padding=12
    )
    quadro_cliente.pack(fill="x", pady=(0, 12))

    linha_cliente = ttk.Frame(quadro_cliente)
    linha_cliente.pack(fill="x")

    entry_buscar_clientes = ttk.Entry(
        linha_cliente
    )
    entry_buscar_clientes.pack(
        side="left",
        fill="x",
        expand=True,
        padx=(0, 8)
    )

    entry_buscar_clientes.bind(
        "<Return>",
        lambda evento: buscar_cliente_na_interface()
    )

    ttk.Button(
        linha_cliente,
        text="Buscar",
        command=buscar_cliente_na_interface
    ).pack(side="right")

    combo_resultados = ttk.Combobox(
        quadro_cliente,
        state="readonly"
    )
    combo_resultados.pack(fill="x", pady=(10, 0))

    ttk.Button(
        quadro_cliente,
        text="Gerar cobrança",
        style="Destaque.TButton",
        command=gerar_cobranca
    ).pack(fill="x", pady=(10, 0))

    ttk.Button(
        conteudo,
        text="Editar modelo de mensagem",
        command=abrir_editor_modelo
    ).pack(fill="x", pady=(0, 8))

    # Status
    ttk.Label(
        conteudo,
        textvariable=status,
        style="Subtitulo.TLabel"
    ).pack(anchor="w", pady=(2, 0))

    # Abre já com a última planilha usada, se ela ainda existir.
    janela.after(0, carregar_ultima_planilha)

    janela.mainloop()
