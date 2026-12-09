# Produtos e contas usados para iniciar o sistema.

from interface import App
from modelo import Bebida, Funcionario, Lanche, Lanchonete


def criar_lanchonete():
    # Prepara os produtos e as contas iniciais.
    lanchonete = Lanchonete()
    lanchonete.cardapio = [
        Lanche(1, "X-Búrguer", 12.00),
        Lanche(2, "Misto quente", 8.00),
        Bebida(3, "Suco", 5.00),
        Bebida(4, "Refrigerante", 6.00),
        Bebida(5, "Água mineral", 3.00),
    ]
    lanchonete.funcionarios = [
        Funcionario("atendente1", "1234", "atendente"),
        Funcionario("atendente2", "1234", "atendente"),
        Funcionario("cozinha1", "1234", "cozinha"),
        Funcionario("cozinha2", "1234", "cozinha"),
    ]
    return lanchonete


if __name__ == "__main__":
    lanchonete = criar_lanchonete()
    aplicativo = App(lanchonete)
    aplicativo.mainloop()
