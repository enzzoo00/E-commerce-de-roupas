"""Chamadas HTTP para os outros microsserviços.

Todas as chamadas externas ficam neste arquivo. Se um colega mudar o nome de uma rota
ou o formato do JSON, só este arquivo precisa ser ajustado.

Contrato combinado com o serviço de Catálogo/Estoque (Java):
    GET  /produtos/{id}         -> { "id": 10, "nome": "...", "preco": 59.90 }
    POST /estoque/abater        <- { "itens": [{ "produtoId", "tamanho", "cor", "quantidade" }] }
                                -> 200 abateu | 409 estoque insuficiente
    POST /estoque/devolver      <- mesmo corpo do abater

Contrato combinado com o serviço de Pagamento (Java):
    POST /pagamentos            <- { "pedidoId": 1, "valor": 329.60, "metodo": "PIX" | "CARTAO",
                                     "cartao": { "nomeTitular", "numeroCartao", "validade", "cvv" } (só se CARTAO) }
                                -> { "id": 5, "status": "APROVADO" | "RECUSADO" }
"""
import logging
from decimal import Decimal
from typing import Optional

import httpx

from app import config

log = logging.getLogger("uvicorn.error")


class ErroServico(Exception):
    """Erro que vira uma resposta HTTP com { "mensagem": ... }."""

    def __init__(self, status: int, mensagem: str):
        super().__init__(mensagem)
        self.status = status
        self.mensagem = mensagem


def _chamar(servico: str, metodo: str, url: str, **kwargs) -> httpx.Response:
    try:
        return httpx.request(metodo, url, timeout=config.TIMEOUT_SEGUNDOS, **kwargs)
    except httpx.HTTPError as erro:
        log.error("Falha ao chamar %s (%s %s): %s", servico, metodo, url, erro)
        raise ErroServico(503, f"Serviço de {servico} indisponível. Tente novamente.")


def _mensagem(resposta: httpx.Response, padrao: str) -> str:
    try:
        return resposta.json().get("mensagem") or padrao
    except Exception:
        return padrao


def _auth(authorization: Optional[str]) -> dict:
    return {"Authorization": authorization} if authorization else {}


# ---------------------------------------------------------------- Clientes (Node.js)

def validar_cliente(cliente_id: int) -> None:
    if config.USAR_MOCK_CLIENTES:
        return

    headers = {"X-Service-Key": config.SERVICE_KEY_CLIENTES} if config.SERVICE_KEY_CLIENTES else {}
    resposta = _chamar("Clientes", "GET", f"{config.CLIENTES_URL}/clientes/{cliente_id}/validar", headers=headers)

    if resposta.status_code == 404:
        raise ErroServico(404, "Cliente não encontrado.")
    if resposta.status_code != 200 or not resposta.json().get("valido"):
        log.error("Clientes respondeu %s ao validar: %s", resposta.status_code, resposta.text)
        raise ErroServico(502, "Não foi possível validar o cliente.")


def buscar_endereco(
    cliente_id: int, authorization: Optional[str], endereco_id: Optional[int] = None
) -> Optional[str]:
    """Usa o endereço escolhido (endereco_id) ou, se não vier, o principal (o Clientes o devolve primeiro)."""
    if config.USAR_MOCK_CLIENTES:
        return "Endereço de teste (modo simulado)"
    if not authorization:
        return None

    resposta = _chamar(
        "Clientes", "GET", f"{config.CLIENTES_URL}/clientes/{cliente_id}/enderecos", headers=_auth(authorization)
    )
    if resposta.status_code != 200:
        log.error("Clientes respondeu %s ao buscar endereços: %s", resposta.status_code, resposta.text)
        raise ErroServico(502, "Não foi possível buscar o endereço de entrega.")

    enderecos = resposta.json()
    if not enderecos:
        raise ErroServico(400, "Cadastre um endereço de entrega antes de finalizar a compra.")

    if endereco_id is None:
        e = enderecos[0]
    else:
        e = next((end for end in enderecos if end.get("id") == endereco_id), None)
        if e is None:
            raise ErroServico(400, "Endereço de entrega não encontrado.")
    complemento = f" - {e['complemento']}" if e.get("complemento") else ""
    return (
        f"{e['rua']}, {e['numero']}{complemento}, {e['bairro']}, "
        f"{e['cidade']}/{e['uf']}, CEP {e['cep']}"
    )[:300]


