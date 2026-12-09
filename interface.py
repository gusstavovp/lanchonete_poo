# Telas da lanchonete feitas com Tkinter.

import tkinter as tk
from datetime import date
from tkinter import font, messagebox, ttk

from modelo import Adicional, Bebida, Combo, Lanche, PedidoBalcao, PedidoDelivery


FUNDO = "#ECE9D8"
ERRO = "#9D2020"


def aplicar_tema(janela):
    # Define as cores, a fonte e o estilo dos controles.
    janela.configure(background=FUNDO)
    janela.option_add("*Font", "TkDefaultFont")
    janela.option_add("*Background", FUNDO)
    janela.option_add("*Listbox.Background", "white")
    janela.option_add("*Checkbutton.foreground", "black")
    janela.option_add("*Checkbutton.activeForeground", "black")
    janela.option_add("*Checkbutton.activeBackground", FUNDO)
    janela.option_add("*Checkbutton.selectColor", "white")
    janela.option_add("*Checkbutton.disabledForeground", "#666666")
    font.nametofont("TkDefaultFont").configure(family="Tahoma", size=10)
    tema = ttk.Style(janela)
    if "winnative" in tema.theme_names():
        tema.theme_use("winnative")
    else:
        tema.theme_use("default")
    tema.configure("TButton", padding=(8, 4))


def rotulo(caixa, texto):
    # Coloca um texto de identificação acima de um campo.
    tk.Label(caixa, text=texto).pack(anchor="w", pady=(0, 4))


def seletor(caixa, valor, opcoes):
    # Cria uma caixa para escolher entre as opções disponíveis.
    return ttk.Combobox(caixa, textvariable=valor, values=opcoes, state="readonly")


def criar_lista(caixa, altura):
    # Lista com rolagem para os itens e textos mais longos.
    quadro = tk.Frame(caixa)
    quadro.pack(fill="x", pady=(0, 8))
    lista = tk.Listbox(quadro, height=altura, exportselection=False)
    vertical = ttk.Scrollbar(quadro, orient="vertical", command=lista.yview)
    horizontal = ttk.Scrollbar(quadro, orient="horizontal", command=lista.xview)
    lista.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
    lista.grid(row=0, column=0, sticky="nsew")
    vertical.grid(row=0, column=1, sticky="ns")
    horizontal.grid(row=1, column=0, sticky="ew")
    quadro.columnconfigure(0, weight=1)
    return lista


def titulo(tela, texto, legenda):
    # Mostra o título da tela e uma breve descrição.
    tk.Label(tela, text=texto, font=("Tahoma", 12, "bold")).pack(anchor="w")
    tk.Label(tela, text=legenda, wraplength=420, justify="left").pack(
        anchor="w", pady=(0, 12))


def reais(valor):
    # Formata um valor como moeda em reais.
    return "R$ " + f"{valor:.2f}".replace(".", ",")


