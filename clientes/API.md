# Contrato da API: serviço de Clientes

Cadastro, login (JWT), perfil e endereços dos clientes. Node.js + Express + MySQL (`clientes_db`).

- **Documentação interativa (Swagger UI):** `/docs` (especificação OpenAPI em `/docs.json`)
- **Base local:** `http://localhost:3001`
- **No ar (Railway):** `https://[URL-DO-SERVICO-DE-CLIENTES]`
- **Formato:** JSON (`Content-Type: application/json`), corpo de até 100 KB
- **Erros:** `{ "mensagem": "..." }`, e nos erros de validação também `"erros": ["...", "..."]`

## Autenticação

O login devolve um token **JWT** (HS256). As rotas autenticadas exigem o header:

```
Authorization: Bearer <token>
```

| Item | Valor |
|---|---|
| Algoritmo | HS256 |
| Campos do token | `sub` (id do cliente), `email`, `iat`, `exp` |
| Validade | 8 horas (variável `JWT_EXPIRES_IN`; se não existir, o padrão é 2 horas) |
| Segredo | `JWT_SECRET`, o mesmo nos serviços de Clientes, Carrinho e Pedidos |

O cliente só acessa os **próprios** dados: se o `:id` da URL for diferente do `sub` do token, a resposta é `403`. Os serviços de Carrinho e Pedidos leem o `sub` do mesmo token para saber quem está comprando.

## Rotas

| Método | Rota | Auth | Função |
|---|---|---|---|
| GET | `/health` | não | Saúde do serviço |
| POST | `/clientes/cadastro` | não | Cria conta |
| POST | `/clientes/login` | não | Devolve o token JWT |
| GET | `/clientes/:id` | JWT | Perfil |
| PUT | `/clientes/:id` | JWT | Atualiza nome e telefone |
| GET | `/clientes/:id/enderecos` | JWT | Lista endereços (principal primeiro) |
| POST | `/clientes/:id/enderecos` | JWT | Adiciona endereço |
| PUT | `/clientes/:id/enderecos/:eid` | JWT | Edita endereço |
| DELETE | `/clientes/:id/enderecos/:eid` | JWT | Remove endereço |
| GET | `/clientes/:id/validar` | chave de serviço* | Usada pelo serviço de Pedidos |

\* Só exige o header `X-Service-Key` se a variável `SERVICE_KEY` estiver definida no serviço.

## Exemplos

### GET /health
```json
// 200
{ "status": "ok", "servico": "clientes" }
```

### POST /clientes/cadastro
```json
// requisição
{ "nome": "Ana Teste", "email": "ana@teste.com", "senha": "123456", "telefone": "(85) 99999-0000" }

// 201
{ "id": 1, "nome": "Ana Teste", "email": "ana@teste.com" }
```
O `telefone` é opcional. O e-mail é guardado em minúsculas.
Erros: `400` dados inválidos · `409` e-mail já cadastrado.

### POST /clientes/login
```json
// requisição
{ "email": "ana@teste.com", "senha": "123456" }

// 200
{ "token": "eyJhbGciOi...", "cliente": { "id": 1, "nome": "Ana Teste", "email": "ana@teste.com" } }
```
Erros: `400` campos vazios · `401` e-mail ou senha inválidos (a mensagem é a mesma nos dois casos, para não revelar quais e-mails existem).

### GET /clientes/:id
```json
// 200
{ "id": 1, "nome": "Ana Teste", "email": "ana@teste.com", "telefone": "(85) 99999-0000", "criadoEm": "2026-11-26T12:00:00.000Z" }
```
Erros: `401` sem token ou token inválido · `403` id de outro cliente · `404` cliente não encontrado.

### PUT /clientes/:id
```json
// requisição (nome obrigatório; o e-mail não pode ser alterado)
{ "nome": "Ana Teste Silva", "telefone": "(85) 98888-7777" }

// 200: mesmo formato do GET /clientes/:id
```
Se o `telefone` for omitido ou vazio, ele é apagado.
Erros: `400` dados inválidos · `401` · `403` · `404`.

