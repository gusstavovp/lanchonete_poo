import tkinter as tk
from datetime import date
from tkinter import font, messagebox

from modelo import Adicional, Bebida, Combo, Lanche, PedidoBalcao, PedidoDelivery


FUNDO = "#ECE9D8"
AZUL = "#2458A6"
AZUL_ESCURO = "#173D79"
TEXTO = "#182B44"
ERRO = "#9D2020"


def aplicar_tema(janela):
    fonte = "Tahoma" if "Tahoma" in font.families(janela) else "TkDefaultFont"
    if fonte == "Tahoma":
        font.nametofont("TkDefaultFont", root=janela).configure(family=fonte, size=9)
        font.nametofont("TkTextFont", root=janela).configure(family=fonte, size=9)

    janela.configure(background=FUNDO)
    estilos = {
        "*background": FUNDO,
        "*foreground": TEXTO,
        "*activeBackground": "#DCE9F8",
        "*activeForeground": AZUL_ESCURO,
        "*disabledForeground": "#626A75",
        "*selectBackground": AZUL,
        "*selectForeground": "white",
        "*highlightColor": "#E4A243",
        "*highlightBackground": FUNDO,
        "*Button.relief": "raised",
        "*Button.borderWidth": 2,
        "*Button.padX": 8,
        "*Button.padY": 2,
        "*Menubutton.relief": "raised",
        "*Menubutton.borderWidth": 2,
        "*Entry.background": "#FFFFFF",
        "*Entry.disabledBackground": "#DEDCCF",
        "*Entry.relief": "sunken",
        "*Entry.borderWidth": 2,
        "*Listbox.background": "#FFFFFF",
        "*Listbox.relief": "sunken",
        "*Listbox.borderWidth": 2,
        "*Checkbutton.selectColor": "#FFFFFF",
    }
    for opcao, valor in estilos.items():
        janela.option_add(opcao, valor)


def titulo(tela, texto, legenda):
    barra = tk.Frame(tela, background=AZUL, borderwidth=2, relief="raised")
    barra.pack(fill="x")
    tk.Label(barra, text=texto, background=AZUL, foreground="white",
             font=("Tahoma", 13, "bold")).pack(anchor="w", padx=9, pady=4)
    tk.Label(tela, text=legenda, background="#D9E7FA", foreground=AZUL_ESCURO,
             anchor="w", padx=10, pady=4).pack(fill="x", pady=(0, 9))


def reais(valor):
    return "R$ " + f"{valor:.2f}".replace(".", ",")


class App(tk.Tk):
    def __init__(self, sistema):
        super().__init__()
        self.title("Lanchonete")
        self.geometry("640x690")
        self.minsize(560, 650)
        aplicar_tema(self)
        self.sistema = sistema
        self.tela_atual = None
        self.mostrar(TelaLogin)

    def mostrar(self, classe, *dados):
        if self.tela_atual is not None:
            self.tela_atual.destroy()
        funcionario = self.sistema.funcionario_atual
        if classe is not TelaLogin:
            telas_atendente = (TelaNovoPedido, TelaFechamento, TelaRelatorio)
            if funcionario is None:
                classe, dados = TelaLogin, ()
            elif funcionario.perfil == "cozinha" and classe is not TelaCozinha:
                classe, dados = TelaCozinha, ()
            elif funcionario.perfil == "atendente" and classe not in telas_atendente:
                classe, dados = TelaNovoPedido, ()
        self.tela_atual = classe(self, *dados)
        self.tela_atual.pack(fill="both", expand=True, padx=16, pady=12)

    def sair(self):
        self.sistema.funcionario_atual = None
        self.mostrar(TelaLogin)


