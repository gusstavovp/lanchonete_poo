"""Regras da lanchonete: produtos, pedidos, funcionários e vendas.

Uma classe descreve um tipo de objeto; seus atributos guardam dados e seus
métodos definem ações. Por exemplo, Lanche guarda o nome e calcula seu preço.
Nos métodos, self representa o próprio objeto que está sendo utilizado.
__init__ inicializa os atributos quando criamos um objeto.

Este arquivo cuida das regras. A exibição dos dados fica em interface.py.
Os dados ficam na memória: ao encerrar o programa, os pedidos são perdidos.
"""

# ABC permite criar classes abstratas; abstractmethod marca métodos obrigatórios.
from abc import ABC, abstractmethod
# datetime fornece a data e a hora; isfinite rejeita infinito e NaN (não número).
from datetime import datetime
from math import isfinite


class ItemCardapio(ABC):
    """Base dos produtos. Cada classe filha implementa seu preço final."""

    def __init__(self, codigo, nome, preco_base):
        """Inicializa os dados que todos os produtos têm em comum."""
        self.codigo = codigo
        self.nome = nome
        # Esta atribuição passa pelo setter abaixo para validar o preço.
        self.preco_base = preco_base

    # property permite ler item.preco_base sem chamar um método com parênteses.
    @property
    def preco_base(self):
        """Retorna o preço armazenado no atributo interno."""
        return self.__preco_base

    # O setter é executado ao atribuir um valor a item.preco_base.
    @preco_base.setter
    def preco_base(self, valor):
        """Só altera o preço depois de verificar se o valor é válido."""
        if not isinstance(valor, (int, float)):
            raise ValueError("O preço base deve ser um número maior ou igual a zero.")
        if valor < 0 or not isfinite(valor):
            raise ValueError("O preço base deve ser um número maior ou igual a zero.")
        # Os dois sublinhados dificultam o acesso direto (encapsulamento).
        self.__preco_base = valor

    # A classe abstrata não pode ser instanciada; as filhas implementam o método.
    @abstractmethod
    def preco_final(self):
        """Define a operação de preço que cada tipo de produto deve implementar."""
        # pass deixa o corpo sem implementação; o cálculo será feito nas filhas.
        pass


class Adicional:
    """Representa um ingrediente extra, como bacon ou ovo, com seu preço."""

    def __init__(self, nome, preco):
        """Guarda os dados do adicional para usá-los no cálculo do lanche."""
        self.nome = nome
        self.preco = preco


class Lanche(ItemCardapio):
    """Herda os dados de ItemCardapio e acrescenta uma lista de adicionais."""

    def __init__(self, codigo, nome, preco_base):
        """Inicializa o produto e começa com uma lista vazia de adicionais."""
        # super() chama a implementação da classe mãe, evitando repeti-la.
        super().__init__(codigo, nome, preco_base)
        self.adicionais = []

    def preco_final(self):
        """Soma o preço base ao preço de cada adicional escolhido."""
        preco = self.preco_base
        for adicional in self.adicionais:
            preco += adicional.preco
        # round(..., 2) arredonda o resultado para duas casas decimais.
        return round(preco, 2)


class Bebida(ItemCardapio):
    """Produto cujo preço depende do tamanho: P, M ou G."""

    def __init__(self, codigo, nome, preco_base, tamanho="P"):
        """Usa P como padrão e recusa tamanhos diferentes dos três permitidos."""
        super().__init__(codigo, nome, preco_base)
        if tamanho not in ("P", "M", "G"):
            raise ValueError("Escolha P, M ou G.")
        self.tamanho = tamanho

    def preco_final(self):
        """Mantém o preço de P; M custa 30% a mais e G custa 60% a mais."""
        preco = self.preco_base
        if self.tamanho == "M":
            preco = self.preco_base * 1.30
        elif self.tamanho == "G":
            preco = self.preco_base * 1.60
        return round(preco, 2)


class Combo(ItemCardapio):
    """Composição: um combo contém um objeto Lanche e um objeto Bebida."""

    def __init__(self, codigo, nome, lanche, bebida):
        """Recebe os dois produtos já montados e guarda suas referências."""
        super().__init__(codigo, nome, lanche.preco_base + bebida.preco_base)
        self.lanche = lanche
        self.bebida = bebida

    def preco_final(self):
        """Aplica 10% de desconto sobre os preços finais dos dois produtos."""
        subtotal = self.lanche.preco_final() + self.bebida.preco_final()
        # Com 10% de desconto, o cliente paga 90% do subtotal.
        preco_com_desconto = subtotal * 0.90
        return round(preco_com_desconto, 2)


