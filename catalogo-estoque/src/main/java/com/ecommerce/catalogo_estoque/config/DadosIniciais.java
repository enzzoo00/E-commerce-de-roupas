package com.ecommerce.catalogo_estoque.config;

import com.ecommerce.catalogo_estoque.estoque.EstoqueItem;
import com.ecommerce.catalogo_estoque.estoque.EstoqueItemRepository;
import com.ecommerce.catalogo_estoque.produto.Produto;
import com.ecommerce.catalogo_estoque.produto.ProdutoRepository;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;
import java.util.List;
import java.util.Locale;

// Se o banco estiver vazio, cadastra os 8 produtos da loja com estoque por tamanho/cor.
// A ORDEM importa: o frontend usa o id do produto (1 a 8) para escolher a foto em /produtos/<id>.jpg.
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

        // id 1
        cadastrar("Camiseta Oversized Box Logo", "Camiseta oversized com logo no peito", "camisetas", "149.00",
                List.of("P", "M", "G", "GG"), List.of("Preto", "Off-white"), 10);
        // id 2
        cadastrar("Camiseta Boxy Subscript", "Camiseta boxy com estampa subscript", "camisetas", "139.00",
                List.of("M", "G", "GG"), List.of("Preto"), 10);
        // id 3
        cadastrar("Moletom Hoodie Heavy", "Moletom com capuz de gramatura pesada", "moletons", "349.00",
                List.of("P", "M", "G"), List.of("Off-white", "Preto"), 8);
        // id 4
        cadastrar("Sweatshirt Dyed House", "Sweatshirt tingida", "moletons", "299.00",
                List.of("M", "G", "GG"), List.of("Cinza"), 8);
        // id 5
        cadastrar("Calça Cargo Skater", "Calça cargo de corte skater", "calcas", "399.00",
                List.of("38", "40", "42", "44"), List.of("Verde"), 3);
        // id 6
        cadastrar("Calça Track Heavy", "Calça track de tecido pesado", "calcas", "349.00",
                List.of("P", "M", "G"), List.of("Azul marinho", "Off-white"), 8);
        // id 7
        cadastrar("Boné Five Panel", "Boné de cinco gomos", "acessorios", "99.00",
                List.of("Único"), List.of("Preto"), 15);
        // id 8
        cadastrar("Meia Pack Noise", "Pack de meias", "acessorios", "59.00",
                List.of("Único"), List.of("Preto", "Amarelo"), 20);
    }

    // Cria o produto e uma linha de estoque para cada combinação de tamanho e cor
    private void cadastrar(String nome, String descricao, String categoria, String preco,
                           List<String> tamanhos, List<String> cores, int quantidade) {
        Produto p = new Produto();
        p.setNome(nome);
        p.setDescricao(descricao);
        p.setCategoria(categoria);
        p.setPreco(new BigDecimal(preco));
        p = produtos.save(p);

        for (String tamanho : tamanhos) {
            for (String cor : cores) {
                // Mesma normalização do EstoqueService: tamanho em maiúsculas e cor em minúsculas
                estoque.save(new EstoqueItem(p.getId(),
                        tamanho.trim().toUpperCase(Locale.ROOT),
                        cor.trim().toLowerCase(Locale.ROOT),
                        quantidade));
            }
        }
    }
}