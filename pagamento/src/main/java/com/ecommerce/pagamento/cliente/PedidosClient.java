package com.ecommerce.pagamento.cliente;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

import java.net.http.HttpClient;
import java.time.Duration;
import java.util.Map;

// Faz as chamadas HTTP ao servico de Pedidos (feito pelo colega em Python).
// Se o colega mudar a rota ou o JSON, so este arquivo precisa ser ajustado.
@Component
public class PedidosClient {

    private static final Logger log = LoggerFactory.getLogger(PedidosClient.class);

    private final RestClient client;

    public PedidosClient(@Value("${pedidos.url}") String pedidosUrl) {
        HttpClient http = HttpClient.newBuilder()
                .version(HttpClient.Version.HTTP_1_1)
                .connectTimeout(Duration.ofSeconds(3))
                .build();
        JdkClientHttpRequestFactory factory = new JdkClientHttpRequestFactory(http);
        factory.setReadTimeout(Duration.ofSeconds(5));

        this.client = RestClient.builder()
                .baseUrl(pedidosUrl)
                .requestFactory(factory)
                .build();
    }

    // PATCH {PEDIDOS_URL}/pedidos/{id}/status   corpo: {"status":"PAGO"}
    // Devolve true se o Pedidos respondeu com sucesso; false se falhou (o pagamento continua salvo).
    public boolean atualizarStatus(Long pedidoId, String status) {
        try {
            client.patch()
                    .uri("/pedidos/{id}/status", pedidoId)
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(Map.of("status", status))
                    .retrieve()
                    .toBodilessEntity();
            return true;
        } catch (Exception e) {
            log.warn("Nao foi possivel atualizar o pedido {}: {}", pedidoId, e.getMessage());
            return false;
        }
    }
}
