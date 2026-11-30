"""Rotas do serviço de Carrinho."""
from fastapi import APIRouter, Depends, HTTPException, Response

from app import repository
from app.auth import cliente_autorizado
from app.schemas import AlterarQuantidade, Carrinho, NovoItem

router = APIRouter(prefix="/carrinho", tags=["Carrinho"])


def _carrinho(cliente_id: int) -> dict:
    return repository.montar_carrinho(cliente_id, repository.listar_itens(cliente_id))


@router.get("/{cliente_id}", response_model=Carrinho, summary="Ver o carrinho com o total")
def ver_carrinho(cliente_id: int = Depends(cliente_autorizado)):
    # Usada pelo frontend (tela do carrinho) e pelo serviço de Pedidos (ler os itens)
    return _carrinho(cliente_id)


@router.post(
    "/{cliente_id}/itens",
    response_model=Carrinho,
    status_code=201,
    summary="Adicionar item (se já existir, soma a quantidade)",
)
def adicionar_item(item: NovoItem, cliente_id: int = Depends(cliente_autorizado)):
    repository.adicionar_item(cliente_id, item)
    return _carrinho(cliente_id)


@router.put("/{cliente_id}/itens/{item_id}", response_model=Carrinho, summary="Alterar a quantidade")
def alterar_quantidade(
    item_id: int, dados: AlterarQuantidade, cliente_id: int = Depends(cliente_autorizado)
):
    if not repository.alterar_quantidade(cliente_id, item_id, dados.quantidade):
        raise HTTPException(status_code=404, detail="Item não encontrado no carrinho.")
    return _carrinho(cliente_id)


@router.delete("/{cliente_id}/itens/{item_id}", response_model=Carrinho, summary="Remover um item")
def remover_item(item_id: int, cliente_id: int = Depends(cliente_autorizado)):
    if not repository.remover_item(cliente_id, item_id):
        raise HTTPException(status_code=404, detail="Item não encontrado no carrinho.")
    return _carrinho(cliente_id)


@router.delete("/{cliente_id}", status_code=204, summary="Esvaziar o carrinho")
def esvaziar(cliente_id: int = Depends(cliente_autorizado)):
    # Chamada pelo serviço de Pedidos depois que a compra é finalizada
    repository.esvaziar(cliente_id)
    return Response(status_code=204)
