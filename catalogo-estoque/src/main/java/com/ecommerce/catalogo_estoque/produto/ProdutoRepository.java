package com.ecommerce.catalogo_estoque.produto;

import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface ProdutoRepository extends JpaRepository<Produto, Long> {

    List<Produto> findByNomeContainingIgnoreCase(String nome);

    List<Produto> findByCategoriaIgnoreCase(String categoria);

    List<Produto> findByNomeContainingIgnoreCaseAndCategoriaIgnoreCase(String nome, String categoria);
}
