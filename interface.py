"""Telas e eventos do Tkinter. As regras de negócio ficam em modelo.py.

Controles usados: Tk é a janela principal; Frame agrupa controles; Label mostra
texto; Entry recebe texto; Button executa uma ação; Listbox exibe uma lista;
Checkbutton representa uma opção marcada; Combobox oferece opções para escolher.
ttk fornece controles com o tema do sistema, e messagebox abre caixas de mensagem.

pack posiciona um controle no seu recipiente (o primeiro argumento ao criá-lo).
fill='x' ocupa a largura; fill='both' ocupa ambas as direções; expand=True permite
usar espaço extra; side='left' coloca à esquerda; anchor='w' alinha à esquerda.
padx e pady são espaços horizontais e verticais; uma tupla separa os dois lados.

command recebe um método SEM parênteses para executá-lo depois de um clique.
bind associa um evento a um método e envia informações no parâmetro evento.
StringVar e BooleanVar ligam valores de texto e de verdadeiro/falso aos controles:
get() consulta o valor, e set() altera o valor.
"""

# O apelido tk evita escrever tkinter antes de cada controle.
import tkinter as tk
from datetime import date
from tkinter import font, messagebox, ttk

from modelo import Adicional, Bebida, Combo, Lanche, PedidoBalcao, PedidoDelivery


# Cores em hexadecimal. São constantes compartilhadas pelas telas.
FUNDO = "#ECE9D8"
ERRO = "#9D2020"


def aplicar_tema(janela):
    """Configura as cores, a fonte e o estilo padrão dos controles."""
    janela.configure(background=FUNDO)
    # option_add define padrões para controles criados depois desta configuração.
    janela.option_add("*Font", "TkDefaultFont")
    janela.option_add("*Background", FUNDO)
    janela.option_add("*Listbox.Background", "white")
    # Mantém o texto legível no hover e ao marcar as opções, sem trocar o fundo.
    janela.option_add("*Checkbutton.foreground", "black")
    janela.option_add("*Checkbutton.activeForeground", "black")
    janela.option_add("*Checkbutton.activeBackground", FUNDO)
    janela.option_add("*Checkbutton.selectColor", "white")
    janela.option_add("*Checkbutton.disabledForeground", "#666666")
    font.nametofont("TkDefaultFont").configure(family="Tahoma", size=10)
    tema = ttk.Style(janela)
    # Usa o tema nativo quando disponível; mantém uma alternativa para outros sistemas.
    if "winnative" in tema.theme_names():
        tema.theme_use("winnative")
    else:
        tema.theme_use("default")
    tema.configure("TButton", padding=(8, 4))


def rotulo(caixa, texto):
    """Cria e posiciona um texto que identifica um campo da tela."""
    tk.Label(caixa, text=texto).pack(anchor="w", pady=(0, 4))


def seletor(caixa, valor, opcoes):
    """Cria uma seleção ligada a uma variável; readonly impede digitar outra opção."""
    return ttk.Combobox(caixa, textvariable=valor, values=opcoes, state="readonly")


def criar_lista(caixa, altura):
    """Agrupa uma lista e duas barras para consultar muitas linhas ou textos longos."""
    quadro = tk.Frame(caixa)
    quadro.pack(fill="x", pady=(0, 8))
    lista = tk.Listbox(quadro, height=altura, exportselection=False)
    vertical = ttk.Scrollbar(quadro, orient="vertical", command=lista.yview)
    horizontal = ttk.Scrollbar(quadro, orient="horizontal", command=lista.xview)
    lista.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
    # grid posiciona os controles por linha e coluna, dentro deste Frame separado.
    lista.grid(row=0, column=0, sticky="nsew")
    vertical.grid(row=0, column=1, sticky="ns")
    horizontal.grid(row=1, column=0, sticky="ew")
    quadro.columnconfigure(0, weight=1)
    return lista


def titulo(tela, texto, legenda):
    """Mostra o título em destaque e uma explicação logo abaixo."""
    tk.Label(tela, text=texto, font=("Tahoma", 12, "bold")).pack(anchor="w")
    tk.Label(tela, text=legenda, wraplength=420, justify="left").pack(
        anchor="w", pady=(0, 12))


