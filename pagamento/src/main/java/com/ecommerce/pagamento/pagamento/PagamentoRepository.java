package com.ecommerce.pagamento.pagamento;

import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface PagamentoRepository extends JpaRepository<Pagamento, Long> {

    List<Pagamento> findByClienteIdOrderByCriadoEmDesc(Long clienteId);

    boolean existsByPedidoIdAndStatus(Long pedidoId, StatusPagamento status);
}
