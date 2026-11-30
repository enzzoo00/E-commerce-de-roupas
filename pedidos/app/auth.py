"""Confere o token JWT gerado pelo serviço de Clientes no login (HS256, id do cliente no campo "sub").

Além do id do cliente, guarda o header Authorization original para repassá-lo
ao Carrinho e ao Clientes: assim eles também sabem quem está comprando.
"""
from dataclasses import dataclass
from typing import Optional

import jwt
from fastapi import HTTPException, Request

from app import config


@dataclass
class Acesso:
    cliente_id: int
    authorization: Optional[str]


def cliente_logado(request: Request) -> Acesso:
    """Descobre o cliente pelo token. Sem token ou token inválido -> 401."""
    authorization = request.headers.get("authorization")

    if not config.AUTH_ATIVA:
        # Plano B (sem token): o id do cliente vem no header X-Cliente-Id
        try:
            return Acesso(int(request.headers.get("x-cliente-id", "")), authorization)
        except ValueError:
            raise HTTPException(status_code=401, detail="Informe o header X-Cliente-Id.")

    tipo, _, token = (authorization or "").partition(" ")
    if tipo != "Bearer" or not token:
        raise HTTPException(status_code=401, detail="Token não informado.")

    try:
        payload = jwt.decode(token, config.JWT_SECRET, algorithms=["HS256"])
        return Acesso(int(payload["sub"]), authorization)
    except (jwt.PyJWTError, KeyError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Token inválido ou expirado.")


def acesso_cliente(cliente_id: int, request: Request) -> Acesso:
    """Para rotas com :cliente_id na URL: o cliente só acessa os próprios dados (outro id -> 403)."""
    if not config.AUTH_ATIVA:
        return Acesso(cliente_id, request.headers.get("authorization"))

    acesso = cliente_logado(request)
    if acesso.cliente_id != cliente_id:
        raise HTTPException(status_code=403, detail="Acesso negado.")
    return acesso
