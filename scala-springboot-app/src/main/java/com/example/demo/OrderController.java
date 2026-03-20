package com.example.demo;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/orders")
public class OrderController {

    private final OrderService orderService;

    public OrderController(OrderService orderService) {
        this.orderService = orderService;
    }

    record PlaceOrderRequest(String productId, int quantity, String customerId) {}
    record OrderResponse(long id, String productId, int quantity, String customerId,
                         String status, double totalPrice) {
        static OrderResponse from(Order o) {
            return new OrderResponse(o.getId(), o.getProductId(), o.getQuantity(),
                    o.getCustomerId(), o.getStatus(), o.getTotalPrice());
        }
    }

    @PostMapping
    public ResponseEntity<OrderResponse> placeOrder(@RequestBody PlaceOrderRequest req) {
        Order order = orderService.placeOrder(req.productId(), req.quantity(), req.customerId());
        return ResponseEntity.ok(OrderResponse.from(order));
    }

    @GetMapping
    public ResponseEntity<List<OrderResponse>> getOrders(
            @RequestParam(defaultValue = "PENDING") String status) {
        return ResponseEntity.ok(
            orderService.getByStatus(status).stream().map(OrderResponse::from).toList()
        );
    }

    @GetMapping("/product/{productId}")
    public ResponseEntity<List<OrderResponse>> getByProduct(@PathVariable String productId) {
        return ResponseEntity.ok(
            orderService.getByProduct(productId).stream().map(OrderResponse::from).toList()
        );
    }

    @GetMapping("/customer/{customerId}")
    public ResponseEntity<List<OrderResponse>> getByCustomer(@PathVariable String customerId) {
        return ResponseEntity.ok(
            orderService.getByCustomer(customerId).stream().map(OrderResponse::from).toList()
        );
    }

    @PutMapping("/{id}/fulfill")
    public ResponseEntity<OrderResponse> fulfill(@PathVariable long id) {
        return ResponseEntity.ok(OrderResponse.from(orderService.fulfillOrder(id)));
    }

    @PutMapping("/{id}/cancel")
    public ResponseEntity<OrderResponse> cancel(@PathVariable long id) {
        return ResponseEntity.ok(OrderResponse.from(orderService.cancelOrder(id)));
    }

    @GetMapping("/health")
    public ResponseEntity<java.util.Map<String, String>> health() {
        return ResponseEntity.ok(java.util.Map.of("status", "UP", "service", "order-service"));
    }
}