class Pedido(ABC):
    """Reúne os itens e controla o fechamento e as etapas do pedido."""

    # Tupla com a ordem das etapas. Maiúsculas indicam uma constante por convenção.
    STATUS = ("Recebido", "Em preparo", "Pronto", "Entregue")

    def __init__(self, numero):
        """Cria um pedido em montagem, ainda sem itens nem status de produção."""
        self.numero = numero
        # A lista recebe objetos Lanche, Bebida ou Combo, e não só seus nomes.
        self.itens = []
        # None significa que ainda não existe um valor para esse atributo.
        self.__status = None
        # O total registrado e a data só são definidos ao fechar o pedido.
        self.total = 0.0
        self.data_hora = None
        self.fechado = False
        self.atendente = None

    @property
    def status(self):
        """Permite consultar a etapa atual sem acessar diretamente __status."""
        return self.__status

    @status.setter
    def status(self, valor):
        """Impede mudar o status antes do fechamento ou pular etapas."""
        if not self.fechado:
            raise ValueError("Feche o pedido antes de avançar.")
        proximo = self.proximo_status()
        if proximo is None or valor != proximo:
            raise ValueError("O status deve avançar uma etapa por vez.")
        self.__status = valor

    def proximo_status(self):
        """Consulta a próxima etapa; retorna None se não houver avanço possível."""
        # O índice -1 acessa o último elemento da tupla: Entregue.
        if not self.fechado or self.status == self.STATUS[-1]:
            return None
        # index encontra a posição atual; somar 1 aponta para a etapa seguinte.
        indice_atual = self.STATUS.index(self.status)
        return self.STATUS[indice_atual + 1]

    def avancar_status(self):
        """Muda o pedido para a próxima etapa ou informa por que não pode avançar."""
        if not self.fechado:
            raise ValueError("Feche o pedido antes de avançar.")
        proximo = self.proximo_status()
        if proximo is None:
            raise ValueError("O pedido já foi entregue.")
        # Usa o setter para manter a validação em um único lugar.
        self.status = proximo

    def calcular_subtotal(self):
        """Soma os produtos sem incluir a taxa de entrega."""
        subtotal = 0.0
        # Polimorfismo, ponto 1: a lista pode misturar Lanche, Bebida e Combo.
        # O laço chama o método sobrescrito sem usar if para verificar a classe.
        for item in self.itens:
            subtotal += item.preco_final()
        return round(subtotal, 2)

    def calcular_total(self):
        """Acrescenta a taxa definida pela classe do pedido ao subtotal."""
        subtotal = self.calcular_subtotal()
        taxa = self.taxa()
        return round(subtotal + taxa, 2)

    def fechar(self):
        """Valida o pedido e registra total, horário e início da produção."""
        if self.fechado:
            raise ValueError("O pedido já foi fechado.")
        if not self.itens:
            raise ValueError("Adicione pelo menos um item.")
        self.total = self.calcular_total()
        self.data_hora = datetime.now()
        # Define o primeiro status diretamente; o setter só permite avanços.
        self.__status = "Recebido"
        self.fechado = True

    @abstractmethod
    def taxa(self):
        """Obriga cada classe filha a informar sua taxa."""
        pass


class PedidoBalcao(Pedido):
    """Pedido retirado no balcão, com as regras comuns herdadas de Pedido."""

    def __init__(self, numero):
        """Mostra explicitamente a inicialização da classe mãe nesta hierarquia."""
        super().__init__(numero)

    def taxa(self):
        """Pedidos de balcão não têm taxa de entrega."""
        return 0.0


class PedidoDelivery(Pedido):
    """Pedido com endereço de entrega e taxa fixa de R$ 5,00."""

    def __init__(self, numero, endereco):
        """Inicializa o pedido e exige um endereço com algum conteúdo."""
        super().__init__(numero)
        # strip remove espaços do início e do fim do texto.
        self.endereco = endereco.strip()
        if not self.endereco:
            raise ValueError("Informe o endereço de entrega.")

    def taxa(self):
        """Retorna o valor fixo cobrado pela entrega."""
        return 5.0


