"""Testes automáticos das regras do sistema, usando unittest do próprio Python.

Cada método test_ verifica um comportamento. assertEqual compara valores;
assertTrue/assertFalse verificam condições. O bloco assertRaises confirma que
uma operação inválida gera a exceção esperada, em vez de aceitar o valor.
Para executar todos os testes: python -m unittest discover -p 'teste_*.py' -v
"""

from datetime import datetime, timedelta
import unittest

from modelo import Adicional, Bebida, Combo, Funcionario, ItemCardapio
from modelo import Lanche, Lanchonete, Pedido, PedidoBalcao, PedidoDelivery


class TesteModelo(unittest.TestCase):
    """Agrupa os testes das classes de produtos, pedidos e funcionários."""

    def setUp(self):
        """Roda antes de cada teste, criando objetos novos para isolar os resultados."""
        self.sistema = Lanchonete()
        self.lanche = Lanche(1, "X-Búrguer", 12.00)
        self.lanche.adicionais = [Adicional("Bacon", 2.50), Adicional("Ovo", 2.00)]
        self.bebida = Bebida(2, "Suco", 5.00, "M")

    def test_adicionais(self):
        """Confere se bacon e ovo são somados ao preço base do lanche."""
        self.assertEqual(self.lanche.preco_final(), 16.50)

    def test_tamanhos(self):
        """Confere os três preços de bebida e a rejeição de um tamanho inexistente."""
        for tamanho, valor in [("P", 5.00), ("M", 6.50), ("G", 8.00)]:
            bebida = Bebida(2, "Suco", 5.00, tamanho)
            self.assertEqual(bebida.preco_final(), valor)
        with self.assertRaises(ValueError):
            Bebida(2, "Suco", 5.00, "GG")

    def test_combo(self):
        """Verifica o desconto do combo com adicionais e bebida de tamanho M."""
        combo = Combo(3, "Combo", self.lanche, self.bebida)
        self.assertEqual(combo.preco_final(), 20.70)

    def test_preco_validado(self):
        """Recusa preços inválidos e confirma que o valor anterior foi preservado."""
        for invalido in [-1, "abc", float("inf"), float("nan")]:
            with self.assertRaises(ValueError):
                self.lanche.preco_base = invalido
        self.assertEqual(self.lanche.preco_base, 12.00)

    def test_abstratas(self):
        """Confirma que as classes abstratas não podem ser criadas diretamente."""
        with self.assertRaises(TypeError):
            ItemCardapio(1, "Item", 1.00)
        with self.assertRaises(TypeError):
            Pedido(1)

    def test_taxas(self):
        """Compara os totais do balcão e do delivery e exige endereço de entrega."""
        balcao = PedidoBalcao(1)
        delivery = PedidoDelivery(2, "Rua A, 10")
        for pedido in [balcao, delivery]:
            pedido.itens = [self.lanche, self.bebida]
            self.assertEqual(pedido.calcular_subtotal(), 23.00)
            self.assertEqual(pedido.calcular_total(), 23.00 + pedido.taxa())
            self.assertFalse(pedido.fechado)
            self.sistema.cadastrar_pedido(pedido)
        self.assertEqual(balcao.total, 23.00)
        self.assertEqual(delivery.total, 28.00)
        with self.assertRaises(ValueError):
            PedidoDelivery(3, " ")

    def test_fechamento(self):
        """Verifica itens obrigatórios, registro do atendente e fechamento único."""
        pedido = PedidoBalcao(1)
        with self.assertRaises(ValueError):
            self.sistema.cadastrar_pedido(pedido)
        pedido.itens = [self.lanche]
        self.sistema.funcionarios.append(Funcionario("ana", "1234", "atendente"))
        self.assertTrue(self.sistema.login("ana", "1234"))
        self.sistema.cadastrar_pedido(pedido)
        self.sistema.funcionario_atual = None
        self.assertEqual(pedido.atendente, "ana")
        self.assertTrue(pedido.fechado)
        self.assertEqual(pedido.status, "Recebido")
        self.assertIsNotNone(pedido.data_hora)
        with self.assertRaises(ValueError):
            self.sistema.cadastrar_pedido(pedido)
        self.assertEqual(self.sistema.pedidos, [pedido])

    def test_status(self):
        """Confere a ordem de produção e recusa saltos, retrocessos e avanço após entrega."""
        pedido = PedidoBalcao(1)
        pedido.itens = [self.lanche]
        with self.assertRaises(ValueError):
            pedido.avancar_status()
        self.assertIsNone(pedido.proximo_status())
        pedido.fechar()
        self.assertEqual(pedido.proximo_status(), "Em preparo")
        with self.assertRaises(ValueError):
            pedido.status = "Pronto"
        pedido.avancar_status()
        with self.assertRaises(ValueError):
            pedido.status = "Recebido"
        self.assertEqual(pedido.status, "Em preparo")
        pedido.avancar_status()
        self.assertEqual(pedido.status, "Pronto")
        pedido.avancar_status()
        self.assertEqual(pedido.status, "Entregue")
        self.assertIsNone(pedido.proximo_status())
        with self.assertRaises(ValueError):
            pedido.avancar_status()

    def test_setter_recusa_toda_mudanca_fora_da_sequencia(self):
        """Em cada etapa, só o próximo status é aceito; os demais mantêm o valor atual."""
        status_invalidos = ["Cancelado", "", None, 1]
        for etapa in range(len(Pedido.STATUS)):
            pedido = PedidoBalcao(etapa + 1)
            pedido.itens = [self.lanche]
            pedido.fechar()
            for _ in range(etapa):
                pedido.avancar_status()

            status_atual = pedido.status
            proximo = pedido.proximo_status()
            for status in list(Pedido.STATUS) + status_invalidos:
                if proximo is not None and status == proximo:
                    continue
                with self.subTest(etapa=status_atual, tentativa=status):
                    with self.assertRaises(ValueError):
                        pedido.status = status
                    self.assertEqual(pedido.status, status_atual)

    def test_subtotal_com_tres_tipos_de_produto(self):
        """O mesmo laço soma Lanche, Bebida e Combo usando preco_final(), sem checar tipos."""
        combo = Combo(6, "Combo", self.lanche, self.bebida)
        pedido = PedidoBalcao(1)
        pedido.itens = [self.lanche, self.bebida, combo]
        self.assertEqual(pedido.calcular_subtotal(), 43.70)

    def test_login_e_bloqueio(self):
        """Confere senha, normalização do usuário, reinício de tentativas e bloqueio."""
        atendente = Funcionario("atendente", "1234", "atendente")
        cozinha = Funcionario("cozinha", "1234", "cozinha")
        self.sistema.funcionarios = [atendente, cozinha]
        self.assertFalse(self.sistema.login("atendente", "errada"))
        self.assertTrue(self.sistema.login(" ATENDENTE ", "1234"))
        self.assertEqual(atendente.tentativas, 0)
        self.assertFalse(atendente.bloqueado)
        for _ in range(2):
            self.assertFalse(self.sistema.login("atendente", "errada"))
        with self.assertRaises(ValueError):
            self.sistema.login("atendente", "errada")
        self.assertTrue(atendente.bloqueado)
        self.assertEqual(atendente.tentativas, 3)
        with self.assertRaises(ValueError):
            self.sistema.login(" ATENDENTE ", "1234")
        self.assertTrue(self.sistema.login("cozinha", "1234"))
        self.assertIs(self.sistema.funcionario_atual, cozinha)

    def test_perfis_previstos_no_diagrama(self):
        """Funcionários só podem ser criados como atendente ou cozinha."""
        for perfil in ["atendente", "cozinha"]:
            funcionario = Funcionario("usuario", "1234", perfil)
            self.assertEqual(funcionario.perfil, perfil)
        for perfil in ["gerente", "", None]:
            with self.subTest(perfil=perfil):
                with self.assertRaises(ValueError):
                    Funcionario("usuario", "1234", perfil)

    def test_herancas_previstas_no_diagrama(self):
        """Confere as três subclasses de produto e as duas subclasses de pedido."""
        for classe in [Lanche, Bebida, Combo]:
            self.assertTrue(issubclass(classe, ItemCardapio))
        for classe in [PedidoBalcao, PedidoDelivery]:
            self.assertTrue(issubclass(classe, Pedido))

    def test_relacoes_entre_objetos_do_diagrama(self):
        """As listas guardam objetos; Combo contém um lanche e uma bebida."""
        funcionario = Funcionario("ana", "1234", "atendente")
        self.sistema.funcionarios.append(funcionario)
        self.sistema.cardapio = [self.lanche, self.bebida]
        adicional = self.lanche.adicionais[0]
        combo = Combo(6, "Combo", self.lanche, self.bebida)
        pedido = PedidoBalcao(1)
        pedido.itens = [combo]
        self.sistema.cadastrar_pedido(pedido)

        # assertIs verifica se é exatamente o mesmo objeto, não apenas um igual.
        self.assertIs(self.sistema.funcionarios[0], funcionario)
        self.assertIs(self.sistema.cardapio[0], self.lanche)
        self.assertIs(combo.lanche.adicionais[0], adicional)
        self.assertIs(self.sistema.pedidos[0], pedido)
        self.assertIs(pedido.itens[0], combo)
        self.assertIs(combo.lanche, self.lanche)
        self.assertIs(combo.bebida, self.bebida)
        self.assertIsInstance(self.lanche.adicionais[0], Adicional)

    def test_pedido_fechado_tem_os_dados_do_diagrama(self):
        """Após confirmar, o pedido tem itens, status textual, total e data/hora."""
        pedido = PedidoDelivery(1, "Rua A, 10")
        pedido.itens = [self.lanche]
        pedido.fechar()
        self.assertIsInstance(pedido.numero, int)
        self.assertIsInstance(pedido.itens, list)
        self.assertGreaterEqual(len(pedido.itens), 1)
        self.assertEqual(pedido.status, "Recebido")
        self.assertIsInstance(pedido.total, float)
        self.assertIsInstance(pedido.data_hora, datetime)
        self.assertTrue(pedido.fechado)
        self.assertEqual(pedido.endereco, "Rua A, 10")

    def test_relatorio(self):
        """Confere o relatório vazio e verifica que vendas de ontem não entram no dia."""
        self.assertEqual(self.sistema.relatorio_dia(), {
            "pedidos_fechados": 0, "total_vendido": 0.0,
            "item_mais_vendido": None, "qtd_item_mais_vendido": 0,
        })
        balcao = PedidoBalcao(1)
        balcao.itens = [self.lanche, self.lanche]
        delivery = PedidoDelivery(2, "Rua A")
        delivery.itens = [self.bebida]
        ontem = PedidoBalcao(3)
        ontem.itens = [self.bebida]
        for pedido in [balcao, delivery, ontem]:
            self.sistema.cadastrar_pedido(pedido)
        # Simula um pedido antigo sem depender de esperar a data mudar.
        ontem.data_hora -= timedelta(days=1)
        self.assertEqual(self.sistema.relatorio_dia(), {
            "pedidos_fechados": 2, "total_vendido": 44.50,
            "item_mais_vendido": "X-Búrguer", "qtd_item_mais_vendido": 2,
        })


# Permite executar este arquivo diretamente, além da descoberta pelo unittest.
if __name__ == "__main__":
    unittest.main(verbosity=2)
