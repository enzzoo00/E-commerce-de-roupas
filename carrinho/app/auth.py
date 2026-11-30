"""Confere o token JWT gerado pelo serviço de Clientes no login.

O token é assinado com HS256 e o id do cliente vai no campo "sub"
(mesmo padrão do clientes/src/middlewares/auth.js).
"""
import jwt
from fastapi import HTTPException, Request

from app import config


def cliente_autorizado(cliente_id: int, request: Request) -> int:
    """Dependência usada nas rotas: garante que o cliente só acessa o próprio carrinho.

    - Sem token ou token inválido -> 401
    - Token de outro cliente      -> 403
    """
    if not config.AUTH_ATIVA:
        return cliente_id

    tipo, _, token = request.headers.get("authorization", "").partition(" ")
    if tipo != "Bearer" or not token:
        raise HTTPException(status_code=401, detail="Token não informado.")

    try:
        payload = jwt.decode(token, config.JWT_SECRET, algorithms=["HS256"])
        id_do_token = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Token inválido ou expirado.")

    if id_do_token != cliente_id:
        raise HTTPException(status_code=403, detail="Acesso negado.")

    return cliente_id