class App(tk.Tk):

    # Janela principal que controla a troca de telas.
    def __init__(self, sistema):
        # Prepara a janela, a rolagem e a tela de login.
        super().__init__()
        self.title("Lanchonete")
        self.geometry("510x330")
        self.minsize(510, 250)
        aplicar_tema(self)
        corpo = tk.Frame(self)
        corpo.pack(fill="both", expand=True, padx=2, pady=(0, 2))
        self.area = tk.Canvas(corpo, width=506, height=296, background=FUNDO,
                              highlightthickness=0)
        self.area.pack(side="left", fill="both", expand=True)
        self.rolagem = ttk.Scrollbar(corpo, orient="vertical", command=self.area.yview)
        self.area.configure(yscrollcommand=self.rolagem.set)
        self.conteudo = tk.Frame(self.area)
        self.pagina = self.area.create_window(0, 0, window=self.conteudo, anchor="nw")
        self.area.bind("<Configure>", self.ajustar_area)
        self.conteudo.bind("<Configure>", self.ajustar_area)
        self.bind("<MouseWheel>", self.rolar_area)
        self.sistema = sistema
        self.tela_atual = None
        self.ajuste_pendente = None
        self.mostrar(TelaLogin)

    def mostrar(self, classe_tela=None, pedido=None):
        # Abre a tela solicitada, respeitando o perfil conectado.
        funcionario = self.sistema.funcionario_atual
        telas_permitidas = (TelaLogin,)
        if funcionario is not None:
            if funcionario.perfil == "atendente":
                telas_permitidas = (TelaNovoPedido, TelaFechamento, TelaRelatorio, TelaLogin)
            elif funcionario.perfil == "cozinha":
                telas_permitidas = (TelaCozinha, TelaLogin)

        if classe_tela not in telas_permitidas:
            classe_tela = telas_permitidas[0]

        if self.tela_atual is not None:
            self.tela_atual.destroy()
        if classe_tela == TelaFechamento:
            self.tela_atual = TelaFechamento(self, pedido)
        else:
            self.tela_atual = classe_tela(self)
        self.tela_atual.pack(fill="both", expand=True)
        self.area.yview_moveto(0)
        self.agendar_ajuste()

    def agendar_ajuste(self):
        # Agenda um ajuste de tamanho sem acumular chamadas.
        if self.ajuste_pendente is None:
            self.ajuste_pendente = self.after_idle(self.ajustar_altura)

    def destroy(self):
        # Cancela o ajuste pendente antes de fechar a janela.
        if self.ajuste_pendente is not None:
            self.after_cancel(self.ajuste_pendente)
            self.ajuste_pendente = None
        super().destroy()

    def ajustar_altura(self):
        # Ajusta a altura da janela sem ultrapassar a tela.
        self.ajuste_pendente = None
        if self.state() == "normal":
            self.update_idletasks()
            largura = self.winfo_width()
            altura_disponivel = self.winfo_screenheight() - max(0, self.winfo_y()) - 60
            altura = min(self.tela_atual.winfo_reqheight() + 4,
                         altura_disponivel)
            altura = max(250, altura)
            self.area.configure(height=altura)
            self.geometry(f"{largura}x{altura}")

    def ajustar_area(self, evento=None):
        # Ajusta a largura do conteúdo e a barra de rolagem.
        altura = self.conteudo.winfo_reqheight()
        largura = self.area.winfo_width()
        self.area.itemconfigure(self.pagina, width=largura)
        self.area.configure(scrollregion=(0, 0, largura, altura))
        if altura > self.area.winfo_height():
            self.rolagem.pack(side="right", fill="y", before=self.area)
        else:
            self.rolagem.pack_forget()

    def rolar_area(self, evento):
        # Rola a tela com o mouse sem interferir nas listas.
        if self.rolagem.winfo_ismapped() and not isinstance(evento.widget, (tk.Listbox, ttk.Combobox)):
            self.area.yview_scroll(-int(evento.delta / 120), "units")

    def sair(self):
        # Encerra o acesso e volta ao login.
        self.sistema.funcionario_atual = None
        self.mostrar(TelaLogin)


