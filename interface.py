import tkinter as tk
from datetime import date
from tkinter import font, messagebox, ttk

from modelo import Adicional, Bebida, Combo, Lanche, PedidoBalcao, PedidoDelivery


FUNDO = "#ECE9D8"
AZUL = "#245AC0"
AZUL_ESCURO = "#173D79"
TEXTO = "#182B44"
ERRO = "#9D2020"


def cor_em_degrade(paradas, posicao):
    for (inicio, primeira), (fim, segunda) in zip(paradas, paradas[1:]):
        if posicao <= fim:
            fracao = (posicao - inicio) / (fim - inicio)
            canais = [round(a + (b - a) * fracao) for a, b in zip(primeira, segunda)]
            return "#{:02x}{:02x}{:02x}".format(*canais)


def rotulo(caixa, texto):
    tk.Label(caixa, text=texto, font=("Tahoma", -14, "bold")).pack(
        anchor="w", pady=(0, 5))


def aplicar_tema(janela):
    if "Tahoma" in font.families(janela):
        for nome in ("TkDefaultFont", "TkTextFont"):
            font.nametofont(nome, root=janela).configure(family="Tahoma", size=-14)

    janela.configure(background=FUNDO)
    estilos = {
        "*background": FUNDO,
        "*foreground": TEXTO,
        "*activeBackground": "#E1E9F6",
        "*selectBackground": "#24517E",
        "*selectForeground": "white",
        "*highlightBackground": "#A8A8A8",
        "*highlightColor": "#245AC0",
        "*Listbox.background": "#FDFDFD",
        "*Listbox.borderWidth": 0,
        "*Listbox.highlightThickness": 1,
        "*Checkbutton.selectColor": "white",
    }
    for opcao, valor in estilos.items():
        janela.option_add(opcao, valor)

    tema = ttk.Style(janela)
    tema.theme_use("clam")
    janela.imagens = []
    for nome, inferior, borda in (
        ("Retro", (221, 216, 197), "#8A8778"),
        ("Principal", (220, 232, 253), "#3567A9"),
    ):
        figuras = []
        for topo, base in (((255, 255, 255), inferior),
                           ((242, 247, 255), (197, 216, 247)),
                           ((213, 227, 251), (241, 246, 254))):
            figura = tk.PhotoImage(master=janela, width=7, height=34)
            figura.put(borda, to=(0, 0, 7, 34))
            for y in range(1, 33):
                cor = cor_em_degrade(((0, topo), (1, base)), (y - 1) / 31)
                figura.put(cor, to=(1, y, 6, y + 1))
            figuras.append(figura)
        janela.imagens.extend(figuras)
        elemento = f"{nome}.borda"
        tema.element_create(elemento, "image", figuras[0],
                            ("pressed", figuras[2]), ("active", figuras[1]), border=3)
        tema.layout(f"{nome}.TButton", [(elemento, {"sticky": "nswe", "children": [
            ("Button.padding", {"sticky": "nswe", "children": [
                ("Button.label", {"sticky": "nswe"})]})]})])
        tema.configure(f"{nome}.TButton", font="TkDefaultFont", foreground="#17345F",
                       padding=(12, 7), width=0)
        tema.map(f"{nome}.TButton", foreground=[("disabled", "#77828F")])

    seta = tk.PhotoImage(master=janela, width=7, height=4)
    janela.imagens.append(seta)
    for y in range(4):
        seta.put("#17345F", to=(y, y, 7 - y, y + 1))
    tema.element_create("Retro.seta", "image", seta, padding=(0, 0, 0, 0))
    tema.layout("Retro.TMenubutton", [("Retro.borda", {"sticky": "nswe", "children": [
        ("Menubutton.padding", {"sticky": "nswe", "children": [
            ("Menubutton.label", {"side": "left", "sticky": "w"}),
            ("Retro.seta", {"side": "left", "sticky": ""})]})]})])
    tema.configure("Retro.TMenubutton", padding=(12, 7), foreground="#17345F",
                   background="#E1DDCD", width=0)
    tema.configure("TEntry", padding=(9, 6), fieldbackground="white",
                   bordercolor="#A8A8A8", lightcolor="#A8A8A8", darkcolor="#A8A8A8")
    tema.map("TEntry", fieldbackground=[("disabled", "#F2F0E6")])


