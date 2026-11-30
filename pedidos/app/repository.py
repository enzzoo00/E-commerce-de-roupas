"""Acesso ao banco pedidos_db (todas as consultas SQL ficam aqui)."""
from decimal import Decimal
from typing import Optional

from app.db import conexao


def criar_pedido(
    cliente_id: int, metodo: str, total: Decimal, endereco: Optional[str], itens: list[dict]
) -> int:
    """Salva o pedido e seus itens numa única transação. Retorna o id do pedido."""
    with conexao() as conn, conn.cursor() as cur:
        cur.execute(
            """INSERT INTO pedidos (cliente_id, status, metodo_pagamento, valor_total, endereco_entrega)
               VALUES (%s, 'AGUARDANDO_PAGAMENTO', %s, %s, %s)""",
            (cliente_id, metodo, total, endereco),
        )
        pedido_id = cur.lastrowid
        cur.executemany(
            """INSERT INTO itens_pedido
                   (pedido_id, produto_id, nome, tamanho, cor, quantidade, preco_unitario, subtotal)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            [
                (
                    pedido_id,
                    i["produto_id"],
                    i["nome"],
                    i["tamanho"],
                    i["cor"],
                    i["quantidade"],
                    i["preco_unitario"],
                    i["subtotal"],
                )
                for i in itens
            ],
        )
        return pedido_id


def atualizar_status(pedido_id: int, status: str, pagamento_id: Optional[str]) -> None:
    with conexao() as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE pedidos SET status = %s, pagamento_id = %s WHERE id = %s",
            (status, pagamento_id, pedido_id),
        )


def _anexar_itens(cur, pedidos: list[dict]) -> list[dict]:
    if not pedidos:
        return pedidos
    ids = [p["id"] for p in pedidos]
    marcadores = ", ".join(["%s"] * len(ids))
    cur.execute(
        f"""SELECT id, pedido_id, produto_id, nome, tamanho, cor, quantidade, preco_unitario, subtotal
              FROM itens_pedido
             WHERE pedido_id IN ({marcadores})
             ORDER BY id""",
        ids,
    )
    por_pedido: dict[int, list] = {i: [] for i in ids}
    for item in cur.fetchall():
        por_pedido[item.pop("pedido_id")].append(item)
    for p in pedidos:
        p["itens"] = por_pedido[p["id"]]
    return pedidos


_COLUNAS = """id, cliente_id, status, metodo_pagamento, valor_total AS total,
              pagamento_id, endereco_entrega, criado_em"""


def listar_pedidos(cliente_id: int) -> list[dict]:
    with conexao() as conn, conn.cursor() as cur:
        cur.execute(
            f"SELECT {_COLUNAS} FROM pedidos WHERE cliente_id = %s ORDER BY criado_em DESC, id DESC",
            (cliente_id,),
        )
        return _anexar_itens(cur, cur.fetchall())


def buscar_pedido(cliente_id: int, pedido_id: int) -> Optional[dict]:
    with conexao() as conn, conn.cursor() as cur:
        cur.execute(
            f"SELECT {_COLUNAS} FROM pedidos WHERE id = %s AND cliente_id = %s",
            (pedido_id, cliente_id),
        )
        pedido = cur.fetchone()
        if pedido is None:
            return None
        return _anexar_itens(cur, [pedido])[0]