class Funcionario:
    """Guarda o acesso, o perfil e o controle de tentativas de um funcionário."""

    MAX_TENTATIVAS = 3

    def __init__(self, usuario, senha, perfil):
        """Valida o perfil e cria uma conta desbloqueada, sem tentativas erradas."""
        # O diagrama prevê somente estes dois perfis de funcionário.
        if perfil not in ("atendente", "cozinha"):
            raise ValueError("O perfil deve ser atendente ou cozinha.")
        self.usuario = usuario
        # A senha é interna à classe; dois sublinhados não são criptografia.
        self.__senha = senha
        # O perfil identifica se a conta é de atendente ou de cozinha.
        self.perfil = perfil
        self.tentativas = 0
        self.bloqueado = False

    def autenticar(self, senha):
        """Retorna True no acerto; conta erros e bloqueia após três falhas seguidas."""
        if self.bloqueado:
            return False
        if senha == self.__senha:
            # Um acerto zera os erros anteriores, se a conta ainda não foi bloqueada.
            self.tentativas = 0
            return True
        self.tentativas += 1
        self.bloqueado = self.tentativas >= self.MAX_TENTATIVAS
        return False


class Lanchonete:
    """Guarda os cadastros, o funcionário conectado e os pedidos registrados."""

    def __init__(self):
        """Prepara as listas de objetos e inicia o sistema sem usuário conectado."""
        self.cardapio = []
        self.funcionarios = []
        self.pedidos = []
        self.funcionario_atual = None

    def buscar_funcionario(self, usuario):
        """Procura uma conta pelo nome e retorna o objeto ou None se não encontrar."""
        # casefold permite comparar os nomes ignorando maiúsculas e minúsculas.
        usuario = usuario.strip().casefold()
        for funcionario in self.funcionarios:
            if funcionario.usuario.casefold() == usuario:
                return funcionario
        return None

    def login(self, usuario, senha):
        """Busca a conta, verifica a senha e guarda quem entrou no sistema."""
        self.funcionario_atual = None
        funcionario = self.buscar_funcionario(usuario)
        if funcionario is None:
            return False
        if funcionario.autenticar(senha):
            self.funcionario_atual = funcionario
            return True
        if funcionario.bloqueado:
            raise ValueError("Usuário bloqueado após 3 senhas erradas.")
        return False

    def cadastrar_pedido(self, pedido):
        """Fecha o pedido, registra o atendente e adiciona o objeto à lista."""
        # Se fechar() gerar ValueError, a execução para e o pedido não é adicionado.
        pedido.fechar()
        if self.funcionario_atual is not None:
            pedido.atendente = self.funcionario_atual.usuario
        self.pedidos.append(pedido)

    def relatorio_dia(self):
        """Conta os pedidos fechados de hoje, o faturamento e o item mais vendido."""
        hoje = datetime.now().date()
        quantidade = 0
        total = 0.0
        # Dicionários relacionam uma chave (código) a um valor (quantidade ou nome).
        quantidade_por_item = {}
        nome_por_codigo = {}

        for pedido in self.pedidos:
            # continue pula este pedido e passa para o próximo da lista.
            if not pedido.fechado or pedido.data_hora.date() != hoje:
                continue
            quantidade += 1
            total += pedido.total
            for item in pedido.itens:
                if item.codigo not in quantidade_por_item:
                    quantidade_por_item[item.codigo] = 0
                quantidade_por_item[item.codigo] += 1
                nome_por_codigo[item.codigo] = item.nome

        # Procura a maior contagem. Em empate, mantém o primeiro código encontrado.
        item_mais_vendido = None
        maior_quantidade = 0
        for codigo, quantidade_vendida in quantidade_por_item.items():
            if quantidade_vendida > maior_quantidade:
                maior_quantidade = quantidade_vendida
                item_mais_vendido = nome_por_codigo[codigo]

        # A tela de relatório usa estas chaves para obter os valores exibidos.
        return {
            "pedidos_fechados": quantidade,
            "total_vendido": round(total, 2),
            "item_mais_vendido": item_mais_vendido,
            "qtd_item_mais_vendido": maior_quantidade,
        }
