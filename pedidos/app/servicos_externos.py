"""Chamadas HTTP para os outros microsserviços.

Todas as chamadas externas ficam neste arquivo. Se um colega mudar o nome de uma rota
ou o formato do JSON, só este arquivo precisa ser ajustado.

Serviço de Catálogo/Estoque (Java, Enzo) — rotas como foram implementadas por ele:
    GET   /produtos/{id}                  -> { "id": 1, "nome": "...", "preco": 49.90, ... } | 404
    PATCH /produtos/{id}/estoque/abater   <- { "tamanho": "M", "cor": "preto", "quantidade": 2 }
                                          -> 200 abateu | 404 sem estoque nesse tamanho/cor | 409 insuficiente
    POST  /produtos/{id}/estoque          <- mesmo corpo: soma ao estoque (usado para devolver)
    O estoque é abatido UM item por vez; se um item falhar, os já abatidos são devolvidos.

Contrato proposto ao serviço de Pagamento (Java, ainda não implementado):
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


def _corpo_estoque(item: dict) -> dict:
    return {"tamanho": item["tamanho"], "cor": item["cor"], "quantidade": item["quantidade"]}


def _url_estoque(item: dict) -> str:
    return f"{config.CATALOGO_URL}/produtos/{item['produto_id']}/estoque"


def abater_estoque(itens: list[dict]) -> None:
    """Abate item por item. Se algum falhar, devolve os que já tinham sido abatidos."""
    if config.USAR_MOCK_CATALOGO:
        return

    abatidos = []
    for item in itens:
        try:
            resposta = _chamar("Estoque", "PATCH", f"{_url_estoque(item)}/abater", json=_corpo_estoque(item))
        except ErroServico:
            _devolver_sem_erro(abatidos)
            raise

        if resposta.status_code in (200, 204):
            abatidos.append(item)
            continue

        _devolver_sem_erro(abatidos)
        descricao = f"\"{item['nome']}\" ({item['tamanho']}, {item['cor']})"
        if resposta.status_code == 409:
            raise ErroServico(409, f"Estoque insuficiente para {descricao}.")
        if resposta.status_code == 404:
            raise ErroServico(409, f"O produto {descricao} não está disponível nesse tamanho e cor.")
        log.error("Estoque respondeu %s: %s", resposta.status_code, resposta.text)
        raise ErroServico(502, "Não foi possível reservar o estoque.")


def devolver_estoque(itens: list[dict]) -> None:
    """Devolve ao estoque (usado quando o pagamento é recusado)."""
    if config.USAR_MOCK_CATALOGO:
        return

    falhas = 0
    for item in itens:
        try:
            resposta = _chamar("Estoque", "POST", _url_estoque(item), json=_corpo_estoque(item))
            if resposta.status_code not in (200, 201, 204):
                falhas += 1
                log.error("Estoque respondeu %s ao devolver: %s", resposta.status_code, resposta.text)
        except ErroServico:
            falhas += 1
    if falhas:
        raise ErroServico(502, "Não foi possível devolver todo o estoque.")


def _devolver_sem_erro(itens: list[dict]) -> None:
    try:
        devolver_estoque(itens)
    except ErroServico as erro:
        log.error("Falha ao desfazer a reserva de estoque: %s", erro.mensagem)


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