class TelaLogin(tk.Frame):

    # Tela para entrar com usuário e senha.
    def __init__(self, app):
        # Monta os campos de acesso e os eventos de teclado.
        super().__init__(app.conteudo, padx=20, pady=17)
        self.app = app
        titulo(self, "Login", "Entre com seu usuário e senha.")
        self.nome_usuario = tk.StringVar()
        rotulo(self, "Usuário")
        self.usuario = ttk.Entry(self, textvariable=self.nome_usuario)
        self.usuario.pack(fill="x", pady=(0, 10))
        rotulo(self, "Senha")
        self.senha = ttk.Entry(self, show="*")
        self.senha.pack(fill="x", pady=(0, 10))
        self.botao_entrar = ttk.Button(self, text="Entrar", command=self.entrar)
        self.botao_entrar.pack(anchor="w")
        self.aviso = tk.Label(self, anchor="w", wraplength=420, justify="left")
        self.aviso.pack(fill="x", pady=(9, 0))
        self.nome_usuario.trace_add("write", self.atualizar_acesso)
        self.senha.bind("<Return>", self.entrar)
        self.usuario.bind("<Return>", self.focar_senha)
        self.atualizar_acesso()
        self.usuario.focus_set()

    def focar_senha(self, evento):
        # Passa para o campo de senha ao pressionar Enter.
        self.senha.focus_set()

    def atualizar_acesso(self, nome_variavel=None, indice=None, operacao=None):
        # Atualiza os campos e o aviso conforme o estado da conta.
        funcionario = self.app.sistema.buscar_funcionario(self.nome_usuario.get())
        estado = "normal"
        cor = "black"
        mensagem = "A conta é bloqueada após três senhas erradas seguidas."
        if funcionario is not None and funcionario.bloqueado:
            estado = "disabled"
            cor = ERRO
            mensagem = "Conta bloqueada após 3 senhas erradas. Use outra conta."
        elif funcionario is not None and funcionario.tentativas:
            restantes = funcionario.MAX_TENTATIVAS - funcionario.tentativas
            cor = ERRO
            mensagem = f"Tentativas restantes: {restantes}."
        if estado == "disabled":
            self.senha.configure(state="normal")
            self.senha.delete(0, "end")
        self.senha.configure(state=estado)
        self.botao_entrar.configure(state=estado)
        self.aviso.configure(text=mensagem, foreground=cor)

    def entrar(self, evento=None):
        # Tenta o login e abre a tela do perfil ou mostra o erro.
        sistema = self.app.sistema
        try:
            entrou = sistema.login(self.usuario.get(), self.senha.get())
        except ValueError as erro:
            self.atualizar_acesso()
            self.usuario.focus_set()
            messagebox.showerror("Login", str(erro), parent=self)
            return
        if not entrou:
            self.senha.delete(0, "end")
            self.atualizar_acesso()
            self.senha.focus_set()
            messagebox.showerror("Login", "Usuário ou senha incorretos.", parent=self)
            return
        self.app.mostrar()


