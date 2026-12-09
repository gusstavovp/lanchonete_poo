# Regras dos produtos, pedidos e acesso dos funcionários.

from abc import ABC, abstractmethod
from datetime import datetime
from math import isfinite


class ItemCardapio(ABC):

    # Base comum dos produtos do cardápio.
    def __init__(self, codigo, nome, preco_base):
        # Guarda código, nome e preço validado.
        self.codigo = codigo
        self.nome = nome
        self.preco_base = preco_base

    @property
    def preco_base(self):
        # Consulta o preço base do produto.
        return self.__preco_base

    @preco_base.setter
    def preco_base(self, valor):
        # Valida o novo preço antes de salvar.
        if not isinstance(valor, (int, float)):
            raise ValueError("O preço base deve ser um número maior ou igual a zero.")
        if valor < 0 or not isfinite(valor):
            raise ValueError("O preço base deve ser um número maior ou igual a zero.")
        self.__preco_base = valor

    @abstractmethod
    def preco_final(self):
        # Define o cálculo que cada tipo de produto deve implementar.
        pass


class Adicional:

    # Ingrediente extra com nome e preço.
    def __init__(self, nome, preco):
        # Guarda o nome e o preço do ingrediente.
        self.nome = nome
        self.preco = preco


class Lanche(ItemCardapio):

    # Lanche que pode receber adicionais.
    def __init__(self, codigo, nome, preco_base):
        # Cria o lanche com a lista de adicionais vazia.
        super().__init__(codigo, nome, preco_base)
        self.adicionais = []

    def preco_final(self):
        # Soma o preço base e os adicionais escolhidos.
        preco = self.preco_base
        for adicional in self.adicionais:
            preco += adicional.preco
        return round(preco, 2)


class Bebida(ItemCardapio):

    # Bebida com preço de acordo com o tamanho.
    def __init__(self, codigo, nome, preco_base, tamanho="P"):
        # Cria a bebida e verifica o tamanho informado.
        super().__init__(codigo, nome, preco_base)
        if tamanho not in ("P", "M", "G"):
            raise ValueError("Escolha P, M ou G.")
        self.tamanho = tamanho

    def preco_final(self):
        # Calcula o preço para o tamanho P, M ou G.
        preco = self.preco_base
        if self.tamanho == "M":
            preco = self.preco_base * 1.30
        elif self.tamanho == "G":
            preco = self.preco_base * 1.60
        return round(preco, 2)


class Combo(ItemCardapio):

    # Junta um lanche e uma bebida com desconto.
    def __init__(self, codigo, nome, lanche, bebida):
        # Guarda o lanche e a bebida escolhidos.
        super().__init__(codigo, nome, lanche.preco_base + bebida.preco_base)
        self.lanche = lanche
        self.bebida = bebida

    def preco_final(self):
        # Aplica 10% de desconto na soma do lanche e da bebida.
        subtotal = self.lanche.preco_final() + self.bebida.preco_final()
        preco_com_desconto = subtotal * 0.90
        return round(preco_com_desconto, 2)


class Pedido(ABC):

    # Base dos pedidos, com itens, valores e etapas de preparo.
    STATUS = ("Recebido", "Em preparo", "Pronto", "Entregue")

    def __init__(self, numero):
        # Cria um pedido vazio, ainda sem fechamento.
        self.numero = numero
        self.itens = []
        self.__status = None
        self.total = 0.0
        self.data_hora = None
        self.fechado = False
        self.atendente = None

    @property
    def status(self):
        # Consulta a etapa atual do pedido.
        return self.__status

    @status.setter
    def status(self, valor):
        # Permite mudar apenas para a próxima etapa do pedido.
        if not self.fechado:
            raise ValueError("Feche o pedido antes de avançar.")
        proximo = self.proximo_status()
        if proximo is None or valor != proximo:
            raise ValueError("O status deve avançar uma etapa por vez.")
        self.__status = valor

    def proximo_status(self):
        # Informa a próxima etapa, se ainda houver uma.
        if not self.fechado or self.status == self.STATUS[-1]:
            return None
        indice_atual = self.STATUS.index(self.status)
        return self.STATUS[indice_atual + 1]

    def avancar_status(self):
        # Passa o pedido para a próxima etapa permitida.
        if not self.fechado:
            raise ValueError("Feche o pedido antes de avançar.")
        proximo = self.proximo_status()
        if proximo is None:
            raise ValueError("O pedido já foi entregue.")
        self.status = proximo

    def calcular_subtotal(self):
        # Soma o preço dos itens sem a taxa de entrega.
        subtotal = 0.0
        for item in self.itens:
            subtotal += item.preco_final()
        return round(subtotal, 2)

    def calcular_total(self):
        # Soma o subtotal e a taxa de entrega.
        subtotal = self.calcular_subtotal()
        taxa = self.taxa()
        return round(subtotal + taxa, 2)

    def fechar(self):
        # Valida os itens e registra total, horário e status inicial.
        if self.fechado:
            raise ValueError("O pedido já foi fechado.")
        if not self.itens:
            raise ValueError("Adicione pelo menos um item.")
        self.total = self.calcular_total()
        self.data_hora = datetime.now()
        # O pedido começa como Recebido; depois segue a ordem dos status.
        self.__status = "Recebido"
        self.fechado = True

    @abstractmethod
    def taxa(self):
        # Define a taxa que cada tipo de pedido deve informar.
        pass


