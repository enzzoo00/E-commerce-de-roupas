# Contrato da API: serviço de Carrinho

Base local: `http://localhost:8001` · Formato: JSON · Erros: `{ "mensagem": "...", "erros": [...] }`
Documentação interativa: `http://localhost:8001/docs`

Rotas de carrinho exigem o header `Authorization: Bearer <token>` (o mesmo token do login no serviço de Clientes) e só aceitam o `:clienteId` do próprio cliente (outro id → 403).

## Rotas

| Método | Rota | Função | Quem usa |
|---|---|---|---|
| GET | `/health` | Saúde do serviço | Railway, testes |
| GET | `/carrinho/:clienteId` | Itens do carrinho com subtotal e total | Frontend, Pedidos |
| POST | `/carrinho/:clienteId/itens` | Adiciona item (se já existir, soma a quantidade) | Frontend |
| PUT | `/carrinho/:clienteId/itens/:itemId` | Altera a quantidade de um item | Frontend |
| DELETE | `/carrinho/:clienteId/itens/:itemId` | Remove um item | Frontend |
| DELETE | `/carrinho/:clienteId` | Esvazia o carrinho | Pedidos (após a compra) |

## Exemplos

### GET /carrinho/:clienteId
```json
// 200
{
  "clienteId": 1,
  "itens": [
    { "id": 1, "produtoId": 10, "nome": "Camiseta Básica Branca", "preco": 59.9,
      "tamanho": "M", "cor": "Branco", "quantidade": 2, "imagemUrl": null, "subtotal": 119.8 }
  ],
  "quantidadeItens": 2,
  "total": 119.8
}
```
Carrinho vazio: `"itens": []`, `"quantidadeItens": 0`, `"total": 0`.

### POST /carrinho/:clienteId/itens
```json
// requisição (imagemUrl é opcional; quantidade padrão = 1)
{ "produtoId": 10, "nome": "Camiseta Básica Branca", "preco": 59.90,
  "tamanho": "M", "cor": "Branco", "quantidade": 2, "imagemUrl": "https://..." }

// 201: o carrinho completo, no mesmo formato do GET
```
- O mesmo produto no mesmo tamanho e cor não duplica: a quantidade é somada (máximo 99).
- `tamanho` é salvo em maiúsculas (`m` → `M`).
- Erros: `400` dados inválidos (preço ≤ 0, quantidade fora de 1–99, campo faltando ou desconhecido).

### PUT /carrinho/:clienteId/itens/:itemId
```json
// requisição
{ "quantidade": 3 }
// 200: o carrinho completo
```
Erros: `400` quantidade fora de 1–99 · `404` item não está no carrinho deste cliente.
Para zerar um item, use o DELETE.

### DELETE /carrinho/:clienteId/itens/:itemId
`200` com o carrinho completo (o frontend já recebe o novo total) · `404` item não encontrado.

### DELETE /carrinho/:clienteId
`204` sem corpo. Chamado pelo serviço de Pedidos depois que a compra é concluída, repassando o token do cliente.

## Decisões

- **Banco próprio:** só este serviço acessa `carrinho_db`; os outros falam com ele por HTTP.
- **Um carrinho por cliente:** não há tabela de carrinhos; o carrinho é o conjunto de itens com o `cliente_id`.
- **Nome e preço guardados no item:** o carrinho funciona sem depender do Catálogo. O serviço de Pedidos confere o preço e o estoque reais no Catálogo ao finalizar a compra.
- **Total calculado na hora:** não é salvo no banco, então nunca fica desatualizado.
- **Respostas devolvem o carrinho inteiro:** depois de adicionar, alterar ou remover, o frontend já recebe o novo total sem fazer outro GET.
- **Autenticação:** o token é o JWT (HS256) gerado pelo serviço de Clientes; o id do cliente vem no campo `sub`. Por isso o `JWT_SECRET` precisa ser igual nos dois serviços.

## Rotas que não foram criadas (e por quê)

- **Criar carrinho (`POST /carrinho`):** desnecessário; o carrinho passa a existir quando o primeiro item é adicionado.
- **Listar todos os carrinhos:** nenhuma tela precisa disso, e exporia dados de outros clientes.
- **Alterar preço ou nome de um item:** o preço vem do Catálogo; deixar o cliente alterá-lo seria uma falha de segurança.
- **Calcular total em rota separada:** o total já vem em todas as respostas.
- **Finalizar compra no Carrinho:** é responsabilidade do serviço de Pedidos, que orquestra estoque e pagamento.

## Convenções

- Campos em `camelCase` (`produtoId`, `imagemUrl`).
- Valores em reais com 2 casas decimais.