class TelaNovoPedido(tk.Frame):

    # Tela para escolher produtos e montar o pedido.
    def __init__(self, app):
        # Inicia o rascunho e monta os controles do pedido.
        super().__init__(app.conteudo, padx=20, pady=17)
        self.app = app
        self.itens = []
        titulo(self, "Novo pedido", "Atendente")
        self.criar_campos_entrega()
        self.criar_cardapio()
        self.criar_campos_combo()
        self.criar_opcoes_item()
        self.criar_lista_pedido()
        self.criar_botoes()
        self.atualizar_opcoes()

    def criar_campos_entrega(self):
        # Cria a escolha entre balcão e delivery e o campo de endereço.
        self.tipo = tk.StringVar(value="Balcão")
        rotulo(self, "Tipo de pedido")
        self.seletor_tipo = seletor(self, self.tipo, ["Balcão", "Delivery"])
        self.seletor_tipo.pack(fill="x", pady=(0, 10))
        self.campos_entrega = tk.Frame(self)
        rotulo(self.campos_entrega, "Endereço")
        self.endereco = ttk.Entry(self.campos_entrega)
        self.endereco.pack(fill="x")
        rotulo(self.campos_entrega, "A taxa de entrega será incluída na revisão.")
        self.tipo.trace_add("write", self.atualizar_endereco)

    def criar_cardapio(self):
        # Lista os produtos disponíveis e seus preços.
        rotulo(self, "Cardápio")
        self.cardapio = criar_lista(self, 5)
        self.cardapio.bind("<<ListboxSelect>>", self.atualizar_opcoes)
        for item in self.app.sistema.cardapio:
            self.cardapio.insert("end", f"{item.nome} - {reais(item.preco_final())}")

    def criar_campos_combo(self):
        # Cria as escolhas de lanche e bebida para o combo.
        self.combo_ativo = tk.BooleanVar(value=False)
        tk.Checkbutton(self, text="Montar combo (-10%)", variable=self.combo_ativo,
                       command=self.atualizar_combo).pack(anchor="w")
        self.campos_combo = tk.Frame(self)
        self.lanches = {}
        self.bebidas = {}
        for item in self.app.sistema.cardapio:
            if isinstance(item, Lanche):
                self.lanches[item.nome] = item
            elif isinstance(item, Bebida):
                self.bebidas[item.nome] = item

        self.lanche_combo = tk.StringVar(value="Escolher lanche")
        self.bebida_combo = tk.StringVar(value="Escolher bebida")
        campo_lanche = tk.Frame(self.campos_combo)
        campo_lanche.pack(side="left", padx=(0, 12))
        rotulo(campo_lanche, "Lanche")
        seletor(campo_lanche, self.lanche_combo, list(self.lanches)).pack(anchor="w")

        campo_bebida = tk.Frame(self.campos_combo)
        campo_bebida.pack(side="left", padx=(0, 12))
        rotulo(campo_bebida, "Bebida")
        seletor(campo_bebida, self.bebida_combo, list(self.bebidas)).pack(anchor="w")

    def criar_opcoes_item(self):
        # Cria as opções de adicionais e tamanho da bebida.
        self.opcoes = tk.Frame(self)
        self.opcoes.pack(fill="x", pady=(6, 9))
        rotulo(self.opcoes, "Adicionais do lanche")
        self.bacon = tk.BooleanVar(value=False)
        self.ovo = tk.BooleanVar(value=False)
        self.opcao_bacon = tk.Checkbutton(self.opcoes, text="Bacon (+ R$ 2,50)",
                                         variable=self.bacon, padx=8, pady=4)
        self.opcao_bacon.pack(side="left", padx=(0, 8))
        self.opcao_ovo = tk.Checkbutton(self.opcoes, text="Ovo (+ R$ 2,00)",
                                       variable=self.ovo, padx=8, pady=4)
        self.opcao_ovo.pack(side="left", padx=(0, 8))
        rotulo(self, "Tamanho da bebida")
        self.tamanho = tk.StringVar(value="P")
        self.seletor_tamanho = seletor(self, self.tamanho, ["P", "M", "G"])
        self.seletor_tamanho.pack(fill="x", pady=(0, 9))
        self.botao_adicionar = ttk.Button(self, text="Adicionar item", command=self.adicionar)
        self.botao_adicionar.pack(anchor="w", pady=(0, 10))

    def criar_lista_pedido(self):
        # Cria a lista de itens do pedido e o subtotal.
        rotulo(self, "Itens do pedido")
        self.lista = criar_lista(self, 1)
        ttk.Button(self, text="Remover item", command=self.remover).pack(anchor="w")
        self.subtotal = tk.Label(self, text="Subtotal dos itens: R$ 0,00",
                                 font=("Tahoma", 10, "bold"))
        self.subtotal.pack(anchor="w", pady=(8, 0))

    def criar_botoes(self):
        # Cria os botões de revisão, relatório e saída.
        botoes = tk.Frame(self)
        botoes.pack(fill="x", pady=(9, 0))
        ttk.Button(botoes, text="Revisar pedido", command=self.revisar).pack(side="left", padx=(0, 8))
        ttk.Button(botoes, text="Relatório do dia", command=self.abrir_relatorio).pack(side="left", padx=(0, 8))
        ttk.Button(botoes, text="Sair", command=self.sair).pack(side="left")

    def sair(self):
        # Confirma o descarte dos itens antes de sair.
        if self.itens:
            descartar = messagebox.askyesno(
                "Pedido", "Descartar o pedido em montagem e sair?", parent=self)
            if not descartar:
                return
        self.app.sair()

    def atualizar_endereco(self, nome_variavel=None, indice=None, operacao=None):
        # Mostra o endereço apenas quando o pedido é delivery.
        if self.tipo.get() == "Delivery":
            self.campos_entrega.pack(fill="x", after=self.seletor_tipo, pady=(0, 10))
        else:
            self.campos_entrega.pack_forget()
        self.app.agendar_ajuste()

    def atualizar_combo(self):
        # Alterna entre produto avulso e montagem de combo.
        if self.combo_ativo.get():
            self.campos_combo.pack(fill="x", before=self.opcoes)
            self.cardapio.configure(state="disabled")
            self.botao_adicionar.configure(text="Adicionar combo")
        else:
            self.campos_combo.pack_forget()
            self.cardapio.configure(state="normal")
            self.botao_adicionar.configure(text="Adicionar item")
        self.atualizar_opcoes()
        self.app.agendar_ajuste()

    def atualizar_opcoes(self, evento=None):
        # Habilita adicionais e tamanho conforme o produto escolhido.
        tem_lanche = False
        tem_bebida = False
        if self.combo_ativo.get():
            tem_lanche = True
            tem_bebida = True
        else:
            selecao = self.cardapio.curselection()
            if selecao:
                produto = self.app.sistema.cardapio[selecao[0]]
                tem_lanche = isinstance(produto, (Lanche, Combo))
                tem_bebida = isinstance(produto, (Bebida, Combo))

        if tem_lanche:
            estado_adicionais = "normal"
        else:
            estado_adicionais = "disabled"
            self.bacon.set(False)
            self.ovo.set(False)
        self.opcao_bacon.configure(state=estado_adicionais)
        self.opcao_ovo.configure(state=estado_adicionais)

        if tem_bebida:
            self.seletor_tamanho.configure(state="readonly")
        else:
            self.seletor_tamanho.configure(state="disabled")
            self.tamanho.set("P")

    def ajustar_lista(self):
        # Atualiza a altura da lista e o subtotal dos itens.
        self.lista.configure(height=max(1, min(3, self.lista.size())))
        subtotal = 0.0
        for item in self.itens:
            subtotal += item.preco_final()
        self.subtotal.configure(text="Subtotal dos itens: " + reais(subtotal))
        self.app.agendar_ajuste()

    def adicionar(self):
        # Monta o produto escolhido e adiciona ao pedido.
        if self.combo_ativo.get():
            lanche = self.lanches.get(self.lanche_combo.get())
            bebida = self.bebidas.get(self.bebida_combo.get())
            if lanche is None or bebida is None:
                messagebox.showerror("Combo", "Escolha um lanche e uma bebida.", parent=self)
                return
            lanche_personalizado = self.montar_lanche(lanche)
            bebida_personalizada = self.montar_bebida(bebida)
            item = Combo(6, "Combo", lanche_personalizado, bebida_personalizada)
        else:
            selecao = self.cardapio.curselection()
            if not selecao:
                messagebox.showerror("Pedido", "Selecione um item do cardápio.", parent=self)
                return
            base = self.app.sistema.cardapio[selecao[0]]
            if isinstance(base, Lanche):
                item = self.montar_lanche(base)
            elif isinstance(base, Combo):
                lanche = self.montar_lanche(base.lanche)
                bebida = self.montar_bebida(base.bebida)
                item = Combo(base.codigo, base.nome, lanche, bebida)
            else:
                item = self.montar_bebida(base)

        self.itens.append(item)
        self.lista.insert("end", descricao(item))
        self.ajustar_lista()

    def montar_lanche(self, base):
        # Cria uma cópia com os adicionais, sem mudar o cardápio.
        lanche = Lanche(base.codigo, base.nome, base.preco_base)
        if self.bacon.get():
            lanche.adicionais.append(Adicional("Bacon", 2.50))
        if self.ovo.get():
            lanche.adicionais.append(Adicional("Ovo", 2.00))
        return lanche

    def montar_bebida(self, base):
        # Cria uma cópia com o tamanho escolhido.
        return Bebida(base.codigo, base.nome, base.preco_base, self.tamanho.get())

    def remover(self):
        # Retira o item selecionado do pedido e da lista.
        selecao = self.lista.curselection()
        if not selecao:
            messagebox.showerror("Pedido", "Selecione um item do pedido para remover.", parent=self)
            return
        if selecao:
            indice = selecao[0]
            self.itens.pop(indice)
            self.lista.delete(indice)
            self.ajustar_lista()

    def revisar(self):
        # Valida o rascunho e abre a revisão do pedido.
        if not self.itens:
            messagebox.showerror("Pedido", "Adicione pelo menos um item.", parent=self)
            return
        numero = len(self.app.sistema.pedidos) + 1
        try:
            if self.tipo.get() == "Delivery":
                pedido = PedidoDelivery(numero, self.endereco.get())
            else:
                pedido = PedidoBalcao(numero)
        except ValueError as erro:
            messagebox.showerror("Pedido", str(erro), parent=self)
            return
        pedido.itens = self.itens
        self.app.mostrar(TelaFechamento, pedido)

    def abrir_relatorio(self):
        # Abre o relatório, confirmando o descarte se houver itens.
        if self.itens:
            descartar = messagebox.askyesno(
                "Pedido", "Descartar o pedido em montagem?", parent=self)
            if not descartar:
                return
        self.app.mostrar(TelaRelatorio)