class TelaLogin(tk.Frame):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        titulo(self, "Login", "Entre com seu usuário e senha.")
        painel = tk.LabelFrame(self, text="Identificação", padx=12, pady=10)
        painel.pack(anchor="nw", fill="x", padx=8, pady=8)
        painel.columnconfigure(1, weight=1)
        self.nome_usuario = tk.StringVar()
        tk.Label(painel, text="Usuário").grid(row=0, column=0, sticky="w", padx=(0, 10))
        self.usuario = tk.Entry(painel, textvariable=self.nome_usuario)
        self.usuario.grid(row=0, column=1, sticky="ew", pady=(0, 8))
        tk.Label(painel, text="Senha").grid(row=1, column=0, sticky="w")
        self.senha = tk.Entry(painel, show="*")
        self.senha.grid(row=1, column=1, sticky="ew")
        self.botao_entrar = tk.Button(painel, text="Entrar", command=self.entrar, default="active")
        self.botao_entrar.grid(row=2, column=1, sticky="w", pady=(10, 0))
        self.aviso = tk.Label(self, anchor="w", relief="sunken", borderwidth=1, padx=8, pady=4)
        self.aviso.pack(fill="x", padx=8)
        self.nome_usuario.trace_add("write", self.atualizar_acesso)
        self.senha.bind("<Return>", self.entrar)
        self.usuario.bind("<Return>", lambda evento: self.senha.focus_set())
        self.atualizar_acesso()
        self.usuario.focus_set()

    def atualizar_acesso(self, *_):
        funcionario = self.app.sistema.buscar_funcionario(self.nome_usuario.get())
        estado = "normal"
        cor = TEXTO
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
        if sistema.funcionario_atual.perfil == "atendente":
            self.app.mostrar(TelaNovoPedido)
        else:
            self.app.mostrar(TelaCozinha)


