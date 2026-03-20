package com.example.demo

import org.slf4j.LoggerFactory
import org.springframework.core.env.Environment
import org.springframework.stereotype.Service
import org.springframework.transaction.annotation.Transactional
import org.springframework.web.client.RestTemplate
import java.util.List as JList

@Service
class OrderService(
  val orderRepo: OrderRepository,
  val restTemplate: RestTemplate,
  val env: Environment
):
  private val log = LoggerFactory.getLogger(getClass)

  private def inventoryUrl =
    env.getProperty("services.inventory.url", "http://inventory-service:8080")

  private def notificationUrl =
    env.getProperty("services.notification.url", "http://notification-service:8080")

  @Transactional
  def placeOrder(productId: String, quantity: Int, customerId: String): Order =
    log.info(s"Placing order: product=$productId qty=$quantity customer=$customerId")

    // 1. Check stock — OTel agent auto-instruments this HTTP call and propagates trace context
    val product = restTemplate.getForObject(
      s"$inventoryUrl/api/inventory/$productId",
      classOf[java.util.Map[?, ?]]
    )
    val price    = Option(product).flatMap(p => Option(p.get("price"))).map(_.toString.toDouble).getOrElse(0.0)
    val total    = price * quantity

    // 2. Reserve stock
    val reserveBody = java.util.Map.of("productId", productId, "quantity", quantity.asInstanceOf[Object])
    restTemplate.postForObject(s"$inventoryUrl/api/inventory/reserve", reserveBody, classOf[Object])

    // 3. Save order
    val order = orderRepo.save(Order(productId, quantity, customerId, total))
    log.info(s"Order saved: id=${order.id} total=$$${total}")

    // 4. Send notification — trace context automatically propagated by OTel agent
    val channel   = if customerId.contains("sms") then "SMS" else "EMAIL"
    val notifBody = java.util.Map.of(
      "orderId",    order.id.asInstanceOf[Object],
      "customerId", customerId,
      "channel",    channel,
      "eventType",  "ORDER_PLACED",
      "message",    s"Your order #${order.id} for $quantity x $productId ($$${total}) has been placed."
    )
    restTemplate.postForObject(s"$notificationUrl/api/notifications", notifBody, classOf[Object])

    order

  def getByStatus(status: String): JList[Order] =
    orderRepo.findByStatus(status)

  def getByProduct(productId: String): JList[Order] =
    orderRepo.findRecentByProduct(productId)

  def getByCustomer(customerId: String): JList[Order] =
    orderRepo.findByCustomerId(customerId)

  @Transactional
  def fulfillOrder(orderId: Long): Order =
    val order = orderRepo.findById(orderId)
      .orElseThrow(() => new RuntimeException(s"Order $orderId not found"))
    order.status = "FULFILLED"
    val saved = orderRepo.save(order)

    // Notify customer of fulfillment
    val notifBody = java.util.Map.of(
      "orderId",    orderId.asInstanceOf[Object],
      "customerId", order.customerId,
      "channel",    "EMAIL",
      "eventType",  "ORDER_FULFILLED",
      "message",    s"Your order #$orderId has been fulfilled!"
    )
    restTemplate.postForObject(s"$notificationUrl/api/notifications", notifBody, classOf[Object])
    saved

  @Transactional
  def cancelOrder(orderId: Long): Order =
    val order = orderRepo.findById(orderId)
      .orElseThrow(() => new RuntimeException(s"Order $orderId not found"))
    order.status = "CANCELLED"
    val saved = orderRepo.save(order)

    // Release reserved stock
    val releaseBody = java.util.Map.of(
      "productId", order.productId,
      "quantity",  order.quantity.asInstanceOf[Object]
    )
    restTemplate.postForObject(s"$inventoryUrl/api/inventory/release", releaseBody, classOf[Object])

    // Notify customer
    val notifBody = java.util.Map.of(
      "orderId",    orderId.asInstanceOf[Object],
      "customerId", order.customerId,
      "channel",    "EMAIL",
      "eventType",  "ORDER_CANCELLED",
      "message",    s"Your order #$orderId has been cancelled. Stock has been released."
    )
    restTemplate.postForObject(s"$notificationUrl/api/notifications", notifBody, classOf[Object])
    saved
