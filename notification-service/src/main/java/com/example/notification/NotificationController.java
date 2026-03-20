package com.example.notification;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/notifications")
public class NotificationController {

    private final NotificationService service;

    public NotificationController(NotificationService service) {
        this.service = service;
    }

    record SendRequest(long orderId, String customerId, String channel,
                       String eventType, String message) {}

    @PostMapping
    public ResponseEntity<Notification> send(@RequestBody SendRequest req) {
        Notification n = service.send(
            req.orderId(), req.customerId(), req.channel(),
            req.eventType(), req.message()
        );
        return ResponseEntity.ok(n);
    }

    @GetMapping
    public ResponseEntity<List<Notification>> listAll() {
        return ResponseEntity.ok(service.listAll());
    }

    @GetMapping("/order/{orderId}")
    public ResponseEntity<List<Notification>> getByOrder(@PathVariable long orderId) {
        return ResponseEntity.ok(service.getByOrder(orderId));
    }

    @GetMapping("/customer/{customerId}")
    public ResponseEntity<List<Notification>> getByCustomer(@PathVariable String customerId) {
        return ResponseEntity.ok(service.getByCustomer(customerId));
    }

    @GetMapping("/health")
    public ResponseEntity<java.util.Map<String, String>> health() {
        return ResponseEntity.ok(java.util.Map.of("status", "UP", "service", "notification-service"));
    }
}
