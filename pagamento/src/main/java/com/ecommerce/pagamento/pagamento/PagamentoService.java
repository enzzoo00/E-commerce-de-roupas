package com.ecommerce.pagamento.pagamento;

import com.ecommerce.pagamento.cliente.PedidosClient;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import java.util.UUID;

@Service
public class PagamentoService {

    private final PagamentoRepository repository;
    private final PedidosClient pedidosClient;

    public PagamentoService(PagamentoRepository repository, PedidosClient pedidosClient) {
        this.repository = repository;
        this.pedidosClient = pedidosClient;
    }

    public Pagamento pagar(PagamentoRequest req) {
        if (repository.existsByPedidoIdAndStatus(req.pedidoId(), StatusPagamento.APROVADO)) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Este pedido ja foi pago");
        }

        Pagamento p = new Pagamento();
        p.setPedidoId(req.pedidoId());
        p.setClienteId(req.clienteId());
        p.setValor(req.valor());
        p.setMetodo(req.metodo());

        if (req.metodo() == Metodo.PIX) {
            // Simulacao: gera um codigo falso e aprova na hora
            p.setCodigoPix("PIX-" + UUID.randomUUID().toString().replace("-", "").toUpperCase());
            p.setStatus(StatusPagamento.APROVADO);
        } else {
            String numero = req.numeroCartao() == null ? "" : req.numeroCartao().replaceAll("\\D", "");
            if (numero.length() < 13 || numero.length() > 19) {
                throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Numero de cartao invalido");
            }
            p.setUltimosDigitos(numero.substring(numero.length() - 4));
            // Simulacao: cartao terminado em 0000 e recusado, os demais sao aprovados
            p.setStatus(numero.endsWith("0000") ? StatusPagamento.RECUSADO : StatusPagamento.APROVADO);
        }

        p = repository.save(p);

        // Aqui este servico atua como CONSUMIDOR: chama o servico de Pedidos
        if (p.getStatus() == StatusPagamento.APROVADO) {
            p.setPedidoAtualizado(pedidosClient.atualizarStatus(p.getPedidoId(), "PAGO"));
            p = repository.save(p);
        }
        return p;
    }
}
