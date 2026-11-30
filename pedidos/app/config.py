"""Configurações lidas das variáveis de ambiente (arquivo .env no computador, Variables no Railway)."""
import os

from dotenv import load_dotenv

load_dotenv()


def _bool(nome: str, padrao: bool) -> bool:
    valor = os.getenv(nome)
    if valor is None or valor.strip() == "":
        return padrao
    return valor.strip().lower() == "true"


def _url(nome: str, padrao: str) -> str:
    return os.getenv(nome, padrao).strip().rstrip("/")


# Banco próprio (pedidos_db)
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3308"))
DB_USER = os.getenv("DB_USER", "pedidos_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "pedidos_pass")
DB_NAME = os.getenv("DB_NAME", "pedidos_db")
DB_SSL = _bool("DB_SSL", False)

# Mesmo segredo do serviço de Clientes (e do Carrinho)
JWT_SECRET = os.getenv("JWT_SECRET", "")
AUTH_ATIVA = _bool("AUTH_ATIVA", True)

FRONTEND_URLS = [
    origem.strip()
    for origem in os.getenv("FRONTEND_URL", "http://localhost:5173").split(",")
    if origem.strip()
]
AUTO_MIGRATE = _bool("AUTO_MIGRATE", False)

# Endereços dos outros microsserviços
CLIENTES_URL = _url("CLIENTES_URL", "http://localhost:3001")
CARRINHO_URL = _url("CARRINHO_URL", "http://localhost:8001")
CATALOGO_URL = _url("CATALOGO_URL", "http://localhost:8080")
PAGAMENTO_URL = _url("PAGAMENTO_URL", "http://localhost:8081")

# Chave opcional exigida pelo Clientes na rota /validar (header X-Service-Key)
SERVICE_KEY_CLIENTES = os.getenv("SERVICE_KEY_CLIENTES", "")

# Modo simulado: enquanto um serviço não estiver pronto, o Pedidos finge a resposta dele.
# O Carrinho não tem modo simulado: é chamado sempre de verdade.
USAR_MOCK_CLIENTES = _bool("USAR_MOCK_CLIENTES", False)
USAR_MOCK_CATALOGO = _bool("USAR_MOCK_CATALOGO", True)
USAR_MOCK_PAGAMENTO = _bool("USAR_MOCK_PAGAMENTO", True)
# No modo simulado, true aprova e false recusa todos os pagamentos
MOCK_PAGAMENTO_APROVAR = _bool("MOCK_PAGAMENTO_APROVAR", True)

TIMEOUT_SEGUNDOS = float(os.getenv("TIMEOUT_SEGUNDOS", "15"))
