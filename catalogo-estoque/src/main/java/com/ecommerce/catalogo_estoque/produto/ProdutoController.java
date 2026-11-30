package com.ecommerce.catalogo_estoque.produto;

import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/produtos")
public class ProdutoController {

    private final ProdutoRepository repository;

    public ProdutoController(ProdutoRepository repository) {
        this.repository = repository;
    }

    @PostMapping
    public ResponseEntity<Produto> cadastrar(@Valid @RequestBody Produto produto) {
        produto.setId(null);
        Produto salvo = repository.save(produto);
        return ResponseEntity.status(HttpStatus.CREATED).body(salvo);
    }

    @GetMapping
    public List<Produto> listar(@RequestParam(required = false) String nome,
                                @RequestParam(required = false) String categoria) {
        if (nome != null && categoria != null) {
            return repository.findByNomeContainingIgnoreCaseAndCategoriaIgnoreCase(nome, categoria);
        }
        if (nome != null) {
            return repository.findByNomeContainingIgnoreCase(nome);
        }
        if (categoria != null) {
            return repository.findByCategoriaIgnoreCase(categoria);
        }
        return repository.findAll();
    }

    @GetMapping("/{id}")
    public ResponseEntity<Produto> detalhar(@PathVariable Long id) {
        return repository.findById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @PutMapping("/{id}")
    public ResponseEntity<Produto> atualizar(@PathVariable Long id,
                                             @Valid @RequestBody Produto dados) {
        return repository.findById(id).map(existente -> {
            existente.setNome(dados.getNome());
            existente.setDescricao(dados.getDescricao());
            existente.setCategoria(dados.getCategoria());
            existente.setPreco(dados.getPreco());
            return ResponseEntity.ok(repository.save(existente));
        }).orElse(ResponseEntity.notFound().build());
    }
}
