"""Orquestração da compra: o Pedidos coordena todos os outros serviços.

Ordem:
  1. Clientes  -> o cliente existe? o endereço escolhido é dele?
  2. Carrinho  -> quais itens ele quer comprar?
  3. Catálogo  -> qual o preço real de cada produto?
  4. Estoque   -> reserva (abate) as quantidades
  5. Banco     -> salva o pedido como AGUARDANDO_PAGAMENTO
  6. Pagamento -> cobra o valor total
  7a. Aprovado -> pedido PAGO e carrinho esvaziado
  7b. Recusado -> pedido PAGAMENTO_RECUSADO e estoque devolvido (o carrinho continua cheio)
"""
import logging
from decimal import Decimal

from app import repository
from app import servicos_externos as externos
from app.auth import Acesso
from app.schemas import NovoPedido
from app.servicos_externos import ErroServico

log = logging.getLogger("uvicorn.error")


def finalizar(acesso: Acesso, dados: NovoPedido) -> dict:
    cliente_id, authorization = acesso.cliente_id, acesso.authorization
    metodo_pagamento = dados.metodo_pagamento
    # Dados do cartão: só repassados ao Pagamento, nunca gravados
    cartao = dados.cartao.model_dump(by_alias=True) if dados.cartao else None

    # 1. Cliente e endereço
    externos.validar_cliente(cliente_id)
    endereco = externos.buscar_endereco(cliente_id, authorization, dados.endereco_id)

    # 2. Itens do carrinho
    itens_carrinho = externos.ler_carrinho(cliente_id, authorization)
    if not itens_carrinho:
        raise ErroServico(400, "O carrinho está vazio.")

    # 3. Preço real de cada item
    itens = []
    for item in itens_carrinho:
        preco = externos.preco_atual(item)
        itens.append(
            {
                "produto_id": item["produtoId"],
                "nome": item["nome"],
                "tamanho": item["tamanho"],
                "cor": item["cor"],
                "quantidade": item["quantidade"],
                "preco_unitario": preco,
                "subtotal": preco * item["quantidade"],
            }
        )
    total = sum((i["subtotal"] for i in itens), Decimal("0"))

    # 4. Reserva o estoque
    externos.abater_estoque(itens)

    # 5. Salva o pedido (se falhar, devolve o estoque reservado)
    try:
        pedido_id = repository.criar_pedido(cliente_id, metodo_pagamento, total, endereco, itens)
    except Exception:
        _tentar(externos.devolver_estoque, itens)
        raise

    # 6. Cobra
    try:
        pagamento = externos.cobrar(pedido_id, total, metodo_pagamento, cartao)
    except ErroServico as erro:
        log.error("Pagamento do pedido %s falhou: %s", pedido_id, erro.mensagem)
        pagamento = {"id": None, "status": "RECUSADO"}

    # 7. Resultado
    if pagamento["status"] == "APROVADO":
        repository.atualizar_status(pedido_id, "PAGO", pagamento["id"])
        _tentar(externos.esvaziar_carrinho, cliente_id, authorization)
    else:
        repository.atualizar_status(pedido_id, "PAGAMENTO_RECUSADO", pagamento["id"])
        _tentar(externos.devolver_estoque, itens)

    return repository.buscar_pedido(cliente_id, pedido_id)


def _tentar(funcao, *args) -> None:
    """Passos de "limpeza": se falharem, registram no log mas não desfazem a compra."""
    try:
        funcao(*args)
    except Exception as erro:
        log.error("Falha em %s: %s", funcao.__name__, erro)