class TelaNovoPedido(tk.Frame):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.itens = []
        titulo(self, "Novo pedido", "Atendente")
        entrega = tk.Frame(self)
        entrega.pack(fill="x", pady=(0, 8))
        self.tipo = tk.StringVar(value="Balcão")
        tk.Label(entrega, text="Tipo de pedido").pack(side="left")
        tk.OptionMenu(entrega, self.tipo, "Balcão", "Delivery").pack(side="left", padx=(4, 12))
        self.campos_entrega = tk.Frame(entrega)
        tk.Label(self.campos_entrega, text="Endereço").pack(side="left")
        self.endereco = tk.Entry(self.campos_entrega)
        self.endereco.pack(side="left", fill="x", expand=True, padx=(4, 0))
        self.tipo.trace_add("write", self.atualizar_endereco)

        tk.Label(self, text="Cardápio").pack(anchor="w")
        self.cardapio = tk.Listbox(self, height=5, exportselection=False)
        self.cardapio.pack(fill="x")
        for item in app.sistema.cardapio:
            self.cardapio.insert("end", f"{item.nome} - {reais(item.preco_final())}")

        self.combo_ativo = tk.BooleanVar(value=False)
        tk.Checkbutton(self, text="Montar combo (-10%)", variable=self.combo_ativo,
                       command=self.atualizar_combo).pack(anchor="w")
        self.campos_combo = tk.Frame(self)
        produtos = app.sistema.cardapio
        self.lanches = {item.nome: item for item in produtos if isinstance(item, Lanche)}
        self.bebidas = {item.nome: item for item in produtos if isinstance(item, Bebida)}
        self.lanche_combo = tk.StringVar(value="Escolher lanche")
        self.bebida_combo = tk.StringVar(value="Escolher bebida")
        tk.Label(self.campos_combo, text="Lanche").pack(side="left")
        tk.OptionMenu(self.campos_combo, self.lanche_combo, "Escolher lanche", *self.lanches).pack(side="left")
        tk.Label(self.campos_combo, text="Bebida").pack(side="left", padx=(8, 0))
        tk.OptionMenu(self.campos_combo, self.bebida_combo, "Escolher bebida", *self.bebidas).pack(side="left")

        self.opcoes = tk.Frame(self)
        self.opcoes.pack(fill="x")
        opcoes = self.opcoes
        self.bacon = tk.BooleanVar(value=False)
        self.ovo = tk.BooleanVar(value=False)
        tk.Checkbutton(opcoes, text="Bacon + R$ 2,50", variable=self.bacon).pack(side="left")
        tk.Checkbutton(opcoes, text="Ovo + R$ 2,00", variable=self.ovo).pack(side="left")
        tk.Label(opcoes, text="Tamanho (bebida ou combo)").pack(side="left", padx=(8, 0))
        self.tamanho = tk.StringVar(value="P")
        tk.OptionMenu(opcoes, self.tamanho, "P", "M", "G").pack(side="left")
        self.botao_adicionar = tk.Button(self, text="Adicionar item", command=self.adicionar)
        self.botao_adicionar.pack(anchor="w")

        tk.Label(self, text="Itens do pedido").pack(anchor="w")
        self.lista = tk.Listbox(self, height=5, exportselection=False)
        self.lista.pack(fill="both", expand=True)
        tk.Button(self, text="Remover item", command=self.remover).pack(anchor="w")

        botoes = tk.Frame(self)
        botoes.pack(fill="x", pady=(8, 0))
        tk.Button(botoes, text="Revisar pedido", command=self.revisar).pack(side="left")
        tk.Button(botoes, text="Relatório do dia", command=self.abrir_relatorio).pack(side="left", padx=5)
        tk.Button(botoes, text="Sair", command=app.sair).pack(side="right")

    def atualizar_endereco(self, *_):
        if self.tipo.get() == "Delivery":
            self.campos_entrega.pack(side="left", fill="x", expand=True)
        else:
            self.campos_entrega.pack_forget()

    def atualizar_combo(self):
        if self.combo_ativo.get():
            self.campos_combo.pack(fill="x", before=self.opcoes)
            self.cardapio.configure(state="disabled")
            self.botao_adicionar.configure(text="Adicionar combo")
        else:
            self.campos_combo.pack_forget()
            self.cardapio.configure(state="normal")
            self.botao_adicionar.configure(text="Adicionar item")

    def adicionar(self):
        if self.combo_ativo.get():
            lanche = self.lanches.get(self.lanche_combo.get())
            bebida = self.bebidas.get(self.bebida_combo.get())
            if lanche is None or bebida is None:
                messagebox.showerror("Combo", "Escolha um lanche e uma bebida.", parent=self)
                return
            item = Combo(6, "Combo", self.montar_lanche(lanche), self.montar_bebida(bebida))
        else:
            selecao = self.cardapio.curselection()
            if not selecao:
                messagebox.showerror("Pedido", "Selecione um item do cardápio.", parent=self)
                return
            base = self.app.sistema.cardapio[selecao[0]]
            if isinstance(base, Lanche):
                item = self.montar_lanche(base)
            else:
                item = self.montar_bebida(base)

        self.itens.append(item)
        self.lista.insert("end", descricao(item))

    def montar_lanche(self, base):
        lanche = Lanche(base.codigo, base.nome, base.preco_base)
        if self.bacon.get():
            lanche.adicionais.append(Adicional("Bacon", 2.50))
        if self.ovo.get():
            lanche.adicionais.append(Adicional("Ovo", 2.00))
        return lanche

    def montar_bebida(self, base):
        return Bebida(base.codigo, base.nome, base.preco_base, self.tamanho.get())

    def remover(self):
        selecao = self.lista.curselection()
        if selecao:
            indice = selecao[0]
            self.itens.pop(indice)
            self.lista.delete(indice)

    def revisar(self):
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
        if self.itens and not messagebox.askyesno(
                "Pedido", "Descartar o pedido em montagem?", parent=self):
            return
        self.app.mostrar(TelaRelatorio)


