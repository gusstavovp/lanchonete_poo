from abc import ABC, abstractmethod
from datetime import datetime


class ItemCardapio(ABC):
    def __init__(self, codigo, nome, preco_base):
        self.codigo = codigo
        self.nome = nome
        self.preco_base = preco_base

    @property
    def preco_base(self):
        return self.__preco_base

    @preco_base.setter
    def preco_base(self, valor):
        if not isinstance(valor, (int, float)) or not 0 <= valor < float("inf"):
            raise ValueError("O preço base deve ser um número maior ou igual a zero.")
        self.__preco_base = valor

    @abstractmethod
    def preco_final(self):
        pass


class Adicional:
    def __init__(self, nome, preco):
        self.nome = nome
        self.preco = preco


class Lanche(ItemCardapio):
    def __init__(self, codigo, nome, preco_base):
        super().__init__(codigo, nome, preco_base)
        self.adicionais = []

    def preco_final(self):
        preco = self.preco_base
        for adicional in self.adicionais:
            preco += adicional.preco
        return round(preco, 2)


class Bebida(ItemCardapio):
    def __init__(self, codigo, nome, preco_base, tamanho="P"):
        super().__init__(codigo, nome, preco_base)
        if tamanho not in ("P", "M", "G"):
            raise ValueError("Escolha P, M ou G.")
        self.tamanho = tamanho

    def preco_final(self):
        fatores = {"P": 1, "M": 1.30, "G": 1.60}
        return round(self.preco_base * fatores[self.tamanho], 2)


class Combo(ItemCardapio):
    def __init__(self, codigo, nome, lanche, bebida):
        super().__init__(codigo, nome, lanche.preco_base + bebida.preco_base)
        self.lanche = lanche
        self.bebida = bebida

    def preco_final(self):
        soma = self.lanche.preco_final() + self.bebida.preco_final()
        return round(soma * 0.90, 2)


class Pedido(ABC):
    STATUS = ("Recebido", "Em preparo", "Pronto", "Entregue")

    def __init__(self, numero):
        self.numero = numero
        self.itens = []
        self.__status = None
        self.total = 0.0
        self.data_hora = None
        self.fechado = False
        self.atendente = None

    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, valor):
        if not self.fechado:
            raise ValueError("Feche o pedido antes de avançar.")
        indice = self.STATUS.index(self.__status) + 1
        if indice == len(self.STATUS) or valor != self.STATUS[indice]:
            raise ValueError("O status deve avançar uma etapa por vez.")
        self.__status = valor

    def avancar_status(self):
        if not self.fechado:
            raise ValueError("Feche o pedido antes de avançar.")
        indice = self.STATUS.index(self.status) + 1
        if indice == len(self.STATUS):
            raise ValueError("O pedido já foi entregue.")
        self.status = self.STATUS[indice]

    def calcular_subtotal(self):
        soma = 0.0
        for item in self.itens:
            soma += item.preco_final()
        return round(soma, 2)

    def calcular_total(self):
        return round(self.calcular_subtotal() + self.taxa(), 2)

    def fechar(self):
        if self.fechado:
            raise ValueError("O pedido já foi fechado.")
        if not self.itens:
            raise ValueError("Adicione pelo menos um item.")
        self.total = self.calcular_total()
        self.data_hora = datetime.now()
        self.__status = "Recebido"
        self.fechado = True

    @abstractmethod
    def taxa(self):
        pass


class PedidoBalcao(Pedido):
    def __init__(self, numero):
        super().__init__(numero)

    def taxa(self):
        return 0.0


class PedidoDelivery(Pedido):
    def __init__(self, numero, endereco):
        super().__init__(numero)
        self.endereco = endereco.strip()
        if not self.endereco:
            raise ValueError("Informe o endereço de entrega.")

    def taxa(self):
        return 5.0


class Funcionario:
    MAX_TENTATIVAS = 3

    def __init__(self, usuario, senha, perfil):
        self.usuario = usuario
        self.__senha = senha
        self.perfil = perfil
        self.tentativas = 0
        self.bloqueado = False

    def autenticar(self, senha):
        if self.bloqueado:
            return False
        if senha == self.__senha:
            self.tentativas = 0
            return True
        self.tentativas += 1
        self.bloqueado = self.tentativas >= self.MAX_TENTATIVAS
        return False


class Lanchonete:
    def __init__(self):
        self.cardapio = []
        self.funcionarios = []
        self.pedidos = []
        self.funcionario_atual = None

    def buscar_funcionario(self, usuario):
        usuario = usuario.strip().casefold()
        for funcionario in self.funcionarios:
            if funcionario.usuario.casefold() == usuario:
                return funcionario
        return None

    def login(self, usuario, senha):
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
        pedido.fechar()
        if self.funcionario_atual is not None:
            pedido.atendente = self.funcionario_atual.usuario
        self.pedidos.append(pedido)

    def relatorio_dia(self):
        hoje = datetime.now().date()
        quantidade = 0
        total = 0.0
        contagem = {}
        nomes = {}

        for pedido in self.pedidos:
            if not pedido.fechado or pedido.data_hora.date() != hoje:
                continue
            quantidade += 1
            total += pedido.total
            for item in pedido.itens:
                contagem[item.codigo] = contagem.get(item.codigo, 0) + 1
                nomes[item.codigo] = item.nome

        codigo = max(contagem, key=contagem.get, default=None)
        return {
            "pedidos_fechados": quantidade,
            "total_vendido": round(total, 2),
            "item_mais_vendido": nomes.get(codigo),
            "qtd_item_mais_vendido": contagem.get(codigo, 0),
        }