# ---------------------------------------------------------------- Carrinho (Python)

def ler_carrinho(cliente_id: int, authorization: Optional[str]) -> list[dict]:
    resposta = _chamar(
        "Carrinho", "GET", f"{config.CARRINHO_URL}/carrinho/{cliente_id}", headers=_auth(authorization)
    )
    if resposta.status_code != 200:
        log.error("Carrinho respondeu %s: %s", resposta.status_code, resposta.text)
        raise ErroServico(502, _mensagem(resposta, "Não foi possível ler o carrinho."))
    return resposta.json()["itens"]


def esvaziar_carrinho(cliente_id: int, authorization: Optional[str]) -> None:
    resposta = _chamar(
        "Carrinho", "DELETE", f"{config.CARRINHO_URL}/carrinho/{cliente_id}", headers=_auth(authorization)
    )
    if resposta.status_code not in (200, 204):
        raise ErroServico(502, "Não foi possível esvaziar o carrinho.")


# ---------------------------------------------------------------- Catálogo e Estoque (Java)

def preco_atual(item_carrinho: dict) -> Decimal:
    """Confere o preço real no Catálogo (o preço guardado no carrinho pode estar desatualizado)."""
    if config.USAR_MOCK_CATALOGO:
        return Decimal(str(item_carrinho["preco"]))

    produto_id = item_carrinho["produtoId"]
    resposta = _chamar("Catálogo", "GET", f"{config.CATALOGO_URL}/produtos/{produto_id}")
    if resposta.status_code == 404:
        raise ErroServico(409, f"O produto \"{item_carrinho['nome']}\" não está mais disponível.")
    if resposta.status_code != 200:
        log.error("Catálogo respondeu %s: %s", resposta.status_code, resposta.text)
        raise ErroServico(502, "Não foi possível consultar o catálogo.")
    return Decimal(str(resposta.json()["preco"]))


def _corpo_estoque(itens: list[dict]) -> dict:
    return {
        "itens": [
            {
                "produtoId": i["produto_id"],
                "tamanho": i["tamanho"],
                "cor": i["cor"],
                "quantidade": i["quantidade"],
            }
            for i in itens
        ]
    }


def abater_estoque(itens: list[dict]) -> None:
    if config.USAR_MOCK_CATALOGO:
        return

    resposta = _chamar("Estoque", "POST", f"{config.CATALOGO_URL}/estoque/abater", json=_corpo_estoque(itens))
    if resposta.status_code == 409:
        raise ErroServico(409, _mensagem(resposta, "Estoque insuficiente para um ou mais itens."))
    if resposta.status_code not in (200, 204):
        log.error("Estoque respondeu %s: %s", resposta.status_code, resposta.text)
        raise ErroServico(502, "Não foi possível reservar o estoque.")


def devolver_estoque(itens: list[dict]) -> None:
    if config.USAR_MOCK_CATALOGO:
        return

    resposta = _chamar("Estoque", "POST", f"{config.CATALOGO_URL}/estoque/devolver", json=_corpo_estoque(itens))
    if resposta.status_code not in (200, 204):
        raise ErroServico(502, "Não foi possível devolver o estoque.")


# ---------------------------------------------------------------- Pagamento (Java)

def cobrar(pedido_id: int, valor: Decimal, metodo: str, cartao: Optional[dict] = None) -> dict:
    """Retorna { "id": ..., "status": "APROVADO" | "RECUSADO" }."""
    if config.USAR_MOCK_PAGAMENTO:
        status = "APROVADO" if config.MOCK_PAGAMENTO_APROVAR else "RECUSADO"
        return {"id": f"MOCK-{pedido_id}", "status": status}

    resposta = _chamar(
        "Pagamento",
        "POST",
        f"{config.PAGAMENTO_URL}/pagamentos",
        json={
            "pedidoId": pedido_id,
            "valor": float(valor),
            "metodo": metodo,
            **({"cartao": cartao} if cartao else {}),
        },
    )
    if resposta.status_code not in (200, 201):
        log.error("Pagamento respondeu %s: %s", resposta.status_code, resposta.text)
        raise ErroServico(502, "Não foi possível processar o pagamento.")
    dados = resposta.json()
    return {"id": str(dados.get("id")), "status": str(dados.get("status", "")).upper()}
