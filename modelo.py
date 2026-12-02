"""Regras da Lanchonete (Tema 5), com dados em memória."""

from abc import ABC, abstractmethod


def validar_preco(valor):
    try:
        preco = float(valor)
    except (TypeError, ValueError, OverflowError):
        raise ValueError("Informe um preço válido.") from None
    if not 0 <= preco < float("inf"):
        raise ValueError("Informe um preço válido, maior ou igual a zero.")
    return round(preco, 2)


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
        self.__preco_base = validar_preco(valor)

    @abstractmethod
    def preco_final(self):
        """Calcula o valor com as opções do item."""


class Lanche(ItemCardapio):
    def __init__(self, codigo, nome, preco_base, adicionais=()):
        super().__init__(codigo, nome, preco_base)
        self.adicionais = []
        for nome_adicional, preco in adicionais:
            self.adicionar_adicional(nome_adicional, preco)

    def adicionar_adicional(self, nome, preco):
        self.adicionais.append((nome, validar_preco(preco)))

    def preco_final(self):
        return round(self.preco_base + sum(preco for _, preco in self.adicionais), 2)


class Bebida(ItemCardapio):
    FATORES = {"P": 1, "M": 1.30, "G": 1.60}

    def __init__(self, codigo, nome, preco_base, tamanho="P"):
        super().__init__(codigo, nome, preco_base)
        self.tamanho = tamanho

    @property
    def tamanho(self):
        return self.__tamanho

    @tamanho.setter
    def tamanho(self, valor):
        if not isinstance(valor, str) or valor not in self.FATORES:
            raise ValueError("O tamanho deve ser P, M ou G.")
        self.__tamanho = valor

    def preco_final(self):
        return round(self.preco_base * self.FATORES[self.tamanho], 2)


class Combo(ItemCardapio):
    def __init__(self, codigo, nome, lanche, bebida):
        if not isinstance(lanche, Lanche) or not isinstance(bebida, Bebida):
            raise ValueError("O combo precisa de um lanche e uma bebida.")
        self.lanche = lanche
        self.bebida = bebida
        super().__init__(codigo, nome, lanche.preco_base + bebida.preco_base)

    def preco_final(self):
        soma = self.lanche.preco_final() + self.bebida.preco_final()
        return round(soma * 0.90, 2)


class Pedido(ABC):
    STATUS = ("Recebido", "Em preparo", "Pronto", "Entregue")

    def __init__(self, numero):
        self.numero = numero
        self.__itens = []
        self.__status = self.STATUS[0]
        self.__data = None
        self.__subtotal_fechado = None

    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, valor):
        indice = self.STATUS.index(self.status) + 1
        if indice == len(self.STATUS) or valor != self.STATUS[indice]:
            raise ValueError("O status só pode avançar para a próxima etapa.")
        self.__status = valor

    def avancar_status(self):
        indice = self.STATUS.index(self.status) + 1
        if indice == len(self.STATUS):
            raise ValueError("O pedido já foi entregue.")
        self.status = self.STATUS[indice]

    @property
    def itens(self):
        return self.__itens.copy()

    @property
    def data(self):
        return self.__data

    def adicionar_item(self, item):
        if self.data is not None:
            raise ValueError("O pedido já foi fechado.")
        if not isinstance(item, ItemCardapio):
            raise ValueError("Selecione um item do cardápio.")
        self.__itens.append(item)

    def fechar(self, dia):
        if self.data is not None:
            raise ValueError("O pedido já foi fechado.")
        if not self.__itens:
            raise ValueError("Adicione pelo menos um item.")
        self.__subtotal_fechado = self.subtotal
        self.__data = dia

    @property
    def subtotal(self):
        if self.__subtotal_fechado is not None:
            return self.__subtotal_fechado
        subtotal = 0.0
        for item in self.__itens:
            subtotal += item.preco_final()
        return round(subtotal, 2)

    @property
    def total(self):
        return round(self.subtotal + self.taxa(), 2)

    @abstractmethod
    def taxa(self):
        """Retorna a taxa do tipo de pedido."""


class PedidoBalcao(Pedido):
    def __init__(self, numero):
        super().__init__(numero)

    def taxa(self):
        return 0.00


class PedidoDelivery(Pedido):
    def __init__(self, numero, endereco):
        super().__init__(numero)
        if not isinstance(endereco, str) or not endereco.strip():
            raise ValueError("Informe o endereço de entrega.")
        self.endereco = endereco.strip()

    def taxa(self):
        return 5.00


class Funcionario:
    PERFIS = ("atendente", "cozinha")

    def __init__(self, nome, usuario, senha, perfil):
        if perfil not in self.PERFIS:
            raise ValueError("Selecione o perfil atendente ou cozinha.")
        self.nome = nome
        self.usuario = usuario
        self.perfil = perfil
        self.__senha = senha
        self.__tentativas = 0

    @property
    def bloqueado(self):
        return self.__tentativas >= 3

    def autenticar(self, senha):
        if self.bloqueado:
            raise PermissionError("Usuário bloqueado após três senhas incorretas.")
        if senha == self.__senha:
            self.__tentativas = 0
            return
        self.__tentativas += 1
        if self.bloqueado:
            raise PermissionError("Usuário bloqueado após três senhas incorretas.")
        raise ValueError("Usuário ou senha inválidos.")


class Lanchonete:
    def __init__(self):
        self.cardapio = []
        self.funcionarios = []
        self.pedidos = []
        self.__proximo_numero = 1

    def login(self, usuario, senha):
        for funcionario in self.funcionarios:
            if funcionario.usuario == usuario:
                funcionario.autenticar(senha)
                return funcionario
        raise ValueError("Usuário ou senha inválidos.")

    def precos_cardapio(self):
        precos = []
        for item in self.cardapio:
            precos.append((item.codigo, item.nome, item.preco_final()))
        return precos

    def novo_pedido(self, tipo, endereco=""):
        numero = self.__proximo_numero
        if tipo == "balcao":
            pedido = PedidoBalcao(numero)
        elif tipo == "delivery":
            pedido = PedidoDelivery(numero, endereco)
        else:
            raise ValueError("Selecione o tipo balcao ou delivery.")
        self.__proximo_numero += 1
        return pedido

    def fechar_pedido(self, pedido, dia):
        pedido.fechar(dia)
        self.pedidos.append(pedido)

    def relatorio_do_dia(self, dia):
        quantidade = 0
        total_vendido = 0.00
        unidades_por_codigo = {}
        nomes = {}
        for pedido in self.pedidos:
            if pedido.data != dia:
                continue
            quantidade += 1
            total_vendido += pedido.total
            for item in pedido.itens:
                unidades_por_codigo[item.codigo] = unidades_por_codigo.get(item.codigo, 0) + 1
                nomes.setdefault(item.codigo, item.nome)

        mais_vendido = None
        if unidades_por_codigo:
            codigo = max(unidades_por_codigo, key=unidades_por_codigo.get)
            unidades = unidades_por_codigo[codigo]
            mais_vendido = {"codigo": codigo, "nome": nomes[codigo], "unidades": unidades}
        return {
            "quantidade_pedidos": quantidade,
            "total_vendido": round(total_vendido, 2),
            "item_mais_vendido": mais_vendido,
        }
