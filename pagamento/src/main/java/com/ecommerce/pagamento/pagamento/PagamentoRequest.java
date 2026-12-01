package com.ecommerce.pagamento.pagamento;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import java.math.BigDecimal;

// JSON de entrada de POST /pagamentos
// Pix:    {"pedidoId":1,"clienteId":1,"valor":99.80,"metodo":"PIX"}
// Cartao: {"pedidoId":1,"clienteId":1,"valor":99.80,"metodo":"CARTAO","numeroCartao":"4111111111111111"}
public record PagamentoRequest(
        @NotNull Long pedidoId,
        @NotNull Long clienteId,
        @NotNull @Positive BigDecimal valor,
        @NotNull Metodo metodo,
        String numeroCartao) {
}