def seletor(caixa, valor, *opcoes):
    return ttk.OptionMenu(caixa, valor, valor.get(), *opcoes, style="Retro.TMenubutton")


def titulo(tela, texto, legenda):
    tk.Label(tela, text=texto, foreground=AZUL_ESCURO,
             font=("Tahoma", -20, "bold")).pack(anchor="w")
    tk.Label(tela, text=legenda, foreground="#405475", wraplength=460,
             justify="left").pack(anchor="w")
    tk.Frame(tela, height=1, background="#A5A194").pack(fill="x", pady=(3, 11))


class BarraTitulo(tk.Canvas):
    def __init__(self, janela, mover):
        super().__init__(janela, height=30, highlightthickness=0, background=AZUL)
        self.janela = janela
        self.bind("<Configure>", self.desenhar)
        self.bind("<ButtonPress-1>", mover)
        self.bind("<Double-Button-1>", self.alternar_tamanho)
        self.botoes = []
        for texto, cor, comando in (
            ("−", "#2862C4", janela.iconify), ("□", "#2862C4", self.alternar_tamanho),
            ("×", "#C7533D", janela.destroy),
        ):
            botao = tk.Button(self, text=texto, command=comando, background=cor,
                              activebackground="#4F79C4", foreground="white",
                              activeforeground="white", highlightthickness=1,
                              highlightbackground="#D6E4FF", borderwidth=0,
                              padx=0, pady=0, font=("Tahoma", -13, "bold"))
            self.botoes.append(self.create_window(0, 15, window=botao, width=19, height=19))

    def desenhar(self, evento):
        self.delete("fundo")
        paradas = ((0, (93, 150, 240)), (.17, (41, 104, 212)),
                   (.70, (32, 87, 187)), (1, (23, 71, 159)))
        for y in range(evento.height):
            cor = cor_em_degrade(paradas, y / max(1, evento.height - 1))
            self.create_line(0, y, evento.width, y, fill=cor, tags="fundo")
        self.create_text(10, 15, text="Lanchonete", anchor="w", fill="white",
                         font=("Tahoma", -13, "bold"), tags="fundo")
        self.tag_lower("fundo")
        for indice, botao in enumerate(self.botoes):
            self.coords(botao, evento.width - 17 - (2 - indice) * 22, 15)

    def alternar_tamanho(self, evento=None):
        estado = "normal" if self.janela.state() == "zoomed" else "zoomed"
        self.janela.state(estado)


def moldura_windows(janela):
    if janela.tk.call("tk", "windowingsystem") != "win32":
        return
    from ctypes import WinDLL, c_void_p

    win32 = WinDLL("user32")
    win32.GetParent.restype = c_void_p
    janela.update_idletasks()
    hwnd = win32.GetParent(c_void_p(janela.winfo_id()))
    if not hwnd:
        return
    hwnd = c_void_p(hwnd)
    estilo = win32.GetWindowLongW(hwnd, -16)
    if not estilo:
        return
    # Troca só a barra de título: a janela mantém a moldura de redimensionar do Windows.
    win32.SetWindowLongW(hwnd, -16, estilo & ~0x00C00000)
    win32.SetWindowPos(hwnd, None, 0, 0, 0, 0, 0x37)

    def mover(evento):
        win32.ReleaseCapture()
        win32.SendMessageW(hwnd, 0x00A1, 2, 0)

    barra = BarraTitulo(janela, mover)
    barra.pack(fill="x", padx=2, pady=(2, 0))
    return barra