def reais(valor):
    """Converte um número em texto monetário: por exemplo, 12.5 vira R$ 12,50."""
    # :.2f mostra duas casas decimais; replace troca o ponto pela vírgula.
    return "R$ " + f"{valor:.2f}".replace(".", ",")


class App(tk.Tk):
    """Janela principal: guarda o sistema e controla qual tela está aberta."""

    def __init__(self, sistema):
        """Inicializa a janela, a área com rolagem e a primeira tela de login."""
        # App herda de tk.Tk; super inicializa a parte da janela fornecida pelo Tkinter.
        super().__init__()
        self.title("Lanchonete")
        self.geometry("510x330")
        self.minsize(510, 250)
        aplicar_tema(self)
        corpo = tk.Frame(self)
        corpo.pack(fill="both", expand=True, padx=2, pady=(0, 2))
        # O Canvas permite rolar a tela quando ela não cabe na janela.
        self.area = tk.Canvas(corpo, width=506, height=296, background=FUNDO,
                              highlightthickness=0)
        self.area.pack(side="left", fill="both", expand=True)
        self.rolagem = ttk.Scrollbar(corpo, orient="vertical", command=self.area.yview)
        # A barra move o Canvas; o Canvas informa à barra qual trecho está visível.
        self.area.configure(yscrollcommand=self.rolagem.set)
        self.conteudo = tk.Frame(self.area)
        # create_window coloca o Frame dentro do Canvas e devolve seu identificador.
        self.pagina = self.area.create_window(0, 0, window=self.conteudo, anchor="nw")
        # Configure ocorre quando muda o tamanho; MouseWheel é a roda do mouse.
        self.area.bind("<Configure>", self.ajustar_area)
        self.conteudo.bind("<Configure>", self.ajustar_area)
        self.bind("<MouseWheel>", self.rolar_area)
        # Todas as telas acessam os mesmos dados por app.sistema.
        self.sistema = sistema
        self.tela_atual = None
        self.ajuste_pendente = None
        self.mostrar(TelaLogin)

    def mostrar(self, classe_tela=None, pedido=None):
        """Verifica o perfil, fecha a tela anterior e abre a tela solicitada."""
        # Recebe a própria classe, como TelaLogin; a instância da tela é criada abaixo.
        funcionario = self.sistema.funcionario_atual
        telas_permitidas = (TelaLogin,)
        if funcionario is not None:
            if funcionario.perfil == "atendente":
                telas_permitidas = (TelaNovoPedido, TelaFechamento, TelaRelatorio, TelaLogin)
            elif funcionario.perfil == "cozinha":
                telas_permitidas = (TelaCozinha, TelaLogin)

        if classe_tela not in telas_permitidas:
            # Sem uma tela válida, abre a primeira permitida para aquele perfil.
            classe_tela = telas_permitidas[0]

        if self.tela_atual is not None:
            # Destrói só os controles da tela anterior, não o objeto sistema.
            self.tela_atual.destroy()
        if classe_tela == TelaFechamento:
            # A revisão precisa receber também o objeto Pedido que será confirmado.
            self.tela_atual = TelaFechamento(self, pedido)
        else:
            self.tela_atual = classe_tela(self)
        self.tela_atual.pack(fill="both", expand=True)
        self.area.yview_moveto(0)
        # after_idle espera o Tkinter terminar as tarefas pendentes antes de ajustar.
        self.agendar_ajuste()

    def agendar_ajuste(self):
        """Agenda um único ajuste, mesmo que vários controles mudem ao mesmo tempo."""
        if self.ajuste_pendente is None:
            self.ajuste_pendente = self.after_idle(self.ajustar_altura)

    def destroy(self):
        """Cancela o ajuste agendado antes de destruir a janela e seus controles."""
        if self.ajuste_pendente is not None:
            self.after_cancel(self.ajuste_pendente)
            self.ajuste_pendente = None
        super().destroy()

    def ajustar_altura(self):
        """Adapta a altura ao conteúdo, respeitando o espaço disponível no monitor."""
        self.ajuste_pendente = None
        if self.state() == "normal":
            # Atualiza as medidas antes de consultar o tamanho pedido pelos controles.
            self.update_idletasks()
            # Preserva a largura escolhida pelo usuário e considera o espaço abaixo da janela.
            largura = self.winfo_width()
            altura_disponivel = self.winfo_screenheight() - max(0, self.winfo_y()) - 60
            altura = min(self.tela_atual.winfo_reqheight() + 4,
                         altura_disponivel)
            # min limita a altura máxima; max garante uma altura mínima.
            altura = max(250, altura)
            self.area.configure(height=altura)
            self.geometry(f"{largura}x{altura}")

    def ajustar_area(self, evento=None):
        """Ajusta a largura do conteúdo e exibe a barra se faltar espaço vertical."""
        altura = self.conteudo.winfo_reqheight()
        largura = self.area.winfo_width()
        self.area.itemconfigure(self.pagina, width=largura)
        # scrollregion descreve o retângulo completo por onde a área pode rolar.
        self.area.configure(scrollregion=(0, 0, largura, altura))
        if altura > self.area.winfo_height():
            self.rolagem.pack(side="right", fill="y", before=self.area)
        else:
            self.rolagem.pack_forget()

    def rolar_area(self, evento):
        """Rola a página com o mouse sem interferir na rolagem de uma Listbox."""
        if self.rolagem.winfo_ismapped() and not isinstance(evento.widget, (tk.Listbox, ttk.Combobox)):
            # No Windows, delta indica direção/intensidade; 120 equivale a um passo.
            self.area.yview_scroll(-int(evento.delta / 120), "units")

    def sair(self):
        """Encerra o acesso do funcionário e volta ao login, mantendo os pedidos."""
        self.sistema.funcionario_atual = None
        self.mostrar(TelaLogin)


