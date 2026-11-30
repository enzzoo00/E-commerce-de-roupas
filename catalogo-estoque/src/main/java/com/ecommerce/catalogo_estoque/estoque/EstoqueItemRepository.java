package com.ecommerce.catalogo_estoque.estoque;

import jakarta.persistence.LockModeType;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;
import java.util.Optional;

public interface EstoqueItemRepository extends JpaRepository<EstoqueItem, Long> {

    List<EstoqueItem> findByProdutoId(Long produtoId);

    Optional<EstoqueItem> findByProdutoIdAndTamanhoAndCor(Long produtoId, String tamanho, String cor);

    // Trava a linha enquanto abate, para dois pedidos simultaneos nao venderem a mesma peca
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select e from EstoqueItem e where e.produtoId = :produtoId and e.tamanho = :tamanho and e.cor = :cor")
    Optional<EstoqueItem> buscarParaAbater(@Param("produtoId") Long produtoId,
                                           @Param("tamanho") String tamanho,
                                           @Param("cor") String cor);
}