def reais(valor):
    return "R$ " + f"{valor:.2f}".replace(".", ",")


class App(tk.Tk):
    def __init__(self, sistema):
        super().__init__()
        self.title("Lanchonete")
        self.geometry("510x330")
        self.minsize(510, 250)
        aplicar_tema(self)
        self.barra_titulo = moldura_windows(self)
        self.configure(background=AZUL)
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
        self.mostrar(TelaLogin)

    def mostrar(self, classe=None, *dados):
        funcionario = self.sistema.funcionario_atual
        permitidas = (TelaLogin,)
        if funcionario and funcionario.perfil == "atendente":
            permitidas = (TelaNovoPedido, TelaFechamento, TelaRelatorio, TelaLogin)
        elif funcionario and funcionario.perfil == "cozinha":
            permitidas = (TelaCozinha, TelaLogin)
        if classe not in permitidas:
            classe, dados = permitidas[0], ()
        if self.tela_atual is not None:
            self.tela_atual.destroy()
        self.tela_atual = classe(self, *dados)
        self.tela_atual.pack(fill="both", expand=True)
        self.area.yview_moveto(0)
        self.after_idle(self.ajustar_altura)

    def ajustar_altura(self):
        if self.state() == "normal":
            self.update_idletasks()
            moldura = 34 if self.barra_titulo else 2
            altura = min(self.tela_atual.winfo_reqheight() + moldura,
                         self.winfo_screenheight() - 100)
            self.area.configure(height=max(250, altura) - moldura)
            self.geometry("")

    def ajustar_area(self, evento=None):
        altura = self.conteudo.winfo_reqheight()
        largura = self.area.winfo_width()
        self.area.itemconfigure(self.pagina, width=largura)
        self.area.configure(scrollregion=(0, 0, largura, altura))
        if altura > self.area.winfo_height():
            self.rolagem.pack(side="right", fill="y", before=self.area)
        else:
            self.rolagem.pack_forget()

    def rolar_area(self, evento):
        if self.rolagem.winfo_ismapped() and not isinstance(evento.widget, tk.Listbox):
            self.area.yview_scroll(-int(evento.delta / 120), "units")

    def sair(self):
        self.sistema.funcionario_atual = None
        self.mostrar(TelaLogin)


class TelaLogin(tk.Frame):
    def __init__(self, app):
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
        self.botao_entrar = ttk.Button(self, text="Entrar", command=self.entrar,
                                      style="Principal.TButton")
        self.botao_entrar.pack(anchor="w")
        self.aviso = tk.Label(self, anchor="w")
        self.aviso.pack(fill="x", pady=(9, 0))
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
        self.app.mostrar()


