import tkinter as tk
from tkinter import messagebox

from modelo import Adicional, Bebida, Combo, Lanche, PedidoBalcao, PedidoDelivery


def reais(valor):
    return "R$ " + f"{valor:.2f}".replace(".", ",")


class App(tk.Tk):
    def __init__(self, sistema):
        super().__init__()
        self.title("Lanchonete")
        self.geometry("590x540")
        self.sistema = sistema
        self.tela = None
        self.mostrar(TelaLogin)

    def mostrar(self, classe, *dados):
        if self.tela is not None:
            self.tela.destroy()
        self.tela = classe(self, *dados)
        self.tela.pack(fill="both", expand=True, padx=16, pady=12)

    def sair(self):
        self.sistema.funcionario_atual = None
        self.mostrar(TelaLogin)


class TelaLogin(tk.Frame):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        tk.Label(self, text="Login").pack()
        tk.Label(self, text="Usuário").pack()
        self.usuario = tk.Entry(self)
        self.usuario.pack()
        self.usuario.focus_set()
        tk.Label(self, text="Senha").pack()
        self.senha = tk.Entry(self, show="*")
        self.senha.pack()
        self.senha.bind("<Return>", self.entrar)
        tk.Button(self, text="Entrar", command=self.entrar).pack(pady=8)

    def entrar(self, evento=None):
        sistema = self.app.sistema
        try:
            if not sistema.login(self.usuario.get().strip(), self.senha.get()):
                raise ValueError("Usuário ou senha incorretos.")
        except ValueError as erro:
            messagebox.showerror("Login", str(erro), parent=self)
            self.senha.delete(0, "end")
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
        tk.Label(self, text="Novo pedido").pack()
        tk.Label(self, text="Cardápio").pack(anchor="w")
        self.cardapio = tk.Listbox(self, height=5, exportselection=False)
        self.cardapio.pack(fill="x")
        for item in app.sistema.cardapio:
            self.cardapio.insert("end", f"{item.nome} - {reais(item.preco_final())}")

        opcoes = tk.Frame(self)
        opcoes.pack(fill="x")
        self.bacon = tk.BooleanVar(value=False)
        self.ovo = tk.BooleanVar(value=False)
        tk.Checkbutton(opcoes, text="Bacon + R$ 2,50", variable=self.bacon).pack(side="left")
        tk.Checkbutton(opcoes, text="Ovo + R$ 2,00", variable=self.ovo).pack(side="left")
        tk.Label(opcoes, text="Bebida").pack(side="left")
        self.tamanho = tk.StringVar(value="P")
        tk.OptionMenu(opcoes, self.tamanho, "P", "M", "G").pack(side="left")
        tk.Button(self, text="Adicionar item", command=self.adicionar).pack(anchor="w")

        tk.Label(self, text="Itens do pedido").pack(anchor="w")
        self.lista = tk.Listbox(self, height=5, exportselection=False)
        self.lista.pack(fill="x")
        tk.Button(self, text="Remover item", command=self.remover).pack(anchor="w")

        entrega = tk.Frame(self)
        entrega.pack(fill="x", pady=6)
        self.tipo = tk.StringVar(value="Balcão")
        tk.OptionMenu(entrega, self.tipo, "Balcão", "Delivery").pack(side="left")
        tk.Label(entrega, text="Endereço (delivery)").pack(side="left")
        self.endereco = tk.Entry(entrega)
        self.endereco.pack(side="left", fill="x", expand=True)

        botoes = tk.Frame(self)
        botoes.pack(fill="x")
        tk.Button(botoes, text="Revisar pedido", command=self.revisar).pack(side="left")
        tk.Button(botoes, text="Relatório do dia", command=self.abrir_relatorio).pack(side="left", padx=5)
        tk.Button(botoes, text="Sair", command=app.sair).pack(side="right")

    def adicionar(self):
        selecao = self.cardapio.curselection()
        if not selecao:
            messagebox.showerror("Pedido", "Selecione um item do cardápio.", parent=self)
            return

        base = self.app.sistema.cardapio[selecao[0]]
        if isinstance(base, Lanche):
            item = self.montar_lanche(base)
        elif isinstance(base, Bebida):
            item = self.montar_bebida(base)
        else:
            item = Combo(base.codigo, base.nome, self.montar_lanche(base.lanche),
                         self.montar_bebida(base.bebida))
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
        tk.Label(self, text=f"Fechamento do pedido Nº {pedido.numero}").pack()
        if isinstance(pedido, PedidoDelivery):
            tk.Label(self, text="Entrega em " + pedido.endereco).pack()
        lista = tk.Listbox(self, height=7)
        lista.pack(fill="x", pady=6)
        for item in pedido.itens:
            lista.insert("end", descricao(item))

        tk.Label(self, text="Subtotal dos itens  " + reais(pedido.subtotal())).pack()
        tk.Label(self, text="Taxa de entrega  " + reais(pedido.taxa())).pack()
        total = pedido.subtotal() + pedido.taxa()
        tk.Label(self, text="Total  " + reais(total)).pack()

        tk.Button(self, text="Confirmar pedido", command=self.confirmar).pack(pady=8)
        tk.Button(self, text="Voltar", command=self.voltar).pack()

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
        nova_tela = self.app.tela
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
        tk.Label(self, text="Painel da cozinha").pack()
        self.lista = tk.Listbox(self, height=8, exportselection=False)
        self.lista.pack(fill="x")
        self.lista.bind("<<ListboxSelect>>", self.mostrar_itens)
        tk.Label(self, text="Itens do pedido selecionado").pack(anchor="w")
        self.itens = tk.Listbox(self, height=7)
        self.itens.pack(fill="x")
        tk.Button(self, text="Avançar status", command=self.avancar).pack(pady=8)
        tk.Button(self, text="Sair", command=app.sair).pack()
        self.atualizar()

    def atualizar(self):
        self.lista.delete(0, "end")
        for pedido in self.app.sistema.pedidos:
            taxa = reais(pedido.taxa())
            self.lista.insert("end", f"Nº {pedido.numero} | {pedido.status} | Taxa {taxa}")

    def mostrar_itens(self, evento=None):
        self.itens.delete(0, "end")
        selecao = self.lista.curselection()
        if selecao:
            pedido = self.app.sistema.pedidos[selecao[0]]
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
        tk.Label(self, text="Relatório do dia").pack()
        tk.Label(self, text=f"Quantidade de pedidos  {relatorio['quantidade']}").pack()
        tk.Label(self, text="Total vendido  " + reais(relatorio["total"])).pack()
        tk.Label(self, text=f"Item mais vendido  {relatorio['mais_vendido']}").pack()
        tk.Button(self, text="Voltar", command=self.voltar).pack(pady=8)

    def voltar(self):
        self.master.mostrar(TelaNovoPedido)

