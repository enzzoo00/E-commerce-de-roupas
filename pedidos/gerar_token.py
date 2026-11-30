"""Gera um token de teste igual ao que o serviço de Clientes gera no login.

Uso (com o .venv ativo, dentro da pasta pedidos):
    python gerar_token.py 1

O número é o id do cliente. Usa o JWT_SECRET do seu .env.
O mesmo token funciona no Carrinho, desde que o JWT_SECRET seja igual nos dois .env.
"""
import sys
from datetime import datetime, timedelta, timezone

import jwt

from app import config

if not config.JWT_SECRET:
    sys.exit("Defina JWT_SECRET no .env primeiro.")

cliente_id = sys.argv[1] if len(sys.argv) > 1 else "1"
agora = datetime.now(timezone.utc)
payload = {"sub": str(cliente_id), "email": "teste@teste.com", "iat": agora, "exp": agora + timedelta(hours=2)}
print(jwt.encode(payload, config.JWT_SECRET, algorithm="HS256"))
