"""Ponto de entrada: prepara os dados iniciais e abre a janela do programa.

Ordem para estudar: modelo.py (regras), main.py (início) e interface.py (telas).
"""

# Importar permite usar classes definidas em outros arquivos deste projeto.
from interface import App
from modelo import Bebida, Funcionario, Lanche, Lanchonete


def criar_lanchonete():
    """Cria e devolve um sistema com os produtos e funcionários de demonstração."""
    # Lanchonete() cria um objeto; a variável guarda uma referência a ele.
    lanchonete = Lanchonete()
    # Cada produto recebe código, nome e preço base, nessa ordem.
    lanchonete.cardapio = [
        Lanche(1, "X-Búrguer", 12.00),
        Lanche(2, "Misto quente", 8.00),
        Bebida(3, "Suco", 5.00),
        Bebida(4, "Refrigerante", 6.00),
        Bebida(5, "Água mineral", 3.00),
    ]
    # Cada conta recebe usuário, senha e perfil. O perfil determina suas telas.
    lanchonete.funcionarios = [
        Funcionario("atendente1", "1234", "atendente"),
        Funcionario("atendente2", "1234", "atendente"),
        Funcionario("cozinha1", "1234", "cozinha"),
        Funcionario("cozinha2", "1234", "cozinha"),
    ]
    # Devolve o objeto preparado para que ele seja utilizado pela interface.
    return lanchonete


# Este bloco só roda ao executar main.py diretamente, não ao importá-lo nos testes.
if __name__ == "__main__":
    lanchonete = criar_lanchonete()
    # A janela recebe o mesmo objeto que contém os produtos, contas e pedidos.
    aplicativo = App(lanchonete)
    # Mantém a janela aberta, aguardando cliques, teclas e outros eventos.
    aplicativo.mainloop()
