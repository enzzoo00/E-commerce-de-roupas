"""Rotas do serviço de Pedidos (formato combinado com o frontend: frontend/src/api/pedidosApi.js)."""
from fastapi import APIRouter, Depends, HTTPException

from app import compra, repository
from app.auth import Acesso, acesso_cliente, cliente_logado
from app.schemas import NovoPedido, Pedido

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


@router.post(
    "",
    response_model=Pedido,
    status_code=201,
    summary="Finalizar a compra (cria o pedido a partir do carrinho do cliente logado)",
)
def finalizar_compra(dados: NovoPedido, acesso: Acesso = Depends(cliente_logado)):
    return compra.finalizar(acesso, dados)


@router.get("/cliente/{cliente_id}", response_model=list[Pedido], summary="Histórico de pedidos do cliente")
def historico(acesso: Acesso = Depends(acesso_cliente)):
    return repository.listar_pedidos(acesso.cliente_id)


@router.get("/{pedido_id}", response_model=Pedido, summary="Detalhe e status de um pedido")
def detalhe(pedido_id: int, acesso: Acesso = Depends(cliente_logado)):
    pedido = repository.buscar_pedido(acesso.cliente_id, pedido_id)
    if pedido is None:
        raise HTTPException(status_code=404, detail="Pedido não encontrado.")
    return pedido
