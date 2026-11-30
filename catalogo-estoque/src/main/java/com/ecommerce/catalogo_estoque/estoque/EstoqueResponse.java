package com.ecommerce.catalogo_estoque.estoque;

// JSON de saida da consulta/entrada de estoque
public record EstoqueResponse(Long produtoId, String tamanho, String cor, int quantidade) {

    public static EstoqueResponse de(EstoqueItem i) {
        return new EstoqueResponse(i.getProdutoId(), i.getTamanho(), i.getCor(), i.getQuantidade());
    }
}