class TelaNovoPedido(tk.Frame):
    def __init__(self, app):
        super().__init__(app.conteudo, padx=20, pady=17)
        self.app = app
        self.itens = []
        titulo(self, "Novo pedido", "Atendente")
        self.tipo = tk.StringVar(value="Balcão")
        rotulo(self, "Tipo de pedido")
        self.seletor_tipo = seletor(self, self.tipo, "Balcão", "Delivery")
        self.seletor_tipo.pack(fill="x", pady=(0, 10))
        self.campos_entrega = tk.Frame(self)
        rotulo(self.campos_entrega, "Endereço")
        self.endereco = ttk.Entry(self.campos_entrega)
        self.endereco.pack(fill="x")
        self.tipo.trace_add("write", self.atualizar_endereco)

        rotulo(self, "Cardápio")
        self.cardapio = tk.Listbox(self, height=5, exportselection=False)
        self.cardapio.pack(fill="x", pady=(0, 8))
        produtos = app.sistema.cardapio
        for item in produtos:
            self.cardapio.insert("end", f"{item.nome} - {reais(item.preco_final())}")

        self.combo_ativo = tk.BooleanVar(value=False)
        tk.Checkbutton(self, text="Montar combo (-10%)", variable=self.combo_ativo,
                       command=self.atualizar_combo).pack(anchor="w")
        self.campos_combo = tk.Frame(self)
        self.lanches = {item.nome: item for item in produtos if isinstance(item, Lanche)}
        self.bebidas = {item.nome: item for item in produtos if isinstance(item, Bebida)}
        self.lanche_combo = tk.StringVar(value="Escolher lanche")
        self.bebida_combo = tk.StringVar(value="Escolher bebida")
        for nome, variavel, itens in (
            ("Lanche", self.lanche_combo, self.lanches),
            ("Bebida", self.bebida_combo, self.bebidas),
        ):
            campo = tk.Frame(self.campos_combo)
            campo.pack(side="left", padx=(0, 12))
            tk.Label(campo, text=nome).pack(anchor="w")
            seletor(campo, variavel, *itens).pack(anchor="w")

        self.opcoes = tk.Frame(self)
        self.opcoes.pack(fill="x", pady=(6, 9))
        self.bacon = tk.BooleanVar(value=False)
        self.ovo = tk.BooleanVar(value=False)
        for texto, variavel in (("Bacon (+ R$ 2,50)", self.bacon), ("Ovo (+ R$ 2,00)", self.ovo)):
            tk.Checkbutton(self.opcoes, text=texto, variable=variavel,
                           background="#F0F0F0", padx=8, pady=4).pack(side="left", padx=(0, 8))
        rotulo(self, "Tamanho (bebida ou combo)")
        self.tamanho = tk.StringVar(value="P")
        seletor(self, self.tamanho, "P", "M", "G").pack(fill="x", pady=(0, 9))
        self.botao_adicionar = ttk.Button(self, text="Adicionar item", command=self.adicionar,
                                         style="Retro.TButton")
        self.botao_adicionar.pack(anchor="w", pady=(0, 10))

        rotulo(self, "Itens do pedido")
        self.lista = tk.Listbox(self, height=1, exportselection=False)
        self.lista.pack(fill="x", pady=(0, 9))
        ttk.Button(self, text="Remover item", command=self.remover,
                   style="Retro.TButton").pack(anchor="w")

        botoes = tk.Frame(self)
        botoes.pack(fill="x", pady=(9, 0))
        ttk.Button(botoes, text="Revisar pedido", command=self.revisar,
                   style="Principal.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(botoes, text="Relatório do dia", command=self.abrir_relatorio,
                   style="Retro.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(botoes, text="Sair", command=app.sair,
                   style="Retro.TButton").pack(side="left")

    def atualizar_endereco(self, *_):
        if self.tipo.get() == "Delivery":
            self.campos_entrega.pack(fill="x", after=self.seletor_tipo, pady=(0, 10))
        else:
            self.campos_entrega.pack_forget()
        self.app.after_idle(self.app.ajustar_altura)

    def atualizar_combo(self):
        if self.combo_ativo.get():
            self.campos_combo.pack(fill="x", before=self.opcoes)
            self.cardapio.configure(state="disabled")
            self.botao_adicionar.configure(text="Adicionar combo")
        else:
            self.campos_combo.pack_forget()
            self.cardapio.configure(state="normal")
            self.botao_adicionar.configure(text="Adicionar item")
        self.app.after_idle(self.app.ajustar_altura)

    def ajustar_lista(self):
        self.lista.configure(height=max(1, min(3, self.lista.size())))
        self.app.after_idle(self.app.ajustar_altura)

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
        self.ajustar_lista()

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
            self.ajustar_lista()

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
        super().__init__(app.conteudo, padx=20, pady=17)
        self.app = app
        self.pedido = pedido
        legenda = f"Pedido Nº {pedido.numero} | Balcão"
        if isinstance(pedido, PedidoDelivery):
            legenda = f"Pedido Nº {pedido.numero} | Delivery | {pedido.endereco}"
        titulo(self, "Fechamento do pedido", legenda)
        rotulo(self, "Itens do pedido")
        lista = tk.Listbox(self, height=min(6, len(pedido.itens)), exportselection=False)
        lista.pack(fill="x", pady=(0, 8))
        for item in pedido.itens:
            lista.insert("end", descricao(item))
        lista.selection_set(0)

        tk.Label(self, text="Subtotal: " + reais(pedido.calcular_subtotal())).pack(anchor="w", pady=(0, 6))
        tk.Label(self, text="Taxa de entrega: " + reais(pedido.taxa())).pack(anchor="w", pady=(0, 6))
        tk.Label(self, text="Total: " + reais(pedido.calcular_total()),
                 font=("Tahoma", -19, "bold")).pack(anchor="w")

        botoes = tk.Frame(self)
        botoes.pack(fill="x", pady=8)
        ttk.Button(botoes, text="Confirmar pedido", command=self.confirmar,
                   style="Principal.TButton").pack(side="left")
        ttk.Button(botoes, text="Voltar", command=self.voltar,
                   style="Retro.TButton").pack(side="left", padx=5)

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
        nova_tela.ajustar_lista()
        if isinstance(self.pedido, PedidoDelivery):
            nova_tela.tipo.set("Delivery")
            nova_tela.endereco.insert(0, self.pedido.endereco)


