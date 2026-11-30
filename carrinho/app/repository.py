"""Acesso ao banco carrinho_db (todas as consultas SQL ficam aqui)."""
from decimal import Decimal

from app.db import conexao
from app.schemas import NovoItem

LIMITE_QUANTIDADE = 99


def listar_itens(cliente_id: int) -> list[dict]:
    with conexao() as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT id, produto_id, nome, preco, tamanho, cor, quantidade, imagem_url
                 FROM itens_carrinho
                WHERE cliente_id = %s
                ORDER BY criado_em, id""",
            (cliente_id,),
        )
        return cur.fetchall()


def adicionar_item(cliente_id: int, item: NovoItem) -> None:
    """Se o mesmo produto (mesmo tamanho e cor) já estiver no carrinho, soma a quantidade
    (até o limite de 99) e atualiza nome, preço e imagem."""
    with conexao() as conn, conn.cursor() as cur:
        cur.execute(
            """INSERT INTO itens_carrinho
                   (cliente_id, produto_id, nome, preco, tamanho, cor, quantidade, imagem_url)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s) AS novo
               ON DUPLICATE KEY UPDATE
                   quantidade = LEAST(itens_carrinho.quantidade + novo.quantidade, %s),
                   nome       = novo.nome,
                   preco      = novo.preco,
                   imagem_url = novo.imagem_url""",
            (
                cliente_id,
                item.produto_id,
                item.nome,
                item.preco,
                item.tamanho,
                item.cor,
                item.quantidade,
                item.imagem_url,
                LIMITE_QUANTIDADE,
            ),
        )


def alterar_quantidade(cliente_id: int, item_id: int, quantidade: int) -> bool:
    """Retorna False se o item não existe no carrinho desse cliente."""
    with conexao() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id FROM itens_carrinho WHERE id = %s AND cliente_id = %s",
            (item_id, cliente_id),
        )
        if cur.fetchone() is None:
            return False
        cur.execute(
            "UPDATE itens_carrinho SET quantidade = %s WHERE id = %s AND cliente_id = %s",
            (quantidade, item_id, cliente_id),
        )
        return True


def remover_item(cliente_id: int, item_id: int) -> bool:
    """Retorna False se o item não existe no carrinho desse cliente."""
    with conexao() as conn, conn.cursor() as cur:
        apagados = cur.execute(
            "DELETE FROM itens_carrinho WHERE id = %s AND cliente_id = %s",
            (item_id, cliente_id),
        )
        return apagados > 0


def esvaziar(cliente_id: int) -> None:
    with conexao() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM itens_carrinho WHERE cliente_id = %s", (cliente_id,))


def montar_carrinho(cliente_id: int, linhas: list[dict]) -> dict:
    """Calcula subtotal de cada item e o total do carrinho (em Decimal, para não errar centavos)."""
    itens = []
    total = Decimal("0")
    quantidade_itens = 0

    for linha in linhas:
        preco = Decimal(linha["preco"])
        subtotal = preco * linha["quantidade"]
        total += subtotal
        quantidade_itens += linha["quantidade"]
        itens.append({**linha, "preco": float(preco), "subtotal": float(subtotal)})

    return {
        "cliente_id": cliente_id,
        "itens": itens,
        "quantidade_itens": quantidade_itens,
        "total": float(total),
    }
