package com.ecommerce.catalogo_estoque.estoque;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

// JSON de entrada: {"tamanho":"M","cor":"preto","quantidade":2}
public record EstoqueRequest(
        @NotBlank String tamanho,
        @NotBlank String cor,
        @NotNull @Positive Integer quantidade) {
}