### Endereço (POST e PUT usam o mesmo corpo)
```json
// requisição
{ "cep": "61600-000", "rua": "Rua das Flores", "numero": "123", "complemento": "Apto 4",
  "bairro": "Centro", "cidade": "Caucaia", "uf": "CE", "principal": false }

// 201 (POST) ou 200 (PUT)
{ "id": 1, "cep": "61600-000", "rua": "Rua das Flores", "numero": "123", "complemento": "Apto 4",
  "bairro": "Centro", "cidade": "Caucaia", "uf": "CE", "principal": true }
```
- O primeiro endereço vira principal automaticamente.
- `"principal": true` torna este o principal e desmarca os outros.
- Ao remover o principal, o endereço mais antigo que sobrar assume.
- `GET /clientes/:id/enderecos` devolve uma lista, com o principal primeiro.
- `DELETE` responde `204` sem corpo.
- Erros: `400` dados inválidos · `401` · `403` · `404` endereço não encontrado.

### GET /clientes/:id/validar (para o serviço de Pedidos)
```json
// 200
{ "valido": true, "id": 1, "nome": "Ana Teste", "email": "ana@teste.com" }

// 404
{ "valido": false }

// 401 (SERVICE_KEY definida e header ausente ou errado)
{ "valido": false, "mensagem": "Chave de serviço inválida." }
```
Se `SERVICE_KEY` estiver definida, envie `X-Service-Key: <valor>`.

Para buscar o endereço de entrega, o Pedidos repassa o header `Authorization` que o front enviou e chama `GET /clientes/:id/enderecos`.

## Regras de validação

| Campo | Regra |
|---|---|
| `nome` | 2 a 120 caracteres |
| `email` | formato válido, até 120 caracteres, único |
| `senha` | 6 a 72 caracteres |
| `telefone` | opcional; 8 a 20 caracteres, só dígitos, espaço e `( ) + -` |
| `cep` | 8 dígitos, com ou sem hífen; devolvido como `00000-000` |
| `rua` | obrigatória, até 150 caracteres |
| `numero` | obrigatório, até 10 caracteres (texto, como `"123A"`) |
| `complemento` | opcional, até 80 caracteres |
| `bairro` | obrigatório, até 80 caracteres |
| `cidade` | obrigatória, até 80 caracteres |
| `uf` | 2 letras; devolvida em maiúsculas |
| `principal` | booleano; só `true` marca como principal |

## Códigos de erro

| Código | Quando |
|---|---|
| `400` | dados inválidos, JSON malformado, `:id` ou `:eid` que não é número |
| `401` | token ausente, inválido ou expirado; e-mail ou senha errados; chave de serviço errada |
| `403` | o `:id` da URL não é o do token |
| `404` | cliente ou endereço inexistente; rota inexistente |
| `409` | e-mail já cadastrado |
| `413` | corpo da requisição maior que 100 KB |
| `500` | erro interno do servidor |

## Exemplo rápido (curl)

```bash
# cadastrar
curl -X POST http://localhost:3001/clientes/cadastro \
  -H "Content-Type: application/json" \
  -d '{"nome":"Ana Teste","email":"ana@teste.com","senha":"123456"}'

# entrar e copiar o token da resposta
curl -X POST http://localhost:3001/clientes/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ana@teste.com","senha":"123456"}'

# listar endereços do cliente 1
curl http://localhost:3001/clientes/1/enderecos \
  -H "Authorization: Bearer <token>"
```

## Configuração (variáveis de ambiente)

| Variável | Função |
|---|---|
| `PORT` | porta do serviço (padrão 3001) |
| `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `DB_SSL` | conexão com o MySQL |
| `JWT_SECRET` | segredo do token (o mesmo nos outros serviços) |
| `JWT_EXPIRES_IN` | validade do token (ex.: `8h`) |
| `FRONTEND_URL` | origens liberadas no CORS, separadas por vírgula, sem espaço e sem barra no final |
| `SERVICE_KEY` | opcional; protege a rota `/validar` |
| `AUTO_MIGRATE` | `true` cria as tabelas ao iniciar |

## Convenções

- Campos em `camelCase` (`criadoEm`).
- CEP sempre devolvido como `00000-000`; UF em maiúsculas.
- Datas em ISO 8601 (UTC).
- Cada serviço tem o seu banco; nenhum outro serviço acessa o `clientes_db`, só este, por HTTP.