class TelaLogin(tk.Frame):
    """Formulário que coleta as credenciais e mostra o estado da conta."""

    def __init__(self, app):
        """Cria os campos, o botão de entrada e os eventos de teclado."""
        # As telas herdam de Frame e ficam dentro da área de conteúdo de App.
        super().__init__(app.conteudo, padx=20, pady=17)
        # Guarda a janela principal para acessar o sistema e trocar de tela.
        self.app = app
        titulo(self, "Login", "Entre com seu usuário e senha.")
        self.nome_usuario = tk.StringVar()
        rotulo(self, "Usuário")
        self.usuario = ttk.Entry(self, textvariable=self.nome_usuario)
        self.usuario.pack(fill="x", pady=(0, 10))
        rotulo(self, "Senha")
        # show oculta os caracteres na tela; não altera o valor digitado.
        self.senha = ttk.Entry(self, show="*")
        self.senha.pack(fill="x", pady=(0, 10))
        self.botao_entrar = ttk.Button(self, text="Entrar", command=self.entrar)
        self.botao_entrar.pack(anchor="w")
        self.aviso = tk.Label(self, anchor="w", wraplength=420, justify="left")
        self.aviso.pack(fill="x", pady=(9, 0))
        # trace_add chama atualizar_acesso sempre que o valor da variável muda.
        self.nome_usuario.trace_add("write", self.atualizar_acesso)
        self.senha.bind("<Return>", self.entrar)
        self.usuario.bind("<Return>", self.focar_senha)
        self.atualizar_acesso()
        self.usuario.focus_set()

    def focar_senha(self, evento):
        """Ao apertar Enter no usuário, coloca o cursor no campo de senha."""
        self.senha.focus_set()

    # trace_add envia estes três argumentos quando o texto do usuário muda.
    def atualizar_acesso(self, nome_variavel=None, indice=None, operacao=None):
        """Atualiza o aviso e habilita ou desabilita o acesso conforme a conta."""
        # Os argumentos do trace são recebidos por compatibilidade e não são usados.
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
            # Habilita temporariamente o campo para conseguir apagar seu conteúdo.
            self.senha.configure(state="normal")
            self.senha.delete(0, "end")
        self.senha.configure(state=estado)
        self.botao_entrar.configure(state=estado)
        self.aviso.configure(text=mensagem, foreground=cor)

    def entrar(self, evento=None):
        """Tenta o login; exibe erros ou abre a tela inicial do perfil conectado."""
        sistema = self.app.sistema
        # try/except trata o ValueError do modelo e apresenta a mensagem na tela.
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
        # Sem indicar uma classe, mostrar escolhe a primeira tela permitida do perfil.
        self.app.mostrar()