class PedidoBalcao(Pedido):

    # Pedido para retirada, sem taxa de entrega.
    def __init__(self, numero):
        # Inicia os dados do pedido de balcão.
        super().__init__(numero)

    def taxa(self):
        # Retorna zero, pois a retirada é no local.
        return 0.0


class PedidoDelivery(Pedido):

    # Pedido com endereço e taxa de entrega.
    def __init__(self, numero, endereco):
        # Inicia o pedido e exige um endereço de entrega.
        super().__init__(numero)
        self.endereco = endereco.strip()
        if not self.endereco:
            raise ValueError("Informe o endereço de entrega.")

    def taxa(self):
        # Retorna a taxa fixa de R$ 5,00.
        return 5.0


class Funcionario:

    # Conta do funcionário e controle das tentativas de login.
    MAX_TENTATIVAS = 3

    def __init__(self, usuario, senha, perfil):
        # Valida o perfil e cria a conta desbloqueada.
        if perfil not in ("atendente", "cozinha"):
            raise ValueError("O perfil deve ser atendente ou cozinha.")
        self.usuario = usuario
        self.__senha = senha
        self.perfil = perfil
        self.tentativas = 0
        self.bloqueado = False

    def autenticar(self, senha):
        # Confere a senha e bloqueia a conta após três erros.
        if self.bloqueado:
            return False
        if senha == self.__senha:
            self.tentativas = 0
            return True
        self.tentativas += 1
        self.bloqueado = self.tentativas >= self.MAX_TENTATIVAS
        return False


class Lanchonete:

    # Guarda os cadastros, os pedidos e o acesso ao sistema.
    def __init__(self):
        # Inicia os cadastros e pedidos vazios, sem usuário conectado.
        self.cardapio = []
        self.funcionarios = []
        self.pedidos = []
        self.funcionario_atual = None

    def buscar_funcionario(self, usuario):
        # Busca a conta pelo nome de usuário.
        usuario = usuario.strip().casefold()
        for funcionario in self.funcionarios:
            if funcionario.usuario.casefold() == usuario:
                return funcionario
        return None

    def login(self, usuario, senha):
        # Verifica o acesso e guarda o funcionário conectado.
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
        # Fecha o pedido, registra o atendente e salva na lista.
        pedido.fechar()
        if self.funcionario_atual is not None:
            pedido.atendente = self.funcionario_atual.usuario
        self.pedidos.append(pedido)

    def relatorio_dia(self):
        # Resumo das vendas de hoje.
        hoje = datetime.now().date()
        quantidade = 0
        total = 0.0
        quantidade_por_item = {}
        nome_por_codigo = {}

        for pedido in self.pedidos:
            if not pedido.fechado or pedido.data_hora.date() != hoje:
                continue
            quantidade += 1
            total += pedido.total
            for item in pedido.itens:
                if item.codigo not in quantidade_por_item:
                    quantidade_por_item[item.codigo] = 0
                quantidade_por_item[item.codigo] += 1
                nome_por_codigo[item.codigo] = item.nome

        item_mais_vendido = None
        maior_quantidade = 0
        for codigo, quantidade_vendida in quantidade_por_item.items():
            if quantidade_vendida > maior_quantidade:
                maior_quantidade = quantidade_vendida
                item_mais_vendido = nome_por_codigo[codigo]

        return {
            "pedidos_fechados": quantidade,
            "total_vendido": round(total, 2),
            "item_mais_vendido": item_mais_vendido,
            "qtd_item_mais_vendido": maior_quantidade,
        }
