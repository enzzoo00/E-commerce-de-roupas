package com.ecommerce.catalogo_estoque.estoque;

import jakarta.persistence.*;

// Uma linha = quantidade em estoque de UM produto em UM tamanho e UMA cor
@Entity
@Table(name = "estoque_item",
       uniqueConstraints = @UniqueConstraint(columnNames = {"produto_id", "tamanho", "cor"}))
public class EstoqueItem {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "produto_id", nullable = false)
    private Long produtoId;

    @Column(nullable = false)
    private String tamanho;

    @Column(nullable = false)
    private String cor;

    @Column(nullable = false)
    private int quantidade;

    public EstoqueItem() {}

    public EstoqueItem(Long produtoId, String tamanho, String cor, int quantidade) {
        this.produtoId = produtoId;
        this.tamanho = tamanho;
        this.cor = cor;
        this.quantidade = quantidade;
    }

    public Long getId() { return id; }
    public Long getProdutoId() { return produtoId; }
    public String getTamanho() { return tamanho; }
    public String getCor() { return cor; }
    public int getQuantidade() { return quantidade; }
    public void setQuantidade(int quantidade) { this.quantidade = quantidade; }
}