class TelaNovoPedido(tk.Frame):
    """Permite escolher produtos e montar um pedido antes da confirmação."""

    def __init__(self, app):
        """Guarda o rascunho e monta as seções na ordem em que aparecem."""
        super().__init__(app.conteudo, padx=20, pady=17)
        self.app = app
        # Esta lista guarda os produtos personalizados do pedido em montagem.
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
        """Cria o tipo de pedido e o endereço, que só aparece no delivery."""
        self.tipo = tk.StringVar(value="Balcão")
        rotulo(self, "Tipo de pedido")
        self.seletor_tipo = seletor(self, self.tipo, ["Balcão", "Delivery"])
        self.seletor_tipo.pack(fill="x", pady=(0, 10))
        # O Frame é criado agora, mas só será posicionado quando escolher Delivery.
        self.campos_entrega = tk.Frame(self)
        rotulo(self.campos_entrega, "Endereço")
        self.endereco = ttk.Entry(self.campos_entrega)
        self.endereco.pack(fill="x")
        rotulo(self.campos_entrega, "A taxa de entrega será incluída na revisão.")
        self.tipo.trace_add("write", self.atualizar_endereco)

    def criar_cardapio(self):
        """Exibe o nome e o preço dos produtos do cardápio disponíveis para seleção."""
        rotulo(self, "Cardápio")
        # exportselection=False mantém a seleção ao selecionar outra lista da tela.
        self.cardapio = criar_lista(self, 5)
        self.cardapio.bind("<<ListboxSelect>>", self.atualizar_opcoes)
        # Também há polimorfismo aqui: cada produto fornece seu próprio preco_final().
        # A listagem não usa if para decidir qual regra de preço deve executar.
        for item in self.app.sistema.cardapio:
            self.cardapio.insert("end", f"{item.nome} - {reais(item.preco_final())}")

    def criar_campos_combo(self):
        """Prepara a opção de combo e as escolhas separadas de lanche e bebida."""
        self.combo_ativo = tk.BooleanVar(value=False)
        tk.Checkbutton(self, text="Montar combo (-10%)", variable=self.combo_ativo,
                       command=self.atualizar_combo).pack(anchor="w")
        self.campos_combo = tk.Frame(self)
        # Cada dicionário associa o nome exibido ao objeto original do cardápio.
        self.lanches = {}
        self.bebidas = {}
        for item in self.app.sistema.cardapio:
            # isinstance verifica a classe do objeto para separar os tipos de produto.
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
        """Oferece os adicionais do lanche, o tamanho da bebida e a ação de adicionar."""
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
        """Mostra os itens já adicionados e o botão para remover o selecionado."""
        rotulo(self, "Itens do pedido")
        self.lista = criar_lista(self, 1)
        ttk.Button(self, text="Remover item", command=self.remover).pack(anchor="w")
        self.subtotal = tk.Label(self, text="Subtotal dos itens: R$ 0,00",
                                 font=("Tahoma", 10, "bold"))
        self.subtotal.pack(anchor="w", pady=(8, 0))

    def criar_botoes(self):
        """Cria as ações de revisar o pedido, consultar o relatório e sair."""
        botoes = tk.Frame(self)
        botoes.pack(fill="x", pady=(9, 0))
        ttk.Button(botoes, text="Revisar pedido", command=self.revisar).pack(side="left", padx=(0, 8))
        ttk.Button(botoes, text="Relatório do dia", command=self.abrir_relatorio).pack(side="left", padx=(0, 8))
        ttk.Button(botoes, text="Sair", command=self.sair).pack(side="left")

    def sair(self):
        """Atende ao botão da tela e pede à janela principal que encerre o acesso."""
        if self.itens:
            descartar = messagebox.askyesno(
                "Pedido", "Descartar o pedido em montagem e sair?", parent=self)
            if not descartar:
                return
        self.app.sair()

    def atualizar_endereco(self, nome_variavel=None, indice=None, operacao=None):
        """Mostra ou esconde o endereço quando a variável do tipo de pedido muda."""
        if self.tipo.get() == "Delivery":
            self.campos_entrega.pack(fill="x", after=self.seletor_tipo, pady=(0, 10))
        else:
            # Esconde o Frame sem destruí-lo nem apagar o endereço digitado.
            self.campos_entrega.pack_forget()
        self.app.agendar_ajuste()

    def atualizar_combo(self):
        """Alterna entre selecionar um produto avulso e montar um combo."""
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
        """Habilita só as opções que se aplicam ao produto escolhido."""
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
            # Não reaproveita adicionais de um lanche ao escolher uma bebida.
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
        """Atualiza a altura da lista e o subtotal após adicionar ou remover itens."""
        self.lista.configure(height=max(1, min(3, self.lista.size())))
        subtotal = 0.0
        for item in self.itens:
            subtotal += item.preco_final()
        self.subtotal.configure(text="Subtotal dos itens: " + reais(subtotal))
        self.app.agendar_ajuste()

    def adicionar(self):
        """Monta o produto escolhido e o inclui no rascunho e na lista visível."""
        if self.combo_ativo.get():
            # get busca pelo nome escolhido e devolve None se não houver esse nome.
            lanche = self.lanches.get(self.lanche_combo.get())
            bebida = self.bebidas.get(self.bebida_combo.get())
            if lanche is None or bebida is None:
                messagebox.showerror("Combo", "Escolha um lanche e uma bebida.", parent=self)
                return
            lanche_personalizado = self.montar_lanche(lanche)
            bebida_personalizada = self.montar_bebida(bebida)
            item = Combo(6, "Combo", lanche_personalizado, bebida_personalizada)
        else:
            # curselection devolve os índices selecionados; vazio significa sem seleção.
            selecao = self.cardapio.curselection()
            if not selecao:
                messagebox.showerror("Pedido", "Selecione um item do cardápio.", parent=self)
                return
            # selecao[0] é o primeiro índice escolhido; as listas começam na posição 0.
            base = self.app.sistema.cardapio[selecao[0]]
            if isinstance(base, Lanche):
                item = self.montar_lanche(base)
            elif isinstance(base, Combo):
                lanche = self.montar_lanche(base.lanche)
                bebida = self.montar_bebida(base.bebida)
                item = Combo(base.codigo, base.nome, lanche, bebida)
            else:
                item = self.montar_bebida(base)

        # append guarda o objeto; insert acrescenta sua descrição ao controle visual.
        self.itens.append(item)
        self.lista.insert("end", descricao(item))
        self.ajustar_lista()

    def montar_lanche(self, base):
        """Cria um novo lanche com os extras, preservando o produto do cardápio."""
        lanche = Lanche(base.codigo, base.nome, base.preco_base)
        if self.bacon.get():
            lanche.adicionais.append(Adicional("Bacon", 2.50))
        if self.ovo.get():
            lanche.adicionais.append(Adicional("Ovo", 2.00))
        return lanche

    def montar_bebida(self, base):
        """Cria uma nova bebida com o tamanho selecionado, sem alterar o cardápio."""
        return Bebida(base.codigo, base.nome, base.preco_base, self.tamanho.get())

    def remover(self):
        """Remove o mesmo índice da lista de objetos e da lista mostrada na tela."""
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
        """Valida o rascunho, cria o tipo de Pedido e abre a revisão sem fechá-lo."""
        if not self.itens:
            messagebox.showerror("Pedido", "Adicione pelo menos um item.", parent=self)
            return
        # A numeração usa a quantidade de pedidos registrados nesta execução.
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
        """Pede confirmação para descartar itens em montagem antes de sair da tela."""
        if self.itens:
            descartar = messagebox.askyesno(
                "Pedido", "Descartar o pedido em montagem?", parent=self)
            if not descartar:
                return
        self.app.mostrar(TelaRelatorio)


