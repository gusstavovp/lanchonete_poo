"""Execute com python -m unittest -v teste_modelo."""

import unittest

from modelo import Bebida, Combo, Funcionario, Lanche, Lanchonete
from modelo import Pedido, PedidoBalcao, PedidoDelivery


class TesteModelo(unittest.TestCase):
    def setUp(self):
        self.sistema = Lanchonete()
        self.lanche = Lanche("L1", "X-Búrguer", "12.00", [("Bacon", "2.50")])
        self.bebida = Bebida("B1", "Suco", "5.00", "M")
        self.combo = Combo("C1", "Combo da casa", self.lanche, self.bebida)
        for item in (self.lanche, self.bebida, self.combo):
            self.sistema.cardapio.append(item)

    def test_precos_cardapio(self):
        precos = [preco for _, _, preco in self.sistema.precos_cardapio()]
        self.assertEqual(precos, [14.50, 6.50, 18.90])

    def test_tamanhos_bebida(self):
        for tamanho, esperado in (("P", 5.0), ("M", 6.5), ("G", 8.0)):
            with self.subTest(tamanho=tamanho):
                self.bebida.tamanho = tamanho
                self.assertEqual(self.bebida.preco_final(), esperado)
        with self.assertRaises(ValueError):
            self.bebida.tamanho = "GG"

    def test_validacao_preco(self):
        for preco in (-1, "NaN", "Infinity", "abc"):
            with self.subTest(preco=preco):
                with self.assertRaises(ValueError):
                    self.lanche.preco_base = preco
        with self.assertRaises(ValueError):
            self.lanche.adicionar_adicional("Ovo", -1)
        self.assertEqual(self.lanche.preco_final(), 14.50)

    def test_taxas_e_totais(self):
        balcao = self.sistema.novo_pedido("balcao")
        delivery = self.sistema.novo_pedido("delivery", "Rua A, 12")
        self.assertIsInstance(balcao, PedidoBalcao)
        self.assertIsInstance(delivery, PedidoDelivery)
        self.assertNotEqual(balcao.numero, delivery.numero)
        for pedido in (balcao, delivery):
            for item in (self.lanche, self.bebida, self.combo):
                pedido.adicionar_item(item)
            self.assertEqual(pedido.subtotal, 39.90)
        self.assertEqual(balcao.total, 39.90)
        self.assertEqual(delivery.total, 44.90)
        with self.assertRaises(ValueError):
            self.sistema.novo_pedido("delivery", " ")

    def test_status_sequencial(self):
        pedido = PedidoBalcao(1)
        self.assertEqual(pedido.status, "Recebido")
        for proximo in ("Em preparo", "Pronto", "Entregue"):
            for invalido in (*Pedido.STATUS, "Cancelado"):
                if invalido != proximo:
                    with self.assertRaises(ValueError):
                        pedido.status = invalido
            pedido.avancar_status()
            self.assertEqual(pedido.status, proximo)
        with self.assertRaises(ValueError):
            pedido.avancar_status()
        with self.assertRaises(ValueError):
            pedido.status = "Pronto"

    def test_fechamento(self):
        pedido = self.sistema.novo_pedido("balcao")
        with self.assertRaises(ValueError):
            self.sistema.fechar_pedido(pedido, "23/11/2026")
        pedido.adicionar_item(self.combo)
        self.sistema.fechar_pedido(pedido, "23/11/2026")
        with self.assertRaises(ValueError):
            self.sistema.fechar_pedido(pedido, "23/11/2026")
        with self.assertRaises(ValueError):
            pedido.adicionar_item(self.lanche)
        self.assertEqual(self.sistema.pedidos, [pedido])
        self.bebida.tamanho = "G"
        self.assertEqual(pedido.total, 18.90)

    def test_login_e_bloqueio_por_usuario(self):
        atendente = Funcionario("Ana", "ana", "1234", "atendente")
        cozinha = Funcionario("Leo", "leo", "5678", "cozinha")
        for funcionario in (atendente, cozinha):
            self.sistema.funcionarios.append(funcionario)
        with self.assertRaises(ValueError):
            self.sistema.login("ana", "errada")
        self.assertIs(self.sistema.login("ana", "1234"), atendente)
        for _ in range(2):
            with self.assertRaises(ValueError):
                self.sistema.login("ana", "errada")
        with self.assertRaises(PermissionError):
            self.sistema.login("ana", "errada")
        with self.assertRaises(PermissionError):
            self.sistema.login("ana", "1234")
        self.assertIs(self.sistema.login("leo", "5678"), cozinha)

    def test_relatorio_do_dia(self):
        dia = "23/11/2026"
        balcao = self.sistema.novo_pedido("balcao")
        balcao.adicionar_item(self.lanche)
        balcao.adicionar_item(self.lanche)
        self.sistema.fechar_pedido(balcao, dia)

        delivery = self.sistema.novo_pedido("delivery", "Rua A, 12")
        delivery.adicionar_item(self.combo)
        self.sistema.fechar_pedido(delivery, dia)

        outro_dia = self.sistema.novo_pedido("balcao")
        outro_dia.adicionar_item(self.bebida)
        self.sistema.fechar_pedido(outro_dia, "22/11/2026")

        self.assertEqual(self.sistema.relatorio_do_dia(dia), {
            "quantidade_pedidos": 2,
            "total_vendido": 52.90,
            "item_mais_vendido": {"codigo": "L1", "nome": "X-Búrguer", "unidades": 2},
        })
        self.assertEqual(self.sistema.relatorio_do_dia("24/11/2026"), {
            "quantidade_pedidos": 0,
            "total_vendido": 0.00,
            "item_mais_vendido": None,
        })


if __name__ == "__main__":
    unittest.main()
