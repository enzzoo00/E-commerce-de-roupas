package com.ecommerce.catalogo_estoque.estoque;

import com.ecommerce.catalogo_estoque.produto.ProdutoRepository;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;

@Service
public class EstoqueService {

    private final EstoqueItemRepository estoque;
    private final ProdutoRepository produtos;

    public EstoqueService(EstoqueItemRepository estoque, ProdutoRepository produtos) {
        this.estoque = estoque;
        this.produtos = produtos;
    }

    @Transactional(readOnly = true)
    public List<EstoqueItem> listar(Long produtoId) {
        garantirProduto(produtoId);
        return estoque.findByProdutoId(produtoId);
    }

    // Soma a quantidade ao estoque do tamanho/cor (cria a linha se nao existir)
    @Transactional
    public EstoqueItem adicionar(Long produtoId, EstoqueRequest req) {
        garantirProduto(produtoId);
        String tamanho = normalizaTamanho(req.tamanho());
        String cor = normalizaCor(req.cor());
        EstoqueItem item = estoque.findByProdutoIdAndTamanhoAndCor(produtoId, tamanho, cor)
                .orElseGet(() -> new EstoqueItem(produtoId, tamanho, cor, 0));
        item.setQuantidade(item.getQuantidade() + req.quantidade());
        return estoque.save(item);
    }

    // Tira a quantidade do estoque. 404 se nao existe, 409 se nao ha o suficiente
    @Transactional
    public EstoqueItem abater(Long produtoId, EstoqueRequest req) {
        garantirProduto(produtoId);
        String tamanho = normalizaTamanho(req.tamanho());
        String cor = normalizaCor(req.cor());
        EstoqueItem item = estoque.buscarParaAbater(produtoId, tamanho, cor)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND,
                        "Nao ha estoque cadastrado para esse tamanho/cor"));
        if (item.getQuantidade() < req.quantidade()) {
            throw new ResponseStatusException(HttpStatus.CONFLICT,
                    "Estoque insuficiente. Disponivel: " + item.getQuantidade());
        }
        item.setQuantidade(item.getQuantidade() - req.quantidade());
        return estoque.save(item);
    }

    private void garantirProduto(Long produtoId) {
        if (!produtos.existsById(produtoId)) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Produto nao encontrado");
        }
    }

    private String normalizaTamanho(String t) { return t.trim().toUpperCase(); }
    private String normalizaCor(String c) { return c.trim().toLowerCase(); }
}