def descricao(item):
    """Monta o texto do produto, incluindo tamanho, extras e preço final."""
    texto = item.nome
    lanche = None
    bebida = None
    # Se for combo, examina seus dois componentes; avulsos têm só um deles.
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
    """Revisão dos itens, endereço, subtotal, taxa e total antes de registrar."""

    def __init__(self, app, pedido):
        """Recebe o pedido em montagem e mostra os valores calculados pelo modelo."""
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
        """Registra o pedido no sistema e abre um formulário vazio para o próximo."""
        try:
            self.app.sistema.cadastrar_pedido(self.pedido)
        except ValueError as erro:
            messagebox.showerror("Pedido", str(erro), parent=self)
            return
        messagebox.showinfo("Pedido", f"Pedido Nº {self.pedido.numero} confirmado e enviado à cozinha.", parent=self)
        self.app.mostrar(TelaNovoPedido)

    def voltar(self):
        """Reabre a montagem e restaura os itens, o tipo e o endereço do pedido."""
        self.app.mostrar(TelaNovoPedido)
        nova_tela = self.app.tela_atual
        # Reaproveita os objetos já personalizados; não recria os produtos.
        nova_tela.itens = self.pedido.itens
        for item in nova_tela.itens:
            nova_tela.lista.insert("end", descricao(item))
        nova_tela.ajustar_lista()
        if isinstance(self.pedido, PedidoDelivery):
            nova_tela.tipo.set("Delivery")
            nova_tela.endereco.insert(0, self.pedido.endereco)


