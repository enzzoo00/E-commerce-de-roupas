package com.ecommerce.catalogo_estoque.estoque;

// JSON de saida do abatimento
public record AbateResponse(Long produtoId, String tamanho, String cor, int estoqueRestante) {

    public static AbateResponse de(EstoqueItem i) {
        return new AbateResponse(i.getProdutoId(), i.getTamanho(), i.getCor(), i.getQuantidade());
    }
}
