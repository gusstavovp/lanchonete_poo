from interface import App
from modelo import Bebida, Combo, Funcionario, Lanche, Lanchonete


def criar_lanchonete():
    lanchonete = Lanchonete()
    hamburguer = Lanche(1, "X-Búrguer", 12.00)
    misto = Lanche(2, "Misto quente", 8.00)
    suco = Bebida(3, "Suco", 5.00)
    refrigerante = Bebida(4, "Refrigerante", 6.00)
    combo = Combo(5, "Combo da casa", hamburguer, suco)
    lanchonete.cardapio = [hamburguer, misto, suco, refrigerante, combo]
    lanchonete.funcionarios = [
        Funcionario("atendente1", "1234", "atendente"),
        Funcionario("atendente2", "1234", "atendente"),
        Funcionario("cozinha1", "1234", "cozinha"),
        Funcionario("cozinha2", "1234", "cozinha"),
    ]
    return lanchonete


if __name__ == "__main__":
    App(criar_lanchonete()).mainloop()

