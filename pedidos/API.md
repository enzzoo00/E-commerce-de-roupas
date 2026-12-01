# Contrato da API: serviço de Pedidos

Base local: `http://localhost:8002` · Formato: JSON · Erros: `{ "mensagem": "...", "erros": [...] }`
Documentação interativa: `http://localhost:8002/docs`

Todas as rotas de pedidos exigem `Authorization: Bearer <token>` (o token do login no serviço de Clientes).
O cliente é identificado pelo token; ninguém acessa pedidos de outro cliente.
O formato foi combinado com o frontend (`frontend/src/api/pedidosApi.js`).

O Pedidos é o **orquestrador da compra**: é o único serviço que conversa com todos os outros.

## Rotas

| Método | Rota | Função |
|---|---|---|
| GET | `/health` | Saúde do serviço e quais integrações estão simuladas |
| POST | `/pedidos` | Finaliza a compra do cliente logado a partir do carrinho |
| GET | `/pedidos/cliente/:clienteId` | Histórico de pedidos (mais recente primeiro); outro id → 403 |
| GET | `/pedidos/:pedidoId` | Detalhe e status de um pedido do cliente logado |

## Como a compra funciona (`POST /pedidos`)

```
Frontend ──► Pedidos
              ├─ 1. Clientes   GET  /clientes/:id/validar       o cliente existe?
              ├─ 1. Clientes   GET  /clientes/:id/enderecos     o endereço escolhido é dele?
              ├─ 2. Carrinho   GET  /carrinho/:id               itens da compra
              ├─ 3. Catálogo   GET  /produtos/:produtoId        preço real de cada item
              ├─ 4. Estoque    PATCH /produtos/:id/estoque/abater  reserva as quantidades (item por item)
              ├─ 5. pedidos_db                                  salva AGUARDANDO_PAGAMENTO
              ├─ 6. Pagamento  POST /pagamentos                 cobra o total
              └─ 7. aprovado → PAGO + Carrinho DELETE /carrinho/:id
                    recusado → PAGAMENTO_RECUSADO + Estoque POST /produtos/:id/estoque (devolve)
```

O token do cliente é repassado ao Clientes (endereços) e ao Carrinho.

### Requisição
```json
{
  "enderecoId": 3,
  "metodoPagamento": "CARTAO",
  "cartao": { "nomeTitular": "ANA TESTE", "numeroCartao": "4111111111111111", "validade": "12/30", "cvv": "123" }
}
```
- `metodoPagamento`: `"PIX"` ou `"CARTAO"`.
- `enderecoId`: opcional; sem ele, usa o endereço principal do cliente.
- `cartao`: obrigatório só para `CARTAO`. É repassado ao serviço de Pagamento e **nunca é gravado** no banco.

### 201
```json
{
  "id": 1,
  "clienteId": 1,
  "status": "PAGO",
  "metodoPagamento": "PIX",
  "total": 269.7,
  "pagamentoId": "5",
  "enderecoEntrega": "Rua das Flores, 123 - Apto 4, Centro, Caucaia/CE, CEP 61600-000",
  "criadoEm": "2026-11-30T20:15:00",
  "itens": [
    { "id": 1, "produtoId": 10, "nome": "Camiseta Básica Branca", "tamanho": "M", "cor": "Branco",
      "quantidade": 2, "precoUnitario": 59.9, "subtotal": 119.8 }
  ]
}
```
O pedido é criado mesmo quando o pagamento é recusado; nesse caso vem `"status": "PAGAMENTO_RECUSADO"` e o carrinho continua cheio para o cliente tentar de novo.

### Erros
| Código | Quando |
|---|---|
| 400 | Carrinho vazio, endereço não encontrado, cliente sem endereço, `metodoPagamento` inválido ou cartão sem dados |
| 401 / 403 | Sem token, token inválido ou id de outro cliente |
| 404 | Cliente ou pedido não encontrado |
| 409 | Estoque insuficiente ou produto fora do catálogo |
| 502 / 503 | Outro serviço respondeu com erro ou está fora do ar |

