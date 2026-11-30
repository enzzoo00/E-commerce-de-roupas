package com.ecommerce.catalogo_estoque.config;

import com.ecommerce.catalogo_estoque.estoque.EstoqueItem;
import com.ecommerce.catalogo_estoque.estoque.EstoqueItemRepository;
import com.ecommerce.catalogo_estoque.produto.Produto;
import com.ecommerce.catalogo_estoque.produto.ProdutoRepository;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;

// Se o banco estiver vazio, cadastra alguns produtos de exemplo (util para demonstrar o projeto)
@Component
public class DadosIniciais implements CommandLineRunner {

    private final ProdutoRepository produtos;
    private final EstoqueItemRepository estoque;

    public DadosIniciais(ProdutoRepository produtos, EstoqueItemRepository estoque) {
        this.produtos = produtos;
        this.estoque = estoque;
    }

    @Override
    public void run(String... args) {
        if (produtos.count() > 0) return;

        Produto camiseta = criar("Camiseta Basica", "100% algodao", "camisetas", "49.90");
        estoque.save(new EstoqueItem(camiseta.getId(), "M", "preto", 10));
        estoque.save(new EstoqueItem(camiseta.getId(), "G", "branco", 5));

        Produto calca = criar("Calca Jeans", "Corte reto", "calcas", "129.90");
        estoque.save(new EstoqueItem(calca.getId(), "42", "azul", 8));

        Produto jaqueta = criar("Jaqueta Corta-vento", "Impermeavel", "jaquetas", "199.90");
        estoque.save(new EstoqueItem(jaqueta.getId(), "M", "preto", 3));
    }

    private Produto criar(String nome, String descricao, String categoria, String preco) {
        Produto p = new Produto();
        p.setNome(nome);
        p.setDescricao(descricao);
        p.setCategoria(categoria);
        p.setPreco(new BigDecimal(preco));
        return produtos.save(p);
    }
}
