# Contrato da API - Catálogo e Estoque + Pagamento (Java / Spring Boot)

## Catálogo e Estoque (porta local 8082) — PROVEDOR

| Método | Rota | Corpo (JSON) | Resposta |
|---|---|---|---|
| POST | `/produtos` | `{"nome":"Camiseta","descricao":"100% algodao","categoria":"camisetas","preco":49.90}` | 201 + produto com `id` |
| GET | `/produtos` | — (aceita `?nome=` e `?categoria=`) | lista de produtos |
| GET | `/produtos/{id}` | — | produto ou 404 |
| PUT | `/produtos/{id}` | igual ao POST | produto atualizado ou 404 |
| GET | `/produtos/{id}/estoque` | — | `[{"produtoId":1,"tamanho":"M","cor":"preto","quantidade":10}]` |
| POST | `/produtos/{id}/estoque` | `{"tamanho":"M","cor":"preto","quantidade":5}` (soma ao estoque) | 201 + item de estoque |
| PATCH | `/produtos/{id}/estoque/abater` | `{"tamanho":"M","cor":"preto","quantidade":2}` | `{"produtoId":1,"tamanho":"M","cor":"preto","estoqueRestante":8}` |

Erros do abatimento: **404** (produto ou tamanho/cor inexistente), **409** (estoque insuficiente).
Tamanho é guardado em MAIÚSCULAS e cor em minúsculas.

## Pagamento (porta local 8083) — CONSUMIDOR do serviço de Pedidos

| Método | Rota | Corpo (JSON) | Resposta |
|---|---|---|---|
| POST | `/pagamentos` | Pix: `{"pedidoId":1,"clienteId":1,"valor":99.80,"metodo":"PIX"}` <br> Cartão: `{"pedidoId":1,"clienteId":1,"valor":99.80,"metodo":"CARTAO","numeroCartao":"4111111111111111"}` | 201 + pagamento (`status`: `APROVADO`/`RECUSADO`, `codigoPix` ou `ultimosDigitos`) |
| GET | `/pagamentos/{id}` | — | pagamento ou 404 |
| GET | `/pagamentos?clienteId=1` | — | pagamentos do cliente |

Pagamento simulado: Pix sempre aprovado; cartão aprovado, exceto número terminado em `0000` (recusado).
Erros: **400** (cartão inválido), **409** (pedido já pago).

### O que o Pagamento chama no serviço de Pedidos
`PATCH {PEDIDOS_URL}/pedidos/{pedidoId}/status` com corpo `{"status":"PAGO"}`.
(Combinar com o colega que faz o Pedidos. Se for diferente, ajustar `PedidosClient.java`.)

## Diagrama (para o relatório)

```mermaid
flowchart LR
    F[Frontend - Vercel] --> CL[Clientes - Node.js]
    F --> CE[Catálogo e Estoque - Java :8082]
    F --> CA[Carrinho - Python]
    F --> PE[Pedidos - Python]
    F --> PG[Pagamento - Java :8083]
    PE -->|consulta/abate estoque| CE
    PG -->|atualiza status para PAGO| PE
    CE --- DB1[(Postgres catálogo)]
    PG --- DB2[(Postgres pagamento)]
```