def descricao(item):
    # Texto do item com tamanho, adicionais e preço.
    texto = item.nome
    lanche = None
    bebida = None
    if isinstance(item, Combo):
        lanche = item.lanche
        bebida = item.bebida
        texto += f" de {lanche.nome} e {bebida.nome}"
    elif isinstance(item, Lanche):
        lanche = item
    else:
        bebida = item
    if bebida is not None:
        texto += " (" + bebida.tamanho + ")"
    if lanche is not None:
        for adicional in lanche.adicionais:
            texto += " + " + adicional.nome
    return texto + " - " + reais(item.preco_final())


class TelaFechamento(tk.Frame):

    # Tela de revisão e confirmação do pedido.
    def __init__(self, app, pedido):
        # Mostra os itens, a entrega e os valores para revisão.
        super().__init__(app.conteudo, padx=20, pady=17)
        self.app = app
        self.pedido = pedido
        legenda = f"Pedido Nº {pedido.numero} | Balcão"
        if isinstance(pedido, PedidoDelivery):
            legenda = f"Pedido Nº {pedido.numero} | Delivery | {pedido.endereco}"
        titulo(self, "Fechamento do pedido", legenda)
        rotulo(self, "Itens do pedido")
        lista = criar_lista(self, min(6, len(pedido.itens)))
        for item in pedido.itens:
            lista.insert("end", descricao(item))
        lista.selection_set(0)

        tk.Label(self, text="Subtotal: " + reais(pedido.calcular_subtotal())).pack(anchor="w", pady=(0, 6))
        tk.Label(self, text="Taxa de entrega: " + reais(pedido.taxa())).pack(anchor="w", pady=(0, 6))
        tk.Label(self, text="Total: " + reais(pedido.calcular_total()),
                 font=("Tahoma", -19, "bold")).pack(anchor="w")

        botoes = tk.Frame(self)
        botoes.pack(fill="x", pady=8)
        ttk.Button(botoes, text="Confirmar pedido", command=self.confirmar).pack(side="left")
        ttk.Button(botoes, text="Voltar", command=self.voltar).pack(side="left", padx=5)

    def confirmar(self):
        # Registra o pedido e libera a tela para o próximo.
        try:
            self.app.sistema.cadastrar_pedido(self.pedido)
        except ValueError as erro:
            messagebox.showerror("Pedido", str(erro), parent=self)
            return
        messagebox.showinfo("Pedido", f"Pedido Nº {self.pedido.numero} confirmado e enviado à cozinha.", parent=self)
        self.app.mostrar(TelaNovoPedido)

    def voltar(self):
        # Volta à montagem com os itens e a entrega preenchidos.
        self.app.mostrar(TelaNovoPedido)
        nova_tela = self.app.tela_atual
        nova_tela.itens = self.pedido.itens
        for item in nova_tela.itens:
            nova_tela.lista.insert("end", descricao(item))
        nova_tela.ajustar_lista()
        if isinstance(self.pedido, PedidoDelivery):
            nova_tela.tipo.set("Delivery")
            nova_tela.endereco.insert(0, self.pedido.endereco)