class TelaCozinha(tk.Frame):
    def __init__(self, app):
        super().__init__(app.conteudo, padx=20, pady=17)
        self.app = app
        titulo(self, "Painel da cozinha", "Cozinha")
        rotulo(self, "Pedidos")
        self.lista = tk.Listbox(self, height=1, exportselection=False)
        self.lista.pack(fill="x", pady=(0, 10))
        self.lista.bind("<<ListboxSelect>>", self.mostrar_itens)
        rotulo(self, "Itens do pedido selecionado")
        self.itens = tk.Listbox(self, height=1)
        self.itens.pack(fill="x")
        self.proximo = tk.Label(self, text="Selecione um pedido.")
        self.proximo.pack(anchor="w", pady=(6, 0))
        botoes = tk.Frame(self)
        botoes.pack(fill="x", pady=8)
        ttk.Button(botoes, text="Avançar status", command=self.avancar,
                   style="Principal.TButton").pack(side="left")
        ttk.Button(botoes, text="Sair", command=app.sair,
                   style="Retro.TButton").pack(side="left", padx=5)
        self.atualizar()

    def atualizar(self):
        self.lista.delete(0, "end")
        for pedido in self.app.sistema.pedidos:
            taxa = reais(pedido.taxa())
            atendente = pedido.atendente or "Sem registro"
            linha = f"Nº {pedido.numero} | {pedido.status} | Taxa {taxa}"
            self.lista.insert("end", f"{linha} | Atendente: {atendente}")
        self.lista.configure(height=max(1, min(5, self.lista.size())))

    def mostrar_itens(self, evento=None):
        self.itens.delete(0, "end")
        self.proximo.configure(text="Selecione um pedido.")
        selecao = self.lista.curselection()
        if selecao:
            pedido = self.app.sistema.pedidos[selecao[0]]
            proximo = pedido.proximo_status()
            mensagem = f"Próximo status: {proximo}" if proximo else "Pedido entregue."
            self.proximo.configure(text=mensagem)
            for item in pedido.itens:
                self.itens.insert("end", descricao(item))
        self.itens.configure(height=max(1, min(5, self.itens.size())))
        self.app.after_idle(self.app.ajustar_altura)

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
                 font=("Tahoma", -14, "bold")).pack(anchor="w")
        ttk.Button(self, text="Voltar", command=self.voltar,
                   style="Retro.TButton").pack(anchor="w", pady=8)

    def voltar(self):
        self.app.mostrar(TelaNovoPedido)