class TelaCozinha(tk.Frame):
    """Lista os pedidos registrados e permite avançar suas etapas de produção."""

    def __init__(self, app):
        """Cria a lista de pedidos, os detalhes e o botão de avançar status."""
        super().__init__(app.conteudo, padx=20, pady=17)
        self.app = app
        titulo(self, "Painel da cozinha", "Cozinha")
        rotulo(self, "Pedidos")
        self.lista = criar_lista(self, 1)
        # Este evento ocorre quando a seleção da lista muda.
        self.lista.bind("<<ListboxSelect>>", self.mostrar_itens)
        # O endereço pode ser longo; wraplength permite quebrar o texto em linhas.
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
        """Atende ao botão da cozinha e retorna ao login pela janela principal."""
        self.app.sair()

    def atualizar(self):
        """Limpa a lista visível e a preenche novamente com os pedidos do sistema."""
        # delete(0, 'end') remove todas as linhas apenas do controle visual.
        self.lista.delete(0, "end")
        # Polimorfismo, ponto 2: PedidoBalcao e PedidoDelivery implementam taxa().
        # O mesmo laço atende aos dois tipos sem verificar a classe do pedido.
        for pedido in self.app.sistema.pedidos:
            taxa = reais(pedido.taxa())
            linha = f"Nº {pedido.numero} | {pedido.status} | Taxa {taxa}"
            self.lista.insert("end", linha)
        self.lista.configure(height=max(1, min(5, self.lista.size())))

    def mostrar_itens(self, evento=None):
        """Mostra o destino, os produtos e a próxima etapa do pedido selecionado."""
        self.itens.delete(0, "end")
        # Limpa o destino anterior para não mostrar um endereço de outro pedido.
        self.entrega.configure(text="")
        self.detalhes.configure(text="")
        self.botao_avancar.configure(state="disabled")
        self.proximo.configure(text="Selecione um pedido.")
        if self.lista.size() == 0:
            self.proximo.configure(text="Nenhum pedido recebido.")
        selecao = self.lista.curselection()
        if selecao:
            # A ordem da lista visual é a mesma da lista de objetos do sistema.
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
        """Solicita ao modelo o avanço de status e atualiza os detalhes na tela."""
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
        # Restaura a seleção porque atualizar() apagou e recriou as linhas.
        self.lista.selection_set(indice)
        self.mostrar_itens()


class TelaRelatorio(tk.Frame):
    """Apresenta o resumo das vendas do dia calculado pelo objeto Lanchonete."""

    def __init__(self, app):
        """Consulta o relatório e exibe os valores recebidos no dicionário."""
        super().__init__(app.conteudo, padx=20, pady=17)
        self.app = app
        relatorio = app.sistema.relatorio_dia()
        # strftime formata a data como dia/mês/ano.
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
        """Sai do relatório e abre uma nova tela de montagem de pedido."""
        self.app.mostrar(TelaNovoPedido)
