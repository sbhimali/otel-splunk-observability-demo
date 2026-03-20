package com.example.demo

import jakarta.persistence.*
import java.time.Instant
import scala.beans.BeanProperty

@Entity
@Table(name = "orders")
class Order:
  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  @BeanProperty
  var id: Long = 0

  @Column(nullable = false)
  @BeanProperty
  var productId: String = ""

  @Column(nullable = false)
  @BeanProperty
  var quantity: Int = 0

  @Column(nullable = false)
  @BeanProperty
  var customerId: String = ""

  @Column(nullable = false)
  @BeanProperty
  var status: String = "PENDING"

  @Column(nullable = false)
  @BeanProperty
  var totalPrice: Double = 0.0

  @Column(nullable = false)
  @BeanProperty
  var createdAt: Instant = Instant.now()

object Order:
  def apply(productId: String, quantity: Int, customerId: String, totalPrice: Double): Order =
    val o = new Order
    o.productId  = productId
    o.quantity   = quantity
    o.customerId = customerId
    o.totalPrice = totalPrice
    o.status     = "PENDING"
    o.createdAt  = Instant.now()
    o