class TelaCozinha(tk.Frame):

    # Tela para consultar pedidos e avançar o preparo.
    def __init__(self, app):
        # Monta a lista de pedidos, os detalhes e as ações.
        super().__init__(app.conteudo, padx=20, pady=17)
        self.app = app
        titulo(self, "Painel da cozinha", "Cozinha")
        rotulo(self, "Pedidos")
        self.lista = criar_lista(self, 1)
        self.lista.bind("<<ListboxSelect>>", self.mostrar_itens)
        self.entrega = tk.Label(self, text="", wraplength=420, justify="left")
        self.entrega.pack(anchor="w", pady=(0, 8))
        self.detalhes = tk.Label(self, text="", wraplength=420, justify="left")
        self.detalhes.pack(anchor="w", pady=(0, 8))
        rotulo(self, "Itens do pedido selecionado")
        self.itens = criar_lista(self, 1)
        self.proximo = tk.Label(self, text="Selecione um pedido.")
        self.proximo.pack(anchor="w", pady=(6, 0))
        botoes = tk.Frame(self)
        botoes.pack(fill="x", pady=8)
        self.botao_avancar = ttk.Button(botoes, text="Avançar status", command=self.avancar,
                                        state="disabled")
        self.botao_avancar.pack(side="left")
        ttk.Button(botoes, text="Sair", command=self.sair).pack(side="left", padx=5)
        self.atualizar()
        self.mostrar_itens()

    def sair(self):
        # Volta ao login pela janela principal.
        self.app.sair()

    def atualizar(self):
        # Preenche a lista da cozinha com os pedidos registrados.
        self.lista.delete(0, "end")
        for pedido in self.app.sistema.pedidos:
            taxa = reais(pedido.taxa())
            linha = f"Nº {pedido.numero} | {pedido.status} | Taxa {taxa}"
            self.lista.insert("end", linha)
        self.lista.configure(height=max(1, min(5, self.lista.size())))

    def mostrar_itens(self, evento=None):
        # Mostra os detalhes e a próxima etapa do pedido selecionado.
        self.itens.delete(0, "end")
        self.entrega.configure(text="")
        self.detalhes.configure(text="")
        self.botao_avancar.configure(state="disabled")
        self.proximo.configure(text="Selecione um pedido.")
        if self.lista.size() == 0:
            self.proximo.configure(text="Nenhum pedido recebido.")
        selecao = self.lista.curselection()
        if selecao:
            pedido = self.app.sistema.pedidos[selecao[0]]
            if isinstance(pedido, PedidoDelivery):
                self.entrega.configure(text="Delivery - Endereço: " + pedido.endereco)
            else:
                self.entrega.configure(text="Balcão - Retirada no local.")
            atendente = pedido.atendente
            if atendente is None:
                atendente = "Sem registro"
            horario = pedido.data_hora.strftime("%d/%m/%Y %H:%M")
            self.detalhes.configure(text=f"Atendente: {atendente}\nCriado em: {horario}\nTotal: {reais(pedido.total)}")
            proximo = pedido.proximo_status()
            if proximo is None:
                mensagem = "Pedido entregue."
            else:
                mensagem = f"Próximo status: {proximo}"
                self.botao_avancar.configure(state="normal")
            self.proximo.configure(text=mensagem)
            for item in pedido.itens:
                self.itens.insert("end", descricao(item))
        self.itens.configure(height=max(1, min(5, self.itens.size())))
        self.app.agendar_ajuste()

    def avancar(self):
        # Avança o status do pedido e atualiza a tela.
        selecao = self.lista.curselection()
        if not selecao:
            messagebox.showerror("Cozinha", "Selecione um pedido.", parent=self)
            return
        indice = selecao[0]
        pedido = self.app.sistema.pedidos[indice]
        try:
            pedido.avancar_status()
        except ValueError as erro:
            messagebox.showerror("Cozinha", str(erro), parent=self)
            return
        self.atualizar()
        # Mantém o pedido selecionado depois de atualizar a lista.
        self.lista.selection_set(indice)
        self.mostrar_itens()


