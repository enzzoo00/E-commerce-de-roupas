package com.ecommerce.pagamento.pagamento;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Entity
public class Pagamento {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private Long pedidoId;
    private Long clienteId;

    @Column(precision = 12, scale = 2)
    private BigDecimal valor;

    @Enumerated(EnumType.STRING)
    private Metodo metodo;

    @Enumerated(EnumType.STRING)
    private StatusPagamento status;

    // Preenchido so quando o metodo e PIX (codigo "copia e cola" simulado)
    private String codigoPix;

    // Preenchido so quando o metodo e CARTAO (nunca guardamos o numero completo)
    private String ultimosDigitos;

    // true se o servico de Pedidos foi avisado com sucesso
    private boolean pedidoAtualizado;

    private LocalDateTime criadoEm = LocalDateTime.now();

    public Long getId() { return id; }

    public Long getPedidoId() { return pedidoId; }
    public void setPedidoId(Long pedidoId) { this.pedidoId = pedidoId; }

    public Long getClienteId() { return clienteId; }
    public void setClienteId(Long clienteId) { this.clienteId = clienteId; }

    public BigDecimal getValor() { return valor; }
    public void setValor(BigDecimal valor) { this.valor = valor; }

    public Metodo getMetodo() { return metodo; }
    public void setMetodo(Metodo metodo) { this.metodo = metodo; }

    public StatusPagamento getStatus() { return status; }
    public void setStatus(StatusPagamento status) { this.status = status; }

    public String getCodigoPix() { return codigoPix; }
    public void setCodigoPix(String codigoPix) { this.codigoPix = codigoPix; }

    public String getUltimosDigitos() { return ultimosDigitos; }
    public void setUltimosDigitos(String ultimosDigitos) { this.ultimosDigitos = ultimosDigitos; }

    public boolean isPedidoAtualizado() { return pedidoAtualizado; }
    public void setPedidoAtualizado(boolean pedidoAtualizado) { this.pedidoAtualizado = pedidoAtualizado; }

    public LocalDateTime getCriadoEm() { return criadoEm; }
}
