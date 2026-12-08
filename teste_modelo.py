from datetime import timedelta
import unittest

from modelo import Adicional, Bebida, Combo, Funcionario, ItemCardapio
from modelo import Lanche, Lanchonete, Pedido, PedidoBalcao, PedidoDelivery


class TesteModelo(unittest.TestCase):
    def setUp(self):
        self.sistema = Lanchonete()
        self.lanche = Lanche(1, "X-Búrguer", 12.00)
        self.lanche.adicionais = [Adicional("Bacon", 2.50), Adicional("Ovo", 2.00)]
        self.bebida = Bebida(2, "Suco", 5.00, "M")

    def test_adicionais(self):
        self.assertEqual(self.lanche.preco_final(), 16.50)

    def test_tamanhos(self):
        for tamanho, valor in [("P", 5.00), ("M", 6.50), ("G", 8.00)]:
            bebida = Bebida(2, "Suco", 5.00, tamanho)
            self.assertEqual(bebida.preco_final(), valor)
        with self.assertRaises(ValueError):
            Bebida(2, "Suco", 5.00, "GG")

    def test_combo(self):
        combo = Combo(3, "Combo", self.lanche, self.bebida)
        self.assertEqual(combo.preco_final(), 20.70)

    def test_preco_validado(self):
        for invalido in [-1, "abc", float("inf"), float("nan")]:
            with self.assertRaises(ValueError):
                self.lanche.preco_base = invalido
        self.assertEqual(self.lanche.preco_base, 12.00)

    def test_abstratas(self):
        with self.assertRaises(TypeError):
            ItemCardapio(1, "Item", 1.00)
        with self.assertRaises(TypeError):
            Pedido(1)

    def test_taxas(self):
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

    def test_login_e_bloqueio(self):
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

    def test_relatorio(self):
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
        ontem.data_hora -= timedelta(days=1)
        self.assertEqual(self.sistema.relatorio_dia(), {
            "pedidos_fechados": 2, "total_vendido": 44.50,
            "item_mais_vendido": "X-Búrguer", "qtd_item_mais_vendido": 2,
        })


if __name__ == "__main__":
    unittest.main(verbosity=2)