def descricao(item):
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
    def __init__(self, app, pedido):
        super().__init__(app)
        self.app = app
        self.pedido = pedido
        legenda = f"Pedido Nº {pedido.numero} | Balcão"
        if isinstance(pedido, PedidoDelivery):
            legenda = f"Pedido Nº {pedido.numero} | Delivery | {pedido.endereco}"
        titulo(self, "Fechamento do pedido", legenda)
        lista = tk.Listbox(self, height=7)
        lista.pack(fill="x", pady=6)
        for item in pedido.itens:
            lista.insert("end", descricao(item))

        tk.Label(self, text="Subtotal dos itens  " + reais(pedido.calcular_subtotal())).pack(anchor="w")
        tk.Label(self, text="Taxa de entrega  " + reais(pedido.taxa())).pack(anchor="w")
        tk.Label(self, text="Total  " + reais(pedido.calcular_total()),
                 font=("Tahoma", 11, "bold"), foreground=AZUL_ESCURO).pack(anchor="w")

        botoes = tk.Frame(self)
        botoes.pack(fill="x", pady=8)
        tk.Button(botoes, text="Confirmar pedido", command=self.confirmar).pack(side="left")
        tk.Button(botoes, text="Voltar", command=self.voltar).pack(side="left", padx=5)

    def confirmar(self):
        try:
            self.app.sistema.cadastrar_pedido(self.pedido)
        except ValueError as erro:
            messagebox.showerror("Pedido", str(erro), parent=self)
            return
        messagebox.showinfo("Pedido", "Pedido confirmado e enviado à cozinha.", parent=self)
        self.app.mostrar(TelaNovoPedido)

    def voltar(self):
        self.app.mostrar(TelaNovoPedido)
        nova_tela = self.app.tela_atual
        nova_tela.itens = self.pedido.itens
        for item in nova_tela.itens:
            nova_tela.lista.insert("end", descricao(item))
        if isinstance(self.pedido, PedidoDelivery):
            nova_tela.tipo.set("Delivery")
            nova_tela.endereco.insert(0, self.pedido.endereco)


class TelaCozinha(tk.Frame):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        titulo(self, "Painel da cozinha", "Cozinha")
        tk.Label(self, text="Pedidos").pack(anchor="w")
        self.lista = tk.Listbox(self, height=8, exportselection=False)
        self.lista.pack(fill="x")
        self.lista.bind("<<ListboxSelect>>", self.mostrar_itens)
        tk.Label(self, text="Itens do pedido selecionado").pack(anchor="w")
        self.itens = tk.Listbox(self, height=7)
        self.itens.pack(fill="x")
        self.proximo = tk.Label(self, text="Selecione um pedido.")
        self.proximo.pack(anchor="w", pady=(6, 0))
        botoes = tk.Frame(self)
        botoes.pack(fill="x", pady=8)
        tk.Button(botoes, text="Avançar status", command=self.avancar).pack(side="left")
        tk.Button(botoes, text="Sair", command=app.sair).pack(side="left", padx=5)
        self.atualizar()

    def atualizar(self):
        self.lista.delete(0, "end")
        for pedido in self.app.sistema.pedidos:
            taxa = reais(pedido.taxa())
            atendente = pedido.atendente or "Sem registro"
            linha = f"Nº {pedido.numero} | {pedido.status} | Taxa {taxa}"
            self.lista.insert("end", f"{linha} | Atendente: {atendente}")

    def mostrar_itens(self, evento=None):
        self.itens.delete(0, "end")
        self.proximo.configure(text="Selecione um pedido.")
        selecao = self.lista.curselection()
        if selecao:
            pedido = self.app.sistema.pedidos[selecao[0]]
            indice = pedido.STATUS.index(pedido.status) + 1
            if indice < len(pedido.STATUS):
                self.proximo.configure(text="Próximo status: " + pedido.STATUS[indice])
            else:
                self.proximo.configure(text="Pedido entregue.")
            for item in pedido.itens:
                self.itens.insert("end", descricao(item))

    def avancar(self):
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
        self.lista.selection_set(indice)
        self.mostrar_itens()


class TelaRelatorio(tk.Frame):
    def __init__(self, app):
        super().__init__(app)
        relatorio = app.sistema.relatorio_dia()
        titulo(self, "Relatório do dia", "Atendente · " + date.today().strftime("%d/%m/%Y"))
        tk.Label(self, text=f"Pedidos fechados: {relatorio['pedidos_fechados']}").pack(anchor="w")
        tk.Label(self, text="Total vendido: " + reais(relatorio["total_vendido"])).pack(anchor="w")
        item = relatorio["item_mais_vendido"]
        destaque = "Nenhum"
        if item is not None:
            destaque = f"{item} ({relatorio['qtd_item_mais_vendido']} un.)"
        tk.Label(self, text="Item mais vendido: " + destaque).pack(anchor="w")
        tk.Button(self, text="Voltar", command=self.voltar).pack(anchor="w", pady=8)

    def voltar(self):
        self.master.mostrar(TelaNovoPedido)
