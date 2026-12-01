package com.ecommerce.pagamento.pagamento;

import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/pagamentos")
public class PagamentoController {

    private final PagamentoService service;
    private final PagamentoRepository repository;

    public PagamentoController(PagamentoService service, PagamentoRepository repository) {
        this.service = service;
        this.repository = repository;
    }

    @PostMapping
    public ResponseEntity<Pagamento> pagar(@Valid @RequestBody PagamentoRequest req) {
        return ResponseEntity.status(HttpStatus.CREATED).body(service.pagar(req));
    }

    @GetMapping("/{id}")
    public ResponseEntity<Pagamento> consultar(@PathVariable Long id) {
        return repository.findById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @GetMapping
    public List<Pagamento> listar(@RequestParam(required = false) Long clienteId) {
        if (clienteId != null) {
            return repository.findByClienteIdOrderByCriadoEmDesc(clienteId);
        }
        return repository.findAll();
    }
}