class TelaRelatorio(tk.Frame):

    # Tela com o resumo das vendas do dia.
    def __init__(self, app):
        # Consulta o relatório e mostra os resultados do dia.
        super().__init__(app.conteudo, padx=20, pady=17)
        self.app = app
        relatorio = app.sistema.relatorio_dia()
        titulo(self, "Relatório do dia", "Atendente · " + date.today().strftime("%d/%m/%Y"))
        tk.Label(self, text=f"Pedidos fechados: {relatorio['pedidos_fechados']}").pack(anchor="w", pady=(0, 7))
        tk.Label(self, text="Total vendido: " + reais(relatorio["total_vendido"])).pack(anchor="w", pady=(0, 7))
        item = relatorio["item_mais_vendido"]
        destaque = "Nenhum"
        if item is not None:
            destaque = f"{item} ({relatorio['qtd_item_mais_vendido']} un.)"
        tk.Label(self, text="Item mais vendido: " + destaque,
                 font=("Tahoma", -14, "bold"), wraplength=420,
                 justify="left").pack(anchor="w")
        ttk.Button(self, text="Voltar", command=self.voltar).pack(anchor="w", pady=8)

    def voltar(self):
        # Volta para uma nova montagem de pedido.
        self.app.mostrar(TelaNovoPedido)
