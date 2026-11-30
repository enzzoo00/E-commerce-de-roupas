package com.ecommerce.catalogo_estoque.estoque;

import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/produtos/{produtoId}/estoque")
public class EstoqueController {

    private final EstoqueService service;

    public EstoqueController(EstoqueService service) {
        this.service = service;
    }

    @GetMapping
    public List<EstoqueResponse> consultar(@PathVariable Long produtoId) {
        return service.listar(produtoId).stream().map(EstoqueResponse::de).toList();
    }

    @PostMapping
    public ResponseEntity<EstoqueResponse> adicionar(@PathVariable Long produtoId,
                                                     @Valid @RequestBody EstoqueRequest req) {
        EstoqueItem item = service.adicionar(produtoId, req);
        return ResponseEntity.status(HttpStatus.CREATED).body(EstoqueResponse.de(item));
    }

    @PatchMapping("/abater")
    public AbateResponse abater(@PathVariable Long produtoId,
                                @Valid @RequestBody EstoqueRequest req) {
        return AbateResponse.de(service.abater(produtoId, req));
    }
}
