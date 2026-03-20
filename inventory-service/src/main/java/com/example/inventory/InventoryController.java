package com.example.inventory;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/inventory")
public class InventoryController {

    private final InventoryService service;

    public InventoryController(InventoryService service) {
        this.service = service;
    }

    record ReserveRequest(String productId, int quantity) {}
    record ReleaseRequest(String productId, int quantity) {}
    record RestockRequest(String productId, int quantity) {}

    @GetMapping
    public ResponseEntity<List<Product>> listAll() {
        return ResponseEntity.ok(service.listAll());
    }

    @GetMapping("/category/{category}")
    public ResponseEntity<List<Product>> listByCategory(@PathVariable String category) {
        return ResponseEntity.ok(service.listByCategory(category));
    }

    @GetMapping("/{productId}")
    public ResponseEntity<Product> getProduct(@PathVariable String productId) {
        return ResponseEntity.ok(service.getProduct(productId));
    }

    @PostMapping("/reserve")
    public ResponseEntity<Product> reserve(@RequestBody ReserveRequest req) {
        return ResponseEntity.ok(service.reserveStock(req.productId(), req.quantity()));
    }

    @PostMapping("/release")
    public ResponseEntity<Product> release(@RequestBody ReleaseRequest req) {
        return ResponseEntity.ok(service.releaseStock(req.productId(), req.quantity()));
    }

    @PutMapping("/restock")
    public ResponseEntity<Product> restock(@RequestBody RestockRequest req) {
        return ResponseEntity.ok(service.restock(req.productId(), req.quantity()));
    }

    @GetMapping("/health")
    public ResponseEntity<java.util.Map<String, String>> health() {
        return ResponseEntity.ok(java.util.Map.of("status", "UP", "service", "inventory-service"));
    }
}
