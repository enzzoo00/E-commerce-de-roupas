"""Configurações lidas das variáveis de ambiente (arquivo .env no computador, Variables no Railway)."""
import os

from dotenv import load_dotenv

load_dotenv()


def _bool(nome: str, padrao: bool) -> bool:
    valor = os.getenv(nome)
    if valor is None or valor.strip() == "":
        return padrao
    return valor.strip().lower() == "true"


DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3307"))
DB_USER = os.getenv("DB_USER", "carrinho_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "carrinho_pass")
DB_NAME = os.getenv("DB_NAME", "carrinho_db")
DB_SSL = _bool("DB_SSL", False)

# Mesmo segredo do serviço de Clientes: é com ele que conferimos o token do login
JWT_SECRET = os.getenv("JWT_SECRET", "")

# true: exige "Authorization: Bearer <token>" e só deixa o cliente mexer no próprio carrinho
# false: plano B, sem token (qualquer um acessa qualquer carrinho pelo id)
AUTH_ATIVA = _bool("AUTH_ATIVA", True)

# Origens permitidas no CORS, separadas por vírgula
FRONTEND_URLS = [
    origem.strip()
    for origem in os.getenv("FRONTEND_URL", "http://localhost:5173").split(",")
    if origem.strip()
]

# true cria as tabelas ao iniciar (use no Railway)
AUTO_MIGRATE = _bool("AUTO_MIGRATE", False)
