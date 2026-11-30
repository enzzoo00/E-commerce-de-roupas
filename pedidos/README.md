# Serviço de Pedidos

Microsserviço do E-commerce de Roupas (Integrante 3 · Python - Pedro Pompeu).
Orquestra a compra: valida o cliente, lê o carrinho, confere preço e estoque no catálogo,
cobra no serviço de pagamento e guarda o histórico de pedidos.

**No ar:** https://pedidos-production-af83d644.up.railway.app/docs

**Tecnologias:** Python 3.14 · FastAPI · MySQL (`pedidos_db`) · httpx · JWT

Rotas, fluxo da compra e exemplos: veja [API.md](API.md).

## Rodar localmente (Windows / PowerShell)

1. Suba o banco (só na primeira vez; depois use `docker start pedidos-mysql`):
   ```bash
   docker run --name pedidos-mysql -e MYSQL_ROOT_PASSWORD=root -e MYSQL_DATABASE=pedidos_db -e MYSQL_USER=pedidos_user -e MYSQL_PASSWORD=pedidos_pass -p 3308:3306 -d mysql:8
   ```
2. Deixe o serviço de **Carrinho** rodando na porta 8001 (o Pedidos lê os itens dele).
3. Dentro da pasta `pedidos`:
   ```bash
   py -3.14 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
4. Copie `.env.example` para `.env` e use o **mesmo** `JWT_SECRET` do Carrinho.
5. Inicie:
   ```bash
   uvicorn app.main:app --reload --port 8002
   ```
6. Abra `http://localhost:8002/docs` ou use o arquivo `pedidos.http`.

## Deploy (Railway)

- Serviço `pedidos` com um MySQL só dele (`mysql-pedidos`); envio com `railway up` de dentro desta pasta.
- Variáveis: as do `.env.example`, com `CARRINHO_URL`, `CLIENTES_URL`, `CATALOGO_URL` e `PAGAMENTO_URL`
  apontando para os endereços públicos dos serviços, e os `USAR_MOCK_...` conforme o que já estiver no ar.
