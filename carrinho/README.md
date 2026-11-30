# Serviço de Carrinho

Microsserviço do E-commerce de Roupas (Integrante 3 · Python - Pedro Pompeu).
Adiciona e remove itens, altera quantidades e calcula o total do carrinho de cada cliente.

**No ar:** https://carrinho-production-9f8c9b6d.up.railway.app/docs

**Tecnologias:** Python 3.14 · FastAPI · MySQL (`carrinho_db`) · JWT

Rotas e exemplos: veja [API.md](API.md).

## Rodar localmente (Windows / PowerShell)

1. Suba o banco (só na primeira vez; depois use `docker start carrinho-mysql`):
   ```bash
   docker run --name carrinho-mysql -e MYSQL_ROOT_PASSWORD=root -e MYSQL_DATABASE=carrinho_db -e MYSQL_USER=carrinho_user -e MYSQL_PASSWORD=carrinho_pass -p 3307:3306 -d mysql:8
   ```
2. Crie o ambiente virtual e instale as dependências (dentro da pasta `carrinho`):
   ```bash
   py -3.14 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. Copie `.env.example` para `.env` e preencha o `JWT_SECRET`.
4. Inicie o serviço:
   ```bash
   uvicorn app.main:app --reload --port 8001
   ```
5. Abra `http://localhost:8001/docs` ou use o arquivo `carrinho.http` (extensão REST Client).

Para gerar um token de teste sem rodar o serviço de Clientes: `python gerar_token.py 1`.

## Deploy (Railway)

- Root Directory: `carrinho` (o Railway usa o `Dockerfile` desta pasta).
- Adicione um banco MySQL só para este serviço e preencha as variáveis do `.env.example`
  (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `JWT_SECRET` igual ao do Clientes,
  `FRONTEND_URL` com a URL da Vercel e `AUTO_MIGRATE=true`).
- Teste em `https://<seu-dominio>/health`.