### GET /pedidos/cliente/:clienteId
`200` com a lista de pedidos no mesmo formato acima (lista vazia se não houver).

### GET /pedidos/:pedidoId
`200` com o pedido · `404` se não existe ou é de outro cliente.

## Status do pedido

| Status | Significado |
|---|---|
| `AGUARDANDO_PAGAMENTO` | Estoque reservado, cobrança em andamento |
| `PAGO` | Pagamento aprovado, carrinho esvaziado |
| `PAGAMENTO_RECUSADO` | Pagamento recusado, estoque devolvido |

## Rotas usadas dos outros serviços

**Catálogo/Estoque (Java), como implementado pelo Enzo**
- `GET /produtos/{id}` → `{ "id": 1, "nome": "...", "preco": 49.90, ... }` · `404` produto inexistente
- `PATCH /produtos/{id}/estoque/abater` com `{ "tamanho": "M", "cor": "preto", "quantidade": 2 }` → `200` · `404` sem estoque nesse tamanho/cor · `409` insuficiente
- `POST /produtos/{id}/estoque` com o mesmo corpo → soma ao estoque (usado para devolver)

O estoque é abatido um item por vez. Se um item falhar, os itens já abatidos são devolvidos antes de responder o erro.

**Pagamento (Java), contrato proposto (serviço ainda não publicado)**
- `POST /pagamentos` com `{ "pedidoId", "valor", "metodo": "PIX" | "CARTAO", "cartao"? }` → `{ "id", "status": "APROVADO" | "RECUSADO" }`

Se algum formato mudar, só o arquivo `app/servicos_externos.py` precisa ser ajustado.

## Modo simulado

Enquanto um serviço não está pronto, o Pedidos pode fingir a resposta dele (variáveis no `.env`):

| Variável | Simula |
|---|---|
| `USAR_MOCK_CLIENTES=true` | Cliente sempre válido, endereço de teste |
| `USAR_MOCK_CATALOGO=true` | Preço = preço do carrinho; estoque sempre disponível |
| `USAR_MOCK_PAGAMENTO=true` | Aprova (`MOCK_PAGAMENTO_APROVAR=true`) ou recusa todos |

O Carrinho não tem modo simulado. Quando o serviço real estiver no ar, basta trocar para `false` e informar a URL.

## Decisões

- **Banco próprio:** só este serviço acessa `pedidos_db`.
- **Cliente vem do token:** o frontend não precisa (nem consegue) informar outro cliente ao comprar.
- **Itens copiados no pedido:** nome, preço e quantidade ficam gravados; o histórico não muda se o produto mudar de preço depois.
- **Preço vem do Catálogo, não do carrinho:** na compra vale o preço atual.
- **Estoque reservado antes de cobrar:** evita cobrar por um produto que acabou. Se o pagamento falhar, o estoque é devolvido.
- **Carrinho só é esvaziado se o pagamento for aprovado.**
- **Dados do cartão não são gravados:** só passam pelo Pedidos a caminho do Pagamento.
- **Todas as chamadas externas em um só arquivo** (`app/servicos_externos.py`).

## Rotas que não foram criadas (e por quê)

- **Apagar pedido (`DELETE`):** histórico de compras não deve ser apagado; um pedido só muda de status.
- **Editar pedido (`PUT`):** depois de pago, itens e valores não mudam. Uma troca seria um novo pedido.
- **Alterar status manualmente:** o status muda só pela resposta do Pagamento, evitando que alguém marque um pedido como pago sem pagar.
- **Listar pedidos de todos os clientes:** nenhuma tela precisa disso, e exporia dados de outros clientes.
- **Criar pedido enviando os itens no corpo:** os itens vêm sempre do Carrinho, para o cliente não conseguir inventar itens ou preços.

## Convenções

- Campos em `camelCase`; valores em reais com 2 casas; datas em ISO 8601.
